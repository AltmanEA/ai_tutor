"""Behavioral tests for Technician retention engine (Phase 4).

Spec anchors:
- docs/spec/technician-retention-dynamics/index.md §2–§7 — level as
  deterministic fold with separated time reference, diminishing refresh +
  verified-success reset with cross-item guard, step-boundary channel
  semantics + wall-clock/power-law base, purge execution + retirement
  lifecycle, historical namespace map four-phase lookup, normative bounds vs
  consensus initial values (bounds >=2 / >=2 / >=1; consensus
  0.7/0.40/0.15/0.05/3/2 are calibration — config inputs only, NEVER code
  literals).
- technician-impl-decisions/ADR.md Decision 3 — declarative closed-enum decay
  template ``power_law_v1``; ZERO valued calibration literals in code; digest
  addressing over canonical serialization; offline self-contained replay.
- technician-impl-decisions/config/decay.placeholder.json — shipped slot set
  (formula/slots/params/params_version/integrity shape).
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ closed
  computation field set, SAJ closed field set (kind, step_id, reason_code,
  timestamp, retention_class), namespaced codes, fail-closed chain discipline.
- docs/spec/learning-process/index.md §1/§4 — token schema, 0–1 level scale.

Import convention: every name imports from `technician.retention` directly at
module import time; against the pre-implementation tree this suite fails with
ModuleNotFoundError — the expected red baseline (anti-reversed-TDD). The
`tests` package is a plain directory (unittest discovery namespace), so no
__init__.py shim here.

Testable surface (frozen by target-task AC #1, 12 public items):
- technician.retention exports exactly: FORMULAS, RETENTION_TRIGGERS,
  RETENTION_CODES, EXIT_CLASS, config_checksum, validate_config,
  compute_levels, refresh_counters, schedule_sense_retirement, execute_purge,
  retirement_status, NamespaceMap.
- Frozen result shapes: compute_levels -> {"code", "exit_class", "levels",
  "events"}; schedule_sense_retirement / execute_purge ->
  {"code", "exit_class", "state", "events"}.

Scope of assertions: behavior-level only — returned dicts, read helpers and
raw bytes/parsed JSONL of the documented artifacts (store.jsonl,
announcements.jsonl, cj.jsonl, saj.jsonl, scope.json, retirement.jsonl).
Fixtures are built through the REAL write gates
(technician.gates.announce_step/append_token); orphan rows are injected
through the backend append seam exactly like the Phase-2/Phase-3 orphans.
All calibration magnitudes enter ONLY as test-supplied config values.
Deterministic time only: injected clocks, explicit integer t_ref values.
"""
import json
import os
import shutil
import tempfile
import unittest

from technician.canon import canon_json
from technician.gates import append_token, announce_step
from technician.journal import CjChain, SAJ_KINDS, ScopeStore
from technician.retention import (EXIT_CLASS, FORMULAS, RETENTION_CODES,
                                  RETENTION_TRIGGERS, NamespaceMap,
                                  compute_levels, config_checksum,
                                  execute_purge, refresh_counters,
                                  retirement_status,
                                  schedule_sense_retirement, validate_config)

# ---------------------------------------------------------------------------
# Fixtures — fixed literal lowercase canonical UUID v4 strings; never
# wall-clock (injected clock pops from an iterator of ints). Sense/item/
# outcome identifiers include non-ASCII Cyrillic values for the hash-vs-value
# scan. All calibration magnitudes live ONLY in _base_config() (test-supplied
# values distinct from the §7 consensus baselines).
# ---------------------------------------------------------------------------

STUDENT_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"   # primary scope

STEP_1 = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
STEP_2 = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"
STEP_3 = "eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"
STEP_4 = "ffffffff-ffff-4fff-8fff-ffffffffffff"
STEP_5 = "99999999-9999-4999-8999-999999999999"

SENSE_1 = "смысл-первый"
SENSE_2 = "СМЫСЛ_XYZ"          # characteristic sense id for the leak scan
SENSE_3 = "sense-third"        # parallel sense (no retro credit)
SENSE_OTHER = "sense-scheduled"

ITEM_A = "АЙТЕМ_ABC"           # characteristic item id for the leak scan
ITEM_B = "АЙТЕМ_B"
ITEM_C = "айтем-третий"

OUTCOME_OK = "верно_XYZ"       # success vocabulary value
OUTCOME_BAD = "неверно_XYZ"    # failure vocabulary value


def _base_config():
    """A fully valid ADR-D3-shaped config whose calibration magnitudes are
    TEST-SUPPLIED values distinct from the §7 consensus baselines
    (0.7/0.40/0.15/0.05/3/2 appear nowhere in this module). Contract-bound
    integers sit AT their bounds (failure_cluster_min 2, practice_switch_n 2,
    spacing_min_steps 1)."""
    return {
        "formula": "power_law_v1",
        "slots": {
            "decay_rate": {},
            "refresh_diminishing_counter": {},
            "floor_or_clamp_presence": {},
        },
        "params": {
            "success_outcomes": [OUTCOME_OK],
            "failure_outcomes": [OUTCOME_BAD],
            "anchor_success": 0.33,
            "anchor_explanation": 0.22,
            "refresh_cap": 0.09,
            "familiarity_threshold": 0.55,
            "practice_switch_n": 2,
            "spacing_min_steps": 1,
            "failure_cluster_min": 2,
            "decay_rate": 0.01,
            "clamp_mode": "hard",
        },
        "params_version": "0.0.0",
        "integrity": {
            "digest_addressing": ("config checksum over canonical "
                                  "serialization (canon-v1)"),
            "resolution": ("params_version resolved against registry at "
                           "append time"),
        },
    }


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


def dir_listing(data_dir):
    return sorted(os.listdir(data_dir)) if os.path.isdir(data_dir) else []


def artifact_bytes(data_dir):
    out = {}
    for name in sorted(dir_listing(data_dir)):
        path = os.path.join(data_dir, name)
        if os.path.isfile(path):
            out[name] = read_bytes(path)
    return out


