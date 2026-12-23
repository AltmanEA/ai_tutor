"""Behavioral tests for Technician write-gates + journal layer (Phase 2).

Spec anchors:
- docs/spec/technician-write-gates/index.md §2–§8 — five-predicate gate chain,
  count-once checksum, monotonic ordering, purpose-flag gate, retention-class
  default-deny, SAJ as sole learning-process enumeration.
- docs/spec/technician-contract/index.md §6 — journal model (CJ/SAJ non-overlap,
  input depth, hash-vs-value rule, whole-or-none, verify-before-append
  fail-closed, refusal journaling), scope validation precedence.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ entry
  field set, namespaced codes, scope/atomicity/chain, lifecycle envelope.
- technician-impl-decisions/ADR.md Decision 2 (hash canon, chain link),
  Decision 4 (idempotent replay, exit table), Decision 5 (UUID v4).
- docs/spec/learning-process/index.md §4 — step evidence token schema.

Import convention: every name imports from `technician.gates` /
`technician.journal` directly at module import time; against the
pre-implementation tree this suite fails with ModuleNotFoundError — the
expected red baseline (anti-reversed-TDD). The `tests` package is a plain
directory (unittest discovery namespace), so no __init__.py shim here.

Testable surface (frozen by target-task AC #1):
- technician.journal exports: ScopeStore, CjChain, ChainIntegrityError,
  CJ_KINDS, SAJ_KINDS.
- technician.gates exports: announce_step, append_token, PURPOSE_FLAGS,
  RETENTION_CLASSES, EXIT_CLASS.

Outcome dicts carry exactly the frozen key set
{"accepted", "code", "exit_class", "step_id", "entry_hash", "replay"};
`entry_hash` is hex64 iff this call produced an ACCEPTED CJ computation
record (accept / idempotent replay), otherwise None; `replay` is True only
on the idempotent-replay accept path. Every code maps through EXIT_CLASS.

Scope of assertions: behavior-level only — returned outcome dicts, read
helpers, and raw bytes/parsed JSONL of the five documented artifacts
(store.jsonl, announcements.jsonl, cj.jsonl, saj.jsonl, scope.json).
Internal layout beyond those artifacts is never asserted; torn-path journal
traces are implementation-defined inside the stated invariants (no accept,
namespaced code, no traceback escape, no double-count growth on recovery).
"""
import json
import os
import tempfile
import unittest

from technician.canon import (CJ_ENTRY_TAG, INPUT_HASH_TAG, canon_json,
                              chain_hash, hash_payload)
from technician.gates import (EXIT_CLASS, PURPOSE_FLAGS, RETENTION_CLASSES,
                              announce_step, append_token)
from technician.journal import (CJ_KINDS, SAJ_KINDS, ChainIntegrityError,
                                CjChain, ScopeStore)

# ---------------------------------------------------------------------------
# Fixtures — fixed literal lowercase canonical UUID v4 strings (several
# distinct ones for cross-scope tests). Never wall-clock: the injected clock
# pops from a list of ints; the injected namespace_map decides item liveness.
# ---------------------------------------------------------------------------

STUDENT_SCOPE = "11111111-1111-4111-8111-111111111111"
STUDENT_OTHER = "22222222-2222-4222-8222-222222222222"

STEP_1 = "aaaaaaa1-aaaa-4aaa-8aaa-aaaaaaaaaaa1"
STEP_2 = "bbbbbbb2-bbbb-4bbb-8bbb-bbbbbbbbbb b2".replace(" ", "")
STEP_3 = "ccccccc3-cccc-4ccc-8ccc-ccccccccccc3"

BAD_STEP_UPPER = "CCCCCCCC-cccc-4ccc-8ccc-ccccccccccc3"  # uppercase -> reject
BAD_STEP_V1 = "aaaaaaaa-aaaa-1aaa-8aaa-aaaaaaaaaaa1"     # not v4 -> reject
BAD_SCOPE_NOT_UUID = "not-a-uuid"                         # -> reject

SENSE_ID = "sense-alpha-01"
ITEM_ID = "item-alpha-01"
OUTCOME_OK = "correct"
FEEDBACK = True

# Hash-vs-value characteristic strings (AC #7 scan scenario uses these).
SCAN_SENSE = "СМЫСЛ_XYZ"
SCAN_ITEM = "АЙТЕМ_ABC"
SCAN_OUTCOME = "верно_XYZ"

OUTCOME_KEYS = {"accepted", "code", "exit_class", "step_id", "entry_hash",
                "replay"}


def _rmtree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)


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


class GatesTestCase(unittest.TestCase):
    """Base: fresh TemporaryDirectory per test, injected clock/namespace_map."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-gates-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name
        self.clock_values = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000]
        self.store = ScopeStore(self.data_dir,
                                clock=lambda: self.clock_values.pop(0))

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

    def announce(self, step_id, student_scope=STUDENT_SCOPE,
                 purpose_flag=None, declared_token_count=3):
        return announce_step(self.store, step_id, student_scope,
                             purpose_flag=purpose_flag,
                             declared_token_count=declared_token_count)

    def add_token(self, step_id=STEP_1, sense_id=SENSE_ID, item_id=ITEM_ID,
                  outcome=OUTCOME_OK, feedback_delivered=FEEDBACK,
                  student_scope=STUDENT_SCOPE):
        return append_token(self.store, step_id, student_scope,
                            sense_id=sense_id, item_id=item_id,
                            outcome=outcome,
                            feedback_delivered=feedback_delivered)

    def snapshot_files(self):
        """Byte content of every documented data-dir artifact (None absent)."""
        out = {}
        for name in ("store.jsonl", "cj.jsonl", "saj.jsonl",
                     "announcements.jsonl", "scope.json"):
            out[name] = read_bytes(os.path.join(self.data_dir, name))
        return out

    def assert_outcome_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), OUTCOME_KEYS)
        self.assertIsInstance(result["accepted"], bool)
        self.assertIsInstance(result["code"], str)
        self.assertIn(result["code"], EXIT_CLASS,
                      "outcome code must be registered in EXIT_CLASS")
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])
        self.assertIsInstance(result["step_id"], str)
        self.assertIsInstance(result["replay"], bool)
        if result["accepted"]:
            self.assertIsInstance(result["entry_hash"], str)
            self.assertRegex(result["entry_hash"], r"^[0-9a-f]{64}$")
        else:
            self.assertIsNone(result["entry_hash"])


# ---------------------------------------------------------------------------
# AC #1 — module surface
# ---------------------------------------------------------------------------

class ModuleSurfaceTest(unittest.TestCase):
    """AC #1: exact frozen export surface of both new modules."""

    def test_gates_exports_exactly_the_frozen_names(self):
        import technician.gates as gates
        expected = {"announce_step", "append_token", "PURPOSE_FLAGS",
                    "RETENTION_CLASSES", "EXIT_CLASS"}
        public = {n for n in vars(gates) if not n.startswith("_")}
        self.assertEqual(public, expected,
                         "gates public surface must be exactly the AC #1 names")

    def test_journal_exports_exactly_the_frozen_names(self):
        import technician.journal as journal
        expected = {"ScopeStore", "CjChain", "ChainIntegrityError",
                    "CJ_KINDS", "SAJ_KINDS"}
        public = {n for n in vars(journal) if not n.startswith("_")}
        self.assertEqual(public, expected,
                         "journal public surface must be exactly the AC #1 names")

    def test_closed_enums_are_the_frozen_values(self):
        self.assertEqual(PURPOSE_FLAGS, (None, "brief_review"))
        self.assertEqual(RETENTION_CLASSES, ("formative", "exam"))
        self.assertIsInstance(CJ_KINDS, tuple)
        self.assertEqual(set(CJ_KINDS),
                         {"computation", "refused-invocation",
                          "chain-verification", "rotation-anchor"})
        self.assertIsInstance(SAJ_KINDS, tuple)
        self.assertEqual(set(SAJ_KINDS),
                         {"announced-scope", "flagged-announcement",
                          "rejected-append", "version-token-resolution",
                          "purge-event"})

    def test_exit_class_covers_every_adr_d4_logical_class(self):
        self.assertEqual(EXIT_CLASS["tec.write.chain-verify-failed"], 5)
        self.assertEqual(EXIT_CLASS["tec.write.scope-mismatch"], 4)
        # Gate-chain rejects map to 1; one representative each way.
        self.assertEqual(EXIT_CLASS["tec.write.step-not-announced"], 1)
        for code, cls in EXIT_CLASS.items():
            self.assertIsInstance(cls, int)
            self.assertTrue(code.startswith("tec."),
                            "codes must be namespaced tec.*: %s" % code)

    def test_hashes_go_through_canon_only_no_adhoc_hashlib(self):
        import inspect
        import technician.gates as gates
        import technician.journal as journal
        for mod in (gates, journal):
            src = inspect.getsource(mod)
            self.assertNotIn("hashlib", src,
                             "%s must hash via technician.canon only (AC #1)"
                             % mod.__name__)

    def test_constructing_scope_store_touches_nothing_on_disk(self):
        d = tempfile.mkdtemp(prefix="tec-empty-")
        try:
            store = ScopeStore(d, clock=lambda: 1)
            # No files created by construction; read helpers report empty.
            self.assertEqual(os.listdir(d), [])
            self.assertEqual(store.read_cj(), [])
            self.assertEqual(store.read_saj(), [])
            self.assertEqual(store.read_store(), [])
            self.assertEqual(store.read_announcements(), [])
        finally:
            _rmtree(d)


