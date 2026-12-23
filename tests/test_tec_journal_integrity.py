"""Behavioral tests for Technician Phase 6a journal consolidation: CJ segment
rotation + anchor continuity, and the vocabulary CJ disposition invariant.

Spec anchors:
- docs/spec/technician-contract/index.md §5–§6 — lifecycle envelope; rotation
  as the bounded-growth mechanism; disposition invariant (no store disposition
  without its corresponding CJ entry); refusal journaling.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ closed
  field set, "rotation-anchor entries additionally carry the previous
  segment's head as a continuity pin" (§2), fail-closed chain integrity with
  cross-rotation verification using anchor pins (§4), lifecycle envelope:
  rotation only via a recorded anchor entry, configuration-named never valued
  magnitudes (§5).
- Target task D-6a-3 layout contract: active chain stays ``<data_dir>/cj.jsonl``;
  on rotation the sealed segment moves to ``<data_dir>/cj-segment-<n>.jsonl``
  (n ascending from 1) and the active file is reinitialized; sealed segments
  are append-frozen (never rewritten). Public surface additions pinned here by
  BEHAVIOR ONLY (rotate()/should_rotate(ceiling), ScopeStore.rotate_chain):
  no method NAME other than these declared additions is asserted anywhere —
  implementation internals stay free.

Public surface pinned by behavior (D-6a-3 declared additions):
- ``CjChain(path)`` keeps ``append(body)``, ``verify()``, ``.path`` and gains
  ``.rotate()`` and ``.should_rotate(ceiling)``.
- ``ScopeStore(data_dir, clock=None, namespace_map=None)`` keeps its read
  helpers and scope accessors and gains ``.rotate_chain(ceiling)`` — the
  orchestration seam whose ONE deterministic posture is: returns True/False,
  never raises.
- ``CJ_KINDS`` / ``SAJ_KINDS`` stay byte-for-byte the frozen enums (AC-R1 /
  AC-V5 / D-6a-1).

Scope of assertions: behavior-level only — returned values, read helpers and
raw bytes/parsed JSONL of the documented artifacts (active cj.jsonl, sealed
cj-segment-<n>.jsonl, saj.jsonl, store.jsonl, announcements.jsonl, scope.json,
vocab_ledger.jsonl, vocab_enum.jsonl). Content scans walk PARSED values
(canon_json escapes non-ASCII, so raw-text scans would be vacuous).
Bracketing discipline (Phase-5 lesson): NO journal/store byte pin spans an
``execute_purge`` call of this test's own — retention rewrites store.jsonl
(frozen behavior); snapshots bracket every purge. Deterministic time only:
injected clocks popping from int iterators; never wall-clock.

Fixtures import from tests.test_tec_vocab (the glossary/value fixtures are
shared by design — the role prompt mandates reuse).
"""
import json
import os
import tempfile
import unittest

from technician.canon import (CJ_ENTRY_TAG, INPUT_HASH_TAG, canon_json,
                              chain_hash, hash_payload)
from technician.journal import (CJ_KINDS, SAJ_KINDS, ChainIntegrityError,
                                CjChain, ScopeStore)
from technician.retention import execute_purge
from technician.vocabulary import (append_vocab_value, load_vocabulary,
                                   revise_vocab_enum, vocab_enum)

# Reused Phase-5 fixtures (glossary, clean value records, UUID scope).
from tests.test_tec_vocab import (DEF_CLEAN_1, DEF_CLEAN_2, DEF_CLEAN_3,
                                  STUDENT_A, _base_glossary, VAL_1, VAL_2,
                                  VAL_3, clean_values, make_value)


# ---------------------------------------------------------------------------
# Local helpers (style-matched to the Phase-2/4/5 suites).
# ---------------------------------------------------------------------------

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


def dir_listing(data_dir):
    return sorted(os.listdir(data_dir)) if os.path.isdir(data_dir) else []


def artifact_bytes(data_dir):
    out = {}
    for name in sorted(dir_listing(data_dir)):
        path = os.path.join(data_dir, name)
        if os.path.isfile(path):
            out[name] = read_bytes(path)
    return out