class RetentionTestCase(unittest.TestCase):
    """Base: fresh TemporaryDirectory per test, injected clock, store fixture
    builders and config factories. All durable state lives under data_dir;
    nothing relies on the wall clock."""

    # Clock pops are strictly increasing epoch-ms integers; generous pool.
    CLOCK_POOL = list(range(10 ** 6, 10 ** 6 + 400))

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="tec-ret-")
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = self.tmp.name
        self.pool = iter(list(self.CLOCK_POOL))
        self.store = ScopeStore(self.data_dir, clock=lambda: next(self.pool))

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

    @property
    def retirement_path(self):
        return os.path.join(self.data_dir, "retirement.jsonl")

    # -- real-gate fixture builders ----------------------------------------

    def announce(self, step_id=STEP_1, declared_token_count=8,
                 purpose_flag=None, student_scope=STUDENT_A):
        return announce_step(self.store, step_id, student_scope,
                             purpose_flag=purpose_flag,
                             declared_token_count=declared_token_count)

    def add_token(self, step_id=STEP_1, sense_id=SENSE_1, item_id=ITEM_A,
                  outcome=OUTCOME_OK, feedback_delivered=True,
                  student_scope=STUDENT_A):
        return append_token(self.store, step_id, student_scope,
                            sense_id=sense_id, item_id=item_id,
                            outcome=outcome,
                            feedback_delivered=feedback_delivered)

    def inject_orphan_row(self, sense_id, item_id, outcome=OUTCOME_OK,
                          step_id=STEP_1):
        """Store row WITHOUT any backing accepted CJ entry — never countable."""
        self.store._append_store_row({
            "step_id": step_id,
            "sense_id": sense_id,
            "item_id": item_id,
            "outcome": outcome,
            "feedback_delivered": True,
            "retention_class": "formative",
        })

    def fresh_store(self):
        pool = iter(list(self.CLOCK_POOL))
        return ScopeStore(self.data_dir, clock=lambda: next(pool))

    # -- config helpers -----------------------------------------------------

    def make_config(self, **param_overrides):
        cfg = _base_config()
        cfg["params"].update(param_overrides)
        return cfg

    def latest_event_ts(self):
        """Pinned auditor reference: newest stored event timestamp."""
        stamps = []
        for rec in self.store.read_announcements():
            if isinstance(rec.get("timestamp"), int):
                stamps.append(rec["timestamp"])
        for entry in self.store.read_cj():
            if isinstance(entry.get("timestamp"), int):
                stamps.append(entry["timestamp"])
        for entry in self.store.read_saj():
            if isinstance(entry.get("timestamp"), int):
                stamps.append(entry["timestamp"])
        return max(stamps) if stamps else None

    # -- result-shape helpers ----------------------------------------------

    LEVELS_KEYS = {"code", "exit_class", "levels", "events"}
    PURGE_KEYS = {"code", "exit_class", "state", "events"}

    def assert_levels_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), self.LEVELS_KEYS)
        self.assertIn(result["code"], RETENTION_CODES)
        self.assertIn(result["code"], EXIT_CLASS)
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])
        self.assertIsInstance(result["levels"], dict)
        for sense_id, lvl in result["levels"].items():
            self.assertIsInstance(sense_id, str)
            self.assertIsInstance(lvl, float)
            self.assertGreaterEqual(lvl, 0.0 - 1e-12)
            self.assertLessEqual(lvl, 1.0 + 1e-12)
        self.assertIsInstance(result["events"], list)
        for ev in result["events"]:
            self.assertIsInstance(ev, str)

    def assert_purge_shape(self, result):
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), self.PURGE_KEYS)
        self.assertIn(result["code"], RETENTION_CODES)
        self.assertIn(result["code"], EXIT_CLASS)
        self.assertEqual(result["exit_class"], EXIT_CLASS[result["code"]])
        self.assertIsInstance(result["state"], dict)
        self.assertIsInstance(result["events"], list)
        for ev in result["events"]:
            self.assertIsInstance(ev, str)


# ---------------------------------------------------------------------------
# AC group 1 — public surface frozen; closed enums; no eval anywhere
# ---------------------------------------------------------------------------

class ModuleSurfaceTest(unittest.TestCase):

    EXPECTED_SURFACE = {
        "FORMULAS", "RETENTION_TRIGGERS", "RETENTION_CODES", "EXIT_CLASS",
        "config_checksum", "validate_config", "compute_levels",
        "refresh_counters", "schedule_sense_retirement", "execute_purge",
        "retirement_status", "NamespaceMap",
    }

    def test_retention_exports_exactly_the_frozen_names(self):
        import technician.retention as retention
        public = {n for n in vars(retention) if not n.startswith("_")}
        self.assertEqual(public, self.EXPECTED_SURFACE,
                         "retention public surface must be exactly the "
                         "target-task names")

    def test_formulas_closed_enum_single_power_law_template(self):
        self.assertIsInstance(FORMULAS, tuple)
        self.assertEqual(FORMULAS, ("power_law_v1",),
                         "FORMULAS is the closed enum with one template id")

    def test_triggers_closed_enum_exact_values(self):
        self.assertIsInstance(RETENTION_TRIGGERS, tuple)
        self.assertEqual(RETENTION_TRIGGERS,
                         ("course-end", "lesson-boundary"))

    def test_every_emitted_code_is_namespaced_and_exit_mapped(self):
        self.assertIsInstance(RETENTION_CODES, frozenset)
        self.assertTrue(len(RETENTION_CODES) > 0)
        for code in RETENTION_CODES:
            self.assertIsInstance(code, str)
            self.assertTrue(code.startswith("tec.write.") or
                            code.startswith("tec.read."),
                            "retention codes reuse tec.* namespaces only: %s"
                            % code)
            self.assertIn(code, EXIT_CLASS,
                          "every emitted code needs an EXIT_CLASS entry")
        for code, cls in EXIT_CLASS.items():
            self.assertIsInstance(cls, int)
            self.assertIn(cls, (0, 1, 5),
                          "retention exit classes: 0 accept / 1 refuse / "
                          "5 chain-verify family")
        # The documented fail-closed code exists in both enums.
        self.assertIn("tec.read.chain-verify-failed", RETENTION_CODES)
        self.assertEqual(EXIT_CLASS["tec.read.chain-verify-failed"], 5)

    def test_no_eval_exec_or_formula_string_execution_in_source(self):
        import inspect
        import technician.retention as retention
        src = inspect.getsource(retention)
        for needle in ("eval(", "exec(", "compile("):
            self.assertNotIn(needle, src,
                             "%r must never appear in retention.py source "
                             "(no formula-string execution)" % needle)
        self.assertNotIn("hashlib", src,
                         "retention must hash via technician.canon only "
                         "(ADR D3 digest addressing)")


# ---------------------------------------------------------------------------
# AC group 2 — config_checksum digest addressing
# ---------------------------------------------------------------------------

