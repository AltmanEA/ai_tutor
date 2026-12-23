"""Behavioral oracle for the envelope/schema hyphen fix (target-task
impl-run-2026-12-23T15-30-1, WIP item 10: AC-3..AC-5 + targeted AC-4 cases
and a CLI-level AC-6 pin).

Spec anchors:
- target-task Goal: ``technician/envelope.py`` NAMESPACED_CODE_RE admits
  ``[a-z0-9_.]`` WITHOUT hyphen while every landed-library rejection/abort
  code carries hyphens; the sealed ADR schemas carry the identical hyphen-less
  pattern; Phase 6b consequently landed a CLI bypass in the result-resolution
  seam of ``technician/cli.py``. The fix restores full output validation and
  retires the bypass.
- AC-3: EVERY closed-enum library outcome code traverses ``validate_output()``
  with zero errors inside a structurally valid tec-out-v1 envelope; the
  collected set is enumerated dynamically and non-vacuous (hyphen-bearing).
- AC-4: a well-formed hyphen code is ACCEPTED; malformed codes stay rejected
  (unknown namespace, empty tail, uppercase, hyphen inside the namespace
  prefix before the registered alternation).
- AC-5: both sealed schema files carry the SAME hyphen-admitting code pattern
  (every extracted pattern string matches a representative hyphen code).
- AC-6: the CLI resolves results THROUGH full output validation — a dispatch
  result carrying an INVALID (unregistered-namespace) code collapses to exit 6
  with the internal catch-all shape, while a valid hyphen code still forwards
  verbatim at its own exit class (Phase-6b AC-C1..C3 rules preserved exactly).

Seam choice for AC-6: the mocked boundary is the library RESULT handed into
the CLI's resolution seam (``technician.cli._forward``), NOT ``_dispatch``
itself — the resolution/validation posture under test lives downstream of the
library call, so patching the result keeps every CLI-side decision governed by
the code under test. The harness drives ``technician.cli._invoke`` directly
(no subprocess, no disk: picture needs only the store path construction).

Style: unittest, repo root cwd, ``from technician import validate_output``
(same surface as tests/test_tec_envelope.py). Only public/frozen surfaces are
referenced: the four libraries' closed enums, EXIT_CODE_TABLE and the CLI's
invocation seam.
"""
import json
import os
import re
import unittest
from unittest import mock

from technician import validate_output
from technician import gates, readpath, retention, vocabulary
from technician.cli import EXIT_CODE_TABLE, _forward, _invoke

UUID_V4_A = "550e8400-e29b-41d4-a716-446655440000"
UUID_V4_B = "123e4567-e89b-42d3-b456-426614187654"
SCHEMA_VERSION = "1.0"


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _out_envelope(code):
    """A structurally valid tec-out-v1 envelope carrying ``code`` as its
    single result.code (AC-3 carrier shape)."""
    return {
        "schema_version": SCHEMA_VERSION,
        "result": {"status": "rejected", "code": code},
        "journal_ref": {"entry_hash": "0" * 64},
    }


def _collect_library_codes():
    """Dynamically enumerate EVERY closed-enum library outcome code: the
    gates/readpath/retention/vocabulary closed tables plus the CLI exit table
    codes (AC-3 enumeration list)."""
    codes = set()
    codes |= set(gates.EXIT_CLASS)
    codes |= set(readpath.EXIT_CLASS)
    codes |= set(readpath.READ_CODES)
    codes |= set(retention.RETENTION_CODES)
    codes |= set(vocabulary.VOCAB_CODES)
    codes |= {row["code"] for row in EXIT_CODE_TABLE.values()}
    return codes


def _envelope(operation, **extra):
    """A valid tec-in-v1 request envelope carrying ``data["operation"]``."""
    return json.dumps({
        "schema_version": SCHEMA_VERSION,
        "step_id": UUID_V4_A,
        "scope": {"student_scope": UUID_V4_B},
        "data": dict({"operation": operation}, **extra),
    })


