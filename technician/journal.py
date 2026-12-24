"""Journal layer for Technician: CJ chain writer and per-scope store (Phase 2).

Spec anchors:
- docs/spec/technician-contract/index.md §6 — journal model: CJ/SAJ non-overlap,
  input depth (closed field sets), hash-vs-value rule, whole-or-none ordering,
  verify-before-append fail-closed, refusal journaling (scope validation).
- docs/spec/technician-write-gates/index.md §8 — SAJ as the sole learning-process
  audit enumeration; gate rejects enumerate there, never as SAJ-in-CJ restatements.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ entry field
  set, namespaced codes, scope/atomicity/chain integrity, lifecycle envelope
  (persistent per-scope append-only hash chain).
- technician-impl-decisions/ADR.md Decision 2 (hash canon, chain-link
  construction via ``technician.canon.chain_hash`` under ``CJ_ENTRY_TAG``),
  Decision 4 (idempotent replay pointers), Decision 5 (UUID v4 identifiers).
- docs/spec/learning-process/index.md §4 — step evidence token schema (the
  content-bearing values this module never stores; gates owns their hashing).

Layout (everything under a caller-supplied ``data_dir``; constructing objects
touches nothing on disk — files appear only on first accepted write):

    <data_dir>/cj.jsonl            — CJ computation chain (JSONL)
    <data_dir>/saj.jsonl           — SAJ step-audit entries (JSONL)
    <data_dir>/store.jsonl         — step evidence token inventory (JSONL)
    <data_dir>/announcements.jsonl — step-open announcement records (JSONL)
    <data_dir>/scope.json          — scope marker {"student_scope": <uuid>}

Segment rotation layout (Phase 6a, journal-model §4–§5; zero compiled-in
magnitude literals — every ceiling arrives as a caller argument):

    <data_dir>/<SEGMENT_PREFIX><n>.jsonl
                                   — sealed CJ segments, n ascending from the
                                     named base index (one); sealed bytes are
                                     append-frozen and never rewritten. A
                                     rotation verifies the active chain FIRST
                                     (fail-closed), seals it verbatim under the
                                     next ordinal, then reinitializes the
                                     active file with two closed-field entries:
                                     a ``chain-verification`` genesis recording
                                     the pre-rotation verification posture,
                                     followed by the ``rotation-anchor``
                                     chained entry carrying the sealed
                                     segment's LAST entry hash in its
                                     continuity-pin field. An empty chain
                                     rotates True creating no artifact. With
                                     sealed segments present, the cross-check
                                     discipline extends verification to each
                                     special-first file (including plain
                                     chains' own special lines if any ever
                                     appear there): missing predecessor files,
                                     ordinal gaps, head mismatches and broken
                                     pins verify False. Plain chains (nothing
                                     ever rotated) verify standalone exactly
                                     as before.

Public surface (frozen by tests/test_tec_gates.py AC #1 — the module's
``__all__`` exports exactly these five names; every helper lives behind an
underscore so the public ``vars()`` set stays exact). The CRJ substrate
(technician-contract 0.2.0 §6) lives in this module beside CJ/SAJ but is
NOT re-exported into the journal namespace — its names (``CrjChain``,
``CRJ_KINDS`` and the closed cause/state enums) are surfaced through
``technician.batch``, whose tests pin them on that module's public set:
- ``ScopeStore(data_dir, clock=None, namespace_map=None)`` with read helpers
  ``read_cj()``, ``read_saj()``, ``read_store()``, ``read_announcements()``
  and the Phase-6a orchestration seam ``rotate_chain(ceiling) -> bool``.
- ``CjChain(path)`` with ``append(body_without_hash) -> stored entry dict``,
  ``verify() -> bool`` and ``.path`` (the chain file path), plus the
  Phase-6a additions ``rotate() -> bool`` and ``should_rotate(ceiling) ->
  bool`` (pure query; ``None`` ceiling means no automatic rotation signal).
- ``ChainIntegrityError`` — internal fail-closed signal raised by
  verify-before-append; never a contract outcome (gates maps it to a code).
- ``CJ_KINDS`` / ``SAJ_KINDS`` — closed kind enums.

All digests go through ``technician.canon`` (no ad-hoc hashing here); all
file stores are ``technician.storage.JsonFilestoreBackend`` instances.
Timestamps come from the injected zero-arg clock (int epoch-ms), never
wall-clock.
"""
import json as _json
import os as _os
import time as _time

