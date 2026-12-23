"""Professor-vocabulary load-gate for Technician: per-course enum loader and
certification gate (Phase 5).

Spec anchors: professor-vocabulary §2–§6 (normative source; section numbering
preserved in the spec). Operator decisions for this phase are encoded directly
in the implementation postures below.

Layout (everything under ``store.data_dir``; constructing nothing touches
disk — the vocabulary-owned files appear only on the first ACCEPTED act, the
shared CJ chain artifact on the first journaled journaling of any act):

    <data_dir>/vocab_ledger.jsonl   — certification provenance ledger
                                      (CLOSED four-field schema, JSONL)
    <data_dir>/vocab_enum.jsonl     — enum state rows: {"values": [...],
                                      "revision": str, "ts": int}

CJ pairing invariant (Phase 6a): EVERY vocabulary act grows the store's
active chain ``cj.jsonl`` by EXACTLY ONE entry — accepted acts append one
computation record on the same closed ten-field set gates emits; refusals
append one minimal refused-invocation record carrying that refusal's own
namespaced code. Journaling is best effort (the gates posture): a journal
fault never converts an outcome into a raised exception nor alters the
returned dict, and content values stay outside every journal — identifier
and structural fields enter CJ only inside the pre-image of input_hash (the
hash-vs-value rule).

Public surface (frozen by tests/test_tec_vocab.py AC #11 — the module exports
exactly these nine names; every helper lives behind an underscore so the
public ``vars()`` set stays exact):
- ``VOCAB_CODES`` / ``EXIT_CLASS`` — the closed code enum and its exit table
  (accepts -> 0; refusals/rejections -> 1).
- ``load_vocabulary(store, course_id, revision, values, glossary,
  professor_authenticated)`` — the load-time gate: certify, cap-check, then
  write the enum state and ledger lines all-or-nothing.
- ``validate_glossary(glossary) -> dict`` — pure default-deny structural
  validation of the caller-supplied certification inputs.
- ``append_vocab_value(store, course_id, value_record, glossary,
  professor_authenticated)`` — in-run append into a free slot (already-present
  is a no-op accept; cap overflow and failed certification refuse).
- ``revise_vocab_enum(store, course_id, revision, values, glossary,
  professor_authenticated)`` — the between-run reactivation after a course-end
  purge: full recertification, wholesale enum replacement, provenance
  re-emission. Revision revises; it never creates.
- ``is_in_enum(store, course_id, value) -> dict`` — self-contained membership
  query over the STORED live enum (no ledger lookup, no glossary argument).
- ``vocab_enum(store, course_id) -> tuple`` — the stored live enum values.
- ``check_inertness(config) -> dict`` — pure structural audit of the
  derivation-input identity keys against the configured category key.

Fail-closed everywhere: unexpected internal faults resolve toward registered
refusal codes rather than raising across the surface. Timestamps come only
from the injected ``store.clock``. The certification LEXICON and the
structure-feature list arrive ONLY through the glossary argument
(zero-literals posture); token matching is case-insensitive, separator-
bounded and locale-agnostic (unicode word characters).
"""
import json as _json
import os as _os
import re as _re
import tempfile as _tempfile

from technician import canon as _canon
from technician.journal import CjChain as _CjChain

__all__ = ["VOCAB_CODES", "EXIT_CLASS", "load_vocabulary",
           "validate_glossary", "append_vocab_value", "revise_vocab_enum",
           "is_in_enum", "vocab_enum", "check_inertness"]

# ---------------------------------------------------------------------------
# Closed enums, exit table, contract-bound constants
# ---------------------------------------------------------------------------

# Contract-normative cap constant (§2: a hard cap of six values per course,
# no override clause) — the analogue of retention's §7 bound integers. This
# single line is the ONLY place the digit 6 may live in stripped source.
_ENUM_CAP = 6

# The closed producer-domain enum (§2): both domains pass the identical
# certification criterion (§3). Field identities, not magnitudes.
_DOMAIN_STRUCTURE = "structure_visible"
_DOMAIN_OBSERVATIONAL = "observational"
_PRODUCER_DOMAINS = (_DOMAIN_STRUCTURE, _DOMAIN_OBSERVATIONAL)

