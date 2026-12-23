"""Behavioral tests for Technician professor-vocabulary load-gate (Phase 5).

Spec anchors:
- docs/spec/professor-vocabulary/index.md §2 — per-course enum, hard cap of
  six values, no override clause, closed producer-domain enum
  ("structure_visible", "observational").
- §3 — behavioural-certification criterion ((a) at least one structure-visible
  feature reference, (b) no banned-term token hit), per-value gating with
  warning records, whole-enum rejection only on structural emptiness,
  certification provenance {enum_value, criterion_ref, timestamp} bound to
  the Professor-authenticated course revision.
- §4 — the category is inert: derivation-input exclusion as a STRUCTURAL
  check (enumerate derivation inputs, confirm absence of the category key).
- §5 — evolution: Professor-authenticated acts, append-only during an active
  run, mid-run deletion banned outright, between-run revision after purge,
  self-contained `out_of_enum` reject decided without any ledger lookup.
- §6 — lifecycle: enum dies with the course-end purge; surviving course-scoped
  audit ledger with the CLOSED four-field schema
  {enum_value, criterion_ref, timestamp, revision_ref}; zero per-student/
  per-step/behavioral fields.
- Phase-5 operator decisions (2026-12-23): library-only surface; out_of_enum
  rides tec.write.out-of-enum; ZERO compiled-in lexicon/feature literals
  (lexicon and feature list are config-supplied glossary inputs); ledger =
  vocab-owned vocab_ledger.jsonl + enum state vocab_enum.jsonl under
  store.data_dir, no SAJ integration this phase.

Import convention: every name imports from `technician.vocabulary` directly at
module import time; against the pre-implementation tree this suite fails with
ModuleNotFoundError — the expected red baseline (anti-reversed-TDD). The
`tests` package is a plain directory (unittest discovery namespace), so no
__init__.py shim here.

Testable surface (frozen by target-task AC #11, 9 public items):
- technician.vocabulary exports exactly: VOCAB_CODES, EXIT_CLASS,
  load_vocabulary, validate_glossary, append_vocab_value, revise_vocab_enum,
  is_in_enum, vocab_enum, check_inertness.
- VOCAB_CODES == the eleven-code closed set; EXIT_CLASS total over it; all
  accepts exit 0, all rejects/refusals exit 1.
- Outcome dicts carry {"code", "accepted", "exit_class", "state"}; gates'
  vocab_enum -> tuple; is_in_enum -> {"code", "in_enum", "exit_class",
  "state"}.

Scope of assertions: behavior-level only — returned dicts, read helpers and
raw bytes/parsed JSONL of the documented artifacts (store.jsonl,
announcements.jsonl, cj.jsonl, saj.jsonl, scope.json plus the vocabulary-
owned vocab_ledger.jsonl / vocab_enum.jsonl). Glossary, definitions and
feature tags are English ASCII TEST fixtures — the lexicon and feature
references are config-supplied; the gate is language-agnostic (one Cyrillic
pair proves it). Deterministic time only: injected clock pops from an int
iterator. Content scans assert on PARSED values, never raw serialized text.
"""
import ast
import json
import os
import re
import shutil
import tempfile
import unittest

from technician.canon import canon_json
from technician.journal import ScopeStore
from technician.retention import execute_purge
from technician.vocabulary import (EXIT_CLASS, VOCAB_CODES,
                                   append_vocab_value, check_inertness,
                                   is_in_enum, load_vocabulary,
                                   revise_vocab_enum, validate_glossary,
                                   vocab_enum)

# ---------------------------------------------------------------------------
# Fixtures — fixed literal lowercase canonical UUID v4 strings; never
# wall-clock (injected clock pops from an iterator of ints). Value ids,
# definitions, banned terms and structure-feature tags are ENGLISH ASCII test
# data (config-supplied posture); the *_CYR pair carries non-ASCII tokens for
# the content-agnosticism proof. None of these term strings may ever appear
# inside the module source (zero-literals scan).
# ---------------------------------------------------------------------------

STUDENT_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"   # single scope
STEP_1 = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"

# Distinct value ids.
VAL_1 = "premature-formula-commit"
VAL_2 = "order-blind-skip"
VAL_3 = "format-drift-drop"
VAL_4 = "numeric-sign-overlook"
VAL_5 = "token-position-slide"
VAL_SEVENTH_ID = "seventh-intruder"        # would-be seventh distinct value
VAL_OBS_CLEAN = "observational-pacing-note"
VAL_OBS_BANNED = "observational-anxious-note"
VAL_NOFEAT = "no-feature-reference"
VAL_ANXIOUS = "anxious-token-defect"
VAL_LAZY = "lazy-sign-defect"
VAL_SHORTCUT = "shortcut-order-defect"
VAL_SUBSTR_OK = "classifier-of-items"
VAL_CASEHIT = "lazy-capital-hit"
VAL_FEAT_NEG = "compound-signage-review"
VAL_FEAT_POS = "plain-sign-review"
VAL_MAL_1 = "malformed-no-definition"
VAL_MAL_2 = "malformed-domain-mixed"

# Clean definitions: each references >=1 structure feature, none contains a
# banned term. Every definition stays inside the fixture vocabulary below.
DEF_CLEAN_1 = "answers before reading the prompt, skipping the item ordering"
DEF_CLEAN_2 = "ignores the item order and answers out of sequence"
DEF_CLEAN_3 = "drops required answer formatting markers from the output"
DEF_CLEAN_4 = "misses the sign of the computed numeric sign field"
DEF_CLEAN_5 = "tokens shift position behind the announced token-position index"
DEF_FILLER_SIX = "skips declared tokens when tracking the announced ordering"
DEF_SEVENTH = "adds an unrequested extra token disrupting the announced ordering"
DEF_OBS_CLEAN = "annotator marks pacing drift around token-position shifts"

# Banned observations that ALSO reference a structure feature: the banned-
# term check runs FIRST, so these reject even though they cite features.
DEF_BANNED_ANXIOUS = "feels anxious about the token-position of each answer"
DEF_BANNED_LAZY = "displays lazy shortcuts ignoring the numeric sign entirely"

# Malformed-by-certification but structurally valid records.
DEF_NO_FEATURE = "an error observed in the overall conduct of the learner"
DEF_BANNED_ONLY = "the student feels anxious throughout the whole session"

# Revision-after-purge probe: passes under the base glossary, fails once
# "shortcut" joins the banned lexicon (no grandfathering, §5). The whole
# token "shortcut" itself must appear (orchestrator fixture correction —
# "shortest" is a different token and would not hit the ban).
DEF_SHORTCUT_PASS = "takes a shortcut through the item ordering"

# Cyrillic pair: identical matcher, other locale/script. CLEAN carries whole
# tokens from the cyrillic feature list the test injects (orchestrator
# correction: criterion (a) needs feature references from the caller-supplied
# glossary; the base English list cannot match Cyrillic text).
VAL_CYR_DEFECT = "дефект-токен"
VAL_CYR_CLEAN = "чистый-токен"
DEF_CYR_CLEAN = "пропуск токена на позиции ответа"
DEF_CYR_BANNED = "ленивый пропуск токена без чтения задания"
BANNED_CYR_TERM = "ленивый"
CYR_FEATURE_TOKENS = ["токена", "позиции"]