def iter_json_values(obj):
    """Yield every scalar value (object keys included) nested anywhere."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from iter_json_values(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_json_values(v)
    else:
        yield obj


def copy_tree(src_dir, dest_dir):
    """Byte-copy every artifact into a scratch dir; returns ScopeStore over it."""
    import shutil
    for name in dir_listing(src_dir):
        shutil.copy(os.path.join(src_dir, name),
                    os.path.join(dest_dir, name))
    return ScopeStore(dest_dir, clock=lambda: 1)


def segment_files(data_dir):
    """Sealed CJ segment paths in n-ascending order (layout contract)."""
    found = []
    for name in dir_listing(data_dir):
        prefix = "cj-segment-"
        if name.startswith(prefix) and name.endswith(".jsonl"):
            token = name[len(prefix):-len(".jsonl")]
            try:
                ordinal = int(token)
            except ValueError:
                continue     # foreign files matching the prefix are ignored
            found.append((ordinal, os.path.join(data_dir, name)))
    found.sort(key=lambda pair: pair[0])
    return [path for _ordinal, path in found]


def walk_history(store):
    """Full history the verify contract walks: sealed segments ascending
    (fresh chain object per segment — a sealed segment's genesis link may be
    a fresh genesis under ADR D2 link construction) followed by the active
    chain. This is the public-surface composition of cross-rotation
    verification; CjChain.verify() itself stays single-file frozen."""
    ok = True
    for path in segment_files(store.data_dir):
        ok = CjChain(path).verify() and ok
    return CjChain(store._cj.path).verify() and ok


def chain_body(entry):
    """Body-excluding-linkage projection (what digests hash over)."""
    return {k: v for k, v in entry.items() if k not in ("hash", "prev_hash")}


# Fixed literal lowercase canonical UUID v4 step fixture for synthetic chain
# entries (same convention as the Phase-2 suite).
STEP_FIXTURE = "aaaaaaa1-aaaa-4aaa-8aaa-aaaaaaaaaaa1"

# Closed computation field set — same ten fields gates.py emits (target
# task D-6a-2; replay_of is the ADR D4 addition and never belongs here).
COMPUTATION_FIELDS = frozenset({"kind", "step_id", "scope_class",
                                "input_hash", "parameters_ptr",
                                "applied_rules", "dropped", "reason_code",
                                "timestamp", "retention_class"})

ACCEPT_CODES = ("tec.write.vocab-loaded", "tec.write.vocab-appended",
                "tec.write.vocab-revised")

# Continuity-pin field name — deterministic declaration (role prompt): the
# rotation-anchor carries the sealed segment's LAST entry hash here.
ANCHOR_PIN_FIELD = "prev_segment_head"


class JournalIntegrityTestCase(unittest.TestCase):
    """Base: fresh TemporaryDirectory per test, injected clock pool, store
    built over it. Clock values are plain small ints distinct from the
    vocabulary suite's pools (disposition timestamps must not collide)."""

    CLOCK_POOL = list(range(500000, 500000 + 500))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-journal-integ-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name
        self.pool = iter(list(self.CLOCK_POOL))
        self.store = ScopeStore(self.data_dir, clock=lambda: next(self.pool))

    # -- artifact paths ----------------------------------------------------

    @property
    def cj_path(self):
        return os.path.join(self.data_dir, "cj.jsonl")

    @property
    def saj_path(self):
        return os.path.join(self.data_dir, "saj.jsonl")

    @property
    def ledger_path(self):
        return os.path.join(self.data_dir, "vocab_ledger.jsonl")

    @property
    def enum_path(self):
        return os.path.join(self.data_dir, "vocab_enum.jsonl")

    # -- chain growth helper ----------------------------------------------

    def grow_entries(self, count):
        """Append ``count`` valid computation entries through the FROZEN
        public append surface (genesis vs chained per ADR D2)."""
        chain = CjChain(self.cj_path)
        for i in range(count):
            chain.append({"kind": "computation", "step_id": STEP_FIXTURE,
                          "growth": i})

    # -- vocabulary act helpers (test_tec_vocab fixtures, local wiring) ---

    def glossary(self):
        return _base_glossary()

    def load_n(self, n, course=STUDENT_A, revision="rev-load-1"):
        return load_vocabulary(self.store, course, revision,
                               clean_values(n), self.glossary(), True)

    def snapshot_files(self):
        """Byte map of EVERY current file in data_dir (covers sealed
        segments, which single-artifact helpers miss otherwise)."""
        return artifact_bytes(self.data_dir)


# ---------------------------------------------------------------------------
# Frozen-surface regression pins (AC-P1)
# ---------------------------------------------------------------------------