# Placeholder id carried by warnings for structurally malformed value records
# whose own id field is unusable (the oracle requires only that a warning
# exists and the record does not load).
_MALFORMED_ID = "<malformed>"

# Native accept code (shared registry convention: a computation fact).
_ACCEPT_CODE = "tec.write.accepted"

# Required glossary container fields (default-deny when missing/non-container;
# strings are forbidden as containers here — structural validation, AC #9).
_GLOSSARY_CONTAINER_FIELDS = ("banned_terms", "structure_features",
                              "criterion_refs")

# Every outcome code mapped to its logical exit class: accepts -> 0; every
# refusal/rejection -> 1. EXIT_CLASS is total over VOCAB_CODES (AC #11).
EXIT_CLASS = {
    # accept family — one code per emitted semantic
    _ACCEPT_CODE: 0,
    "tec.write.vocab-loaded": 0,
    "tec.write.vocab-appended": 0,
    "tec.write.vocab-revised": 0,
    # refusal / rejection family (exit 1)
    "tec.write.vocab-enum-empty": 1,
    "tec.write.vocab-not-certified": 1,
    "tec.write.vocab-glossary-invalid": 1,
    "tec.write.vocab-append-only": 1,
    "tec.write.vocab-not-inert": 1,
    "tec.write.out-of-enum": 1,
    "tec.write.unauthenticated": 1,
}

# Every code this module emits (closed set; EXIT_CLASS is total over it).
VOCAB_CODES = frozenset(EXIT_CLASS.keys())

# Structural classification carried by every vocabulary journal entry:
# the SAME formative class string gates uses on its own entries. Declared as
# a local module constant on purpose — gates is NOT imported here.
_FORMATIVE_CLASS = "formative"


def _journal_disposition(store, body):
    """Best-effort append of ONE pairing entry onto the store's active CJ
    chain (fresh chain object per call, gates posture). NEVER raises and
    never mutates any returned outcome — a journal fault leaves the contract
    result standing."""
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        _CjChain(_os.path.join(store.data_dir, "cj.jsonl")).append(body)
    except Exception:  # noqa: BLE001 — best-effort journaling, never raises
        pass


def _accept_body(operation, course_id, revision, accept_code, ts):
    """Closed ten-field computation body for ONE accepted vocabulary act —
    the gates shape with step_id pinned to the unresolved marker (a course-
    level act has no step). Identifier/structural fields ONLY reach the
    entry inside the pre-image of ``input_hash`` (hash-vs-value rule): the
    course id and revision string live exclusively there, never plain."""
    return {
        "kind": "computation",
        "step_id": "unresolved",
        "scope_class": "student",
        "input_hash": _canon.hash_payload(_canon.INPUT_HASH_TAG, {
            "operation": operation,
            "course_id": course_id,
            "revision": revision,
        }),
        "parameters_ptr": {},
        "applied_rules": [],
        "dropped": [],
        "reason_code": accept_code,
        "timestamp": ts,
        "retention_class": _FORMATIVE_CLASS,
    }


def _refusal_body(reason_code, ts):
    """Minimal refused-invocation field set (same closed shape): kind, the
    unresolved step marker, scope class, null input hash, empty structural
    carriers, that refusal's OWN namespaced code, timestamp, inherited class.
    No identity value, no content."""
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
        "retention_class": _FORMATIVE_CLASS,
    }


def _outcome(code, accepted, state):
    """Build the frozen outcome dict {"code", "accepted", "exit_class",
    "state"} — repo convention mirrored from gates/readpath/retention."""
    return {
        "code": code,
        "accepted": bool(accepted),
        "exit_class": EXIT_CLASS[code],
        "state": state if isinstance(state, dict) else {},
    }


def _reject(code, state=None):
    """Refusal/rejection outcome (accepted False, exit 1)."""
    return _outcome(code, False, state)