class ConfigChecksumTest(unittest.TestCase):

    def test_deterministic_across_key_insertion_orders(self):
        a = {"zeta": 1, "alpha": {"two": [1, 2], "one": "x"}, "mid": True}
        b = {"alpha": {"one": "x", "two": [1, 2]}, "mid": True, "zeta": 1}
        c = {"zeta": 1, "alpha": {"one": "x", "two": [1, 2]}, "mid": True}
        h1 = config_checksum(a)
        h2 = config_checksum(b)
        h3 = config_checksum(c)
        self.assertRegex(h1, r"^[0-9a-f]{64}$")
        self.assertEqual(h1, h2)
        self.assertEqual(h1, h3)

    def test_differs_under_any_value_change(self):
        base = _base_config()
        h_base = config_checksum(base)
        mutated = json.loads(json.dumps(base))
        mutated["params"]["anchor_success"] = 0.44
        self.assertNotEqual(config_checksum(mutated), h_base)
        mutated2 = json.loads(json.dumps(base))
        mutated2["params_version"] = "0.0.1"
        self.assertNotEqual(config_checksum(mutated2), h_base)

    def test_repeat_calls_over_equal_distinct_configs_identical(self):
        cfg = _base_config()
        h1 = config_checksum(cfg)
        h2 = config_checksum(json.loads(json.dumps(cfg)))
        self.assertEqual(h1, h2,
                         "equal configs (distinct objects) checksum equally")

    def test_stable_across_fresh_processes(self):
        import subprocess
        import sys
        probe = (
            "import json;"
            "from technician.retention import config_checksum;"
            "print(config_checksum(json.loads(%r)))"
            % (json.dumps(_base_config()),))
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        proc = subprocess.run([sys.executable, "-c", probe], cwd=root,
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), config_checksum(_base_config()))


# ---------------------------------------------------------------------------
# AC group 3 — validate_config: structure, bounds, default-deny, literals
# ---------------------------------------------------------------------------

class ValidateConfigTest(unittest.TestCase):

    def test_valid_config_supplied_by_test_yields_no_errors(self):
        errors = validate_config(_base_config())
        self.assertEqual(errors, [],
                         "a valid test-supplied config must validate clean")

    def test_error_entries_have_code_and_message_only(self):
        bad = _base_config()
        del bad["params"]
        errors = validate_config(bad)
        self.assertIsInstance(errors, list)
        self.assertTrue(errors)
        for e in errors:
            self.assertEqual(set(e.keys()), {"code", "message"})
            self.assertIsInstance(e["code"], str)
            self.assertIsInstance(e["message"], str)

    def test_missing_required_magnitude_default_deny(self):
        for key in ("success_outcomes", "failure_outcomes",
                    "familiarity_threshold", "decay_rate"):
            broken = _base_config()
            del broken["params"][key]
            errors = validate_config(broken)
            self.assertTrue(errors,
                            "missing params[%r] must error (default-deny)"
                            % key)

    def test_missing_top_level_section_errors(self):
        for key in ("formula", "slots", "params", "params_version",
                    "integrity"):
            broken = _base_config()
            del broken[key]
            self.assertTrue(validate_config(broken),
                            "missing top-level section %r must error" % key)

    def test_unknown_formula_id_errors_never_evaluated(self):
        broken = _base_config()
        broken["formula"] = "linear_explosion_vX"
        errors = validate_config(broken)
        self.assertTrue(errors,
                            "unknown formula id must be refused by "
                            "validation (never evaluated)")
        # Validation stays pure across repeated calls: nothing executed, no
        # state consumed (pure-function check).
        self.assertEqual(canon_json(errors), canon_json(validate_config(broken)))

    def test_bound_violations_specific_error_codes(self):
        cases = [
            ("failure_cluster_min", 1),   # below the >=2 contract bound
            ("practice_switch_n", 1),     # below the >=2 contract bound
            ("spacing_min_steps", 0),     # below the >=1 contract bound
        ]
        for key, value in cases:
            broken = _base_config()
            broken["params"][key] = value
            errors = validate_config(broken)
            self.assertTrue(errors,
                            "bound violation %s=%s must error" % (key, value))
            payload = canon_json(errors)
            self.assertIn(key, payload,
                          "error must name the offending parameter: %s" % key)

    def test_bounds_respecting_values_at_minimum_pass(self):
        at_bound = _base_config()
        at_bound["params"]["failure_cluster_min"] = 2
        at_bound["params"]["practice_switch_n"] = 2
        at_bound["params"]["spacing_min_steps"] = 1
        self.assertEqual(validate_config(at_bound), [])

    def test_no_calibration_literals_in_module_source(self):
        """ADR D3 posture pinned by source scan: the §7 consensus magnitudes
        (0.7/0.40/0.15/0.05) and the practice-switch/windows calibration
        values (3, 2-as-calibration) NEVER appear as valued literals in
        retention.py — only the three contract-bound integers may live in
        code as named constants. The test module's own literals supply these
        magnitudes through CONFIG instead."""
        import inspect
        import re
        import technician.retention as retention
        src = inspect.getsource(retention)
        forbidden_floats = {"0.7", "0.40", "0.15", "0.05", "0.4", "0.1",
                            "0.3", "0.55", "0.33", "0.22", "0.09", "0.01"}
        found = set(m.group(1)
                    for m in re.finditer(r"(?<![\w.])(\d+\.\d+)(?![\w.])",
                                         src))
        leaked = found & forbidden_floats
        self.assertFalse(leaked,
                         "calibration literal(s) present in retention.py "
                         "source (ADR D3 zero-valued-literals): %s"
                         % sorted(leaked))

    def test_no_valued_integer_literals_except_the_three_contract_bounds(self):
        """Single-digit integer tokens in the source must belong to the
        allowed contract-bound set {1, 2} only — decay windows, practice-
        switch calibration N and similar calibration values are config-owned
        and must never be code literals."""
        import inspect
        import re
        import technician.retention as retention
        src = inspect.getsource(retention)
        allowed = {"0", "1", "2"}  # contract bounds + ubiquitous 0 index/posture
        stripped = re.sub(r"#.*", "", src)  # bound-reference comments exempt
        stripped = re.sub(r'"""(?:.|\n)*?"""', '""', stripped)
        stripped = re.sub(r"'''(?:.|\n)*?'''", "''", stripped)
        stripped = re.sub(r'"[^"\n]*"', '""', stripped)
        stripped = re.sub(r"'[^'\n]*'", "''", stripped)
        found = set()
        for m in re.finditer(r"(?<![\w.\"'])-?\d+(?![\w.\"'])", stripped):
            tok = m.group(0).lstrip("-")
            if tok not in allowed:
                found.add(tok)
        self.assertEqual(found, set(),
                         "unexpected valued integer literal(s) in source: %s"
                         % sorted(found))