class ClosedEnumCodeTraversalTest(unittest.TestCase):
    """AC-3: every closed-enum library outcome code passes validate_output
    with zero errors — the regression core of the hyphen fix."""

    def test_every_library_code_traverses_validate_output_clean(self):
        codes = _collect_library_codes()
        for code in sorted(codes):
            errors = validate_output(_out_envelope(code))
            self.assertEqual(
                errors, [],
                f"closed-enum code rejected by validate_output: {code!r}")

    def test_collected_set_is_non_vacuous_and_hyphen_bearing(self):
        codes = _collect_library_codes()
        self.assertTrue(codes, "no closed-enum codes collected — vacuous")
        hyphenated = [c for c in codes if "-" in c]
        self.assertTrue(hyphenated,
                        f"collected set carries no hyphen code (vacuous): "
                        f"{sorted(codes)}")

    def test_key_landmark_codes_are_in_the_closed_enums(self):
        # Named anchors from the target-task defect description: the exact
        # precise library codes the hyphen-blind regex used to reject.
        codes = _collect_library_codes()
        for landmark in ("tec.read.chain-verify-failed",
                         "tec.write.checksum-over-capacity"):
            self.assertIn(landmark, codes,
                          f"landmark code missing from the collection: "
                          f"{landmark!r}")

    def test_retention_codes_covered_by_exit_class_table(self):
        # Enumeration completeness guard: retention's closed enum is the
        # total image of its exit table.
        self.assertEqual(set(retention.RETENTION_CODES),
                         set(retention.EXIT_CLASS))


class HyphenCodeAcceptanceTest(unittest.TestCase):
    """AC-4 positive half: a well-formed hyphen code is accepted."""

    def test_well_formed_hyphen_code_accepted(self):
        for code in ("tec.read.chain-verify-failed",
                     "tec.write.checksum-over-capacity",
                     "mat.round.cross-check-done"):
            self.assertEqual(
                validate_output(_out_envelope(code)), [],
                f"hyphen code rejected: {code!r}")

    def test_namespace_prefixes_unchanged_still_accepted(self):
        # Prefix alternation itself is untouched by the fix.
        for code in ("tec.write.accepted", "tec.read.step-aborted",
                     "mat.round.checkpoint_evaluated",
                     "prof.voc.evaluated"):
            self.assertEqual(validate_output(_out_envelope(code)), [],
                             f"valid prefixed code rejected: {code!r}")


class MalformedCodeRejectionTest(unittest.TestCase):
    """AC-4 negative half: the existing whole-reject discipline survives."""

    def _assert_rejected(self, code):
        errors = validate_output(_out_envelope(code))
        self.assertTrue(errors, f"malformed code accepted: {code!r}")

    def test_unregistered_namespace_rejected(self):
        self._assert_rejected("generic-error")

    def test_empty_tail_rejected(self):
        self._assert_rejected("tec.write.")

    def test_uppercase_rejected(self):
        self._assert_rejected("TEC.WRITE.accepted")

    def test_hyphen_inside_namespace_prefix_rejected(self):
        # A hyphen placed INSIDE the registered namespace prefix part does not
        # match the prefix alternation — stays governed, stays rejected.
        self._assert_rejected("tec.w-rite.accepted")

    def test_missing_namespace_entirely_rejected(self):
        self._assert_rejected("chain-verify-failed")

    def test_hyphen_outside_registered_namespace_rejected(self):
        self._assert_rejected("foo.bar.baz-qux")


