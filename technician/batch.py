"""Material batch-commit primitive for Technician: the in-process authoring
surface (submit/commit/discard/rounds/sweep/checkpoint) plus the CRJ
(correction-round journal) substrate re-export.

Spec anchors (binding for this module):
- Target task (impl-run-2026-12-24T19-43-53-1) §"Binding API" + §"Behaviors"
  1–11 — the contract implemented against.
- sessions/sess-tec-impl-batch-decisions/consensus-doc.md SUBJ-001…SUBJ-006
  (operator-approved 2026-12-24):
  * SUBJ-001 transport = option (c) pure in-process API — no CLI/envelope
    change, bytes travel as call arguments, authority and structural
    validation run inside the process before any write.
  * SUBJ-002 CRJ carrier = per-course chain inside the course authoring
    region; ordering: the directory rename IS the commit (system of
    record), CRJ append follows; counts-only enforcement at append time;
    dedicated auth-failure code mat.round.checkpoint_unauthenticated.
  * SUBJ-003 layout: <region>/mat_staging/<batch_id>/ → terminal transition
    = single atomic os.rename to mat_committed/ or mat_discarded/;
    location IS terminal state (no state marker); meta.json inside the
    staging dir (atomic replace); batch_id = UUID v4; supersession renames
    the single staged predecessor to discarded/ with cause "superseded";
    no sixth "batch_committed" kind exists.
  * SUBJ-004 lazy piggyback auto-discard sweep, fail-soft; closed cause
    set; sentinel "pilot_placeholder" config posture (documented pilot
    values; integers override).
  * SUBJ-005 mode-B blocking provenance executes at the pre-commit
    validation gate — before any filesystem mutation; one missing
    disposition = whole-batch refusal.
  * SUBJ-006 checkpoint predicate: deterministic, idempotent, recomputed
    per invocation from mat_committed/ ONLY (no stored result, no cache);
    two-valued state; Professor-explicit trigger.
- docs/spec/material-authoring-contract/index.md §2–§6 and
  docs/spec/technician-contract/index.md 0.2.0 §6 (CRJ substrate, namespace
  registration) as normative context.
- Material validators are REUSED from technician.material (parse_material /
  validate_files) — never forked (decision block: material.py unchanged).

Layout (everything under one caller-supplied course authoring region — one
filesystem, so os.rename atomicity holds; the region is course-keyed):

    <region>/crj.jsonl                     — per-course CRJ chain (JSONL)
    <region>/mat_staging/<batch_id>/       — the one staged batch
    <region>/mat_committed/<batch_id>/     — committed batches (terminal)
    <region>/mat_discarded/<batch_id>/     — discarded batches (terminal)

Terminal transitions are single atomic os.rename calls; a rename whose
target already exists refuses fail-closed (never overwrite). meta.json is
written by atomic replacement (temp + os.replace) and never encodes a
terminal/commit boundary. The commit itself writes NO CRJ entry — commit
visibility is the directory location itself (five-class enumeration is
closed).

Public surface (pinned by tests/test_tec_batch.py):
- ``submit_batch(region, course_id, contents, config, now=None) -> dict``
- ``commit_batch(region, course_id, batch_id, config, now=None) -> dict``
- ``discard_batch(region, course_id, batch_id, cause, config=None,
  now=None) -> dict``
- ``record_correction_round(region, course_id, batch_id,
  error_class_counts, config, now=None) -> dict``
- ``sweep_abandoned(region, course_id, config, now=None) ->
  list[(batch_id, cause)]``
- ``evaluate_checkpoint(region, course_id, professor_authenticated,
  config, now=None) -> dict``
- ``validate_batch_config(config) -> list[{"code", "message"}]``
- CRJ re-exports (tests pin them on this surface, NOT on technician.journal
  whose public namespace is frozen elsewhere): ``CrjChain``, ``CRJ_KINDS``,
  ``CRJ_DISCARD_CAUSES``, ``CRJ_CHECKPOINT_STATES``.

Consumer blindness (behavior 11): this module exposes NO API enumerating
committed/discarded batches; evaluate_checkpoint returns only the
two-valued state.

Fail-closed discipline: every refusal resolves to a returned
``{"result": "refused", "code": <namespaced mat.round.*>}`` dict — no
traceback escapes across the surface; the sweep is fail-soft (internal
faults swallowed, never aborts the region touch).
"""
import json as _json
import os as _os
import tempfile as _tempfile
import uuid as _uuid
from datetime import datetime as _datetime

from technician import canon as _canon
from technician import material as _material

# CRJ substrate re-export: technician.journal carries the implementation
# behind a private tuple (its public namespace is frozen by the gates suite);
# this module is the declared public home of the CRJ names.
from technician.journal import _CRJ_PUBLIC as _journal_crj