# ---------------------------------------------------------------------------
# Token matcher construction: case-insensitive whole-term, separator-bounded,
# locale-agnostic. ONE raw-segment tokenizer serves BOTH clauses with the
# SAME exact-match posture (§3):
# - A term hits when it occurs as one WHOLE raw segment, or (for multi-word
#   terms) spelled contiguously across consecutive segments — each separator
#   a potential gap. Inflected compounds sharing a prefix ("…ed" appended
#   inside a segment) are DIFFERENT lexical items and never hit; the same
#   discipline keeps hyphen-compound feature occurrences from referencing a
#   shorter feature name. Locale-independent by construction: every script's
#   word characters stay intact inside a segment.
# ---------------------------------------------------------------------------

def _raw_segments(text):
    """Raw case-folded segments split on whitespace, hyphens and underscores.
    Each maximal run of non-separator characters stays INTACT: compounds
    inside a segment never decompose, which is what keeps inflected variants
    distinct. Locale-agnostic by construction: unicode word characters stay
    intact."""
    return [m.group(0).lower()
            for m in _re.finditer(r"[^\s\-_]+", text, flags=_re.UNICODE)]


def _term_hit(segments, term_tokens):
    """True when ``term_tokens`` occurs EXACTLY within the raw segments: as
    one whole segment (single-token terms) or contiguously across segments
    (multi-word terms, separators as gaps). Longer raw words containing the
    term are NOT hits — they are distinct lexical units. Used for BANNED
    terms."""
    size = len(term_tokens)
    span = len(segments) - size + 1
    index = 0
    while index < span:
        chunk = segments[index:index + size]
        if size == 1:
            if chunk[0] == term_tokens[0]:
                return True
        elif tuple(chunk) == term_tokens:
            return True
        index += 1
    return False


def _feature_hit_strict(segments, feature_tokens):
    """True when a structure-feature reference is present: single-token
    features match as whole segments; multi-token features match ONLY if
    their hyphenated form appears as ONE whole segment (no multi-segment
    matching). This mirrors the 'plain whole-token' posture from AC#13 where
    compound occurrences never reference a shorter feature name. Used for
    STRUCTURE FEATURES."""
    if len(feature_tokens) == 1:
        return feature_tokens[0] in segments
    joined = "-".join(feature_tokens)
    return joined in segments


def _prepare_terms(terms):
    """Normalize a supplied term list into lowercased token tuples split on
    whitespace, hyphens and underscores (each piece its own token; non-str
    entries dropped — they cannot contribute matches). Unicode word chars
    stay intact inside tokens (locale-agnostic)."""
    prepared = []
    for term in terms:
        if isinstance(term, str):
            tokens = tuple(t for t in _re.split(r"[\s\-_]+", term.lower()) if t)
            if tokens:
                prepared.append(tokens)
    return prepared


# ---------------------------------------------------------------------------
# Certification criterion (§3) and per-record shape checks (AC #9)
# ---------------------------------------------------------------------------

def _certify(definition, banned, features):
    """The §3 criterion applied to ONE definition. Check (b) runs FIRST: any
    banned-term exact occurrence rejects even when a structure feature is
    cited; then criterion (a): at least one structure-feature reference
    required — strict whole-segment matching for features (mirrors the
    'plain whole-token' posture). Returns None on acceptance, otherwise the
    failing clause marker."""
    segments = _raw_segments(definition)
    for tokens in banned:
        if _term_hit(segments, tokens):
            return "banned"
    for tokens in features:
        if _feature_hit_strict(segments, tokens):
            return None
    return "unreferenced"


def _value_shape(record):
    """Structural validity of one value record: the closed three-key shape
    with str value/definition and producer_domain inside the closed enum.
    Returns the value id (str) when the record is usable, else None."""
    if not isinstance(record, dict):
        return None
    value = record.get("value")
    if not isinstance(value, str) or not value:
        return None
    if not isinstance(record.get("definition"), str):
        return None
    if record.get("producer_domain") not in _PRODUCER_DOMAINS:
        return None
    return value


