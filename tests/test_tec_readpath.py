"""Behavioral tests for Technician read-path (Phase 3).

Spec anchors:
- docs/spec/technician-read-path/index.md §2–§7 — mastery picture as pure
  function, output neutrality, three never-collapsed derivations, version_token
  derivation/validation with the layered failed-validation policy (one silent
  fresh re-read, second failure = ordinary step abort), cache invalidation,
  alias resolution at query time (never retro-edit), ephemeral derivations,
  read-path audit enumeration, consistency-not-authentication.
- docs/spec/technician-contract/index.md §6 — verify-before-serving-picture
  fail-closed; tec.read.* namespace; hash-vs-value; refusal journaling.
- sessions/sess-technician-journal-model/consensus-doc.md §2 — version_token
  resolution events enumerate into SAJ; CJ records the call's own computation.
- technician-impl-decisions/ADR.md Decision 2 (hash canon via technician.canon,
  EVIDENCE_CHECKSUM_TAG / INPUT_HASH_TAG), Decision 4 (exit classes 0/1/5).
- docs/spec/learning-process/index.md §4 — stored inventory, views not stored.

Import convention: every name imports from `technician.readpath` directly at
module import time; against the pre-implementation tree this suite fails with
ModuleNotFoundError — the expected red baseline (anti-reversed-TDD). The
`tests` package is a plain directory (unittest discovery namespace), so no
__init__.py shim here.

Testable surface (frozen by target-task AC #1):
- technician.readpath exports: derive_version_token, read_picture,
  PictureCache, READ_CODES, EXIT_CLASS.
- Result dicts carry exactly {"code", "exit_class", "picture", "token",
  "attempts", "events"}; derive carries {"code", "input_hash", "step_id",
  "token"}. Every code maps through EXIT_CLASS into {0, 1, 5}.

Scope of assertions: behavior-level only — returned dicts, injected-cache
observations (__len__/put counts/probe subclass), and raw bytes/parsed JSONL
of the documented artifacts (store.jsonl, announcements.jsonl, cj.jsonl,
saj.jsonl, scope.json). Internal layout beyond those artifacts is never
asserted. Fixtures are built through the REAL write gates
(technician.gates.announce_step/append_token); the orphan row is injected
through the backend append seam exactly like the Phase-2 orphan fixture.
"""
import json
import os
import tempfile
import unittest

from technician.canon import (EVIDENCE_CHECKSUM_TAG, INPUT_HASH_TAG,
                              canon_json, hash_payload)
from technician.gates import append_token, announce_step
from technician.journal import (CjChain, ChainIntegrityError, SAJ_KINDS,
                                ScopeStore)
from technician.readpath import (EXIT_CLASS, READ_CODES, PictureCache,
                                 derive_version_token, read_picture)

# ---------------------------------------------------------------------------
# Fixtures — fixed literal lowercase canonical UUID v4 strings; never
# wall-clock (injected clock pops from a list of ints). Sense/item identifiers
# include non-ASCII Cyrillic values for the AC #8 hash-vs-value scan.
# ---------------------------------------------------------------------------

STUDENT_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"   # primary scope
STUDENT_B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"   # foreign scope

STEP_1 = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"      # announced first
STEP_2 = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"      # newest accepted append
STEP_LATER = "eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"  # later announcement

SENSE_1 = "смысл-первый"
SENSE_2 = "СМЫСЛ_XYZ"          # AC #8 characteristic sense id
SENSE_3 = "sense-third"
SENSE_ALIAS = "alias-zeta"     # resolves through the CURRENT alias map only

ITEM_ID = "АЙТЕМ_ABC"          # AC #8 characteristic item id
OUTCOME_OK = "correct"         # AC #8 outcome value

KM_EMPTY = {"links": [], "aliases": {}}


def _no_levels():
    return {}


