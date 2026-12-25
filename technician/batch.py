"""Material batch-commit primitive for Technician: the in-process authoring
surface (submit/commit/discard/rounds/sweep/checkpoint) plus the CRJ
(correction-round journal) substrate re-export.

Spec anchors (binding for this module):
- Target task (impl-run-2026-12-24T19-43-53-1) §"Binding API" + §"Behaviors"
  1–11 — the base contract implemented against.
- Target task (impl-run-2026-12-25T13-49-41-1) §Public surface + §Behaviors
  B1–B10 + AC 1–12 — the publish/promotion extension implemented against
  (landing, collision/supersession gate, checkpoint rebind, reconcile,
  pending-git re-presentation).
- sessions/sess-tec-material-publish-v2/consensus-doc.md D1–D6 + operator
  postures P1–P3 (2026-12-25): region-side manifest fixation, per-file
  atomic landing into the git-tracked materials/ sibling, mat_batches/
  as the committed home, mat_committed/ retired.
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
    = single atomic os.rename to the committed home or mat_discarded/;
    location IS terminal state; meta.json inside the batch dir (atomic
    replace); batch_id = UUID v4; supersession renames the single staged
    predecessor to discarded/ with cause "superseded"; no sixth
    "batch_committed" kind exists. (Publish postures P2/P3: the committed
    home is mat_batches/ and the landing extends the sequence — the
    rename-is-the-record rule survives.)
  * SUBJ-004 lazy piggyback auto-discard sweep, fail-soft; closed cause
    set; sentinel "pilot_placeholder" config posture (documented pilot
    values; integers override).
  * SUBJ-005 mode-B blocking provenance executes at the pre-commit
    validation gate — before any filesystem mutation; one missing
    disposition = whole-batch refusal.
  * SUBJ-006 checkpoint predicate: deterministic, idempotent, recomputed
    per invocation (no stored result, no cache); two-valued state;
    Professor-explicit trigger. (B8 rebind: the recomputation source is
    the published materials/ tree + mat_batches/ provenance — never
    mat_committed/, which is retired.)
- docs/spec/material-authoring-contract/index.md 0.5.0 §2–§6 and
  docs/spec/material-format/index.md 0.3.0 §6 (collision refusal norm;
  name derivation is implementation), docs/spec/technician-contract/
  index.md 0.2.0 §6 (CRJ substrate, namespace registration) as normative
  context.
- Material validators are REUSED from technician.material (parse_material /
  validate_files) — never forked.

Layout (everything under one caller-supplied course authoring region — one
filesystem, so os.rename atomicity holds; the region is course-keyed):

    <region>/crj.jsonl                       — per-course CRJ chain (JSONL)
    <region>/mat_staging/<batch_id>/         — the one staged batch
    <region>/mat_batches/<batch_id>/         — committed batch home (meta.json
                                               + manifest.json; material bytes
                                               have landed into materials/)
    <region>/mat_discarded/<batch_id>/       — discarded batches (terminal)
    <sibling-of-region>/materials/           — the published, git-tracked
                                               canonical material tree (the
                                               landing target; the sibling
                                               derivation honors the pilot
                                               layout when the materials_dir
                                               keyword is omitted)

Terminal transitions are single atomic os.rename calls; a rename whose
target already exists refuses fail-closed (never overwrite). meta.json is
written by atomic replacement (temp + os.replace) and never encodes a
terminal/commit boundary. The commit itself writes NO CRJ entry — commit
visibility is the directory location itself (five-class enumeration is
closed).

Publish/promotion extension (target task impl-run-2026-12-25T13-49-41-1,
consensus sess-tec-material-publish-v2 postures P2/P3 + behaviors B1–B10):
commit is now a SEQUENCE (B2): staging gates -> atomic rename staging ->
mat_batches/ -> per-file atomic landing of the gate-validated bytes into
materials/<topic-slug>.md (B1: temp file INSIDE materials_dir + fsync +
os.replace, so a crash never publishes a torn file) -> manifest.json write
(atomic replace: per-slug sha256 digests + supersession mode + landed_at)
-> best-effort removal of the batch dir's .md bytes -> meta fixation
"pending". A re-invocation on a pending batch idempotently completes the
landing (B3); a fixation-"fixed" batch is an accepted no-op. The collision
gate (B4) refuses within-batch duplicate slugs and cross-batch differing
bytes under the closed code mat.round.collision; contents["supersession"]
is the closed enum refuse (default)/replace (B5). Every dict-shaped
accepted result re-presents "pending_git_commit": the number of manifest
files across all pending batches (B6); reconcile_fixation (B7) is the
disk-derived closer of the landed-not-committed window. evaluate_checkpoint
(B8) recomputes PASS from the published materials/ tree + mode-B
provenance over mat_batches/; mat_committed/ is retired and NEVER read.
The Technician never invokes git: the external flow executor commits and
then calls reconcile_fixation (consensus R6).

Public surface (pinned by tests/test_tec_batch.py + tests/test_tec_batch_publish.py):
- ``submit_batch(region, course_id, contents, config, now=None) -> dict``
- ``commit_batch(region, course_id, batch_id, config, now=None,
  materials_dir=None) -> dict``
- ``discard_batch(region, course_id, batch_id, cause, config=None,
  now=None) -> dict``
- ``record_correction_round(region, course_id, batch_id,
  error_class_counts, config, now=None) -> dict``
- ``sweep_abandoned(region, course_id, config, now=None) ->
  list[(batch_id, cause)]``
- ``evaluate_checkpoint(region, course_id, professor_authenticated,
  config, now=None, materials_dir=None) -> dict``
- ``validate_batch_config(config) -> list[{"code", "message"}]``
- ``reconcile_fixation(region, materials_dir=None) -> dict``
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
import hashlib as _hashlib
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
           "reconcile_fixation", "record_correction_round", "submit_batch",
           "sweep_abandoned", "validate_batch_config"]

# ---------------------------------------------------------------------------
# Layout constants (SUBJ-003 + publish postures P2/P3): the mat_ prefix
# avoids collision with existing artifacts and aligns with the mat.round.*
# namespace; the sibling subtrees keep backup-by-subtree trivial. The chain
# file name is the per-course CRJ carrier (SUBJ-002 binding: per-course
# identity). mat_batches/ is the committed-batch HOME (meta.json +
# manifest.json only, postures P2/P3); mat_committed/ is RETIRED — the
# constant is kept for the never-created guard posture only.
# ---------------------------------------------------------------------------

_CRJ_CHAIN_NAME = "crj.jsonl"
_STAGING_SUBTREE = "mat_staging"
_COMMITTED_SUBTREE = "mat_committed"
_BATCHES_SUBTREE = "mat_batches"
_DISCARDED_SUBTREE = "mat_discarded"
_META_NAME = "meta.json"
# Publish-cycle structural names (target-task zero-literals posture): the
# region-side fixation record, the published material tree base name (the
# sibling derivation of the materials_dir keyword), the fixation states and
# the supersession closed enum. The manifest KEYS (files/supersession/
# landed_at) are structural field names of the record body, declared here
# alongside the state literals they carry.
_MANIFEST_NAME = "manifest.json"
_MATERIALS_BASENAME = "materials"
_FILES_KEY = "files"
_SUPERSESSION_KEY = "supersession"
_LANDED_AT_KEY = "landed_at"
_FIXATION_KEY = "fixation"
_FIXATION_PENDING = "pending"
_FIXATION_FIXED = "fixed"
_SUPERSESSION_REFUSE = "refuse"
_SUPERSESSION_REPLACE = "replace"
_SUPERSESSION_MODES = (_SUPERSESSION_REFUSE, _SUPERSESSION_REPLACE)
# B6 re-presentation key: the landed-not-committed window count carried on
# every dict-shaped accepted result.
_KEY_PENDING_GIT_COMMIT = "pending_git_commit"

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
# B4 collision refusal (material-format 0.3.0 §6 collision-refusal norm;
# namespace stays mat.round.*, CRJ-legal mat.* prefix for the journal).
_CODE_COLLISION = "mat.round.collision"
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
# Publish/promotion helpers (target task impl-run-2026-12-25T13-49-41-1,
# behaviors B1–B9). The landing machinery lives here; the public verbs
# (submit/commit/checkpoint/reconcile) orchestrate over it.
# ---------------------------------------------------------------------------

class _BatchDefect(Exception):
    """Internal signal: one batch file carries a degenerate topic (its
    slug rule yields None). Carries the offending file's rel_path; the
    gate maps it to ``mat.round.validation-failed`` (B4)."""

    def __init__(self, rel_path):
        super(_BatchDefect, self).__init__(rel_path)
        self.rel_path = rel_path


def _materials_dir_for(region, materials_dir=None):
    """Resolve the published-materials directory (public-surface posture):
    the explicit keyword value wins; otherwise the sibling of the region
    directory named "materials" (pilot layout: <bundle>/.technician region,
    <bundle>/materials). Never created as a side effect — only the landing
    itself creates it (B1)."""
    if materials_dir is not None:
        return materials_dir
    return _os.path.join(_os.path.dirname(_os.path.abspath(region)),
                         _MATERIALS_BASENAME)


def _batch_home(region, batch_id):
    """Committed-batch home: <region>/mat_batches/<batch_id>/."""
    return _os.path.join(_subtree(region, _BATCHES_SUBTREE), batch_id)


def _read_md_texts(batch_dir):
    """{relative_path: text} for every .md file under one batch dir
    (recursive; material bytes carry at their staged relative paths).
    Raises on unreadable/undecodable bytes — the caller's gate posture
    decides."""
    files = {}
    for root, _dirnames, filenames in _os.walk(batch_dir):
        for name in filenames:
            if not name.endswith(".md"):
                continue
            full = _os.path.join(root, name)
            rel = _os.path.relpath(full, batch_dir)
            with open(full, encoding="utf-8") as fh:
                files[rel] = fh.read()
    return files


def _parse_batch_materials(files):
    """Parse one batch's material files through technician.material (the
    syntax layer only). Returns (rel_path -> ParsedMaterial,
    error_message_or_None). The cross-file semantic pass is deliberately
    NOT run here: the batch-internal slug gate (B4) must fire before any
    cross-file diagnostic can mask it (a planted within-batch duplicate
    carries the same shared names by construction)."""
    parsed = {}
    for rel_path in sorted(files):
        try:
            parsed[rel_path] = _material.parse_material(files[rel_path],
                                                        file=rel_path)
        except _material.MaterialSyntaxError as exc:
            return None, "material syntax failure in %r: %s" % (
                rel_path, exc)
    return parsed, None


def _cross_file_error(parsed_map):
    """Cross-file semantic validation pass over one parsed batch map
    (rel_path -> ParsedMaterial). Returns an error message or None."""
    if not parsed_map:
        return None
    diagnostics = _material.validate_files(list(parsed_map.values()))
    if diagnostics:
        first = diagnostics[0]
        return ("cross-file validation failure in %r: [%s] %s"
                % (first.file, first.rule, first.message))
    return None


def _batch_slug_map(files, parsed_map):
    """{rel_path: "<slug>.md"} for one batch's material files. ``parsed_map``
    is the rel_path-keyed map from ``_parse_batch_materials``. Raises
    ``_BatchDefect(rel_path)`` on a degenerate topic (``topic_filename``
    None — the caller maps it to ``mat.round.validation-failed``) and
    ``ValueError`` on within-batch duplicate slugs (B4(a) — the caller
    maps it to ``mat.round.collision``; the gate runs BEFORE the cross-
    file pass so a planted duplicate is never masked by the shared-name
    diagnostic)."""
    slug_map = {}
    seen = {}
    for rel_path in sorted(files):
        material = parsed_map.get(rel_path)
        filename = _material.topic_filename(
            material.topic if material is not None else None)
        if filename is None:
            raise _BatchDefect(rel_path)
        if filename in seen:
            raise ValueError("within-batch duplicate slug %r (files %r and "
                             "%r)" % (filename, seen[filename], rel_path))
        seen[filename] = rel_path
        slug_map[rel_path] = filename
    return slug_map


def _check_publish_collisions(materials_dir, texts, slug_map, supersession):
    """B4 collision gate (material-format 0.3.0 §6). Cross-batch check only:
    a published ``materials/<slug>.md`` whose bytes DIFFER from this batch's
    candidate is a collision (``mat.round.collision``) under the default
    "refuse" mode; identical bytes are NOT a collision (idempotent
    re-landing, B4(c)); mode "replace" bypasses this check (B5). Within-
    batch duplicates are handled by the caller's slug map (B4(a) — never
    bypassed). Zero FS mutation: the gate only reads."""
    if supersession == _SUPERSESSION_REPLACE:
        return None
    for rel_path in sorted(texts):
        slug = slug_map.get(rel_path)
        if slug is None:
            continue
        published = _os.path.join(materials_dir, slug)
        if not _os.path.isfile(published):
            continue
        with open(published, encoding="utf-8") as fh:
            current = fh.read()
        if current != texts[rel_path]:
            return ("published %r differs from the staged bytes under slug "
                    "%r (supersession mode %r refuses the overwrite)"
                    % (published, slug, supersession))
    return None


def _landing_entries(materials_dir):
    """[(slug, bytes)] for the whole published materials tree (recursive;
    the checkpoint's whole-tree validation input). Missing tree -> []."""
    entries = []
    if not _os.path.isdir(materials_dir):
        return entries
    for root, _dirnames, filenames in _os.walk(materials_dir):
        for name in filenames:
            if not name.endswith(".md"):
                continue
            full = _os.path.join(root, name)
            with open(full, "rb") as fh:
                entries.append((_os.path.relpath(full, materials_dir),
                                fh.read()))
    return entries


def _land_bytes(materials_dir, slug, data):
    """One atomic per-file landing (B1): the temp file is created INSIDE
    materials_dir (same filesystem as the target), flushed + fsynced, then
    os.replace'd — a crash at any point leaves only whole files, never a
    torn one. The directory itself is created (exist_ok) ONLY here, so
    materials/ never appears as a side effect of staging (B1). The temp is
    created under the slug's own basename so the landing is the ONLY
    os.replace targeting that name (meta/manifest writes never collide
    with the landing's crash simulation)."""
    _os.makedirs(materials_dir, exist_ok=True)
    target = _os.path.join(materials_dir, slug)
    fd, tmp_path = _tempfile.mkstemp(dir=materials_dir, prefix="." + slug,
                                     suffix=".tmp")
    try:
        with _os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, target)
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _text_digest(text):
    """sha256 hex of the UTF-8 encoding of one landed text (manifest
    digest — hex-only, the material text itself never rides reports)."""
    return _hashlib.sha256(text.encode("utf-8")).hexdigest()