def _warn(enum_value, reject_ref, ts):
    """One rejected-value warning record {enum_value, criterion_ref,
    timestamp} riding the result state (§3 per-value gating)."""
    return {"enum_value": enum_value, "criterion_ref": reject_ref,
            "timestamp": ts}


def _certify_all(values, glossary, ts):
    """Per-value certification pass shared by load/append/revise. Returns
    (accepted_list, warnings_list); accepted entries are
    [{"value", "definition"}, ...] in input order; warnings carry the
    reject-clause ref. Duplicate ids collapse onto their first occurrence."""
    banned = _prepare_terms(glossary["banned_terms"])
    features = _prepare_terms(glossary["structure_features"])
    reject_ref = glossary["reject_criterion_ref"]
    accepted = []
    warnings = []
    seen = set()
    for record in values:
        value = _value_shape(record)
        if value is None:
            warnings.append(_warn(_MALFORMED_ID, reject_ref, ts))
            continue
        if value in seen:
            warnings.append(_warn(value, reject_ref, ts))
            continue
        seen.add(value)
        verdict = _certify(record["definition"], banned, features)
        if verdict is None:
            accepted.append({"value": value,
                             "definition": record["definition"]})
        else:
            warnings.append(_warn(value, reject_ref, ts))
    return accepted, warnings


# ---------------------------------------------------------------------------
# Glossary validation (pure, default-deny)
# ---------------------------------------------------------------------------

def validate_glossary(glossary):
    """Default-deny structural validation of the caller-supplied
    certification inputs. Missing or non-container banned_terms /
    structure_features / criterion_refs (strings ARE forbidden as
    containers), a non-dict glossary, or malformed reject-clause / revision
    refs -> tec.write.vocab-glossary-invalid exit 1. Pure: no auth, no fs."""
    try:
        if not isinstance(glossary, dict):
            return _reject("tec.write.vocab-glossary-invalid",
                           {"reason": "glossary must be an object"})
        for field in _GLOSSARY_CONTAINER_FIELDS:
            field_value = glossary.get(field)
            if not isinstance(field_value, (list, tuple)):
                return _reject("tec.write.vocab-glossary-invalid",
                               {"reason": "field %r must be a list"
                                          % field})
        if not isinstance(glossary.get("reject_criterion_ref"), str):
            return _reject("tec.write.vocab-glossary-invalid",
                           {"reason": "reject_criterion_ref must be a "
                                      "string"})
        if not isinstance(glossary.get("revision_ref"), str):
            return _reject("tec.write.vocab-glossary-invalid",
                           {"reason": "revision_ref must be a string"})
        return _outcome(_ACCEPT_CODE, True, {})
    except Exception:  # noqa: BLE001 — validation faults deny
        return _reject("tec.write.vocab-glossary-invalid")


# ---------------------------------------------------------------------------
# Inertness audit (§4, pure): derivation-input identity keys vs category key
# ---------------------------------------------------------------------------

def _key_forms(key):
    """Every literal form a configuration author plausibly writes for one
    identifier: verbatim, each camel-case breakdown (joined with an underscore
    where the source used none), each non-alphanumeric splitting. Pure function
    of the key string; used only for comparison, so no form is ever constructed
    INTO content flow."""
    forms = {key}
    lowered_pieces = [piece.lower() for piece in
                      _re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]*|"
                                  r"[a-z0-9]+", key)]
    for piece in lowered_pieces:
        if piece != key:
            forms.add(piece)
    if len(lowered_pieces) > 1:
        forms.add("_".join(lowered_pieces))
    return forms