def read_bytes(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as fh:
        return fh.read()


def read_lines(path):
    """Raw JSONL lines of one file, parsed; [] when absent."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh if ln.strip()]


def _parse_lines(raw_bytes):
    """Parse raw JSONL bytes into entry dicts (tamper fixture helper)."""
    return [json.loads(ln) for ln in raw_bytes.decode("utf-8").splitlines()
            if ln.strip()]


def iter_json_values(obj):
    """Yield every scalar value (object keys included) nested anywhere in obj."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from iter_json_values(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_json_values(v)
    else:
        yield obj


class ReadPathTestCase(unittest.TestCase):
    """Base: fresh TemporaryDirectory per test, injected clock, store fixture
    builders. All durable state lives under data_dir; nothing relies on the
    wall clock."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-read-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name
        self.clock_values = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000,
                             9000, 10000, 11000, 12000, 13000, 14000, 15000,
                             16000]
        self.store = ScopeStore(self.data_dir,
                                clock=lambda: self.clock_values.pop(0))

    # -- artifact paths ----------------------------------------------------

    @property
    def store_path(self):
        return os.path.join(self.data_dir, "store.jsonl")

    @property
    def cj_path(self):
        return os.path.join(self.data_dir, "cj.jsonl")

    @property
    def saj_path(self):
        return os.path.join(self.data_dir, "saj.jsonl")

    @property
    def announcements_path(self):
        return os.path.join(self.data_dir, "announcements.jsonl")

    @property
    def scope_path(self):
        return os.path.join(self.data_dir, "scope.json")

    # -- fixture builders (the REAL write gates) ----------------------------

    def announce(self, step_id=STEP_1, declared_token_count=5,
                 purpose_flag=None, student_scope=STUDENT_A):
        return announce_step(self.store, step_id, student_scope,
                             purpose_flag=purpose_flag,
                             declared_token_count=declared_token_count)

    def add_token(self, step_id=STEP_1, sense_id=SENSE_1, item_id=ITEM_ID,
                  outcome=OUTCOME_OK, feedback_delivered=True,
                  student_scope=STUDENT_A):
        return append_token(self.store, step_id, student_scope,
                            sense_id=sense_id, item_id=item_id,
                            outcome=outcome,
                            feedback_delivered=feedback_delivered)

    def seed_two_appends(self):
        """Happy-walk fixture: announce(2 tokens) + two distinct appends.

        After this walk the latest accepted-append computation entry belongs
        to STEP_2; the derived version_token references STEP_2.
        """
        res = []
        res.append(self.announce(STEP_1, declared_token_count=2))
        res.append(self.add_token(step_id=STEP_1, sense_id=SENSE_1))
        res.append(self.announce(STEP_2, declared_token_count=2))
        res.append(self.add_token(step_id=STEP_2, sense_id=SENSE_2))
        for r in res:
            self.assertTrue(r["accepted"])
            self.assertFalse(r["replay"])
        return res

    def inject_orphan_row(self, sense_id=SENSE_3):
        """Append a store row straight through the backend seam WITHOUT any
        matching accepted CJ computation entry — an ORPHAN, never countable
        (same posture as gates.py P5)."""
        self.store._append_store_row({
            "step_id": STEP_1,
            "sense_id": sense_id,
            "item_id": ITEM_ID,
            "outcome": OUTCOME_OK,
            "feedback_delivered": True,
            "retention_class": "formative",
        })

    def fresh_store(self):
        """Second ScopeStore object over the same dir (determinism walk)."""
        return ScopeStore(self.data_dir,
                          clock=lambda: self.clock_values.pop(0))

    def snapshot_pure_artifacts(self):
        """Byte content of store.jsonl / announcements.jsonl / scope.json."""
        out = {}
        for name in ("store.jsonl", "announcements.jsonl", "scope.json"):
            out[name] = read_bytes(os.path.join(self.data_dir, name))
        return out

    # -- result-shape helpers ----------------------------------------------

    RESULT_KEYS = {"code", "exit_class", "picture", "token", "attempts",
                   "events"}
    DERIVE_KEYS = {"code", "input_hash", "step_id", "token"}

    def assert_result_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), self.RESULT_KEYS)
        self.assertIn(result["code"], READ_CODES)
        self.assertIn(result["code"], EXIT_CLASS)
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])
        self.assertIn(result["exit_class"], (0, 1, 5))
        self.assertIsInstance(result["attempts"], int)
        self.assertIsInstance(result["events"], list)
        for ev in result["events"]:
            self.assertIsInstance(ev, str)

    def assert_derive_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), self.DERIVE_KEYS)
        self.assertEqual(result["code"], "tec.read.accepted")
        self.assertRegex(result["input_hash"], r"^[0-9a-f]{64}$")
        self.assertIsInstance(result["token"], dict)
        self.assertEqual(set(result["token"].keys()),
                         {"input_hash", "step_id"})
        self.assertEqual(result["token"]["input_hash"], result["input_hash"])
        self.assertEqual(result["token"]["step_id"], result["step_id"])

    # -- cross-cutting scans ------------------------------------------------

    def assert_no_identity_leak(self):
        """AC #8: hash-vs-value scan over EVERY line of cj.jsonl and saj.jsonl.

        Forbidden set: sense/item/outcome values and BOTH student UUIDs.
        Step-id identifiers are allowed (frozen Phase-2 exception). Values are
        scanned PARSED (canon_json escapes non-ASCII, so raw-byte needles
        could never match).
        """
        forbidden = [SENSE_1, SENSE_2, SENSE_3, SENSE_ALIAS, ITEM_ID,
                     OUTCOME_OK, STUDENT_A, STUDENT_B]
        for path in (self.cj_path, self.saj_path):
            entries = read_lines(path)
            for lineno, line in enumerate(entries):
                string_values = {v for v in iter_json_values(line)
                                 if isinstance(v, str)}
                for needle in forbidden:
                    self.assertNotIn(needle, string_values,
                                     "%s line %d leaks %r as a JSON value"
                                     % (os.path.basename(path), lineno,
                                        needle))
        # Positive control: the characteristic values DO live in store rows.
        rows = read_lines(self.store_path)
        self.assertTrue(rows)

    def count_journal_growth(self, before_cj, before_saj, expected_cj_delta,
                             expected_saj_delta):
        after_cj = read_lines(self.cj_path)
        after_saj = read_lines(self.saj_path)
        self.assertEqual(len(after_cj) - len(before_cj), expected_cj_delta,
                         "CJ growth wrong across the call")
        self.assertEqual(len(after_saj) - len(before_saj), expected_saj_delta,
                         "SAJ growth wrong across the call")
        return after_cj, after_saj


# ---------------------------------------------------------------------------
# AC #1 — module surface
# ---------------------------------------------------------------------------

class ModuleSurfaceTest(unittest.TestCase):
    """AC #1: exact frozen export surface, closed code/exit enums, canon-only
    hashing, construction touches nothing."""

    def test_readpath_exports_exactly_the_frozen_names(self):
        import technician.readpath as readpath
        expected = {"derive_version_token", "read_picture", "PictureCache",
                    "READ_CODES", "EXIT_CLASS"}
        public = {n for n in vars(readpath) if not n.startswith("_")}
        self.assertEqual(public, expected,
                         "readpath public surface must be exactly AC #1 names")

    def test_every_emitted_code_is_registered_and_exit_mapped(self):
        for code in READ_CODES:
            self.assertIsInstance(code, str)
            self.assertTrue(code.startswith("tec.read."),
                            "read codes must stay namespaced tec.read.*: %s"
                            % code)
            self.assertIn(code, EXIT_CLASS,
                          "every emitted code needs an EXIT_CLASS entry")
        for code, cls in EXIT_CLASS.items():
            self.assertIsInstance(cls, int)
            self.assertIn(cls, (0, 1, 5))  # ADR D4 read-path table only
        # The four documented state-machine outcomes exist in the enums.
        documented = {"tec.read.accepted", "tec.read.recovered-fresh-reread",
                      "tec.read.step-aborted",
                      "tec.read.chain-verify-failed"}
        self.assertTrue(documented <= set(READ_CODES),
                        "documented outcome codes missing from READ_CODES")
        self.assertTrue(documented <= set(EXIT_CLASS),
                        "documented outcome codes missing from EXIT_CLASS")

    def test_exit_table_maps_each_logical_class(self):
        # ADR D4: validated/accepted -> 0; stale/abort/unverifiable -> 1;
        # chain fail-closed -> 5. One representative from each family.
        self.assertEqual(EXIT_CLASS["tec.read.accepted"], 0)
        self.assertEqual(EXIT_CLASS["tec.read.recovered-fresh-reread"], 0)
        self.assertEqual(EXIT_CLASS["tec.read.step-aborted"], 1)
        self.assertEqual(EXIT_CLASS["tec.read.chain-verify-failed"], 5)

    def test_hashes_go_through_canon_only_no_adhoc_hashlib(self):
        import inspect
        import technician.readpath as readpath
        src = inspect.getsource(readpath)
        self.assertNotIn("hashlib", src,
                         "readpath must hash via technician.canon only (AC #1)")

    def test_constructing_cache_touches_nothing_on_disk(self):
        d = tempfile.mkdtemp(prefix="tec-read-empty-")
        try:
            cache = PictureCache()
            self.assertEqual(os.listdir(d), [])  # unrelated empty dir stays
            self.assertEqual(len(cache), 0)
            cache.invalidate()  # safe on an empty cache
            self.assertEqual(len(cache), 0)
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------
# Journal-layer precondition: the approved one-value SAJ_KINDS extension
# ---------------------------------------------------------------------------

class SajKindExtensionTest(unittest.TestCase):
    """Post-change expectation (legitimately RED at baseline): the Code
    Author extends the closed SAJ kind enum by EXACTLY
    "version-token-resolution"; until then ScopeStore rejects the entry."""

    def test_saj_knowledge_extended_by_exactly_one_value(self):
        self.assertIsInstance(SAJ_KINDS, tuple)
        self.assertIn("version-token-resolution", SAJ_KINDS)
        # Closed enum discipline: unchanged members + exactly the new value.
        self.assertEqual(set(SAJ_KINDS), {
            "announced-scope", "flagged-announcement", "rejected-append",
            "version-token-resolution", "purge-event"})

    def test_scope_store_accepts_a_version_token_resolution_entry(self):
        d = tempfile.mkdtemp(prefix="tec-saj-kind-")
        try:
            store = ScopeStore(d, clock=lambda: 4242)
            store._append_saj({
                "kind": "version-token-resolution",
                "step_id": STEP_1,
                "reason_code": "tec.read.token-validated",
                "timestamp": 4242,
                "retention_class": "formative",
            })
            entries = store.read_saj()
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["kind"], "version-token-resolution")
            # Existing closed field set — distinguished by context and
            # reason_code only, never a new field (read-path §7).
            self.assertEqual(set(entries[0].keys()), {
                "kind", "step_id", "reason_code", "timestamp",
                "retention_class"})
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC #2 — three derivations never collapsed; token staleness per field
# ---------------------------------------------------------------------------

class DerivationTest(ReadPathTestCase):

    def test_three_derivations_pairwise_differ_and_token_binds_latest_step(self):
        self.seed_two_appends()
        km = {"links": [{"src": SENSE_1, "dst": SENSE_2, "rel": "refines"}],
              "aliases": {}}
        d = derive_version_token(self.store, levels_provider=_no_levels,
                                 km=km)
        self.assert_derive_shape(d)
        # step_id binds to the LATEST accepted-append computation entry.
        accepted = [e for e in read_lines(self.cj_path)
                    if e.get("kind") == "computation"
                    and e.get("reason_code") == "tec.write.accepted"]
        self.assertTrue(accepted)
        self.assertEqual(d["step_id"], accepted[-1]["step_id"])
        self.assertEqual(d["step_id"], STEP_2)

        r = read_picture(self.store, levels_provider=_no_levels, km=km)
        self.assert_result_shape(r)
        input_hash = r["token"]["input_hash"]
        evidence_hex = d["input_hash"]  # the picture input-hash hex64

        # Per-sense evidence checksum via EVIDENCE_CHECKSUM_TAG (target-task
        # Architecture block — recomputed per query, never a second truth).
        backed = []
        for entry in read_lines(self.store_path):
            if entry["sense_id"] != SENSE_2:
                continue
            backed.append(hash_payload(INPUT_HASH_TAG, {
                "step_id": entry["step_id"], "sense_id": entry["sense_id"],
                "item_id": entry["item_id"], "outcome": entry["outcome"],
                "feedback_delivered": entry["feedback_delivered"]}))
        checksum = hash_payload(EVIDENCE_CHECKSUM_TAG, {
            "sense_id": SENSE_2, "token_identities": sorted(backed)})

        self.assertRegex(evidence_hex, r"^[0-9a-f]{64}$")
        # Pairwise differ (never collapsed, read-path §3).
        self.assertNotEqual(checksum, input_hash)
        self.assertNotEqual(checksum, canon_json(d["token"]))
        self.assertNotEqual(input_hash, canon_json(d["token"]))

    def test_recomputation_from_same_records_is_byte_identical(self):
        self.seed_two_appends()
        km = {"links": [{"src": SENSE_1, "dst": SENSE_2, "rel": "extends"}],
              "aliases": {}}
        first = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)
        again = derive_version_token(self.fresh_store(),
                                     levels_provider=_no_levels, km=km)
        self.assertEqual(first["input_hash"], again["input_hash"])
        self.assertEqual(canon_json(first["token"]),
                         canon_json(again["token"]))

    def test_wrong_step_id_alone_is_stale(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        good = derive_version_token(self.store, levels_provider=_no_levels,
                                    km=km)
        bad_step = {"input_hash": good["input_hash"],
                    "step_id": "ffffffff-ffff-4fff-8fff-ffffffffffff"}
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=bad_step)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.step-aborted")
        self.assertEqual(r["exit_class"], 1)

    def test_wrong_input_hash_alone_is_stale(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        good = derive_version_token(self.store, levels_provider=_no_levels,
                                    km=km)
        bad_hash = {"input_hash": "0" * 64, "step_id": good["step_id"]}
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=bad_hash)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.step-aborted")
        self.assertEqual(r["exit_class"], 1)

    def test_derive_on_empty_scope_yields_none_step_id(self):
        self.announce(STEP_1, declared_token_count=0)
        d = derive_version_token(self.store, levels_provider=_no_levels,
                                 km=KM_EMPTY)
        self.assert_derive_shape(d)
        self.assertIsNone(d["step_id"])
        self.assertIsNone(d["token"]["step_id"])


# ---------------------------------------------------------------------------
# AC #3 — determinism & purity; structural vs name-only km edits; aliases
# ---------------------------------------------------------------------------

class PurityEditTest(ReadPathTestCase):

    def test_name_only_km_edit_changes_neither_hash_nor_picture(self):
        self.seed_two_appends()
        base_link = {"src": SENSE_1, "dst": SENSE_2, "rel": "refines"}
        km_before = {"links": [dict(base_link)], "aliases": {}}
        r_before = read_picture(self.store, levels_provider=_no_levels,
                                km=km_before)
        self.assertEqual(r_before["code"], "tec.read.accepted")
        h_before = r_before["token"]["input_hash"]
        pic_before = canon_json(r_before["picture"])

        km_after = {"links": [dict(base_link, display_name="Тема один")],
                    "aliases": {}}
        r_after = read_picture(self.store, levels_provider=_no_levels,
                               km=km_after)
        self.assertEqual(r_after["token"]["input_hash"], h_before,
                         "name-only edit must not change the input-hash")
        self.assertEqual(canon_json(r_after["picture"]), pic_before,
                         "name-only edit must not change the picture")

    def test_topology_edit_changes_hash_and_redrives_clusters(self):
        self.seed_two_appends()
        km_before = {"links": [{"src": SENSE_1, "dst": SENSE_2,
                                "rel": "refines"}], "aliases": {}}
        r_before = read_picture(self.store, levels_provider=_no_levels,
                                km=km_before)
        h_before = r_before["token"]["input_hash"]

        km_after = {"links": [{"src": SENSE_1, "dst": SENSE_2,
                               "rel": "requires"}], "aliases": {}}
        r_after = read_picture(self.store, levels_provider=_no_levels,
                               km=km_after)
        self.assertNotEqual(r_after["token"]["input_hash"], h_before,
                            "topology edit must change the input-hash")
        self.assertIn("weak_clusters", r_after["picture"])

    def test_alias_map_edit_changes_hash_regroups_and_never_retro_edits(self):
        # Two separate stores (fresh dirs): identical written records, one
        # with an EMPTY alias map and one whose CURRENT map resolves
        # SENSE_2 -> SENSE_3. Comparing their pictures proves alias
        # resolution happens at query time while the stored records are
        # untouched.
        self.seed_two_appends()
        store_rows_before = read_bytes(self.store_path)
        ann_before = read_bytes(self.announcements_path)

        km_old = {"links": [{"src": SENSE_1, "dst": SENSE_2,
                             "rel": "refines"}], "aliases": {}}
        r_old = read_picture(self.store, levels_provider=_no_levels,
                             km=km_old)
        km_new = {"links": [{"src": SENSE_1, "dst": SENSE_2,
                             "rel": "refines"}],
                  "aliases": {SENSE_2: SENSE_3}}
        r_new = read_picture(self.store, levels_provider=_no_levels,
                             km=km_new)

        # Alias-affecting edit changes the input-hash (read-path §4).
        self.assertNotEqual(r_new["token"]["input_hash"],
                            r_old["token"]["input_hash"])
        # The new picture regroups through the NEW canonical id: every
        # picture occurrence of SENSE_2 is replaced by SENSE_3.
        # (Phase-2 precedent: canon_json ensure_ascii=True escapes non-ASCII,
        # so raw-text containment is vacuous — walk PARSED values instead.)
        old_values = set(v for v in iter_json_values(r_old["picture"])
                         if isinstance(v, str))
        new_values = set(v for v in iter_json_values(r_new["picture"])
                         if isinstance(v, str))
        self.assertIn(SENSE_2, old_values)
        self.assertNotIn(SENSE_2, new_values)
        self.assertIn(SENSE_3, new_values)
        # NEVER retro-edited: stored artifacts byte-identical across reads.
        self.assertEqual(read_bytes(self.store_path), store_rows_before)
        self.assertEqual(read_bytes(self.announcements_path), ann_before)

    def test_determinism_across_two_store_objects_and_calls(self):
        self.seed_two_appends()
        km = {"links": [{"src": SENSE_1, "dst": SENSE_2, "rel": "refines"}],
              "aliases": {}}
        levels = lambda: {SENSE_1: 2, SENSE_2: 1}
        r1 = read_picture(self.store, levels_provider=levels, km=km)
        r2 = read_picture(self.fresh_store(), levels_provider=levels, km=km)
        self.assertEqual(r1["code"], "tec.read.accepted")
        self.assertEqual(r2["code"], "tec.read.accepted")
        self.assertEqual(canon_json(r1["picture"]), canon_json(r2["picture"]))
        self.assertEqual(r1["token"]["input_hash"], r2["token"]["input_hash"])


# ---------------------------------------------------------------------------
# AC #4 — output neutrality: frozen keys, zero ordering/classification fields
# ---------------------------------------------------------------------------

class NeutralityTest(ReadPathTestCase):

    FORBIDDEN_KEYS = {"rank", "position", "classification", "score", "order",
                      "priority", "index", "weight", "queue_position"}

    def test_picture_keys_are_exactly_the_frozen_three(self):
        self.seed_two_appends()
        r = read_picture(self.store, levels_provider=_no_levels,
                         km={"links": [], "aliases": {}})
        self.assertEqual(r["code"], "tec.read.accepted")
        self.assertEqual(set(r["picture"].keys()), {
            "weak_clusters", "repetition_queue", "staleness"})

    def test_no_rank_or_position_fields_anywhere_in_the_picture(self):
        self.seed_two_appends()
        levels = lambda: {SENSE_1: 3, SENSE_2: 1, SENSE_3: None}
        r = read_picture(self.store, levels_provider=levels,
                         km={"links": [{"src": SENSE_1, "dst": SENSE_2,
                                        "rel": "extends"}], "aliases": {}})
        seen_keys = set()

        def walk(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    seen_keys.add(k)
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)

        walk(r["picture"])
        leaked = self.FORBIDDEN_KEYS & seen_keys
        self.assertFalse(leaked,
                         "forbidden ranking keys present in picture: %s"
                         % sorted(leaked))

    def test_queue_entries_carry_exactly_sense_id_and_level(self):
        self.seed_two_appends()
        levels = lambda: {SENSE_1: 3, SENSE_2: 1}
        r = read_picture(self.store, levels_provider=levels,
                         km={"links": [], "aliases": {}})
        queue = r["picture"]["repetition_queue"]
        self.assertIsInstance(queue, list)
        for entry in queue:
            self.assertEqual(set(entry.keys()), {"sense_id", "level"})

    def test_cluster_entries_are_sorted_canonical_id_lists(self):
        # Several connected senses plus a token-only singleton: every cluster
        # entry must be a sorted plain list of canonical sense-id strings.
        self.seed_two_appends()
        km = {"links": [
            {"src": SENSE_1, "dst": SENSE_2, "rel": "refines"},
            {"src": SENSE_2, "dst": SENSE_3, "rel": "requires"}],
            "aliases": {}}
        r = read_picture(self.store, levels_provider=_no_levels, km=km)
        clusters = r["picture"]["weak_clusters"]
        self.assertIsInstance(clusters, list)
        flat = []
        for cluster in clusters:
            self.assertIsInstance(cluster, list)
            for cid in cluster:
                self.assertIsInstance(cid, str)
            self.assertEqual(cluster, sorted(cluster),
                             "cluster entries must be sorted id lists")
            flat.extend(cluster)
        # Canonical ids only: the unresolved alias never appears raw.
        self.assertNotIn(SENSE_ALIAS, flat)


# ---------------------------------------------------------------------------
# AC #5 — validation / recovery state machine with exact SAJ sequences
# ---------------------------------------------------------------------------

class ValidationStateMachineTest(ReadPathTestCase):

    def _read_saj_vtr(self):
        return [e for e in read_lines(self.saj_path)
                if e.get("kind") == "version-token-resolution"]

    def test_validated_path_single_saj_entry_exit_zero_attempts_one(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        token = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]
        before_cj = read_lines(self.cj_path)
        before_saj = read_lines(self.saj_path)
        pure_before = self.snapshot_pure_artifacts()

        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=token)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.accepted")
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(r["attempts"], 1)
        self.assertEqual(r["events"], ["validated"])
        self.assertIsNotNone(r["picture"])
        # Exact growth: +1 native CJ computation, +1 SAJ validated entry.
        _, after_saj = self.count_journal_growth(before_cj, before_saj, 1, 1)
        # Pure artifacts byte-identical across the read.
        self.assertEqual(self.snapshot_pure_artifacts(), pure_before)
        # Exactly one SAJ entry, bound to the referenced step, inherited
        # retention class, documented reason code, existing field set.
        vtr = self._read_saj_vtr()
        self.assertEqual(len(vtr), 1)
        e = vtr[-1]
        self.assertEqual(set(e.keys()), {"kind", "step_id", "reason_code",
                                         "timestamp", "retention_class"})
        self.assertEqual(e["step_id"], STEP_2)
        self.assertEqual(e["reason_code"], "tec.read.token-validated")
        self.assertEqual(e["retention_class"], "formative")
        self.assertIsInstance(e["timestamp"], int)
        # The native CJ entry is this call's OWN computation fact.
        cj_new = read_lines(self.cj_path)[-1]
        self.assertEqual(cj_new["kind"], "computation")
        self.assertEqual(cj_new["reason_code"], "tec.read.accepted")

    def test_stale_then_recovered_both_saj_entries_under_step_id(self):
        # Stale scenario: the presented token predates a committed append —
        # its input_hash matches no current derivation; the fresh re-read
        # reconciles because the RE-DERIVED token (post-append) is served.
        self.announce(STEP_1, declared_token_count=5)
        self.assertTrue(self.add_token(step_id=STEP_1,
                                       sense_id=SENSE_1)["accepted"])
        km = {"links": [], "aliases": {}}
        stale_token = derive_version_token(
            self.store, levels_provider=_no_levels, km=km)["token"]

        # Concurrent committed append advances the derivation past the token.
        self.assertTrue(self.add_token(step_id=STEP_1,
                                       sense_id=SENSE_2)["accepted"])

        before_cj = read_lines(self.cj_path)
        before_saj = read_lines(self.saj_path)
        pure_before = self.snapshot_pure_artifacts()

        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=stale_token)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.recovered-fresh-reread")
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(r["attempts"], 2)
        self.assertEqual(r["events"], ["stale", "fresh-reread"])
        self.assertIsNotNone(r["picture"])
        # The recovered call proceeds on CORRECTED data: the served token is
        # the fresh derivation, not the presented stale one.
        self.assertNotEqual(canon_json(r["token"]),
                            canon_json(stale_token))
        self.assertEqual(r["token"]["step_id"], STEP_1)
        self.assertNotEqual(r["token"]["input_hash"],
                            stale_token["input_hash"])
        # Exact growth: +1 CJ computation, +2 SAJ (token-stale AND
        # fresh-reread), both under the step's step_id.
        _, after_saj = self.count_journal_growth(before_cj, before_saj, 1, 2)
        self.assertEqual(self.snapshot_pure_artifacts(), pure_before)
        reason_codes = [e["reason_code"] for e in self._read_saj_vtr()]
        self.assertEqual(reason_codes, ["tec.read.token-stale",
                                        "tec.read.fresh-reread"])
        for e in self._read_saj_vtr():
            self.assertEqual(e["kind"], "version-token-resolution")
            self.assertEqual(e["step_id"], STEP_1,
                             "both recovery entries bind under the step id")
            self.assertEqual(e["retention_class"], "formative")
        # Zero Student-visible differentiation promise: shape identical to
        # the validated path apart from code/events.
        self.assertEqual(set(r.keys()), self.RESULT_KEYS)

    def test_second_failure_aborts_exit_one_picture_none_store_unchanged(self):
        # Abort scenario: the presented token matches NEITHER the current nor
        # the post-reread derivation (fabricated hash with a plausible
        # step_id) — the mismatching token aborts on the recovery attempt.
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        good = derive_version_token(self.store, levels_provider=_no_levels,
                                    km=km)
        bogus = {"input_hash": "0" * 64, "step_id": good["step_id"]}
        self.assertNotEqual(bogus["input_hash"], good["input_hash"])

        before_cj = read_lines(self.cj_path)
        before_saj = read_lines(self.saj_path)
        pure_before = self.snapshot_pure_artifacts()

        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=bogus)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.step-aborted")
        self.assertEqual(r["exit_class"], 1)
        self.assertIsNone(r["picture"])
        self.assertIsNone(r["token"])
        self.assertEqual(r["attempts"], 2)
        self.assertEqual(r["events"], ["stale", "aborted"])
        # Zero evidence growth: store.jsonl / announcements / scope marker
        # byte-identical; exactly +1 CJ computation +1 SAJ step-aborted.
        self.assertEqual(self.snapshot_pure_artifacts(), pure_before)
        _, after_saj = self.count_journal_growth(before_cj, before_saj, 1, 1)
        aborted = [e for e in after_saj
                   if e["kind"] == "version-token-resolution"
                   and e["reason_code"] == "tec.read.step-aborted"]
        self.assertEqual(len(aborted), 1)
        self.assertEqual(set(aborted[0].keys()), {"kind", "step_id",
                                                  "reason_code", "timestamp",
                                                  "retention_class"})

    def test_fresh_read_without_token_validated_posture_attempts_one(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        before_cj = read_lines(self.cj_path)
        before_saj = read_lines(self.saj_path)
        pure_before = self.snapshot_pure_artifacts()

        r = read_picture(self.store, levels_provider=_no_levels, km=km)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.accepted")
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(r["attempts"], 1)
        self.assertIsNotNone(r["picture"])
        self.assertIsNotNone(r["token"])
        self.assertEqual(self.snapshot_pure_artifacts(), pure_before)
        _, after_saj = self.count_journal_growth(before_cj, before_saj, 1, 1)
        vtr = self._read_saj_vtr()
        self.assertEqual(len(vtr), 1)
        self.assertEqual(vtr[0]["reason_code"], "tec.read.token-validated")
        self.assertEqual(vtr[0]["step_id"], STEP_2)

    def test_fresh_read_on_empty_scope_journals_with_none_step_binding(self):
        # Fresh scope (announce only, no accepted append): derivation has
        # step_id None; the SAJ resolution entry still lands under the
        # existing closed field set with the documented reason code.
        self.announce(STEP_1, declared_token_count=0)
        r = read_picture(self.store, levels_provider=_no_levels,
                         km=KM_EMPTY)
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.accepted")
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(r["attempts"], 1)
        self.assertIsNone(r["token"]["step_id"])
        vtr = self._read_saj_vtr()
        self.assertEqual(len(vtr), 1)
        self.assertEqual(vtr[0]["reason_code"], "tec.read.token-validated")


# ---------------------------------------------------------------------------
# AC #6 — memory-only cache: hit/miss/poison/invalidate/append-invalidation
# ---------------------------------------------------------------------------

class ProbeCache(PictureCache):
    """Instrumented cache: counts get/put calls (subclass observation only —
    never asserts implementation internals beyond the frozen method names)."""

    def __init__(self):
        super().__init__()
        self.gets = 0
        self.puts = 0

    def get(self, input_hash):
        self.gets += 1
        return super().get(input_hash)

    def put(self, input_hash, picture):
        self.puts += 1
        return super().put(input_hash, picture)


class CacheTest(ReadPathTestCase):

    def test_cache_use_creates_no_files_under_data_dir(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        listing_before = sorted(os.listdir(self.data_dir))
        cache = PictureCache()
        r1 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=cache)
        listing_after_first = sorted(os.listdir(self.data_dir))
        r2 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=cache)
        self.assertEqual(r1["code"], "tec.read.accepted")
        self.assertEqual(r2["code"], "tec.read.accepted")
        self.assertEqual(listing_after_first, listing_before,
                         "first cached read created no files under data_dir")
        # Cache hits across the suite write only journaled entries: no NEW
        # artifact kinds ever appear.
        self.assertEqual(sorted(os.listdir(self.data_dir)),
                         listing_after_first,
                         "cache hit created no new artifact kinds")
        self.assertGreater(len(cache), 0, "cache should hold the entry")

    def test_second_identical_read_hits_the_cache(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        probe = ProbeCache()
        r1 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=probe)
        puts_after_first = probe.puts
        gets_after_first = probe.gets
        r2 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=probe)
        self.assertEqual(probe.gets, gets_after_first + 1,
                         "second read must consult the cache")
        self.assertEqual(probe.puts, puts_after_first,
                         "hit must not re-put")
        self.assertEqual(canon_json(r1["picture"]), canon_json(r2["picture"]))

    def test_poisoned_cache_never_outranks_re_derivation(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        cache = PictureCache()
        # Warm up the cache with the true picture, keyed by the real
        # input-hash, then poison the SAME key with a wrong picture.
        r_warm = read_picture(self.store, levels_provider=_no_levels,
                              km=km, cache=cache)
        key = r_warm["token"]["input_hash"]
        cache.put(key, {"poisoned": True})
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=cache, version_token=r_warm["token"])
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.accepted")
        self.assertIsNotNone(r["picture"])
        self.assertNotIn("poisoned", r["picture"],
                         "a poisoned cache entry must never be served")
        self.assertEqual(set(r["picture"].keys()), {
            "weak_clusters", "repetition_queue", "staleness"})

    def test_append_between_reads_changes_input_hash_and_misses(self):
        km = {"links": [], "aliases": {}}
        self.announce(STEP_1, declared_token_count=5)
        self.assertTrue(self.add_token(step_id=STEP_1,
                                       sense_id=SENSE_1)["accepted"])
        cache = PictureCache()
        r1 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=cache)
        h1 = r1["token"]["input_hash"]
        # Committed append between reads: new inputs -> new input-hash.
        self.assertTrue(self.add_token(step_id=STEP_1,
                                       sense_id=SENSE_2)["accepted"])
        r2 = read_picture(self.store, levels_provider=_no_levels, km=km,
                         cache=cache)
        h2 = r2["token"]["input_hash"]
        self.assertNotEqual(h1, h2)
        self.assertNotEqual(canon_json(r1["picture"]), canon_json(r2["picture"]))
        self.assertEqual(len(cache), 2,
                         "invalidation by input-hash key: both views coexist")

    def test_invalidate_empties_the_cache(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        cache = PictureCache()
        read_picture(self.store, levels_provider=_no_levels, km=km,
                     cache=cache)
        self.assertGreater(len(cache), 0)
        cache.invalidate()
        self.assertEqual(len(cache), 0)


# ---------------------------------------------------------------------------
# AC #7 — chain fail-closed: tampered CJ refuses serving AND derivation
# ---------------------------------------------------------------------------

class ChainFailClosedTest(ReadPathTestCase):

    def _tamper_and_bytes(self, mutate):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        token = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]
        self.assertTrue(CjChain(self.cj_path).verify())
        entries = read_lines(self.cj_path)
        mutated = mutate(entries)
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in mutated) + "\n")
        broken_bytes = read_bytes(self.cj_path)
        self.assertFalse(CjChain(self.cj_path).verify())
        return token, broken_bytes

    def _assert_refused(self, r):
        self.assert_result_shape(r)
        self.assertEqual(r["code"], "tec.read.chain-verify-failed")
        self.assertEqual(r["exit_class"], 5)
        self.assertIsNone(r["picture"])
        self.assertIsNone(r["token"])

    def test_tamper_field_makes_read_refuse_fail_closed(self):
        def mutate(entries):
            lines = [json.loads(json.dumps(e)) for e in entries]
            lines[1]["retention_class"] = "exam"  # mutated structural field
            return lines

        _, broken_bytes = self._tamper_and_bytes(mutate)
        r = read_picture(self.store, levels_provider=_no_levels,
                         km={"links": [], "aliases": {}})
        self._assert_refused(r)
        # No chain growth: the broken chain was NOT extended (and ideally
        # not even touched — best-effort journaling may leave it alone).
        lines_before = _parse_lines(broken_bytes)
        self.assertLessEqual(len(read_lines(self.cj_path)), len(lines_before),
                             "the broken chain grew on refusal")
        # Still broken afterwards: no silent truncate-and-continue.
        self.assertFalse(CjChain(self.cj_path).verify())

    def test_tamper_reorder_makes_read_refuse_fail_closed(self):
        def mutate(entries):
            swapped = [json.loads(json.dumps(e)) for e in entries]
            i = min(2, len(swapped) - 1)
            j = min(i + 1, len(swapped) - 1)
            if i != j:
                swapped[i], swapped[j] = swapped[j], swapped[i]
            return swapped

        self._tamper_and_bytes(mutate)
        r = read_picture(self.store, levels_provider=_no_levels,
                         km={"links": [], "aliases": {}})
        self._assert_refused(r)
        self.assertFalse(CjChain(self.cj_path).verify())

    def test_tamper_truncate_makes_read_refuse_fail_closed(self):
        # Phase-2 precedent (test_tec_gates ChainTamperTest): dropping the
        # tail entry alone leaves a WELL-FORMED prefix that verifies True —
        # the contract's "drop the tail" tamper also cuts mid-line so no
        # intact prefix of a valid chain survives.
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        derive_version_token(self.store, levels_provider=_no_levels, km=km)
        self.assertTrue(CjChain(self.cj_path).verify())
        raw = read_bytes(self.cj_path)
        lines = raw.decode("utf-8").splitlines()
        truncated = ("\n".join(lines[:-1]) + "\n").encode("utf-8")
        truncated = truncated[: len(truncated) - 24]
        with open(self.cj_path, "wb") as fh:
            fh.write(truncated)
        broken_bytes = read_bytes(self.cj_path)
        self.assertFalse(CjChain(self.cj_path).verify())
        r = read_picture(self.store, levels_provider=_no_levels,
                         km={"links": [], "aliases": {}})
        self._assert_refused(r)
        self.assertFalse(CjChain(self.cj_path).verify())

    def test_derive_version_token_refuses_to_read_a_broken_chain(self):
        def mutate(entries):
            lines = [json.loads(json.dumps(e)) for e in entries]
            lines[1]["reason_code"] = "tampered"
            return lines

        self._tamper_and_bytes(mutate)
        d = derive_version_token(self.store, levels_provider=_no_levels,
                                 km={"links": [], "aliases": {}})
        self.assertIsInstance(d, dict)
        # Same fail-closed posture: refused, never a token off a broken chain.
        self.assertEqual(d.get("code"), "tec.read.chain-verify-failed")
        self.assertIsNone(d.get("token"))
        self.assertIsNone(d.get("input_hash"))
        self.assertFalse(CjChain(self.cj_path).verify())


# ---------------------------------------------------------------------------
# AC #8 — hash-vs-value scan across every journaled read path
# ---------------------------------------------------------------------------

class HashVsValueScanTest(ReadPathTestCase):

    def test_characteristic_scenario_leaks_no_identity_into_cj_or_saj(self):
        # Characteristic scenario: the distinctive sense/item/outcome values
        # (Cyrillic literals) and a DISTINCT student UUID drive announces,
        # accepted appends, a validated read, a stale-recovery read and an
        # abort read. Step_id identifiers remain the only plain identifiers
        # (frozen Phase-2 exception).
        self.announce(STEP_1, declared_token_count=3,
                      student_scope=STUDENT_A)
        ok = append_token(self.store, STEP_1, STUDENT_A, sense_id=SENSE_2,
                          item_id=ITEM_ID, outcome=OUTCOME_OK,
                          feedback_delivered=True)
        self.assertTrue(ok["accepted"])
        km = {"links": [], "aliases": {}}

        # 1. Validated read.
        token = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]
        r_ok = read_picture(self.store, levels_provider=_no_levels, km=km,
                            version_token=token)
        self.assertEqual(r_ok["code"], "tec.read.accepted")

        # 2. Stale-then-recovered read (token predates nothing new, but a
        #    further committed append makes it stale).
        self.assertTrue(append_token(self.store, STEP_1, STUDENT_A,
                                     sense_id=SENSE_3, item_id=ITEM_ID,
                                     outcome=OUTCOME_OK,
                                     feedback_delivered=True)["accepted"])
        r_rec = read_picture(self.store, levels_provider=_no_levels, km=km,
                             version_token=token)
        self.assertEqual(r_rec["code"], "tec.read.recovered-fresh-reread")

        # 3. Abort read.
        bogus = {"input_hash": "0" * 64, "step_id": token["step_id"]}
        r_abort = read_picture(self.store, levels_provider=_no_levels,
                               km=km, version_token=bogus)
        self.assertEqual(r_abort["code"], "tec.read.step-aborted")

        # Scan every line of both journals.
        self.assertGreater(len(read_lines(self.cj_path)), 0)
        self.assertGreater(len(read_lines(self.saj_path)), 0)
        self.assert_no_identity_leak()

    def test_student_uuid_lives_only_in_the_scope_marker(self):
        self.announce(STEP_1, declared_token_count=1,
                      student_scope=STUDENT_A)
        self.assertTrue(self.add_token(step_id=STEP_1,
                                       student_scope=STUDENT_A)["accepted"])
        read_picture(self.store, levels_provider=_no_levels, km=KM_EMPTY)
        for path in (self.cj_path, self.saj_path):
            for line in read_lines(path):
                flat = json.dumps(line, ensure_ascii=False)
                self.assertNotIn(STUDENT_A, flat)
        with open(self.scope_path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"student_scope": STUDENT_A})


# ---------------------------------------------------------------------------
# AC #9 — zero writes beyond journaling; exact growth counts per call type
# ---------------------------------------------------------------------------

class ZeroWriteGrowthTest(ReadPathTestCase):

    def test_every_call_type_preserves_pure_artifacts_and_matches_counts(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        token = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]

        cases = [
            # (label, callable, expected CJ delta, expected SAJ delta)
            ("derive-pure", lambda: derive_version_token(
                self.store, levels_provider=_no_levels, km=km), 0, 0),
            ("fresh-read", lambda: read_picture(
                self.store, levels_provider=_no_levels, km=km), 1, 1),
            ("validated-read", lambda: read_picture(
                self.store, levels_provider=_no_levels, km=km,
                version_token=token), 1, 1),
            ("chain-refusal-read", lambda: read_picture(
                self.fresh_store(), levels_provider=_no_levels, km=km),
             1, 1),
        ]
        for label, call, exp_cj, exp_saj in cases:
            pure_before = self.snapshot_pure_artifacts()
            cj_before = read_lines(self.cj_path)
            saj_before = read_lines(self.saj_path)
            listing_before = sorted(os.listdir(self.data_dir))
            call()
            pure_after = self.snapshot_pure_artifacts()
            for name, old in pure_before.items():
                self.assertEqual(pure_after[name], old,
                                 "%s changed %s" % (label, name))
            self.assertEqual(sorted(os.listdir(self.data_dir)),
                             listing_before,
                             "%s created no new artifact kinds" % label)
            after_cj, after_saj = read_lines(self.cj_path), read_lines(
                self.saj_path)
            self.assertEqual(len(after_cj) - len(cj_before), exp_cj,
                             "%s CJ growth wrong" % label)
            self.assertEqual(len(after_saj) - len(saj_before), exp_saj,
                             "%s SAJ growth wrong" % label)

    def test_pure_derivation_journals_nothing_at_all(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        pure_before = self.snapshot_pure_artifacts()
        cj_before = read_lines(self.cj_path)
        saj_before = read_lines(self.saj_path)
        for _ in range(3):
            derive_version_token(self.store, levels_provider=_no_levels,
                                 km=km)
        self.assertEqual(self.snapshot_pure_artifacts(), pure_before)
        self.assertEqual(read_lines(self.cj_path), cj_before)
        self.assertEqual(read_lines(self.saj_path), saj_before)


# ---------------------------------------------------------------------------
# AC #10 — end-to-end walks: happy / recovery / abort / tamper / neutrality
# ---------------------------------------------------------------------------

class WalkTest(ReadPathTestCase):

    def test_happy_walk_announce_append_derive_validate(self):
        self.seed_two_appends()
        km = {"links": [{"src": SENSE_1, "dst": SENSE_2, "rel": "refines"}],
              "aliases": {}}
        d = derive_version_token(self.store, levels_provider=_no_levels,
                                 km=km)
        self.assert_derive_shape(d)
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=d["token"])
        self.assert_result_shape(r)
        self.assertEqual((r["code"], r["exit_class"], r["attempts"]),
                         ("tec.read.accepted", 0, 1))
        self.assertTrue(CjChain(self.cj_path).verify())

    def test_recovery_walk_stale_token_proceeds_on_corrected_data(self):
        km = {"links": [], "aliases": {}}
        self.announce(STEP_1, declared_token_count=5)
        self.assertTrue(self.add_token(sense_id=SENSE_1)["accepted"])
        stale = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]
        self.assertTrue(self.add_token(sense_id=SENSE_2)["accepted"])
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=stale)
        self.assertEqual(r["code"], "tec.read.recovered-fresh-reread")
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(r["attempts"], 2)
        self.assertEqual(r["events"], ["stale", "fresh-reread"])

    def test_abort_walk_unresolvable_token_exits_one(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        bogus = {"input_hash": "f" * 64,
                 "step_id": "99999999-9999-4999-8999-999999999999"}
        r = read_picture(self.store, levels_provider=_no_levels, km=km,
                         version_token=bogus)
        self.assertEqual(r["code"], "tec.read.step-aborted")
        self.assertEqual(r["exit_class"], 1)
        self.assertIsNone(r["picture"])
        self.assertEqual(r["attempts"], 2)

    def test_tamper_walk_broken_chain_blocks_every_read_path(self):
        self.seed_two_appends()
        km = {"links": [], "aliases": {}}
        token = derive_version_token(self.store, levels_provider=_no_levels,
                                     km=km)["token"]
        entries = read_lines(self.cj_path)
        entries[1]["input_hash"] = "0" * 64
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in entries) + "\n")
        r_fresh = read_picture(self.store, levels_provider=_no_levels,
                               km=km)
        r_presented = read_picture(self.store, levels_provider=_no_levels,
                                   km=km, version_token=token)
        for r in (r_fresh, r_presented):
            self.assertEqual(r["code"], "tec.read.chain-verify-failed")
            self.assertEqual(r["exit_class"], 5)
            self.assertIsNone(r["picture"])

    def test_neutrality_walk_all_paths_render_structurally_neutral(self):
        # Same stored records, four call types: every served picture carries
        # exactly the frozen keys and zero classification/ordering semantics.
        self.seed_two_appends()
        km = {"links": [{"src": SENSE_1, "dst": SENSE_2, "rel": "refines"}],
              "aliases": {}}
        levels = lambda: {SENSE_1: 2, SENSE_2: 1}
        r_fresh = read_picture(self.store, levels_provider=levels, km=km)
        token = r_fresh["token"]
        r_validated = read_picture(self.store, levels_provider=levels,
                                   km=km, version_token=token)
        for r in (r_fresh, r_validated):
            self.assertEqual(r["code"], "tec.read.accepted")
            self.assertEqual(set(r["picture"].keys()), {
                "weak_clusters", "repetition_queue", "staleness"})
            for entry in r["picture"]["repetition_queue"]:
                self.assertEqual(set(entry.keys()), {"sense_id", "level"})
        # Determinism across cache states: same bytes with and without cache.
        cache = PictureCache()
        read_picture(self.store, levels_provider=levels, km=km,
                     cache=cache)
        r_cached = read_picture(self.store, levels_provider=levels, km=km,
                                cache=cache)
        self.assertEqual(canon_json(r_cached["picture"]),
                         canon_json(r_validated["picture"]))


if __name__ == "__main__":
    unittest.main()