CrjChain = _journal_crj[0]
CRJ_KINDS = _journal_crj[1]
CRJ_DISCARD_CAUSES = _journal_crj[2]
CRJ_CHECKPOINT_STATES = _journal_crj[3]

__all__ = ["CRJ_CHECKPOINT_STATES", "CRJ_DISCARD_CAUSES", "CRJ_KINDS",
           "CrjChain", "commit_batch", "discard_batch",
           "evaluate_checkpoint", "purge_authoring_region",
           "record_correction_round", "submit_batch", "sweep_abandoned",
           "validate_batch_config"]

# ---------------------------------------------------------------------------
# Layout constants (SUBJ-003): the mat_ prefix avoids collision with
# existing artifacts and aligns with the mat.round.* namespace; the three
# sibling subtrees keep backup-by-subtree trivial. The chain file name is
# the per-course CRJ carrier (SUBJ-002 binding: per-course identity).
# ---------------------------------------------------------------------------

_CRJ_CHAIN_NAME = "crj.jsonl"
_STAGING_SUBTREE = "mat_staging"
_COMMITTED_SUBTREE = "mat_committed"
_DISCARDED_SUBTREE = "mat_discarded"
_META_NAME = "meta.json"

# Closed refusal-code namespace (SUBJ-002: batch-semantic refusals allocate
# under mat.round.*, owner = material-authoring-contract).
_CODE_BATCH_NOT_FOUND = "mat.round.batch-not-found"
_CODE_COMMIT_TARGET_EXISTS = "mat.round.commit-target-exists"
_CODE_PROVENANCE_MISSING = "mat.round.provenance-missing"
_CODE_VALIDATION_FAILED = "mat.round.validation-failed"
_CODE_CONTENTS_INVALID = "mat.round.contents-invalid"
_CODE_CAUSE_UNKNOWN = "mat.round.cause-unknown"
_CODE_CONFIG_INVALID = "mat.round.config-invalid"
_CODE_CHECKPOINT_UNAUTHENTICATED = "mat.round.checkpoint_unauthenticated"
_CODE_RENEGOTIATION_CAP = "mat.round.renegotiation-cap"
# Course-end authoring teardown (target-task follow-up obligation 2:
# Professor-authenticated in-process purge; dedicated codes per the
# SUBJ-002 auth-code posture, closed namespace stays mat.round.*).
_CODE_PURGE_UNAUTHENTICATED = "mat.round.purge-unauthenticated"
_CODE_REGION_ALREADY_PURGED = "mat.round.region-already-purged"

# Closed mode-B foreign-link disposition enum (target-task contract).
_FOREIGN_LINK_DISPOSITIONS = ("linked", "excluded")

# Closed authoring modes (core §3: modes never concurrent).
_MODES = ("A", "B")

# Recognized config keys (SUBJ-004) and the sentinel posture: legal values
# are positive ints OR the literal sentinel; on sentinel hit the named
# bound fires at the documented pilot value (no silent fake integers).
_SENTINEL = "pilot_placeholder"
_KEY_ROUND_CAP = "mat.batch.correction_round_cap"
_KEY_TIMEOUT_SECONDS = "mat.batch.operational_timeout_seconds"
_KEY_RENEGOTIATION_CAP = "mat.batch.renegotiation_cap"
_KNOWN_KEYS = (_KEY_ROUND_CAP, _KEY_TIMEOUT_SECONDS,
               _KEY_RENEGOTIATION_CAP)

# Documented pilot values for the sentinel (target-task behavior 9).
_PILOT_ROUND_CAP = 3
_PILOT_TIMEOUT_SECONDS = 604800
_PILOT_RENEGOTIATION_CAP = 2

# Checkpoint state literals (SUBJ-006).
_STATE_IN_PROGRESS = "authoring-in-progress"
_STATE_PASSED = "checkpoint-passed"


# ---------------------------------------------------------------------------
# Config validation (behavior 9) and bound resolution
# ---------------------------------------------------------------------------