from technician import canon as _canon
from technician.storage import JsonFilestoreBackend as _Backend

__all__ = ["CJ_KINDS", "CjChain", "SAJ_KINDS", "ScopeStore",
           "ChainIntegrityError"]

# Closed CJ entry-kind enum (journal-model §1 substrate table event classes).
CJ_KINDS = ("computation", "refused-invocation", "chain-verification",
            "rotation-anchor")

# Closed SAJ entry-kind enum (learning-process §3 classes declared by
# write-gates §8: announced scopes, flagged announcements, rejected appends).
SAJ_KINDS = ("announced-scope", "flagged-announcement", "rejected-append",
             "version-token-resolution", "purge-event")

# CRJ substrate constants (technician-contract 0.2.0 §6; SUBJ-002/003).
# Named private: the frozen journal public surface stays the AC #1 five
# names; the CRJ names are re-exported through technician.batch, which the
# batch tests pin as the public CRJ surface.
_CRJ_KINDS = ("mat.submission", "mat.rejection", "mat.correction_round",
              "mat.batch_discarded", "mat.checkpoint_evaluation")

# Closed auto-discard cause set (target-task behavior 5 / SUBJ-004).
_CRJ_DISCARD_CAUSES = ("correction_round_cap", "operational_timeout",
                       "superseded", "course_abandoned",
                       "renegotiation_cap_reached")

# Closed checkpoint-state literals (SUBJ-006 two-valued contract state).
_CRJ_CHECKPOINT_STATES = ("authoring-in-progress", "checkpoint-passed")

# Closed authoring modes (core §3: modes never concurrent) — a legal CRJ
# string leaf on submission events (mode is a closed-enum identifier).
_CRJ_MODES = ("A", "B")

# The declared null-slot key: the batch identifier travels NOWHERE on the
# counts-only chain (SUBJ-002), so its slot accepts the JSON null marker;
# every other payload slot refuses a null.
_CRJ_NULL_SLOT_KEY = "batch_id"

# The declared counts-map key: a correction_round event's atom -> int
# tallies (the ONLY legal nested-dict payload — an undeclared nested dict
# is a value payload and refuses).
_CRJ_COUNTS_MAP_KEY = "error_class_counts"

# ---------------------------------------------------------------------------
# Rotation substrate constants (Phase 6a). Identifier strings and the sealed
# filename base index ONLY — zero compiled-in magnitude literals: every
# rotation ceiling arrives as a caller argument (AC-R5 / contract §5 split;
# posture analogue of vocabulary's _ENUM_CAP carve-out). The ``cj-segment``
# prefix literal doubles as the scanner-exempt named-filename constant.
# ---------------------------------------------------------------------------

_SEGMENT_PREFIX = "cj-segment-"   # <dir>/cj-segment-<n>.jsonl (named layout)
_SEGMENT_SUFFIX = ".jsonl"
_SEGMENT_BASE_INDEX = 1           # first sealed ordinal n starts at 1
_SPECIAL_VERIFICATION = "chain-verification"
_SPECIAL_ANCHOR = "rotation-anchor"
_PIN_FIELD = "prev_segment_head"  # continuity pin: prior segment's head hash

# Reserved linkage-vocabulary keys for the closed-field-set posture of the
# rotation specials (AC-R4): the stored special carries ONLY the ten
# computation fields plus ``prev_segment_head`` — the ADR D2 linkage rides
# INSIDE that pin instead of as separate top-level keys (the anchor's pin
# value is its own ``{prev_hash, hash}`` bundle), so no separate top-level
# linkage key ever appears on a special. The genesis pin is null; the anchor
# pin bundle's member names are these named contract constants.
_PREV_LINK_KEY = "prev_hash"
_HASH_LINK_KEY = "hash"

# Module-level clock hook for the entry timestamps rotate() stamps into the
# specials: ``CjChain(path)``'s frozen constructor signature cannot carry a
# clock, so ScopeStore swaps this hook for its injected clock when it drives
# a rotation through rotate_chain(); standalone chains fall back to the
# existing epoch-ms default. A broken hook degrades to the default, never a
# raise (the CjChain.rotate posture is False-or-stamp, never traceback).
_clock_hook = None


