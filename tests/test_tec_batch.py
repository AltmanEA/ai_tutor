"""Behavioral tests for the material batch-commit primitive (technician/batch.py
+ the CRJ substrate additions in technician/journal.py).

Spec anchors (binding for this suite):
- Target task (impl-run-2026-12-24T19-43-53-1) §"Binding API" + §"Behaviors"
  (11 items) — the contract implemented against.
- sessions/sess-tec-impl-batch-decisions/consensus-doc.md SUBJ-001…SUBJ-006
  (transport = option (c) pure in-process API; CRJ carrier per-course;
  ordering directory-rename-first; counts-only enforcement; dedicated
  mat.round.checkpoint_unauthenticated; sentinel config posture).
- docs/spec/material-authoring-contract/index.md §2–§6 and
  docs/spec/technician-contract/index.md 0.2.0 §6 (CRJ substrate, namespace
  registration) as normative context.

Import convention: every name imports from `technician.batch` at module
import time; against the pre-implementation tree this suite fails with
ModuleNotFoundError — the expected red baseline (anti-reversed-TDD). The
`tests` package is a plain directory (unittest discovery namespace), so no
__init__.py shim is created here.

CrjChain / CRJ_KINDS are expected on the technician.batch surface: the
frozen tests/test_tec_gates.py surface test pins technician.journal's PUBLIC
namespace to exactly the five pre-existing names, and that suite is
read-only here — so the CRJ additions must re-export through batch.py to
keep the regression green (target task: "must not alter existing CjChain/SAJ
behavior or existing tests' expectations").

Behavior coverage map (target-task §Behaviors):
  1  submit accepted            -> SubmitAcceptTest
  2  submit refused             -> SubmitRefusalTest
  3  supersession               -> SupersessionTest
  4  commit (incl. fail-closed) -> CommitTest
  5  discard / closed causes    -> DiscardTest (+ SweepTest causes)
  6  correction rounds          -> CorrectionRoundTest
  7  sweep (fail-soft)          -> SweepTest
  8  checkpoint                 -> CheckpointTest
  9  config / sentinels         -> ConfigValidationTest
 10  CRJ substrate              -> CrjSubstrateTest
 11  consumer blindness         -> ConsumerBlindnessSurfaceTest
plus the acceptance leak probe -> LeakProbeTest.
"""
import json
import os
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta

# Existing surface must stay green (regression anchor for the CRJ additions).
from technician.journal import CjChain

# New surface — absent before implementation (expected red baseline).
from technician.batch import (CRJ_KINDS, CrjChain, commit_batch,
                              discard_batch, evaluate_checkpoint,
                              record_correction_round, submit_batch,
                              sweep_abandoned, validate_batch_config)

# ---------------------------------------------------------------------------
# Deterministic time (role prompt: constant datetimes injected via now=;
# sleeping is forbidden).
# ---------------------------------------------------------------------------

NOW = datetime(2026, 1, 1, 12, 0, 0)
LATER = NOW + timedelta(hours=1)
T_PLUS_50S = NOW + timedelta(seconds=50)
T_PLUS_150S = NOW + timedelta(seconds=150)
T_PLUS_604799S = NOW + timedelta(seconds=604799)
T_PLUS_604801S = NOW + timedelta(seconds=604801)

# Closed auto-discard cause set (target-task behavior 5).
CLOSED_CAUSES = ("correction_round_cap", "operational_timeout", "superseded",
                 "course_abandoned", "renegotiation_cap_reached")

# Documented pilot values for the "pilot_placeholder" sentinel (behavior 9).
PILOT_ROUND_CAP = 3
PILOT_TIMEOUT_SECONDS = 604800

SENTINEL = "pilot_placeholder"

COURSE = "course-batch-1"


# ---------------------------------------------------------------------------
# Material fixtures — valid documents in the technician.material format.
# ---------------------------------------------------------------------------

FRONTMATTER_OK = "---\nformat_version: 1.0.0\n---\n"
TOPIC_HEADER = "# Тема курса\n\n## Сегмент\n\n"
TOPIC_HEADER_2 = "# Вторая тема\n\n## Сегмент\n\n"
DEF_ALPHA = "**Алгебра** — наука о структурах и операциях над ними.\n"
DEF_BETA = "**Геометрия** — наука о пространствах и формах.\n"

VALID_DOC_1 = FRONTMATTER_OK + TOPIC_HEADER + DEF_ALPHA
# Mechanical update (publish cycle): VALID_DOC_2 carries its OWN topic —
# the landing gate derives file names from the topic, so a two-file batch
# (a.md=DOC_1, b.md=DOC_2) must not collide within-batch.
VALID_DOC_2 = FRONTMATTER_OK + TOPIC_HEADER_2 + DEF_BETA

# Syntactically invalid material (no frontmatter) — refusal paths.
BAD_DOC = "Это просто текст без frontmatter и темы.\n"

# Leak-probe token planted in material body text (must never reach the CRJ).
LEAK_PROBE_TOKEN = "LEAKPROBE-UNIQUE-TOKEN-9931"
PROBE_DOC = (FRONTMATTER_OK + TOPIC_HEADER
             + "**Функция** — %s описание внутри тела материала.\n"
             % LEAK_PROBE_TOKEN)


def make_contents(mode="A", files=None, atoms=None, provenance=None,
                  plan_version_seq=None, renegotiation_rounds=None):
    """Build a contents dict per the binding API contract.

    ``atoms`` is a list of atom identifier strings; ``provenance`` maps each
    atom id to its blocking set {source_identity, foreign_link_disposition}
    (mode B requires the full set for every atom).
    """
    if files is None:
        files = {"lecture.md": VALID_DOC_1}
    if atoms is None:
        atoms = ["atom-alpha", "atom-beta"]
    contents = {"mode": mode, "files": files, "atoms": atoms}
    if mode == "B":
        if provenance is None:
            provenance = full_provenance(atoms)
        contents["provenance"] = provenance
        if plan_version_seq is not None:
            contents["plan_version_seq"] = plan_version_seq
        if renegotiation_rounds is not None:
            contents["renegotiation_rounds"] = renegotiation_rounds
    return contents


def full_provenance(atoms):
    """Complete blocking provenance set: every atom gets a legal entry."""
    return {atom_id: {"source_identity": "source-%s" % atom_id,
                      "foreign_link_disposition": "linked"}
            for atom_id in atoms}


def make_config(cap=2, timeout=3600, reneg=2):
    """Flat config dict with the three recognized mat.batch.* keys."""
    return {"mat.batch.correction_round_cap": cap,
            "mat.batch.operational_timeout_seconds": timeout,
            "mat.batch.renegotiation_cap": reneg}


# ---------------------------------------------------------------------------
# Filesystem / CRJ inspection helpers (behavior-level only).
# ---------------------------------------------------------------------------

_MISSING = object()


def read_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_bytes(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as fh:
        return fh.read()


def crj_file(region):
    """Locate the per-course CRJ chain file inside the region.

    The target task names it ``crj.jsonl``; the binding decision allows
    ``crj-<course_id>.jsonl`` as well, so fall back to a crj* glob.
    """
    exact = os.path.join(region, "crj.jsonl")
    if os.path.exists(exact):
        return exact
    import glob
    candidates = sorted(glob.glob(os.path.join(region, "crj*.jsonl")))
    return candidates[0] if candidates else exact


def crj_entries(region):
    path = crj_file(region)
    if not os.path.exists(path):
        return []
    entries = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            stripped = raw.strip()
            if stripped:
                entries.append(json.loads(stripped))
    return entries


def crj_kinds(region):
    return [entry.get("kind") for entry in crj_entries(region)]


def subtree_ids(region, subtree):
    """Batch directory names present under one of mat_staging|mat_batches|
    mat_discarded ([] when the subtree is absent or empty)."""
    root = os.path.join(region, "mat_%s" % subtree)
    if not os.path.isdir(root):
        return []
    return sorted(entry.name for entry in os.scandir(root) if entry.is_dir())


def batch_dir(region, subtree, batch_id):
    return os.path.join(region, "mat_%s" % subtree, batch_id)


def read_meta(region, subtree, batch_id):
    return read_json(os.path.join(batch_dir(region, subtree, batch_id),
                                  "meta.json"))


def region_tree(region):
    """Full byte snapshot: every file under the region plus the directory set.
    Used for zero-side-effect / zero-FS-change assertions."""
    files = {}
    dirs = set()
    for root, dirnames, filenames in os.walk(region):
        for name in dirnames:
            dirs.add(os.path.relpath(os.path.join(root, name), region))
        for name in filenames:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, region)
            files[rel] = read_bytes(path)
    return {"dirs": sorted(dirs), "files": files}


def iter_strings(obj):
    """Yield every string value nested anywhere in a parsed JSON structure."""
    if isinstance(obj, dict):
        for value in obj.values():
            yield from iter_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from iter_strings(value)
    elif isinstance(obj, str):
        yield obj


def find_key(obj, key):
    """Recursively locate ``key`` inside nested dicts; _MISSING when absent."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for value in obj.values():
            found = find_key(value, key)
            if found is not _MISSING:
                return found
    return _MISSING


def parse_iso_ts(value):
    """Parse an ISO timestamp string (tolerating a trailing Z); None on fail."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Base fixture: fresh TemporaryDirectory region per test.