def _write_manifest(batch_dir, manifest):
    """Atomic manifest.json write (temp + fsync + os.replace) into the
    committed batch home — the region-side fixation record (P2)."""
    payload = _canon.canon_json(manifest)
    fd, tmp_path = _tempfile.mkstemp(dir=batch_dir, prefix=".manifest-",
                                     suffix=".tmp")
    try:
        with _os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, _os.path.join(batch_dir, _MANIFEST_NAME))
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _read_manifest(batch_dir):
    """Parsed manifest.json of one batch dir (None when absent/foreign)."""
    path = _os.path.join(batch_dir, _MANIFEST_NAME)
    if not _os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            manifest = _json.load(fh)
    except (OSError, ValueError):
        return None
    return manifest if isinstance(manifest, dict) else None


def _strip_md_bytes(batch_dir):
    """Best-effort removal of the batch dir's .md bytes AFTER all files
    landed + the manifest is written (P3). Removal failure never breaks
    the commit (the landed bytes are whole; reconcile stays honest over a
    digest comparison)."""
    for root, _dirnames, filenames in _os.walk(batch_dir):
        for name in filenames:
            if not name.endswith(".md"):
                continue
            try:
                _os.unlink(_os.path.join(root, name))
            except OSError:
                pass


def _supersession_of(contents):
    """B5 supersession mode for one contents dict: the closed enum value
    verbatim when present, the default "refuse" when the key is absent;
    anything else returns an error message (the caller refuses
    ``mat.round.contents-invalid`` with zero FS growth)."""
    if "supersession" not in contents:
        return _SUPERSESSION_REFUSE, None
    value = contents["supersession"]
    if not isinstance(value, str) or value not in _SUPERSESSION_MODES:
        return None, ("contents.supersession must be one of %s"
                      % "/".join(_SUPERSESSION_MODES))
    return value, None