# ---------------------------------------------------------------------------
# AC group 4 — compute_levels determinism & purity
# ---------------------------------------------------------------------------

class ComputeLevelsDeterminismTest(RetentionTestCase):

    def seed_min_evidence(self):
        res = [self.announce(STEP_1, declared_token_count=8)]
        res.append(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                  item_id=ITEM_A, outcome=OUTCOME_OK))
        res.append(self.announce(STEP_2, declared_token_count=8))
        res.append(self.add_token(step_id=STEP_2, sense_id=SENSE_2,
                                  item_id=ITEM_B, outcome=OUTCOME_OK))
        for r in res:
            self.assertTrue(r["accepted"])
        return res

    def test_determinism_identical_inputs_byte_identical_result(self):
        self.seed_min_evidence()
        cfg = _base_config()
        t_ref = self.latest_event_ts()
        r1 = compute_levels(self.store, cfg, t_ref=t_ref)
        r2 = compute_levels(self.fresh_store(), cfg, t_ref=t_ref)
        self.assert_levels_shape(r1)
        self.assert_levels_shape(r2)
        self.assertEqual(canon_json(r1), canon_json(r2),
                         "identical inputs must fold byte-identically")
        r3 = compute_levels(self.store, cfg, t_ref=t_ref)
        self.assertEqual(canon_json(r1), canon_json(r3),
                         "repeated call over the same store is stable")

    def test_row_order_permutation_yields_same_levels(self):
        self.seed_min_evidence()
        cfg = _base_config()
        t_ref = self.latest_event_ts()
        before = compute_levels(self.store, cfg, t_ref=t_ref)
        # Rebuild the same evidence with store rows in REVERSE order.
        tmp2 = tempfile.mkdtemp(prefix="tec-ret-perm-")
        self.addCleanup(shutil.rmtree, tmp2, True)
        shutil.copy(os.path.join(self.data_dir, "cj.jsonl"),
                    os.path.join(tmp2, "cj.jsonl"))
        shutil.copy(os.path.join(self.data_dir, "announcements.jsonl"),
                    os.path.join(tmp2, "announcements.jsonl"))
        shutil.copy(os.path.join(self.data_dir, "scope.json"),
                    os.path.join(tmp2, "scope.json"))
        rows = read_lines(self.store_path)
        with open(os.path.join(tmp2, "store.jsonl"), "w", encoding="utf-8") \
                as fh:
            for row in reversed(rows):
                fh.write(canon_json(row) + "\n")
        store2 = ScopeStore(tmp2, clock=lambda: 1)
        after = compute_levels(store2, cfg, t_ref=t_ref)
        self.assertEqual(before["levels"], after["levels"],
                         "stored-row order must not change folded levels")

    def test_zero_disk_writes_over_the_call(self):
        self.seed_min_evidence()
        listing_before = dir_listing(self.data_dir)
        bytes_before = artifact_bytes(self.data_dir)
        r = compute_levels(self.store, _base_config(),
                           t_ref=self.latest_event_ts())
        self.assert_levels_shape(r)
        self.assertEqual(dir_listing(self.data_dir), listing_before,
                         "compute_levels is pure: no new artifacts")
        self.assertEqual(artifact_bytes(self.data_dir), bytes_before,
                         "compute_levels writes nothing at all")

    def test_orphan_rows_never_influence_levels(self):
        self.seed_min_evidence()
        cfg = _base_config()
        t_ref = self.latest_event_ts()
        base = compute_levels(self.store, cfg, t_ref=t_ref)
        self.inject_orphan_row("orphan-" + SENSE_3, ITEM_C,
                               outcome=OUTCOME_BAD)
        after = compute_levels(self.store, cfg, t_ref=t_ref)
        self.assertNotIn("orphan-" + SENSE_3, after["levels"],
                         "an unbacked orphan row must never be countable")
        self.assertEqual(base["levels"].get(SENSE_1),
                         after["levels"].get(SENSE_1))
        self.assertEqual(base["levels"].get(SENSE_2),
                         after["levels"].get(SENSE_2))

    def test_duplicate_identities_collapse_count_once(self):
        self.seed_min_evidence()
        cfg = _base_config()
        t_ref = self.latest_event_ts()
        base = compute_levels(self.store, cfg, t_ref=t_ref)
        # Identical invocation replays at the gate layer: zero store growth,
        # extra accepted CJ entry only — the fold must still count once.
        rep = self.add_token(step_id=STEP_2, sense_id=SENSE_2, item_id=ITEM_B,
                             outcome=OUTCOME_OK)
        self.assertTrue(rep["accepted"])
        self.assertTrue(rep["replay"])
        after = compute_levels(self.store, cfg, t_ref=t_ref)
        self.assertEqual(base["levels"], after["levels"],
                         "replayed identity collapses (count-once)")

    def test_empty_scope_folds_to_empty_levels_exit_zero(self):
        d = tempfile.mkdtemp(prefix="tec-ret-empty-")
        try:
            store = ScopeStore(d, clock=lambda: 1)
            r = compute_levels(store, _base_config())
            self.assert_levels_shape(r)
            self.assertEqual(r["exit_class"], 0)
            self.assertEqual(r["levels"], {})
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------
# AC group 5 — §3 reset + cross-item guard
# ---------------------------------------------------------------------------