# ---------------------------------------------------------------------------

class BatchTestCase(unittest.TestCase):
    # Mechanical update (publish cycle impl-run-2026-12-25T13-49-41-1):
    # the region sits one level under the tmp dir so the sibling-derivation
    # of materials_dir (dirname(region)/materials) resolves INSIDE the
    # per-test tmp tree — the pilot layout (.technician region + materials
    # sibling, postures P2/P3 of the target task).

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-batch-")
        self.addCleanup(self.tmp.cleanup)
        self.region = os.path.join(self.tmp.name, "authoring")
        self.materials_dir = os.path.join(self.tmp.name, "materials")
        os.makedirs(self.region, exist_ok=True)

    # -- convenience -------------------------------------------------------

    def submit_ok(self, contents=None, config=None, now=NOW):
        result = submit_batch(self.region, COURSE,
                              contents if contents is not None
                              else make_contents(),
                              config if config is not None else make_config(),
                              now=now)
        self.assertEqual(result["result"], "accepted")
        self.assertIn("batch_id", result)
        return result["batch_id"]

    def submit_mode_b(self, **kwargs):
        kwargs.setdefault("plan_version_seq", 7)
        kwargs.setdefault("renegotiation_rounds", 1)
        return self.submit_ok(make_contents(mode="B", **kwargs))

    def commit_ok(self, batch_id, config=None):
        return commit_batch(self.region, COURSE, batch_id,
                            config if config is not None else make_config(),
                            now=NOW, materials_dir=self.materials_dir)


# ---------------------------------------------------------------------------
# Behavior 1 — submit_batch accepted.
# ---------------------------------------------------------------------------

class SubmitAcceptTest(BatchTestCase):

    def test_accepted_submit_stages_batch_and_returns_uuid4_id(self):
        contents = make_contents(files={"lecture.md": VALID_DOC_1,
                                        "second.md": VALID_DOC_2})
        batch_id = self.submit_ok(contents)
        # batch_id is a UUID v4 (SUBJ-003).
        parsed = uuid.UUID(batch_id)
        self.assertEqual(parsed.version, 4,
                         "batch_id must be a UUID v4")
        # Material files land at their relative paths inside the staging dir.
        staged = batch_dir(self.region, "staging", batch_id)
        self.assertTrue(os.path.isdir(staged))
        self.assertTrue(os.path.isfile(os.path.join(staged, "lecture.md")))
        self.assertTrue(os.path.isfile(os.path.join(staged, "second.md")))
        with open(os.path.join(staged, "lecture.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), VALID_DOC_1)
        # meta.json: state "submitted", mode, ISO submitted_at.
        meta = read_meta(self.region, "staging", batch_id)
        self.assertIsInstance(meta, dict)
        self.assertEqual(meta.get("state"), "submitted")
        self.assertEqual(meta.get("mode"), "A")
        submitted_at = parse_iso_ts(meta.get("submitted_at"))
        self.assertIsNotNone(
            submitted_at,
            "meta.json submitted_at must be an ISO timestamp, got %r"
            % (meta.get("submitted_at"),))
        # CRJ: exactly one mat.submission event for the accepted submit.
        kinds = crj_kinds(self.region)
        self.assertEqual(kinds.count("mat.submission"), 1)

    def test_mode_b_submission_event_carries_integer_counters(self):
        self.submit_mode_b(plan_version_seq=7, renegotiation_rounds=1)
        submissions = [entry for entry in crj_entries(self.region)
                       if entry.get("kind") == "mat.submission"]
        self.assertTrue(submissions)
        seq = find_key(submissions[-1], "plan_version_seq")
        rounds = find_key(submissions[-1], "renegotiation_rounds")
        self.assertIsInstance(seq, int,
                              "mode-B submission must carry plan_version_seq "
                              "as an int")
        self.assertIsInstance(rounds, int,
                              "mode-B submission must carry "
                              "renegotiation_rounds as an int")
        self.assertNotIsInstance(seq, bool)
        self.assertNotIsInstance(rounds, bool)
        self.assertEqual(seq, 7)
        self.assertEqual(rounds, 1)

    def test_mode_b_full_provenance_is_accepted(self):
        atoms = ["atom-alpha", "atom-beta"]
        batch_id = self.submit_ok(make_contents(
            mode="B", atoms=atoms, provenance=full_provenance(atoms)))
        self.assertIn(batch_id, subtree_ids(self.region, "staging"))


# ---------------------------------------------------------------------------
# Behavior 2 — submit_batch refused (pre-validation before any FS mutation).
# ---------------------------------------------------------------------------

class SubmitRefusalTest(BatchTestCase):

    def assert_refusal_shape(self, result, exact_code=None):
        self.assertEqual(result.get("result"), "refused")
        code = result.get("code")
        self.assertIsInstance(code, str)
        self.assertTrue(code.startswith("mat.round."),
                        "refusal code must be namespaced mat.round.*, got %r"
                        % (code,))
        if exact_code is not None:
            self.assertEqual(code, exact_code)

    def test_invalid_material_refused_with_zero_staging_creation(self):
        contents = make_contents(files={"broken.md": BAD_DOC})
        before = region_tree(self.region)
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assert_refusal_shape(result)
        # ZERO staging dir creation: no batch directory appeared anywhere.
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertEqual(subtree_ids(self.region, "discarded"), [])
        self.assertEqual(subtree_ids(self.region, "batches"), [])
        # A mat.rejection CRJ event was journaled with the namespaced code.
        self.assertIn("mat.rejection", crj_kinds(self.region))
        entry = [e for e in crj_entries(self.region)
                 if e.get("kind") == "mat.rejection"][-1]
        codes = [v for v in iter_strings(entry) if v.startswith("mat.round.")]
        self.assertTrue(codes,
                        "rejection event must carry a mat.round.* code value")
        # No filesystem mutation beyond the CRJ chain itself.
        after = region_tree(self.region)
        self.assertEqual(after["dirs"], before["dirs"])
        self.assertEqual(sorted(f for f in after["files"]),
                         ["crj.jsonl"],
                         "only the CRJ chain may grow on refusal")

    def test_mode_b_missing_provenance_entry_refuses_whole_batch(self):
        atoms = ["atom-alpha", "atom-beta"]
        provenance = full_provenance(atoms)
        del provenance["atom-beta"]          # one atom uncovered
        result = submit_batch(self.region, COURSE,
                              make_contents(mode="B", atoms=atoms,
                                            provenance=provenance),
                              make_config(), now=NOW)
        self.assert_refusal_shape(result,
                                  exact_code="mat.round.provenance-missing")
        self.assertEqual(subtree_ids(self.region, "staging"), [])

    def test_mode_b_empty_provenance_refuses(self):
        atoms = ["atom-alpha"]
        result = submit_batch(self.region, COURSE,
                              make_contents(mode="B", atoms=atoms,
                                            provenance={}),
                              make_config(), now=NOW)
        self.assert_refusal_shape(result,
                                  exact_code="mat.round.provenance-missing")
        self.assertEqual(subtree_ids(self.region, "staging"), [])

    def test_mode_b_illegal_disposition_refuses(self):
        atoms = ["atom-alpha"]
        provenance = full_provenance(atoms)
        provenance["atom-alpha"]["foreign_link_disposition"] = "maybe"
        result = submit_batch(self.region, COURSE,
                              make_contents(mode="B", atoms=atoms,
                                            provenance=provenance),
                              make_config(), now=NOW)
        self.assert_refusal_shape(result)
        self.assertEqual(subtree_ids(self.region, "staging"), [])

    def test_refused_submit_never_partial(self):
        # A mixed batch (one valid + one invalid file) never partially stages.
        contents = make_contents(files={"good.md": VALID_DOC_1,
                                        "bad.md": BAD_DOC})
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assert_refusal_shape(result)
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertEqual(subtree_ids(self.region, "batches"), [])


# ---------------------------------------------------------------------------
# Behavior 3 — supersession (at most one staged batch; committed never moved).
# ---------------------------------------------------------------------------

class SupersessionTest(BatchTestCase):

    def test_submit_supersedes_staged_predecessor(self):
        old_id = self.submit_ok()
        result = submit_batch(self.region, COURSE, make_contents(),
                              make_config(), now=LATER)
        self.assertEqual(result["result"], "accepted")
        new_id = result["batch_id"]
        self.assertNotEqual(old_id, new_id)
        # Predecessor moved to mat_discarded with cause "superseded".
        self.assertEqual(subtree_ids(self.region, "staging"), [new_id])
        self.assertEqual(subtree_ids(self.region, "discarded"), [old_id])
        self.assertEqual(subtree_ids(self.region, "batches"), [])
        # CRJ: batch_discarded(cause superseded) precedes the new submission.
        kinds = crj_kinds(self.region)
        self.assertIn("mat.batch_discarded", kinds)
        self.assertIn("mat.submission", kinds)
        discarded_at = [i for i, k in enumerate(kinds)
                        if k == "mat.batch_discarded"]
        submission_at = len(kinds) - 1 - kinds[::-1].index("mat.submission")
        self.assertLess(discarded_at[-1], submission_at,
                        "predecessor discard is journaled BEFORE the new "
                        "batch stages")
        # The discard event carries the cause "superseded".
        entry = crj_entries(self.region)[discarded_at[-1]]
        self.assertIn("superseded", list(iter_strings(entry)))

    def test_committed_batch_is_never_superseded(self):
        committed_id = self.submit_ok()
        self.commit_ok(committed_id)
        self.assertIn(committed_id, subtree_ids(self.region, "batches"))
        # A fresh submission stages normally; the committed batch stays put.
        new_id = self.submit_ok(now=LATER)
        self.assertEqual(subtree_ids(self.region, "staging"), [new_id])
        self.assertEqual(subtree_ids(self.region, "batches"),
                         [committed_id])
        self.assertEqual(subtree_ids(self.region, "discarded"), [],
                         "a committed batch is NEVER superseded/discarded")


# ---------------------------------------------------------------------------
# Behavior 4 — commit_batch (single atomic rename; fail-closed branches).
# ---------------------------------------------------------------------------

class CommitTest(BatchTestCase):

    def test_commit_moves_whole_batch_dir_to_committed(self):
        # Mechanical update (publish cycle, postures P2/P3 + B2/B9): the
        # commit transition is staging -> mat_batches/; material bytes land
        # into materials/ (per-file atomic) and leave the batch home, which
        # keeps meta.json + manifest.json only.
        batch_id = self.submit_ok(
            make_contents(files={"a.md": VALID_DOC_1, "b.md": VALID_DOC_2}))
        self.commit_ok(batch_id)
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertIn(batch_id, subtree_ids(self.region, "batches"))
        # Torn partial commit unobservable: every material file landed
        # WHOLE in materials/ (byte-identical) together with meta+manifest
        # in the batch home.
        home = batch_dir(self.region, "batches", batch_id)
        self.assertTrue(os.path.isfile(os.path.join(home, "meta.json")))
        self.assertTrue(os.path.isfile(os.path.join(home, "manifest.json")))
        published = sorted(os.listdir(self.materials_dir))
        self.assertEqual(len(published), 2)
        texts = set()
        for name in published:
            with open(os.path.join(self.materials_dir, name),
                      encoding="utf-8") as fh:
                texts.add(fh.read())
        self.assertEqual(texts, {VALID_DOC_1, VALID_DOC_2})

    def test_commit_missing_batch_refused_batch_not_found(self):
        self.submit_ok()
        result = commit_batch(self.region, COURSE,
                              "00000000-0000-4000-8000-000000000000",
                              make_config(), now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), "mat.round.batch-not-found")
        # Zero FS change: the staged batch is untouched.
        self.assertEqual(len(subtree_ids(self.region, "staging")), 1)

    def test_commit_already_committed_batch_refused_batch_not_found(self):
        # Mechanical update (publish cycle, B3 posture change): a batch
        # wholly in mat_batches/ with fixation "fixed" is no longer "not
        # found" — re-commit is an accepted idempotent no-op; a batch
        # absent from BOTH staging and mat_batches still refuses
        # mat.round.batch-not-found.
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        result = commit_batch(self.region, COURSE, batch_id, make_config(),
                              now=LATER, materials_dir=self.materials_dir)
        self.assertEqual(result.get("result"), "accepted",
                         "commit on a fixed batch is an idempotent no-op")
        self.assertEqual(subtree_ids(self.region, "batches"), [batch_id])
        result = commit_batch(self.region, COURSE,
                              "00000000-0000-4000-8000-000000000000",
                              make_config(), now=LATER,
                              materials_dir=self.materials_dir)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), "mat.round.batch-not-found")

    def test_commit_revalidation_failure_refuses_staging_untouched(self):
        batch_id = self.submit_ok()
        # Corrupt the staged material AFTER submission; the commit gate
        # re-validates before the rename.
        staged_file = os.path.join(batch_dir(self.region, "staging", batch_id),
                                   "lecture.md")
        with open(staged_file, "w", encoding="utf-8") as fh:
            fh.write(BAD_DOC)
        before = region_tree(self.region)
        result = commit_batch(self.region, COURSE, batch_id, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertTrue(str(result.get("code", "")).startswith("mat.round."))
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id],
                         "refused commit leaves the batch in staging")
        after = region_tree(self.region)
        self.assertEqual(after["dirs"], before["dirs"])
        self.assertEqual(after["files"], before["files"],
                         "refused commit writes no CRJ entry and changes "
                         "nothing else")

    def test_commit_rename_target_exists_refuses_fail_closed(self):
        batch_id = self.submit_ok()
        # Plant the rename target BEFORE the commit (id known after submit).
        target = batch_dir(self.region, "batches", batch_id)
        os.makedirs(target)
        with open(os.path.join(target, "stale.txt"), "w",
                  encoding="utf-8") as fh:
            fh.write("planted stale content")
        result = commit_batch(self.region, COURSE, batch_id, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"),
                         "mat.round.commit-target-exists")
        # Fail-closed: never overwrite — the planted target stays intact.
        self.assertEqual(read_bytes(os.path.join(target, "stale.txt")),
                         b"planted stale content")
        # Staging untouched: the batch is still staged.
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id])

    def test_commit_writes_no_crj_entry_directory_is_the_record(self):
        batch_id = self.submit_ok()
        before_entries = crj_entries(self.region)
        self.commit_ok(batch_id)
        after_entries = crj_entries(self.region)
        self.assertEqual(after_entries, before_entries,
                         "commit itself writes NO CRJ entry (five-class "
                         "enumeration is closed; the directory IS the record)")
        self.assertNotIn("mat.batch_committed", CRJ_KINDS,
                         "no sixth 'batch_committed' kind exists")