def _revalidate_published_materials(materials_dir):
    """Whole-tree revalidation of the published materials/ (B8): every
    *.md file under the tree re-parses and the cross-file pass runs over
    the whole set. Returns True when at least one file exists and ZERO
    failures occurred (fail-closed: any fault is a failure)."""
    try:
        entries = _landing_entries(materials_dir)
        if not entries:
            return False
        parsed = []
        for _slug, data in entries:
            parsed.append(_material.parse_material(data.decode("utf-8")))
        return not _material.validate_files(parsed)
    except Exception:  # noqa: BLE001 — any fault fails the predicate
        return False


def _pending_git_commit_count(region):
    """B6 count: number of manifest files across ALL batches in
    mat_batches/ whose fixation is "pending". A corrupt/unreadable manifest
    or meta is counted through the fail-closed posture (its file count
    stays 0 — the digest reconciliation closes those windows)."""
    total = 0
    for batch_id in _subtree_ids(region, _BATCHES_SUBTREE):
        home = _batch_home(region, batch_id)
        try:
            meta = _read_meta(home) or {}
            if meta.get(_FIXATION_KEY) != _FIXATION_PENDING:
                continue
            manifest = _read_manifest(home) or {}
            files = manifest.get(_FILES_KEY)
            if isinstance(files, dict):
                total += len(files)
        except Exception:  # noqa: BLE001 — fail-closed count contribution
            continue
    return total