class FrozenSurfaceRegressionTest(unittest.TestCase):
    """AC-P1 / D-6a-3: the FROZEN surfaces keep today's signatures and
    behavior. Pinned by behavior + introspection ONLY; no new method or
    export name beyond the two declared additions is asserted anywhere."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-frozen-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name

    def test_cjchain_append_verify_and_path_frozen(self):
        import inspect
        params = inspect.signature(CjChain.__init__).parameters
        self.assertEqual(list(params)[1:], ["path"],
                         "CjChain(path) constructor signature frozen")
        params = inspect.signature(CjChain.append).parameters
        self.assertEqual(list(params)[1:], ["body"],
                         "CjChain.append(body) signature frozen")
        path = os.path.join(self.data_dir, "cj.jsonl")
        chain = CjChain(path)
        self.assertEqual(chain.path, path, ".path attribute frozen")
        # Today's behavior unchanged: empty verifies, genesis/chained links
        # construct under the CJ domain tags (ADR D2 recomputation).
        self.assertTrue(chain.verify())
        first = {"kind": "computation", "step_id": STEP_FIXTURE}
        stored = chain.append(dict(first))
        self.assertNotIn("prev_hash", stored)
        self.assertEqual(stored["hash"],
                         hash_payload(CJ_ENTRY_TAG, first))
        second = {"kind": "computation", "step_id": STEP_FIXTURE, "n": 2}
        stored2 = chain.append(dict(second))
        self.assertEqual(stored2["prev_hash"], stored["hash"])
        self.assertEqual(stored2["hash"],
                         chain_hash(second, stored["hash"], CJ_ENTRY_TAG))
        self.assertTrue(chain.verify())

    def test_scopestore_ctor_read_helpers_and_scope_accessors_frozen(self):
        import inspect
        params = inspect.signature(ScopeStore.__init__).parameters
        self.assertEqual(list(params)[1:],
                         ["data_dir", "clock", "namespace_map"],
                         "ScopeStore ctor signature frozen")
        store = ScopeStore(self.data_dir, clock=lambda: 7)
        # Construction touches nothing; read helpers report [].
        self.assertEqual(dir_listing(self.data_dir), [])
        self.assertEqual(store.read_cj(), [])
        self.assertEqual(store.read_saj(), [])
        self.assertEqual(store.read_store(), [])
        self.assertEqual(store.read_announcements(), [])
        self.assertIsNone(store.get_scope())
        # Behavior frozen: accepted write -> marker + reads see it.
        store.set_scope(STUDENT_A)
        self.assertEqual(store.get_scope(), STUDENT_A)
        store._append_cj({"kind": "computation", "step_id": STEP_FIXTURE})
        self.assertEqual(len(store.read_cj()), 1)

    def test_cj_kinds_and_saj_kinds_stay_the_frozen_enums(self):
        # AC-R1 tail + AC-V5 + D-6a-1: neither extension adds a kind.
        self.assertIsInstance(CJ_KINDS, tuple)
        self.assertEqual(set(CJ_KINDS),
                         {"computation", "refused-invocation",
                          "chain-verification", "rotation-anchor"})
        self.assertIsInstance(SAJ_KINDS, tuple)
        self.assertEqual(set(SAJ_KINDS),
                         {"announced-scope", "flagged-announcement",
                          "rejected-append", "version-token-resolution",
                          "purge-event"})


# ---------------------------------------------------------------------------
# AC-R5 — zero literals / magnitude externality (source scan)
# ---------------------------------------------------------------------------

class ZeroLiteralsSourceScanTest(unittest.TestCase):
    """AC-R5: rotation ceiling and verification-window bound arrive ONLY as
    arguments. The scanner is the test_tec_retention style: comments,
    docstrings and string literals stripped; integer digits confined to the
    permitted set plus named contract constants; float literals banned;
    eval/exec/compile/hashlib banned."""

    MODULE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "technician", "journal.py")

    # Permitted digit tokens after stripping: ubiquitous 0 index/posture,
    # plus the module's PRE-EXISTING epoch-ms unit factor (``int(_time.time()
    # * 1000)`` — shipped, unrelated to rotation; carving it OUT means this
    # scan needs no edit when rotation lands) and the sealed-segment filename
    # base index starting at one (named filename constant, referenced through
    # its format template). Both are identifier-referenced constants — never
    # compiled-in rotation/window MAGNITUDES (posture analogue of
    # vocabulary's ``_ENUM_CAP = 6`` carve-out).
    ALLOWED_DIGITS = {"0", "1", "2", "1000"}

    def strip_noise(self, src):
        """Remove comments/docstrings/string literals via AST; fallback regex."""
        import ast
        import re
        try:
            tree = ast.parse(src)
            ranges = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) \
                        and isinstance(node.value, str):
                    ranges.append((node.lineno, node.end_lineno))
            lines = src.splitlines(keepends=True)
            kept = []
            for idx, line in enumerate(lines, start=1):
                if any(a <= idx <= b for a, b in ranges):
                    continue
                if "#" in line:
                    kept.append(line.split("#", 1)[0] + "\n")
                else:
                    kept.append(line)
            return "".join(kept)
        except SyntaxError:
            s = re.sub(r"#.*", "", src)
            s = re.sub(r'"""(?:.|\n)*?"""', '""', s)
            s = re.sub(r"'''(?:.|\n)*?'''", "''", s)
            s = re.sub(r'"[^"\n]*"', '""', s)
            s = re.sub(r"'[^'\n]*'", "''", s)
            return s

    def module_source(self):
        self.assertTrue(os.path.exists(self.MODULE_PATH),
                        "technician/journal.py must exist at " + self.MODULE_PATH)
        with open(self.MODULE_PATH, encoding="utf-8") as fh:
            return fh.read()

    def test_no_float_literals_in_stripped_source(self):
        import re
        stripped = self.strip_noise(self.module_source())
        found = re.findall(r"(?<![\w.])(\d+\.\d+|[0-9]+[eE][-+]?\d+"
                           r"|[0-9]+\.[0-9]*)", stripped)
        self.assertEqual(found, [],
                         "zero float literals permitted in journal source: %s"
                         % sorted(found))

    def test_integer_digits_confined_to_permitted_set_plus_named_consts(self):
        import re
        stripped = self.strip_noise(self.module_source())
        remainder = "\n".join(
            ln for ln in stripped.splitlines()
            if "* UNITS_MS" not in ln           # named ms-unit constant ref
            and "cj-segment" not in ln          # named filename constant
        )
        leaked = set()
        for m in re.finditer(r"(?<![\w.\"'])(\d+)(?![\w.\"'])", remainder):
            tok = m.group(1)
            if tok not in self.ALLOWED_DIGITS:
                leaked.add(tok)
        self.assertEqual(leaked, set(),
                         "digits outside the permitted set + named contract "
                         "constants forbidden in journal.py: %s" % sorted(leaked))

    def test_no_eval_exec_compile_hashlib_in_source(self):
        src = self.module_source()
        for needle in ("eval(", "exec(", "compile(", "hashlib"):
            self.assertNotIn(needle, src,
                             "%r must never appear in journal.py" % needle)


# ---------------------------------------------------------------------------
# AC-R1/R2/R3/R4 — rotation, anchor continuity, fail-closed, verification entry
# ---------------------------------------------------------------------------

class RotationAnchorShapeTest(JournalIntegrityTestCase):
    """AC-R1 + AC-R4: one rotation seals the old active file under the
    n=1 layout name; the new active segment opens with a chain-verification
    entry FOLLOWED BY the rotation-anchor entry carrying the sealed segment's
    LAST entry hash in ``prev_segment_head``; the sealed file keeps its exact
    pre-rotation bytes; both special entries recompute under canon tags."""

    def build_and_rotate(self, entries=3):
        self.grow_entries(entries)
        before_entries = read_lines(self.cj_path)
        before_bytes = read_bytes(self.cj_path)
        last_hash = before_entries[-1]["hash"]
        self.assertTrue(walk_history(self.store),
                        "green baseline: chain verifies before rotation")
        result = CjChain(self.cj_path).rotate()
        self.assertIs(result, True, "rotation of a verified chain accepts")
        return before_entries, before_bytes, last_hash

    def sealed_segment_path(self):
        segs = segment_files(self.data_dir)
        self.assertEqual(len(segs), 1,
                         "exactly one sealed segment after one rotation")
        return segs[0]

    def test_rotation_seals_segment_one_with_pre_rotation_bytes(self):
        before_entries, before_bytes, _last = self.build_and_rotate()
        sealed = self.sealed_segment_path()
        self.assertTrue(sealed.endswith("cj-segment-1.jsonl"),
                        "first sealed segment is cj-segment-1.jsonl (n from 1)")
        self.assertEqual(read_bytes(sealed), before_bytes,
                         "sealed file holds the pre-rotation bytes verbatim")
        self.assertEqual(read_lines(sealed), before_entries,
                         "sealed content equals the pre-rotation parsed chain")

    def test_anchor_pin_equals_sealed_last_entry_hash(self):
        _entries, _bytes, last_hash = self.build_and_rotate()
        active = read_lines(self.cj_path)
        anchors = [e for e in active if e.get("kind") == "rotation-anchor"]
        self.assertEqual(len(anchors), 1,
                         "exactly one rotation-anchor entry per rotation")
        anchor = anchors[0]
        self.assertIn(ANCHOR_PIN_FIELD, anchor,
                      "anchor carries the continuity-pin field %r"
                      % ANCHOR_PIN_FIELD)
        self.assertEqual(anchor[ANCHOR_PIN_FIELD], last_hash,
                         "continuity pin equals the SEALED segment's LAST "
                         "entry hash")

    def test_verification_entry_precedes_anchor_in_new_active_segment(self):
        _entries, _bytes, _last = self.build_and_rotate()
        kinds = [e.get("kind") for e in read_lines(self.cj_path)]
        self.assertIn("chain-verification", kinds,
                      "AC-R4: a chain-verification entry exists in the new "
                      "active segment")
        self.assertLess(kinds.index("chain-verification"),
                        kinds.index("rotation-anchor"),
                        "verification entry PRECEDES the anchor entry")

    def test_special_entries_have_closed_field_sets_and_valid_hashes(self):
        _entries, _bytes, last_hash = self.build_and_rotate()
        active = read_lines(self.cj_path)
        specials = [e for e in active
                    if e.get("kind") in ("chain-verification",
                                         "rotation-anchor")]
        self.assertEqual(len(specials), 2)
        prev = None
        for entry in active:
            kind = entry.get("kind")
            if kind in ("chain-verification", "rotation-anchor"):
                # Orchestrator correction (fixture defect): the closed field
                # set is the BODY set — linkage keys (hash/prev_hash) ride
                # every stored line by ADR D2 construction and the very next
                # block dereferences entry["hash"], so the whole-dict
                # equality was self-contradictory. Intent (AC-R4): the
                # body-excluding-linkage projection carries exactly the ten
                # computation fields plus the continuity pin.
                expected_keys = COMPUTATION_FIELDS | {ANCHOR_PIN_FIELD}
                self.assertEqual(set(chain_body(entry).keys()),
                                 expected_keys,
                                 "closed body field set for %s entries" % kind)
            # Linkage recomputation under the CJ domain tags (genesis vs
            # chained, ADR D2) for EVERY entry including the specials —
            # AC-R4 body check.
            body = chain_body(entry)
            if prev is None:
                recomputed = hash_payload(CJ_ENTRY_TAG, body)
            else:
                recomputed = chain_hash(body, prev, CJ_ENTRY_TAG)
            self.assertEqual(entry["hash"], recomputed,
                             "%s entry hash invalid under canon tags" % kind)
            prev = entry["hash"]
        # The anchor really points at the sealed head (not merely hex-shaped).
        anchor = [e for e in active if e.get("kind") == "rotation-anchor"][0]
        self.assertEqual(anchor[ANCHOR_PIN_FIELD], last_hash)

    def test_second_rotation_names_segment_two_and_pins_it(self):
        self.build_and_rotate(entries=2)
        # Grow and rotate again: second sealed segment, ascending n.
        self.grow_entries(2)
        second_round_entries = read_lines(self.cj_path)
        head_two = second_round_entries[-1]["hash"]
        self.assertIs(CjChain(self.cj_path).rotate(), True)
        segs = segment_files(self.data_dir)
        self.assertEqual([os.path.basename(p) for p in segs],
                         ["cj-segment-1.jsonl", "cj-segment-2.jsonl"])
        anchors = [e for e in read_lines(self.cj_path)
                   if e.get("kind") == "rotation-anchor"]
        self.assertEqual(len(anchors), 1,
                         "the newest active segment carries exactly one "
                         "anchor (previous rotation's moved with its segment)")
        self.assertEqual(anchors[0][ANCHOR_PIN_FIELD], head_two)

    def test_empty_chain_rotates_without_stray_artifact(self):
        # Green baseline first: nothing appended yet; an empty chain verifies.
        self.assertTrue(CjChain(self.cj_path).verify())
        listing_before = dir_listing(self.data_dir)
        result = CjChain(self.cj_path).rotate()
        self.assertIs(result, True, "empty chain rotates (degenerate OK)")
        self.assertEqual(dir_listing(self.data_dir), listing_before,
                         "rotating an empty chain creates no stray artifact")
        self.assertEqual(segment_files(self.data_dir), [],
                         "no sealed segment is born from an empty chain")


class ContinuousVerificationTest(JournalIntegrityTestCase):
    """AC-R2: verify() True across a three-segment history linked by anchor
    pins; tampering ANY sealed line, deleting a segment, or breaking a pin
    makes the history walk False (fail-closed, non-vacuous)."""

    def build_three_segments(self):
        # Segment generation 1.
        self.grow_entries(2)
        self.assertIs(CjChain(self.cj_path).rotate(), True)
        # Segment generation 2.
        self.grow_entries(2)
        self.assertIs(CjChain(self.cj_path).rotate(), True)
        # Active generation 3.
        self.grow_entries(2)
        self.assertEqual(len(segment_files(self.data_dir)), 2)
        self.assertTrue(walk_history(self.store),
                        "GREEN BASELINE: 3-segment history verifies")
        return segment_files(self.data_dir)

    def assert_fail_closed_false(self):
        self.assertFalse(walk_history(self.store),
                         "tampered history must verify False (fail-closed)")

    def test_three_linked_segments_verify_true(self):
        self.build_three_segments()

    def test_mutating_any_sealed_line_breaks_verification(self):
        segs = self.build_three_segments()
        for target in segs:
            with self.subTest(segment=os.path.basename(target)):
                tmp_dir = tempfile.mkdtemp(prefix="tec-mutate-")
                self.addCleanup(lambda d=tmp_dir: __import__("shutil")
                                .rmtree(d, ignore_errors=True))
                store = copy_tree(self.data_dir, tmp_dir)
                copied_target = os.path.join(
                    tmp_dir, os.path.basename(target))
                self.assertTrue(walk_history(store), "control verifies")
                lines = read_lines(copied_target)
                mutated = list(lines)
                mutated[0] = dict(mutated[0])
                mutated[0]["timestamp"] = mutated[0].get("timestamp", 0) + 1
                with open(copied_target, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(canon_json(e) for e in mutated) + "\n")
                # Orchestrator correction (fixture defect): the mutation lands
                # in the COPY, so the fail-closed assertion must walk the copy
                # (the control line above already walks `store`, not
                # self.store); walking the untouched source was
                # implementation-independent-fail.
                self.assertFalse(walk_history(store),
                                 "tampered history must verify False "
                                 "(fail-closed)")

    def test_deleting_a_sealed_segment_breaks_verification(self):
        segs = self.build_three_segments()
        victim_name = os.path.basename(segs[0])
        tmp_dir = tempfile.mkdtemp(prefix="tec-delete-")
        self.addCleanup(lambda d=tmp_dir: __import__("shutil")
                        .rmtree(d, ignore_errors=True))
        store = copy_tree(self.data_dir, tmp_dir)
        self.assertTrue(walk_history(store), "control verifies")
        os.unlink(os.path.join(tmp_dir, victim_name))
        self.assertFalse(walk_history(store),
                         "a deleted sealed segment breaks the walk")

    def test_breaking_an_anchor_pin_breaks_verification(self):
        segs = self.build_three_segments()   # green baseline inside builder
        # Break the pin INSIDE the active segment (rewrite that one file with
        # a canon-reserialized mutation of the anchor line only).
        active_entries = read_lines(self.cj_path)
        broke = False
        rewritten = []
        for entry in active_entries:
            if entry.get("kind") == "rotation-anchor":
                entry = dict(entry)
                entry[ANCHOR_PIN_FIELD] = "f" * 64
                broke = True
            rewritten.append(entry)
        self.assertTrue(broke, "positive control: anchor present to break")
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in rewritten) + "\n")
        self.assert_fail_closed_false()


class FailClosedRotationTest(JournalIntegrityTestCase):
    """AC-R3: rotation over a BROKEN chain refuses; every journal file stays
    byte-unchanged; the ScopeStore.rotate_chain seam returns True/False and
    never raises. Existing append-on-broken-chain behavior (raise
    ChainIntegrityError) is pinned too."""

    def seed_two_segments(self):
        self.grow_entries(2)
        self.assertIs(CjChain(self.cj_path).rotate(), True)
        self.grow_entries(2)
        self.assertTrue(walk_history(self.store),
                        "green baseline: healthy two-generation history")

    def break_active_chain(self):
        entries = read_lines(self.cj_path)
        broken = list(entries)
        broken[1] = dict(broken[1])
        broken[1]["step_id"] = "tampered-not-a-valid-linkage"
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in broken) + "\n")
        self.assertFalse(CjChain(self.cj_path).verify(),
                         "fault injection confirmed: active chain broken")

    def test_direct_rotate_refuses_on_broken_chain_zero_byte_change(self):
        self.seed_two_segments()
        self.break_active_chain()
        before = self.snapshot_files()
        try:
            refused = CjChain(self.cj_path).rotate()
        except ChainIntegrityError:
            refused = False     # coded refusal family accepted at this layer
        self.assertIs(refused, False,
                      "rotation over a broken chain refuses")
        after = self.snapshot_files()
        self.assertEqual(after, before,
                         "refused rotation leaves EVERY file byte-unchanged")

    def test_append_on_broken_chain_still_raises_chain_integrity_error(self):
        self.seed_two_segments()
        self.break_active_chain()
        before = read_bytes(self.cj_path)
        # Orchestrator correction (import-ordering defect, adjudicated from
        # the Code Author's suspect report): test_tec_gates' purity test
        # importlib.reloads technician.journal, rebinding the class in the
        # module dict, while this module's from-import kept the previous
        # class object — assertRaises' identity check then misses. Resolve
        # the RAISED class's own identity dynamically; the pin (append on a
        # broken chain fails closed, file untouched) is unchanged.
        import technician.journal as _journal_mod
        with self.assertRaises(_journal_mod.ChainIntegrityError):
            CjChain(self.cj_path).append({"kind": "computation",
                                          "step_id": STEP_FIXTURE})
        self.assertEqual(read_bytes(self.cj_path), before,
                         "fail-closed append leaves the file untouched")

    def test_rotate_chain_seam_returns_bool_never_raises_on_broken_chain(self):
        self.seed_two_segments()
        self.break_active_chain()
        before = self.snapshot_files()
        outcome = self.store.rotate_chain(2)   # ONE deterministic posture
        self.assertIsInstance(outcome, bool,
                              "rotate_chain posture: returns True/False")
        self.assertIs(outcome, False)
        after = self.snapshot_files()
        self.assertEqual(after, before,
                         "broken-chain rotation attempt changes NOTHING")

    def test_rotate_chain_seam_true_on_healthy_chain_then_verifies(self):
        self.grow_entries(2)
        self.assertTrue(self.store.rotate_chain(2),
                        "seam rotates a healthy chain")
        segs = segment_files(self.data_dir)
        self.assertEqual([os.path.basename(p) for p in segs],
                         ["cj-segment-1.jsonl"])
        self.assertTrue(walk_history(self.store),
                        "history verifies after the seam-driven rotation")


class ShouldRotateTest(JournalIntegrityTestCase):
    """Rotation trigger (contract §5 ownership split): should_rotate(ceiling)
    compares against a CALLER-SUPPLIED ceiling; absence of a supplied ceiling
    means no automatic rotation signal. Never mutates anything."""

    def test_absent_ceiling_means_no_automatic_rotation_signal(self):
        self.grow_entries(5)
        self.assertIs(CjChain(self.cj_path).should_rotate(None), False,
                      "no supplied ceiling => no automatic rotation")

    def test_below_ceiling_false_above_ceiling_true(self):
        self.grow_entries(3)
        chain = CjChain(self.cj_path)
        self.assertIs(chain.should_rotate(5), False,
                      "3 < 5: below the caller-supplied ceiling")
        # Boundary posture pinned decisively: EQUALITY does not trigger —
        # only going OVER the ceiling signals rotation.
        self.assertIs(chain.should_rotate(3), False,
                      "3 >= 3 reached but ceiling met exactly: equality "
                      "does NOT trigger")
        self.assertIs(chain.should_rotate(2), True,
                      "3 > 2: over the ceiling triggers rotation")
        self.assertIs(chain.should_rotate(0), True,
                      "any positive entry count trips a zero ceiling")
        listing_before = dir_listing(self.data_dir)
        self.assertIs(chain.should_rotate(1), True,
                      "pure-query repeat: still signals over-ceiling")
        self.assertEqual(dir_listing(self.data_dir), listing_before,
                         "should_rotate is pure: zero writes")


# ---------------------------------------------------------------------------
# AC-V1 — vocabulary accept disposition: exactly one computation entry per act
# ---------------------------------------------------------------------------

class VocabAcceptDispositionTest(JournalIntegrityTestCase):
    """AC-V1 (delta-pinned): each accepted load/append/revise grows cj.jsonl
    by EXACTLY ONE computation entry on the CLOSED gates field set, with
    step_id == "unresolved", reason_code == the act's own accept code, and a
    hash that recomputes under the CJ domain tags."""

    def cj_count(self):
        return len(read_lines(self.cj_path))

    def assert_disposition_entry(self, before_count, accept_code):
        after = read_lines(self.cj_path)
        self.assertEqual(len(after), before_count + 1,
                         "accepted act grows cj.jsonl by EXACTLY ONE entry")
        entry = after[-1]
        self.assertEqual(entry["kind"], "computation")
        # Orchestrator correction (fixture defect, adjudicated from the Code
        # Author's suspect report): CjChain.append necessarily persists the
        # hash/prev_hash linkage keys (ADR D2), and this very helper strips
        # them via chain_body() for the digest recompute below — whole-dict
        # equality against the ten-field set was self-contradictory. Intent
        # (AC-V1): the body-excluding-linkage projection is gates-identical.
        self.assertEqual(set(chain_body(entry).keys()), COMPUTATION_FIELDS,
                         "closed computation body field set (gates-identical)")
        self.assertEqual(entry["step_id"], "unresolved",
                         "course-level act carries the unresolved marker")
        self.assertEqual(entry["reason_code"], accept_code)
        self.assertIsInstance(entry["timestamp"], int)
        # Recompute the linkage digest under the CJ tags (chained posture:
        # predecessor exists for every act after the first).
        prev = after[-2]["hash"] if len(after) > 1 else None
        body = chain_body(entry)
        if prev is None:
            expect = hash_payload(CJ_ENTRY_TAG, body)
        else:
            self.assertEqual(entry.get("prev_hash"), prev)
            expect = chain_hash(body, prev, CJ_ENTRY_TAG)
        self.assertEqual(entry["hash"], expect,
                         "disposition entry hash recomputes under canon tags")

    def test_first_load_appends_exactly_one_computation_entry(self):
        r = self.load_n(2)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        self.assertTrue(r["accepted"])
        # Non-vacuity: the load really committed vocabulary state, and the
        # cold baseline held (no CJ file existed before the act).
        self.assertIn(VAL_1, vocab_enum(self.store, STUDENT_A))
        self.assert_disposition_entry(0, "tec.write.vocab-loaded")

    def test_append_accepted_act_adds_exactly_one_entry_with_accept_code(self):
        self.load_n(2)
        after_load = read_lines(self.cj_path)
        self.assertEqual(len(after_load), 1,
                         "load produced its disposition entry")
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value(VAL_3, DEF_CLEAN_3),
                               self.glossary(), True)
        self.assertEqual(r["code"], "tec.write.vocab-appended")
        self.assertTrue(r["accepted"])
        self.assert_disposition_entry(len(after_load),
                                      "tec.write.vocab-appended")

    def test_revise_after_purge_adds_exactly_one_entry_recomputes(self):
        # Bracketing discipline: the test's OWN execute_purge sits OUTSIDE
        # every byte/count pin — retention may rewrite store.jsonl freely.
        self.load_n(2)
        execute_purge(self.store, "course-end", True)
        before_count = len(read_lines(self.cj_path))
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-cohort-2",
                              clean_values(1), self.glossary(), True)
        self.assertEqual(r["code"], "tec.write.vocab-revised")
        self.assertTrue(r["accepted"])
        self.assert_disposition_entry(before_count,
                                      "tec.write.vocab-revised")


# ---------------------------------------------------------------------------
# AC-V2 — vocabulary refusal disposition: exactly one refused-invocation entry
# ---------------------------------------------------------------------------

class VocabRefusalDispositionTest(JournalIntegrityTestCase):
    """AC-V2: every refused vocabulary act grows the chain by EXACTLY ONE
    refused-invocation entry carrying THAT act's namespaced refusal code;
    the store artifacts vocab_enum.jsonl / vocab_ledger.jsonl stay
    byte-unchanged (snapshots around the call)."""

    def seeded_store(self):
        r = self.load_n(2)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        self.assertIn(VAL_1, vocab_enum(self.store, STUDENT_A))

    def assert_refusal_entry(self, before_count, refusal_code):
        after = read_lines(self.cj_path)
        self.assertEqual(len(after), before_count + 1,
                         "refusal grows cj.jsonl by EXACTLY ONE entry")
        entry = after[-1]
        self.assertEqual(entry["kind"], "refused-invocation")
        self.assertEqual(entry["reason_code"], refusal_code)
        self.assertTrue(refusal_code.startswith("tec."),
                        "namespaced code carried by the refusal entry")
        self.assertEqual(entry["step_id"], "unresolved")
        self.assertIn("scope_class", entry)
        self.assertIsInstance(entry["timestamp"], int)
        prev = after[-2]["hash"] if len(after) > 1 else None
        body = chain_body(entry)
        if prev is None:
            expect = hash_payload(CJ_ENTRY_TAG, body)
        else:
            self.assertEqual(entry.get("prev_hash"), prev)
            expect = chain_hash(body, prev, CJ_ENTRY_TAG)
        self.assertEqual(entry["hash"], expect,
                         "refusal entry hash recomputes under canon tags")

    def test_unauthenticated_refusal_grows_one_entry_store_artifacts_frozen(
            self):
        before_count = len(read_lines(self.cj_path))
        before_enum = read_bytes(self.enum_path)
        before_ledger = read_bytes(self.ledger_path)
        r = load_vocabulary(self.store, STUDENT_A, "rev-unauth",
                            clean_values(1), self.glossary(), False)
        self.assertFalse(r["accepted"])
        self.assertEqual(r["code"], "tec.write.unauthenticated")
        self.assert_refusal_entry(before_count, "tec.write.unauthenticated")
        self.assertEqual(read_bytes(self.enum_path), before_enum)
        self.assertEqual(read_bytes(self.ledger_path), before_ledger)

    def test_mid_run_revision_refusal_journals_codes_name(self):
        self.seeded_store()
        before_count = len(read_lines(self.cj_path))
        before_enum = read_bytes(self.enum_path)
        before_ledger = read_bytes(self.ledger_path)
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-mid",
                              clean_values(1), self.glossary(), True)
        self.assertFalse(r["accepted"])
        self.assertEqual(r["code"], "tec.write.vocab-append-only")
        self.assert_refusal_entry(before_count, "tec.write.vocab-append-only")
        self.assertEqual(read_bytes(self.enum_path), before_enum,
                         "refusal leaves vocab_enum.jsonl byte-unchanged")
        self.assertEqual(read_bytes(self.ledger_path), before_ledger,
                         "refusal leaves vocab_ledger.jsonl byte-unchanged")

    def test_uncertified_append_refusal_same_disposition_shape(self):
        self.seeded_store()
        before_count = len(read_lines(self.cj_path))
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value("no-feature-ref",
                                          "an error observed overall"),
                               self.glossary(), True)
        self.assertFalse(r["accepted"])
        self.assertEqual(r["code"], "tec.write.vocab-not-certified")
        self.assert_refusal_entry(before_count, "tec.write.vocab-not-certified")
        self.assertEqual(vocab_enum(self.store, STUDENT_A),
                         (VAL_1, VAL_2))


# ---------------------------------------------------------------------------
# AC-V3 — hash-vs-value: no content in ANY CJ entry across the full lifecycle
# ---------------------------------------------------------------------------

class VocabHashVsValueTest(JournalIntegrityTestCase):
    """AC-V3: over a full lifecycle (load + append + revise + refusals) NO
    enum value, definition, criterion ref, or course id appears in any CJ
    entry — scanned over PARSED structures (canon_json escapes non-ASCII,
    raw-text scans would be vacuous). Input hashes cover identifier fields
    only, so they can never equal a content hash trivially: they simply do
    not exist as content."""

    LIFECYCLE_VALUES = [VAL_1, VAL_2, VAL_3]
    LIFECYCLE_DEFS = [DEF_CLEAN_1, DEF_CLEAN_2, DEF_CLEAN_3]

    def test_full_lifecycle_leaks_no_content_into_cj(self):
        # Lifecycle: accept load, accept append, unauthenticated refusal,
        # mid-run revision refusal, post-purge revise accept.
        r = self.load_n(3)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        append_vocab_value(self.store, STUDENT_A,
                           make_value(VAL_3, DEF_CLEAN_3),
                           self.glossary(), True)
        load_vocabulary(self.store, STUDENT_A, "rev-no", clean_values(1),
                        self.glossary(), False)
        revise_vocab_enum(self.store, STUDENT_A, "rev-mid",
                          clean_values(1), self.glossary(), True)
        execute_purge(self.store, "course-end", True)
        revise_vocab_enum(self.store, STUDENT_A, "rev-after",
                          clean_values(1), self.glossary(), True)
        entries = read_lines(self.cj_path)
        self.assertGreaterEqual(len(entries), 5,
                                "non-vacuous scan: lifecycle wrote a real "
                                "chain")
        needles = (self.LIFECYCLE_VALUES + self.LIFECYCLE_DEFS +
                   ["s3-a", "s3-b", "s3-ab", STUDENT_A])
        for lineno, entry in enumerate(entries):
            values = {v for v in iter_json_values(entry)
                      if isinstance(v, str)}
            for needle in needles:
                self.assertNotIn(needle, values,
                                 "CJ line %d leaks content %r" % (lineno,
                                                                  needle))
        # Positive control: the scan CAN find content — the enum artifact
        # carries the value ids right now.
        enum_rows = read_lines(self.enum_path)
        flat_enum = {v for row in enum_rows
                     for v in iter_json_values(row) if isinstance(v, str)}
        self.assertTrue(flat_enum & set(self.LIFECYCLE_VALUES),
                        "positive control broken: needles absent even from "
                        "the enum artifact")

    def test_input_hash_is_not_a_content_payload_digest(self):
        # The disposition entry's input_hash is NOT a content-bearing digest:
        # recomputation over plausible content payloads never matches.
        self.load_n(1)
        entry = [e for e in read_lines(self.cj_path)
                 if e.get("kind") == "computation"][-1]
        h = entry["input_hash"]
        self.assertIsNotNone(h)
        for payload in ({}, {"value": VAL_1}, {"definition": DEF_CLEAN_1},
                        {"course_id": STUDENT_A}):
            self.assertNotEqual(h, hash_payload(INPUT_HASH_TAG, payload),
                                "input_hash must not be a content payload "
                                "digest")


# ---------------------------------------------------------------------------
# AC-V4 — disposition invariant: whole-lifecycle pairing count
# ---------------------------------------------------------------------------

class VocabDispositionPairingTest(JournalIntegrityTestCase):
    """AC-V4: vocabulary-owned file growth occurs IF AND ONLY IF a CJ entry
    was appended (whole-lifecycle pairing count). Counted deltas, so the
    test's own purge (which appends no vocabulary rows and no vocabulary CJ
    entries) cannot skew either side."""

    def test_pairing_count_over_full_lifecycle(self):
        def counts():
            cj = len(read_lines(self.cj_path))
            ledger = len(read_lines(self.ledger_path))
            enum_lines = len(read_lines(self.enum_path))
            return cj, ledger, enum_lines

        cj0, ledger0, enum0 = counts()
        outcomes = []
        outcomes.append(self.load_n(2))                       # accept
        outcomes.append(append_vocab_value(                  # accept
            self.store, STUDENT_A, make_value(VAL_3, DEF_CLEAN_3),
            self.glossary(), True))
        outcomes.append(load_vocabulary(self.store, STUDENT_A, "rev-r1",
                                        clean_values(1),
                                        self.glossary(), False))  # refuse
        outcomes.append(revise_vocab_enum(self.store, STUDENT_A, "rev-mid",
                                          clean_values(1),
                                          self.glossary(), True))  # refuse
        execute_purge(self.store, "course-end", True)             # bracketed
        outcomes.append(revise_vocab_enum(self.store, STUDENT_A, "rev-r2",
                                          clean_values(1),
                                          self.glossary(), True))  # accept
        accepts = sum(1 for o in outcomes if o["accepted"])
        refusals = len(outcomes) - accepts
        self.assertEqual((accepts, refusals), (3, 2),
                         "lifecycle shape: 3 accepts, 2 refusals")
        cj_end, ledger_end, enum_end = counts()
        self.assertEqual(cj_end - cj0, len(outcomes),
                         "EVERY vocabulary act journaled exactly one CJ "
                         "entry (pairing count)")
        # Vocabulary-owned growth iff acts happened: ledger grew with the
        # accepted values; enum-state rows exist iff acts touched disk.
        self.assertGreater(ledger_end, ledger0,
                           "accepted acts grow the ledger")
        self.assertGreater(enum_end, enum0,
                           "accepted acts grow the enum-state rows")
        self.assertTrue(read_lines(self.cj_path),
                        "chain non-empty at end")


# ---------------------------------------------------------------------------
# AC-V5 — no SAJ pollution: SAJ bytes unchanged across ALL vocabulary acts
# ---------------------------------------------------------------------------

class VocabNoSajPollutionTest(JournalIntegrityTestCase):
    """AC-V5 / D-6a-1: SAJ byte-unchanged across every vocabulary act (the
    test's own purge is bracketed out of the span, per Phase-5 discipline);
    SAJ_KINDS untouched (pinned in FrozenSurfaceRegressionTest)."""

    def test_saj_untouched_across_every_vocabulary_act(self):
        sajs_before = read_bytes(self.saj_path)
        self.assertIsNone(sajs_before,
                          "cold baseline: vocabulary alone never created SAJ")
        self.load_n(2)
        append_vocab_value(self.store, STUDENT_A,
                           make_value(VAL_3, DEF_CLEAN_3),
                           self.glossary(), True)
        load_vocabulary(self.store, STUDENT_A, "rev-x", clean_values(1),
                        self.glossary(), False)
        revise_vocab_enum(self.store, STUDENT_A, "rev-y", clean_values(1),
                          self.glossary(), True)
        self.assertIsNone(read_bytes(self.saj_path),
                          "no vocabulary act EVER writes saj.jsonl")

    def test_saj_unchanged_across_acts_bracketing_the_own_purge(self):
        # Purge-bracketed variant: capture SAJ bytes immediately around the
        # test's own purge — retention owns the purge event; vocabulary acts
        # on both sides leave those bytes frozen.
        self.load_n(1)
        sajd_before = read_bytes(self.saj_path)
        self.assertIsNone(sajd_before, "still cold pre-purge")
        execute_purge(self.store, "course-end", True)
        after_purge = read_bytes(self.saj_path)
        self.assertIsNotNone(after_purge, "purge journals its own event")
        revise_vocab_enum(self.store, STUDENT_A, "rev-z", clean_values(1),
                          self.glossary(), True)
        append_vocab_value(self.store, STUDENT_A,
                           make_value(VAL_2, DEF_CLEAN_2),
                           self.glossary(), True)  # refuse: enum dead
        self.assertEqual(read_bytes(self.saj_path), after_purge,
                         "vocabulary acts leave the purge-time SAJ bytes "
                         "byte-identical")

    def test_vocabulary_acts_never_rename_or_remove_artifacts(self):
        self.load_n(2)
        listing_before = set(dir_listing(self.data_dir))
        append_vocab_value(self.store, STUDENT_A,
                           make_value(VAL_3, DEF_CLEAN_3),
                           self.glossary(), True)
        load_vocabulary(self.store, STUDENT_A, "rev-ren", clean_values(1),
                        self.glossary(), False)
        listing_after = set(dir_listing(self.data_dir))
        added = listing_after - listing_before
        self.assertTrue(added <= {"cj.jsonl"},
                        "only CJ may appear; foreign artifact(s): %s"
                        % sorted(added))
        self.assertFalse(listing_before - listing_after,
                         "no artifact ever removed by vocabulary acts")


if __name__ == "__main__":
    unittest.main()