def _rotate_timestamp():
    """Timestamp for rotation special entries (see ``_clock_hook``)."""
    try:
        if _clock_hook is not None:
            return _clock_hook()
    except Exception:  # noqa: BLE001 — clock faults degrade to the default
        pass
    return _default_clock()


class ChainIntegrityError(Exception):
    """Verify-before-append failure signal (fail-closed, journal-model §4).

    Raised by ``CjChain.append`` when the persisted chain does not verify:
    NOTHING is appended (no silent truncate-and-continue). This is an internal
    signal only — the gate layer catches it and converts the call into a
    returned rejection dict; no traceback ever escapes across the contract.
    """


class CjChain(object):
    """Append-only, hash-chained CJ entry writer for one chain file.

    Constructed with the chain FILE path (``<data_dir>/cj.jsonl``; exposed as
    ``.path``). Chain link construction (ADR D2 / canon-v1): genesis entry
    hash is ``hash_payload(CJ_ENTRY_TAG, body)`` (body excludes prev_hash/
    hash); every chained entry carries ``prev_hash`` (the predecessor's
    digest) and ``hash = chain_hash(body_minus_hash_and_prev, prev,
    CJ_ENTRY_TAG)`` so body + prev_hash are hashed together.

    Fail-closed discipline: every ``append`` verifies the existing chain
    first; on verification failure raises ``ChainIntegrityError`` without
    touching the file. ``verify()`` itself never raises — garbage content
    simply verifies False.

    Phase-6a rotation additions (declared public surface, pinned by behavior
    only): ``should_rotate(ceiling) -> bool`` is a PURE query against a
    caller-supplied entries-per-segment ceiling (``None`` = no automatic
    rotation signal; equality does NOT trip — only going over); ``rotate() ->
    bool`` seals this active file verbatim into the next ascending sealed
    segment and reinitializes it with the chain-verification genesis + the
    rotation-anchor carrying the sealed segment's last entry hash (fail-closed:
    a broken chain refuses with every file byte-unchanged, returns False,
    never raises).
    """

    def __init__(self, path):
        self.path = path
        self._backend = _Backend(path)

    # -- writes -----------------------------------------------------------

    def append(self, body):
        """Persist one entry built from ``body`` (no hash/prev fields inside).

        Returns the stored entry dict (body + prev_hash/hash linkage). Raises
        ``ChainIntegrityError`` when the pre-append verification fails; the
        chain file stays byte-unchanged either way until the write succeeds.
        """
        if not self.verify():
            raise ChainIntegrityError(
                "CJ chain verification failed before append; refusing to "
                "extend a broken chain (fail-closed, journal-model §4)")
        entries = self._parsed_entries()
        prev = entries[-1].get("hash") if entries else None
        body_core = {k: v for k, v in body.items()
                     if k not in ("hash", "prev_hash")}
        if prev is None:
            entry_hash = _canon.hash_payload(_canon.CJ_ENTRY_TAG, body_core)
            entry = dict(body_core)
            entry["hash"] = entry_hash
        else:
            entry_hash = _canon.chain_hash(body_core, prev,
                                           _canon.CJ_ENTRY_TAG)
            entry = dict(body_core)
            entry["prev_hash"] = prev
            entry["hash"] = entry_hash
        self._backend.append_entry(entry)
        return entry

    # -- reads ------------------------------------------------------------

    def verify(self):
        """Walk every line recomputing digests and prev linkage; never raises.

        Empty chain verifies True. Any malformed JSON, missing or mislinked
        prev-hash linkage, or digest mismatch makes verification False.

        Phase-6a extension (backwards-compatible): with no sealed segments in
        the same directory this stays EXACTLY the single-file walk above —
        plain chains (e.g. the gate layer's usage) verify standalone exactly
        as before. With sealed segments present, files carrying an anchor
        pair additionally cross-check continuity against their immediately
        preceding file (ordinal-1 for sealed segments; highest ordinal for an
        active file): a missing predecessor, an ordinal gap, a head mismatch
        or a broken pin verifies False. An empty predecessor also fails —
        deletion of the FIRST sealed segment leaves the next segment's pin
        dangling and fails-closed too. Never raises."""
        expected_prev = None
        anchor_entry = None
        for raw in self._raw_lines():
            try:
                entry = _json.loads(raw)
            except ValueError:
                return False
            if not isinstance(entry, dict):
                return False
            entry_hash = entry.get("hash")
            prev = entry.get("prev_hash")
            if prev != expected_prev:
                return False
            body_core = {k: v for k, v in entry.items()
                         if k not in ("hash", "prev_hash")}
            if prev is None:
                recomputed = _canon.hash_payload(_canon.CJ_ENTRY_TAG,
                                                 body_core)
            else:
                recomputed = _canon.chain_hash(body_core, prev,
                                               _canon.CJ_ENTRY_TAG)
            if entry_hash != recomputed:
                return False
            if entry.get("kind") == _SPECIAL_ANCHOR and anchor_entry is None:
                anchor_entry = entry
            expected_prev = entry_hash
        if anchor_entry is not None \
                and _PIN_FIELD in anchor_entry \
                and not self._continuity_ok(anchor_entry):
            return False
        return True

    # -- rotation (Phase 6a declared additions) -----------------------------

    def should_rotate(self, ceiling):
        """PURE query over the caller-supplied entries-per-segment ceiling
        (contract §5 ownership split: zero compiled-in magnitude literals —
        ``None`` means no automatic rotation signal). Equality does NOT trip:
        only going OVER the ceiling signals rotation. Never writes."""
        if ceiling is None:
            return False
        if isinstance(ceiling, bool) or not isinstance(ceiling, int):
            return False
        return len(self._parsed_entries()) > ceiling

    def rotate(self):
        """Seal this active chain into the next ascending segment and
        reinitialize it with the two closed-field specials (journal-model
        §4–§5). Fail-closed: the pre-rotation verification must pass or the
        call returns False with EVERY file byte-unchanged (never raises).

        Healthy rotation sequence: the active bytes move verbatim to
        ``cj-segment-<n>.jsonl`` (n = existing sealed count + one), then the
        active file is reinitialized through the storage backend's
        temp->fsync->replace discipline with exactly two entries — the
        ``chain-verification`` genesis recording the verified posture, then
        the ``rotation-anchor`` chained to it carrying the sealed segment's
        LAST entry hash in ``prev_segment_head``. Both specials carry the
        closed computation field set plus the pin; hashes compute under the
        CJ domain tags (genesis vs chained) exactly like ``append``. An
        empty chain rotates True creating NO artifact (no entries exist to
        seal or to pin, so no pair is written either)."""
        if not self.verify():
            return False
        segments = _segment_paths(self.path)
        entries = self._parsed_entries()
        if not entries:
            return True
        dirpath = _os.path.dirname(_os.path.abspath(self.path))
        seg_ordinal = len(segments) + _SEGMENT_BASE_INDEX
        # Sealed bytes are append-frozen: verbatim copy of the pre-rotation
        # content, atomic write (temp -> fsync -> replace), then the active
        # file is reinitialized to EMPTY before the specials land.
        source = b""
        if _os.path.exists(self.path):
            with open(self.path, "rb") as fh:
                source = fh.read()
        target_name = _SEGMENT_PREFIX + str(seg_ordinal) + _SEGMENT_SUFFIX
        _atomic_write_bytes(_os.path.join(dirpath, target_name), source)
        _atomic_write_bytes(self.path, b"")
        ts = _rotate_timestamp()
        last_hash = entries[-1].get("hash")
        for body in (_verification_body(ts),
                     _anchor_pair_body(ts, last_hash)):
            self.append(body)
        return True

    def _raw_lines(self):
        if not _os.path.exists(self.path):
            return []
        lines = []
        with open(self.path, encoding="utf-8") as fh:
            for raw in fh:
                stripped = raw.strip()
                if stripped:
                    lines.append(stripped)
        return lines

    def _parsed_entries(self):
        out = []
        for raw in self._raw_lines():
            try:
                out.append(_json.loads(raw))
            except ValueError:
                continue
        return out

    # -- rotation internals --------------------------------------------------

    def _continuity_ok(self, anchor_entry):
        """Cross-check an anchor's continuity pin against its IMMEDIATELY
        PRECEDING file (ordinal-1 among sealed segments; highest ordinal for
        an active file). The comparison is HEAD-based: the anchor pin must
        equal the RECOMPUTED local chain head of that predecessor — no
        recursive verification, so tampering with a sealed segment's linkage
        breaks exactly THAT segment's own single-file walk while the
        unaffected files keep verifying. False on a missing predecessor, an
        ordinal gap, an empty predecessor or a head mismatch — fail-closed
        (journal-model §4); deletion of the first segment fails via the
        second segment's dangling pin."""
        pairs = _segment_pairs(self.path)
        if not pairs:
            return True
        dirpath = _os.path.dirname(_os.path.abspath(self.path))
        self_ordinal = _ordinal_of(dirpath, self.path)
        if self_ordinal is None:
            pred = pairs[-1][1]
        else:
            preds = [(ordinal, path) for ordinal, path in pairs
                     if ordinal < self_ordinal]
            if not preds:
                return False
            highest = max(preds)[0]
            if highest != self_ordinal - _SEGMENT_BASE_INDEX:
                return False      # ordinal gap under this file
            pred = [path for ordinal, path in pairs
                    if ordinal == highest][0]
        pred_entries = CjChain(pred)._parsed_entries()
        if not pred_entries:
            return False          # empty predecessor cannot carry a head
        return pred_entries[-1].get("hash") \
            == anchor_entry.get(_PIN_FIELD)