DOMAIN_STRUCTURE = "structure_visible"
DOMAIN_OBSERVATIONAL = "observational"


def _base_glossary():
    """Caller-authoritative certification inputs: banned-term lexicon, the
    structure-visible feature reference list, stable criterion-ref ids, the
    reject-clause ref carried by warning records and the revision ref the
    ledger pins. These exact strings must NEVER be compiled into the module."""
    return {
        "banned_terms": ["lazy", "anxious", "motivation"],
        "structure_features": [
            "token-position", "numeric-sign", "ordering",
            "formatting", "answer-sequence", "sequence", "position",
            "sign", "index", "track", "declared", "route", "shortest",
            "item",
        ],
        "criterion_refs": ["s3-a", "s3-b", "s3-ab"],
        "reject_criterion_ref": "s3-reject",
        "revision_ref": "rev-test-alpha",
    }


def make_value(value_id, definition, domain=DOMAIN_STRUCTURE):
    return {"value": value_id, "definition": definition,
            "producer_domain": domain}


def clean_values(n):
    """n distinct certifiable values (filler covers slot six)."""
    names = [VAL_1, VAL_2, VAL_3, VAL_4, VAL_5, VAL_SEVENTH_ID]
    defs = [DEF_CLEAN_1, DEF_CLEAN_2, DEF_CLEAN_3, DEF_CLEAN_4, DEF_CLEAN_5,
            DEF_FILLER_SIX]
    return [make_value(names[i], defs[i]) for i in range(n)]


DERIVATION_INPUTS = ["step_id", "sense_id", "item_id", "outcome",
                     "feedback_delivered"]


def fresh_store(data_dir=None):
    """A deterministic store on its own dir; the caller owns cleanup."""
    if data_dir is None:
        data_dir = tempfile.mkdtemp(prefix="tec-vocab-x-")
    pool = iter(list(range(10 ** 6, 10 ** 6 + 400)))
    return ScopeStore(data_dir, clock=lambda: next(pool))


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


class VocabTestCase(unittest.TestCase):
    """Base: fresh TemporaryDirectory per test, injected clock, vocabulary
    fixtures, artifact-path properties, outcome-shape assertors and the
    zero-growth snapshot helper. All durable state lives under data_dir;
    nothing relies on the wall clock."""

    CLOCK_POOL = list(range(10 ** 6, 10 ** 6 + 400))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-vocab-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name
        self.pool = iter(list(self.CLOCK_POOL))
        self.store = ScopeStore(self.data_dir, clock=lambda: next(self.pool))

    # -- artifact paths ----------------------------------------------------

    @property
    def ledger_path(self):
        return os.path.join(self.data_dir, "vocab_ledger.jsonl")

    # -- vocabulary fixtures -----------------------------------------------

    def glossary(self):
        return _base_glossary()

    def load_n(self, n, glossary=None, authenticated=True):
        return load_vocabulary(self.store, STUDENT_A, "rev-load-1",
                               clean_values(n),
                               glossary if glossary is not None
                               else self.glossary(),
                               authenticated)

    # -- real-gate evidence builders (non-vacuity controls only) ------------

    # -- result-shape helpers ----------------------------------------------

    ACCEPT_CODES = frozenset({"tec.write.accepted", "tec.write.vocab-loaded",
                              "tec.write.vocab-appended",
                              "tec.write.vocab-revised"})
    OUTCOME_KEYS = {"code", "accepted", "exit_class", "state"}

    def assert_outcome_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), self.OUTCOME_KEYS,
                         "vocabulary outcomes carry exactly the frozen key "
                         "set {code, accepted, exit_class, state}")
        self.assertIn(result["code"], VOCAB_CODES,
                      "emitted code outside the closed enum: %r"
                      % result["code"])
        self.assertIn(result["code"], EXIT_CLASS)
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])
        self.assertIsInstance(result["accepted"], bool)
        self.assertIsInstance(result["state"], dict)
        if result["code"] in self.ACCEPT_CODES:
            self.assertTrue(result["accepted"],
                            "accept codes carry accepted=True")
            self.assertEqual(result["exit_class"], 0,
                             "every accept maps to exit class 0")
        else:
            self.assertFalse(result["accepted"],
                             "refusal/rejection codes carry accepted=False")
            self.assertEqual(result["exit_class"], 1,
                             "every refusal/rejection maps to exit class 1")

    def snapshot(self):
        """(listing, byte map of every file, CJ entry count, vocab-owned
        bytes) — zero-growth pins. The vocab-bytes leg is what AC-V2 freezes
        across a refusal; cj_count is the exactly-one disposition baseline."""
        return (dir_listing(self.data_dir), artifact_bytes(self.data_dir),
                len(self.cj_disposition()), self.vocab_bytes())

    def cj_disposition(self):
        """Parsed CJ entries of data_dir (Phase 6a consolidation: every
        vocabulary act now grows cj.jsonl by EXACTLY ONE disposition entry)."""
        return read_lines(os.path.join(self.data_dir, "cj.jsonl"))

    def vocab_bytes(self):
        """Byte map of the vocabulary-owned store artifacts (AC-V2/V5 freeze
        set — the ledger and enum-state files refusals must never touch)."""
        out = {}
        for name in ("vocab_ledger.jsonl", "vocab_enum.jsonl"):
            out[name] = read_bytes(os.path.join(self.data_dir, name))
        return out

    def assert_no_growth(self, before):
        # Pre-6a this froze EVERY artifact across a refused vocabulary act.
        # The Phase-6a disposition invariant replaces the byte-equality leg:
        # a refusal grows cj.jsonl by exactly one refused-invocation entry;
        # the directory listing stays frozen AND the vocabulary-owned store
        # artifacts stay byte-unchanged (replaced mechanically at every call
        # site per the pre-declared pin update).
        listing_before, _bytes_before, cj_count_before, vocab_bytes_before = before
        # Orchestrator correction (fixture defect, adjudicated from the Code
        # Author's suspect report): a refusal on a COLD store legitimately
        # creates cj.jsonl with its one disposition entry — the +1 leg below
        # requires it — so the listing leg must exempt exactly that one
        # filename instead of freezing it out of existence. Intent preserved:
        # no OTHER file may appear or rename across a refusal.
        listing_after = [n for n in dir_listing(self.data_dir)
                         if n != "cj.jsonl"]
        self.assertEqual(listing_after,
                         [n for n in listing_before if n != "cj.jsonl"],
                         "refusal must not create or rename ANY file "
                         "besides the CJ disposition artifact")
        self.assertEqual(self.vocab_bytes(), vocab_bytes_before,
                         "refusal leaves the vocabulary-owned store "
                         "artifacts byte-unchanged")
        entries = self.cj_disposition()
        self.assertEqual(len(entries), cj_count_before + 1,
                         "refusal grows cj.jsonl by EXACTLY ONE entry")
        entry = entries[-1]
        self.assertEqual(entry["kind"], "refused-invocation")
        self.assertEqual(entry.get("step_id"), "unresolved")
        self.assertIsInstance(entry.get("timestamp"), int)

    def journal_snapshot(self):
        """Bytes of the non-CJ journal-side artifacts. The CJ leg moved out:
        Phase 6a's disposition invariant grows cj.jsonl by exactly one entry
        per vocabulary act (pinned in test_tec_journal_integrity.py and via
        snapshot() here), so this map covers only the artifacts the
        vocabulary module must NOT touch."""
        out = {}
        for name in ("saj.jsonl", "store.jsonl",
                     "announcements.jsonl", "scope.json"):
            out[name] = read_bytes(os.path.join(self.data_dir, name))
        return out

    def assert_disposition(self, result, before_cj_count):
        """AC-V1/V2 exactly-one disposition pin for ONE vocabulary act:
        accepted -> exactly one computation entry carrying the act's accept
        code; refusal -> exactly one refused-invocation entry carrying the
        act's own namespaced refusal code. Field-set/hash validation lives
        in tests/test_tec_journal_integrity.py."""
        after = self.cj_disposition()
        self.assertEqual(len(after), before_cj_count + 1,
                         "vocabulary act grows cj.jsonl by EXACTLY ONE "
                         "disposition entry")
        entry = after[-1]
        if result["accepted"]:
            self.assertEqual(entry["kind"], "computation")
        else:
            self.assertEqual(entry["kind"], "refused-invocation")
        self.assertEqual(entry.get("reason_code"), result["code"])