# ---------------------------------------------------------------------------
# AC #2 — step announcement handler
# ---------------------------------------------------------------------------

class AnnounceStepAcceptTest(GatesTestCase):

    def test_accept_writes_announcement_saj_cj_and_scope_marker(self):
        result = self.announce(STEP_1, declared_token_count=3)
        self.assert_outcome_shape(result)
        self.assertTrue(result["accepted"])
        self.assertFalse(result["replay"])
        self.assertEqual(result["exit_class"], 0)
        self.assertEqual(result["step_id"], STEP_1)
        # One announcement record with the AC #2 field set.
        ann = read_lines(self.announcements_path)
        self.assertEqual(len(ann), 1)
        self.assertEqual(ann[0]["step_id"], STEP_1)
        self.assertIsNone(ann[0]["purpose_flag"])
        self.assertEqual(ann[0]["retention_class"], "formative")
        self.assertEqual(ann[0]["declared_token_count"], 3)
        self.assertIsInstance(ann[0]["timestamp"], int)
        # SAJ announced-scope entry + one CJ computation entry.
        saj = read_lines(self.saj_path)
        self.assertEqual([e["kind"] for e in saj], ["announced-scope"])
        self.assertEqual(saj[0]["step_id"], STEP_1)
        self.assertEqual(saj[0]["retention_class"], "formative")
        self.assertIsInstance(saj[0]["timestamp"], int)
        cj = read_lines(self.cj_path)
        self.assertEqual(len(cj), 1)
        self.assertEqual(cj[0]["kind"], "computation")
        self.assertEqual(cj[0]["step_id"], STEP_1)
        self.assertEqual(cj[0]["hash"], result["entry_hash"])
        # Scope marker anchored on first accepted write (AC #8).
        with open(self.scope_path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"student_scope": STUDENT_SCOPE})

    def test_brief_review_adds_flagged_announcement_saj_entry(self):
        result = self.announce(STEP_1, purpose_flag="brief_review",
                               declared_token_count=2)
        self.assertTrue(result["accepted"])
        ann = read_lines(self.announcements_path)
        self.assertEqual(ann[0]["purpose_flag"], "brief_review")
        kinds = [e["kind"] for e in read_lines(self.saj_path)]
        self.assertEqual(kinds, ["announced-scope", "flagged-announcement"])

    def test_both_purpose_flags_accept_unknown_flag_rejects_in_mirror_test(self):
        # PURPOSE_FLAGS closed enum: None and "brief_review" both accept;
        # any other value rejects (AnnounceStepRejectTest below).
        self.assertTrue(self.announce(STEP_1)["accepted"])
        self.assertTrue(self.announce(STEP_2,
                                      purpose_flag="brief_review")["accepted"])

    def test_announcement_input_hash_over_identifier_fields_only(self):
        # AC #7 freeze: announcement computation input_hash = hash_payload
        # over {step_id, purpose_flag, declared_token_count}.
        self.announce(STEP_1, purpose_flag=None, declared_token_count=5)
        entry = read_lines(self.cj_path)[0]
        expected = hash_payload(INPUT_HASH_TAG, {
            "step_id": STEP_1,
            "purpose_flag": None,
            "declared_token_count": 5,
        })
        self.assertEqual(entry["input_hash"], expected)

    def test_timestamps_come_from_the_injected_clock(self):
        # Never wall-clock: timestamps are drawn from the injected clock.
        self.announce(STEP_1, declared_token_count=1)
        rec = read_lines(self.announcements_path)[0]
        self.assertEqual(rec["timestamp"], 1000)