# ---------------------------------------------------------------------------
# Behavior 5 — discard_batch (explicit discard + closed cause set).
# ---------------------------------------------------------------------------

class DiscardTest(BatchTestCase):

    def test_explicit_discard_moves_batch_and_journals_cause(self):
        batch_id = self.submit_ok()
        discard_batch(self.region, COURSE, batch_id, "course_abandoned",
                      None, now=NOW)
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1)
        self.assertIn("course_abandoned", list(iter_strings(events[0])))

    def test_every_closed_cause_is_accepted(self):
        # Each cause of the closed set drives a clean discard.
        for cause in CLOSED_CAUSES:
            with self.subTest(cause=cause):
                tmp = tempfile.TemporaryDirectory(prefix="tec-batch-cause-")
                self.addCleanup(tmp.cleanup)
                region = tmp.name
                batch_id = submit_batch(region, COURSE, make_contents(),
                                        make_config(), now=NOW)["batch_id"]
                discard_batch(region, COURSE, batch_id, cause, None, now=NOW)
                self.assertEqual(subtree_ids(region, "staging"), [])
                self.assertEqual(subtree_ids(region, "discarded"), [batch_id])
                events = [e for e in crj_entries(region)
                          if e.get("kind") == "mat.batch_discarded"]
                self.assertEqual(len(events), 1)
                self.assertIn(cause, list(iter_strings(events[0])))

    def test_unknown_cause_refused_zero_fs_change(self):
        batch_id = self.submit_ok()
        before = region_tree(self.region)
        result = discard_batch(self.region, COURSE, batch_id,
                               "not-a-cause", make_config(), now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertTrue(str(result.get("code", "")).startswith("mat.round."),
                        "unknown-cause refusal stays under mat.round.*")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "refused discard changes ZERO filesystem state "
                         "(no CRJ entry either)")

    def test_discarding_committed_batch_refused_zero_change(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        before = region_tree(self.region)
        result = discard_batch(self.region, COURSE, batch_id,
                               "course_abandoned", None, now=NOW)
        self.assertEqual(result.get("result"), "refused")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "discarding a committed batch: zero FS change")

    def test_discarding_absent_batch_refused_zero_change(self):
        before = region_tree(self.region)
        result = discard_batch(self.region, COURSE,
                               "00000000-0000-4000-8000-000000000000",
                               "course_abandoned", None, now=NOW)
        self.assertEqual(result.get("result"), "refused")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "discarding an absent batch: zero FS change")


# ---------------------------------------------------------------------------
# Behavior 6 — record_correction_round.
# ---------------------------------------------------------------------------