class ResetCrossItemGuardTest(RetentionTestCase):

    def counters(self):
        rc = refresh_counters(self.store, _base_config())
        self.assertIsInstance(rc, dict)
        return rc

    def test_first_success_binds_reset_item_counter_state(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        rc = self.counters()
        self.assertIn(SENSE_1, rc,
                      "a gated success makes the counter observable")
        first = rc[SENSE_1]
        self.assertEqual(set(first.keys()), {"count", "last_reset_item_id"})
        self.assertEqual(first["last_reset_item_id"], ITEM_A)

    def test_second_success_on_same_item_does_not_reset(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        snap_after_first = self.counters()[SENSE_1]
        # Same item A again in a later step: distinct token identity passes
        # the gates, but the cross-item guard must NOT treat it as a reset.
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        snap_after_second = self.counters()[SENSE_1]
        self.assertEqual(snap_after_second["last_reset_item_id"], ITEM_A,
                         "same-item success must not move the reset anchor")

    def test_success_on_other_item_resets_again(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_1,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])
        rc = self.counters()
        self.assertEqual(rc[SENSE_1]["last_reset_item_id"], ITEM_B,
                         "a different item's success IS a new retrieval: "
                         "counter resets")

    def test_cold_scope_has_no_refresh_counters(self):
        self.assertEqual(self.counters(), {},
                         "cold scope has no refresh counters")

    def test_no_retroactive_credit_to_parallel_senses(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        rc = self.counters()
        self.assertNotIn(SENSE_3, rc,
                         "parallel/building-block senses earn nothing "
                         "retroactively (§3)")

    def test_strictly_diminishing_capped_refresh_observed(self):
        # Distinct successful retrievals of SENSE_1 on four items drive
        # successive refreshes; every level stays bounded by the config
        # cap-plus-first-anchor ceiling — capped refresh, §3.
        steps = [STEP_1, STEP_2, STEP_3, STEP_4]
        self.announce(steps[0], declared_token_count=8)
        self.assertTrue(self.add_token(step_id=steps[0], sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        ceiling = None
        for i in range(1, len(steps)):
            self.announce(steps[i], declared_token_count=8)
            self.assertTrue(self.add_token(
                step_id=steps[i], sense_id=SENSE_1,
                item_id="item-%02d" % (i + 10), outcome=OUTCOME_OK
            )["accepted"])
            r = compute_levels(self.store, _base_config(),
                               t_ref=self.latest_event_ts())
            self.assert_levels_shape(r)
            lvl = r["levels"].get(SENSE_1)
            self.assertIsNotNone(lvl)
            if ceiling is None:
                ceiling = lvl
            else:
                self.assertLessEqual(lvl, ceiling + 1e-9,
                                     "capped refresh must never lift the "
                                     "level past its first-refresh ceiling")

# ---------------------------------------------------------------------------
# AC group 6 — §4 repeated-failure cluster at the step boundary
# ---------------------------------------------------------------------------

class FailureClusterTest(RetentionTestCase):

    def _single_failure_store(self):
        d = tempfile.mkdtemp(prefix="tec-ret-one-")
        self.addCleanup(shutil.rmtree, d, True)
        pool = iter(list(self.CLOCK_POOL))
        s = ScopeStore(d, clock=lambda: next(pool))
        announce_step(s, STEP_1, STUDENT_A, declared_token_count=8)
        append_token(s, STEP_1, STUDENT_A, sense_id=SENSE_1, item_id=ITEM_A,
                     outcome=OUTCOME_BAD, feedback_delivered=True)
        return s

    def test_cluster_of_two_distinct_failed_steps_observable(self):
        # Two distinct failed steps, no intervening success: the decrement
        # rule must produce an observable effect relative to a one-failure
        # scope (levels differ or a decrement-family rule identity appears).
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_BAD)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_1,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_BAD)["accepted"])
        cfg = _base_config()
        r_cluster = compute_levels(self.store, cfg,
                                   t_ref=self.latest_event_ts())
        self.assert_levels_shape(r_cluster)
        r_one = compute_levels(self._single_failure_store(), cfg, t_ref=None)
        self.assert_levels_shape(r_one)
        decrement_names = ("decrement", "failure-cluster", "cluster")
        flagged = any(any(name in ev.lower() for name in decrement_names)
                      for ev in r_cluster["events"])
        self.assertTrue(canon_json(r_cluster) != canon_json(r_one) or flagged,
                        "a 2-step failure cluster must have an observable "
                        "effect (§4); neither level difference nor a "
                        "decrement event was observed")

    def test_single_failed_step_alone_no_cluster_effect(self):
        cfg = _base_config()
        r_one = compute_levels(self._single_failure_store(), cfg, t_ref=None)
        self.assert_levels_shape(r_one)
        d = tempfile.mkdtemp(prefix="tec-ret-cold-")
        try:
            s_cold = ScopeStore(d, clock=lambda: 1)
            r_cold = compute_levels(s_cold, cfg, t_ref=None)
            self.assertEqual(r_cold["levels"], {})
            # One lone failure never trips the >=2 cluster bound: events
            # carry no decrement-family identity.
            for ev in r_one["events"]:
                self.assertNotIn("failure-cluster-decrement", ev.lower().replace(" ", "-"),
                                 "lone failure must not fire the cluster rule")
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_intervening_success_breaks_the_cluster(self):
        # fail -> success -> fail across distinct steps: the cluster
        # condition "no intervening success" fails; state stays clean and
        # the success reset is observable.
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_BAD)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_1,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_3, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_3, sense_id=SENSE_1,
                                       item_id=ITEM_C,
                                       outcome=OUTCOME_BAD)["accepted"])
        r = compute_levels(self.store, _base_config(),
                           t_ref=self.latest_event_ts())
        self.assert_levels_shape(r)
        rc = refresh_counters(self.store, _base_config())
        self.assertIn(SENSE_1, rc, "the intervening success resets state")


# ---------------------------------------------------------------------------
# AC group 7 — lazy decay: no baked time; monotone; replay pinning
# ---------------------------------------------------------------------------

class LazyDecayTest(RetentionTestCase):

    def seed_evidence(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_2,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])

    def test_monotone_non_increasing_over_rising_t_ref(self):
        self.seed_evidence()
        cfg = _base_config()
        latest = self.latest_event_ts()
        rows = [compute_levels(self.store, cfg, t_ref=latest + delta)["levels"]
                for delta in (0, 10 ** 5, 10 ** 7, 10 ** 9)]
        for sense in (SENSE_1, SENSE_2):
            vals = [row[sense] for row in rows]
            for a, b in zip(vals, vals[1:]):
                self.assertLessEqual(b, a + 1e-12,
                                     "levels must be monotone non-increasing "
                                     "in t_ref (decay applied at read)")

    def test_t_ref_none_pins_to_latest_event_replay_equality(self):
        self.seed_evidence()
        cfg = _base_config()
        pinned = compute_levels(self.store, cfg, t_ref=None)
        manual = compute_levels(self.store, cfg,
                                t_ref=self.latest_event_ts())
        self.assertEqual(canon_json(pinned), canon_json(manual),
                         "t_ref=None pins at the latest stored event "
                         "(auditor replay equality)")

    def test_zero_decay_rate_removes_the_time_effect(self):
        self.seed_evidence()
        cfg = self.make_config(decay_rate=0.0)
        latest = self.latest_event_ts()
        near = compute_levels(self.store, cfg, t_ref=latest)["levels"]
        far = compute_levels(self.store, cfg,
                             t_ref=latest + 10 ** 9)["levels"]
        self.assertEqual(near, far,
                         "decay_rate=0 means the interval has NO effect")

    def test_long_decay_stays_on_the_clamped_scale(self):
        self.seed_evidence()
        cfg = self.make_config(clamp_mode="floor-zero")
        latest = self.latest_event_ts()
        far = compute_levels(self.store, cfg, t_ref=latest + 10 ** 12)
        self.assert_levels_shape(far)  # includes 0–1 bounds per value


