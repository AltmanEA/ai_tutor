"""Oracle tests for material publish/promotion in technician/batch.py
(the landing cycle): per-file landing + slug derivation + collision/
supersession gate + checkpoint rebind + reconcile_fixation + pending-git
re-presentation.

Spec anchors (binding for this suite):
- Target task impl-run-2026-12-25T13-49-41-1: Goal, operator postures P1-P3,
  public surface, behaviors B1-B10, acceptance criteria 1-12, zero-literals.
- sessions/sess-tec-material-publish-v2/consensus-doc.md D1-D6 + residuals.
- docs/spec/material-authoring-contract/index.md 0.5.0 §3, §5.
- docs/spec/material-format/index.md 0.3.0 §6 (collision refusal norm).

Import posture: `topic_filename` and `reconcile_fixation` are imported from
technician.material / technician.batch at module import time — against the
pre-implementation tree the suite fails with ImportError (the expected red
baseline, anti-reversed-TDD). Material fixtures mirror the sealed
tests/test_tec_batch.py factories (valid-format texts, Cyrillic topics).

Layout per postures P2/P3: region = <tmp>/authoring, materials_dir =
<tmp>/materials (sibling of the region — the pilot-layout derivation the
public surface must honor when materials_dir is omitted).

Behavior coverage map (target-task §Acceptance criteria):
  AC 1  topic_filename determinism/Unicode/purity/degenerate -> TopicFilenameTest
  AC 2  happy commit landing                                -> LandingHappyPathTest
  AC 3  no torn file + crash-tail completion                -> NoTornFileCrashTest
  AC 4  idempotent re-run on fixed batch                    -> IdempotentRerunTest
  AC 5  zero service bytes in git-tracked home              -> ServiceBytesZeroTest
  AC 6  collision gate (within/cross/identical)             -> CollisionGateTest
  AC 7  supersession modes                                  -> SupersessionTest
  AC 8  pending_git_commit re-presentation                  -> PendingPresentationTest
  AC 9  checkpoint rebind                                   -> CheckpointRebindTest
  AC 10 reconcile_fixation                                  -> ReconcileTest
  AC 11 regression sealed suite (external command)          -> (regression run)
  AC 12 leak probe / digests hex-only                       -> CrjUntouchedLeakTest
"""
import hashlib
import json
import os
import shutil
import tempfile
import unittest

# New surface — absent before implementation (expected red baseline).
from technician.batch import (CRJ_KINDS, commit_batch, discard_batch,
                              evaluate_checkpoint, purge_authoring_region,
                              reconcile_fixation, record_correction_round,
                              submit_batch, sweep_abandoned)
from technician.material import topic_filename

# ---------------------------------------------------------------------------
# Deterministic time (constant datetimes injected via now=; no sleeping).
# ---------------------------------------------------------------------------

from datetime import datetime

NOW = datetime(2026, 1, 1, 12, 0, 0)
LATER = datetime(2026, 1, 1, 13, 0, 0)

COURSE = "course-publish-1"

CODE_COLLISION = "mat.round.collision"

# ---------------------------------------------------------------------------
# Material fixtures — valid documents in the technician.material format
# (factory shapes mirrored from the sealed tests/test_tec_batch.py).
# ---------------------------------------------------------------------------

FRONTMATTER_OK = "---\nformat_version: 1.0.0\n---\n"
TOPIC_HEADER = "# Тема курса\n\n## Сегмент\n\n"
DEF_ALPHA = "**Алгебра** — наука о структурах и операциях над ними.\n"
DEF_BETA = "**Геометрия** — наука о пространствах и формах.\n"
DEF_DIFFERENT_TOPIC = "**Тригонометрия** — наука о функциях углов.\n"

VALID_DOC_1 = FRONTMATTER_OK + TOPIC_HEADER + DEF_ALPHA
VALID_DOC_2 = FRONTMATTER_OK + TOPIC_HEADER + DEF_BETA
# Same topic (same slug), differing bytes — the cross-batch collision case.
VALID_DOC_1_TWIN_DIFF_BYTES = FRONTMATTER_OK + TOPIC_HEADER + DEF_DIFFERENT_TOPIC
# Distinct topics — distinct slugs.
TOPIC_TWO = "# Вторая тема\n\n## Сегмент\n\n"
VALID_DOC_THETA = (FRONTMATTER_OK + TOPIC_TWO
                   + "** Theta-термин** — описание.\n")

# Syntactically invalid material (tamper posture for the checkpoint rebind).
BAD_DOC = "Это просто текст без frontmatter и темы.\n"

# Leak-probe tokens planted in material body text (must never reach CRJ).
LEAK_PROBE_TOKEN = "LEAKPROBE-PUBLISH-9931"
LEAK_PROBE_TOKEN_2 = "LEAKPROBE-PUBLISH-4472"
PROBE_DOC = (FRONTMATTER_OK + TOPIC_HEADER
             + "**Функция** — %s описание внутри тела материала.\n"
             % LEAK_PROBE_TOKEN)
PROBE_DOC_2 = (FRONTMATTER_OK + TOPIC_TWO
               + "**Ещё функция** — %s описание.\n" % LEAK_PROBE_TOKEN_2)


def make_contents(files=None, mode="A", atoms=None, provenance=None,
                  supersession=None, **extra):
    """Build a contents dict per the binding API contract."""
    if files is None:
        files = {"lecture.md": VALID_DOC_1}
    if atoms is None:
        atoms = ["atom-alpha", "atom-beta"]
    contents = {"mode": mode, "files": files, "atoms": atoms}
    if mode == "B":
        if provenance is None:
            provenance = full_provenance(atoms)
        contents["provenance"] = provenance
    if supersession is not None:
        contents["supersession"] = supersession
    contents.update(extra)
    return contents


def full_provenance(atoms):
    return {atom_id: {"source_identity": "source-%s" % atom_id,
                      "foreign_link_disposition": "linked"}
            for atom_id in atoms}


def make_config(cap=2, timeout=3600, reneg=2):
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