class CorrectionRoundTest(BatchTestCase):

    def test_record_round_appends_counts_event_and_updates_meta(self):
        batch_id = self.submit_ok()
        meta_before = read_meta(self.region, "staging", batch_id)
        counts = {"atom-alpha": 2, "atom-beta": 1}
        record_correction_round(self.region, COURSE, batch_id, counts,
                                make_config(cap=5), now=NOW)
        # CRJ: a mat.correction_round event carrying the atom→int tallies.
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.correction_round"]
        self.assertEqual(len(events), 1)
        stored = find_key(events[0], "error_class_counts")
        self.assertIsNot(stored, _MISSING,
                         "correction_round event carries error_class_counts")
        self.assertIsInstance(stored, dict)
        self.assertEqual(stored, counts)
        for value in stored.values():
            self.assertIsInstance(value, int,
                                  "error_class_counts values are int tallies")
            self.assertNotIsInstance(value, bool)
        # meta.json: state flips to "in-rounds", a counter incremented.
        meta_after = read_meta(self.region, "staging", batch_id)
        self.assertEqual(meta_after.get("state"), "in-rounds")
        self._assert_counter_incremented(meta_before, meta_after)

    def test_round_cap_one_discards_immediately(self):
        batch_id = self.submit_ok()
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, make_config(cap=1),
                                now=NOW)
        self.assertEqual(subtree_ids(self.region, "staging"), [],
                         "rounds >= cap auto-discards with cause "
                         "correction_round_cap")
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1)
        self.assertIn("correction_round_cap", list(iter_strings(events[0])))

    def test_sentinel_round_cap_fires_at_pilot_value_three(self):
        batch_id = self.submit_ok()
        config = make_config(cap=SENTINEL)
        # Rounds below the pilot cap: the batch stays staged.
        for _ in range(PILOT_ROUND_CAP - 1):
            record_correction_round(self.region, COURSE, batch_id,
                                    {"atom-alpha": 1}, config, now=NOW)
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id],
                         "below the sentinel pilot cap the batch stays staged")
        # Round 3 (= pilot cap): the bound fires exactly at the documented
        # pilot value, never earlier.
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, config, now=NOW)
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1)
        self.assertIn("correction_round_cap", list(iter_strings(events[0])))

    def test_integer_cap_overrides_sentinel_semantics(self):
        # cap=1 discards at the FIRST round (integer override of the
        # sentinel's pilot value 3).
        batch_id = self.submit_ok()
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, make_config(cap=1),
                                now=NOW)
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])

    def _assert_counter_incremented(self, meta_before, meta_after):
        increased = any(
            isinstance(before, int) and not isinstance(before, bool)
            and isinstance(meta_after.get(key), int)
            and not isinstance(meta_after.get(key), bool)
            and meta_after[key] > before
            for key, before in meta_before.items())
        self.assertTrue(increased,
                        "record_correction_round must increment a counter "
                        "in meta.json (rounds counter)")


# ---------------------------------------------------------------------------
# Behavior 7 — sweep_abandoned (lazy piggyback, fail-soft).
# ---------------------------------------------------------------------------

class SweepTest(BatchTestCase):

    def test_clean_region_sweeps_to_empty_list(self):
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(), now=NOW), [])

    def test_absent_staging_subtree_sweeps_to_empty_list(self):
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(), now=NOW), [])

    def test_timeout_discards_aged_batches_with_cause(self):
        batch_id = self.submit_ok()
        # Age 0: fresh batch survives.
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(timeout=100),
                            now=NOW), [])
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id])
        # Age 50s < timeout 100: still survives.
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(timeout=100),
                            now=T_PLUS_50S), [])
        # Age 150s > timeout: discarded with cause operational_timeout.
        result = sweep_abandoned(self.region, COURSE,
                                 make_config(timeout=100), now=T_PLUS_150S)
        self.assertIsInstance(result, list)
        self.assertEqual(result, [(batch_id, "operational_timeout")])
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1)
        self.assertIn("operational_timeout", list(iter_strings(events[0])))

    def test_sentinel_timeout_fires_at_documented_pilot_value(self):
        batch_id = self.submit_ok()
        config = make_config(timeout=SENTINEL)
        # Just under the pilot timeout (604800 s): survives.
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, config, now=T_PLUS_604799S),
            [])
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id])
        # Just over: the bound fires at the documented pilot value.
        result = sweep_abandoned(self.region, COURSE, config,
                                 now=T_PLUS_604801S)
        self.assertEqual(result, [(batch_id, "operational_timeout")])
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])

    def test_round_cap_exceeded_batch_discarded_by_sweep(self):
        # The record path already auto-discards at the cap; the sweep's
        # round-cap clause is its re-check over whatever remains staged.
        # Drive the batch to the cap and confirm the sweep afterwards finds
        # nothing (staging clean) — the piggyback never resurrects or
        # double-discards.
        batch_id = self.submit_ok()
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, make_config(cap=2),
                                now=NOW)
        self.assertEqual(subtree_ids(self.region, "staging"), [batch_id])
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, make_config(cap=2),
                                now=NOW)
        self.assertEqual(subtree_ids(self.region, "discarded"), [batch_id])
        # A later sweep over the now-clean staging finds nothing.
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(cap=2),
                            now=LATER), [])

    def test_sweep_never_raises_on_internal_fault(self):
        # Fail-soft: corrupting the staging root (a file where the tree
        # should be) must not escape as an exception; the sweep swallows
        # internal faults.
        batch_id = self.submit_ok()
        staging_root = os.path.join(self.region, "mat_staging")
        import shutil
        shutil.rmtree(staging_root)
        with open(staging_root, "w", encoding="utf-8") as fh:
            fh.write("not a directory")
        try:
            result = sweep_abandoned(self.region, COURSE, make_config(),
                                     now=NOW)
            self.assertIsInstance(result, list,
                                  "sweep returns a list even under fault")
        except Exception as exc:  # noqa: BLE001 — fail-soft contract
            self.fail("sweep_abandoned must never raise (got %r)" % (exc,))

    def test_sweep_returns_empty_on_region_without_any_batch_dirs(self):
        # Unrelated region content present, no batch dirs at all.
        with open(os.path.join(self.region, "readme.txt"), "w",
                  encoding="utf-8") as fh:
            fh.write("unrelated")
        self.assertEqual(
            sweep_abandoned(self.region, COURSE, make_config(), now=NOW), [])


# ---------------------------------------------------------------------------
# Behavior 8 — evaluate_checkpoint (auth gate + recompute-only predicate).
# ---------------------------------------------------------------------------