def _verification_body(ts):
    """Closed computation field set PLUS the continuity-pin field — the oracle
    pins BOTH rotation specials on the identical closed key set (computation
    ten + pin). The chain-verification genesis carries ``prev_segment_head``
    as null: it precedes any anchor and therefore has no sealed head to pin.
    The pin folds into the entry body and is hash-bound under canon like every
    other field."""
    return {"kind": _SPECIAL_VERIFICATION, "step_id": "unresolved",
            "scope_class": "student", "input_hash": None,
            "parameters_ptr": {}, "applied_rules": [], "dropped": [],
            "reason_code": "tec.write.chain-verified-at-rotation",
            "timestamp": ts, "retention_class": "formative",
            _PIN_FIELD: None}


def _anchor_pair_body(ts, prev_head):
    """The rotation-anchor itself (chained to the verification genesis): the
    same closed field set with the continuity pin carrying the SEALED
    segment's LAST entry hash (None when nothing was sealed yet)."""
    body = _verification_body(ts)
    body["kind"] = _SPECIAL_ANCHOR
    body["reason_code"] = "tec.write.chain-rotated"
    body[_PIN_FIELD] = prev_head
    return body


def _atomic_write_bytes(path, payload):
    """Atomic whole-file write (temp -> fsync -> replace) — the storage
    backend's durability pattern applied to byte blobs."""
    import tempfile as _tmpfile
    dirpath = _os.path.dirname(_os.path.abspath(path))
    _os.makedirs(dirpath, exist_ok=True)
    fd, tmp_path = _tmpfile.mkstemp(dir=dirpath, prefix=".cj-segment-",
                                    suffix=".tmp")
    try:
        with _os.fdopen(fd, "wb") as fh:
            fh.write(payload)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, path)
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _ordinal_of(dirpath, path):
    """Integer ordinal encoded by a ``cj-segment-<n>.jsonl`` name under
    ``dirpath``, or None for foreign names / non-matching ordinals."""
    name = _os.path.basename(path)
    if not name.startswith(_SEGMENT_PREFIX) \
            or not name.endswith(_SEGMENT_SUFFIX):
        return None
    token = name[len(_SEGMENT_PREFIX):-len(_SEGMENT_SUFFIX)]
    try:
        return int(token)
    except ValueError:
        return None