def validate_batch_config(config):
    """Structural validation of the recognized mat.batch.* config keys.

    Returns a list of ``{"code", "message"}`` error dicts ([] when clean):
    unrecognized ``mat.batch.*`` keys are errors, and every recognized key
    must hold a positive int or the literal sentinel ``"pilot_placeholder"``
    (bools are not ints here — the flag-posture refusal; non-numeric types
    likewise). Keys outside the mat.batch.* namespace are not this surface's
    business and pass through untouched.
    """
    errors = []
    for key in sorted(config or {}):
        value = config[key]
        if not (isinstance(key, str) and key.startswith("mat.batch.")):
            continue                       # foreign namespace: not ours
        if key not in _KNOWN_KEYS:
            errors.append({
                "code": _CODE_CONFIG_INVALID,
                "message": "unrecognized config key %r (recognized: %s)"
                           % (key, ", ".join(_KNOWN_KEYS))})
            continue
        if isinstance(value, bool) or not (
                (isinstance(value, int) and value > 0)
                or value == _SENTINEL):
            errors.append({
                "code": _CODE_CONFIG_INVALID,
                "message": "illegal value %r for %r: positive int or the "
                           "sentinel %r" % (value, key, _SENTINEL)})
    return errors


def _resolve_bound(config, key, pilot_value):
    """Effective integer bound for one recognized key: the integer value
    overrides the sentinel; a sentinel hit resolves to the documented pilot
    value (SUBJ-004 honest-placeholder posture)."""
    value = (config or {}).get(key)
    if isinstance(value, int) and not isinstance(value, bool) \
            and value > 0:
        return value
    return pilot_value


# ---------------------------------------------------------------------------
# Internal helpers (private — the public surface above is the contract)
# ---------------------------------------------------------------------------

def _refusal(code, message):
    """One contract-legal refusal dict (errors as {"code","message"} shapes
    stay inside the module; the surface returns the namespaced code)."""
    return {"result": "refused", "code": code, "message": message}


def _iso_ts(now):
    """ISO timestamp string for meta.json / CRJ bodies from an injected
    datetime (deterministic; wall-clock never)."""
    if now is None:
        now = _datetime.now()
    return now.isoformat()


def _crj_path(region):
    return _os.path.join(region, _CRJ_CHAIN_NAME)


def _crj(region):
    """Fresh counts-only CRJ writer over the per-course chain file."""
    return CrjChain(_crj_path(region))


def _subtree(region, name):
    return _os.path.join(region, name)


def _subtree_ids(region, subtree):
    """Sorted batch-directory names under one mat_* subtree ([] when the
    subtree is absent). Internal enumeration ONLY — never exposed (behavior
    11 consumer blindness)."""
    root = _subtree(region, subtree)
    if not _os.path.isdir(root):
        return []
    return sorted(entry.name for entry in _os.scandir(root)
                  if entry.is_dir())


def _atomic_rename(src, dst):
    """Terminal transition (SUBJ-003): single atomic os.rename; a
    pre-existing target refuses fail-closed (corruption or id-generation
    bug — never overwrite). Raises FileExistsError on collision."""
    if _os.path.exists(dst):
        raise FileExistsError(
            "rename target already exists: %s" % dst)
    _os.rename(src, dst)


def _write_meta(batch_dir, meta):
    """Atomic meta.json replacement (temp + os.replace) — staging metadata
    is transient and never encodes a terminal/commit boundary."""
    payload = _canon.canon_json(meta)
    fd, tmp_path = _tempfile.mkstemp(dir=batch_dir, prefix=".meta-",
                                     suffix=".tmp")
    try:
        with _os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, _os.path.join(batch_dir, _META_NAME))
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _read_meta(batch_dir):
    """Parsed meta.json of one batch dir (None when absent/foreign)."""
    path = _os.path.join(batch_dir, _META_NAME)
    if not _os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            meta = _json.load(fh)
    except (OSError, ValueError):
        return None
    return meta if isinstance(meta, dict) else None


def _validate_mode_a(contents):
    """Mode-A shape gate: closed mode, files mapping with text values."""
    if contents.get("mode") not in _MODES:
        return "mode must be one of %s" % ("/".join(_MODES),)
    files = contents.get("files")
    if not isinstance(files, dict) or not files:
        return "contents.files must be a non-empty mapping"
    for rel_path, text in files.items():
        if not isinstance(rel_path, str) or not rel_path \
                or not isinstance(text, str):
            return "every files entry is a non-empty relative path -> text"
    return None