class CheckpointTest(BatchTestCase):

    def test_unauthenticated_refusal_with_dedicated_code_zero_side_effects(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        before = region_tree(self.region)
        result = evaluate_checkpoint(self.region, COURSE, False,
                                     make_config(), now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"),
                         "mat.round.checkpoint_unauthenticated")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "unauthenticated checkpoint has ZERO side effects "
                         "(no CRJ entry, no FS change)")

    def test_non_true_auth_value_refused(self):
        # "professor_authenticated is not True" — 1, "yes" and None all fail.
        for bad_value in (1, "yes", None):
            with self.subTest(value=bad_value):
                result = evaluate_checkpoint(self.region, COURSE, bad_value,
                                             make_config(), now=NOW)
                self.assertEqual(result.get("result"), "refused")
                self.assertEqual(result.get("code"),
                                 "mat.round.checkpoint_unauthenticated")

    def test_authenticated_empty_region_authoring_in_progress(self):
        result = evaluate_checkpoint(self.region, COURSE, True,
                                     make_config(), now=NOW)
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(result.get("checkpoint_state"),
                         "authoring-in-progress")
        # The evaluation is journaled (counts-only checkpoint_evaluation).
        kinds = crj_kinds(self.region)
        self.assertIn("mat.checkpoint_evaluation", kinds)

    def test_committed_passing_batch_passes_checkpoint(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        result = evaluate_checkpoint(self.region, COURSE, True,
                                     make_config(), now=NOW)
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(result.get("checkpoint_state"), "checkpoint-passed")
        kinds = crj_kinds(self.region)
        self.assertIn("mat.checkpoint_evaluation", kinds)

    def test_idempotent_repeated_calls_return_same_state(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        first = evaluate_checkpoint(self.region, COURSE, True,
                                    make_config(), now=NOW)
        second = evaluate_checkpoint(self.region, COURSE, True,
                                     make_config(), now=LATER)
        self.assertEqual(first.get("checkpoint_state"),
                         second.get("checkpoint_state"))

    def test_state_flips_by_recomputation_not_stored_cache(self):
        # No commits yet: authoring-in-progress.
        first = evaluate_checkpoint(self.region, COURSE, True,
                                    make_config(), now=NOW)
        self.assertEqual(first.get("checkpoint_state"),
                         "authoring-in-progress")
        # Commit a valid batch: recomputation flips to checkpoint-passed.
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        second = evaluate_checkpoint(self.region, COURSE, True,
                                     make_config(), now=LATER)
        self.assertEqual(second.get("checkpoint_state"),
                         "checkpoint-passed",
                         "PASS is recomputed from committed state, never "
                         "served from a stored result")
        # Plant a CORRUPT published file directly in the materials tree
        # (bypassing the commit gate): a later evaluation must flip back by
        # revalidation. This proves no stored cache exists. Mechanical
        # update (publish cycle, B8 rebind): the predicate reads the
        # published materials/ tree, not a committed-batch tree.
        with open(os.path.join(self.materials_dir, "rogue.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(BAD_DOC)
        third = evaluate_checkpoint(self.region, COURSE, True,
                                    make_config(), now=LATER,
                                    materials_dir=self.materials_dir)
        self.assertEqual(third.get("checkpoint_state"),
                         "authoring-in-progress",
                         "a published file that fails revalidation flips "
                         "the state back (recompute-only contract)")

    def test_checkpoint_result_carries_no_batch_enumeration(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        result = evaluate_checkpoint(self.region, COURSE, True,
                                     make_config(), now=NOW)
        # Mechanical update (publish cycle, B6): the re-presentation key
        # pending_git_commit (an int — no enumeration) joins the shape.
        self.assertEqual(set(result.keys()),
                         {"result", "checkpoint_state", "pending_git_commit"},
                         "checkpoint returns ONLY the two-valued state + "
                         "the pending count — no batch enumeration")

    def test_checkpoint_event_is_counts_only(self):
        batch_id = self.submit_ok()
        self.commit_ok(batch_id)
        evaluate_checkpoint(self.region, COURSE, True, make_config(), now=NOW)
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.checkpoint_evaluation"]
        self.assertTrue(events)
        for value in iter_strings(events[-1]):
            # Counts-only: every string leaf is an enum member (closed kinds,
            # closed causes, mat.round.* codes) or a checkpoint-state literal
            # — no free text.
            self.assertTrue(
                value in CRJ_KINDS
                or value in CLOSED_CAUSES
                or value.startswith("mat.")
                or value in ("checkpoint-passed", "authoring-in-progress"),
                "checkpoint_evaluation event must be counts-only/enum, got %r"
                % value)


# ---------------------------------------------------------------------------
# Behavior 9 — validate_batch_config / sentinel posture.
# ---------------------------------------------------------------------------

class ConfigValidationTest(BatchTestCase):

    def test_clean_config_returns_no_errors(self):
        self.assertEqual(validate_batch_config(make_config()), [])

    def test_recognized_keys_accept_positive_integers(self):
        errors = validate_batch_config(
            {"mat.batch.correction_round_cap": 5,
             "mat.batch.operational_timeout_seconds": 60,
             "mat.batch.renegotiation_cap": 2})
        self.assertEqual(errors, [])

    def test_recognized_keys_accept_the_pilot_sentinel(self):
        errors = validate_batch_config(
            {"mat.batch.correction_round_cap": SENTINEL,
             "mat.batch.operational_timeout_seconds": SENTINEL,
             "mat.batch.renegotiation_cap": SENTINEL})
        self.assertEqual(errors, [])

    def test_illegal_values_report_errors(self):
        for key in ("mat.batch.correction_round_cap",
                    "mat.batch.operational_timeout_seconds",
                    "mat.batch.renegotiation_cap"):
            for bad in ("not-a-number", 0, -1, 3.5, "", None, True):
                with self.subTest(key=key, value=bad):
                    errors = validate_batch_config({key: bad})
                    self.assertIsInstance(errors, list)
                    self.assertTrue(errors,
                                    "illegal value %r for %s must error"
                                    % (bad, key))
                    for err in errors:
                        self.assertIn("code", err)
                        self.assertIn("message", err)

    def test_unknown_mat_batch_keys_report_errors(self):
        errors = validate_batch_config({"mat.batch.unknown_key": 1})
        self.assertTrue(errors, "unknown mat.batch.* keys must error")
        for err in errors:
            self.assertIn("code", err)
            self.assertIn("message", err)


# ---------------------------------------------------------------------------
# Behavior 10 — CRJ substrate (CrjChain counts-only append, closed kinds).
# ---------------------------------------------------------------------------

class CrjSubstrateTest(BatchTestCase):

    def chain_path(self):
        return os.path.join(self.region, "crj.jsonl")

    def legal_submissions(self):
        # Legal bodies: int leaves, closed-enum strings, empty containers.
        return [
            {"kind": "mat.submission", "batch_id": None},   # batch id travels
            {"kind": "mat.submission",                      # nowhere on the
             "plan_version_seq": 7,                         # chain: counts
             "renegotiation_rounds": 1},                    # only
            {"kind": "mat.correction_round",
             "error_class_counts": {"atom-alpha": 2}},
            {"kind": "mat.checkpoint_evaluation",
             "committed_count": 0, "empty": {}, "empty_list": []},
        ]

    def illegal_bodies(self):
        # Each body carries exactly one illegal leaf.
        return [
            {"kind": "mat.submission", "note": "free text body content"},
            {"kind": "mat.submission", "ratio": 1.5},
            {"kind": "mat.submission", "flag": True},
            {"kind": "mat.submission", "nothing": None},
            {"kind": "mat.submission", "payload": {"inner": {"deep": 3}}},
            {"kind": "mat.correction_round",
             "error_class_counts": {"atom-alpha": "two"}},
        ]

    def test_crj_kinds_is_the_closed_five_member_enum(self):
        self.assertIsInstance(CRJ_KINDS, tuple)
        self.assertEqual(set(CRJ_KINDS),
                         {"mat.submission", "mat.rejection",
                          "mat.correction_round", "mat.batch_discarded",
                          "mat.checkpoint_evaluation"})

    def test_legal_bodies_append_and_chain_verifies(self):
        chain = CrjChain(self.chain_path())
        for body in self.legal_submissions():
            stored = chain.append(dict(body))
            self.assertIsInstance(stored, dict)
            self.assertIn("hash", stored)
        entries = crj_entries(self.region)
        self.assertEqual(len(entries), len(self.legal_submissions()))
        self.assertTrue(chain.verify(),
                        "CRJ chain verifies after legal appends")

    def test_illegal_leaf_bodies_are_refused_chain_not_grown(self):
        chain = CrjChain(self.chain_path())
        # Grow a valid baseline first so "not grown" is observable.
        chain.append({"kind": "mat.submission",
                      "plan_version_seq": 1,
                      "renegotiation_rounds": 0})
        size_before = os.path.getsize(self.chain_path())
        for body in self.illegal_bodies():
            with self.subTest(body=body.get("kind")):
                refused = False
                try:
                    chain.append(dict(body))
                except Exception:
                    refused = True
                self.assertTrue(
                    refused or not os.path.exists(self.chain_path())
                    or os.path.getsize(self.chain_path()) == size_before,
                    "counts-only violation must refuse the append")
                self.assertEqual(
                    os.path.getsize(self.chain_path()), size_before,
                    "refused append leaves the chain NOT grown")

    def test_crjchain_is_a_cjchain_compatible_substrate(self):
        # CrjChain reuses the CjChain append/verify-before-append machinery:
        # the same chain file written through CrjChain still verifies under
        # the existing CjChain verifier when the entry shape is legal there
        # (behavior reuse, not implementation detail).
        crj = CrjChain(self.chain_path())
        crj.append({"kind": "mat.submission", "plan_version_seq": 3,
                    "renegotiation_rounds": 0})
        cj = CjChain(self.chain_path())
        self.assertTrue(cj.verify(),
                        "CRJ chain content verifies under the existing "
                        "CjChain machinery")

    def test_append_on_broken_crj_chain_fails_closed(self):
        crj = CrjChain(self.chain_path())
        crj.append({"kind": "mat.submission", "plan_version_seq": 1,
                    "renegotiation_rounds": 0})
        # Tamper with a stored line (break the hash linkage).
        with open(self.chain_path(), encoding="utf-8") as fh:
            lines = fh.read().strip().split("\n")
        entry = json.loads(lines[0])
        entry["kind"] = "mat.tampered"
        with open(self.chain_path(), "w", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
        self.assertFalse(crj.verify())
        size_before = os.path.getsize(self.chain_path())
        raised = False
        try:
            crj.append({"kind": "mat.submission", "plan_version_seq": 2,
                        "renegotiation_rounds": 0})
        except Exception:
            raised = True
        self.assertTrue(raised, "verify-before-append fails closed")
        self.assertEqual(os.path.getsize(self.chain_path()), size_before)


# ---------------------------------------------------------------------------
# Behavior 11 — consumer blindness support (no enumeration surface).
# ---------------------------------------------------------------------------

class ConsumerBlindnessSurfaceTest(unittest.TestCase):
    """batch.py exposes NO API enumerating committed/discarded batches to
    student/docent surfaces; the checkpoint returns only the two-valued
    state; no list_* helpers exist for committed content."""

    def test_no_public_enumeration_helpers_in_batch_surface(self):
        import technician.batch as mod
        forbidden = {name for name in vars(mod)
                     if not name.startswith("_")
                     and (name.startswith("list_")
                          or name.startswith("enumerate_")
                          or "committed" in name.lower()
                          or "discarded" in name.lower()
                          or "batches" in name.lower())}
        self.assertEqual(forbidden, set(),
                         "no enumeration helpers may be exposed on the "
                         "batch surface: %s" % sorted(forbidden))


# ---------------------------------------------------------------------------
# Acceptance criterion — leak probe: planted text never appears in crj.jsonl.
# ---------------------------------------------------------------------------

class LeakProbeTest(BatchTestCase):

    def test_planted_material_text_never_reaches_the_crj(self):
        # Full lifecycle with the probe token planted in material bodies.
        batch_id = self.submit_ok(
            make_contents(files={"probe.md": PROBE_DOC}))
        record_correction_round(self.region, COURSE, batch_id,
                                {"atom-alpha": 1}, make_config(cap=5),
                                now=NOW)
        discard_batch(self.region, COURSE, batch_id, "course_abandoned",
                      None, now=NOW)
        evaluate_checkpoint(self.region, COURSE, True, make_config(),
                            now=NOW)
        # The planted text lives in the committed material (positive control
        # would need a commit; here assert absence across the whole chain
        # AND that a submission carrying the probe file never leaks it).
        batch2 = self.submit_ok(make_contents(files={"probe.md": PROBE_DOC}))
        commit_batch(self.region, COURSE, batch2, make_config(), now=NOW)
        evaluate_checkpoint(self.region, COURSE, True, make_config(),
                            now=LATER)
        entries = crj_entries(self.region)
        self.assertGreaterEqual(len(entries), 4,
                                "non-vacuous scan: the lifecycle journaled "
                                "real entries")
        for lineno, entry in enumerate(entries):
            for value in iter_strings(entry):
                self.assertNotIn(LEAK_PROBE_TOKEN, value,
                                 "CRJ line %d leaks planted material text"
                                 % lineno)
        # Positive control: the scan CAN see planted text — the published
        # material file carries the probe token right now. Mechanical
        # update (publish cycle, B9): committed bytes live in materials/,
        # the batch home keeps meta+manifest only.
        published = os.path.join(self.materials_dir,
                                 sorted(os.listdir(self.materials_dir))[0])
        self.assertTrue(os.path.isfile(published))
        with open(published, encoding="utf-8") as fh:
            self.assertIn(LEAK_PROBE_TOKEN, fh.read())


# ===========================================================================
# Follow-up cycle impl-run-2026-12-24T22-14-15-1 — classes appended per
# target-task §Goal (course-end teardown) and §SweepHook wiring. Existing
# classes above are untouched; the symbols the new classes need resolve
# lazily inside methods so this module stays importable against the
# pre-implementation tree (the new classes then go red one by one).
# ===========================================================================


def _aged_batch(region):
    """Stage one batch and age it below the pilot operational timeout
    (deterministic: no sleeping — meta.json submitted_at is planted).
    Returns the batch id."""
    result = submit_batch(region, COURSE, make_contents(), make_config(),
                          now=NOW)
    assert result["result"] == "accepted", result
    batch_id = result["batch_id"]
    meta_path = os.path.join(batch_dir(region, "staging", batch_id),
                             "meta.json")
    meta = read_json(meta_path)
    meta["submitted_at"] = "1999-01-01T00:00:00"
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh)
    return batch_id


def _purge_chain_snapshot():
    """Record every CRJ chain file content at each mat.batch_discarded
    append (the event pass of a purge). Returns (events, restore)."""
    import technician.batch as batch_mod
    original = batch_mod._journal_crj
    observed = []

    def wrapper(region, kind, plain=False, **fields):
        result = original(region, kind, plain=plain, **fields)
        if kind == "mat.batch_discarded":
            path = os.path.join(region, "crj.jsonl")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    observed.append([json.loads(line)
                                     for line in fh if line.strip()])
        return result

    batch_mod._journal_crj = wrapper

    def restore():
        batch_mod._journal_crj = original

    return observed, restore


# ---------------------------------------------------------------------------
# Follow-up obligation 2 — course-end authoring teardown:
# purge_authoring_region(region, course_id, professor_authenticated).
# ---------------------------------------------------------------------------

class TeardownTest(BatchTestCase):

    def purge(self, authenticated=True):
        """Call the binding surface through the module attribute (the symbol
        is absent until implementation — AttributeError is the red)."""
        import technician.batch as batch_mod
        return batch_mod.purge_authoring_region(self.region, COURSE,
                                                authenticated)

    def test_unauthenticated_refuses_dedicated_code_zero_destruction(self):
        committed_id = self.submit_ok()
        self.commit_ok(committed_id)
        staged_id = self.submit_ok()
        before = region_tree(self.region)
        result = self.purge(authenticated=False)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"),
                         "mat.round.purge-unauthenticated")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "unauthenticated teardown: ZERO destruction, zero "
                         "journal growth")
        self.assertEqual(subtree_ids(self.region, "staging"), [staged_id])

    def test_non_true_auth_values_refuse(self):
        # "is not True" posture (mirrors evaluate_checkpoint): 1, "yes",
        # None all refuse with the dedicated code.
        self.submit_ok()
        for bad_value in (1, "yes", None):
            with self.subTest(value=bad_value):
                result = self.purge(authenticated=bad_value)
                self.assertEqual(result.get("result"), "refused")
                self.assertEqual(result.get("code"),
                                 "mat.round.purge-unauthenticated")
        self.assertEqual(len(subtree_ids(self.region, "staging")), 1,
                         "refusals destroyed nothing")

    def test_authenticated_purge_destroys_everything_and_the_region(self):
        # A committed batch, a discarded batch and a staged batch (leak-probe
        # token in its material body) all present at the horizon. Ordering
        # matters: every fresh submission supersedes the staged predecessor
        # (SUBJ-003), so the committed batch is staged+committed FIRST, then
        # the discarded one is staged+discarded, and the staged one LAST.
        committed_id = self.submit_ok(
            make_contents(files={"committed.md": VALID_DOC_2}))
        self.commit_ok(committed_id)
        discarded_id = self.submit_ok()
        discard_batch(self.region, COURSE, discarded_id, "superseded",
                      None, now=NOW)
        staged_id = self.submit_ok(make_contents(files={"probe.md":
                                                        PROBE_DOC}))
        self.assertEqual(subtree_ids(self.region, "staging"), [staged_id])
        self.assertEqual(subtree_ids(self.region, "batches"),
                         [committed_id])
        self.assertEqual(subtree_ids(self.region, "discarded"),
                         [discarded_id])
        self.assertTrue(os.path.isfile(crj_file(self.region)),
                        "fixture: the CRJ chain exists before teardown")
        result = self.purge(authenticated=True)
        self.assertEqual(result.get("result"), "accepted")
        # The WHOLE region tree is removed — the region dir itself included.
        self.assertFalse(os.path.exists(self.region),
                         "course-end horizon: the region directory itself "
                         "must be removed")
        for subtree, batch_id in (("staging", staged_id),
                                  ("batches", committed_id),
                                  ("discarded", discarded_id)):
            self.assertFalse(
                os.path.isdir(batch_dir(self.region, subtree, batch_id)),
                "the %s batch %s must be destroyed at the horizon"
                % (subtree, batch_id))
        self.assertFalse(os.path.exists(crj_file(self.region)),
                         "the CRJ chain dies with the horizon")

    def test_staged_batch_dies_after_one_course_abandoned_event(self):
        # The staged batch is journaled as an abandon BEFORE destruction:
        # observe the chain at the mat.batch_discarded append moment (the
        # purge is synchronous — the spy sees the event pass in-flight).
        self.submit_ok()
        observed, restore = _purge_chain_snapshot()
        try:
            result = self.purge(authenticated=True)
        finally:
            restore()
        self.assertEqual(result.get("result"), "accepted")
        self.assertTrue(observed, "the event pass must have fired")
        discarded = [entry for entry in observed[-1]
                     if entry.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(discarded), 1,
                         "one staged batch -> exactly one abandon event")
        self.assertIn("course_abandoned", list(iter_strings(discarded[0])))

    def test_two_staged_batches_yield_two_course_abandoned_events(self):
        # Acceptance criterion "два staged-батча -> ДВА события
        # course_abandoned": within ONE region the SUBJ-003 supersession
        # invariant caps staging at one batch, so the per-staged-batch event
        # rule is exercised through two regions each carrying one staged
        # batch, purged one after another — each region's event pass fires
        # exactly one course_abandoned event before its own destruction.
        observed, restore = _purge_chain_snapshot()
        regions = []
        try:
            for _ in range(2):
                tmp = tempfile.TemporaryDirectory(prefix="tec-batch-tear-")
                self.addCleanup(tmp.cleanup)
                regions.append(tmp.name)
                self.assertEqual(
                    submit_batch(tmp.name, COURSE, make_contents(),
                                 make_config(), now=NOW)["result"],
                    "accepted")
            for region in regions:
                import technician.batch as batch_mod
                result = batch_mod.purge_authoring_region(region, COURSE,
                                                          True)
                self.assertEqual(result.get("result"), "accepted")
        finally:
            restore()
        self.assertEqual(len(observed), 2,
                         "one event pass per purged region")
        for snapshot in observed:
            discarded = [entry for entry in snapshot
                         if entry.get("kind") == "mat.batch_discarded"]
            self.assertEqual(len(discarded), 1,
                             "exactly one abandon event per staged batch")
            self.assertIn("course_abandoned", list(iter_strings(discarded[0])))

    def test_second_purge_refuses_region_already_purged_zero_change(self):
        # execute_purge precedent (target task: "second teardown refuses"):
        # after the first accepted teardown the region is gone; a second
        # call refuses mat.round.region-already-purged with zero change.
        # The second call's zero-change is observable on the absent region:
        # nothing is created or restored by the refusal.
        committed_id = self.submit_ok(make_contents(files={"c.md":
                                                           VALID_DOC_2}))
        self.commit_ok(committed_id)
        first = self.purge(authenticated=True)
        self.assertEqual(first.get("result"), "accepted")
        self.assertFalse(os.path.exists(self.region))
        second = self.purge(authenticated=True)
        self.assertEqual(second.get("result"), "refused")
        self.assertEqual(second.get("code"),
                         "mat.round.region-already-purged")
        self.assertFalse(os.path.exists(self.region),
                         "the refusal restores nothing")

    def test_purge_on_absent_region_never_raises(self):
        # An untouched region: the call must resolve to a contract dict
        # (accepted-zero or the already-purged refusal) without raising.
        import shutil
        shutil.rmtree(self.region)
        try:
            result = self.purge(authenticated=True)
        except Exception as exc:  # noqa: BLE001
            self.fail("purge_authoring_region must not raise on an absent "
                      "region (got %r)" % (exc,))
        self.assertIsInstance(result, dict)
        self.assertIn(result.get("result"), ("accepted", "refused"))
        self.assertFalse(os.path.exists(self.region))

    def test_teardown_events_carry_no_material_text(self):
        # Leak probe at the horizon: the probe token planted in the staged
        # material must never appear on the CRJ — not even on the transient
        # event pass (observed during the append, before removal).
        self.submit_ok(make_contents(files={"probe.md": PROBE_DOC}))
        observed, restore = _purge_chain_snapshot()
        try:
            result = self.purge(authenticated=True)
        finally:
            restore()
        self.assertEqual(result.get("result"), "accepted")
        self.assertTrue(observed, "the event pass must have fired")
        for snapshot in observed:
            for entry in snapshot:
                for value in iter_strings(entry):
                    self.assertNotIn(
                        LEAK_PROBE_TOKEN, value,
                        "teardown event leaks planted material text")


# ---------------------------------------------------------------------------
# Follow-up obligation 1 — piggyback sweep hook on the ordinary CLI entry:
# --authoring-dir argv flag + fail-soft sweep over store-class dispatches.
# ---------------------------------------------------------------------------

class SweepHookTest(unittest.TestCase):

    UUID_A = "550e8400-e29b-41d4-a716-446655440000"
    UUID_B = "123e4567-e89b-42d3-b456-426614187654"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-sweep-hook-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = os.path.join(self.tmp.name, "data")
        self.authoring_dir = os.path.join(self.tmp.name, "authoring")

    def envelope(self, operation, **extra):
        return {
            "schema_version": "1.0",
            "step_id": self.UUID_A,
            "scope": {"student_scope": self.UUID_B},
            "data": dict({"operation": operation}, **extra),
        }

    # -- _parse_authoring_dir: the sibling parse posture ---------------------

    def test_parse_authoring_dir_recognizes_the_flag(self):
        from technician import cli
        self.assertEqual(
            cli._parse_authoring_dir(["--authoring-dir", self.authoring_dir]),
            self.authoring_dir)

    def test_parse_authoring_dir_malformed_argv_returns_none(self):
        from technician import cli
        # Flag without a value.
        self.assertIsNone(
            cli._parse_authoring_dir(["--authoring-dir"]))
        # Value slot occupied by another flag.
        self.assertIsNone(
            cli._parse_authoring_dir(["--authoring-dir", "--data-dir"]))
        # Foreign argv entirely.
        self.assertIsNone(
            cli._parse_authoring_dir(["--data-dir", self.data_dir]))
        # Trailing unknown token after the value (malformed argv).
        self.assertIsNone(
            cli._parse_authoring_dir(["--authoring-dir", self.authoring_dir,
                                     "--data-dir"]))
        # None / empty argv.
        self.assertIsNone(cli._parse_authoring_dir(None))
        self.assertIsNone(cli._parse_authoring_dir([]))

    # -- no-flag path: behavior identical to today ---------------------------

    def test_authoring_dir_is_a_none_defaulted_keyword(self):
        import inspect
        from technician import cli
        sig = inspect.signature(cli._dispatch)
        self.assertIn("authoring_dir", sig.parameters,
                      "RED: _dispatch lacks the authoring_dir keyword")
        self.assertIs(sig.parameters["authoring_dir"].default, None)
        # Existing callers keep passing two positional args: explicit None
        # and omission resolve to bit-identical outcomes.
        env = self.envelope("announce", declared_token_count="4")
        exit_a, out_a = cli._dispatch(env, self.data_dir)
        data_dir_b = os.path.join(self.tmp.name, "data-b")
        exit_b, out_b = cli._dispatch(env, data_dir_b,
                                      authoring_dir=None)
        self.assertEqual(exit_a, exit_b,
                         "explicit None == omitted: identical exit")
        self.assertEqual(out_a["result"]["code"], out_b["result"]["code"],
                         "explicit None == omitted: identical result code")
        self.assertEqual(exit_a, 0)
        self.assertEqual(out_a["result"]["code"], "tec.write.accepted")
        self.assertEqual(exit_b, 0)
        self.assertEqual(out_b["result"]["code"], "tec.write.accepted")

    def test_no_flag_never_sweeps_an_aged_staged_batch(self):
        # An aged staged batch sits in the authoring dir; WITHOUT the flag
        # the sweep must not fire (the staged batch survives untouched).
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("announce",
                                                      declared_token_count="4"),
                                        self.data_dir,
                                        authoring_dir=None)
        self.assertEqual(exit_value, 0)
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"),
                         [batch_id],
                         "no-flag dispatch leaves the authoring region "
                         "untouched")
        self.assertEqual(subtree_ids(self.authoring_dir, "discarded"), [])

    # -- with flag: sweep fires exactly once per store-class dispatch --------

    def test_flag_with_aged_batch_discards_with_operational_timeout(self):
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("announce",
                                                      declared_token_count="4"),
                                        self.data_dir,
                                        authoring_dir=self.authoring_dir)
        # Primary operation's exit untouched.
        self.assertEqual(exit_value, 0)
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        # The sweep fired exactly once: the aged batch is discarded with
        # cause operational_timeout.
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"), [])
        self.assertEqual(subtree_ids(self.authoring_dir, "discarded"),
                         [batch_id])
        events = [entry for entry in crj_entries(self.authoring_dir)
                  if entry.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1,
                         "exactly one CRJ discard event per sweep")
        self.assertIn("operational_timeout", list(iter_strings(events[0])))

    def test_flag_on_read_class_operation_also_sweeps(self):
        # picture is a store-class operation too: the flag fires the sweep.
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("picture"),
                                        self.data_dir,
                                        authoring_dir=self.authoring_dir)
        self.assertEqual(exit_value, 0)
        self.assertEqual(out["result"]["code"], "tec.read.accepted")
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"), [])
        self.assertEqual(subtree_ids(self.authoring_dir, "discarded"),
                         [batch_id])

    def test_flag_with_clean_region_sweep_is_noop(self):
        # Flag present, region clean: the dispatch outcome equals the
        # no-sweep path exactly.
        os.makedirs(self.authoring_dir, exist_ok=True)
        from technician import cli
        exit_with, out_with = cli._dispatch(self.envelope("announce",
                                                          declared_token_count="4"),
                                            self.data_dir,
                                            authoring_dir=self.authoring_dir)
        self.assertEqual(exit_with, 0)
        self.assertEqual(out_with["result"]["code"], "tec.write.accepted")
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"), [])
        self.assertEqual(subtree_ids(self.authoring_dir, "discarded"), [])

    # -- fail-soft: authoring_dir is a FILE, not a directory -----------------

    def test_authoring_dir_as_file_fail_soft_primary_completes(self):
        # Fault injection: the flag value is a regular file. The sweep must
        # swallow the fault; the primary operation completes normally.
        authoring_file = os.path.join(self.tmp.name, "not-a-dir")
        with open(authoring_file, "w", encoding="utf-8") as fh:
            fh.write("authoring dir placeholder")
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("announce",
                                                      declared_token_count="4"),
                                        self.data_dir,
                                        authoring_dir=authoring_file)
        self.assertEqual(exit_value, 0,
                         "fail-soft: the sweep fault must not change the "
                         "primary exit")
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        self.assertTrue(os.path.isfile(authoring_file),
                        "the file itself survives untouched")

    def test_authoring_dir_as_file_on_read_path_fail_soft(self):
        authoring_file = os.path.join(self.tmp.name, "not-a-dir-2")
        with open(authoring_file, "w", encoding="utf-8") as fh:
            fh.write("placeholder")
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("picture"),
                                        self.data_dir,
                                        authoring_dir=authoring_file)
        self.assertEqual(exit_value, 0)
        self.assertEqual(out["result"]["code"], "tec.read.accepted")

    # -- echo is not store-class: the flag must not matter --------------------

    def test_echo_ignores_authoring_dir_flag(self):
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        from technician import cli
        exit_value, out = cli._dispatch(self.envelope("echo"),
                                        self.data_dir,
                                        authoring_dir=self.authoring_dir)
        self.assertEqual(exit_value, 0)
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        # Echo touches nothing: the aged batch survives (no sweep on echo).
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"),
                         [batch_id])


