"""Append-boundary gate chain and outcome layer for Technician (Phase 2).

Spec anchors:
- docs/spec/technician-write-gates/index.md §2–§8 — the five-predicate gate
  chain (open-step, sequence, purpose exclusion, retention-class default-deny,
  count-once checksum / re-offer), monotonic ordering ownership, the zero-token
  audit signature, SAJ as the sole learning-process enumeration surface (§8).
- docs/spec/technician-contract/index.md §6 — scope validation precedence,
  whole-or-none ordering (store write first, then CJ), verify-before-append
  fail-closed mapping, refusal journaling, hash-vs-value rule.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§4 — closed CJ
  entry field set, namespaced ``tec.write.*`` codes, one refused-invocation
  entry per wrong/mixed-scope refusal (no identity value); the rejected
  append enumerates into BOTH journals (SAJ rejection record + native CJ
  computation record of the failed invocation).
- technician-impl-decisions/ADR.md Decision 2 (hash canon — every digest via
  ``_canon_hash_payload(_CANON_INPUT_TAG, ...)``), Decision 4 (exit table:
  accept 0, gate-chain reject 1, scope refusal 4, chain fail-closed 5;
  idempotent replay = fresh own CJ entry with a replay-of pointer),
  Decision 5 (UUID v4 identifiers, whole-reject, never sanitized).
- docs/spec/learning-process/index.md §4 — step evidence token schema
  ``{step_id, sense_id, item_id, outcome, feedback_delivered}`` (the token
  identity tuple of this layer).

Public surface (frozen by tests/test_tec_gates.py AC #1 — the module exports
exactly these five names; every helper lives behind an underscore so the
public ``vars()`` set stays exact):
- ``announce_step(store, step_id, student_scope, purpose_flag=None,
  declared_token_count=None) -> dict`` — step-open announcement handler.
- ``append_token(store, step_id, student_scope, sense_id, item_id, outcome,
  feedback_delivered) -> dict`` — evidence-token append through the
  five-predicate gate chain; takes NO retention_class argument (formative by
  construction; P4 codes reachable only through the shared internal
  ``_check_retention`` used by both entry points).
- ``PURPOSE_FLAGS``, ``RETENTION_CLASSES`` — closed enums.
- ``EXIT_CLASS`` — every outcome code mapped to its ADR D4 logical exit class.

Outcome dicts carry exactly ``{"accepted", "code", "exit_class", "step_id",
"entry_hash", "replay"}``; ``entry_hash`` is hex64 iff this call produced an
ACCEPTED CJ computation record (accept or idempotent replay), else None.
Rejections are returned dicts, never exceptions; ``ChainIntegrityError`` is
caught here and resolved toward the fail-closed rejection family. Content
values (sense/item/outcome strings, the student UUID) never enter CJ/SAJ —
they live hashed (identity/input digests) in CJ and plain only in store.jsonl.
"""
import os as _os

from technician.envelope import UUID_V4_RE as _UUID_V4_RE
from technician.journal import CjChain as _CjChain
from technician.journal import ChainIntegrityError as _ChainIntegrityError
from technician.canon import (INPUT_HASH_TAG as _CANON_INPUT_TAG,
                              hash_payload as _canon_hash_payload)

# ---------------------------------------------------------------------------
# Closed enums and the ADR D4 exit table
# ---------------------------------------------------------------------------

PURPOSE_FLAGS = (None, "brief_review")

RETENTION_CLASSES = ("formative", "exam")

# The formative append path's structural classification (AC #3/P4).
_FORMATIVE = "formative"

# Native outcome code carried by every accepted computation entry (a CJ fact,
# not a rejection code; registered so EXIT_CLASS maps every emitted code).
_ACCEPT_CODE = "tec.write.accepted"

