"""CLI entry point for Technician (Phase 0, AC #1/#10).

Spec anchors:
- target-task AC #1/#10 + Key Constraints: `python3 -m technician` reads JSON
  from stdin, writes JSON to stdout, exits with the correct code; no traceback
  ever on stdout/stderr; one process per call (stateless); stdlib only,
  zero-install.
- ADR Decision 4 exit-code table: 0 accept / 1 gate reject / 2 envelope
  validation refusal / 3 format-version mismatch / 4 scope / 5 chain /
  6 internal catch-all. Phase 0 implements code 2 only; codes 1/3/4/5 are
  NotImplemented stubs mapped to exit 6 with namespaced code tec.write.internal.

Public surface (frozen by tests/test_tec_cli.py):
- EXIT_CODE_TABLE: {int: {"phase0_exit": int, "code": str}}
- main() -> exit code (sys.exit value), never raises
"""
import json
import sys

from technician.canon import INPUT_HASH_TAG, hash_payload
from technician.envelope import validate_input, validate_output
from technician.version import FORMAT_VERSION, FormatVersionError, \
    check_format_version

# Envelope schema version constant shared by both directions (tec-in-v1 /
# tec-out-v1 both pin const "1.0").
SCHEMA_VERSION = "1.0"

# Exit-code table (ADR D4). phase0_exit is the observable process exit in
# Phase 0; codes whose subsystems do not exist yet are stubbed to 6 with the
# generic internal-error code. One outcome = exactly one namespaced code.
EXIT_CODE_TABLE = {
    0: {"phase0_exit": 0, "code": "tec.write.accepted"},
    1: {"phase0_exit": 6, "code": "tec.write.internal"},   # gate-chain reject (stub)
    2: {"phase0_exit": 2, "code": "tec.write.envelope"},   # envelope refusal (implemented)
    3: {"phase0_exit": 6, "code": "tec.write.internal"},   # format-version (stub)
    4: {"phase0_exit": 6, "code": "tec.write.internal"},   # scope validation (stub)
    5: {"phase0_exit": 6, "code": "tec.write.internal"},   # chain verification (stub)
    6: {"phase0_exit": 6, "code": "tec.write.internal"},   # internal catch-all
}


def _build_output(logical_code, status, payload=None, entry_hash="0" * 64):
    """Assemble a tec-out-v1 shaped envelope dict."""
    result = {"status": status, "code": EXIT_CODE_TABLE[logical_code]["code"]}
    if payload is not None:
        result["payload"] = payload
    return {
        "schema_version": SCHEMA_VERSION,
        "result": result,
        "journal_ref": {"entry_hash": entry_hash},
    }


def _accepted_output(envelope):
    """Deterministic tec-out-v1 envelope for a validated input (echo path).

    Identifier/structural fields only enter the digest — raw content stays
    outside hashes (hash-vs-value rule). No journal side-effects: CJ lands in
    Phase 2; storage adapters are prepared but unused until then.
    """
    identity_digest = hash_payload(INPUT_HASH_TAG, {
        "step_id": envelope["step_id"],
        "scope": envelope["scope"],
    })
    payload = {
        "operation": "echo",
        "step_id_echo": envelope["step_id"],
        "student_scope_echo": envelope["scope"]["student_scope"],
        "input_digest": identity_digest,
        "bundle_version": FORMAT_VERSION["bundle_version"],
        "canon_version": FORMAT_VERSION["canon_version"],
    }
    return _build_output(0, "ok", payload=payload, entry_hash=identity_digest)


def _invoke(payload_text):
    """Core invocation logic. Returns (logical_code, output_dict).

    Order follows contract §4: startup format-version check before scope
    resolution, then transport parse, then envelope validation, then compute.
    """
    # Startup format-version check (contract §4). Phase 0 verifies the
    # bundle's own pinned pair; an external observed pair arrives with the
    # journal subsystem. Mismatch maps to code 3 (stubbed to exit 6).
    try:
        check_format_version(dict(FORMAT_VERSION))
    except FormatVersionError:
        return 3, _build_output(3, "rejected")

    # Transport: JSON stdin. Malformed or empty input collapses to envelope
    # refusal (code 2) — free text has no legal destination.
    try:
        envelope = json.loads(payload_text)
    except (json.JSONDecodeError, ValueError):
        return 2, _build_output(2, "rejected")

    if not isinstance(envelope, dict):
        return 2, _build_output(2, "rejected")

    # Envelope validation (tec-in-v1 structural mirror, hand-rolled).
    if validate_input(envelope):
        return 2, _build_output(2, "rejected")

    # Compute the accepted response; defense in depth validates the outgoing
    # envelope against tec-out-v1 before emission.
    out = _accepted_output(envelope)
    if validate_output(out):
        return 6, _build_output(6, "rejected")
    return 0, out


def main(argv=None):
    """Entry point for `python3 -m technician`. Never lets exceptions escape.

    Any unexpected failure maps to exit 6 (internal catch-all) with the
    namespaced tec.write.internal code and zero traceback on stdout/stderr.
    """
    try:
        payload_text = sys.stdin.read()
    except Exception:
        payload_text = ""

    try:
        logical_code, out = _invoke(payload_text)
    except Exception:
        logical_code, out = 6, _build_output(6, "rejected")

    try:
        sys.stdout.write(json.dumps(out, separators=(",", ":"),
                                    ensure_ascii=True))
        sys.stdout.flush()
    except Exception:
        pass  # stdout unwritable — still exit with the coded value

    return EXIT_CODE_TABLE[logical_code]["phase0_exit"]


if __name__ == "__main__":
    sys.exit(main())