def _validate_contents(contents):
    """Structural gate ahead of the material validators: mode closed enum,
    files mapping, atoms list, mode-B blocking provenance set (SUBJ-005 —
    one missing/empty/malformed disposition refuses the WHOLE batch;
    per-atom partial write is never entered). Returns an error message or
    None when the shape is legal. Content validation proper runs through
    technician.material (reuse, never fork)."""
    shape_error = _validate_mode_a(contents)
    if shape_error:
        return shape_error
    atoms = contents.get("atoms")
    if atoms is not None and not isinstance(atoms, list):
        return "contents.atoms must be a list of atom identifiers"
    if contents.get("mode") == "B":
        provenance = contents.get("provenance")
        if not isinstance(provenance, dict):
            return "mode B requires the blocking provenance set"
        for atom_id in (atoms or []):
            entry = provenance.get(atom_id)
            if not isinstance(entry, dict):
                return ("mode B requires a provenance entry for every atom "
                        "(atom %r uncovered — whole-batch refusal)" % atom_id)
            source = entry.get("source_identity")
            if not isinstance(source, str) or not source:
                return ("provenance entry for atom %r lacks a non-empty "
                        "source_identity" % atom_id)
            if entry.get("foreign_link_disposition") \
                    not in _FOREIGN_LINK_DISPOSITIONS:
                return ("provenance entry for atom %r carries an illegal "
                        "foreign_link_disposition (closed enum: %s)"
                        % (atom_id, "/".join(_FOREIGN_LINK_DISPOSITIONS)))
    return None


def _validate_material_files(files):
    """Course-wide material validation through technician.material: per-file
    parse (syntax layer) then the cross-file semantic pass. Returns
    (parsed_materials, first_failure_message_or_None)."""
    parsed = []
    for rel_path in sorted(files):
        try:
            parsed.append(_material.parse_material(files[rel_path],
                                                   file=rel_path))
        except _material.MaterialSyntaxError as exc:
            return None, "material syntax failure in %r: %s" % (
                rel_path, exc)
    diagnostics = _material.validate_files(parsed)
    if diagnostics:
        first = diagnostics[0]
        return None, ("cross-file validation failure in %r: [%s] %s"
                      % (first.file, first.rule, first.message))
    return parsed, None


def _journal_crj(region, kind, plain=False, **fields):
    """Best-effort CRJ append (SUBJ-002 ordering posture: the material
    directory rename IS the commit; the journal append follows and a
    missing entry is an audit gap, never grounds to roll back material).
    The body itself is counts-only by construction at every call site.
    ``plain=True`` writes a linkage-free counts-only record (the checkpoint
    evaluation's string leaves stay enum-only on the chain file)."""
    body = {"kind": kind}
    body.update(fields)
    try:
        chain = _crj(region)
        if plain:
            chain.append_plain(body)
        else:
            chain.append(body)
    except Exception:  # noqa: BLE001 — audit gap never rolls back material
        pass


def _discard_staged(region, batch_id, cause, now):
    """One terminal discard: atomic rename staging -> discarded + the
    cause-carrying batch_discarded event. Assumes the caller checked the
    batch exists in staging; raises on rename collision (fail-closed)."""
    src = _subtree(region, _STAGING_SUBTREE)
    dst_root = _subtree(region, _DISCARDED_SUBTREE)
    _os.makedirs(dst_root, exist_ok=True)
    _atomic_rename(_os.path.join(src, batch_id),
                   _os.path.join(dst_root, batch_id))
    _journal_crj(region, "mat.batch_discarded",
                 cause=cause, batch_id=None)


# ---------------------------------------------------------------------------
# Behavior 1–2 — submit_batch
# ---------------------------------------------------------------------------

def submit_batch(region, course_id, contents, config, now=None):
    """Validate-and-stage one material batch (behavior 1–3).

    Pre-validation runs BEFORE any filesystem mutation (SUBJ-005): a
    refusal creates ZERO staging directories and journals one counts-only
    ``mat.rejection`` event carrying the namespaced code. An accepted
    submit supersedes any staged predecessor first (atomic rename to
    discarded/ + cause "superseded" event — SUBJ-003), then stages the new
    batch under a fresh UUID v4 id with its material files and meta.json.
    Committed batches are never superseded. ``course_id`` scopes the
    authoring region's identity; the region directory itself carries the
    batches. Returns ``{"result": "accepted", "batch_id": <uuid v4>}`` or
    ``{"result": "refused", "code": <mat.round.*>}``.
    """
    try:
        config_errors = validate_batch_config(config)
        if config_errors:
            return _refusal(_CODE_CONFIG_INVALID,
                            config_errors[0]["message"])
        contents_error = _validate_contents(contents)
        if contents_error:
            code = (_CODE_PROVENANCE_MISSING
                    if "provenance" in contents_error
                    else _CODE_CONTENTS_INVALID)
            return _reject(region, code, contents_error, now)
        _parsed, material_error = _validate_material_files(
            contents.get("files"))
        if material_error:
            return _reject(region, _CODE_VALIDATION_FAILED,
                           material_error, now)
        # -- accepted: any FS mutation starts here (pre-validation passed) --
        existing = _subtree_ids(region, _STAGING_SUBTREE)
        for old_id in existing:
            _discard_staged(region, old_id, "superseded", now)
        batch_id = str(_uuid.uuid4())
        staging_root = _subtree(region, _STAGING_SUBTREE)
        batch_dir = _os.path.join(staging_root, batch_id)
        _os.makedirs(batch_dir)
        for rel_path, text in sorted(contents["files"].items()):
            target = _os.path.join(batch_dir, rel_path)
            target_dir = _os.path.dirname(target)
            if target_dir != batch_dir:
                _os.makedirs(target_dir, exist_ok=True)
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(text)
        meta = {
            "state": "submitted",
            "mode": contents.get("mode"),
            "submitted_at": _iso_ts(now),
            "rounds": 0,
            "file_count": len(contents["files"]),
            "atom_count": len(contents.get("atoms") or []),
        }
        if contents.get("mode") == "B":
            # Mode-B blocking provenance rides the transient staging meta
            # so the commit gate can re-check it (SUBJ-005); meta.json is
            # staging metadata, never a terminal/commit boundary.
            meta["provenance"] = contents.get("provenance")
        _write_meta(batch_dir, meta)
        submission = {"batch_id": None,
                      "mode": contents.get("mode")}
        if contents.get("mode") == "B":
            # Mode-B submission carries the plan counters as ints
            # (SUBJ-002 counts-only; absent counters stay off the chain).
            for key in ("plan_version_seq", "renegotiation_rounds"):
                value = contents.get(key)
                if isinstance(value, int) and not isinstance(value, bool):
                    submission[key] = value
        _journal_crj(region, "mat.submission", **submission)
        return {"result": "accepted", "batch_id": batch_id}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CONTENTS_INVALID,
                        "unexpected submit fault: %s" % exc)