def check_inertness(config):
    """Structural audit of §4: enumerate the supplied read-path derivation
    input identity keys and confirm absence of the configured error-category
    key. Clean -> tec.write.accepted exit 0; a config injecting the category
    key into the derivation inputs (verbatim or in identifier casing) ->
    tec.write.vocab-not-inert exit 1. Pure function: no fs, no clock,
    identical calls yield identical outcomes."""
    try:
        if not isinstance(config, dict):
            return _reject("tec.write.vocab-not-inert",
                           {"reason": "config must be an object"})
        inputs = config.get("derivation_inputs")
        category = config.get("error_category_key")
        if not isinstance(inputs, (list, tuple)):
            return _reject("tec.write.vocab-not-inert",
                           {"reason": "derivation_inputs must be a list"})
        if isinstance(category, str):
            wanted = _key_forms(category)
            for item in inputs:
                if isinstance(item, str) \
                        and _key_forms(item) & wanted:
                    return _reject("tec.write.vocab-not-inert",
                                   {"reason": "category key present in the "
                                              "derivation inputs"})
        return _outcome(_ACCEPT_CODE, True, {"inert": True})
    except Exception:  # noqa: BLE001 — audit faults refuse
        return _reject("tec.write.vocab-not-inert")


# ---------------------------------------------------------------------------
# Enum-state storage and liveness derivation (lazy, retention analogue)
# ---------------------------------------------------------------------------

def _ledger_path(store):
    return _os.path.join(store.data_dir, "vocab_ledger.jsonl")


def _enum_path(store):
    return _os.path.join(store.data_dir, "vocab_enum.jsonl")


def _ledger_backend(store):
    """The vocabulary-owned ledger backend (JsonFilestoreBackend over
    vocab_ledger.jsonl) — the analogue of retention's retirement.jsonl
    artifact. Construction touches nothing on disk (backend contract); call
    only at commit time."""
    from technician.storage import JsonFilestoreBackend as _Ledger
    return _Ledger(_ledger_path(store))


def _read_enum_rows(store):
    """Parsed enum-state rows ([] absent/malformed), in file order."""
    path = _enum_path(store)
    if not _os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            stripped = raw.strip()
            if not stripped:
                continue
            try:
                rows.append(_json.loads(stripped))
            except ValueError:
                continue
    return [row for row in rows if isinstance(row, dict)]


def _course_end_purge_ts(store):
    """Timestamp of the scope's course-end purge-event SAJ entry (the
    machine-observable run-end marker, retention-dynamics §5), or None.
    READ-only use of the SAJ; this module never writes there."""
    for entry in store.read_saj():
        if isinstance(entry, dict) \
                and entry.get("kind") == "purge-event" \
                and entry.get("retention_class") == "course" \
                and isinstance(entry.get("timestamp"), int):
            return entry["timestamp"]
    return None


def _rows_for_course(store, course_id):
    """Parsed enum-state rows belonging to THIS course (§2: the vocabulary
    is per-course — no cross-course sharing of one store's enum)."""
    return [row for row in _read_enum_rows(store)
            if row.get("course") == course_id]


def _live_values(store, course_id):
    """(values_tuple, revision_str_or_None) of the LIVE enum of ONE course,
    derived LAZILY: the newest enum-state generation written AT OR BEFORE the
    last course-end purge is dead (§6 — the enum dies with the evidence
    purge); without a purge it is alive. Rows of a foreign course never
    decide this course's state (§2: each course carries its own enum).
    Never raises (fail-closed to an empty enum)."""
    try:
        rows = _rows_for_course(store, course_id)
        if not rows:
            return (), None
        newest = max(rows,
                     key=lambda row: row.get("ts")
                     if isinstance(row.get("ts"), int) else -1)
        purge_ts = _course_end_purge_ts(store)
        if purge_ts is not None \
                and isinstance(newest.get("ts"), int) \
                and newest["ts"] <= purge_ts:
            return (), None
        values = tuple(v for v in newest.get("values", [])
                       if isinstance(v, str))
        revision = newest.get("revision")
        if not isinstance(revision, str):
            revision = None
        return values, revision
    except Exception:  # noqa: BLE001 — derivation faults report dead
        return (), None


def vocab_enum(store, course_id):
    """The stored live enum values of ONE course in order (() after a
    course-end purge, without any loaded enum, or for a foreign course_id).
    Self-contained read of the vocab-owned state only; never raises."""
    values, _ = _live_values(store, course_id)
    return values