# ---------------------------------------------------------------------------
# Module surface frozen by the target task (prompt contract).
# ---------------------------------------------------------------------------

class ModuleSurfaceTest(unittest.TestCase):
    """Public surface pinned: exports exactly the nine named items."""

    EXPECTED_SURFACE = {
        "VOCAB_CODES", "EXIT_CLASS", "load_vocabulary", "validate_glossary",
        "append_vocab_value", "revise_vocab_enum", "is_in_enum", "vocab_enum",
        "check_inertness",
    }

    def test_vocabulary_exports_exactly_the_frozen_names(self):
        import technician.vocabulary as vocabulary
        public = {n for n in vars(vocabulary) if not n.startswith("_")}
        self.assertEqual(public, self.EXPECTED_SURFACE,
                         "vocabulary public surface must be exactly the "
                         "target-task names")


# ---------------------------------------------------------------------------
# AC#11 — codes closed enum; EXIT_CLASS total over it; accepts 0, refuses 1
# ---------------------------------------------------------------------------

class ClosedCodeEnumTest(VocabTestCase):

    EXPECTED_CODES = frozenset({
        "tec.write.accepted", "tec.write.vocab-loaded",
        "tec.write.vocab-appended", "tec.write.vocab-revised",
        "tec.write.vocab-enum-empty", "tec.write.vocab-not-certified",
        "tec.write.vocab-glossary-invalid", "tec.write.vocab-append-only",
        "tec.write.vocab-not-inert", "tec.write.out-of-enum",
        "tec.write.unauthenticated",
    })

    def test_vocab_codes_is_exactly_the_eleven_code_set(self):
        self.assertIsInstance(VOCAB_CODES, frozenset)
        self.assertEqual(set(VOCAB_CODES), self.EXPECTED_CODES)

    def test_exit_class_totals_the_set_accepts_zero_refusals_one(self):
        self.assertIsInstance(EXIT_CLASS, dict)
        self.assertEqual(set(EXIT_CLASS.keys()), set(VOCAB_CODES),
                         "EXIT_CLASS must cover EVERY emitted code")
        for code, cls in EXIT_CLASS.items():
            self.assertIsInstance(cls, int)
            if code in ("tec.write.accepted", "tec.write.vocab-loaded",
                        "tec.write.vocab-appended",
                        "tec.write.vocab-revised"):
                self.assertEqual(cls, 0, "accept code %r maps to 0" % code)
            else:
                self.assertEqual(cls, 1,
                                 "refusal/rejection code %r maps to 1"
                                 % code)

    def test_every_observed_outcome_code_stays_inside_the_closed_set(self):
        """Cross-cutting pin through several live acts: whatever code shows
        up anywhere is registered and exit-mapped (assert_outcome_shape also
        enforces this on every single assertion in this suite)."""
        r_empty = load_vocabulary(self.store, STUDENT_A, "rev-reg", [],
                                  _base_glossary(), True)
        r_loaded = self.load_n(1)
        r_member = is_in_enum(self.store, STUDENT_A, VAL_1)
        self.assertIn(r_empty["code"], VOCAB_CODES)
        self.assertIn(r_loaded["code"], VOCAB_CODES)
        self.assertIn(r_member["code"], VOCAB_CODES)
        self.assertIn("tec.write.vocab-enum-empty", VOCAB_CODES)


# ---------------------------------------------------------------------------
# AC#1 — cap (§2): six load fine; a seventh distinct value refuses with
# tec.write.out-of-enum exit 1, ZERO filesystem growth. No override clause.
# ---------------------------------------------------------------------------

class CapSixTest(VocabTestCase):

    def test_loading_six_certified_values_succeeds(self):
        r = self.load_n(6)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertIsInstance(enum, tuple)
        self.assertEqual(len(enum), 6)
        for name in (VAL_1, VAL_2, VAL_3, VAL_4, VAL_5, VAL_SEVENTH_ID):
            self.assertIn(name, enum)

    def test_seventh_distinct_value_at_load_refuses_no_growth(self):
        seven = clean_values(6) + [make_value(VAL_SUBSTR_OK, DEF_CLEAN_1)]
        before = self.snapshot()
        r = load_vocabulary(self.store, STUDENT_A, "rev-cap", seven,
                            self.glossary(), True)  # refusal -> +1 CJ entry
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.out-of-enum")
        self.assertEqual(r["exit_class"], 1)
        self.assertFalse(r["accepted"])
        self.assertEqual(vocab_enum(self.store, STUDENT_A), ())
        self.assert_no_growth(before)
        # No ledger line, no enum change.
        self.assertEqual(read_lines(self.ledger_path), [])

    def test_append_presenting_a_seventh_value_into_capped_enum_refuses(self):
        self.load_n(6)
        before = self.snapshot()
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value("cap-seventh-entry", DEF_SEVENTH),
                               self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.out-of-enum")
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(len(vocab_enum(self.store, STUDENT_A)), 6)
        self.assert_no_growth(before)


# ---------------------------------------------------------------------------
# AC#2 — per-value certification (§3): banned-term check FIRST (even when a
# structure feature is referenced), observational domain identical gate.
# ---------------------------------------------------------------------------