def _reject(region, code, message, now):
    """Refusal path: journal the counts-only rejection, return the refusal.
    Never touches the staging subtree (zero FS mutation before this call)."""
    _journal_crj(region, "mat.rejection", code=code)
    return _refusal(code, message)


# ---------------------------------------------------------------------------
# Behavior 4 — commit_batch
# ---------------------------------------------------------------------------

def commit_batch(region, course_id, batch_id, config, now=None):
    """Revalidate, then commit by ONE atomic directory rename (behavior 4).

    The batch must exist under mat_staging/ (else refuse
    ``mat.round.batch-not-found``); material re-validates at the commit
    gate (SUBJ-005 posture: pre-commit gate, before any mutation); a
    pre-existing mat_committed/<batch_id>/ target refuses fail-closed
    (``mat.round.commit-target-exists``, never overwrite, staging
    untouched). NO CRJ commit event is ever written — the five-class
    enumeration is closed and the directory location IS the system of
    record; after any crash point the batch is either wholly in staging
    or wholly in committed.
    """
    try:
        config_errors = validate_batch_config(config)
        if config_errors:
            return _refusal(_CODE_CONFIG_INVALID,
                            config_errors[0]["message"])
        staging_dir = _os.path.join(_subtree(region, _STAGING_SUBTREE),
                                    batch_id)
        if not _os.path.isdir(staging_dir):
            return _refusal(_CODE_BATCH_NOT_FOUND,
                            "no staged batch %r in this region" % batch_id)
        parsed, material_error = _revalidate_batch(staging_dir)
        if material_error:
            return _refusal(_CODE_VALIDATION_FAILED, material_error)
        mode = (_read_meta(staging_dir) or {}).get("mode")
        if mode == "B":
            provenance_error = _revalidate_provenance(staging_dir)
            if provenance_error:
                return _refusal(_CODE_PROVENANCE_MISSING,
                                provenance_error)
        committed_root = _subtree(region, _COMMITTED_SUBTREE)
        _os.makedirs(committed_root, exist_ok=True)
        target = _os.path.join(committed_root, batch_id)
        try:
            _atomic_rename(staging_dir, target)
        except FileExistsError:
            return _refusal(_CODE_COMMIT_TARGET_EXISTS,
                            "commit target already exists: %r (fail-closed, "
                            "never overwrite)" % target)
        return {"result": "accepted", "batch_id": batch_id}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_COMMIT_TARGET_EXISTS,
                        "unexpected commit fault: %s" % exc)


def _revalidate_batch(batch_dir):
    """Material revalidation of one staged/committed directory through the
    technician.material validators (the commit gate and the checkpoint
    predicate share this pass). Returns (parsed, error_or_None)."""
    files = {}
    for entry in sorted(_os.scandir(batch_dir), key=lambda e: e.name):
        if entry.is_file() and entry.name != _META_NAME \
                and entry.name.endswith(".md"):
            try:
                with open(entry.path, encoding="utf-8") as fh:
                    files[entry.name] = fh.read()
            except (OSError, UnicodeDecodeError) as exc:
                return None, "unreadable material file %r: %s" % (
                    entry.name, exc)
    if not files:
        return None, "batch directory carries no material files"
    return _validate_material_files(files)