# ===========================================================================
# Follow-up cycle impl-run-2026-12-25T00-05-00-1 (target-task 3b) — argv
# coexistence of --data-dir and --authoring-dir. One shared strict scanner
# replaces the two positional mirrors: both flags recognized in free order,
# malformed argv -> BOTH parsers return None (fail-closed contamination).
# Existing classes above are untouched; symbols resolve lazily inside
# methods so this module stays importable against the pre-implementation
# tree (the new tests go red one by one — expected red: the coexistence
# assertions, today `_parse_data_dir(["--data-dir", D, "--authoring-dir", A])`
# returns None). Sleeping is forbidden.
# ===========================================================================


class ArgvCoexistenceTest(unittest.TestCase):
    """Acceptance criteria 1–3: coexistence, contamination matrix, pinned
    single-flag regression. Pure in-process parse tests over
    technician.cli._parse_data_dir / _parse_authoring_dir."""

    DATA_DIR = "/tmp/argv-coexist-data"
    AUTHORING_DIR = "/tmp/argv-coexist-authoring"

    def assert_both_none(self, argv):
        """One verdict for the whole argv: BOTH parsers return None."""
        from technician import cli
        self.assertIsNone(
            cli._parse_data_dir(argv),
            "malformed argv %r must poison _parse_data_dir (both parsers "
            "share one verdict)" % (argv,))
        self.assertIsNone(
            cli._parse_authoring_dir(argv),
            "malformed argv %r must poison _parse_authoring_dir (both "
            "parsers share one verdict)" % (argv,))

    # -- AC 1: coexistence, free order both ways -----------------------------

    def test_data_dir_first_coexistence(self):
        from technician import cli
        argv = ["--data-dir", self.DATA_DIR,
                "--authoring-dir", self.AUTHORING_DIR]
        self.assertEqual(cli._parse_data_dir(argv), self.DATA_DIR)
        self.assertEqual(cli._parse_authoring_dir(argv), self.AUTHORING_DIR)

    def test_authoring_dir_first_coexistence(self):
        # Mirrored order: identical verdicts (flag order is free).
        from technician import cli
        argv = ["--authoring-dir", self.AUTHORING_DIR,
                "--data-dir", self.DATA_DIR]
        self.assertEqual(cli._parse_data_dir(argv), self.DATA_DIR)
        self.assertEqual(cli._parse_authoring_dir(argv), self.AUTHORING_DIR)

    # -- AC 2: contamination matrix (each case poisons BOTH parsers) --------

    def test_unknown_flag_poisons_both_parsers(self):
        self.assert_both_none(
            ["--data-dir", self.DATA_DIR, "--bogus", self.AUTHORING_DIR])
        self.assert_both_none(
            ["--authoring-dir", self.AUTHORING_DIR, "--bogus", self.DATA_DIR])

    def test_duplicate_flag_poisons_both_parsers(self):
        self.assert_both_none(["--data-dir", self.DATA_DIR,
                               "--data-dir", "/tmp/argv-coexist-etc"])
        self.assert_both_none(["--authoring-dir", self.AUTHORING_DIR,
                               "--authoring-dir", "/tmp/argv-coexist-etc"])

    def test_missing_value_trailing_flag_poisons_both_parsers(self):
        # Recognized flag at the tail with NO value token after it.
        self.assert_both_none(["--authoring-dir", self.AUTHORING_DIR,
                               "--data-dir"])

    def test_flag_in_value_slot_poisons_both_parsers(self):
        self.assert_both_none(["--data-dir", "--authoring-dir",
                               self.AUTHORING_DIR])
        self.assert_both_none(["--authoring-dir", "--data-dir",
                               self.DATA_DIR])

    def test_stray_positional_poisons_both_parsers(self):
        self.assert_both_none(["--data-dir", self.DATA_DIR, "foo"])
        self.assert_both_none(["foo"])

    # -- AC 3: today's pinned parse posture preserved (regression) ----------

    def test_pinned_single_flag_posture_preserved(self):
        from technician import cli
        # The authoring flag alone still parses.
        self.assertEqual(
            cli._parse_authoring_dir(["--authoring-dir", self.AUTHORING_DIR]),
            self.AUTHORING_DIR)
        # Bare flag without value -> None.
        self.assertIsNone(cli._parse_authoring_dir(["--authoring-dir"]))
        # Flag in value slot -> None.
        self.assertIsNone(
            cli._parse_authoring_dir(["--authoring-dir", "--data-dir"]))
        # The data flag alone: data parses, authoring stays None.
        self.assertEqual(
            cli._parse_data_dir(["--data-dir", self.DATA_DIR]),
            self.DATA_DIR)
        self.assertIsNone(
            cli._parse_authoring_dir(["--data-dir", self.DATA_DIR]),
            "data-dir-only argv must NOT yield an authoring dir")
        # None / empty argv -> None from both parsers.
        for parser in (cli._parse_data_dir, cli._parse_authoring_dir):
            self.assertIsNone(parser(None))
            self.assertIsNone(parser([]))