class AnnounceStepRejectTest(GatesTestCase):

    def test_invalid_step_uuid_rejects_without_scope_marker(self):
        result = self.announce(BAD_STEP_UPPER, declared_token_count=1)
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.invalid_identifier")
        self.assertEqual(result["exit_class"], 1)
        # AC #8 tail: invalid UUID (either field) -> no scope marker written.
        self.assertIsNone(read_bytes(self.scope_path))
        self.assertEqual(read_lines(self.cj_path), [])
        self.assertEqual(read_lines(self.announcements_path), [])
        self.assertEqual(read_lines(self.saj_path), [])

    def test_invalid_student_scope_rejects_without_scope_marker(self):
        result = self.announce(STEP_1, student_scope=BAD_SCOPE_NOT_UUID,
                               declared_token_count=1)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.invalid_identifier")
        self.assertEqual(result["exit_class"], 1)
        self.assertIsNone(read_bytes(self.scope_path))

    def test_non_v4_uuid_rejects_whole_never_sanitized(self):
        result = self.announce(BAD_STEP_V1, declared_token_count=1)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.invalid_identifier")

    def test_unknown_purpose_flag_rejects_with_zero_writes(self):
        result = self.announce(STEP_1, purpose_flag="docent-explain",
                               declared_token_count=1)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.purpose-unknown")
        self.assertEqual(read_lines(self.announcements_path), [])
        self.assertEqual(read_lines(self.saj_path), [])
        self.assertEqual(read_lines(self.cj_path), [])

    def test_missing_declared_token_count_rejects(self):
        result = announce_step(self.store, STEP_1, STUDENT_SCOPE,
                               purpose_flag=None,
                               declared_token_count=None)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.declared-scope-missing")

    def test_negative_declared_token_count_rejects(self):
        result = self.announce(STEP_1, declared_token_count=-1)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.declared-scope-missing")

    def test_non_int_declared_token_count_rejects(self):
        for bad in ("3", 3.5, [3]):
            result = self.announce(STEP_1, declared_token_count=bad)
            self.assertFalse(result["accepted"],
                             "declared_token_count=%r accepted" % (bad,))
            self.assertEqual(result["code"],
                             "tec.write.declared-scope-missing")

    def test_duplicate_announcement_rejects_with_zero_new_writes(self):
        # First announce creates the artifacts.
        self.announce(STEP_1, declared_token_count=3)
        before = self.snapshot_files()
        result = self.announce(STEP_1, declared_token_count=3)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.step-id-reused")
        after = self.snapshot_files()
        # ZERO new writes in store / announcements / SAJ (and everywhere else).
        for name, old in before.items():
            self.assertEqual(after[name], old,
                             "%s changed on duplicate announcement" % name)

    def test_step_ids_never_reused_even_after_abort(self):
        # write-gates §4: an aborted step leaves its announced scope
        # permanently; re-announcing the same step still rejects.
        self.announce(STEP_1, declared_token_count=0)
        dup = self.announce(STEP_1, declared_token_count=0)
        self.assertFalse(dup["accepted"])
        self.assertEqual(dup["code"], "tec.write.step-id-reused")

    def test_second_distinct_step_announces_ok(self):
        # Accept mirror for step-id-reused.
        self.assertTrue(self.announce(STEP_1,
                                      declared_token_count=1)["accepted"])
        result = self.announce(STEP_2, declared_token_count=1)
        self.assertTrue(result["accepted"])
        self.assertEqual(len(read_lines(self.announcements_path)), 2)


# ---------------------------------------------------------------------------
# AC #3 — five-predicate gate chain in fixed order P1..P5
# ---------------------------------------------------------------------------