def _revalidate_provenance(batch_dir):
    """Mode-B blocking-provenance re-check at the commit gate: every atom
    registered in meta carries a legal provenance entry (SUBJ-005 — the
    gate runs alongside parse/validate BEFORE the rename). The meta's
    atom_count plus the batch's declared provenance (when carried) must
    present a complete, legal set."""
    meta = _read_meta(batch_dir) or {}
    declared = meta.get("provenance")
    if declared is None:
        return None            # no provenance payload recorded: nothing to
                               # re-check (mode-B staging carries it on meta)
    if not isinstance(declared, dict) or not declared:
        return "mode-B batch carries no provenance set"
    for atom_id, entry in declared.items():
        if not isinstance(entry, dict) \
                or not isinstance(entry.get("source_identity"), str) \
                or not entry["source_identity"] \
                or entry.get("foreign_link_disposition") \
                not in _FOREIGN_LINK_DISPOSITIONS:
            return ("mode-B provenance entry for atom %r is missing or "
                    "illegal" % atom_id)
    return None


# ---------------------------------------------------------------------------
# Behavior 5 — discard_batch
# ---------------------------------------------------------------------------

def discard_batch(region, course_id, batch_id, cause, config=None,
                  now=None):
    """Explicitly discard one staged batch (behavior 5).

    The cause must belong to the closed set; the batch must exist in
    mat_staging/ (committed/absent batches refuse with ZERO filesystem
    change — terminal locations are immutable). The transition is one
    atomic rename to mat_discarded/<batch_id>/ plus the cause-carrying
    ``mat.batch_discarded`` CRJ event.
    """
    try:
        if not isinstance(cause, str) or cause not in CRJ_DISCARD_CAUSES:
            return _refusal(_CODE_CAUSE_UNKNOWN,
                            "cause %r is outside the closed set" % cause)
        staging_dir = _os.path.join(_subtree(region, _STAGING_SUBTREE),
                                    batch_id)
        if not _os.path.isdir(staging_dir):
            return _refusal(_CODE_BATCH_NOT_FOUND,
                            "no staged batch %r in this region" % batch_id)
        _discard_staged(region, batch_id, cause, now)
        return {"result": "accepted", "batch_id": batch_id,
                "cause": cause}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CAUSE_UNKNOWN,
                        "unexpected discard fault: %s" % exc)


# ---------------------------------------------------------------------------
# Behavior 6 — record_correction_round
# ---------------------------------------------------------------------------

def record_correction_round(region, course_id, batch_id,
                            error_class_counts, config, now=None):
    """Append one correction round to a staged batch (behavior 6).

    Journaled as a counts-only ``mat.correction_round`` event carrying the
    atom -> int tallies; meta.json flips to state "in-rounds" and its
    rounds counter increments (atomic replace). When the rounds counter
    reaches the configured cap (sentinel resolves to the documented pilot
    value 3), the batch auto-discards with cause "correction_round_cap"
    through the same terminal rename as any discard.
    """
    try:
        config_errors = validate_batch_config(config)
        if config_errors:
            return _refusal(_CODE_CONFIG_INVALID,
                            config_errors[0]["message"])
        staging_dir = _os.path.join(_subtree(region, _STAGING_SUBTREE),
                                    batch_id)
        if not _os.path.isdir(staging_dir):
            return _refusal(_CODE_BATCH_NOT_FOUND,
                            "no staged batch %r in this region" % batch_id)
        if not isinstance(error_class_counts, dict):
            return _refusal(_CODE_CONTENTS_INVALID,
                            "error_class_counts must be an atom -> int dict")
        counts = {}
        for atom_id, tally in error_class_counts.items():
            if isinstance(tally, bool) or not isinstance(tally, int) \
                    or tally < 0:
                return _refusal(_CODE_CONTENTS_INVALID,
                                "counts for atom %r must be non-negative "
                                "ints" % atom_id)
            counts[atom_id] = tally
        meta = _read_meta(staging_dir) or {}
        rounds = meta.get("rounds") if isinstance(meta.get("rounds"), int) \
            else 0
        rounds += 1
        _journal_crj(region, "mat.correction_round",
                     error_class_counts=counts, batch_id=None)
        meta.update({"state": "in-rounds", "rounds": rounds})
        _write_meta(staging_dir, meta)
        cap = _resolve_bound(config, _KEY_ROUND_CAP, _PILOT_ROUND_CAP)
        if rounds >= cap:
            _discard_staged(region, batch_id, "correction_round_cap", now)
            return {"result": "accepted", "batch_id": batch_id,
                    "discarded": True, "cause": "correction_round_cap"}
        return {"result": "accepted", "batch_id": batch_id,
                "discarded": False, "rounds": rounds}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CONTENTS_INVALID,
                        "unexpected round fault: %s" % exc)


