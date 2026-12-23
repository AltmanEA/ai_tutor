"""Phase 6b dispatch oracle for the Technician CLI (target-task AC-C1..C4,
AC-C6, AC-C7, AC-C9).

Spec anchors:
- target-task Phase 6b Goal + AC-C1..C10: the stdin CLI realizes the contract
  §4 agent contour `f(data, step_id, parameters)` over one student-scope —
  echo (live) + announce + append + read-path picture + version_token; every
  outcome's process exit equals the landed library ``exit_class``;
  EXIT_CODE_TABLE un-stubbed to the ADR D4 identity table.
- Scope decision D-6b-2: the trusted boundary types gate inputs from
  envelope strings — ``declared_token_count`` digit-string -> int,
  ``feedback_delivered`` == "true" -> True.
- D-6b-5: echo never constructs a store and writes nothing to disk.

Every dispatch test in this module is RED against the Phase-0 stub CLI
(the stub echoes every payload, ignores ``operation``/``--data-dir`` and
never creates the store artifacts), GREEN only with real dispatch wired.
Regression guards (echo happy path, envelope refusal, catch-all shape) stay
in tests/test_tec_cli.py untouched.

Invocation under test: subprocess ``python3 -m technician --data-dir <tmp>``
run with cwd = repo root (zero-install posture, same as tests/test_tec_cli.py).
Pinned behavior only: process exit code, emitted stdout JSON (result.code,
journal_ref.entry_hash 64-hex), and on-disk artifacts (cj.jsonl entries,
store.jsonl bytes). Seeding of accepted evidence drives the landed gate
library directly against the SAME tmp dir the CLI then reads — the oracle
pins the CLI's observable exit/envelope/artifacts, not the seeding mechanics.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from technician.gates import announce_step, append_token
from technician.journal import ScopeStore

UUID_V4_A = "550e8400-e29b-41d4-a716-446655440000"
UUID_V4_B = "123e4567-e89b-42d3-b456-426614187654"
SENSE_ID = UUID_V4_A
ITEM_ID = UUID_V4_B
OUTCOME_OK = "correct"

TRACEBACK_RE = re.compile(r"Traceback \(most recent call last\)|^\s+File \"",
                          re.MULTILINE)


def _repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run(payload_text, data_dir=None):
    """Invoke the CLI as a subprocess from the repo root (like test_tec_cli._run,
    plus the optional ``--data-dir`` argv flag)."""
    argv = [sys.executable, "-m", "technician"]
    if data_dir is not None:
        argv += ["--data-dir", data_dir]
    proc = subprocess.run(
        argv, input=payload_text, capture_output=True, text=True,
        cwd=_repo_root(), timeout=60,
    )
    return proc


def _envelope(operation, **extra):
    """A valid tec-in-v1 envelope carrying ``data["operation"]`` plus extra
    string fields (closed-enum values ride as strings per D-6b-2)."""
    base = {
        "schema_version": "1.0",
        "step_id": UUID_V4_A,
        "scope": {"student_scope": UUID_V4_B},
        "data": dict({"operation": operation}, **extra),
    }
    return json.dumps(base)


def _read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


class DispatchTestBase(unittest.TestCase):
    """Per-test tmp data dir + seeding helpers over the landed gate library."""

    def setUp(self):
        self.data_dir = tempfile.mkdtemp(prefix="tec-dispatch-")
        self.addCleanup(shutil.rmtree, self.data_dir, ignore_errors=True)

    # -- artifact readers ---------------------------------------------------

    def cj_path(self):
        return os.path.join(self.data_dir, "cj.jsonl")

    def store_path(self):
        return os.path.join(self.data_dir, "store.jsonl")

    def cj_entries(self):
        if not os.path.exists(self.cj_path()):
            return []
        out = []
        with open(self.cj_path(), encoding="utf-8") as fh:
            for raw in fh:
                stripped = raw.strip()
                if stripped:
                    out.append(json.loads(stripped))
        return out

    def store_bytes(self):
        if not os.path.exists(self.store_path()):
            return b""
        return _read_bytes(self.store_path())

    # -- seeding via the landed libraries (same tmp dir the CLI reads) ------

    def seed_accepted_evidence(self):
        """Announce STEP + one accepted append into self.data_dir through the
        frozen gate surface; returns nothing — callers then drive the CLI."""
        store = ScopeStore(self.data_dir, clock=lambda: 10 ** 6)
        result = announce_step(store, UUID_V4_A, UUID_V4_B, purpose_flag=None,
                               declared_token_count=4)
        self.assertTrue(result["accepted"], f"seed announce failed: {result}")
        result = append_token(store, UUID_V4_A, UUID_V4_B, sense_id=SENSE_ID,
                              item_id=ITEM_ID, outcome=OUTCOME_OK,
                              feedback_delivered=True)
        self.assertTrue(result["accepted"], f"seed append failed: {result}")

    # -- assertions -----------------------------------------------------------

    def assertMachineJsonNoTraceback(self, proc):
        """stdout is a single parsable JSON object; neither stream carries a
        traceback (AC-C9 regex, same as tests/test_tec_cli.py)."""
        first = proc.stdout.strip()
        self.assertTrue(first.startswith("{"),
                        f"stdout is not a JSON object: {proc.stdout!r}")
        try:
            json.loads(proc.stdout)
        except ValueError as exc:
            self.fail(f"stdout is not parsable JSON ({exc}): {proc.stdout!r}")
        self.assertFalse(TRACEBACK_RE.search(proc.stdout),
                         f"traceback on stdout: {proc.stderr!r}")
        self.assertFalse(TRACEBACK_RE.search(proc.stderr),
                         f"traceback on stderr: {proc.stderr!r}")


class CliAnnounceDispatchTest(DispatchTestBase):
    """AC-C1: announce dispatch — exit 0, gate accept code, CJ grows by one
    accepted computation entry."""

    def test_announce_envelope_exits_zero_and_journals_accept(self):
        proc = _run(_envelope("announce", declared_token_count="4"),
                    data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        code = out["result"]["code"]
        self.assertTrue(code.startswith("tec.write."),
                        f"accept code not namespaced: {code!r}")
        self.assertEqual(code, "tec.write.accepted")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")
        entries = self.cj_entries()
        accepts = [entry for entry in entries
                   if entry.get("kind") == "computation"
                   and entry.get("reason_code") == "tec.write.accepted"]
        self.assertEqual(len(accepts), 1,
                         f"CJ must grow by exactly one accepted computation "
                         f"entry: {entries!r}")
        self.assertEqual(accepts[0].get("step_id"), UUID_V4_A)

    def test_announce_uppercase_step_id_still_exits_two(self):
        """D-6b-2 guard: the typed-parsing boundary does not relax the
        envelope identifier rule — uppercase step_id refuses at the envelope
        (exit 2) before any dispatch happens."""
        payload = json.dumps({
            "schema_version": "1.0",
            "step_id": UUID_V4_A.upper(),
            "scope": {"student_scope": UUID_V4_B},
            "data": {"operation": "announce", "declared_token_count": "4"},
        })
        proc = _run(payload, data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 2, f"stdout: {proc.stdout!r}")


class CliAppendDispatchTest(DispatchTestBase):
    """AC-C2: append dispatch — accept exit 0 with a store row; a gate-chain
    reject exits 1 (not 6) with a namespaced tec.write.* code and
    store.jsonl byte-unchanged."""

    def test_append_after_announce_exits_zero_with_store_row(self):
        self.seed_accepted_evidence()
        before_cj = len(self.cj_entries())
        proc = _run(_envelope("append", sense_id=SENSE_ID, item_id="f0000000-e29b-41d4-a716-446655440001",
                              outcome=OUTCOME_OK, feedback_delivered="false"),
                    data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertTrue(out["result"]["code"].startswith("tec.write."),
                        f"code not namespaced: {out['result']['code']!r}")
        self.assertEqual(len(self.cj_entries()), before_cj + 1,
                         "accepted append must journal its CJ computation")
        rows = _read_bytes(self.store_path()).count(b"\n")
        self.assertGreaterEqual(rows, 2, "accepted append must land a store row")

    def test_gate_reject_second_over_capacity_append_exits_one_not_six(self):
        """A gate-chain reject (P5 over-capacity against the announced, full
        step) exits 1 — NOT 6 — with the reject's namespaced tec.write.* code
        and store.jsonl byte-unchanged. Seeded via the landed gates: announce
        declaring ONE slot, then one accepted append; the CLI append of a
        second distinct token trips the count-once checksum guard."""
        store = ScopeStore(self.data_dir, clock=lambda: 10 ** 6)
        result = announce_step(store, UUID_V4_A, UUID_V4_B, purpose_flag=None,
                               declared_token_count=1)
        self.assertTrue(result["accepted"], f"seed announce failed: {result}")
        result = append_token(store, UUID_V4_A, UUID_V4_B, sense_id=SENSE_ID,
                              item_id=ITEM_ID, outcome=OUTCOME_OK,
                              feedback_delivered=True)
        self.assertTrue(result["accepted"], f"seed append failed: {result}")
        before = self.store_bytes()
        proc = _run(_envelope("append", sense_id=SENSE_ID,
                              item_id="f0000000-e29b-41d4-a716-446655440001",
                              outcome="wrong", feedback_delivered="true"),
                    data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 1,
                         f"gate reject must be exit 1, got {proc.returncode}\n"
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        code = out["result"]["code"]
        self.assertTrue(code.startswith("tec.write."),
                        f"reject code not namespaced: {code!r}")
        self.assertNotEqual(code, "tec.write.internal",
                            "a gate reject is NOT an internal failure")
        self.assertEqual(self.store_bytes(), before,
                         "a gate reject leaves store.jsonl byte-unchanged")


class CliReadPathDispatchTest(DispatchTestBase):
    """AC-C3: read-path dispatch — picture/version_token exit 0 over accepted
    evidence; a tampered CJ chain refuses the read with exit 5 and
    tec.read.chain-verify-failed."""

    def test_picture_exit_zero_over_seeded_evidence(self):
        self.seed_accepted_evidence()
        proc = _run(_envelope("picture"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertTrue(out["result"]["code"].startswith("tec.read."),
                        f"code not namespaced: {out['result']['code']!r}")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")

    def test_version_token_exit_zero_over_seeded_evidence(self):
        self.seed_accepted_evidence()
        proc = _run(_envelope("version_token"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertTrue(out["result"]["code"].startswith("tec.read."),
                        f"code not namespaced: {out['result']['code']!r}")

    def test_tampered_chain_refuses_read_exit_five(self):
        self.seed_accepted_evidence()
        lines = _read_bytes(self.cj_path()).splitlines(keepends=True)
        self.assertGreater(len(lines), 0, "seeding must produce a CJ chain")
        target = min(range(len(lines)), key=lambda i: len(lines[i]))
        raw = list(lines[target])
        # Flip one content byte inside the JSON line (inside a quoted value so
        # the line stays JSON-parseable — the digest itself breaks instead).
        quote_positions = [i for i, ch in enumerate(raw) if ch == ord('"')]
        pos = quote_positions[len(quote_positions) // 2]
        ch = raw[pos + 1]
        flipped = ord("^") if chr(ch) != "^" else ord("_")
        raw[pos + 1] = flipped
        lines[target] = bytes(raw)
        with open(self.cj_path(), "wb") as fh:
            fh.write(b"".join(lines))
        proc = _run(_envelope("picture"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 5,
                         f"a broken chain must fail closed at exit 5, got "
                         f"{proc.returncode}\nstdout: {proc.stdout!r}\n"
                         f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertEqual(out["result"]["code"], "tec.read.chain-verify-failed")


class CliExitTableIdentityTest(unittest.TestCase):
    """AC-C4 / D-6b-3: EXIT_CODE_TABLE is the ADR D4 identity table."""

    def test_table_is_adr_d4_identity_for_every_logical_code(self):
        from technician import EXIT_CODE_TABLE
        for k in range(7):
            row = EXIT_CODE_TABLE[k]
            self.assertEqual(set(row.keys()), {"phase0_exit", "code"},
                             f"row {k} lost the frozen table shape")
            self.assertIsInstance(row["phase0_exit"], int)
            self.assertIsInstance(row["code"], str)
            self.assertEqual(row["phase0_exit"], k,
                             f"identity violated: code {k} maps to exit "
                             f"{row['phase0_exit']}")
        self.assertEqual(EXIT_CODE_TABLE[2]["code"], "tec.write.envelope")
        self.assertEqual(EXIT_CODE_TABLE[6]["code"], "tec.write.internal")


class CliUnknownOperationTest(DispatchTestBase):
    """AC-C6: an operation outside the dispatch enum exits 6 with a namespaced
    code and zero traceback."""

    def test_unknown_operation_exits_six_namespaced_no_traceback(self):
        proc = _run(_envelope("frobnicate"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 6,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        code = out["result"]["code"]
        self.assertTrue(code.startswith("tec."), f"non-namespaced code {code!r}")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")
        self.assertMachineJsonNoTraceback(proc)


class CliMissingDataDirTest(DispatchTestBase):
    """AC-C7 / D-6b-5: a write/read operation without ``--data-dir`` fails
    closed at the internal catch-all (exit 6) writing nothing anywhere."""

    def test_write_without_data_dir_exits_six_writes_nothing(self):
        proc = _run(_envelope("announce", declared_token_count="4"))
        self.assertEqual(proc.returncode, 6,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        code = out["result"]["code"]
        self.assertTrue(code.startswith("tec."), f"non-namespaced code {code!r}")
        self.assertMachineJsonNoTraceback(proc)
        for leaked in ("cj.jsonl", "store.jsonl", "announcements.jsonl"):
            self.assertFalse(
                os.path.exists(os.path.join(self.data_dir, leaked)),
                f"missing-data-dir run created {leaked}")
        repo_leak = os.path.join(_repo_root(), "cj.jsonl")
        self.assertFalse(os.path.exists(repo_leak),
                         "no cj.jsonl may ever appear at the repo root")

    def test_read_without_data_dir_exits_six_writes_nothing(self):
        proc = _run(_envelope("picture"))
        self.assertEqual(proc.returncode, 6,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertTrue(out["result"]["code"].startswith("tec."))
        self.assertMachineJsonNoTraceback(proc)
        self.assertFalse(os.path.exists(self.cj_path()))
        self.assertFalse(os.path.exists(self.store_path()))

    def test_echo_without_data_dir_still_works_writes_nothing(self):
        """D-6b-5 backward-compat half: echo needs no directory and must keep
        working with no argv at all, filesystem untouched."""
        proc = _run(_envelope("echo"))
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")
        self.assertFalse(os.path.exists(self.cj_path()))
        self.assertFalse(os.path.exists(self.store_path()))


class CliNoTracebackSweepTest(DispatchTestBase):
    """AC-C9: across accept, gate reject, chain-verify refusal, unknown op and
    missing data-dir — stdout is one parsable JSON object; zero traceback on
    either stream."""

    def test_accept_path_machine_json_clean_streams(self):
        # AC-C9 demands the accept path emit machine JSON with zero traceback.
        # The stub already satisfies stream cleanliness for echo (the allowed
        # regression posture), so this sweep member pins the dispatch outcome:
        # a real announce accepts with exit 0, the gate accept code, and a
        # 64-hex identifier digest — all under clean streams.
        proc = _run(_envelope("announce", declared_token_count="4"),
                    data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 0, f"stderr: {proc.stderr!r}")
        out = json.loads(proc.stdout)
        self.assertEqual(out["result"]["code"], "tec.write.accepted")
        self.assertRegex(out["journal_ref"]["entry_hash"], r"^[0-9a-f]{64}$")
        self.assertMachineJsonNoTraceback(proc)

    def test_gate_reject_machine_json_clean_streams(self):
        store = ScopeStore(self.data_dir, clock=lambda: 10 ** 6)
        result = announce_step(store, UUID_V4_A, UUID_V4_B, purpose_flag=None,
                               declared_token_count=1)
        self.assertTrue(result["accepted"], f"seed announce failed: {result}")
        result = append_token(store, UUID_V4_A, UUID_V4_B, sense_id=SENSE_ID,
                              item_id=ITEM_ID, outcome=OUTCOME_OK,
                              feedback_delivered=True)
        self.assertTrue(result["accepted"], f"seed append failed: {result}")
        proc = _run(_envelope("append", sense_id=SENSE_ID,
                              item_id="f0000000-e29b-41d4-a716-446655440001",
                              outcome="wrong", feedback_delivered="true"),
                    data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 1,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        self.assertMachineJsonNoTraceback(proc)

    def test_chain_refusal_machine_json_clean_streams(self):
        self.seed_accepted_evidence()
        lines = _read_bytes(self.cj_path()).splitlines(keepends=True)
        target = min(range(len(lines)), key=lambda i: len(lines[i]))
        raw = list(lines[target])
        quote_positions = [i for i, ch in enumerate(raw) if ch == ord('"')]
        pos = quote_positions[len(quote_positions) // 2]
        ch = raw[pos + 1]
        raw[pos + 1] = ord("^") if chr(ch) != "^" else ord("_")
        lines[target] = bytes(raw)
        with open(self.cj_path(), "wb") as fh:
            fh.write(b"".join(lines))
        proc = _run(_envelope("picture"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 5,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        self.assertMachineJsonNoTraceback(proc)

    def test_unknown_op_machine_json_clean_streams(self):
        proc = _run(_envelope("frobnicate"), data_dir=self.data_dir)
        self.assertEqual(proc.returncode, 6,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        self.assertMachineJsonNoTraceback(proc)

    def test_missing_data_dir_machine_json_clean_streams(self):
        proc = _run(_envelope("announce", declared_token_count="4"))
        self.assertEqual(proc.returncode, 6,
                         f"stdout: {proc.stdout!r}\nstderr: {proc.stderr!r}")
        self.assertMachineJsonNoTraceback(proc)


if __name__ == "__main__":
    unittest.main()