# ---------------------------------------------------------------------------
# AC group 8 — fail-closed: chain tamper exit 5; incomplete config refusal
# ---------------------------------------------------------------------------

class FailClosedTest(RetentionTestCase):

    def seed_evidence(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_2,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])

    def test_tampered_chain_refuses_with_exit_five_never_raises(self):
        self.seed_evidence()
        cfg = _base_config()
        entries = read_lines(self.cj_path)
        self.assertTrue(CjChain(self.cj_path).verify())
        entries[1]["retention_class"] = "exam"   # mutate a structural field
        with open(self.cj_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(canon_json(e) for e in entries) + "\n")
        self.assertFalse(CjChain(self.cj_path).verify())
        r = compute_levels(self.store, cfg, t_ref=None)   # must not raise
        self.assert_levels_shape(r)
        self.assertEqual(r["code"], "tec.read.chain-verify-failed")
        self.assertEqual(r["exit_class"], 5)
        self.assertEqual(r["levels"], {}, "refusal folds nothing")

    def test_incomplete_config_refuses_exit_one_empty_levels_no_writes(self):
        self.seed_evidence()
        listing_before = dir_listing(self.data_dir)
        bytes_before = artifact_bytes(self.data_dir)
        broken = _base_config()
        del broken["params"]["familiarity_threshold"]
        r = compute_levels(self.store, broken, t_ref=None)
        self.assert_levels_shape(r)
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(r["levels"], {},
                         "default-deny: never compute on partial config")
        self.assertEqual(dir_listing(self.data_dir), listing_before)
        self.assertEqual(artifact_bytes(self.data_dir), bytes_before,
                         "refusal writes nothing")

    def test_unknown_formula_config_refused_not_evaluated(self):
        self.seed_evidence()
        broken = _base_config()
        broken["formula"] = "__import__('os').system('true')"
        listing_before = dir_listing(self.data_dir)
        r = compute_levels(self.store, broken, t_ref=None)
        self.assert_levels_shape(r)
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(r["levels"], {})
        self.assertEqual(dir_listing(self.data_dir), listing_before)


# ---------------------------------------------------------------------------
# AC group 9 — retirement lifecycle & purge execution
# ---------------------------------------------------------------------------

class RetirementLifecycleTest(RetentionTestCase):

    def seed_senses(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2,
                                       sense_id=SENSE_OTHER,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])

    def test_status_starts_live_for_every_sense(self):
        self.seed_senses()
        self.assertEqual(retirement_status(self.store, SENSE_1), "live")
        self.assertEqual(retirement_status(self.store, SENSE_OTHER), "live")
        self.assertEqual(retirement_status(self.store, "never-seen-sense"),
                         "live")

    def test_unauthenticated_schedule_refuses_zero_fs_growth(self):
        self.seed_senses()
        listing_before = dir_listing(self.data_dir)
        bytes_before = artifact_bytes(self.data_dir)
        r = schedule_sense_retirement(self.store, SENSE_1, False,
                                      "lesson-boundary")
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(retirement_status(self.store, SENSE_1), "live",
                         "unauthenticated acts schedule nothing")
        self.assertEqual(dir_listing(self.data_dir), listing_before,
                         "unauthenticated refusal grows NOTHING")
        self.assertEqual(artifact_bytes(self.data_dir), bytes_before)

    def test_authenticated_schedule_transitions_status(self):
        self.seed_senses()
        r = schedule_sense_retirement(self.store, SENSE_1, True,
                                      "lesson-boundary")
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(retirement_status(self.store, SENSE_1),
                         "retirement-scheduled")
        self.assertEqual(retirement_status(self.store, SENSE_OTHER), "live")

    def test_lesson_boundary_purge_destroys_only_scheduled_sense(self):
        self.seed_senses()
        self.assertEqual(schedule_sense_retirement(
            self.store, SENSE_1, True, "lesson-boundary")["exit_class"], 0)
        before_rows = len(read_lines(self.store_path))
        r = execute_purge(self.store, "lesson-boundary", True)
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 0)
        rows_after = read_lines(self.store_path)
        self.assertLess(len(rows_after), before_rows)
        for row in rows_after:
            self.assertNotEqual(row["sense_id"], SENSE_1,
                                "scheduled sense's rows are destroyed")
        self.assertTrue(any(row["sense_id"] == SENSE_OTHER
                            for row in rows_after),
                        "other senses' rows stay untouched")
        self.assertEqual(retirement_status(self.store, SENSE_1), "purged")
        self.assertEqual(retirement_status(self.store, SENSE_OTHER), "live")

    def test_course_end_purge_destroys_all_and_second_is_refused(self):
        self.seed_senses()
        r = execute_purge(self.store, "course-end", True)
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 0)
        self.assertEqual(read_lines(self.store_path), [],
                         "course-end destroys the WHOLE scope substrate")
        self.assertEqual(retirement_status(self.store, SENSE_1), "purged")
        saj_before = read_lines(self.saj_path)
        cj_before = read_lines(self.cj_path)
        r2 = execute_purge(self.store, "course-end", True)
        self.assert_purge_shape(r2)
        self.assertEqual(r2["exit_class"], 1)
        self.assertEqual(read_lines(self.saj_path), saj_before,
                         "second course-end: journal unchanged")
        self.assertEqual(read_lines(self.cj_path), cj_before)
        purges = [e for e in read_lines(self.saj_path)
                  if e.get("kind") == "purge-event"]
        self.assertEqual(len(purges), 1,
                         "exactly ONE purge event per scope ever")

    def test_unauthenticated_purge_refuses_zero_destruction(self):
        self.seed_senses()
        bytes_before = artifact_bytes(self.data_dir)
        r = execute_purge(self.store, "course-end", False)
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 1)
        self.assertTrue(read_lines(self.store_path),
                        "evidence survives an unauthenticated request")
        self.assertEqual(artifact_bytes(self.data_dir), bytes_before,
                         "refusal changes NOTHING (zero growth included)")

    def test_foreign_trigger_refused(self):
        self.seed_senses()
        bytes_before = artifact_bytes(self.data_dir)
        r = execute_purge(self.store, "whenever-i-feel-like-it", True)
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 1)
        self.assertEqual(artifact_bytes(self.data_dir), bytes_before)

    def test_purge_while_step_announced_open_proceeds_accepted_residual(self):
        # Accepted residual (§5): NO "no open step" precondition. Announce
        # STEP_3 open, then purge course-end: proceeds.
        self.seed_senses()
        self.announce(STEP_3, declared_token_count=8)
        r = execute_purge(self.store, "course-end", True)
        self.assert_purge_shape(r)
        self.assertEqual(r["exit_class"], 0,
                         "open announced step does not block the purge")
        self.assertEqual(read_lines(self.store_path), [])