def _accepted_with_pending(result, region):
    """Attach the B6 re-presentation key to one dict-shaped accepted
    result (refusals never carry it)."""
    result[_KEY_PENDING_GIT_COMMIT] = _pending_git_commit_count(region)
    return result


def _settle_crash_tail(home, materials_dir):
    """B7 crash-tail completion for one pending batch WITHOUT a manifest:
    re-land every byte the batch dir still carries, write the manifest,
    remove the batch-dir bytes, flip the meta fixation to "pending" (the
    crash hit before the flip — the window is recorded now) — and STAY
    pending (the git window is still open). Raises on fault (the caller's
    per-batch guard holds the batch pending)."""
    texts = _read_md_texts(home)
    parsed_map, error = _parse_batch_materials(texts)
    if error is not None:
        raise ValueError(error)
    slug_map = _batch_slug_map(texts, parsed_map)
    manifest = {_FILES_KEY: {}, _SUPERSESSION_KEY: _SUPERSESSION_REFUSE,
                _LANDED_AT_KEY: _iso_ts(None)}
    for rel_path in sorted(texts):
        slug = slug_map[rel_path]
        data = texts[rel_path].encode("utf-8")
        _land_bytes(materials_dir, slug, data)
        manifest[_FILES_KEY][slug] = _text_digest(texts[rel_path])
    _write_manifest(home, manifest)
    _strip_md_bytes(home)
    meta = _read_meta(home) or {}
    meta[_FIXATION_KEY] = _FIXATION_PENDING
    _write_meta(home, meta)