def _extract_code_patterns(schema_obj):
    """Every ``pattern`` string inside a parsed schema object whose value is
    clearly a namespaced-code pattern (mentions tec\\. or prof\\.)."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            pat = node.get("pattern")
            if isinstance(pat, str) \
                    and ("tec\\." in pat or "prof\\." in pat):
                found.append(pat)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(schema_obj)
    return found


def _load_schema(filename):
    path = os.path.join(_repo_root(), "technician-impl-decisions", "schemas",
                        filename)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class SchemaPatternConsistencyTest(unittest.TestCase):
    """AC-5: envelope-regex-vs-schema consistency pin — every code-pattern
    string inside both sealed schema files admits a representative hyphen
    code via re.match, and refuses the malformed alphabet."""

    REP_HYPHEN = "tec.read.chain-verify-failed"
    REP_HYPHEN_WRITE = "tec.write.checksum-over-capacity"

    def _check_file(self, filename, min_extractions):
        schema = _load_schema(filename)
        patterns = _extract_code_patterns(schema)
        self.assertGreaterEqual(
            len(patterns), min_extractions,
            f"{filename}: expected >= {min_extractions} code-pattern "
            f"extractions, got {patterns!r}")
        for pattern in patterns:
            compiled = re.compile(pattern)
            self.assertIsNotNone(
                compiled.match(self.REP_HYPHEN),
                f"{filename}: pattern does not admit a hyphen code: "
                f"{pattern!r}")
            self.assertIsNotNone(
                compiled.match(self.REP_HYPHEN_WRITE),
                f"{filename}: pattern does not admit a hyphen code: "
                f"{pattern!r}")
            # The fixed pattern must NOT regress into over-permissiveness:
            # malformed codes still fail it.
            self.assertIsNone(compiled.match("generic-error"),
                              f"{filename}: pattern admits unnamespaced code")
            self.assertIsNone(compiled.match("tec.write."),
                              f"{filename}: pattern admits empty tail")

    def test_out_schema_patterns_admit_hyphens(self):
        # tec-out-v1 carries BOTH occurrences (result.code property AND
        # $defs.namespaced_code) — demand both extractions.
        self._check_file("tec-out-v1.schema.json", 2)

    def test_in_schema_pattern_admits_hyphens(self):
        # tec-in-v1 carries $defs.namespace_code_regex.
        self._check_file("tec-in-v1.schema.json", 1)

    def test_out_and_in_schemas_agree_on_every_pattern(self):
        # The two schemas must carry the SAME hyphen-admitting pattern text
        # (AC-2 posture: one shared alphabet, no divergence).
        out_patterns = set(_extract_code_patterns(
            _load_schema("tec-out-v1.schema.json")))
        in_patterns = set(_extract_code_patterns(
            _load_schema("tec-in-v1.schema.json")))
        self.assertTrue(out_patterns)
        self.assertTrue(in_patterns)
        self.assertEqual(out_patterns & in_patterns, in_patterns,
                         f"in-schema patterns diverge from out-schema: "
                         f"{in_patterns - out_patterns!r}")


class CliNoBypassPinTest(unittest.TestCase):
    """AC-6 CLI pin: drive the result-resolution seam with forged library
    results through ``technician.cli._invoke`` (mocked inside this file only).

    (a) a dispatch result carrying an INVALID (unregistered-namespace) code
    collapses to exit 6 — full output validation governs, the Phase-6b
    verbatim-forwarding bypass is gone;
    (b) a valid hyphen code forwards VERBATIM at its own exit class with
    status "rejected" — the preserved AC-C1..C3 forwarding rules."""

    @staticmethod
    def _run_cli(forged_result, data_dir="."):
        # Forge the LIBRARY RESULT at the resolution boundary: the real
        # _forward/_resolve-result logic (including whatever output
        # validation it owns) runs untouched against the forged result.
        payload = _envelope("picture")
        with mock.patch.object(readpath, "read_picture",
                               return_value=forged_result):
            return _invoke(payload, argv=["--data-dir", data_dir])

    def test_invalid_code_result_collapses_to_exit_six(self):
        exit_value, out = self._run_cli(
            {"code": "no-namespace", "exit_class": 1})
        self.assertEqual(exit_value, 6,
                         f"invalid-code result must collapse to exit 6, got "
                         f"{exit_value}\nout={out!r}")
        self.assertEqual(out["result"]["status"], "rejected")
        self.assertTrue(
            out["result"]["code"].startswith("tec."),
            f"collapse must emit a namespaced code, got "
            f"{out['result']['code']!r}")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")

    def test_valid_hyphen_code_forwards_verbatim_at_own_exit_class(self):
        exit_value, out = self._run_cli(
            {"code": "tec.read.chain-verify-failed", "exit_class": 5})
        self.assertEqual(exit_value, 5,
                         f"valid hyphen code must forward at exit_class 5, "
                         f"got {exit_value}\nout={out!r}")
        self.assertEqual(out["result"]["code"], "tec.read.chain-verify-failed",
                         "precise library code must ride the envelope "
                         "verbatim")
        self.assertEqual(out["result"]["status"], "rejected")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")

    def test_emitted_envelope_always_passes_validate_output(self):
        # Posture sweep: across forged results the emitted envelope ALWAYS
        # satisfies validate_output — forwarded when sound, collapsed to the
        # internal catch-all shape otherwise.
        samples = [
            ({"code": "tec.read.chain-verify-failed", "exit_class": 5}, 5),
            ({"code": "tec.write.checksum-over-capacity", "exit_class": 1}, 1),
            ({"code": "junk-code", "exit_class": 1}, 6),
        ]
        for forged, expected_exit in samples:
            exit_value, out = self._run_cli(forged)
            self.assertEqual(
                validate_output(out), [],
                f"CLI emitted an envelope failing validate_output: {out!r}")
            self.assertEqual(exit_value, expected_exit,
                             f"code {forged['code']!r}: expected exit "
                             f"{expected_exit}, got {exit_value}")


class ForwardSeamContractTest(unittest.TestCase):
    """Direct unit contract of the resolution seam ``_forward`` (same seam
    AC-6 pins at CLI level): returns ``(exit_class, emitted envelope)``.

    Post-fix expectations: a valid hyphen-bearing library code forwards
    VERBATIM with its own exit class, and an invalid-code result collapses to
    exit 6 — the emitted envelope satisfies validate_output in every case
    (full output validation governs; no bypass)."""

    def _envelope(self):
        return json.loads(_envelope("picture"))

    def test_valid_hyphen_code_forwards_with_own_exit_class(self):
        exit_value, out = _forward(
            {"code": "tec.read.chain-verify-failed", "exit_class": 5},
            self._envelope())
        self.assertEqual(exit_value, 5)
        self.assertEqual(out["result"]["code"], "tec.read.chain-verify-failed")
        self.assertEqual(out["result"]["status"], "rejected")
        self.assertEqual(validate_output(out), [])

    def test_valid_accept_code_forwards_at_zero(self):
        exit_value, out = _forward({"code": "tec.write.accepted",
                                    "exit_class": 0}, self._envelope())
        self.assertEqual(exit_value, 0)
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        self.assertEqual(out["result"]["status"], "ok")
        self.assertEqual(validate_output(out), [])

    def test_invalid_code_collapses_to_six(self):
        exit_value, out = _forward({"code": "garbage", "exit_class": 2},
                                   self._envelope())
        self.assertEqual(exit_value, 6)
        self.assertEqual(out["result"]["status"], "rejected")
        self.assertTrue(out["result"]["code"].startswith("tec."))
        self.assertEqual(validate_output(out), [])

    def test_emitted_envelope_never_fails_validation(self):
        samples = [
            {"code": "tec.read.chain-verify-failed", "exit_class": 5},
            {"code": "tec.write.checksum-over-capacity", "exit_class": 1},
            {"code": "tec.write.accepted", "exit_class": 0},
            {"code": "junk-code", "exit_class": 1},
            {"code": "", "exit_class": 1},
        ]
        for res in samples:
            _, out = _forward(dict(res), self._envelope())
            self.assertEqual(validate_output(out), [],
                             f"seam emitted a failing envelope for "
                             f"{res!r}: {out!r}")


if __name__ == "__main__":
    unittest.main()