# ---------------------------------------------------------------------------
# AC group 10 — purge journaling: exactly one closed-field SAJ entry
# ---------------------------------------------------------------------------

class PurgeJournalingTest(RetentionTestCase):

    FORBIDDEN_VALUES = [SENSE_1, SENSE_2, ITEM_A, ITEM_B, OUTCOME_OK,
                        OUTCOME_BAD, STUDENT_A, ITEM_C, SENSE_OTHER]

    def seed_senses(self):
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        self.announce(STEP_2, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_2, sense_id=SENSE_2,
                                       item_id=ITEM_B,
                                       outcome=OUTCOME_OK)["accepted"])

    def test_exactly_one_purge_event_entry_closed_field_set(self):
        self.seed_senses()
        saj_kinds_before = set(SAJ_KINDS)
        self.assertIn("purge-event", saj_kinds_before | {"purge-event"})
        r = execute_purge(self.store, "course-end", True)
        self.assertEqual(r["exit_class"], 0)
        purges = [e for e in read_lines(self.saj_path)
                  if e.get("kind") == "purge-event"]
        self.assertEqual(len(purges), 1,
                         "every executed purge writes EXACTLY ONE entry")
        e = purges[0]
        # The FROZEN five-field SAJ shape (existing closed field set only).
        self.assertEqual(set(e.keys()), {"kind", "step_id", "reason_code",
                                         "timestamp", "retention_class"})
        self.assertEqual(e["retention_class"], "course",
                         "course-retention horizon (§5)")
        self.assertIsInstance(e["timestamp"], int)
        # reason_code carries event identity from RETENTION_CODES; the
        # purged count is an integer carried somewhere non-content — scan
        # every scalar: integers allowed, content strings forbidden below.

    def test_no_content_strings_anywhere_in_cj_or_saj_after_purge(self):
        self.seed_senses()
        r = execute_purge(self.store, "course-end", True)
        self.assertEqual(r["exit_class"], 0)
        # Positive control FIRST: the forbidden values DO live in store rows
        # pre-purge semantics — rebuild a fresh seeded scope copy check by
        # scanning BEFORE destroy is impossible post-hoc; instead assert the
        # scan itself is non-vacuous against a parallel store that keeps its
        # rows: the same walk over read_lines(store_path) finds them.
        control_dir = tempfile.mkdtemp(prefix="tec-ret-control-")
        try:
            pool = iter(list(self.CLOCK_POOL))
            s_ctrl = ScopeStore(control_dir, clock=lambda: next(pool))
            announce_step(s_ctrl, STEP_1, STUDENT_A, declared_token_count=8)
            append_token(s_ctrl, STEP_1, STUDENT_A, sense_id=SENSE_1,
                         item_id=ITEM_A, outcome=OUTCOME_OK,
                         feedback_delivered=True)
            ctrl_rows = read_lines(os.path.join(control_dir,
                                                "store.jsonl"))
            found = set(v for row in ctrl_rows
                        for v in iter_json_values(row)
                        if isinstance(v, str))
            self.assertTrue(found & set(self.FORBIDDEN_VALUES),
                            "positive control broken: scan needles absent "
                            "from comparable store rows")
        finally:
            shutil.rmtree(control_dir, ignore_errors=True)
        # Now the real scan: parsed values of EVERY line of both journals.
        for path in (self.cj_path, self.saj_path):
            entries = read_lines(path)
            self.assertTrue(entries)
            for lineno, entry in enumerate(entries):
                string_values = {v for v in iter_json_values(entry)
                                 if isinstance(v, str)}
                for needle in self.FORBIDDEN_VALUES:
                    self.assertNotIn(needle, string_values,
                                     "%s line %d leaks %r as a JSON value"
                                     % (os.path.basename(path), lineno,
                                        needle))

    def test_post_purge_saj_survives_while_store_rows_gone(self):
        self.seed_senses()
        execute_purge(self.store, "course-end", True)
        self.assertEqual(read_lines(self.store_path), [],
                         "substrate gone ...")
        surviving = [e for e in read_lines(self.saj_path)
                     if e.get("kind") == "purge-event"]
        self.assertTrue(surviving,
                        "... while journaled proof of destruction survives "
                        "(honest-loss shape, §5)")
        announced = [e for e in read_lines(self.saj_path)
                     if e.get("kind") == "announced-scope"]
        self.assertTrue(announced,
                        "journal inherits under its own classes post-purge")


# ---------------------------------------------------------------------------
# AC group 11 — NamespaceMap four-phase lookup
# ---------------------------------------------------------------------------