def _reconcile_one_batch(region, batch_id, materials_dir, home):
    """Per-batch reconcile step (B7). Returns (state, flipped): state is
    the batch's fixation after the step ("fixed"/"pending"), flipped is
    True when THIS call moved the fixation pending -> fixed (an
    already-fixed batch is a skip, never a re-count — idempotency). Never
    raises: the caller guards per batch."""
    meta = _read_meta(home)
    if meta is None:
        return _FIXATION_PENDING, False   # corrupt/absent: stays pending
    if meta.get(_FIXATION_KEY) == _FIXATION_FIXED:
        return _FIXATION_FIXED, False     # already closed: skip
    manifest = _read_manifest(home)
    if manifest is None:
        # Crash tail: no manifest. A pending fixation (or none — the crash
        # hit before the fixation flip) with bytes still in the batch dir
        # is re-landed from those bytes and stays pending.
        try:
            _settle_crash_tail(home, materials_dir)
        except Exception:  # noqa: BLE001 — honest: stays pending
            return _FIXATION_PENDING, False
        return _FIXATION_PENDING, False
    files = manifest.get(_FILES_KEY)
    if not isinstance(files, dict) or not files:
        return _FIXATION_PENDING, False
    try:
        for slug, digest in sorted(files.items()):
            published = _os.path.join(materials_dir, slug)
            if not _os.path.isfile(published):
                return _FIXATION_PENDING, False
            with open(published, encoding="utf-8") as fh:
                if _text_digest(fh.read()) != digest:
                    return _FIXATION_PENDING, False
    except Exception:  # noqa: BLE001 — unreadable bytes: honest pending
        return _FIXATION_PENDING, False
    meta[_FIXATION_KEY] = _FIXATION_FIXED
    _write_meta(home, meta)
    return _FIXATION_FIXED, True


# ---------------------------------------------------------------------------
# Behavior 1–2 — submit_batch
# ---------------------------------------------------------------------------