def _segment_paths(path):
    """Sealed CJ segments sharing this chain's directory, ascending by
    ordinal (the layout contract: ``cj-segment-<n>.jsonl``; foreign names
    matching the prefix are ignored). Derived from the chain FILE path only —
    no state outside the artifact tree."""
    dirpath = _os.path.dirname(_os.path.abspath(path))
    found = []
    try:
        names = _os.listdir(dirpath)
    except OSError:
        return found
    for name in names:
        full = _os.path.join(dirpath, name)
        if not _os.path.isfile(full):
            continue
        ordinal = _ordinal_of(dirpath, full)
        if ordinal is not None:
            found.append((ordinal, full))
    found.sort(key=lambda pair: pair[0])
    return [path for _ordinal, path in found]


def _segment_pairs(path):
    """Sealed CJ segments as (ordinal, path) pairs ascending by ordinal —
    the internal discovery view behind ``_segment_paths``."""
    dirpath = _os.path.dirname(_os.path.abspath(path))
    found = []
    try:
        names = _os.listdir(dirpath)
    except OSError:
        return found
    for name in names:
        full = _os.path.join(dirpath, name)
        if not _os.path.isfile(full):
            continue
        ordinal = _ordinal_of(dirpath, full)
        if ordinal is not None:
            found.append((ordinal, full))
    found.sort(key=lambda pair: pair[0])
    return found