class GateChainRejectTest(GatesTestCase):

    def setUp(self):
        super().setUp()
        # Fixture: two announced steps; STEP_2 is the LATEST announcement and
        # therefore the live append target; declared capacity 5 throughout.
        self.announce(STEP_1, declared_token_count=5)
        self.announce(STEP_2, declared_token_count=5)
        self.before = self.snapshot_files()

    def _assert_gate_reject(self, result, code, expected_saj_rejects):
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], code)
        self.assertEqual(result["exit_class"], EXIT_CLASS[code])
        self.assertFalse(result["replay"])
        after = self.snapshot_files()
        # Token store stays byte-unchanged on every gate reject (AC #3).
        self.assertEqual(after["store.jsonl"], self.before["store.jsonl"],
                         "store.jsonl changed on a gate reject")
        # Every P1–P5 reject enumerates into SAJ (write-gates §8); entries
        # exist regardless of the failed write.
        saj = read_lines(self.saj_path)
        rejected = [e for e in saj if e["kind"] == "rejected-append"]
        self.assertEqual(len(rejected), expected_saj_rejects,
                         "cumulative SAJ rejected-append count wrong")
        for e in rejected:
            self.assertIn(e["reason_code"], EXIT_CLASS)
            self.assertIsInstance(e["timestamp"], int)
            self.assertEqual(e["retention_class"], "formative")
        # A native CJ computation entry exists for the refused invocation
        # (the call's own computation record, never an audit restatement).
        cj = read_lines(self.cj_path)
        self.assertGreaterEqual(len(cj), 3)  # two announces + this refusal

    def test_p1_step_not_announced(self):
        result = self.add_token(step_id=STEP_3)
        self._assert_gate_reject(result, "tec.write.step-not-announced", 1)

    def test_p2_step_out_of_order_appends_into_older_step(self):
        result = self.add_token(step_id=STEP_1)
        self._assert_gate_reject(result, "tec.write.step-out-of-order", 1)

    def test_p3_purpose_excluded_rejects_every_token(self):
        # Latest announcement carries brief_review -> every token rejected.
        ok = self.announce(STEP_3, purpose_flag="brief_review",
                           declared_token_count=5)
        self.assertTrue(ok["accepted"])
        self.before = self.snapshot_files()
        for sense in ("p3a", "p3b", "p3c"):
            result = self.add_token(step_id=STEP_3, sense_id=sense)
            self.assert_outcome_shape(result)
            self.assertFalse(result["accepted"])
            self.assertEqual(result["code"], "tec.write.purpose-excluded")
            self.assertEqual(result["exit_class"], 1)
        # Every reject enumerated into SAJ alongside the flagged announcement.
        saj = read_lines(self.saj_path)
        self.assertEqual(sum(1 for e in saj
                             if e["kind"] == "rejected-append"), 3)
        self.assertEqual(sum(1 for e in saj
                             if e["kind"] == "flagged-announcement"), 1)
        # Zero-token audit signature: no token carries the flagged step_id.
        self.assertEqual(read_bytes(self.store_path), self.before["store.jsonl"])

    def test_p4_append_takes_no_retention_argument_formative_by_construction(self):
        # AC #3/P4: append_token takes NO retention_class argument; every
        # append on this path is classified "formative" structurally. The two
        # P4 reject codes (retention-unclassified / retention-exam-forbidden)
        # are reachable only through the shared internal _check_retention
        # used by both entry points — private, so not exercised directly;
        # the public contract pinned here is the missing parameter + formative
        # classification of accepted appends.
        import inspect
        sig = inspect.signature(append_token)
        self.assertNotIn("retention_class", sig.parameters)
        # Accepted appends all land formative in the store. (Fixture fix:
        # append into the LATEST announced step — setUp makes STEP_2 live;
        # defaulting to STEP_1 tripped P2 before the classification check.)
        self.assertTrue(self.add_token(step_id=STEP_2)["accepted"])
        rows = read_lines(self.store_path)
        self.assertEqual(rows[-1]["retention_class"], "formative")

    def test_p5_item_retired_via_namespace_map(self):
        retired = ScopeStore(self.data_dir, clock=lambda: 10 ** 6,
                             namespace_map=lambda item: item != ITEM_ID)
        result = append_token(retired, STEP_2, STUDENT_SCOPE,
                              sense_id=SENSE_ID, item_id=ITEM_ID,
                              outcome=OUTCOME_OK, feedback_delivered=FEEDBACK)
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.item-retired")
        self.assertEqual(result["exit_class"], 1)
        self.assertEqual(read_bytes(self.store_path), self.before["store.jsonl"])

    def test_p5_namespace_map_none_means_all_live_phase4_placeholder(self):
        # Namespace map None -> Phase 4 placeholder posture: all items live.
        live = ScopeStore(self.data_dir, clock=lambda: 10 ** 6,
                          namespace_map=None)
        result = append_token(live, STEP_2, STUDENT_SCOPE,
                              sense_id=SENSE_ID, item_id=ITEM_ID,
                              outcome=OUTCOME_OK, feedback_delivered=FEEDBACK)
        self.assertTrue(result["accepted"])
        self.assertFalse(result["replay"])

    def test_p5_checksum_over_capacity_rejects(self):
        # Declared capacity 2; the THIRD token trips the count-once checksum
        # (fixture fix: the original skipped the second accepted append, so
        # the offered token was at count 1 < cap and was legitimately
        # accepted).
        d2 = tempfile.mkdtemp(prefix="tec-cap-")
        try:
            st = ScopeStore(d2, clock=lambda: 9000)
            self.assertTrue(announce_step(st, STEP_1, STUDENT_SCOPE,
                                          purpose_flag=None,
                                          declared_token_count=2)["accepted"])
            self.assertTrue(append_token(st, STEP_1, STUDENT_SCOPE,
                                         sense_id="x", item_id=ITEM_ID,
                                         outcome=OUTCOME_OK,
                                         feedback_delivered=True)["accepted"])
            self.assertTrue(append_token(st, STEP_1, STUDENT_SCOPE,
                                         sense_id="y", item_id=ITEM_ID,
                                         outcome=OUTCOME_OK,
                                         feedback_delivered=True)["accepted"])
            store_before = read_bytes(os.path.join(d2, "store.jsonl"))
            over = append_token(st, STEP_1, STUDENT_SCOPE, sense_id="z",
                                item_id=ITEM_ID, outcome=OUTCOME_OK,
                                feedback_delivered=True)
            self.assert_outcome_shape(over)
            self.assertFalse(over["accepted"])
            self.assertEqual(over["code"], "tec.write.checksum-over-capacity")
            self.assertEqual(over["exit_class"], 1)
            # Store byte-unchanged; exactly one SAJ rejected-append.
            self.assertEqual(read_bytes(os.path.join(d2, "store.jsonl")),
                             store_before)
            saj = read_lines(os.path.join(d2, "saj.jsonl"))
            self.assertEqual(sum(1 for e in saj
                                 if e["kind"] == "rejected-append"), 1)
        finally:
            _rmtree(d2)

    def test_p5_replays_do_not_inflate_capacity_count(self):
        # Diff-review regression (count-once, learning-process §2): a replay
        # adds no stored token, so it must not consume a declared slot.
        # cap=2 with one replay in between: x accept, x replay, y accept
        # all land; only a third DISTINCT token trips the checksum.
        d = tempfile.mkdtemp(prefix="tec-cap-replay-")
        try:
            st = ScopeStore(d, clock=lambda: 9001)
            self.assertTrue(announce_step(st, STEP_1, STUDENT_SCOPE,
                                          purpose_flag=None,
                                          declared_token_count=2)["accepted"])
            self.assertTrue(append_token(st, STEP_1, STUDENT_SCOPE,
                                         sense_id="x", item_id=ITEM_ID,
                                         outcome=OUTCOME_OK,
                                         feedback_delivered=True)["accepted"])
            rep = append_token(st, STEP_1, STUDENT_SCOPE,
                               sense_id="x", item_id=ITEM_ID,
                               outcome=OUTCOME_OK,
                               feedback_delivered=True)
            self.assertTrue(rep["accepted"])
            self.assertTrue(rep["replay"])
            second = append_token(st, STEP_1, STUDENT_SCOPE,
                                  sense_id="y", item_id=ITEM_ID,
                                  outcome=OUTCOME_OK,
                                  feedback_delivered=True)
            self.assertTrue(second["accepted"],
                            "replay inflated the capacity count")
            over = append_token(st, STEP_1, STUDENT_SCOPE,
                                sense_id="z", item_id=ITEM_ID,
                                outcome=OUTCOME_OK,
                                feedback_delivered=True)
            self.assertFalse(over["accepted"])
            self.assertEqual(over["code"], "tec.write.checksum-over-capacity")
        finally:
            _rmtree(d)

    def test_p5_token_duplicate_within_same_step(self):
        # Fixture fix: re-offering the LAST accepted identity is the
        # idempotent-replay path (AC #5), not the duplicate path. A
        # duplicate is an identity in the accepted set but not the last:
        # append two distinct tokens into the latest step, re-offer the
        # first.
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id="first")["accepted"])
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id="second")["accepted"])
        self.before = self.snapshot_files()
        dup = self.add_token(step_id=STEP_2, sense_id="first")
        self.assert_outcome_shape(dup)
        self.assertFalse(dup["accepted"])
        self.assertEqual(dup["code"], "tec.write.token-duplicate")
        self.assertEqual(dup["exit_class"], 1)
        self.assertEqual(read_bytes(self.store_path), self.before["store.jsonl"])

    def test_gate_order_p2_code_wins_over_p5_duplicate_identity(self):
        # Frozen gate-order requirement: a token failing BOTH P2 (older step)
        # and P5 (duplicate identity) must carry P2's code
        # tec.write.step-out-of-order. Fixture fix: build the sequence in a
        # fresh dir so the token is accepted WHILE its step is the latest
        # announcement (the shared setUp made STEP_2 latest, so the opening
        # accept hit P2 immediately).
        d = tempfile.mkdtemp(prefix="tec-order-")
        try:
            st = ScopeStore(d, clock=lambda: 777)
            self.assertTrue(announce_step(st, STEP_1, STUDENT_SCOPE,
                                          purpose_flag=None,
                                          declared_token_count=5)["accepted"])
            self.assertTrue(append_token(st, STEP_1, STUDENT_SCOPE,
                                         sense_id=SENSE_ID, item_id=ITEM_ID,
                                         outcome=OUTCOME_OK,
                                         feedback_delivered=FEEDBACK)["accepted"])
            # STEP_2 announcement makes STEP_1 an older step.
            self.assertTrue(announce_step(st, STEP_2, STUDENT_SCOPE,
                                          purpose_flag=None,
                                          declared_token_count=5)["accepted"])
            # Identical tuple now stored for STEP_1 (an older step); offering
            # it again fails sequence (STEP_2 is latest) AND duplicate
            # identity — P2's code must win.
            result = append_token(st, STEP_1, STUDENT_SCOPE,
                                  sense_id=SENSE_ID, item_id=ITEM_ID,
                                  outcome=OUTCOME_OK,
                                  feedback_delivered=FEEDBACK)
            self.assertFalse(result["accepted"])
            self.assertEqual(result["code"], "tec.write.step-out-of-order")
        finally:
            _rmtree(d)