def _write_enum_state(store, values, revision, course_id):
    """Whole-file rewrite of the enum-state artifact (temp -> fsync ->
    replace, the retention atomic-write pattern): one fresh generation row
    per accepted act, byte-deterministic under canon serialization. The row
    carries its owning course id (§2 per-course binding)."""
    row = {"values": list(values), "revision": revision, "course": course_id,
           "ts": store.clock()}
    # Per-course isolation: generations of a FOREIGN course survive this
    # course's rewrite verbatim; only this course's rows are replaced.
    survivors = [r for r in _read_enum_rows(store)
                 if r.get("course") != course_id]
    dirpath = _os.path.dirname(_os.path.abspath(_enum_path(store)))
    _os.makedirs(dirpath, exist_ok=True)
    payload = "".join(_canon.canon_json(r) + "\n"
                      for r in survivors + [row])
    fd, tmp_path = _tempfile.mkstemp(dir=dirpath, prefix=".tec-vocab-",
                                     suffix=".tmp")
    try:
        with _os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, _enum_path(store))
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _provenance_records(accepted, criterion_refs, ts):
    """Deterministic criterion selection: round-robin over the glossary's
    accepted refs starting at each value's spot in the batch (stable per
    call, zero randomness). Returned records are the frozen three-field
    form."""
    count = len(criterion_refs)
    records = []
    for spot, item in enumerate(accepted):
        records.append({"enum_value": item["value"],
                        "criterion_ref": criterion_refs[spot % count],
                        "timestamp": ts})
    return records


def _commit_acts(store, records, revision_ref, enum_values, course_id):
    """The ONLY writer seam: ledger lines append first (each through the
    storage backend's lock-and-replace discipline), the enum-state rewrite
    commits last. Reached solely AFTER every decision has been made, so no
    refusal can leave partial state."""
    _os.makedirs(store.data_dir, exist_ok=True)
    backend = _ledger_backend(store)
    for record in records:
        backend.append_entry({
            "enum_value": record["enum_value"],
            "criterion_ref": record["criterion_ref"],
            "timestamp": record["timestamp"],
            "revision_ref": revision_ref,
        })
    _write_enum_state(store, enum_values, revision_ref, course_id)


# ---------------------------------------------------------------------------
# Public acts: load / append / revise (the module's writers)
# ---------------------------------------------------------------------------

def _common_pre_checks(course_id, revision, values, glossary, auth):
    """Shared front-door postures of the write acts: authentication (BEFORE
    any filesystem touch), identifier shapes, glossary default-deny and the
    values-container shape. Returns None when clean, else the frozen refusal
    outcome."""
    if auth is not True:
        return _reject("tec.write.unauthenticated")
    if not isinstance(course_id, str) or not course_id:
        return _reject("tec.write.unauthenticated")
    if not isinstance(revision, str):
        return _reject("tec.write.unauthenticated")
    if validate_glossary(glossary)["code"] != _ACCEPT_CODE:
        return _reject("tec.write.vocab-glossary-invalid")
    if not isinstance(values, (list, tuple)):
        return _reject("tec.write.vocab-glossary-invalid")
    return None