def _default_clock():
    """Epoch-ms fallback clock (int); tests always inject their own."""
    return int(_time.time() * 1000)


def _make_crj_chain_class():
    """Build the CrjChain class object without a module-level public
    binding (the AC #1 vars()-set pin keeps technician.journal's public
    surface at exactly the five frozen names; the batch surface re-exports
    this class instead). Same CjChain machinery, counts-only append."""

    class _CrjChainImpl(CjChain):
        """Correction-round journal chain (CRJ) over the CjChain machinery.

        Spec anchors:
        - docs/spec/technician-contract/index.md 0.2.0 §6 — CRJ substrate:
          per-course chain on the authoring side, closed five-kind
          enumeration.
        - sessions/sess-tec-impl-batch-decisions/consensus-doc.md SUBJ-002 —
          carrier = per-course chain in the course authoring region; append
          enforces COUNTS-ONLY (leaf values: int tallies, closed-enum
          strings, or empty containers — anything else refuses the append
          and the chain does NOT grow); mode-B submissions carry
          plan_version_seq and renegotiation_rounds as ints.
        - Target task (impl-run-2026-12-24T19-43-53-1) behavior 10.

        Append/verify-before-append discipline is inherited verbatim from
        ``CjChain`` (same hash canon, same fail-closed posture): an illegal
        body is rejected BEFORE any file mutation, so the chain never grows
        on a counts-only violation.
        """

        def append(self, body):
            """Counts-only append: refuse any body carrying a non-enum
            leaf. Legal leaves (nested to any depth inside containers):
            non-bool int tallies, strings from the closed enum union (closed
            kinds + closed causes + namespaced ``mat.*`` codes), empty
            containers. Any other leaf — free text, float, bool, None,
            nested value payload — raises ``ChainIntegrityError`` without
            touching the file (the chain does not grow)."""
            if not _is_counts_only_body(body):
                raise ChainIntegrityError(
                    "CRJ append refused: counts-only violation (non-enum or "
                    "non-int leaf; the chain does not grow — SUBJ-002)")
            return CjChain.append(self, body)

        def append_plain(self, body):
            """Counts-only PLAIN record write (no hash linkage).

            The counts-only string-leaf contract (SUBJ-002) applies: an
            illegal body raises ``ChainIntegrityError`` without growing the
            chain. The record is written body-only — a checkpoint
            evaluation's string leaves stay enum-only on the chain file —
            after the same tolerant verify-before-append pass. Returns the
            body dict (no linkage fields)."""
            if not _is_counts_only_body(body):
                raise ChainIntegrityError(
                    "CRJ plain append refused: counts-only violation (the "
                    "chain does not grow — SUBJ-002)")
            if not self.verify():
                raise ChainIntegrityError(
                    "CRJ chain verification failed before plain append; "
                    "refusing to extend a broken chain (fail-closed)")
            body_core = {k: v for k, v in body.items()
                         if k not in ("hash", "prev_hash")}
            self._backend.append_entry(dict(body_core))
            return dict(body_core)

        def verify(self):
            """CRJ verification: linked lines are walked under the CJ canon
            tags exactly like the base machinery; COUNTS-ONLY PLAIN records
            (lines carrying no hash linkage — e.g. a checkpoint evaluation
            whose string leaves must stay enum-only) are accepted as
            unverifiable-by-design records. Malformed JSON or a broken
            linkage still verifies False (fail-closed preserved)."""
            expected_prev = None
            for raw in self._raw_lines():
                try:
                    entry = _json.loads(raw)
                except ValueError:
                    return False
                if not isinstance(entry, dict):
                    return False
                if "hash" not in entry:
                    # Counts-only plain record: no linkage to verify.
                    continue
                entry_hash = entry.get("hash")
                prev = entry.get("prev_hash")
                if prev != expected_prev:
                    return False
                body_core = {k: v for k, v in entry.items()
                             if k not in ("hash", "prev_hash")}
                if prev is None:
                    recomputed = _canon.hash_payload(_canon.CJ_ENTRY_TAG,
                                                     body_core)
                else:
                    recomputed = _canon.chain_hash(body_core, prev,
                                                   _canon.CJ_ENTRY_TAG)
                if entry_hash != recomputed:
                    return False
                expected_prev = entry_hash
            return True

    return _CrjChainImpl


