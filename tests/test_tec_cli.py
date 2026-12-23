"""Behavioral tests for the Technician CLI entry point (Phase 0, AC #1, #10).

Spec anchors:
- target-task AC #1/#10 + Key Constraints: `python3 -m technician` reads JSON
  from stdin, writes JSON to stdout, exits with the correct code; exit table
  0–6 fully mapped; codes 1/4/5 are stubs mapped to exit 6 with namespaced
  code tec.write.internal; no traceback ever on stdout/stderr; one process
  per call (stateless); stdlib only, zero-install.
- ADR Decision 4 exit-code table: 0 accept / 1 gate reject / 2 envelope
  validation refusal / 3 format-version mismatch (stub) / 4 scope / 5 chain /
  6 internal catch-all.

Invocation under test: subprocess `python3 -m technician` run with cwd = repo
root (zero-install requirement — no pip install needed).
"""
import json
import os
import re
import subprocess
import sys
import unittest

UUID_V4_A = "550e8400-e29b-41d4-a716-446655440000"
UUID_V4_B = "123e4567-e89b-42d3-b456-426614187654"

TRACEBACK_RE = re.compile(r"Traceback \(most recent call last\)|^\s+File \"",
                          re.MULTILINE)


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(payload_text, expect_exit=None):
    """Invoke the CLI as a subprocess from the repo root."""
    proc = subprocess.run(
        [sys.executable, "-m", "technician"],
        input=payload_text, capture_output=True, text=True,
        cwd=_repo_root(), timeout=60,
    )
    if expect_exit is not None:
        assert proc.returncode == expect_exit, (
            f"exit {proc.returncode} != expected {expect_exit}\n"
            f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
    return proc


def _valid_envelope(**overrides):
    base = {
        "schema_version": "1.0",
        "step_id": UUID_V4_A,
        "scope": {"student_scope": UUID_V4_B},
        "data": {"operation": "echo"},
    }
    base.update(overrides)
    return json.dumps(base)


class CliHappyPathTest(unittest.TestCase):

    def test_valid_input_yields_valid_output_and_exit_zero(self):
        proc = _run(_valid_envelope())
        self.assertEqual(proc.returncode, 0,
                         f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertEqual(out["schema_version"], "1.0")
        self.assertIn("result", out)
        self.assertIn("journal_ref", out)
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")

    def test_stdout_is_pure_machine_json(self):
        proc = _run(_valid_envelope())
        first = proc.stdout.strip()
        self.assertTrue(first.startswith("{"))
        self.assertFalse(TRACEBACK_RE.search(proc.stdout))
        self.assertFalse(TRACEBACK_RE.search(proc.stderr))

    def test_one_process_per_call_stateless(self):
        # Two identical invocations are independent processes; both succeed.
        p1 = _run(_valid_envelope())
        p2 = _run(_valid_envelope())
        self.assertEqual(p1.returncode, 0)
        self.assertEqual(p2.returncode, 0)


class CliEnvelopeRefusalTest(unittest.TestCase):

    def test_invalid_envelope_exits_2(self):
        proc = _run(json.dumps({"schema_version": "1.0"}))  # missing fields
        self.assertEqual(proc.returncode, 2,
                         f"stdout: {proc.stdout!r}")

    def test_malformed_json_exits_2(self):
        proc = _run("{not json at all")
        self.assertEqual(proc.returncode, 2)

    def test_empty_stdin_exits_2(self):
        proc = _run("")
        self.assertEqual(proc.returncode, 2)

    def test_wrong_version_uuid_step_id_exits_2(self):
        proc = _run(_valid_envelope(step_id=UUID_V4_A.upper()))
        self.assertEqual(proc.returncode, 2)

    def test_refusal_never_prints_traceback(self):
        proc = _run("{bad json")
        self.assertFalse(TRACEBACK_RE.search(proc.stdout))
        self.assertFalse(TRACEBACK_RE.search(proc.stderr))


class CliStubbedExitCodesTest(unittest.TestCase):
    """AC-C4 (Phase 6b): EXIT_CODE_TABLE is the ADR D4 identity table —
    every logical code k in 0..6 maps to observable exit k; codes 1/3/4/5 are
    no longer stubs."""

    def test_table_maps_every_logical_code_to_its_own_exit(self):
        # The un-stubbed contract surface: the module-level table the CLI
        # exposes maps each logical code to ITSELF (ADR D4), keeping the
        # frozen {"phase0_exit": int, "code": str} shape. Precise per-call
        # codes ride the dispatch result, not this table; code 2 stays
        # tec.write.envelope, code 6 the internal catch-all.
        from technician import EXIT_CODE_TABLE
        for k in range(7):
            row = EXIT_CODE_TABLE[k]
            self.assertEqual(row["phase0_exit"], k,
                             f"identity violated: code {k} maps to exit "
                             f"{row['phase0_exit']}")
        self.assertEqual(EXIT_CODE_TABLE[2]["code"], "tec.write.envelope")
        self.assertEqual(EXIT_CODE_TABLE[6]["code"], "tec.write.internal")

    def test_catch_all_internal_error_shape(self):
        # Trigger an internal failure through a hostile payload type that the
        # validator accepts structurally but processing cannot handle... In
        # Phase 0 there is no reachable internal fault; assert the contract
        # surface instead: the CLI never lets an exception escape.
        proc = _run(_valid_envelope(data={"x": "y" * 128}))
        self.assertNotEqual(proc.returncode, 1)  # never a raw crash class
        self.assertFalse(TRACEBACK_RE.search(proc.stderr))
        if proc.returncode == 6:
            err = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {}
            code = err.get("result", {}).get("code", "")
            self.assertTrue(code.startswith("tec."), f"non-namespaced code {code!r}")


if __name__ == "__main__":
    unittest.main()