class PerValueCertificationTest(VocabTestCase):

    def test_clean_and_banned_values_gate_individually(self):
        values = [make_value(VAL_1, DEF_CLEAN_1),
                  make_value(VAL_NOFEAT, DEF_NO_FEATURE),
                  make_value(VAL_OBS_BANNED, DEF_BANNED_ONLY,
                             DOMAIN_OBSERVATIONAL)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-cert", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertIn(VAL_1, enum)
        self.assertNotIn(VAL_NOFEAT, enum)
        self.assertNotIn(VAL_OBS_BANNED, enum,
                         "observational domain passes the IDENTICAL gate")
        warnings = r["state"]["warnings"]
        self.assertIsInstance(warnings, list)
        rejected = [w for w in warnings if w.get("enum_value") == VAL_NOFEAT]
        self.assertEqual(len(rejected), 1,
                         "one warning record per rejected value")
        w = rejected[0]
        self.assertEqual(set(w.keys()),
                         {"enum_value", "criterion_ref", "timestamp"})
        self.assertEqual(w["criterion_ref"],
                         self.glossary()["reject_criterion_ref"],
                         "warning rides the reject-clause ref")
        self.assertIsInstance(w["timestamp"], int)

    def test_banned_term_hit_rejects_even_when_feature_referenced(self):
        # Check (b) runs FIRST: both definitions DO reference structure
        # features (token-position / numeric sign) yet carry banned terms.
        values = [make_value(VAL_ANXIOUS, DEF_BANNED_ANXIOUS),
                  make_value(VAL_LAZY, DEF_BANNED_LAZY)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-cert-b", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-enum-empty",
                         "all values failed -> whole-enum emptiness refusal")
        warned = {w.get("enum_value")
                  for w in r["state"].get("warnings") or []}
        self.assertEqual(warned, {VAL_ANXIOUS, VAL_LAZY},
                         "banned-term hits reject individually even with "
                         "a referenced structure feature")

    def test_observational_clean_value_passes_identical_gate(self):
        values = [make_value(VAL_OBS_CLEAN, DEF_OBS_CLEAN,
                             DOMAIN_OBSERVATIONAL)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-obs-ok", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        self.assertIn(VAL_OBS_CLEAN, vocab_enum(self.store, STUDENT_A))


# ---------------------------------------------------------------------------
# AC#3 — whole-enum rejection on structural emptiness (§3); losing one
# value keeps loading (per-value gating, not emptiness).
# ---------------------------------------------------------------------------

class StructuralEmptinessTest(VocabTestCase):

    def test_all_values_failing_refuses_whole_enum_no_growth(self):
        values = [make_value(VAL_NOFEAT, DEF_NO_FEATURE),
                  make_value(VAL_OBS_BANNED, DEF_BANNED_ONLY,
                             DOMAIN_OBSERVATIONAL)]
        before = self.snapshot()
        r = load_vocabulary(self.store, STUDENT_A, "rev-empty", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-enum-empty")
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(vocab_enum(self.store, STUDENT_A), ())
        self.assert_no_growth(before)

    def test_empty_input_list_refuses_same_code(self):
        before = self.snapshot()
        r = load_vocabulary(self.store, STUDENT_A, "rev-empty-in", [],
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-enum-empty")
        self.assert_no_growth(before)

    def test_losing_one_value_keeps_enum_loading(self):
        values = clean_values(2) + [make_value(VAL_NOFEAT, DEF_NO_FEATURE)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-partial", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded",
                         "per-value gating, not emptiness (§3)")
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertNotIn(VAL_NOFEAT, enum)
        self.assertGreaterEqual(len(enum), 1)


# ---------------------------------------------------------------------------
# AC#4 — certification provenance (§3): one three-field record per accepted
# value returned AND appended to the CLOSED four-field ledger schema.
# ---------------------------------------------------------------------------

class ProvenanceLedgerTest(VocabTestCase):

    LEDGER_FIELDS = {"enum_value", "criterion_ref", "timestamp",
                     "revision_ref"}

    def test_each_accepted_value_yields_record_and_ledger_line(self):
        r = self.load_n(3)
        self.assert_outcome_shape(r)
        records = r["state"]["records"]
        self.assertIsInstance(records, list)
        self.assertEqual(len(records), 3,
                         "exactly one provenance record per accepted value")
        for rec in records:
            self.assertEqual(set(rec.keys()),
                             {"enum_value", "criterion_ref", "timestamp"},
                             "the RETURNED provenance record is three-field")
            self.assertIn(rec["enum_value"], (VAL_1, VAL_2, VAL_3))
            self.assertIn(rec["criterion_ref"],
                          self.glossary()["criterion_refs"])
            self.assertIsInstance(rec["timestamp"], int)
            self.assertIn(rec["timestamp"], self.CLOCK_POOL,
                          "timestamp comes from store.clock()")
        entries = read_lines(self.ledger_path)
        self.assertEqual(len(entries), 3,
                         "every accepted value appends one ledger line")
        self.assertEqual({e["enum_value"] for e in entries},
                         {VAL_1, VAL_2, VAL_3})

    def test_ledger_entry_schema_is_closed_four_fields_only(self):
        r = self.load_n(2)
        self.assert_outcome_shape(r)
        entries = read_lines(self.ledger_path)
        self.assertTrue(entries)
        for entry in entries:
            self.assertEqual(set(entry.keys()), self.LEDGER_FIELDS,
                             "ledger schema is CLOSED (§6): exactly "
                             "{enum_value, criterion_ref, timestamp, "
                             "revision_ref} — leak probe fails here")
            self.assertEqual(entry["revision_ref"],
                             self.glossary()["revision_ref"])
            for value in entry.values():
                if isinstance(value, str):
                    self.assertNotIn(STUDENT_A, value,
                                     "no per-student field in ledger")
                    self.assertNotIn(STEP_1, value,
                                     "no per-step field in ledger")

    def test_rejected_values_leave_no_ledger_or_record_line(self):
        values = [make_value(VAL_1, DEF_CLEAN_1),
                  make_value(VAL_NOFEAT, DEF_NO_FEATURE)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-prov", values,
                            self.glossary(), True)
        self.assert_outcome_shape(r)
        entries = read_lines(self.ledger_path)
        self.assertEqual([e["enum_value"] for e in entries], [VAL_1],
                         "provenance exists only for LOAD-TIME ACCEPTS")
        warned = [w["enum_value"]
                  for w in r["state"].get("warnings") or []]
        self.assertIn(VAL_NOFEAT, warned)


# ---------------------------------------------------------------------------
# AC#5 — authentication (§5 purge-authority analogue): non-True refuses with
# zero filesystem growth across ALL write acts; omitted arg refuses too.
# ---------------------------------------------------------------------------

NON_TRUE_VALUES = [False, None, 1, "yes", 0]


class AuthenticationTest(VocabTestCase):

    def test_non_true_authentications_refuse_across_write_acts(self):
        for bad in NON_TRUE_VALUES:
            with self.subTest(professor_authenticated=repr(bad)):
                tmp = tempfile.mkdtemp(prefix="tec-vocab-auth-")
                self.addCleanup(shutil.rmtree, tmp, True)
                store = fresh_store(tmp)
                glos = self.glossary()
                snapshot = dir_listing(tmp), artifact_bytes(tmp)
                cj_before = []          # AC-V2: every refused act journals
                outcomes = [            # exactly one refused-invocation
                    load_vocabulary(store, STUDENT_A, "rev-auth",
                                    clean_values(2), glos, bad),
                    append_vocab_value(store, STUDENT_A,
                                       make_value("extra-val",
                                                  DEF_FILLER_SIX),
                                       glos, bad),
                    revise_vocab_enum(store, STUDENT_A, "rev-auth2",
                                      clean_values(2), glos, bad),
                ]
                for outcome in outcomes:
                    self.assert_outcome_shape(outcome)
                    self.assertEqual(outcome["code"],
                                     "tec.write.unauthenticated")
                    self.assertEqual(outcome["exit_class"], 1)
                    self.assertFalse(outcome["accepted"])
                self.assertEqual(len(read_lines(
                    os.path.join(tmp, "cj.jsonl"))), len(cj_before) + 3,
                    "each unauthenticated act grows cj.jsonl by EXACTLY "
                    "ONE entry (%r)" % (bad,))
                self.assertEqual([n for n in dir_listing(tmp)
                                  if n != "cj.jsonl"],
                                 [n for n in snapshot[0] if n != "cj.jsonl"],
                                 "unauthenticated acts create NO foreign "
                                 "file beyond the CJ chain (%r)" % (bad,))

    def test_missing_authentication_argument_refuses_unauthenticated(self):
        # Omitted keyword rides the same posture: the acts take NO default
        # authority — calling them WITHOUT the flag must still refuse, never
        # accept (TypeError on a missing positional also counts as refusal).
        try:
            r = load_vocabulary(self.store, STUDENT_A, "rev-noauth",
                                clean_values(2), self.glossary())
        except TypeError:
            return   # required-parameter absence refuses too (no acceptance)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.unauthenticated")
        self.assertEqual(vocab_enum(self.store, STUDENT_A), ())

    def test_authenticated_true_loads_clean_baseline(self):
        # Positive control: literal True flows through (else the refusals
        # above could be vacuously equal to broken acceptance).
        r = self.load_n(2, authenticated=True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")
        self.assertEqual(r["exit_class"], 0)


# ---------------------------------------------------------------------------
# AC#6 — append-only in run (§5): free-slot append accepts/grows/journals;
# already-present no-op accept with zero ledger growth; uncertified refuse
# with warning; is_in_enum self-contained membership query.
# ---------------------------------------------------------------------------

class AppendAndMembershipTest(VocabTestCase):

    def test_append_into_free_slot_accepts_grows_and_journals(self):
        self.load_n(3)
        ledger_before = read_lines(self.ledger_path)
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value(VAL_4, DEF_CLEAN_4),
                               self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-appended")
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertIn(VAL_4, enum, "effective append: vocab_enum grows")
        ledger_after = read_lines(self.ledger_path)
        self.assertEqual(len(ledger_after), len(ledger_before) + 1,
                         "journal one new ledger line on append")
        new_entry = ledger_after[-1]
        self.assertEqual(set(new_entry.keys()),
                         ProvenanceLedgerTest.LEDGER_FIELDS)
        self.assertEqual(new_entry["enum_value"], VAL_4)

    def test_append_of_existing_value_is_noop_accept_zero_ledger_growth(self):
        self.load_n(3)
        ledger_before = read_lines(self.ledger_path)
        enum_before = vocab_enum(self.store, STUDENT_A)
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value(VAL_2, DEF_CLEAN_2),
                               self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-appended")
        flags = [v for v in r["state"].values() if isinstance(v, bool)]
        self.assertTrue(flags,
                        "state discloses already-present (%r)" % r["state"])
        self.assertEqual(vocab_enum(self.store, STUDENT_A), enum_before)
        self.assertEqual(read_lines(self.ledger_path), ledger_before,
                         "already-present appends grow NOTHING on disk")

    def test_append_uncertified_value_refuses_with_warning_record(self):
        self.load_n(3)
        before = self.snapshot()
        r = append_vocab_value(self.store, STUDENT_A,
                               make_value(VAL_NOFEAT, DEF_NO_FEATURE),
                               self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-not-certified")
        self.assertEqual(r["exit_class"], 1)
        self.assertNotIn(VAL_NOFEAT, vocab_enum(self.store, STUDENT_A))
        warned = [w for w in r["state"].get("warnings") or []
                  if w.get("enum_value") == VAL_NOFEAT]
        self.assertTrue(warned, "warning record rides refusal state")
        self.assertEqual(set(warned[0].keys()),
                         {"enum_value", "criterion_ref", "timestamp"})
        self.assert_no_growth(before)

    def test_is_in_enum_self_contained_membership_query(self):
        self.load_n(2)
        member = is_in_enum(self.store, STUDENT_A, VAL_1)
        self.assertIsInstance(member, dict)
        self.assertEqual(set(member.keys()),
                         {"code", "in_enum", "exit_class", "state"})
        self.assertEqual(member["code"], "tec.write.accepted")
        self.assertIs(member["in_enum"], True)
        self.assertEqual(member["exit_class"], 0)
        outsider = is_in_enum(self.store, STUDENT_A, "never-declared")
        self.assertEqual(set(outsider.keys()),
                         {"code", "in_enum", "exit_class", "state"})
        self.assertEqual(outsider["code"], "tec.write.out-of-enum",
                         "§5 self-contained reject observable on pure query")
        self.assertIs(outsider["in_enum"], False)
        self.assertEqual(outsider["exit_class"], 1)

    def test_is_in_enum_reads_stored_enum_not_ledger_history(self):
        # Post-purge revision drops a previously-ledgered value; stored-enum
        # alone decides: that value is out-of-enum despite its ledger row.
        self.load_n(2)                      # VAL_1, VAL_2 ledgers exist
        execute_purge(self.store, "course-end", True)
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-between",
                              [make_value(VAL_SEVENTH_ID, DEF_CLEAN_5)],
                              self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-revised")
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertEqual(enum, (VAL_SEVENTH_ID,),
                         "revision REPLACES the dead enum wholesale")
        ledger_vals = {e["enum_value"] for e in read_lines(self.ledger_path)}
        for dropped in (VAL_1, VAL_2):
            self.assertIn(dropped, ledger_vals,
                          "historical provenance kept on disk ...")
            m = is_in_enum(self.store, STUDENT_A, dropped)
            self.assertEqual(m["code"], "tec.write.out-of-enum",
                             "... while the query decides only from the "
                             "STORED active enum (§5)")
            self.assertIs(m["in_enum"], False)


# ---------------------------------------------------------------------------
# AC#7 — mid-run deletion banned; revision only between runs (§5); enum dies
# with the course purge (§6) while the LEDGER survives byte-unchanged.
# ---------------------------------------------------------------------------

class EvolutionLifecycleTest(VocabTestCase):

    def seed_active_run(self):
        r = self.load_n(2)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded")

    def test_reload_over_loaded_enum_refuses_append_only_no_growth(self):
        self.seed_active_run()
        before = self.snapshot()
        r = load_vocabulary(self.store, STUDENT_A, "rev-reload",
                            clean_values(3), self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-append-only")
        self.assertEqual(r["exit_class"], 1)
        self.assert_no_growth(before)   # now: +1 refused-invocation CJ entry

    def test_revision_during_active_run_refuses_append_only(self):
        self.seed_active_run()
        before = self.snapshot()
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-mid",
                              clean_values(1), self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-append-only")
        self.assert_no_growth(before)   # now: +1 refused-invocation CJ entry

    def test_revision_without_ever_loading_refuses_append_only(self):
        before = self.snapshot()
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-fresh",
                              clean_values(1), self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-append-only",
                         "revision revises; it does not create")
        self.assert_no_growth(before)

    def test_course_end_purge_kills_enum_while_ledger_survives(self):
        self.seed_active_run()
        ledger_bytes_before = read_bytes(self.ledger_path)
        self.assertTrue(ledger_bytes_before,
                        "positive control: ledger holds load-time lines")
        p = execute_purge(self.store, "course-end", True)
        self.assertEqual(p["exit_class"], 0)
        purges = [e for e in read_lines(
                      os.path.join(self.data_dir, "saj.jsonl"))
                  if e.get("kind") == "purge-event"]
        self.assertEqual(len(purges), 1,
                         "purge-event journaled — run-end machine signal")
        self.assertEqual(vocab_enum(self.store, STUDENT_A), (),
                         "the enum dies with the course purge (§6, lazy)")
        m = is_in_enum(self.store, STUDENT_A, VAL_1)
        self.assertEqual(m["code"], "tec.write.out-of-enum")
        self.assertIs(m["in_enum"], False)
        self.assertEqual(read_bytes(self.ledger_path),
                         ledger_bytes_before,
                         "LEDGER survives the purge byte-unchanged (§6)")

    def test_between_run_revision_requires_full_recertification(self):
        self.seed_active_run()          # VAL_1 + VAL_2 certified and ledged
        execute_purge(self.store, "course-end", True)
        # Fresh-cohort revision with a TIGHTENED lexicon: "shortcut" now
        # banned. The value passes §3 under the load glossary but must NOT
        # survive — retirement/load history confers no grandfathering (§5).
        new_glos = self.glossary()
        new_glos["banned_terms"] = list(_base_glossary()["banned_terms"]) \
            + ["shortcut"]
        dropped_value = make_value(VAL_SHORTCUT, DEF_SHORTCUT_PASS)
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-new-cohort",
                              [dropped_value], new_glos, True)
        self.assert_outcome_shape(r)
        self.assertIn(r["code"], ("tec.write.vocab-revised",
                                  "tec.write.vocab-enum-empty"))
        warned = {w.get("enum_value")
                  for w in r["state"].get("warnings") or []}
        self.assertIn(VAL_SHORTCUT, warned,
                      "the previously-certified value is re-gated and "
                      "dropped with a warning (no grandfathering)")
        enum_after = vocab_enum(self.store, STUDENT_A)
        self.assertNotIn(VAL_SHORTCUT, enum_after,
                         "revision replaced the dead enum without it")

    def test_between_run_revision_accepts_and_re_emits_provenance(self):
        self.seed_active_run()
        execute_purge(self.store, "course-end", True)
        ledger_before = read_lines(self.ledger_path)
        values = [make_value(VAL_3, DEF_CLEAN_3),
                  make_value(VAL_SEVENTH_ID, DEF_FILLER_SIX)]
        r = revise_vocab_enum(self.store, STUDENT_A, "rev-cohort-2",
                              values, self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-revised")
        self.assertEqual(vocab_enum(self.store, STUDENT_A),
                         (VAL_3, VAL_SEVENTH_ID))
        ledger_after = read_lines(self.ledger_path)
        self.assertEqual(len(ledger_after),
                         len(ledger_before) + len(values),
                         "one provenance entry per between-run accepted "
                         "value, appended to the surviving ledger")
        fresh_entries = ledger_after[len(ledger_before):]
        for entry in fresh_entries:
            self.assertEqual(set(entry.keys()),
                             ProvenanceLedgerTest.LEDGER_FIELDS)
            self.assertIsInstance(entry["revision_ref"], str)
            self.assertTrue(entry["revision_ref"],
                            "entry carries its revision reference")


# ---------------------------------------------------------------------------
# AC#8 — inertness (§4): structural audit of derivation-input identity keys.
# ---------------------------------------------------------------------------

class InertnessAuditTest(unittest.TestCase):

    def test_clean_derivation_inputs_report_inert_exit_zero(self):
        r = check_inertness({"derivation_inputs": DERIVATION_INPUTS})
        self.assertIsInstance(r, dict)
        self.assertEqual(set(r.keys()),
                         {"code", "accepted", "exit_class", "state"})
        self.assertIn(r["code"], VOCAB_CODES)
        self.assertEqual(r["code"], "tec.write.accepted")
        self.assertTrue(r["accepted"])
        self.assertEqual(r["exit_class"], 0)

    def test_category_key_injected_into_derivation_inputs_refuses(self):
        poisoned = DERIVATION_INPUTS + ["error_category_key"]
        r = check_inertness({"derivation_inputs": poisoned,
                             "error_category_key": "error_category"})
        self.assertIn(r["code"], VOCAB_CODES)
        self.assertEqual(r["code"], "tec.write.vocab-not-inert")
        self.assertFalse(r["accepted"])
        self.assertEqual(r["exit_class"], 1)

    def test_inertness_pure_repeated_calls_identical(self):
        cfg = {"derivation_inputs": DERIVATION_INPUTS}
        r1 = check_inertness(cfg)
        r2 = check_inertness(cfg)
        self.assertEqual(canon_json(r1), canon_json(r2),
                         "structural audit is a pure function (§4)")


# ---------------------------------------------------------------------------
# AC#9 — shape validity: glossary default-deny; malformed value records reject
# at value level; wholly non-list values refuse glossary-invalid.
# ---------------------------------------------------------------------------

class ShapeValidityTest(VocabTestCase):

    def test_valid_glossary_reports_clean(self):
        r = validate_glossary(self.glossary())
        self.assert_outcome_shape(r)
        self.assertIn(r["code"], ("tec.write.accepted", "tec.write."
                                  "vocab-loaded"))
        self.assertEqual(r["exit_class"], 0)

    def test_broken_glossary_fields_default_deny(self):
        for field in ("banned_terms", "structure_features",
                      "criterion_refs"):
            for bad in (None, "not-a-sequence", 42):
                with self.subTest(field=field, bad=repr(bad)):
                    glos = self.glossary()
                    if bad is None:
                        del glos[field]
                    else:
                        glos[field] = bad
                    r = validate_glossary(glos)
                    self.assert_outcome_shape(r)
                    self.assertEqual(r["code"],
                                     "tec.write.vocab-glossary-invalid")
                    self.assertEqual(r["exit_class"], 1)

    def test_malformed_value_records_reject_at_value_level(self):
        malformed = [
            {"definition": DEF_CLEAN_1,
             "producer_domain": DOMAIN_STRUCTURE},          # missing value
            {"value": VAL_MAL_1,
             "producer_domain": DOMAIN_STRUCTURE},          # missing def
            make_value(VAL_MAL_2, DEF_CLEAN_2, "mixed"),      # bad domain
        ]
        good = make_value(VAL_1, DEF_CLEAN_1)
        r = load_vocabulary(self.store, STUDENT_A, "rev-mal",
                            [good] + malformed, self.glossary(), True)
        self.assert_outcome_shape(r)
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertEqual(enum, (VAL_1,),
                         "only well-formed values load; others warn per-value")
        warned = {w.get("enum_value")
                  for w in r["state"].get("warnings") or []}
        self.assertTrue(warned, "malformed values produce warnings")

    def test_wholly_non_list_values_refuse_glossary_invalid(self):
        r = load_vocabulary(self.store, STUDENT_A, "rev-nolist",
                            "not-a-values-sequence", self.glossary(), True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-glossary-invalid")
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(vocab_enum(self.store, STUDENT_A), ())


# ---------------------------------------------------------------------------
# AC#10 — statelessness/determinism: ONLY vocab-owned files written; zero
# SAJ/CJ growth; identical inputs + clock sequence -> byte-identical ledger.
# ---------------------------------------------------------------------------

class DeterminismStatelessnessTest(VocabTestCase):

    VOCAB_FILES = {"vocab_ledger.jsonl", "vocab_enum.jsonl"}
    # Phase-6a disposition invariant: an accepted vocabulary act also creates
    # the CJ disposition artifact (one computation entry, pinned exactly in
    # test_exactly_one_disposition_per_vocabulary_act and the integrity
    # suite), so cj.jsonl joins the permitted-created set; nothing else may
    # appear. (Orchestrator fixture correction, adjudicated from the Code
    # Author's suspect report.)
    PERMITTED_CREATED = VOCAB_FILES | {"cj.jsonl"}

    def test_clean_load_adds_exactly_the_vocabulary_owned_files(self):
        baseline = set(dir_listing(self.data_dir))
        r = self.load_n(3)
        self.assert_outcome_shape(r)
        added = set(dir_listing(self.data_dir)) - baseline
        self.assertTrue(added <= self.PERMITTED_CREATED,
                        "module wrote foreign file(s): %s" % sorted(added))
        for name in self.VOCAB_FILES:
            self.assertIn(name, dir_listing(self.data_dir),
                          "vocabulary-owned artifact missing after load")

    def test_exactly_one_disposition_per_vocabulary_act(self):
        # Phase-6a mechanical pin replacement: the former zero-CJ-growth
        # pins become AC-V1/V2 exactly-one disposition pins — every accepted
        # vocabulary act grows cj.jsonl by exactly ONE computation entry and
        # every refusal by exactly ONE refused-invocation entry, while ALL
        # non-CJ journal-side artifacts stay byte-frozen. The test's OWN
        # execute_purge still brackets its own effect (retention rewrites
        # store.jsonl — Phase-4 frozen); its SAJ delta pin stands unchanged.
        journal_before = self.journal_snapshot()
        cj_count = len(self.cj_disposition())
        r = self.load_n(2)
        self.assert_outcome_shape(r)
        self.assert_disposition(r, cj_count)
        cj_count += 1
        r_app = append_vocab_value(self.store, STUDENT_A,
                                   make_value(VAL_3, DEF_CLEAN_3),
                                   self.glossary(), True)
        self.assert_outcome_shape(r_app)
        self.assert_disposition(r_app, cj_count)
        cj_count += 1
        after_loads = self.journal_snapshot()
        for name in ("saj.jsonl", "store.jsonl", "announcements.jsonl"):
            self.assertEqual(after_loads[name], journal_before[name],
                             "%s shows ZERO vocabulary-module write across "
                             "load+append" % name)
        # Vocabulary acts must not perturb the retention side either: a
        # course-end purge still executes cleanly and journals its own event.
        p = execute_purge(self.store, "course-end", True)
        self.assertEqual(p["exit_class"], 0)
        after_purge = self.journal_snapshot()
        r_rev = revise_vocab_enum(self.store, STUDENT_A, "rev-det",
                                  clean_values(1), self.glossary(), True)
        self.assert_outcome_shape(r_rev)
        self.assert_disposition(r_rev, cj_count)
        cj_count += 1
        after = self.journal_snapshot()
        for name in ("store.jsonl", "announcements.jsonl"):
            self.assertEqual(after[name], after_purge[name],
                             "%s shows ZERO vocabulary-module write across "
                             "revise" % name)
        self.assertEqual(len(self.cj_disposition()), cj_count,
                         "each of the three acts added EXACTLY ONE CJ "
                         "disposition entry")
        sajd = [json.loads(ln) for ln in (after["saj.jsonl"] or b"")
                .decode("utf-8").splitlines() if ln.strip()]
        base_sajd = [json.loads(ln) for ln in (journal_before["saj.jsonl"]
                     or b"").decode("utf-8").splitlines() if ln.strip()]
        vocab_like = [e for e in sajd if str(e.get("reason_code", ""))
                      .startswith(("tec.write.vocab",))]
        self.assertEqual(vocab_like, [],
                         "no vocabulary-flavored SAJ entry appears this "
                         "phase (SAJ integration rides with Phase 6)")
        self.assertEqual(len(sajd) - len(base_sajd), 1,
                         "only the retention purge-event was journaled")

    def test_same_inputs_and_clock_sequence_yield_identical_ledger_bytes(self):
        d1 = tempfile.mkdtemp(prefix="tec-vocab-det-a-")
        d2 = tempfile.mkdtemp(prefix="tec-vocab-det-b-")
        self.addCleanup(shutil.rmtree, d1, True)
        self.addCleanup(shutil.rmtree, d2, True)
        store1 = fresh_store(d1)
        store2 = fresh_store(d2)
        load_vocabulary(store1, STUDENT_A, "rev-same", clean_values(3),
                        _base_glossary(), True)
        load_vocabulary(store2, STUDENT_A, "rev-same", clean_values(3),
                        _base_glossary(), True)
        b1 = read_bytes(os.path.join(d1, "vocab_ledger.jsonl"))
        b2 = read_bytes(os.path.join(d2, "vocab_ledger.jsonl"))
        self.assertIsNotNone(b1)
        self.assertEqual(b1, b2,
                         "same inputs + same clock -> byte-identical ledger")


# ---------------------------------------------------------------------------
# AC#12 — zero-literals source scan: stripped source contains no float literal;
# integer digits confined to {0,1,2} with digit 6 only on "_ENUM_CAP = 6";
# no eval/exec/compile/hashlib; no lexicon/feature string literal.
# ---------------------------------------------------------------------------

class ZeroLiteralsSourceScanTest(unittest.TestCase):

    MODULE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "technician", "vocabulary.py")

    def strip_noise(self, src):
        """Remove comments/docstrings/string literals via AST; fallback regex."""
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
                    code_part = line.split("#", 1)[0]
                    kept.append(code_part + "\n")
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
                        "technician/vocabulary.py must exist at " +
                        self.MODULE_PATH)
        with open(self.MODULE_PATH, encoding="utf-8") as fh:
            return fh.read()

    def test_no_float_literals_in_stripped_source(self):
        stripped = self.strip_noise(self.module_source())
        found = re.findall(r"(?<![\w.])(\d+\.\d+|[0-9]+[eE][-+]?\d+|"
                           r"[0-9]+\.[0-9]*)", stripped)
        self.assertEqual(found, [],
                         "zero float literals permitted in gate source: %s"
                         % sorted(found))

    def test_integer_digits_confined_to_permitted_set(self):
        src = self.module_source()
        stripped = self.strip_noise(src)
        cap_lines = [ln for ln in stripped.splitlines()
                     if re.search(r"_ENUM_CAP\s*=\s*6(?![\w.])", ln)]
        self.assertLessEqual(len(cap_lines), 1,
                             "the '_ENUM_CAP = 6' assignment appears ≤ once")
        remainder = "\n".join(ln for ln in stripped.splitlines()
                              if not re.search(
                                  r"_ENUM_CAP\s*=\s*6(?![\w.])", ln))
        allowed = {"0", "1", "2"}
        leaked = set()
        for m in re.finditer(r"(?<![\w.\"'])(\d+)(?![\w.\"'])", remainder):
            tok = m.group(1)
            if tok not in allowed:
                leaked.add(tok)
        self.assertEqual(leaked, set(),
                         "digits outside {0,1,2} forbidden except cap const: "
                         "%s" % sorted(leaked))

    def test_no_eval_exec_compile_hashlib_in_source(self):
        src = self.module_source()
        for needle in ("eval(", "exec(", "compile(", "hashlib"):
            self.assertNotIn(needle, src,
                             "%r must never appear in vocabulary.py" % needle)

    def test_no_lexicon_or_feature_string_literal_in_module(self):
        src = self.module_source()
        glossary = _base_glossary()
        needles = list(glossary["banned_terms"])
        needles += list(glossary["structure_features"])
        needles += [BANNED_CYR_TERM]
        literals = set()
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Constant) \
                    and isinstance(node.value, str):
                literals.add(node.value)
        blob = "\n".join(literals)
        for needle in needles:
            self.assertNotIn(needle, blob,
                             "term/feature %r compiled into module source"
                             % needle)


# ---------------------------------------------------------------------------
# AC#13 — banned-term match is structural: case-insensitive whole-token,
# underscore/hyphen/space separators, substring non-match, locale-agnostic.
# ---------------------------------------------------------------------------

class TokenMatchSemanticsTest(VocabTestCase):

    def test_substring_occurrence_does_not_match(self):
        glos = self.glossary()
        glos["banned_terms"] = ["class"]
        values = [make_value(VAL_SUBSTR_OK, "classify the items by their "
                                            "ordering and formatting")]
        r = load_vocabulary(self.store, STUDENT_A, "rev-substr", values,
                            glos, True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-loaded",
                         "'class' inside 'classify' stays clean (token only)")
        self.assertIn(VAL_SUBSTR_OK, vocab_enum(self.store, STUDENT_A))

    def test_case_insensitive_whole_token_matches(self):
        glos = self.glossary()
        glos["banned_terms"] = ["LAZY"]
        values = [make_value(VAL_CASEHIT, "the Lazy pattern skips the "
                                          "declared ordering entirely")]
        r = load_vocabulary(self.store, STUDENT_A, "rev-case", values,
                            glos, True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-enum-empty",
                         "match is case-insensitive on whole tokens")

    def test_separator_boundaries_underscore_hyphen_space(self):
        cases = [
            ("space", "student motivation collapses near token position",
             "motivational reading of the token position"),
            # Orchestrator fixture correction: the HIT definitions must carry
            # the banned term itself ("motivation") as a whole token at the
            # separator boundary — "half-motivated" is a DIFFERENT token and
            # would not hit the ban under the AC#13 rule this test pins.
            ("hyphen", "shows motivation-hyphen drift at token position",
             "shows motivated-hyphen drift at token position"),
            ("underscore", "shows motivation_underscore drift at token position",
             "shows motivated_underscore drift at token position"),
        ]
        for i, (sep, hit_def, ok_def) in enumerate(cases):
            with self.subTest(separator=sep):
                glos = self.glossary()
                glos["banned_terms"] = ["motivation"]
                values = [make_value("sep-hit-%d" % i, hit_def),
                          make_value("sep-ok-%d" % i, ok_def)]
                tmp = tempfile.mkdtemp(prefix="tec-vocab-sep-")
                self.addCleanup(shutil.rmtree, tmp, True)
                store = fresh_store(tmp)
                r = load_vocabulary(store, STUDENT_A, "rev-sep", values,
                                    glos, True)
                self.assert_outcome_shape(r)
                enum = vocab_enum(store, STUDENT_A)
                self.assertIn("sep-ok-%d" % i, enum,
                              "compound (%s) is different token: %r"
                              % (sep, r["state"]))
                self.assertNotIn("sep-hit-%d" % i, enum,
                                 "whole-token match with %s separator" % sep)

    def test_cyrillic_banned_term_matches_cyrillic_definition(self):
        # Content-agnosticism proof: identical matcher on Cyrillic tokens.
        glos = self.glossary()
        glos["banned_terms"] = [BANNED_CYR_TERM]
        # Orchestrator correction: criterion (a) is checked against the
        # caller-supplied feature list — inject Cyrillic feature tokens so
        # the clean Cyrillic definition can reference a structure feature.
        glos["structure_features"] = list(CYR_FEATURE_TOKENS)
        values = [make_value(VAL_CYR_DEFECT, DEF_CYR_BANNED),
                  make_value(VAL_CYR_CLEAN, DEF_CYR_CLEAN)]
        r = load_vocabulary(self.store, STUDENT_A, "rev-cyr", values,
                            glos, True)
        self.assert_outcome_shape(r)
        enum = vocab_enum(self.store, STUDENT_A)
        self.assertIn(VAL_CYR_CLEAN, enum,
                      "clean Cyrillic loads (locale-agnostic token match)")
        self.assertNotIn(VAL_CYR_DEFECT, enum,
                         "Cyrillic banned term hits its definition")

    def test_structure_feature_reference_same_posture(self):
        # Feature-reference mirrors token posture: hyphen-compound occurrence
        # ("numeric-signage") is NOT a reference; plain whole-token IS.
        values = [make_value(VAL_FEAT_NEG, "reviews the numeric-signage "
                                           "of each answer row"),
                  make_value(VAL_FEAT_POS, "reviews the numeric sign of "
                                           "each answer row")]
        glos = self.glossary()
        glos["structure_features"] = ["numeric-sign"]
        r = load_vocabulary(self.store, STUDENT_A, "rev-feat", values,
                            glos, True)
        self.assert_outcome_shape(r)
        self.assertEqual(r["code"], "tec.write.vocab-enum-empty",
                         "compound form fails feature-ref check; neither passes")


if __name__ == "__main__":
    unittest.main()