def load_vocabulary(store, course_id, revision, values, glossary,
                    professor_authenticated):
    """Load-time gate (§3): authenticate, validate the glossary and values
    shapes, certify EVERY value per-value, enforce the cap with no override
    clause (§2), then — and only then — commit the enum state and the ledger
    provenance lines all-or-nothing. A second load over a live enum refuses:
    a run's enum is append-only, never replaced by a re-load (§5). Whole-
    enum refusal on structural emptiness writes NOTHING."""
    try:
        refusal = _common_pre_checks(course_id, revision, values, glossary,
                                     professor_authenticated)
        if refusal is not None:
            _journal_disposition(store,
                                 _refusal_body(refusal["code"], store.clock()))
            return refusal
        if _rows_for_course(store, course_id):
            # Enum state for THIS course exists (alive OR dead): a run's
            # enum is append-only, never replaced by a re-load — and the
            # dead-between-runs state is the revision channel's, not load's
            # (§5: revision is a fresh authenticated act, not creation).
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-append-only", store.clock()))
            return _reject("tec.write.vocab-append-only")
        ts = store.clock()
        accepted, warnings = _certify_all(values, glossary, ts)
        if not accepted:
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-enum-empty", ts))
            return _reject("tec.write.vocab-enum-empty",
                           {"warnings": warnings, "records": []})
        if len(accepted) > _ENUM_CAP:
            _journal_disposition(store, _refusal_body(
                "tec.write.out-of-enum", ts))
            return _reject("tec.write.out-of-enum",
                           {"warnings": warnings, "records": []})
        enum_values = tuple(item["value"] for item in accepted)
        records = _provenance_records(accepted,
                                      tuple(glossary["criterion_refs"]),
                                      ts)
        _commit_acts(store, records, glossary["revision_ref"], enum_values,
                     course_id)
        # Pairing invariant: exactly one computation entry per accepted
        # act, appended AFTER the store-side commit.
        _journal_disposition(store, _accept_body(
            "vocab-load", course_id, revision, "tec.write.vocab-loaded", ts))
        return _outcome("tec.write.vocab-loaded", True,
                        {"records": records, "warnings": warnings,
                         "enum": list(enum_values)})
    except Exception:  # noqa: BLE001 — gate faults refuse, never raise
        return _reject("tec.write.vocab-glossary-invalid")


def append_vocab_value(store, course_id, value_record, glossary,
                       professor_authenticated):
    """In-run append (§5): operates ONLY on a live enum, into free slots up
    to the cap. Already-present values are a no-op accept (zero growth, the
    state discloses already-present). Cap overflow -> the self-contained
    tec.write.out-of-enum; failed §3 -> tec.write.vocab-not-certified with
    the warning record riding the refusal state. Every refusal leaves the
    filesystem byte-unchanged."""
    try:
        if professor_authenticated is not True:
            _journal_disposition(store, _refusal_body(
                "tec.write.unauthenticated", store.clock()))
            return _reject("tec.write.unauthenticated")
        if not isinstance(course_id, str) or not course_id:
            _journal_disposition(store, _refusal_body(
                "tec.write.unauthenticated", store.clock()))
            return _reject("tec.write.unauthenticated")
        if validate_glossary(glossary)["code"] != _ACCEPT_CODE:
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-glossary-invalid", store.clock()))
            return _reject("tec.write.vocab-glossary-invalid")
        if not isinstance(value_record, dict):
            refusal = _reject("tec.write.vocab-not-certified",
                              {"warnings": [], "records": []})
            _journal_disposition(store, _refusal_body(
                refusal["code"], store.clock()))
            return refusal
        live, _ = _live_values(store, course_id)
        if not live:
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-append-only", store.clock()))
            return _reject("tec.write.vocab-append-only")
        ts = store.clock()
        value = _value_shape(value_record)
        if value is None:
            refusal = _reject(
                "tec.write.vocab-not-certified",
                {"warnings": [_warn(_MALFORMED_ID,
                                    glossary[
                                        "reject_criterion_ref"],
                                    ts)],
                 "records": []})
            _journal_disposition(store, _refusal_body(refusal["code"], ts))
            return refusal
        if value in live:
            # Already-present no-op accept: zero vocab growth, but the
            # pairing invariant still journals exactly ONE entry.
            _journal_disposition(store, _accept_body(
                "vocab-append", course_id, "",
                "tec.write.vocab-appended", ts))
            return _outcome("tec.write.vocab-appended", True,
                            {"already_present": True, "records": [],
                             "warnings": []})
        accepted, warnings = _certify_all([value_record], glossary, ts)
        if not accepted:
            refusal = _reject("tec.write.vocab-not-certified",
                              {"warnings": warnings, "records": []})
            _journal_disposition(store, _refusal_body(refusal["code"], ts))
            return refusal
        if len(live) >= _ENUM_CAP:
            refusal = _reject("tec.write.out-of-enum",
                              {"warnings": warnings, "records": []})
            _journal_disposition(store, _refusal_body(refusal["code"], ts))
            return refusal
        enum_values = live + (accepted[0]["value"],)
        records = _provenance_records(accepted,
                                      tuple(glossary["criterion_refs"]),
                                      ts)
        _commit_acts(store, records, glossary["revision_ref"], enum_values,
                     course_id)
        # Pairing invariant: exactly one computation entry per accepted
        # act, appended AFTER the store-side commit.
        _journal_disposition(store, _accept_body(
            "vocab-append", course_id, glossary["revision_ref"],
            "tec.write.vocab-appended", ts))
        return _outcome("tec.write.vocab-appended", True,
                        {"already_present": False, "records": records,
                         "warnings": []})
    except Exception:  # noqa: BLE001 — append faults refuse, never raise
        return _reject("tec.write.vocab-not-certified")