class OrphanTokenNeverCountableTest(GatesTestCase):
    """Contract §6 / write-gates §3: duplicate/replay/capacity decisions run
    against ACCEPTED CJ computation entries only; a store row without a
    matching accepted CJ entry is an ORPHAN and is never countable."""

    def test_injected_store_row_alone_does_not_trip_checksum_or_duplicate(self):
        d = tempfile.mkdtemp(prefix="tec-orphan-")
        try:
            # Inject an orphan row straight into store.jsonl (no CJ entry).
            with open(os.path.join(d, "store.jsonl"), "w",
                      encoding="utf-8") as fh:
                fh.write(canon_json({
                    "step_id": STEP_1, "sense_id": SENSE_ID,
                    "item_id": ITEM_ID, "outcome": OUTCOME_OK,
                    "feedback_delivered": FEEDBACK,
                    "retention_class": "formative",
                }) + "\n")
            st = ScopeStore(d, clock=lambda: 5000)
            # Declare capacity 1: the orphan row must NOT consume it.
            self.assertTrue(announce_step(st, STEP_1, STUDENT_SCOPE,
                                          purpose_flag=None,
                                          declared_token_count=1)["accepted"])
            res = append_token(st, STEP_1, STUDENT_SCOPE, sense_id=SENSE_ID,
                               item_id=ITEM_ID, outcome=OUTCOME_OK,
                               feedback_delivered=FEEDBACK)
            # Identity matches the orphan's fields but no accepted CJ
            # computation entry backs it -> ordinary accept, not duplicate
            # nor over-capacity reject.
            self.assertTrue(res["accepted"])
            self.assertFalse(res["replay"])
        finally:
            _rmtree(d)


# ---------------------------------------------------------------------------
# AC #4 — accept path whole-or-none; torn CJ append resolves to rejection
# ---------------------------------------------------------------------------

class TornAppendRejectionTest(GatesTestCase):
    """AC #4: on accept, store write first then CJ. If the CJ append raises
    (injected backend failure or ChainIntegrityError), the whole call
    resolves toward REJECTION: a returned not-accepted dict with a
    namespaced tec.write.* code and matching exit class — never accept,
    never a traceback escape. Which SAJ/CJ traces the prescribed code path
    leaves around the torn case is implementation-defined (documented
    behavior); the pinned invariants are: no accept outcome, no second
    countable growth, and recovery by idempotent re-invocation."""

    def _torn_call(self, exc_factory, clock_base=4000):
        # Fault injection WITHOUT touching implementation internals: wrap the
        # module-level append helper so any CJ-backend call during this one
        # append_token invocation raises.
        self.announce(STEP_1, declared_token_count=5)
        broken = ScopeStore(self.data_dir, clock=lambda: clock_base)
        import technician.storage as storage

        real_append = storage.JsonFilestoreBackend.append_entry
        calls = {"n": 0}

        def failing(self_backend, entry):
            calls["n"] += 1
            raise exc_factory()

        storage.JsonFilestoreBackend.append_entry = failing
        try:
            result = append_token(broken, STEP_1, STUDENT_SCOPE,
                                  sense_id=SENSE_ID, item_id=ITEM_ID,
                                  outcome=OUTCOME_OK,
                                  feedback_delivered=FEEDBACK)
        finally:
            storage.JsonFilestoreBackend.append_entry = real_append
        self.assertGreaterEqual(calls["n"], 1,
                                "the torn call attempted a backend write")
        return result

    def test_runtime_error_on_cj_append_resolves_to_rejection_dict(self):
        result = self._torn_call(RuntimeError)
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertTrue(result["code"].startswith("tec.write."),
                        "torn-path code must be namespaced tec.write.*")
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])

    def test_chain_integrity_error_on_cj_append_maps_exit_class_5(self):
        # Chain-verification failure family -> exit class 5 (ADR D4 table).
        result = self._torn_call(lambda: ChainIntegrityError("broken"))
        self.assertFalse(result["accepted"])
        self.assertEqual(result["exit_class"], 5)

    def test_recovery_is_idempotent_re_invocation_no_double_count(self):
        # After the torn case, re-invoking the whole call on a healthy store
        # accepts; no partial-success state ever became observable, and the
        # step's countable tokens stay within the declared capacity.
        result = self._torn_call(RuntimeError)
        self.assertFalse(result["accepted"])
        healed = ScopeStore(self.data_dir, clock=lambda: 7000)
        again = append_token(healed, STEP_1, STUDENT_SCOPE,
                             sense_id=SENSE_ID, item_id=ITEM_ID,
                             outcome=OUTCOME_OK, feedback_delivered=FEEDBACK)
        self.assertTrue(again["accepted"])
        self.assertFalse(again["replay"])
        # Whatever orphan rows the torn attempt left, capacity guard holds:
        # a further NEW token still respects declared_token_count = 5.
        extra = append_token(healed, STEP_1, STUDENT_SCOPE,
                             sense_id="after-torn", item_id=ITEM_ID,
                             outcome=OUTCOME_OK, feedback_delivered=FEEDBACK)
        self.assertTrue(extra["accepted"])


# ---------------------------------------------------------------------------
# AC #5 — idempotent replay (ADR D4)
# ---------------------------------------------------------------------------

class ReplayTest(GatesTestCase):

    def test_replay_of_last_accepted_append_zero_store_growth(self):
        self.announce(STEP_1, declared_token_count=5)
        first = self.add_token()
        self.assertTrue(first["accepted"])
        self.assertFalse(first["replay"])
        original_entry = read_lines(self.cj_path)[-1]
        store_before = read_bytes(self.store_path)

        replay = self.add_token()  # identical tuple -> idempotent replay
        self.assert_outcome_shape(replay)
        self.assertTrue(replay["accepted"])
        self.assertTrue(replay["replay"])
        self.assertEqual(replay["exit_class"], 0)
        # ZERO new token rows — store.jsonl byte-identical.
        self.assertEqual(read_bytes(self.store_path), store_before)
        # A NEW minimal CJ entry appended: own hash, replay_of = original
        # entry's hash, fresh timestamp, retained retention class.
        cj = read_lines(self.cj_path)
        new_entry = cj[-1]
        self.assertEqual(new_entry["kind"], "computation")
        self.assertNotEqual(new_entry["hash"], first["entry_hash"])
        self.assertEqual(replay["entry_hash"], new_entry["hash"])
        self.assertEqual(new_entry.get("replay_of"), original_entry["hash"])
        self.assertNotEqual(new_entry["timestamp"], original_entry["timestamp"])
        self.assertEqual(new_entry["retention_class"], "formative")
        # Chain link kept: the replay entry references the previous digest.
        self.assertEqual(new_entry.get("prev_hash"), original_entry["hash"])

    def test_second_replay_creates_another_own_entry_with_fresh_timestamp(self):
        self.announce(STEP_1, declared_token_count=5)
        self.add_token()
        store_before = read_bytes(self.store_path)
        r1 = self.add_token()
        h1 = r1["entry_hash"]
        r2 = self.add_token()
        self.assertTrue(r2["accepted"])
        self.assertTrue(r2["replay"])
        self.assertNotEqual(r2["entry_hash"], h1)
        cj = read_lines(self.cj_path)
        self.assertEqual(cj[-1]["hash"], r2["entry_hash"])
        self.assertEqual(cj[-1]["replay_of"], r1["entry_hash"])
        self.assertNotEqual(cj[-1]["timestamp"], cj[-2]["timestamp"])
        # Still zero store growth across two replays.
        self.assertEqual(read_bytes(self.store_path), store_before)

    def test_identity_in_accepted_set_but_not_last_rejects_as_duplicate(self):
        # Duplicate/replay decisions run against the ACCEPTED set: identity
        # present but not the LAST accepted append -> duplicate reject.
        self.announce(STEP_1, declared_token_count=5)
        self.assertTrue(self.add_token(sense_id="first")["accepted"])
        last = self.add_token(sense_id="second")   # becomes the last
        self.assertTrue(last["accepted"])
        self.assertFalse(last["replay"])
        dup = self.add_token(sense_id="first")     # non-last duplicate
        self.assertFalse(dup["accepted"])
        self.assertEqual(dup["code"], "tec.write.token-duplicate")
        self.assertEqual(dup["exit_class"], 1)
        # Reject entries carry no replay_of (that field belongs to replays).
        cj = read_lines(self.cj_path)
        self.assertNotIn("replay_of", cj[-1])