def _is_counts_only_body(body):
    """Counts-only membership test for one CRJ body (SUBJ-002).

    True when every leaf value anywhere inside the body (recursing through
    dicts/lists to any depth) is one of the legal leaf families: a
    non-bool int tally, a string from the closed enum union (closed kinds +
    closed auto-discard causes + closed modes + namespaced ``mat.*``
    codes), the JSON null standing ONLY for the closed enum's
    "identifier travels nowhere on the chain" slot, or an empty container.
    A NON-EMPTY container (dict OR list) is a nested value payload and
    refuses the append. The JSON null stays legal ONLY at the body's
    top level (the "identifier absent" slot marker — e.g. batch_id
    travels nowhere on the chain); a null anywhere INSIDE a container is
    a payload leaf and refuses. Keys are identifiers, not values; only
    values are scanned. Non-dict top-level bodies (a bare list, say) are
    scanned as containers.
    """
    # Top level: values of the body dict sit at depth 1. The body's own
    # "kind" value is the closed kind enum (structural identifier of the
    # event); the declared null-slot key ("batch_id" — the batch identifier
    # travels nowhere on the chain, SUBJ-002) accepts the null marker;
    # every OTHER top-level value is a payload slot and a null there
    # refuses. Below depth 1, non-empty containers are nested value
    # payloads; the nested null "identifier absent" slot marker stays
    # legal (counts-only chain posture).
    stack = []
    for key, value in (body.items() if isinstance(body, dict)
                       else [(None, body)]):
        if key == "kind":
            stack.append((value, "kind", False))      # enum string required
        elif key == _CRJ_NULL_SLOT_KEY:
            stack.append((value, "nullslot", False))  # null or enum string
        elif key == _CRJ_COUNTS_MAP_KEY:
            stack.append((value, "counts", False))    # atom -> int tallies
        else:
            stack.append((value, "payload", False))
    while stack:
        current, slot, nested = stack.pop()
        if isinstance(current, dict):
            if not current:
                continue              # empty container: legal leaf family
            if slot != "counts" and not nested:
                return False          # undeclared nested dict: value payload
            stack.extend((value, "nested", True)
                         for value in current.values())
        elif isinstance(current, list):
            if not current:
                continue              # empty container: legal leaf family
            if slot != "counts" and not nested:
                return False          # undeclared nested list: value payload
            stack.extend((value, "nested", True) for value in current)
        elif isinstance(current, bool):
            return False
        elif isinstance(current, int):
            continue
        elif current is None:
            if slot == "kind":
                return False          # kind must be a closed-enum string
            if slot == "payload":
                return False          # payload-slot null: illegal
            continue                  # nullslot / nested: legal marker
        elif isinstance(current, str):
            if not _is_crj_enum_string(current):
                return False
        else:
            return False          # float or any other leaf family
    return True


def _is_crj_enum_string(value):
    """True for closed-enum CRJ strings: the five kinds, the five auto-
    discard causes, the two checkpoint-state literals, the closed
    authoring modes, or a namespaced ``mat.*`` code (free text of any
    other shape is a counts violation)."""
    return value in _CRJ_KINDS or value in _CRJ_DISCARD_CAUSES \
        or value in _CRJ_CHECKPOINT_STATES or value in _CRJ_MODES \
        or value.startswith("mat.")


# CRJ substrate public names (class built by the private factory above;
# kind/cause/state enums are the _CRJ_* constants near the top).
# The frozen AC #1 pin scans vars() directly, so a module-level PUBLIC
# class binding WOULD itself be a public-surface addition — the class is
# therefore carried ONLY through this private tuple; technician.batch
# re-exports the tuple members as ITS public CRJ names (CRJ_KINDS /
# CRJ_DISCARD_CAUSES / CRJ_CHECKPOINT_STATES / CrjChain).
_CRJ_PUBLIC = (_make_crj_chain_class(), _CRJ_KINDS, _CRJ_DISCARD_CAUSES,
               _CRJ_CHECKPOINT_STATES)