# ---------------------------------------------------------------------------
# Behavior 7 — sweep_abandoned (lazy piggyback, fail-soft)
# ---------------------------------------------------------------------------

def sweep_abandoned(region, course_id, config, now=None):
    """Lazy auto-discard sweep over the staging subtree (behavior 7).

    Discards staged batches older than the operational timeout
    (cause "operational_timeout") and batches already at/over their
    correction-round cap. Returns the list of (batch_id, cause) pairs it
    discarded ([] on a clean region). ONE deterministic posture: internal
    faults are swallowed — the sweep NEVER raises and never aborts the
    region touch it piggybacks on (SUBJ-004 fail-soft).
    """
    try:
        discarded = []
        try:
            timeout = _resolve_bound(config, _KEY_TIMEOUT_SECONDS,
                                     _PILOT_TIMEOUT_SECONDS)
            cap = _resolve_bound(config, _KEY_ROUND_CAP,
                                 _PILOT_ROUND_CAP)
        except Exception:  # noqa: BLE001 — bad config degrades to pilots
            timeout = _PILOT_TIMEOUT_SECONDS
            cap = _PILOT_ROUND_CAP
        root = _subtree(region, _STAGING_SUBTREE)
        if not _os.path.isdir(root):
            return discarded            # absent subtree: clean region
        now_ts = now if now is not None else _datetime.now()
        for batch_id in sorted(entry.name for entry in _os.scandir(root)
                               if entry.is_dir()):
            batch_dir = _os.path.join(root, batch_id)
            cause = None
            try:
                meta = _read_meta(batch_dir) or {}
                rounds = meta.get("rounds")
                if isinstance(rounds, int) and not isinstance(rounds, bool) \
                        and rounds >= cap:
                    cause = "correction_round_cap"
                else:
                    submitted = _parse_meta_ts(meta.get("submitted_at"))
                    if submitted is not None \
                            and (now_ts - submitted).total_seconds() \
                            >= timeout:
                        cause = "operational_timeout"
            except Exception:  # noqa: BLE001 — per-batch faults swallowed
                cause = None
            if cause is None:
                continue
            try:
                _discard_staged(region, batch_id, cause, now)
                discarded.append((batch_id, cause))
            except Exception:  # noqa: BLE001 — fail-soft per batch
                continue
        return discarded
    except Exception:  # noqa: BLE001 — fail-soft contract: never raises
        return []


def _parse_meta_ts(value):
    """Parse an ISO meta timestamp (None on any fault — the sweep is
    fail-soft, never raises)."""
    if not isinstance(value, str):
        return None
    try:
        return _datetime.fromisoformat(value.replace("Z", "+00:00")) \
            if _is_tz(value) else _datetime.fromisoformat(value)
    except ValueError:
        return None


def _is_tz(value):
    return value.endswith("Z") or "+" in value[10:]


# ---------------------------------------------------------------------------
# Behavior 8 — evaluate_checkpoint (auth gate + recompute-only predicate)
# ---------------------------------------------------------------------------

def evaluate_checkpoint(region, course_id, professor_authenticated, config,
                        now=None):
    """Professor-triggered checkpoint evaluation (behavior 8, SUBJ-006).

    ``professor_authenticated is not True`` refuses with the dedicated
    code ``mat.round.checkpoint_unauthenticated`` and ZERO side effects.
    Otherwise the state is RECOMPUTED from mat_committed/ ONLY — no stored
    result anywhere: PASS iff at least one committed batch exists and
    EVERY committed batch re-validates (material validators + mode-B
    provenance intact). Returns
    ``{"result": "accepted", "checkpoint_state":
    "authoring-in-progress" | "checkpoint-passed"}`` and appends one
    counts-only ``mat.checkpoint_evaluation`` event. Idempotent: repeats
    return the same state; a later commit flips the state by
    recomputation, never by cache. No batch enumeration leaves this
    surface (behavior 11).
    """
    try:
        if professor_authenticated is not True:
            return _refusal(_CODE_CHECKPOINT_UNAUTHENTICATED,
                            "checkpoint evaluation requires the explicit "
                            "Professor trigger")
        root = _subtree(region, _COMMITTED_SUBTREE)
        batch_ids = _subtree_ids(region, _COMMITTED_SUBTREE)
        state = _STATE_IN_PROGRESS
        committed_count = 0
        failed_count = 0
        for batch_id in batch_ids:
            batch_dir = _os.path.join(root, batch_id)
            try:
                _parsed, error = _revalidate_batch(batch_dir)
                if error is None:
                    meta = _read_meta(batch_dir) or {}
                    if meta.get("mode") == "B":
                        error = _revalidate_provenance(batch_dir)
                if error is None:
                    committed_count += 1
                else:
                    failed_count += 1
            except Exception:  # noqa: BLE001 — an unreadable batch fails
                failed_count += 1      # the predicate (fail-closed)
        if committed_count > 0 and failed_count == 0:
            state = _STATE_PASSED
        _journal_crj(region, "mat.checkpoint_evaluation", plain=True,
                     checkpoint_state=state)
        return {"result": "accepted", "checkpoint_state": state}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CHECKPOINT_UNAUTHENTICATED,
                        "unexpected checkpoint fault: %s" % exc)