def revise_vocab_enum(store, course_id, revision, values, glossary,
                      professor_authenticated):
    """Between-run reactivation (§5): valid ONLY once enum state exists AND
    the live enum reads dead (post course-end purge); every supplied value
    passes the FULL §3 certification again — history confers no
    grandfathering. The revised enum replaces wholesale; accepted values
    re-emit provenance into the SURVIVING ledger; zero survivors refuse the
    whole revision (vocabulary with no values cannot function)."""
    try:
        refusal = _common_pre_checks(course_id, revision, values, glossary,
                                     professor_authenticated)
        if refusal is not None:
            _journal_disposition(store,
                                 _refusal_body(refusal["code"], store.clock()))
            return refusal
        if not _rows_for_course(store, course_id):
            # Revision revises; it does not create (no state of THIS course).
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-append-only", store.clock()))
            return _reject("tec.write.vocab-append-only")
        if _live_values(store, course_id)[0]:
            # Mid-run revision would delete values: banned outright (§5).
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-append-only", store.clock()))
            return _reject("tec.write.vocab-append-only")
        ts = store.clock()
        accepted, warnings = _certify_all(values, glossary, ts)
        if not accepted:
            _journal_disposition(store, _refusal_body(
                "tec.write.vocab-enum-empty", ts))
            return _reject("tec.write.vocab-enum-empty",
                           {"warnings": warnings, "records": []})
        if len(accepted) > _ENUM_CAP:
            _journal_disposition(store, _refusal_body(
                "tec.write.out-of-enum", ts))
            return _reject("tec.write.out-of-enum",
                           {"warnings": warnings, "records": []})
        enum_values = tuple(item["value"] for item in accepted)
        records = _provenance_records(accepted,
                                      tuple(glossary["criterion_refs"]),
                  ts)
        _commit_acts(store, records, glossary["revision_ref"], enum_values,
                     course_id)
        # Pairing invariant: exactly one computation entry per accepted
        # act, appended AFTER the store-side commit.
        _journal_disposition(store, _accept_body(
            "vocab-revise", course_id, revision, "tec.write.vocab-revised",
            ts))
        return _outcome("tec.write.vocab-revised", True,
                        {"records": records, "warnings": warnings,
                         "enum": list(enum_values)})
    except Exception:  # noqa: BLE001 — revision faults refuse, never raise
        return _reject("tec.write.vocab-append-only")


def is_in_enum(store, course_id, value):
    """Self-contained membership query (§5): decided from the STORED live
    enum only — no ledger lookup, no glossary argument. Member:
    tec.write.accepted / True / 0; non-member: tec.write.out-of-enum /
    False / 1 (after a course-end purge everything reads out-of-enum)."""
    try:
        member = (isinstance(value, str)
                  and value in _live_values(store, course_id)[0])
        if member:
            return {"code": _ACCEPT_CODE, "in_enum": True,
                    "exit_class": EXIT_CLASS[_ACCEPT_CODE], "state": {}}
        return {"code": "tec.write.out-of-enum", "in_enum": False,
                "exit_class": 1, "state": {}}
    except Exception:  # noqa: BLE001 — query faults deny membership
        return {"code": "tec.write.out-of-enum", "in_enum": False,
                "exit_class": 1, "state": {}}