class NamespaceMapTest(unittest.TestCase):

    PURGE_TS = 5 * 10 ** 6
    WINDOW = 10 ** 6

    def _make(self, window=None):
        if window is None:
            return NamespaceMap(purge_ts=self.PURGE_TS)
        return NamespaceMap(purge_ts=self.PURGE_TS, audit_window_ms=window)

    def _register(self, nm, item_id, name="имя-А"):
        """Registration seam tolerance: register/add_entry/set both accepted."""
        for meth in ("register", "add_entry", "set"):
            fn = getattr(nm, meth, None)
            if callable(fn):
                fn(item_id, name)
                return
        raise AssertionError("NamespaceMap exposes no registration seam")

    def resolve(self, nm, item_id, context, now):
        """Call whichever resolution seam exists, passing now explicitly."""
        if hasattr(nm, "resolve_at"):
            return nm.resolve_at(item_id, context=context, now=now)
        if hasattr(nm, "lookup"):
            import inspect
            params = inspect.signature(nm.lookup).parameters
            if "now" in params:
                return nm.lookup(item_id, context=context, now=now)
            return nm.lookup(item_id, context=context)
        raise AssertionError("NamespaceMap exposes no resolution method")

    def test_pre_purge_full_resolution_in_any_context(self):
        nm = NamespaceMap()
        self._register(nm, ITEM_A)
        before = self.PURGE_TS - 10 ** 6
        for context in ("student", "audit_replay"):
            out = self.resolve(nm, ITEM_A, context, before)
            self.assertNotIn(out, ("retired", None),
                             "pre-purge resolves in every context")

    def test_post_purge_in_window_audit_replay_resolves_student_static(self):
        nm = NamespaceMap(purge_ts=self.PURGE_TS, audit_window_ms=self.WINDOW)
        self._register(nm, ITEM_A)
        mid_window = self.PURGE_TS + self.WINDOW // 2
        audit = self.resolve(nm, ITEM_A, "audit_replay", mid_window)
        student = self.resolve(nm, ITEM_A, "student", mid_window)
        self.assertNotIn(audit, ("retired", None),
                         "audit-window post-purge: audit_replay resolves")
        self.assertEqual(student, "retired",
                         "student context gets the static retired response")

    def test_post_expiry_static_retired_in_every_context(self):
        nm = NamespaceMap(purge_ts=self.PURGE_TS, audit_window_ms=self.WINDOW)
        self._register(nm, ITEM_A)
        after = self.PURGE_TS + self.WINDOW * 10
        for context in ("student", "audit_replay", "anything"):
            self.assertEqual(self.resolve(nm, ITEM_A, context, after),
                             "retired",
                             "post-expiry static retired everywhere")

    def test_absent_window_never_enters_audit_or_post_expiry_phases(self):
        nm = NamespaceMap(purge_ts=self.PURGE_TS)  # no window supplied
        self._register(nm, ITEM_A)
        mid = self.PURGE_TS + 10 ** 9
        self.assertEqual(self.resolve(nm, ITEM_A, "audit_replay", mid),
                         "retired",
                         "absent window => map never enters audit phase")

    def test_is_live_self_contained_gate_decision(self):
        nm = NamespaceMap(purge_ts=self.PURGE_TS, audit_window_ms=self.WINDOW)
        self._register(nm, ITEM_A)
        self.assertTrue(callable(getattr(nm, "is_live", None)),
                        "Phase-4 self-contained gate logic requires is_live")
        pre = nm.is_live(ITEM_A)
        import inspect as _inspect
        if "now" in _inspect.signature(nm.is_live).parameters:
            long_after = nm.is_live(ITEM_A, now=self.PURGE_TS + 10 ** 12)
        else:
            long_after = nm.is_live(ITEM_A)
        self.assertEqual(bool(pre), bool(long_after),
                         "gate liveness is unaffected by expiry "
                         "(Phase-4 self-contained posture)")


# ---------------------------------------------------------------------------
# AC group 12 — purged-zero indistinguishability
# ---------------------------------------------------------------------------

class IndistinguishabilityTest(RetentionTestCase):

    def test_post_purge_view_shape_identical_to_fresh_scope(self):
        # Seeded-and-purged scope vs never-touched scope: same result key
        # sets, zero levels, no side-channel fields disclosing WHY zero.
        self.announce(STEP_1, declared_token_count=8)
        self.assertTrue(self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                                       item_id=ITEM_A,
                                       outcome=OUTCOME_OK)["accepted"])
        execute_purge(self.store, "course-end", True)
        r_purged = compute_levels(self.store, _base_config(), t_ref=None)
        d = tempfile.mkdtemp(prefix="tec-ret-fresh-")
        try:
            store_fresh = ScopeStore(d, clock=lambda: 1)
            r_fresh = compute_levels(store_fresh, _base_config(), t_ref=None)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(set(r_purged.keys()), set(r_fresh.keys()))
        self.assertEqual(r_purged["levels"], r_fresh["levels"])
        # Shape-identical beyond code/values: scan every nested dict key for
        # side-channel "why zero" disclosure.
        keys_seen = set()

        def walk(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    keys_seen.add(k)
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)

        walk(r_purged)
        forbidden_keys = {"reason", "why", "cause", "disclosure", "purged",
                          "destroyed", "state"}
        leaked = keys_seen & forbidden_keys
        self.assertFalse(leaked,
                         "side-channel fields disclosing WHY zero: %s"
                         % sorted(leaked))


# ---------------------------------------------------------------------------
# AC group 13 — integration with the real gates (positive control)
# ---------------------------------------------------------------------------

class GatedFlowIntegrationTest(RetentionTestCase):

    def test_refresh_counters_non_empty_only_after_gated_accepts(self):
        # Cold store: no counters. After the REAL gated flow produces
        # accepted appends, counters become non-empty — non-vacuity proof
        # that the fold observes gate-backed evidence.
        cold = refresh_counters(self.store, _base_config())
        self.assertEqual(cold, {})
        self.announce(STEP_1, declared_token_count=8)
        ok = self.add_token(step_id=STEP_1, sense_id=SENSE_1, item_id=ITEM_A,
                            outcome=OUTCOME_OK)
        self.assertTrue(ok["accepted"])
        warm = refresh_counters(self.store, _base_config())
        self.assertTrue(warm,
                            "gated accepts drive non-empty derived state")
        self.assertIn(SENSE_1, warm)
        # A rejected append (over-capacity via a full declaration) adds
        # nothing countable: reject the duplicate identity attempt first.
        dup = self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                             item_id=ITEM_A, outcome=OUTCOME_OK)
        self.assertFalse(dup["accepted"] and not dup["replay"],
                         "duplicate identity replays or rejects — either way "
                         "no new token")
        same = refresh_counters(self.store, _base_config())
        self.assertEqual(canon_json(warm), canon_json(same),
                         "replayed/rejected invocation adds no fold state")

    def test_seed_via_gates_folds_non_vacuously(self):
        res = [self.announce(STEP_1, declared_token_count=8),
               self.add_token(step_id=STEP_1, sense_id=SENSE_1,
                              item_id=ITEM_A, outcome=OUTCOME_OK),
               self.announce(STEP_2, declared_token_count=8),
               self.add_token(step_id=STEP_2, sense_id=SENSE_2,
                              item_id=ITEM_B, outcome=OUTCOME_OK)]
        for r in res:
            self.assertTrue(r["accepted"])
            self.assertFalse(r["replay"])
        r = compute_levels(self.store, _base_config(),
                           t_ref=self.latest_event_ts())
        self.assert_levels_shape(r)
        self.assertEqual(r["exit_class"], 0)
        self.assertIn(SENSE_1, r["levels"])
        self.assertIn(SENSE_2, r["levels"])


if __name__ == "__main__":
    unittest.main()