def sha256_hex(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def crj_file(region):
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
    root = os.path.join(region, "mat_%s" % subtree)
    if not os.path.isdir(root):
        return []
    return sorted(entry.name for entry in os.scandir(root) if entry.is_dir())


def batch_dir(region, batch_id, subtree="mat_batches"):
    return os.path.join(region, subtree, batch_id)


def read_meta(region, batch_id, subtree="mat_batches"):
    return read_json(os.path.join(batch_dir(region, batch_id, subtree),
                                  "meta.json"))


def read_manifest(region, batch_id, subtree="mat_batches"):
    return read_json(os.path.join(batch_dir(region, batch_id, subtree),
                                  "manifest.json"))


def dir_snapshot(path):
    """Full byte snapshot: every file under path plus the directory set."""
    if not os.path.isdir(path):
        return {"dirs": [], "files": {}}
    files = {}
    dirs = set()
    for root, dirnames, filenames in os.walk(path):
        for name in dirnames:
            dirs.add(os.path.relpath(os.path.join(root, name), path))
        for name in filenames:
            fp = os.path.join(root, name)
            files[os.path.relpath(fp, path)] = read_bytes(fp)
    return {"dirs": sorted(dirs), "files": files}


def region_tree(region):
    return dir_snapshot(region)


def iter_strings(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from iter_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from iter_strings(value)
    elif isinstance(obj, str):
        yield obj

# ---------------------------------------------------------------------------
# Base fixture: fresh tmp region + sibling materials_dir (P2/P3 posture:
# region = <tmp>/authoring, materials_dir = <tmp>/materials).
# ---------------------------------------------------------------------------

class PublishTestCase(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tec-publish-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.region = os.path.join(self.tmp, "authoring")
        os.makedirs(self.region)
        self.materials_dir = os.path.join(self.tmp, "materials")

    # -- convenience -------------------------------------------------------

    def submit_ok(self, contents=None, config=None, now=NOW, **call_kw):
        result = submit_batch(self.region, COURSE,
                              contents if contents is not None
                              else make_contents(),
                              config if config is not None else make_config(),
                              now=now)
        self.assertEqual(result.get("result"), "accepted", result)
        self.assertIn("batch_id", result)
        return result["batch_id"]

    def commit(self, batch_id, config=None, now=NOW, materials="default",
               **call_kw):
        kw = {}
        if materials == "default":
            kw["materials_dir"] = self.materials_dir
        elif materials == "omit":
            pass
        else:
            kw["materials_dir"] = materials
        return commit_batch(self.region, COURSE, batch_id,
                            config if config is not None else make_config(),
                            now=now, **kw)

    def checkpoint(self, authenticated=True, materials="default", now=NOW):
        kw = {}
        if materials == "default":
            kw["materials_dir"] = self.materials_dir
        elif materials == "omit":
            pass
        return evaluate_checkpoint(self.region, COURSE, authenticated,
                                   make_config(), now=now, **kw)

    def reconcile(self, materials="default"):
        kw = {}
        if materials == "default":
            kw["materials_dir"] = self.materials_dir
        elif materials == "omit":
            pass
        return reconcile_fixation(self.region, **kw)

    def submit_and_commit(self, files=None, contents_kw=None, now=NOW,
                          materials="default"):
        contents_kw = contents_kw or {}
        batch_id = self.submit_ok(make_contents(files=files, **contents_kw),
                                  now=now)
        result = self.commit(batch_id, now=LATER, materials=materials)
        self.assertEqual(result.get("result"), "accepted", result)
        return batch_id, result

    def staged_files(self, batch_id):
        root = batch_dir(self.region, batch_id, "mat_staging")
        return sorted(entry.name for entry in os.scandir(root)
                      if entry.is_file() and entry.name.endswith(".md"))

    def md_files_in(self, path):
        """Sorted published .md file names under one directory ([] when the
        directory is absent)."""
        if not os.path.isdir(path):
            return []
        return sorted(entry.name for entry in os.scandir(path)
                      if entry.is_file()
                      and entry.name.endswith(".md"))

    def _install_crash_hook(self, fail_on_slug):
        """Monkey-patch technician.batch._os.replace so the landing whose
        target basename matches fail_on_slug raises once (crash simulation
        explicitly allowed by the target task). Restored via addCleanup."""
        import technician.batch as batch_mod
        original = batch_mod._os.replace
        state = {"fired": False}

        def crashing_replace(src, dst):
            if not state["fired"] and os.path.basename(dst) == fail_on_slug:
                state["fired"] = True
                raise OSError("simulated crash mid-landing")
            return original(src, dst)

        batch_mod._os.replace = crashing_replace
        self.addCleanup(setattr, batch_mod._os, "replace", original)
        return state

# ---------------------------------------------------------------------------
# AC 1 — topic_filename: determinism, Unicode preservation, purity,
# degenerate -> None.
# ---------------------------------------------------------------------------

class TopicFilenameTest(unittest.TestCase):

    def test_cyrillic_topic_keeps_letters_spaces_to_dashes_casefold_md(self):
        name = topic_filename("Тема курса")
        self.assertIsInstance(name, str)
        self.assertTrue(name.endswith(".md"),
                        "topic_filename returns '<slug>.md', got %r" % name)
        slug = name[:-3]
        # Letters kept (Unicode-preserving), spaces collapsed to dashes,
        # casefolded.
        self.assertEqual(slug, "тема-курса")

    def test_punctuation_stripped_and_runs_collapse(self):
        name = topic_filename("Hello,   World!!")
        self.assertEqual(name, "hello-world.md",
                        "punctuation removed, whitespace runs collapse to a "
                        "single dash")

    def test_pure_same_topic_same_name(self):
        topic = "Раз  Дел  — ТРИ?"
        self.assertEqual(topic_filename(topic), topic_filename(topic))

    def test_deterministic_across_calls(self):
        self.assertEqual(topic_filename("Математика"),
                         topic_filename("Математика"))

    def test_degenerate_inputs_return_none(self):
        for bad in ("", "   ", None, 42, ["x"], {"a": 1}):
            with self.subTest(value=bad):
                self.assertIsNone(topic_filename(bad),
                                  "degenerate topic %r must yield None"
                                  % (bad,))

    def test_punctuation_only_yields_none(self):
        self.assertIsNone(topic_filename("!!! ???"))

    def test_pure_function_of_the_topic_only(self):
        # Pure over the parsed topic: the name is a function of the topic
        # string alone — no identifier can enter it.
        self.assertEqual(topic_filename("Тема курса"),
                         topic_filename("тема курса"))
        self.assertEqual(topic_filename("Тема курса"), "тема-курса.md")


# ---------------------------------------------------------------------------
# AC 2 — happy commit: bytes land in materials/<slug>.md byte-identical;
# mat_batches/<id>/ holds meta+manifest; no .md left in the batch dir;
# mat_committed never exists; accepted + pending_git_commit == file_count.
# ---------------------------------------------------------------------------

class LandingHappyPathTest(PublishTestCase):

    def test_commit_lands_bytes_and_reports_pending_count(self):
        files = {"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA}
        batch_id, result = self.submit_and_commit(files=files)
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(result.get("pending_git_commit"), 2,
                         "pending_git_commit counts landed manifest files")
        # Both files present in materials/, byte-identical to staged text.
        for filename, text in (("тема-курса.md", VALID_DOC_1),
                               ("вторая-тема.md", VALID_DOC_THETA)):
            landed = os.path.join(self.materials_dir, filename)
            self.assertTrue(os.path.isfile(landed),
                            "file %r must land in materials/" % filename)
            self.assertEqual(read_bytes(landed), text.encode("utf-8"))
        # Batch home: mat_batches/<id>/ with meta.json + manifest.json.
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertIn(batch_id, subtree_ids(self.region, "batches"))
        self.assertFalse(os.path.exists(
            os.path.join(self.region, "mat_committed")),
            "mat_committed/ is retired — never created again")
        committed = batch_dir(self.region, batch_id)
        self.assertTrue(os.path.isfile(os.path.join(committed, "meta.json")))
        self.assertTrue(os.path.isfile(os.path.join(committed,
                                                    "manifest.json")))
        # Batch dir carries NO .md material bytes after commit.
        self.assertEqual(self.md_files_in(batch_dir(self.region, batch_id)), [],
                         "material .md bytes are removed from the batch dir "
                         "after landing")

    def test_manifest_records_slugs_digests_and_supersession_mode(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        manifest = read_manifest(self.region, batch_id)
        self.assertIsInstance(manifest, dict)
        self.assertIn("тема-курса.md", manifest.get("files", {}))
        digest = manifest["files"]["тема-курса.md"]
        self.assertEqual(digest, sha256_hex(VALID_DOC_1))
        self.assertEqual(manifest.get("supersession"), "refuse",
                         "default supersession mode recorded in the manifest")

    def test_no_uuid_path_ever_lands_in_materials(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        for entry in os.scandir(self.materials_dir):
            self.assertNotIn(batch_id, entry.name,
                             "batch ids never enter published paths")
            self.assertNotEqual(entry.name, batch_id + ".md")

    def test_materials_dir_created_only_by_landing(self):
        # Before any commit the sibling materials_dir does not exist.
        self.submit_ok()
        self.assertFalse(os.path.exists(self.materials_dir),
                         "materials/ is never created as a side effect "
                         "except by the landing itself")
        # Staging alone must not create it either.
        batch_id = self.submit_ok()
        self.assertFalse(os.path.exists(self.materials_dir))
        # The landing itself creates it and lands the bytes.
        result = self.commit(batch_id, now=LATER)
        self.assertEqual(result.get("result"), "accepted")
        self.assertTrue(os.path.isdir(self.materials_dir))
        self.assertEqual(self.md_files_in(self.materials_dir),
                         ["тема-курса.md"])

    def test_explicit_materials_dir_keyword_wins_over_sibling(self):
        custom = os.path.join(self.tmp, "custom-materials")
        batch_id = self.submit_ok()
        result = self.commit(batch_id, materials=custom)
        self.assertEqual(result.get("result"), "accepted")
        self.assertTrue(os.path.isdir(custom))
        self.assertFalse(os.path.exists(self.materials_dir),
                         "the sibling default is not created when the "
                         "explicit keyword wins")

    def test_omitted_materials_dir_derives_as_region_sibling(self):
        batch_id = self.submit_ok()
        # Pilot layout: region = <bundle>/.technician-like dir; the derived
        # materials dir is the sibling named "materials" of the region.
        result = self.commit(batch_id, materials="omit")
        self.assertEqual(result.get("result"), "accepted")
        derived = os.path.join(os.path.dirname(os.path.abspath(self.region)),
                               "materials")
        self.assertTrue(os.path.isdir(derived),
                        "omitted materials_dir derives as the region sibling "
                        "'materials'")
        self.assertTrue(os.listdir(derived),
                        "landing really went into the derived dir")


# ---------------------------------------------------------------------------
# AC 3 — no torn file: a crash after the first landing of a 2-file batch
# leaves whole files only; the second commit_batch completes the landing.
# ---------------------------------------------------------------------------

class NoTornFileCrashTest(PublishTestCase):

    def test_crash_mid_landing_leaves_only_whole_files_then_completes(self):
        files = {"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA}
        batch_id = self.submit_ok(make_contents(files=files))
        # Deterministic ordering: the second landing fails (files land in
        # sorted rel_path order; "theta.md" sorts after "lecture.md").
        state = self._install_crash_hook("вторая-тема.md")
        result = self.commit(batch_id)
        self.assertTrue(state["fired"],
                            "fixture: the crash hook must have fired")
        # Every existing file in materials/ is byte-whole — never a torn
        # file (atomic tmp -> fsync -> replace).
        for name in self.md_files_in(self.materials_dir):
            data = read_bytes(os.path.join(self.materials_dir, name))
            self.assertIn(data,
                          (VALID_DOC_1.encode("utf-8"),
                           VALID_DOC_THETA.encode("utf-8")),
                          "torn file detected in materials/")
        # The second commit_batch completes the landing (B3).
        result2 = self.commit(batch_id, now=LATER)
        self.assertEqual(result2.get("result"), "accepted")
        self.assertEqual(self.md_files_in(self.materials_dir),
                         ["вторая-тема.md", "тема-курса.md"])
        self.assertEqual(read_bytes(os.path.join(self.materials_dir,
                                                 "тема-курса.md")),
                         VALID_DOC_1.encode("utf-8"))
        self.assertEqual(read_bytes(os.path.join(self.materials_dir,
                                                 "вторая-тема.md")),
                         VALID_DOC_THETA.encode("utf-8"))
        # Both batches whole: no partial staging, no torn batch dir.
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        self.assertIn(batch_id, subtree_ids(self.region, "batches"))

    def test_crash_first_landing_publishes_nothing_torn(self):
        files = {"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA}
        batch_id = self.submit_ok(make_contents(files=files))
        state = self._install_crash_hook("тема-курса.md")
        result = self.commit(batch_id)
        self.assertTrue(state["fired"])
        # The crash hit the FIRST landing: nothing was published at all —
        # no torn file can exist (atomic replace).
        self.assertEqual(self.md_files_in(self.materials_dir), [],
                         "no torn/partial file may be published")
        # Recovery: second call completes both landings.
        result2 = self.commit(batch_id, now=LATER)
        self.assertEqual(result2.get("result"), "accepted")
        self.assertEqual(self.md_files_in(self.materials_dir),
                         ["вторая-тема.md", "тема-курса.md"])


# ---------------------------------------------------------------------------
# AC 4 — idempotent re-run: pending batch re-lands and completes; a fixed
# batch is an accepted no-op with zero FS change; a batch absent from BOTH
# subtrees still refuses batch-not-found.
# ---------------------------------------------------------------------------

class IdempotentRerunTest(PublishTestCase):

    def test_rerun_on_fixed_batch_accepted_zero_fs_change(self):
        batch_id, _ = self.submit_and_commit()
        # Close the git window through the public surface (reconcile flips
        # the fixation pending -> fixed when the digests match).
        fixed = self.reconcile()
        self.assertEqual(fixed.get("result"), "accepted")
        self.assertEqual(fixed.get("fixed_batches"), 1)
        before = {"region": dir_snapshot(self.region),
                  "materials": dir_snapshot(self.materials_dir)}
        result = self.commit(batch_id, now=LATER)
        self.assertEqual(result.get("result"), "accepted",
                         "commit on a fixation-fixed batch is an idempotent "
                         "no-op, not a refusal")
        after = {"region": dir_snapshot(self.region),
                 "materials": dir_snapshot(self.materials_dir)}
        self.assertEqual(after, before,
                         "fixed-batch re-run changes ZERO filesystem state")

    def test_partial_landing_completed_by_second_commit(self):
        # Crash-simulated partial landing (half the files landed, bytes still
        # in the batch dir) is completed by a second commit_batch call (B3).
        files = {"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA}
        batch_id = self.submit_ok(make_contents(files=files))
        state = self._install_crash_hook("вторая-тема.md")
        self.commit(batch_id)
        self.assertTrue(state["fired"])
        self.assertEqual(self.md_files_in(self.materials_dir),
                         ["тема-курса.md"],
                         "fixture: exactly one file landed")
        result = self.commit(batch_id, now=LATER)
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(self.md_files_in(self.materials_dir),
                         ["вторая-тема.md", "тема-курса.md"])

    def test_absent_batch_still_refuses_batch_not_found(self):
        result = self.commit("00000000-0000-4000-8000-000000000000")
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), "mat.round.batch-not-found")
        self.assertNotIn("pending_git_commit", result,
                         "refusal dicts never carry the key")


# ---------------------------------------------------------------------------
# AC 5 — zero service bytes in the git-tracked home (B9).
# ---------------------------------------------------------------------------

class ServiceBytesZeroTest(PublishTestCase):

    def test_after_normal_commit_home_carries_only_service_json(self):
        files = {"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA}
        batch_id, _ = self.submit_and_commit(files=files)
        committed = batch_dir(self.region, batch_id)
        names = sorted(entry.name for entry in os.scandir(committed)
                       if entry.is_file())
        self.assertEqual(names, ["manifest.json", "meta.json"],
                         "the committed batch home carries ONLY meta.json "
                         "+ manifest.json — no service leftovers, no .md")
        leftovers = [entry.name for entry in os.scandir(committed)
                     if entry.name.endswith(".tmp") or "tmp" in entry.name]
        self.assertEqual(leftovers, [], "no leftover temp files")

    def test_materials_dir_carries_only_published_md_files(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md":
                                                    VALID_DOC_1})
        entries = sorted(entry.name for entry in os.scandir(
            self.materials_dir))
        self.assertEqual(entries, ["тема-курса.md"])
        for name in entries:
            self.assertTrue(name.endswith(".md"))
            self.assertNotIn(name, ("meta.json", "manifest.json"))

    def test_no_meta_or_manifest_ever_enters_materials(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md":
                                                    VALID_DOC_1})
        for entry in os.scandir(self.materials_dir):
            self.assertNotIn(entry.name, ("meta.json", "manifest.json"))
        # Even after reconcile and re-presentation calls.
        self.reconcile()
        for entry in os.scandir(self.materials_dir):
            self.assertNotIn(entry.name, ("meta.json", "manifest.json"))


# ---------------------------------------------------------------------------
# AC 6 — collision gate (B4): within-batch duplicate slug refuses at submit
# (zero staging growth, one mat.rejection carrying the code) and at commit;
# cross-batch differing collision refuses at submit and commit; identical
# bytes are NOT a collision (re-landing succeeds); slug-None degenerates to
# mat.round.validation-failed.
# ---------------------------------------------------------------------------

class CollisionGateTest(PublishTestCase):

    def test_within_batch_duplicate_slug_refuses_at_submit(self):
        contents = make_contents(files={"a.md": VALID_DOC_1,
                                        "b.md": VALID_DOC_1})
        before = region_tree(self.region)
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        # Zero staging growth.
        self.assertEqual(subtree_ids(self.region, "staging"), [])
        after = region_tree(self.region)
        self.assertEqual(after["dirs"], before["dirs"])
        self.assertEqual(sorted(after["files"]), ["crj.jsonl"],
                         "only the CRJ chain may grow on refusal")
        # Exactly one mat.rejection carrying the collision code.
        rejections = [e for e in crj_entries(self.region)
                      if e.get("kind") == "mat.rejection"]
        self.assertEqual(len(rejections), 1)
        self.assertIn(CODE_COLLISION, list(iter_strings(rejections[0])))

    def test_within_batch_duplicate_slug_refuses_at_commit_gate(self):
        # B4(a): stage a clean batch, then plant the within-batch duplicate
        # into staging AFTER submit (the gate must catch it at COMMIT too).
        batch_id = self.submit_ok(make_contents(files={"lecture.md":
                                                       VALID_DOC_1}))
        staging = os.path.join(self.region, "mat_staging", batch_id)
        with open(os.path.join(staging, "twin.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(VALID_DOC_1)          # same topic -> same slug
        staged_before = dir_snapshot(os.path.join(
            self.region, "mat_staging"))
        result = self.commit(batch_id)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        # Staging byte-untouched by the refusal.
        self.assertEqual(dir_snapshot(os.path.join(
            self.region, "mat_staging")), staged_before)
        # Zero landing: materials/ never grew.
        self.assertFalse(os.path.exists(self.materials_dir))

    def test_cross_batch_differing_collision_refuses_at_submit(self):
        # First batch lands its bytes in materials/.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        # Second batch: same slug (same topic), DIFFERENT bytes.
        contents = make_contents(files={"lecture.md":
                                        VALID_DOC_1_TWIN_DIFF_BYTES})
        before = region_tree(self.region)
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        self.assertEqual(subtree_ids(self.region, "staging"), [],
                         "zero staging growth at submit")
        after = region_tree(self.region)
        self.assertEqual(after["dirs"], before["dirs"])
        # The published bytes are untouched.
        self.assertEqual(read_bytes(os.path.join(self.materials_dir,
                                                 "тема-курса.md")),
                         VALID_DOC_1.encode("utf-8"))

    def test_cross_batch_identical_bytes_is_not_a_collision(self):
        # Identical bytes already published: re-submit + commit succeeds
        # (idempotent re-landing, B4(c)).
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        batch_id2 = self.submit_ok(make_contents(files={"lecture.md":
                                                        VALID_DOC_1}),
                                   now=LATER)
        result = self.commit(batch_id2, now=LATER)
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(read_bytes(os.path.join(self.materials_dir,
                                                 "тема-курса.md")),
                         VALID_DOC_1.encode("utf-8"))

    def test_commit_gate_collision_refuses_staging_untouched(self):
        # Plant the collision AFTER submit: a batch staged against an empty
        # materials_dir, then the target appears with differing bytes before
        # the commit gate runs. The commit must refuse with the collision
        # code and leave staging byte-untouched.
        batch_id = self.submit_ok(make_contents(files={"lecture.md":
                                                       VALID_DOC_1}))
        os.makedirs(self.materials_dir)
        with open(os.path.join(self.materials_dir, "тема-курса.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(VALID_DOC_1_TWIN_DIFF_BYTES)
        staged_before = dir_snapshot(
            os.path.join(self.region, "mat_staging"))
        materials_before = dir_snapshot(self.materials_dir)
        result = self.commit(batch_id)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        # Staging untouched, materials untouched (zero FS growth at commit).
        self.assertEqual(dir_snapshot(
            os.path.join(self.region, "mat_staging")), staged_before)
        self.assertEqual(dir_snapshot(self.materials_dir), materials_before)

    def test_degenerate_slug_refuses_validation_failed_not_collision(self):
        # Slug None (B-rule degenerate topic) -> mat.round.validation-failed
        # at submit (existing code, no new code).
        contents = make_contents(files={"broken.md": BAD_DOC})
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), "mat.round.validation-failed")
        self.assertEqual(subtree_ids(self.region, "staging"), [])


# ---------------------------------------------------------------------------
# AC 7 — supersession modes (B5): malformed mode refused zero-growth;
# "replace" overwrites differing bytes and the manifest records the mode;
# default "refuse" never overwrites; within-batch duplicates never bypassed.
# ---------------------------------------------------------------------------

class SupersessionTest(PublishTestCase):

    def test_malformed_supersession_mode_refused_zero_growth(self):
        for bad in ("overwrite", "", "REPLACE", 1, None, True):
            if bad is None:
                # None means "key absent" in the factory posture; test the
                # literal non-enum string below instead.
                continue
            with self.subTest(mode=bad):
                tmp = tempfile.mkdtemp(prefix="tec-sup-")
                self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
                region = os.path.join(tmp, "authoring")
                os.makedirs(region)
                contents = make_contents(files={"lecture.md": VALID_DOC_1},
                                         supersession=bad)
                result = submit_batch(region, COURSE, contents,
                                      make_config(), now=NOW)
                self.assertEqual(result.get("result"), "refused")
                self.assertEqual(result.get("code"),
                                 "mat.round.contents-invalid")
                self.assertEqual(subtree_ids(region, "staging"), [],
                                 "zero FS growth on malformed mode")

    def test_replace_mode_overwrites_differing_bytes_and_records_mode(self):
        # Publish the original bytes first.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        original = read_bytes(os.path.join(self.materials_dir,
                                           "тема-курса.md"))
        self.assertEqual(original, VALID_DOC_1.encode("utf-8"))
        # A replacement batch with differing bytes under the same slug.
        batch_id2 = self.submit_ok(
            make_contents(files={"lecture.md": VALID_DOC_1_TWIN_DIFF_BYTES},
                          supersession="replace"), now=LATER)
        result = self.commit(batch_id2, now=LATER)
        self.assertEqual(result.get("result"), "accepted")
        # Landed by atomic replace over the differing published bytes.
        self.assertEqual(
            read_bytes(os.path.join(self.materials_dir, "тема-курса.md")),
            VALID_DOC_1_TWIN_DIFF_BYTES.encode("utf-8"))
        # The manifest records the mode verbatim ("cause recorded").
        manifest = read_manifest(self.region, batch_id2)
        self.assertEqual(manifest.get("supersession"), "replace")

    def test_default_refuse_mode_never_overwrites(self):
        # Default (absent key) = "refuse": a batch with differing bytes under
        # a published slug refuses at submit and the published bytes survive
        # untouched.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        contents = make_contents(files={"lecture.md": VALID_DOC_1_TWIN_DIFF_BYTES})
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=LATER)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        self.assertEqual(
            read_bytes(os.path.join(self.materials_dir, "тема-курса.md")),
            VALID_DOC_1.encode("utf-8"),
            "default refuse never overwrites the published bytes")

    def test_refuse_mode_explicit_commit_gate_path(self):
        # Stage a batch while materials/ is EMPTY (submit passes), then plant
        # differing bytes; the commit gate (default refuse) must refuse and
        # never overwrite.
        batch_id = self.submit_ok(make_contents(files={"lecture.md":
                                                       VALID_DOC_1},
                                                supersession="refuse"))
        os.makedirs(self.materials_dir)
        with open(os.path.join(self.materials_dir, "тема-курса.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(VALID_DOC_1_TWIN_DIFF_BYTES)
        result = self.commit(batch_id)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        self.assertEqual(
            read_bytes(os.path.join(self.materials_dir, "тема-курса.md")),
            VALID_DOC_1_TWIN_DIFF_BYTES.encode("utf-8"),
            "default refuse never overwrites the published bytes")

    def test_replace_never_bypasses_within_batch_duplicates(self):
        # Mode "replace" still refuses within-batch duplicate slugs (B4(a):
        # a batch defect, not a supersession).
        contents = make_contents(files={"a.md": VALID_DOC_1,
                                        "b.md": VALID_DOC_1},
                                 supersession="replace")
        result = submit_batch(self.region, COURSE, contents, make_config(),
                              now=NOW)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"), CODE_COLLISION)
        self.assertEqual(subtree_ids(self.region, "staging"), [])


# ---------------------------------------------------------------------------
# AC 8 — pending_git_commit re-presentation (B6): every dict-shaped accepted
# result carries the count; refusals never carry the key; zero when no
# pending batches; two pending batches sum the file counts; the count
# re-presents on every later region-touching dict call until reconcile.
# ---------------------------------------------------------------------------

class PendingPresentationTest(PublishTestCase):

    def test_every_dict_call_carries_pending_git_commit(self):
        batch_id = self.submit_ok()
        # submit result carries the key (zero pending batches).
        submit_result = submit_batch(self.region, COURSE, make_contents(),
                                     make_config(), now=LATER)
        self.assertIn("pending_git_commit", submit_result)
        self.assertEqual(submit_result["pending_git_commit"], 0)
        # discard result carries it too (discard the superseded staged one).
        staged_ids = subtree_ids(self.region, "staging")
        if staged_ids:
            discard_result = discard_batch(self.region, COURSE, staged_ids[0],
                                           "course_abandoned", None,
                                           now=NOW)
            self.assertEqual(discard_result.get("result"), "accepted")
            self.assertIn("pending_git_commit", discard_result)
        # checkpoint result carries it.
        cp = self.checkpoint()
        self.assertEqual(cp.get("result"), "accepted")
        self.assertIn("pending_git_commit", cp)
        # reconcile result carries it.
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        self.assertIn("pending_git_commit", rec)

    def test_commit_then_pending_count_re_presents_until_reconcile(self):
        batch_id, result = self.submit_and_commit(
            files={"lecture.md": VALID_DOC_1, "theta.md": VALID_DOC_THETA})
        self.assertEqual(result.get("pending_git_commit"), 2)
        # Tamper with the landed bytes so reconcile cannot close the window
        # (digest divergence -> stays pending): the count keeps re-presenting.
        with open(os.path.join(self.materials_dir, "тема-курса.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(VALID_DOC_1_TWIN_DIFF_BYTES)
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        self.assertEqual(rec.get("still_pending_batches"), 1)
        self.assertGreater(rec.get("pending_git_commit"), 0)
        # The count re-presents on every later region-touching dict call.
        cp = self.checkpoint(now=LATER)
        self.assertGreater(cp.get("pending_git_commit"), 0)
        rr = record_correction_round(self.region, COURSE, batch_id,
                                     {"atom-alpha": 1}, make_config(),
                                     now=LATER)
        # record_correction_round on a committed batch: refusal (not staged)
        # -> refusals never carry the key.
        self.assertEqual(rr.get("result"), "refused")
        self.assertNotIn("pending_git_commit", rr)

    def test_clean_reconcile_then_zero_on_later_calls(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        self.assertEqual(rec.get("fixed_batches"), 1)
        self.assertEqual(rec.get("pending_git_commit"), 0)
        # After the clean close the key is present and 0 on later calls.
        cp = self.checkpoint(now=LATER)
        self.assertIn("pending_git_commit", cp)
        self.assertEqual(cp["pending_git_commit"], 0)
        sub = submit_batch(self.region, COURSE, make_contents(),
                           make_config(), now=LATER)
        self.assertEqual(sub.get("pending_git_commit"), 0)

    def test_two_pending_batches_sum_via_tamper(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        self.submit_and_commit(files={"theta.md": VALID_DOC_THETA},
                               now=LATER)
        # Tamper both landed files -> both batches stay pending.
        for filename, tampered in (("тема-курса.md", VALID_DOC_1_TWIN_DIFF_BYTES),
                                   ("вторая-тема.md",
                                    FRONTMATTER_OK + TOPIC_TWO
                                    + "**Тампер** — описание.\n")):
            with open(os.path.join(self.materials_dir, filename), "w",
                      encoding="utf-8") as fh:
                fh.write(tampered)
        rec = self.reconcile()
        self.assertEqual(rec.get("still_pending_batches"), 2)
        # pending_git_commit sums the manifest files of ALL pending batches
        # (1 + 1 = 2 here).
        self.assertEqual(rec.get("pending_git_commit"), 2)
        cp = self.checkpoint(now=LATER)
        self.assertEqual(cp.get("pending_git_commit"), 2)

    def test_refusal_dicts_never_carry_the_key(self):
        # A refused commit (batch absent) carries no pending_git_commit.
        result = self.commit("00000000-0000-4000-8000-000000000000")
        self.assertEqual(result.get("result"), "refused")
        self.assertNotIn("pending_git_commit", result)
        # An unauthenticated checkpoint refusal carries no key either.
        cp = self.checkpoint(authenticated=False)
        self.assertEqual(cp.get("result"), "refused")
        self.assertNotIn("pending_git_commit", cp)

    def test_zero_when_no_pending_batches(self):
        # Fresh region: every dict call reports zero.
        cp = self.checkpoint()
        self.assertEqual(cp.get("pending_git_commit"), 0)
        rec = self.reconcile()
        self.assertEqual(rec.get("pending_git_commit"), 0)
        self.assertEqual(rec.get("fixed_batches"), 0)
        self.assertEqual(rec.get("still_pending_batches"), 0)

    def test_sweep_keeps_list_shape(self):
        # sweep_abandoned keeps its list shape (sealed pins; B6 deviation).
        self.submit_and_commit()
        result = sweep_abandoned(self.region, COURSE, make_config(),
                                 now=LATER)
        self.assertIsInstance(result, list)


# ---------------------------------------------------------------------------
# AC 10 — reconcile_fixation (B7): idempotent, crash-tail completion, no
# batch-id enumeration, never raises (corrupt meta stays pending).
# ---------------------------------------------------------------------------

class ReconcileTest(PublishTestCase):

    def test_reconcile_flips_pending_to_fixed_when_digests_match(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md":
                                                    VALID_DOC_1})
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        self.assertEqual(rec.get("fixed_batches"), 1)
        self.assertEqual(rec.get("still_pending_batches"), 0)
        self.assertEqual(rec.get("pending_git_commit"), 0)
        meta = read_meta(self.region, batch_id)
        self.assertEqual(meta.get("fixation"), "fixed")

    def test_reconcile_is_idempotent_second_call_fixes_zero(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        first = self.reconcile()
        self.assertEqual(first.get("fixed_batches"), 1)
        before = {"region": dir_snapshot(self.region),
                  "materials": dir_snapshot(self.materials_dir)}
        second = self.reconcile()
        self.assertEqual(second.get("result"), "accepted")
        self.assertEqual(second.get("fixed_batches"), 0)
        self.assertEqual(second.get("still_pending_batches"), 0)
        after = {"region": dir_snapshot(self.region),
                 "materials": dir_snapshot(self.materials_dir)}
        self.assertEqual(after, before,
                         "second reconcile changes nothing (byte-identical)")

    def test_missing_landed_file_stays_pending(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md":
                                                    VALID_DOC_1})
        os.unlink(os.path.join(self.materials_dir, "тема-курса.md"))
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        self.assertEqual(rec.get("fixed_batches"), 0)
        self.assertEqual(rec.get("still_pending_batches"), 1)
        self.assertEqual(rec.get("pending_git_commit"), 1)
        self.assertNotEqual(read_meta(self.region, batch_id).get("fixation"),
                            "fixed")

    def test_digest_divergence_stays_pending(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        with open(os.path.join(self.materials_dir, "тема-курса.md"), "w",
                  encoding="utf-8") as fh:
            fh.write("tampered bytes — honest: not the landed text")
        rec = self.reconcile()
        self.assertEqual(rec.get("still_pending_batches"), 1)
        self.assertEqual(rec.get("fixed_batches"), 0)
        self.assertGreater(rec.get("pending_git_commit"), 0)

    def test_crash_tail_batch_without_manifest_relands_and_stays_pending(self):
        # B7 tail: batch dir still carrying bytes with fixation pending and
        # NO manifest -> reconcile re-lands from those bytes, writes the
        # manifest, removes the bytes, stays pending (git window open).
        files = {"lecture.md": VALID_DOC_1}
        batch_id = self.submit_ok(make_contents(files=files))
        # Crash the first landing (manifest never written; bytes stay).
        state = self._install_crash_hook("тема-курса.md")
        self.commit(batch_id)
        self.assertTrue(state["fired"])
        committed = batch_dir(self.region, batch_id)
        self.assertTrue(os.path.isfile(os.path.join(committed,
                                                    "lecture.md")),
                        "fixture: bytes still in the batch dir")
        self.assertFalse(os.path.isfile(os.path.join(committed,
                                                     "manifest.json")),
                         "fixture: no manifest after the crash")
        rec = self.reconcile()
        self.assertEqual(rec.get("result"), "accepted")
        # Re-landed: the published file exists and is whole.
        self.assertEqual(
            read_bytes(os.path.join(self.materials_dir, "тема-курса.md")),
            VALID_DOC_1.encode("utf-8"))
        # Manifest written; the batch-dir .md bytes removed; still pending
        # (the git window is open).
        self.assertTrue(os.path.isfile(os.path.join(committed,
                                                    "manifest.json")))
        self.assertEqual(self.md_files_in(committed), [],
                         "reconcile removes the batch-dir .md bytes")
        self.assertEqual(rec.get("fixed_batches"), 0)
        self.assertEqual(rec.get("still_pending_batches"), 1)
        self.assertEqual(rec.get("pending_git_commit"), 1)

    def test_reconcile_never_enumerates_batch_ids(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        rec = self.reconcile()
        import re
        uuid_re = re.compile(
            r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}"
            r"-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
        for value in iter_strings(rec):
            self.assertNotRegex(value, uuid_re,
                                "no batch-id enumeration in the reconcile "
                                "dict")
        def key_scan(obj):
            if isinstance(obj, dict):
                for key in obj:
                    if isinstance(key, str):
                        self.assertNotRegex(key, uuid_re,
                                            "no batch-id key in reconcile")
                    key_scan(obj[key])
            elif isinstance(obj, list):
                for item in obj:
                    key_scan(item)
        key_scan(rec)
        self.assertNotIn("batch_ids", rec)
        self.assertNotIn("fixed_batch_ids", rec)

    def test_corrupt_meta_never_raises_stays_pending(self):
        # Never raises: corrupt meta -> stays pending, no raise, refuse-style
        # fault lands as the contents-invalid catch-all ONLY when the fault
        # is unexpected; an unreadable meta is an expected fault.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        batch_id = subtree_ids(self.region, "batches")[0]
        meta_path = os.path.join(batch_dir(self.region, batch_id),
                                 "meta.json")
        with open(meta_path, "w", encoding="utf-8") as fh:
            fh.write("{not json at all")
        try:
            rec = self.reconcile()
        except Exception as exc:  # noqa: BLE001 — never raises contract
            self.fail("reconcile_fixation must never raise (got %r)" % exc)
        self.assertIsInstance(rec, dict)
        self.assertIn(rec.get("result"), ("accepted", "refused"))
        if rec.get("result") == "accepted":
            # The corrupt batch stays pending (never silently fixed).
            self.assertEqual(rec.get("fixed_batches"), 0)

    def test_reconcile_on_absent_region_never_raises(self):
        shutil.rmtree(self.region)
        try:
            rec = reconcile_fixation(self.region,
                                     materials_dir=self.materials_dir)
        except Exception as exc:  # noqa: BLE001
            self.fail("reconcile_fixation must never raise on an absent "
                      "region (got %r)" % (exc,))
        self.assertIsInstance(rec, dict)
        self.assertIn(rec.get("result"), ("accepted", "refused"))


# ---------------------------------------------------------------------------
# AC 9 — checkpoint rebind (B8): the predicate reads the published materials/
# tree (and mat_batches provenance); mat_committed/ is never read; auth
# posture unchanged; the event stays counts-only with the checkpoint_state
# field.
# ---------------------------------------------------------------------------

class CheckpointRebindTest(PublishTestCase):

    def test_empty_materials_with_committed_batch_is_in_progress(self):
        batch_id, _ = self.submit_and_commit(files={"lecture.md":
                                                    VALID_DOC_1})
        # Externally remove the published bytes.
        shutil.rmtree(self.materials_dir)
        result = self.checkpoint()
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(result.get("checkpoint_state"),
                         "authoring-in-progress",
                         "predicate reads the published materials/ tree: "
                         "empty -> in-progress")

    def test_valid_tree_and_provenance_intact_passes(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        result = self.checkpoint()
        self.assertEqual(result.get("result"), "accepted")
        self.assertEqual(result.get("checkpoint_state"), "checkpoint-passed")

    def test_malformed_published_file_flips_to_in_progress(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        # Tamper that BREAKS the format (fail-closed predicate).
        with open(os.path.join(self.materials_dir, "тема-курса.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(BAD_DOC)
        result = self.checkpoint()
        self.assertEqual(result.get("checkpoint_state"),
                         "authoring-in-progress")

    def test_mode_b_provenance_stripped_flips_to_in_progress(self):
        atoms = ["atom-alpha"]
        batch_id = self.submit_ok(make_contents(
            mode="B", atoms=atoms, provenance=full_provenance(atoms),
            files={"lecture.md": VALID_DOC_1}))
        self.commit(batch_id, now=LATER)
        self.assertEqual(self.checkpoint().get("checkpoint_state"),
                         "checkpoint-passed")
        # Strip the provenance from the committed meta (mode-B batches in
        # mat_batches must keep intact provenance).
        meta_path = os.path.join(batch_dir(self.region, batch_id),
                                 "meta.json")
        meta = read_json(meta_path)
        del meta["provenance"]
        with open(meta_path, "w", encoding="utf-8") as fh:
            json.dump(meta, fh)
        result = self.checkpoint(now=LATER)
        self.assertEqual(result.get("checkpoint_state"),
                         "authoring-in-progress")

    def test_mat_committed_decoy_is_ignored_entirely(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        # Plant a decoy committed subtree with a broken batch: mat_committed
        # is NEVER read by the rebind predicate.
        decoy = os.path.join(self.region, "mat_committed",
                             "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb2")
        os.makedirs(decoy)
        with open(os.path.join(decoy, "meta.json"), "w",
                  encoding="utf-8") as fh:
            json.dump({"state": "submitted", "mode": "A"}, fh)
        with open(os.path.join(decoy, "broken.md"), "w",
                  encoding="utf-8") as fh:
            fh.write(BAD_DOC)
        result = self.checkpoint()
        self.assertEqual(result.get("checkpoint_state"),
                         "checkpoint-passed",
                         "the decoy mat_committed/ tree must not influence "
                         "the state")

    def test_auth_posture_unchanged_zero_side_effects(self):
        batch_id = self.submit_ok()
        before = region_tree(self.region)
        result = self.checkpoint(authenticated=False)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(result.get("code"),
                         "mat.round.checkpoint_unauthenticated")
        after = region_tree(self.region)
        self.assertEqual(after, before,
                         "non-True auth: zero side effects (no CRJ growth)")

    def test_checkpoint_event_counts_only_plain_linkage(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        self.checkpoint()
        events = [e for e in crj_entries(self.region)
                  if e.get("kind") == "mat.checkpoint_evaluation"]
        self.assertTrue(events)
        entry = events[-1]
        self.assertIn("checkpoint_state", entry,
                      "field checkpoint_state only")
        for value in iter_strings(entry):
            self.assertTrue(
                value in CRJ_KINDS
                or value.startswith("mat.")
                or value in ("checkpoint-passed", "authoring-in-progress"),
                "checkpoint event must stay counts-only/enum, got %r"
                % value)

    def test_result_shape_gains_only_pending_git_commit(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        result = self.checkpoint()
        self.assertEqual(set(result.keys()),
                         {"result", "checkpoint_state", "pending_git_commit"},
                         "the result shape gains ONLY pending_git_commit")

    def test_idempotent_repeated_calls_same_state(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        first = self.checkpoint()
        second = self.checkpoint(now=LATER)
        self.assertEqual(first.get("checkpoint_state"),
                         second.get("checkpoint_state"))

    def test_no_batch_enumeration_leaves_the_surface(self):
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        result = self.checkpoint()
        for value in iter_strings(result):
            self.assertNotIn("mat_batches", value)
            self.assertNotIn("batch", value)


# ---------------------------------------------------------------------------
# AC 12 — leak probe extended to the landing cycle + CRJ untouched (B10) +
# digests hex-only (no text leaks through the manifest into reports).
# ---------------------------------------------------------------------------

class CrjUntouchedLeakTest(PublishTestCase):

    def test_planted_text_never_reaches_the_crj_through_landing(self):
        files = {"probe.md": PROBE_DOC, "probe2.md": PROBE_DOC_2}
        batch_id, _ = self.submit_and_commit(files=files)
        self.reconcile()
        self.checkpoint(now=LATER)
        entries = crj_entries(self.region)
        # Orchestrator adjudication (iteration 1): the sealed commit posture
        # writes NO CRJ commit event and reconcile is not a journaling act
        # (B10, pinned by test_commit_writes_no_crj_entry...), so the real
        # lifecycle floors at submission + checkpoint_evaluation = 2.
        self.assertGreaterEqual(len(entries), 2,
                                "non-vacuous scan: the lifecycle journaled "
                                "real entries")
        for lineno, entry in enumerate(entries):
            for value in iter_strings(entry):
                self.assertNotIn(LEAK_PROBE_TOKEN, value,
                                 "CRJ line %d leaks planted material text"
                                 % lineno)
                self.assertNotIn(LEAK_PROBE_TOKEN_2, value,
                                 "CRJ line %d leaks planted material text"
                                 % lineno)
        # Positive control: the published file carries the probe token.
        with open(os.path.join(self.materials_dir, "тема-курса.md"),
                  encoding="utf-8") as fh:
            self.assertIn(LEAK_PROBE_TOKEN, fh.read())

    def test_manifest_digests_are_hex_only(self):
        files = {"probe.md": PROBE_DOC}
        batch_id, _ = self.submit_and_commit(files=files)
        manifest = read_manifest(self.region, batch_id)
        self.assertIsInstance(manifest, dict)
        import re
        hex_re = re.compile(r"^[0-9a-f]{64}$")
        digests = manifest.get("files", {})
        self.assertTrue(digests, "manifest carries per-slug digests")
        for slug, digest in digests.items():
            self.assertRegex(digest, hex_re,
                             "manifest digest must be sha256 hex only")
            self.assertNotIn(LEAK_PROBE_TOKEN, digest)

    def test_pending_git_commit_is_an_int_never_text(self):
        _, commit_result = self.submit_and_commit(files={"probe.md":
                                                         PROBE_DOC})
        value = commit_result.get("pending_git_commit")
        # Orchestrator adjudication (iteration 1): the window is OPEN at
        # commit (one landed file) and a CLEAN reconcile closes it
        # (digests match -> fixed -> 0, pinned by
        # test_reconcile_flips_pending_to_fixed_when_digests_match). The
        # int-never-text contract is checked on the open window.
        self.assertIsInstance(value, int)
        self.assertNotIsInstance(value, bool)
        self.assertEqual(value, 1)
        result = self.reconcile()
        closed = result.get("pending_git_commit")
        self.assertIsInstance(closed, int)
        self.assertNotIsInstance(closed, bool)
        self.assertEqual(closed, 0)

    def test_crj_kinds_stay_the_closed_five(self):
        # No sixth kind: the collision/publish cycle adds no CRJ vocabulary.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        self.reconcile()
        self.checkpoint(now=LATER)
        for entry in crj_entries(self.region):
            self.assertIn(entry.get("kind"), CRJ_KINDS)

    def test_supersession_cause_never_rides_the_chain(self):
        # The supersession mode rides the region-side manifest only.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        batch_id2 = self.submit_ok(
            make_contents(files={"lecture.md": VALID_DOC_1_TWIN_DIFF_BYTES},
                          supersession="replace"), now=LATER)
        self.commit(batch_id2, now=LATER)
        chain_text = ""
        with open(crj_file(self.region), encoding="utf-8") as fh:
            chain_text = fh.read()
        self.assertNotIn("replace", chain_text,
                         "supersession cause must never ride the CRJ chain "
                         "(free text is a counts violation)")
        self.assertNotIn("supersession", chain_text)
        manifest = read_manifest(self.region, batch_id2)
        self.assertEqual(manifest.get("supersession"), "replace")

    def test_purge_does_not_extend_to_materials_bytes(self):
        # Declared residual: purge_authoring_region is NOT extended — the
        # published materials/ bytes survive the region teardown.
        self.submit_and_commit(files={"lecture.md": VALID_DOC_1})
        staged = self.submit_ok()
        result = purge_authoring_region(self.region, COURSE, True)
        self.assertEqual(result.get("result"), "accepted")
        self.assertFalse(os.path.exists(self.region))
        self.assertTrue(os.path.isfile(
            os.path.join(self.materials_dir, "тема-курса.md")),
            "materials/ bytes survive the purge (declared residual)")


if __name__ == "__main__":
    unittest.main()