# ---------------------------------------------------------------------------
# AC 4: end-to-end subprocess with BOTH flags — `python3 -m technician
# --data-dir D --authoring-dir A` performs the primary operation AND sweeps
# an aged staged batch in A. Mirrors the tests/test_tec_cli_dispatch.py
# `_run` subprocess pattern; helper fixtures (_aged_batch, subtree_ids,
# crj_entries, iter_strings) reused from the upper section of this file.
# The step_id is unique per invocation (uuid4) — the tec.write.step-id-reused
# gate refuses a second call with the same step_id in one store.
# ---------------------------------------------------------------------------


class ArgvCoexistenceE2ETest(unittest.TestCase):
    """Acceptance criterion 4: combined-flag subprocess sweep, mirrored
    order identical. RED until implementation (today the combined argv
    parses to (None, None): the store operation exits 6 and no sweep
    fires)."""

    UUID_B = "123e4567-e89b-42d3-b456-426614187654"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-argv-coexist-e2e-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = os.path.join(self.tmp.name, "data")
        self.authoring_dir = os.path.join(self.tmp.name, "authoring")

    def _repo_root(self):
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def envelope(self, operation, **extra):
        """Valid tec-in-v1 announce envelope; step_id is a fresh uuid4 per
        call (never reused within one store — tec.write.step-id-reused)."""
        return {
            "schema_version": "1.0",
            "step_id": str(uuid.uuid4()),
            "scope": {"student_scope": self.UUID_B},
            "data": dict({"operation": operation}, **extra),
        }

    def run_cli(self, argv, payload):
        """Invoke `python3 -m technician <argv>` with the JSON payload on
        stdin from the repo root (zero-install posture, as in
        tests/test_tec_cli_dispatch.py)."""
        import subprocess
        import sys as _sys
        proc = subprocess.run(
            [_sys.executable, "-m", "technician"] + argv,
            input=json.dumps(payload), capture_output=True, text=True,
            cwd=self._repo_root(), timeout=60,
        )
        return proc

    def assert_primary_and_sweep(self, proc):
        """Shared assertions: primary accept untouched + the aged staged
        batch in the authoring region was swept with operational_timeout."""
        self.assertEqual(proc.returncode, 0,
                         f"stderr: {proc.stderr!r}\nstdout: {proc.stdout!r}")
        out = json.loads(proc.stdout)
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        # The aged batch was swept out of staging into discarded...
        self.assertEqual(subtree_ids(self.authoring_dir, "staging"), [],
                         "the aged staged batch must be swept")
        # ...and the CRJ carries exactly one batch_discarded event with
        # cause operational_timeout.
        events = [entry for entry in crj_entries(self.authoring_dir)
                  if entry.get("kind") == "mat.batch_discarded"]
        self.assertEqual(len(events), 1,
                         "exactly one batch_discarded CRJ event per sweep")
        self.assertIn("operational_timeout", list(iter_strings(events[0])))
        return out

    def test_combined_flags_primary_and_sweep_data_dir_first(self):
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        proc = self.run_cli(
            ["--data-dir", self.data_dir, "--authoring-dir",
             self.authoring_dir],
            self.envelope("announce", declared_token_count="4"))
        out = self.assert_primary_and_sweep(proc)
        # Positive control: the swept batch is the one we aged (it is the
        # only batch that ever entered the authoring region).
        self.assertIn(batch_id, subtree_ids(self.authoring_dir, "discarded"),
                      "the aged batch must land in mat_discarded")
        # The primary operation really ran against the data dir: the store
        # journal grew under --data-dir.
        self.assertTrue(os.path.isfile(os.path.join(self.data_dir,
                                                    "cj.jsonl")),
                        "the primary store operation must journal under "
                        "--data-dir")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")

    def test_combined_flags_primary_and_sweep_authoring_dir_first(self):
        # Mirrored argv order: identical outcome.
        os.makedirs(self.authoring_dir, exist_ok=True)
        batch_id = _aged_batch(self.authoring_dir)
        proc = self.run_cli(
            ["--authoring-dir", self.authoring_dir, "--data-dir",
             self.data_dir],
            self.envelope("announce", declared_token_count="4"))
        self.assert_primary_and_sweep(proc)
        self.assertIn(batch_id, subtree_ids(self.authoring_dir, "discarded"),
                      "the aged batch must land in mat_discarded")
        self.assertTrue(os.path.isfile(os.path.join(self.data_dir,
                                                    "cj.jsonl")),
                        "the primary store operation must journal under "
                        "--data-dir")


if __name__ == "__main__":
    unittest.main()