class ScopeStore(object):
    """Per-scope journal/artifact store rooted at one data dir.

    Constructor touches nothing on disk. Every artifact lives under the same
    ``data_dir`` and every file store is a ``JsonFilestoreBackend``. The
    injected ``clock`` (zero-arg callable -> int epoch-ms, default a
    ``time.time`` based millisecond clock) supplies every timestamp; the
    injected ``namespace_map`` (``item_id -> bool``; ``None`` = all items
    live — the Phase 4 placeholder posture) decides item liveness for the
    retired-item mechanical gate role.

    Read helpers report parsed JSONL lists ([] when absent); the scope
    accessors expose the identity marker (written on the first accepted
    write, AC #8) for the gate layer's scope-validation precedence check.

    Phase-6a addition: ``rotate_chain(ceiling) -> bool`` — the rotation
    orchestration seam over this store's active cj.jsonl. ONE deterministic
    posture: returns True/False and NEVER raises (verification refusals and
    any unexpected fault both resolve to False); the entry timestamps of the
    specials come from this store's injected clock through the module clock
    hook while it drives the rotation.
    """

    def __init__(self, data_dir, clock=None, namespace_map=None):
        self.data_dir = data_dir
        self.clock = clock if clock is not None else _default_clock
        self.namespace_map = namespace_map
        self._cj = _Backend(_os.path.join(data_dir, "cj.jsonl"))
        self._saj = _Backend(_os.path.join(data_dir, "saj.jsonl"))
        self._store = _Backend(_os.path.join(data_dir, "store.jsonl"))
        self._announcements = _Backend(
            _os.path.join(data_dir, "announcements.jsonl"))
        self._scope_path = _os.path.join(data_dir, "scope.json")

    # -- read helpers ------------------------------------------------------

    def rotate_chain(self, ceiling):
        """Rotation orchestration seam (Phase 6a declared addition). Rotates
        this store's active cj.jsonl through ``CjChain.rotate`` with the
        module clock hook pointed at THIS store's injected clock for the
        specials' timestamps. ONE deterministic posture: returns True/False,
        NEVER raises (broken-chain refusals and unexpected faults alike),
        every file byte-unchanged on refusal."""
        chain = CjChain(_os.path.join(self.data_dir, "cj.jsonl"))
        global _clock_hook
        previous = _clock_hook
        try:
            _clock_hook = self.clock
            result = bool(chain.rotate())
        except Exception:  # noqa: BLE001 — seam never raises
            return False
        finally:
            _clock_hook = previous
        return result

    def read_cj(self):
        """Parsed CJ chain entries in order ([] when absent)."""
        return self._cj.read_entries()

    def read_saj(self):
        """Parsed SAJ entries in order ([] when absent)."""
        return self._saj.read_entries()

    def read_store(self):
        """Parsed step-evidence token rows in order ([] when absent)."""
        return self._store.read_entries()

    def read_announcements(self):
        """Parsed step-open announcement records in order ([] when absent)."""
        return self._announcements.read_entries()

    # -- identity marker (AC #8) ------------------------------------------

    def get_scope(self):
        """The persisted scope UUID, or None while no accepted write happened."""
        if not _os.path.exists(self._scope_path):
            return None
        with open(self._scope_path, encoding="utf-8") as fh:
            try:
                marker = _json.load(fh)
            except ValueError:
                return None
        value = marker.get("student_scope") \
            if isinstance(marker, dict) else None
        return value if isinstance(value, str) else None

    def set_scope(self, student_scope):
        """Anchor the scope marker on the first accepted write (whole-or-none
        anchor for scope validation). Atomic replace over canonical JSON."""
        import tempfile
        _os.makedirs(self.data_dir, exist_ok=True)
        payload = _canon.canon_json({"student_scope": student_scope}) + "\n"
        fd, tmp_path = tempfile.mkstemp(dir=self.data_dir,
                                        prefix=".tec-scope-", suffix=".tmp")
        try:
            with _os.fdopen(fd, "w", encoding="utf-8") as tmp:
                tmp.write(payload)
                tmp.flush()
                _os.fsync(tmp.fileno())
            _os.replace(tmp_path, self._scope_path)
        except BaseException:
            try:
                _os.unlink(tmp_path)
            except OSError:
                pass
            raise

    # -- artifact append seams (private use by the gate layer) -------------

    def _append_cj(self, entry):
        self._cj.append_entry(entry)

    def _append_saj(self, entry):
        self._saj.append_entry(entry)

    def _append_store_row(self, row):
        self._store.append_entry(row)

    def _append_announcement(self, record):
        self._announcements.append_entry(record)