# Every outcome code of this module, mapped to its ADR D4 logical exit class:
# accept -> 0; gate-chain reject -> 1; scope refusal -> 4; chain fail-closed
# -> 5. Codes stay namespaced tec.write.* (journal-model §3 allocation).
EXIT_CLASS = {
    # accept family
    _ACCEPT_CODE: 0,
    # announce-validation rejects (gate-chain family, exit 1)
    "tec.write.invalid_identifier": 1,
    "tec.write.purpose-unknown": 1,
    "tec.write.declared-scope-missing": 1,
    "tec.write.step-id-reused": 1,
    # five-predicate gate-chain rejects (exit 1)
    "tec.write.step-not-announced": 1,
    "tec.write.step-out-of-order": 1,
    "tec.write.purpose-excluded": 1,
    "tec.write.retention-unclassified": 1,
    "tec.write.retention-exam-forbidden": 1,
    "tec.write.token-duplicate": 1,
    "tec.write.checksum-over-capacity": 1,
    "tec.write.item-retired": 1,
    # torn-call failure family (backend disposition fault after acceptance
    # began; distinct from the chain-verification fail-closed family)
    "tec.write.torn-disposition-failed": 1,
    # scope-validation refusal (exit 4)
    "tec.write.scope-mismatch": 4,
    # chain-verification fail-closed family (exit 5)
    "tec.write.chain-verify-failed": 5,
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _is_uuid_v4(value):
    """True when ``value`` is a lowercase canonical UUID v4 string (D5).

    Whole-reject discipline lives in the callers: a miss here rejects the
    entire invocation — nothing is ever sanitized toward acceptance.
    """
    return isinstance(value, str) and bool(_UUID_V4_RE.match(value))


def _outcome(code, accepted, step_id, entry_hash=None, replay=False):
    """Build the frozen outcome dict; ``exit_class`` derives from EXIT_CLASS."""
    return {
        "accepted": bool(accepted),
        "code": code,
        "exit_class": EXIT_CLASS[code],
        "step_id": step_id,
        "entry_hash": entry_hash,
        "replay": bool(replay),
    }


def _check_retention(value):
    """Shared retention-class predicate (AC #3/P4 default-deny).

    Returns None on success; otherwise exactly one namespaced code: values
    outside RETENTION_CLASSES fail closed default-deny; the exam tag is
    rejected because the formative append path is structurally incapable of
    carrying it (write-gates §6). Used by both entry points; append_token
    itself exposes no retention argument.
    """
    if not isinstance(value, str) or value not in RETENTION_CLASSES:
        return "tec.write.retention-unclassified"
    if value == "exam":
        return "tec.write.retention-exam-forbidden"
    return None


def _token_identity(step_id, sense_id, item_id, outcome, feedback_delivered):
    """Token identity hash over the learning-process §4 field set.

    Identifier/structural fields only via INPUT_HASH_TAG (contract §6
    hash-vs-value rule); the content-bearing values themselves never leave
    this function unhashed into CJ/SAJ.
    """
    return _canon_hash_payload(_CANON_INPUT_TAG, {
        "step_id": step_id,
        "sense_id": sense_id,
        "item_id": item_id,
        "outcome": outcome,
        "feedback_delivered": feedback_delivered,
    })


def _announcement_input_hash(step_id, purpose_flag, declared_token_count):
    """Announcement computation input hash (AC #7 frozen payload shape)."""
    return _canon_hash_payload(_CANON_INPUT_TAG, {
        "step_id": step_id,
        "purpose_flag": purpose_flag,
        "declared_token_count": declared_token_count,
    })


def _row_identity(entry):
    """Identity hash of a persisted store row (None when malformed)."""
    keys = ("step_id", "sense_id", "item_id", "outcome", "feedback_delivered")
    if any(key not in entry for key in keys):
        return None
    return _token_identity(*[entry[key] for key in keys])


def _chain_for(store):
    """A fresh chain object over this store's CJ artifact file.

    Constructed per call (construction touches nothing on disk) so no state
    is ever cached across calls; every read reflects the current bytes.
    """
    return _CjChain(_os.path.join(store.data_dir, "cj.jsonl"))


def _computation_body(step_id, input_hash, reason_code, ts,
                      replay_of=None):
    """Closed CJ computation field set (journal-model §2 input depth).

    ``reason_code`` carries the invocation's OWN outcome code (the native
    computation fact), never an audit restatement. Replay entries additionally
    carry ``replay_of`` pointing at the original entry's hash (ADR D4).
    """
    body = {
        "kind": "computation",
        "step_id": step_id,
        "scope_class": "student",
        "input_hash": input_hash,
        "parameters_ptr": {},
        "applied_rules": [],
        "dropped": [],
        "reason_code": reason_code,
        "timestamp": ts,
        "retention_class": _FORMATIVE,
    }
    if replay_of is not None:
        body["replay_of"] = replay_of
    return body


def _refused_invocation_body(reason_code, ts):
    """Minimal refusal field set (journal-model §2/§5): kind, unresolved
    step marker, scope class string, code, timestamp, inherited class. No
    identity value, no content."""
    return {
        "kind": "refused-invocation",
        "step_id": "unresolved",
        "scope_class": "student",
        "input_hash": None,
        "parameters_ptr": {},
        "applied_rules": [],
        "dropped": [],
        "reason_code": reason_code,
        "timestamp": ts,
        "retention_class": _FORMATIVE,
    }


def _accepted_records(store, step_id):
    """ACCEPTED computation records for the step in chain order.

    Replays are INCLUDED here (they are accepted computations); the capacity
    guard collapses them to distinct identities upstream, since a replay adds
    no stored token and counted-once (learning-process §2) must not inflate
    the count. Records without an input_hash (none among accepted
    computations today) sort as non-matchable identities.
    """
    out = []
    for entry in store.read_cj():
        if entry.get("kind") != "computation":
            continue
        if entry.get("step_id") != step_id:
            continue
        if entry.get("reason_code") != _ACCEPT_CODE:
            continue
        out.append(entry)
    return out


def _last_original_record(records):
    """The last NON-replay accepted record (replay-of targets originals)."""
    for record in reversed(records):
        if "replay_of" not in record:
            return record
    return None


def _replay_target(records, identity):
    """The replay target for an identity: the LATEST accepted record whose
    input_hash equals ``identity`` (original or earlier replay), so chained
    replays point at the most recent predecessor rather than the first."""
    target = None
    for record in records:
        if record.get("input_hash") == identity:
            target = record
    return target if target is not None else {}


def _reject_gate(store, step_id, code):
    """Enumerate one P1–P5 gate reject: exactly one SAJ ``rejected-append``
    entry (write-gates §8 — exists regardless of the failed write) plus one
    native CJ computation entry recording the invocation's own computation
    fact. Zero writes to store.jsonl.

    Both journal side-effects are best effort: a broken chain can never
    convert a gate reject into a raised traceback (the rejection dict stands
    regardless)."""
    result = _outcome(code, False, step_id, None, False)
    ts = store.clock()  # ONE timestamp draw per invocation, shared below
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        store._append_saj({
            "kind": "rejected-append",
            "step_id": step_id,
            "reason_code": code,
            "timestamp": ts,
            "retention_class": _FORMATIVE,
        })
        _chain_for(store).append(
            _computation_body(step_id, None, code, ts))
    except Exception:  # noqa: BLE001 — best-effort journaling, never raises
        pass
    return result


def _scope_refusal(store):
    """Wrong/mixed-scope refusal (contract §6 precedence): the refusal is the
    ONLY write side-effect — exactly one CJ refused-invocation entry; store,
    announcements and SAJ stay byte-unchanged (writing into a foreign scope's
    SAJ would be a cross-scope privacy breach — journal-model §1)."""
    result = _outcome("tec.write.scope-mismatch", False, "unresolved",
                      None, False)
    ts = store.clock()  # single invocation timestamp
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        _chain_for(store).append(
            _refused_invocation_body("tec.write.scope-mismatch", ts))
    except Exception:  # noqa: BLE001 — refusal journalling stays best-effort
        pass
    return result


def _torn(store, step_id, code):
    """A backend/CJ disposition faulted during the accept path.

    Resolves toward rejection with the matching namespaced code and exit
    class. Torn traces are implementation-defined inside the pinned
    invariants (no accept, namespaced code, no traceback escape, no double-
    count growth on recovery); this path writes nothing further.
    """
    return _outcome(code, False, step_id, None, False)


# ---------------------------------------------------------------------------
# Step announcement handler (AC #2, write-gates §3–§5)
# ---------------------------------------------------------------------------

def announce_step(store, step_id, student_scope, purpose_flag=None,
                  declared_token_count=None):
    """Open one step scope: validate, announce, enumerate, compute-journal.

    Validation order: identifier check (whole-reject, never sanitized),
    purpose-flag closed enum, declared-token-count non-negative int, then the
    scope-marker precedence (first accepted write anchors scope.json; a
    foreign scope refuses whole). Accept requires an unseen step_id — ids are
    never reused (write-gates §4), duplicates reject with zero new writes.
    On accept: one announcement record + ``announced-scope`` SAJ entry (+
    ``flagged-announcement`` when purpose_flag == "brief_review") + one
    native CJ computation entry + the scope marker.

    Returns the frozen outcome dict; never raises on contract outcomes.
    """
    step_str = step_id if isinstance(step_id, str) else ""
    if not (_is_uuid_v4(step_id) and _is_uuid_v4(student_scope)):
        return _outcome("tec.write.invalid_identifier", False, step_str,
                        None, False)
    if purpose_flag not in PURPOSE_FLAGS:
        return _outcome("tec.write.purpose-unknown", False, step_str,
                        None, False)
    if (not isinstance(declared_token_count, int)
            or isinstance(declared_token_count, bool)
            or declared_token_count < 0):
        return _outcome("tec.write.declared-scope-missing", False, step_str,
                        None, False)
    marker = store.get_scope()
    if marker is not None and marker != student_scope:
        return _scope_refusal(store)

    known = any(rec.get("step_id") == step_id
                for rec in store.read_announcements())
    if known:
        # Abort-leaves-scope permanently: re-announcing is a duplicate.
        return _outcome("tec.write.step-id-reused", False, step_str, None,
                        False)

    _os.makedirs(store.data_dir, exist_ok=True)
    ts = store.clock()  # ONE timestamp draw per invocation, shared below
    record = {
        "step_id": step_id,
        "purpose_flag": purpose_flag,
        "retention_class": _FORMATIVE,
        "declared_token_count": declared_token_count,
        "timestamp": ts,
    }
    store._append_announcement(record)
    store._append_saj({
        "kind": "announced-scope",
        "step_id": step_id,
        "timestamp": ts,
        "retention_class": _FORMATIVE,
    })
    if purpose_flag == "brief_review":
        store._append_saj({
            "kind": "flagged-announcement",
            "step_id": step_id,
            "timestamp": ts,
            "retention_class": _FORMATIVE,
        })
    store.set_scope(student_scope)
    entry = _chain_for(store).append(_computation_body(
        step_id,
        _announcement_input_hash(step_id, purpose_flag, declared_token_count),
        _ACCEPT_CODE, ts))
    return _outcome(_ACCEPT_CODE, True, step_id, entry["hash"], False)


# ---------------------------------------------------------------------------
# Evidence-token append: five-predicate gate chain (AC #3–#5)
# ---------------------------------------------------------------------------

def append_token(store, step_id, student_scope, sense_id, item_id, outcome,
                 feedback_delivered):
    """Append one step evidence token through the P1–P5 gate chain.

    Evaluation order is fixed (write-gates §2): P1 open-step, P2 sequence,
    P3 purpose exclusion, P4 retention-class (shared ``_check_retention``),
    P5 count-once / re-offer (duplicate identity, over-capacity checksum,
    retired item). Reject-whole: exactly one code per outcome, every reject
    enumerates into SAJ (and the native CJ computation record), store.jsonl
    stays byte-unchanged. The accept path is whole-or-none — store row
    first, then the native CJ computation entry; a failing CJ disposition
    resolves the call toward rejection (never partial success), recovery by
    idempotent re-invocation. Identical fields against the LAST accepted
    append resolve as an idempotent replay (fresh minimal CJ entry with
    ``replay_of``, zero store growth — ADR D4).

    Takes no retention_class argument: appends on this path are classified
    "formative" by construction. Returns the frozen outcome dict; never
    raises on contract outcomes.
    """
    step_str = step_id if isinstance(step_id, str) else ""

    # Identifiers first (whole-reject, never sanitized — D5).
    if not (_is_uuid_v4(step_id) and _is_uuid_v4(student_scope)):
        return _outcome("tec.write.invalid_identifier", False, step_str,
                        None, False)

    # Scope validation precedes the gate chain (contract §6): an append is
    # valid only inside an ANCHORED scope. With no marker yet there is no
    # anchored identity to validate against — whole refusal; with a marker,
    # a foreign scope refuses whole too (before anything else is consulted).
    marker = store.get_scope()
    if marker is None or marker != student_scope:
        return _scope_refusal(store)

    # P4 retention-class predicate (shared internal; formative-only surface —
    # always passes here, kept on the path so both entry points share it).
    p4_code = _check_retention(_FORMATIVE)
    if p4_code is not None:
        return _reject_gate(store, step_str, p4_code)

    announcements = store.read_announcements()

    # P1 open-step: the referenced step must be announced.
    if not any(rec.get("step_id") == step_id for rec in announcements):
        return _reject_gate(store, step_str, "tec.write.step-not-announced")

    latest = announcements[-1]

    # P2 sequence: the referenced step must be the LATEST announcement
    # (monotonic ordering owned by the Technician; stored gaps tolerated).
    if latest.get("step_id") != step_id:
        return _reject_gate(store, step_id, "tec.write.step-out-of-order")

    # P3 purpose exclusion: a brief_review-flagged announcement excludes
    # every token (zero-token audit signature bounded by the SAJ flag list).
    if latest.get("purpose_flag") == "brief_review":
        return _reject_gate(store, step_id, "tec.write.purpose-excluded")

    # P5 count-once / re-offer mechanical role. Countable population =
    # ACCEPTED computation entries backed by their store rows: a raw store
    # row WITHOUT a matching accepted CJ entry is an ORPHAN and never
    # countable (contract §6 / write-gates §3); replays count as their
    # originals so capacity holds across repeated identical invocations.
    identity = _token_identity(step_id, sense_id, item_id, outcome,
                               feedback_delivered)
    store_hashes = set()
    for entry in store.read_store():
        ih = _row_identity(entry)
        if ih is not None:
            store_hashes.add(ih)
    accepted = [rec for rec in _accepted_records(store, step_id)
                if rec.get("input_hash") in store_hashes]
    last_original = _last_original_record(accepted)

    if (last_original is not None
            and last_original.get("input_hash") == identity):
        # Idempotent replay (ADR D4): zero store growth, a NEW minimal CJ
        # entry pointing at the most recent original record for this exact
        # identity, fresh timestamp. Across repeated replays the pointer
        # tracks the LATEST matching original (the second replay points at
        # the first replay's target chain position, per ADR D4).
        target = _replay_target(accepted, identity)
        return _replay(store, step_id, identity, target)

    accepted_identities = [rec.get("input_hash") for rec in accepted]
    if identity in accepted_identities:
        return _reject_gate(store, step_id, "tec.write.token-duplicate")

    # Count-once checksum (write-gates §3 / task §P5): the stored count of
    # tokens for the step — ACCEPTED computation entries backed by their
    # store rows, COLLAPSED to distinct identities (learning-process §2,
    # counted once): a replay adds no stored token and must not inflate the
    # capacity count. Announcement computations and orphan rows never consume
    # a declared slot — reaches declared_token_count -> over-capacity reject.
    cap = latest.get("declared_token_count")
    if isinstance(cap, int) and len(set(accepted_identities)) >= cap:
        return _reject_gate(store, step_id, "tec.write.checksum-over-capacity")

    if store.namespace_map is not None \
            and store.namespace_map(item_id) is False:
        return _reject_gate(store, step_id, "tec.write.item-retired")

    # -- Accept path: whole-or-none, store write first then CJ (AC #4). ----
    row = {
        "step_id": step_id,
        "sense_id": sense_id,
        "item_id": item_id,
        "outcome": outcome,
        "feedback_delivered": feedback_delivered,
        "retention_class": _FORMATIVE,
    }
    _os.makedirs(store.data_dir, exist_ok=True)
    ts = store.clock()  # ONE timestamp draw per invocation (CJ record)
    try:
        store._append_store_row(row)
    except _ChainIntegrityError:
        # Chain-integrity family at the store disposition site resolves to
        # the exit-5 rejection too (the injected fault family decides, not
        # the write site); no store row became durable either way.
        return _torn(store, step_id, "tec.write.chain-verify-failed")
    except Exception:  # store-side fault before any CJ disposition
        return _torn(store, step_id, "tec.write.torn-disposition-failed")
    try:
        entry = _chain_for(store).append(
            _computation_body(step_id, identity, _ACCEPT_CODE, ts))
    except _ChainIntegrityError:
        # Verify-before-append fail-closed: the torn store row stays but is
        # never countable (no accepted CJ entry backs it); the call resolves
        # toward rejection with the chain-verification code, exit class 5.
        return _torn(store, step_id, "tec.write.chain-verify-failed")
    except Exception:  # injected backend failure: torn case, same posture
        return _torn(store, step_id, "tec.write.torn-disposition-failed")
    return _outcome(_ACCEPT_CODE, True, step_id, entry["hash"], False)


def _replay(store, step_id, identity, original_record):
    """Idempotent replay accept: fresh minimal CJ entry, zero store growth."""
    body = _computation_body(step_id, identity, _ACCEPT_CODE,
                             store.clock(),
                             replay_of=original_record.get("hash"))
    try:
        entry = _chain_for(store).append(body)
    except _ChainIntegrityError:
        return _torn(store, step_id, "tec.write.chain-verify-failed")
    except Exception:  # noqa: BLE001 — torn replay resolves to rejection
        return _torn(store, step_id, "tec.write.torn-disposition-failed")
    return _outcome(_ACCEPT_CODE, True, step_id, entry["hash"], True)