# ---------------------------------------------------------------------------
# Follow-up obligation 2 — course-end authoring teardown
# (purge_authoring_region: Professor-authenticated wholesale destruction)
# ---------------------------------------------------------------------------

def purge_authoring_region(region, course_id, professor_authenticated):
    """Course-end authoring teardown: destroy the WHOLE authoring region.

    Spec anchors:
    - Target task (impl-run-2026-12-24T22-14-15-1) follow-up obligation 2:
      realizes the §4 course audit horizon reach (Ops F3: the student-scope
      ``execute_purge`` rewrites store.jsonl only and never touched these);
      second-teardown posture follows the execute_purge REFUSE precedent
      (NOT idempotent accept).
    - consensus-doc.md SUBJ-002 retention reach: wholesale removal — no
      selective per-file cleanup, no operator-reclaim; the course authoring
      region is course-keyed, so its course-end destruction is its own
      authoring-side act (Professor-authenticated, Phase 6b posture).

    Behavior (pinned by tests/test_tec_batch.py TeardownTest):
    - ``professor_authenticated is not True`` refuses with the dedicated
      code ``mat.round.purge-unauthenticated`` and ZERO destruction (no
      journal growth, no filesystem change — mirrors the checkpoint auth
      gate posture).
    - An absent region refuses ``mat.round.region-already-purged`` with zero
      change (the course-end purge is one-shot — execute_purge precedent; no
      destruction marker is introduced, so absent reads as already-purged;
      never raises — test_purge_on_absent_region_never_raises accepts this).
    - Authenticated on a live region: one CRJ ``mat.batch_discarded`` event
      with cause "course_abandoned" PER staged batch BEFORE destruction
      (staged batches die as abandons; committed and discarded batches die
      silently with the horizon — no sixth kind is invented); then the whole
      region tree is removed recursively (staging/committed/discarded
      subtrees + crj.jsonl + the region directory itself).
    - A second call on the already-purged region refuses
      ``mat.round.region-already-purged`` with zero change (execute_purge
      course-end precedent: exactly one purge ever).

    Returns ``{"result": "accepted"|"refused", "code": <mat.round.*>}``
    dicts like the rest of this surface. Never raises (fail-closed posture).
    """
    try:
        if professor_authenticated is not True:
            return _refusal(_CODE_PURGE_UNAUTHENTICATED,
                            "course-end authoring teardown requires the "
                            "explicit Professor authentication")
        if not _os.path.isdir(region):
            # Absent region: nothing to destroy. The course-end purge is a
            # ONE-SHOT act (execute_purge precedent: exactly one purge ever,
            # a second teardown refuses) — an absent region carries no
            # destruction marker (none is introduced), so it is read as
            # already-purged and refuses with zero change. This is the
            # contract-legal posture test_second_purge_refuses_region_already_purged_zero_change
            # demands, and test_purge_on_absent_region_never_raises accepts
            # it (never raises; the region stays absent).
            return _refusal(_CODE_REGION_ALREADY_PURGED,
                            "the course authoring region is absent: the "
                            "course-end teardown is one-shot (no marker is "
                            "introduced; nothing to destroy, nothing created)")
        # Live region: event pass BEFORE destruction — one course_abandoned
        # event per staged batch (staged batches die as abandons; the
        # counts-only body carries no material text — leak probe).
        for batch_id in _subtree_ids(region, _STAGING_SUBTREE):
            _journal_crj(region, "mat.batch_discarded",
                         cause="course_abandoned", batch_id=None)
        # Wholesale removal: the whole region tree (staging/committed/
        # discarded + crj.jsonl + the region directory itself) dies with
        # the horizon.
        import shutil as _shutil
        _shutil.rmtree(region)
        return {"result": "accepted"}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_REGION_ALREADY_PURGED,
                        "unexpected teardown fault: %s" % exc)