def submit_batch(region, course_id, contents, config, now=None):
    """Validate-and-stage one material batch (behavior 1–3).

    Pre-validation runs BEFORE any filesystem mutation (SUBJ-005): a
    refusal creates ZERO staging directories and journals one counts-only
    ``mat.rejection`` event carrying the namespaced code. The gates now
    additionally carry the publish-cycle checks (target task B4/B5): the
    contents.supersession closed enum (malformed mode refuses
    ``mat.round.contents-invalid`` zero-growth), the derived slug map
    (degenerate topic -> ``mat.round.validation-failed``), the within-batch
    duplicate-slug refusal (``mat.round.collision`` — B4(a), never
    bypassed even under "replace") and the cross-batch collision refusal
    against the published materials tree (B4(b), bypassed only by the
    explicit "replace" mode). An accepted submit supersedes any staged
    predecessor first (atomic rename to discarded/ + cause "superseded"
    event — SUBJ-003), then stages the new batch under a fresh UUID v4 id
    with its material files and meta.json. Committed batches are never
    superseded. ``course_id`` scopes the authoring region's identity; the
    region directory itself carries the batches. Returns
    ``{"result": "accepted", "batch_id": <uuid v4>,
    "pending_git_commit": <int>}`` or
    ``{"result": "refused", "code": <mat.round.*>}`` (refusals never carry
    the pending count — B6).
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
        supersession, mode_error = _supersession_of(contents)
        if mode_error is not None:
            return _reject(region, _CODE_CONTENTS_INVALID, mode_error, now)
        # Publish-cycle gates (B4/B5): syntax parse -> slug derivation +
        # within-batch duplicate refusal -> cross-batch collision refusal
        # -> cross-file semantic pass, all BEFORE any FS mutation (zero
        # staging growth on refusal). The batch-internal slug gate runs
        # BEFORE the cross-file pass so a planted within-batch duplicate
        # (same topic -> same shared names) is reported as the collision
        # it is, never masked by the course-wide name diagnostic.
        files = contents.get("files") or {}
        parsed_map, material_error = _parse_batch_materials(files)
        if material_error:
            return _reject(region, _CODE_VALIDATION_FAILED,
                           material_error, now)
        try:
            slug_map = _batch_slug_map(files, parsed_map)
        except _BatchDefect as defect:
            return _reject(region, _CODE_VALIDATION_FAILED,
                           "material topic in %r yields no slug "
                           "(degenerate topic — the slug rule is closed)"
                           % defect.rel_path, now)
        except ValueError as exc:
            return _reject(region, _CODE_COLLISION, str(exc), now)
        cross_error = _cross_file_error(parsed_map)
        if cross_error:
            return _reject(region, _CODE_VALIDATION_FAILED, cross_error, now)
        collision = _check_publish_collisions(
            _materials_dir_for(region), files, slug_map, supersession)
        if collision is not None:
            return _reject(region, _CODE_COLLISION, collision, now)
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
            _SUPERSESSION_KEY: supersession,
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
        return _accepted_with_pending(
            {"result": "accepted", "batch_id": batch_id}, region)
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

def commit_batch(region, course_id, batch_id, config, now=None,
                 materials_dir=None):
    """Revalidate, then commit through the publish sequence (B2).

    The batch must exist under mat_staging/ or mat_batches/ (absent from
    BOTH -> ``mat.round.batch-not-found``). A batch wholly in mat_batches/
    is an idempotent completion (B3): fixation "fixed" -> accepted with
    ZERO filesystem change; fixation "pending" -> the landing completes
    (re-land of every byte-bearing file + manifest, atomic replace, same
    bytes) with no CRJ re-write and no state churn.

    Fresh staged commits run the full sequence: staging gates (material
    revalidation + mode-B provenance + the collision/slug gates, SUBJ-005
    posture — before any mutation) -> ONE atomic os.rename staging ->
    mat_batches/<id>/ -> per-file atomic landing into materials/ (B1:
    temp file INSIDE materials_dir + flush + fsync + os.replace; the
    directory is created only by the landing itself) -> manifest.json
    write (atomic replace: per-slug sha256 digests + the verbatim
    supersession mode + landed_at) -> best-effort removal of the batch
    dir's .md bytes -> meta fixation "pending". A pre-existing
    mat_batches/<batch_id>/ target refuses fail-closed
    (``mat.round.commit-target-exists``, never overwrite, staging
    untouched). NO CRJ commit event is ever written — the five-class
    enumeration is closed and the directory location IS the system of
    record; after any crash point the batch is either wholly in staging
    or wholly in mat_batches/ (completion is idempotent).
    ``mat_committed/`` is retired and NEVER created.

    Returns ``{"result": "accepted", "batch_id": <uuid v4>,
    "pending_git_commit": <int>}`` or
    ``{"result": "refused", "code": <mat.round.*>}``.
    """
    try:
        config_errors = validate_batch_config(config)
        if config_errors:
            return _refusal(_CODE_CONFIG_INVALID,
                            config_errors[0]["message"])
        materials = _materials_dir_for(region, materials_dir)
        home = _batch_home(region, batch_id)
        if _os.path.isdir(home):
            # B2 fail-closed: a pre-existing mat_batches/<id>/ target that
            # is NOT a genuine batch home (no meta.json — planted/foreign
            # content) refuses; never overwrite.
            if _read_meta(home) is None:
                return _refusal(_CODE_COMMIT_TARGET_EXISTS,
                                "commit target already exists: %r (fail-closed, "
                                "never overwrite)" % home)
            # B3 idempotent re-run: completion of a landed batch.
            return _complete_committed(region, home, batch_id, materials)
        staging_dir = _os.path.join(_subtree(region, _STAGING_SUBTREE),
                                    batch_id)
        if not _os.path.isdir(staging_dir):
            return _refusal(_CODE_BATCH_NOT_FOUND,
                            "no staged batch %r in this region" % batch_id)
        parsed_map, material_error = _revalidate_batch(staging_dir)
        if material_error:
            return _refusal(_CODE_VALIDATION_FAILED, material_error)
        meta = _read_meta(staging_dir) or {}
        if meta.get("mode") == "B":
            provenance_error = _revalidate_provenance(staging_dir)
            if provenance_error:
                return _refusal(_CODE_PROVENANCE_MISSING,
                                provenance_error)
        # Publish-cycle gates at the commit (B4): slug derivation + the
        # within-batch duplicate refusal run BEFORE the cross-file pass
        # (a planted duplicate is the collision it is, never masked by the
        # shared-name diagnostic); then the cross-batch collision refusal
        # against the published tree. Refusal leaves staging
        # byte-untouched and materials/ never grows.
        files = _read_md_texts(staging_dir)
        try:
            slug_map = _batch_slug_map(files, parsed_map)
        except _BatchDefect as defect:
            return _refusal(_CODE_VALIDATION_FAILED,
                            "material topic in %r yields no slug "
                            "(degenerate topic — the slug rule is closed)"
                            % defect.rel_path)
        except ValueError as exc:
            return _refusal(_CODE_COLLISION, str(exc))
        cross_error = _cross_file_error(parsed_map)
        if cross_error:
            return _refusal(_CODE_VALIDATION_FAILED, cross_error)
        supersession = meta.get(_SUPERSESSION_KEY)
        if not isinstance(supersession, str) \
                or supersession not in _SUPERSESSION_MODES:
            supersession = _SUPERSESSION_REFUSE
        collision = _check_publish_collisions(materials, files, slug_map,
                                              supersession)
        if collision is not None:
            return _refusal(_CODE_COLLISION, collision)
        # -- accepted: the B2 sequence starts (location is the record) ----
        batches_root = _subtree(region, _BATCHES_SUBTREE)
        _os.makedirs(batches_root, exist_ok=True)
        try:
            _atomic_rename(staging_dir, home)
        except FileExistsError:
            return _refusal(_CODE_COMMIT_TARGET_EXISTS,
                            "commit target already exists: %r (fail-closed, "
                            "never overwrite)" % home)
        try:
            _land_and_record(home, files, slug_map, supersession,
                             _iso_ts(now), materials)
        except Exception:  # noqa: BLE001 — crash tail: the batch is wholly
            pass           # in mat_batches/; re-invocation completes it (B3)
        return _accepted_with_pending(
            {"result": "accepted", "batch_id": batch_id}, region)
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_COMMIT_TARGET_EXISTS,
                        "unexpected commit fault: %s" % exc)


def _revalidate_batch(batch_dir):
    """Material revalidation of one staged/committed directory through the
    technician.material syntax layer (the commit gate; the publish-cycle
    slug/collision gates and the cross-file pass are orchestrated by the
    caller around it). Returns (rel_path -> ParsedMaterial,
    error_or_None)."""
    try:
        files = _read_md_texts(batch_dir)
    except (OSError, UnicodeDecodeError) as exc:
        return None, "unreadable material file in %r: %s" % (batch_dir, exc)
    if not files:
        return None, "batch directory carries no material files"
    return _parse_batch_materials(files)


def _land_and_record(home, files, slug_map, supersession, landed_at,
                     materials):
    """The B2 landing tail, once the batch dir sits in mat_batches/:
    per-file atomic landings into materials/ (sorted rel_path order —
    deterministic), the manifest.json write (atomic replace), the
    best-effort removal of the batch-dir .md bytes and the meta fixation
    flip to "pending". Any fault before the fixation flip leaves a
    crash-tail batch (wholly in mat_batches/, idempotent completion on
    re-invocation, B3)."""
    digests = {}
    for rel_path in sorted(files):
        slug = slug_map[rel_path]
        _land_bytes(materials, slug, files[rel_path].encode("utf-8"))
        digests[slug] = _text_digest(files[rel_path])
    _write_manifest(home, {_FILES_KEY: digests,
                           _SUPERSESSION_KEY: supersession,
                           _LANDED_AT_KEY: landed_at})
    _strip_md_bytes(home)
    meta = _read_meta(home) or {}
    meta[_FIXATION_KEY] = _FIXATION_PENDING
    _write_meta(home, meta)


def _complete_committed(region, home, batch_id, materials):
    """B3 idempotent completion of a batch wholly in mat_batches/.
    Fixation "fixed" -> accepted no-op (zero FS change); fixation
    "pending" -> re-land every byte-bearing file (atomic replace, same
    bytes), rewrite the manifest, remove the bytes; a batch dir carrying
    neither bytes nor manifest simply re-flips the fixation. Never writes
    a CRJ entry (no state churn)."""
    meta = _read_meta(home) or {}
    if meta.get(_FIXATION_KEY) == _FIXATION_FIXED:
        return _accepted_with_pending(
            {"result": "accepted", "batch_id": batch_id}, region)
    texts = _read_md_texts(home)
    if texts:
        parsed_map, error = _parse_batch_materials(texts)
        if error is not None:
            return _refusal(_CODE_VALIDATION_FAILED, error)
        try:
            slug_map = _batch_slug_map(texts, parsed_map)
        except _BatchDefect as defect:
            return _refusal(_CODE_VALIDATION_FAILED,
                            "material topic in %r yields no slug "
                            "(degenerate topic — the slug rule is closed)"
                            % defect.rel_path)
        except ValueError as exc:
            return _refusal(_CODE_COLLISION, str(exc))
        supersession = meta.get(_SUPERSESSION_KEY)
        if not isinstance(supersession, str) \
                or supersession not in _SUPERSESSION_MODES:
            supersession = _SUPERSESSION_REFUSE
        _land_and_record(home, texts, slug_map, supersession,
                         _iso_ts(None), materials)
    else:
        # No bytes left: the landing completed earlier (or nothing was
        # ever staged here) — close the window on the recorded fixation.
        meta[_FIXATION_KEY] = _FIXATION_PENDING
        _write_meta(home, meta)
    return _accepted_with_pending(
        {"result": "accepted", "batch_id": batch_id}, region)


def _revalidate_provenance(batch_dir):
    """Mode-B blocking-provenance re-check at the commit gate AND the
    checkpoint predicate (B8): every atom registered in meta carries a
    legal provenance entry (SUBJ-005 — the gate runs alongside
    parse/validate BEFORE the rename). A mode-B batch WITHOUT a declared
    provenance set fails (the committed home must keep the full set —
    "provenance intact"); a non-mode-B batch is outside this check."""
    meta = _read_meta(batch_dir)
    if meta is None:
        # Unreadable/foreign meta: fail closed (the checkpoint predicate
        # over a committed home must see the defect).
        return "batch meta is unreadable"
    if meta.get("mode") != "B":
        return None            # not a mode-B batch: nothing to re-check
    declared = meta.get("provenance")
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
        return _accepted_with_pending(
            {"result": "accepted", "batch_id": batch_id,
             "cause": cause}, region)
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
            return _accepted_with_pending(
                {"result": "accepted", "batch_id": batch_id,
                 "discarded": True, "cause": "correction_round_cap"}, region)
        return _accepted_with_pending(
            {"result": "accepted", "batch_id": batch_id,
             "discarded": False, "rounds": rounds}, region)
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
# Behavior 8 — evaluate_checkpoint (auth gate + recompute-only predicate,
# rebound to the published materials/ tree — target task B8)
# ---------------------------------------------------------------------------

def evaluate_checkpoint(region, course_id, professor_authenticated, config,
                        now=None, materials_dir=None):
    """Professor-triggered checkpoint evaluation (behavior 8, SUBJ-006,
    B8 rebind).

    ``professor_authenticated is not True`` refuses with the dedicated
    code ``mat.round.checkpoint_unauthenticated`` and ZERO side effects.
    Otherwise the state is RECOMPUTED — no stored result anywhere: PASS iff
    (i) ``materials_dir`` carries ≥1 published ``.md`` file, (ii) EVERY
    published file re-validates through the material validators (whole-
    tree cross-file pass; a malformed published file flips PASS back —
    the predicate is fail-closed over the consumed artifact), and (iii)
    every mode-B batch recorded in mat_batches/ still carries intact
    provenance (``_revalidate_provenance`` over the batch home's meta).
    ``mat_committed/`` is retired and NEVER read. Returns
    ``{"result": "accepted", "checkpoint_state":
    "authoring-in-progress" | "checkpoint-passed", "pending_git_commit":
    <int>}`` (B6 re-presentation) and appends one counts-only
    ``mat.checkpoint_evaluation`` event. Idempotent: repeats return the
    same state; a later commit flips the state by recomputation, never by
    cache. No batch enumeration leaves this surface (behavior 11).
    """
    try:
        if professor_authenticated is not True:
            return _refusal(_CODE_CHECKPOINT_UNAUTHENTICATED,
                            "checkpoint evaluation requires the explicit "
                            "Professor trigger")
        materials = _materials_dir_for(region, materials_dir)
        ok = _revalidate_published_materials(materials)
        if ok:
            for batch_id in _subtree_ids(region, _BATCHES_SUBTREE):
                home = _batch_home(region, batch_id)
                try:
                    meta = _read_meta(home) or {}
                    if meta.get("mode") == "B" \
                            and _revalidate_provenance(home) is not None:
                        ok = False
                        break
                except Exception:  # noqa: BLE001 — unreadable batch fails
                    ok = False      # the predicate (fail-closed)
                    break
        state = _STATE_PASSED if ok else _STATE_IN_PROGRESS
        _journal_crj(region, "mat.checkpoint_evaluation", plain=True,
                     checkpoint_state=state)
        return _accepted_with_pending(
            {"result": "accepted", "checkpoint_state": state}, region)
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CHECKPOINT_UNAUTHENTICATED,
                        "unexpected checkpoint fault: %s" % exc)


# ---------------------------------------------------------------------------
# Behavior B7 — reconcile_fixation (disk-derived closer of the landed-not-
# committed window; never touches git — the Technician never invokes git,
# consensus R6)
# ---------------------------------------------------------------------------

def reconcile_fixation(region, materials_dir=None):
    """Close the landed-not-committed window without git (P2/B7).

    Called by the external flow executor after ``git add materials/ &&
    git commit``. For each batch in mat_batches/: fixation "fixed" ->
    skip; fixation "pending" with a present manifest whose EVERY digest
    matches the file in ``materials_dir`` -> flip the meta fixation to
    "fixed" (atomic meta replace) and count into ``fixed_batches``;
    otherwise stay pending honestly (missing file / digest divergence —
    bytes not landed or tampered) -> ``still_pending_batches``. Crash
    tails complete: a pending batch WITHOUT a manifest whose bytes still
    sit in the batch dir is (re-)landed, its manifest written, the bytes
    removed, and it STAYS pending (the git window is still open).

    Idempotent: a second call fixes 0 and changes nothing byte-identical.
    Never raises (per-batch guards + the catch-all posture); batch ids
    NEVER enter the return. Unexpected fault -> refuse dict with
    ``mat.round.contents-invalid`` (the surface catch-all — no new code).

    Returns ``{"result": "accepted", "fixed_batches": <int>,
    "still_pending_batches": <int>, "pending_git_commit": <int>}``.
    """
    try:
        materials = _materials_dir_for(region, materials_dir)
        fixed = 0
        pending = 0
        for batch_id in _subtree_ids(region, _BATCHES_SUBTREE):
            home = _batch_home(region, batch_id)
            try:
                state, flipped = _reconcile_one_batch(region, batch_id,
                                                      materials, home)
            except Exception:  # noqa: BLE001 — per-batch guard: never
                state, flipped = _FIXATION_PENDING, False
            if flipped:
                fixed += 1
            elif state == _FIXATION_PENDING:
                pending += 1
        return {"result": "accepted", "fixed_batches": fixed,
                "still_pending_batches": pending,
                _KEY_PENDING_GIT_COMMIT: _pending_git_commit_count(region)}
    except Exception as exc:  # noqa: BLE001 — fail-closed across surface
        return _refusal(_CODE_CONTENTS_INVALID,
                        "unexpected reconcile fault: %s" % exc)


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