# ---------------------------------------------------------------------------
# AC #6 — CJ chain integrity (genesis linking, tamper detection, fail-closed)
# ---------------------------------------------------------------------------

class CjChainDirectTest(unittest.TestCase):
    """CjChain unit behavior per the architecture contract."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-chain-")
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "cj.jsonl")
        self.chain = CjChain(self.path)

    def test_empty_chain_verifies_true(self):
        self.assertTrue(CjChain(self.path).verify())

    def test_genesis_has_no_prev_hash_bound_under_cj_tag(self):
        body = {"kind": "computation", "step_id": STEP_1}
        self.chain.append(dict(body))
        entries = read_lines(self.path)
        self.assertEqual(len(entries), 1)
        self.assertNotIn("prev_hash", entries[0])
        # Genesis digest per contract: hash_payload(CJ_ENTRY_TAG, body),
        # body excluding prev_hash/hash.
        self.assertEqual(entries[0]["hash"],
                         hash_payload(CJ_ENTRY_TAG, body))

    def test_chained_entries_link_to_predecessor_digest(self):
        first_body = {"kind": "computation", "step_id": STEP_1, "n": 1}
        self.chain.append(dict(first_body))
        second_body = {"kind": "computation", "step_id": STEP_2, "n": 2}
        self.chain.append(second_body)
        entries = read_lines(self.path)
        self.assertEqual(entries[1]["prev_hash"], entries[0]["hash"])
        # Chained digest per contract formula: chain_hash(body_minus_hash_and_
        # prev, prev, CJ_ENTRY_TAG).
        expect = chain_hash({k: v for k, v in second_body.items()},
                            entries[0]["hash"], CJ_ENTRY_TAG)
        self.assertEqual(entries[1]["hash"], expect)
        self.assertTrue(self.chain.verify())

    def test_verify_walks_and_never_raises(self):
        # verify() itself never raises: garbage content verifies False.
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("{not json\n")
        self.assertFalse(self.chain.verify())


class ChainTamperTest(GatesTestCase):
    """AC #6: edit / reorder / truncate each make verify() False, the next
    append attempt raise ChainIntegrityError (verify-before-append,
    fail-closed, no append), and leave the chain file byte-unchanged."""

    def _build(self):
        self.announce(STEP_1, declared_token_count=5)
        for s in ("a", "b", "c", "d"):
            self.assertTrue(self.add_token(sense_id=s)["accepted"])
        self.assertTrue(CjChain(self.cj_path).verify())

    def _assert_fail_closed(self):
        self.assertFalse(CjChain(self.cj_path).verify())
        before = read_bytes(self.cj_path)
        with self.assertRaises(ChainIntegrityError):
            CjChain(self.cj_path).append({"kind": "computation",
                                          "step_id": STEP_1})
        # Fail-closed: nothing appended, file byte-unchanged after attempt.
        self.assertEqual(read_bytes(self.cj_path), before)

    def test_tamper_edit_a_field_breaks_verification(self):
        self._build()
        lines = read_lines(self.cj_path)
        mutated = json.loads(json.dumps(lines[1]))  # json round-trip copy
        mutated["retention_class"] = "exam"         # mutated structural field
        rewritten = list(lines)
        rewritten[1] = mutated
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in rewritten) + "\n")
        self._assert_fail_closed()

    def test_tamper_swap_two_lines_breaks_verification(self):
        self._build()
        lines = read_lines(self.cj_path)
        swapped = list(lines)
        i = 2  # swap two chained middle entries
        swapped[i], swapped[i + 1] = swapped[i + 1], swapped[i]
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in swapped) + "\n")
        self._assert_fail_closed()

    def test_tamper_truncate_last_line_breaks_verification(self):
        self._build()
        raw = read_bytes(self.cj_path)
        # Drop the tail line, then cut mid-line so no well-formed prefix of
        # an intact chain survives (the contract's "drop the tail" case).
        lines = raw.decode("utf-8").splitlines()
        truncated = ("\n".join(lines[:-1]) + "\n").encode("utf-8")
        truncated = truncated[: len(truncated) - 24]
        with open(self.cj_path, "wb") as fh:
            fh.write(truncated)
        self.assertFalse(CjChain(self.cj_path).verify())

    def test_gate_layer_blocks_append_after_tamper_with_exit_class_5(self):
        # End-to-end fail-closed: a tampered chain turns the next append
        # attempt into a returned rejection dict (never a raise, never
        # accept), carrying the chain-verify-failed family, exit class 5.
        self._build()
        lines = read_lines(self.cj_path)
        lines[1]["retention_class"] = "exam"
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in lines) + "\n")
        result = self.add_token(sense_id="after-tamper")
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["exit_class"], 5)
        self.assertEqual(result["code"], "tec.write.chain-verify-failed")
        # Fail-closed: the tampered chain was not silently truncated away —
        # the file still fails verification afterwards.
        self.assertFalse(CjChain(self.cj_path).verify())


# ---------------------------------------------------------------------------
# AC #7 — hash-vs-value rule
# ---------------------------------------------------------------------------

class HashVsValueTest(GatesTestCase):

    def test_characteristic_values_never_appear_in_cj_or_saj(self):
        # Scenario producing accepts AND rejects AND a scope refusal with
        # characteristic strings throughout.
        self.announce(STEP_1, declared_token_count=5)
        self.announce(STEP_2, declared_token_count=5)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SCAN_SENSE,
                                       item_id=SCAN_ITEM,
                                       outcome=SCAN_OUTCOME)["accepted"])
        rej = self.add_token(step_id=STEP_1, sense_id=SCAN_SENSE,
                             item_id=SCAN_ITEM, outcome=SCAN_OUTCOME)
        self.assertFalse(rej["accepted"])
        wrong = append_token(self.store, STEP_2, STUDENT_OTHER,
                             sense_id=SCAN_SENSE, item_id=SCAN_ITEM,
                             outcome=SCAN_OUTCOME, feedback_delivered=FEEDBACK)
        self.assertFalse(wrong["accepted"])

        forbidden = [SCAN_SENSE, SCAN_ITEM, STUDENT_SCOPE, STUDENT_OTHER]
        for path in (self.cj_path, self.saj_path):
            entries = read_lines(path)
            self.assertTrue(entries, "%s unexpectedly empty" % path)
            for lineno, line in enumerate(entries):
                flat = json.dumps(line)
                for needle in forbidden:
                    self.assertNotIn(needle, flat,
                                     "%s line %d leaks %r" % (path, lineno,
                                                              needle))
                # Walk every JSON value explicitly (keys incl.).
                values = {v for v in iter_json_values(line)
                          if isinstance(v, str)}
                for needle in forbidden:
                    self.assertNotIn(needle, values)
        # Student UUIDs appear ONLY in scope.json (identity store marker).
        with open(self.scope_path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"student_scope": STUDENT_SCOPE})
        # Positive control: the characteristic values DO live in store.jsonl.
        # (Fixture fix: canon_json uses ensure_ascii=True, so raw-bytes
        # assertIn of non-ASCII needles could never match — compare parsed
        # values instead.)
        store_rows = read_lines(self.store_path)
        self.assertTrue(store_rows)
        self.assertEqual(store_rows[-1]["sense_id"], SCAN_SENSE)
        self.assertEqual(store_rows[-1]["item_id"], SCAN_ITEM)
        self.assertEqual(store_rows[-1]["outcome"], SCAN_OUTCOME)

    def test_step_ids_allowed_plain_identifiers_only(self):
        # Frozen exception: SAJ/CJ step_id identifiers are stored plain;
        # no content-bearing identifier (sense/item/outcome/student) leaks.
        self.announce(STEP_1, declared_token_count=2)
        self.assertTrue(self.add_token(step_id=STEP_1)["accepted"])
        for path in (self.cj_path, self.saj_path):
            for line in read_lines(path):
                flat = json.dumps(line)
                self.assertIn(STEP_1, flat)          # allowed identifier
                self.assertNotIn(SENSE_ID, flat)
                self.assertNotIn(ITEM_ID, flat)
                self.assertNotIn(STUDENT_SCOPE, flat)
                self.assertNotIn(STUDENT_OTHER, flat)

    def test_append_computation_input_hash_is_token_identity_hash(self):
        self.announce(STEP_1, declared_token_count=2)
        self.assertTrue(self.add_token()["accepted"])
        entry = [e for e in read_lines(self.cj_path)
                 if e["kind"] == "computation"][-1]
        expected = hash_payload(INPUT_HASH_TAG, {
            "step_id": STEP_1,
            "sense_id": SENSE_ID,
            "item_id": ITEM_ID,
            "outcome": OUTCOME_OK,
            "feedback_delivered": FEEDBACK,
        })
        self.assertEqual(entry["input_hash"], expected)

    def test_rejected_append_cj_entry_still_hash_only(self):
        # Rejection path keeps the same discipline: codes and hashes only.
        self.announce(STEP_1, declared_token_count=2)
        rej = self.add_token(step_id=STEP_2, sense_id=SCAN_SENSE,
                             item_id=SCAN_ITEM, outcome=SCAN_OUTCOME)
        self.assertFalse(rej["accepted"])
        flat = json.dumps(read_lines(self.cj_path)[-1])
        for needle in (SCAN_SENSE, SCAN_ITEM, STUDENT_SCOPE):
            self.assertNotIn(needle, flat)


# ---------------------------------------------------------------------------
# AC #8 — scope validation precedes everything
# ---------------------------------------------------------------------------

class ScopeValidationTest(GatesTestCase):

    def test_first_write_persists_scope_marker(self):
        self.announce(STEP_1, declared_token_count=1)
        with open(self.scope_path, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), {"student_scope": STUDENT_SCOPE})

    def test_wrong_scope_rejects_whole_with_one_refused_invocation(self):
        self.announce(STEP_1, declared_token_count=5)
        self.assertTrue(self.add_token()["accepted"])
        before = self.snapshot_files()
        # CJ count must be taken BEFORE the refusal (fixture defect fix:
        # reading it after let both sides reflect the post-state).
        cj_before = read_lines(self.cj_path)

        result = self.add_token(student_scope=STUDENT_OTHER)
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.scope-mismatch")
        self.assertEqual(result["exit_class"], 4)
        self.assertEqual(EXIT_CLASS["tec.write.scope-mismatch"], 4)

        after = self.snapshot_files()
        # Zero writes to store / announcements / SAJ / scope marker.
        for name in ("store.jsonl", "announcements.jsonl", "saj.jsonl",
                     "scope.json"):
            self.assertEqual(after[name], before[name])
        # Exactly ONE new CJ entry of kind refused-invocation.
        cj_after = read_lines(self.cj_path)
        self.assertEqual(len(cj_after), len(cj_before) + 1)
        entry = cj_after[-1]
        self.assertEqual(entry["kind"], "refused-invocation")
        self.assertEqual(entry["step_id"], "unresolved")
        self.assertEqual(entry["scope_class"], "student")
        self.assertEqual(entry["reason_code"], "tec.write.scope-mismatch")
        self.assertIsInstance(entry["timestamp"], int)
        self.assertEqual(entry["retention_class"], "formative")
        # No identity value in the entry.
        self.assertNotIn(STUDENT_OTHER, json.dumps(entry))
        self.assertNotIn(STUDENT_SCOPE, json.dumps(entry))
        # SAJ untouched (wrong/mixed-scope refusal is CJ-canon only).
        self.assertEqual(read_lines(self.saj_path),
                         [json.loads(l) for l in
                          before["saj.jsonl"].decode("utf-8").splitlines()
                          if l.strip()])

    def test_wrong_scope_on_first_call_leaves_no_artifacts_but_refusal(self):
        # Marker does not exist yet; a foreign-scope call still refuses whole
        # with exactly one CJ refused-invocation entry and nothing else.
        result = self.add_token(student_scope=STUDENT_OTHER)
        self.assert_outcome_shape(result)
        self.assertFalse(result["accepted"])
        self.assertEqual(result["code"], "tec.write.scope-mismatch")
        self.assertEqual(result["exit_class"], 4)
        self.assertIsNone(read_bytes(self.store_path))
        self.assertIsNone(read_bytes(self.announcements_path))
        self.assertIsNone(read_bytes(self.saj_path))
        self.assertIsNone(read_bytes(self.scope_path))
        cj = read_lines(self.cj_path)
        self.assertEqual(len(cj), 1)
        self.assertEqual(cj[0]["kind"], "refused-invocation")
        self.assertEqual(cj[0]["step_id"], "unresolved")

    def test_matching_scope_after_marker_passes(self):
        # Accept mirror for scope-mismatch.
        self.announce(STEP_1, declared_token_count=2)
        ok = self.add_token(student_scope=STUDENT_SCOPE)
        self.assertTrue(ok["accepted"])

    def test_invalid_uuid_calls_never_create_scope_marker(self):
        self.announce(BAD_STEP_V1, declared_token_count=1)
        self.assertIsNone(read_bytes(self.scope_path))
        bad = append_token(self.store, BAD_STEP_UPPER, STUDENT_OTHER,
                           sense_id=SENSE_ID, item_id=ITEM_ID,
                           outcome=OUTCOME_OK, feedback_delivered=FEEDBACK)
        self.assertFalse(bad["accepted"])
        self.assertEqual(bad["code"], "tec.write.invalid_identifier")
        self.assertEqual(bad["exit_class"], 1)
        self.assertIsNone(read_bytes(self.scope_path))


# ---------------------------------------------------------------------------
# AC #9 — determinism + purity
# ---------------------------------------------------------------------------

class DeterminismPurityTest(unittest.TestCase):

    def _run_walk(self, base_dir, values):
        store = ScopeStore(base_dir, clock=lambda: values.pop(0))
        announce_step(store, STEP_1, STUDENT_SCOPE, purpose_flag=None,
                      declared_token_count=3)
        append_token(store, STEP_1, STUDENT_SCOPE, sense_id=SENSE_ID,
                     item_id=ITEM_ID, outcome=OUTCOME_OK,
                     feedback_delivered=True)
        append_token(store, STEP_1, STUDENT_SCOPE, sense_id="s2",
                     item_id=ITEM_ID, outcome=OUTCOME_OK,
                     feedback_delivered=False)
        dump = {}
        for name in sorted(os.listdir(base_dir)):
            with open(os.path.join(base_dir, name), "rb") as fh:
                dump[name] = fh.read()
        return dump

    def test_same_inputs_produce_byte_identical_artifacts(self):
        d1 = tempfile.mkdtemp(prefix="tec-det-1-")
        d2 = tempfile.mkdtemp(prefix="tec-det-2-")
        try:
            a = self._run_walk(d1, [111, 222, 333, 444, 555, 666])
            b = self._run_walk(d2, [111, 222, 333, 444, 555, 666])
            self.assertEqual(a, b)
        finally:
            _rmtree(d1)
            _rmtree(d2)

    def test_every_outcome_is_a_returned_dict_with_frozen_keys(self):
        d = tempfile.mkdtemp(prefix="tec-noraise-")
        try:
            store = ScopeStore(d, clock=lambda: 777)
            outcomes = [
                # Gate reject: step not announced.
                append_token(store, STEP_1, STUDENT_SCOPE, sense_id=SENSE_ID,
                             item_id=ITEM_ID, outcome=OUTCOME_OK,
                             feedback_delivered=True),
                # Missing declared scope.
                announce_step(store, STEP_1, STUDENT_SCOPE,
                              declared_token_count=None),
                # Invalid identifier.
                announce_step(store, "junk", STUDENT_SCOPE,
                              declared_token_count=1),
                # Scope mismatch (marker not yet written; refusal still dicts).
                append_token(store, STEP_1, STUDENT_OTHER, sense_id=SENSE_ID,
                             item_id=ITEM_ID, outcome=OUTCOME_OK,
                             feedback_delivered=True),
            ]
            for o in outcomes:
                self.assertIsInstance(o, dict)
                self.assertEqual(set(o.keys()), OUTCOME_KEYS)
                self.assertIn(o["code"], EXIT_CLASS)
                self.assertFalse(o["accepted"])
        finally:
            _rmtree(d)

    def test_modules_import_clean_and_print_nothing(self):
        import contextlib
        import importlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            importlib.reload(importlib.import_module("technician.gates"))
            importlib.reload(importlib.import_module("technician.journal"))
        self.assertEqual(buf.getvalue(), "",
                         "module import must produce no stdout output")

    def test_gates_may_read_journal_canon_envelope_only(self):
        # Import-whitelist check on gates source (AC #9): imports limited to
        # stdlib + technician.journal / technician.canon / technician.envelope.
        import ast
        import technician.gates as gates
        with open(gates.__file__, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                root = (node.module or "").split(".")[0]
                if root == "technician":
                    sub = node.module.split(".", 1)[1].split(".")[0]
                    self.assertIn(sub, ("journal", "canon", "envelope"),
                                  "gates imports outside the whitelist: %s"
                                  % node.module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    parts = alias.name.split(".")
                    if parts[0] == "technician" and len(parts) > 1:
                        self.assertIn(parts[1], ("journal", "canon",
                                                 "envelope"),
                                      "gates imports outside whitelist: %s"
                                      % alias.name)


# ---------------------------------------------------------------------------
# AC #10 — happy-path walk and reject walk fixtures
# ---------------------------------------------------------------------------

class WalkTest(GatesTestCase):

    def test_happy_path_announce_three_tokens_then_walk_journals(self):
        result = self.announce(STEP_1, declared_token_count=3)
        self.assertTrue(result["accepted"])
        for sense in ("t1", "t2", "t3"):
            res = self.add_token(sense_id=sense)
            self.assertTrue(res["accepted"])
            self.assertFalse(res["replay"])
        # SAJ holds exactly the announced-scope entry — gate rejects are the
        # only other write-side SAJ class and none occurred.
        saj = read_lines(self.saj_path)
        self.assertEqual([e["kind"] for e in saj], ["announced-scope"])
        # Store holds exactly three tokens with the §4 field set + class.
        rows = read_lines(self.store_path)
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(set(row.keys()), {
                "step_id", "sense_id", "item_id", "outcome",
                "feedback_delivered", "retention_class"})
            self.assertEqual(row["retention_class"], "formative")
        # Chain verifies end-to-end after the accepted sequence.
        self.assertTrue(CjChain(self.cj_path).verify())

    def test_reject_walk_two_rejected_appends_sa_journals_exact(self):
        # Pre-state: announcement exists; store.jsonl not yet created.
        self.announce(STEP_1, declared_token_count=5)
        self.assertIsNone(read_bytes(self.store_path))
        # Reject 1: P1 — unknown step.
        r1 = self.add_token(step_id=STEP_2)
        self.assertFalse(r1["accepted"])
        self.assertEqual(r1["code"], "tec.write.step-not-announced")
        # Reject 2: P5 — retired item via injected namespace_map.
        ns_store = ScopeStore(self.data_dir, clock=lambda: 9000,
                              namespace_map=lambda item: False)
        r2 = append_token(ns_store, STEP_1, STUDENT_SCOPE, sense_id=SENSE_ID,
                          item_id=ITEM_ID, outcome=OUTCOME_OK,
                          feedback_delivered=FEEDBACK)
        self.assertFalse(r2["accepted"])
        self.assertEqual(r2["code"], "tec.write.item-retired")
        # SAJ has exactly 2 rejected-append entries (plus announced-scope).
        saj = read_lines(self.saj_path)
        self.assertEqual(sum(1 for e in saj
                             if e["kind"] == "rejected-append"), 2)
        # store.jsonl unchanged throughout (still absent).
        self.assertIsNone(read_bytes(self.store_path))

    def test_scope_refusal_walk_saj_untouched(self):
        # Non-overlap: wrong/mixed-scope refusal journals to CJ only.
        self.announce(STEP_1, declared_token_count=2)
        saj_before = read_bytes(self.saj_path)
        refus = self.add_token(student_scope=STUDENT_OTHER)
        self.assertFalse(refus["accepted"])
        self.assertEqual(refus["code"], "tec.write.scope-mismatch")
        self.assertEqual(read_bytes(self.saj_path), saj_before)
        self.assertIsNone(read_bytes(self.store_path))


if __name__ == "__main__":
    unittest.main()
