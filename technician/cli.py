"""CLI entry point for Technician (Phase 0 AC #1/#10 + Phase 6b dispatch).

Spec anchors:
- target-task AC #1/#10 + Key Constraints: `python3 -m technician` reads JSON
  from stdin, writes JSON to stdout, exits with the correct code; no traceback
  ever on stdout/stderr; one process per call (stateless); stdlib only,
  zero-install.
- Phase 6b target-task D-6b-1..D-6b-5 / AC-C1..C9: operation dispatch over
  data["operation"] (echo/announce/append/picture/version_token) onto the
  landed gate and read-path libraries; the process exit equals the library's
  authoritative ``exit_class`` — the CLI never re-derives exit semantics.
- ADR Decision 4 exit-code table: 0 accept / 1 gate reject / 2 envelope
  validation refusal / 3 format-version mismatch / 4 scope / 5 chain /
  6 internal catch-all. The un-stubbed table is the ADR D4 IDENTITY table
  (every logical code k maps to observable exit k); its ``code`` field is the
  generic class code used for CLI-originated refusals — precise per-call
  codes ride the dispatch result and the emitted envelope, not the table.

Public surface (frozen by tests/test_tec_cli.py and tests/
test_tec_cli_dispatch.py):
- EXIT_CODE_TABLE: {int: {"phase0_exit": int, "code": str}} (ADR D4 identity)
- main(argv=None) -> exit code (sys.exit value), never raises
"""
import json
import sys

from technician import gates, readpath
from technician.canon import INPUT_HASH_TAG, hash_payload
from technician.envelope import validate_input, validate_output
from technician.journal import ScopeStore
from technician.version import FORMAT_VERSION, FormatVersionError, \
    check_format_version

# Envelope schema version constant shared by both directions (tec-in-v1 /
# tec-out-v1 both pin const "1.0").
SCHEMA_VERSION = "1.0"

# The closed operation enum dispatched on data["operation"] (D-6b-1). Absent
# or "echo" rides the stateless echo path; anything else outside this enum is
# the internal catch-all.
_OPERATIONS = ("echo", "announce", "append", "picture", "version_token")

# Operations that build a store and may write/read journal artifacts under
# --data-dir (D-6b-5: echo needs no directory and touches nothing on disk).
_STORE_OPS = ("announce", "append", "picture", "version_token")

# Exit-code table (ADR D4, UN-STUBBED in Phase 6b — D-6b-3). phase0_exit is
# the observable process exit for every logical code: the identity table
# (k -> k). Codes 1/3/4/5 carry their generic class codes here; the PRECISE
# per-call code of a dispatched operation rides the library result and the
# emitted envelope, never this table. One outcome = exactly one namespaced
# code.
EXIT_CODE_TABLE = {
    0: {"phase0_exit": 0, "code": "tec.write.accepted"},
    1: {"phase0_exit": 1, "code": "tec.write.rejected"},        # gate-chain reject
    2: {"phase0_exit": 2, "code": "tec.write.envelope"},        # envelope refusal
    3: {"phase0_exit": 3, "code": "tec.write.version-mismatch"},  # format-version
    4: {"phase0_exit": 4, "code": "tec.write.scope-invalid"},   # scope validation
    5: {"phase0_exit": 5, "code": "tec.write.chain-invalid"},   # chain verification
    6: {"phase0_exit": 6, "code": "tec.write.internal"},        # internal catch-all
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
    outside hashes (hash-vs-value rule). No journal side-effects: the echo
    path never constructs a store and writes nothing to disk (D-6b-5).
    """
    identity_digest = _identity_digest(envelope)
    payload = {
        "operation": "echo",
        "step_id_echo": envelope["step_id"],
        "student_scope_echo": envelope["scope"]["student_scope"],
        "input_digest": identity_digest,
        "bundle_version": FORMAT_VERSION["bundle_version"],
        "canon_version": FORMAT_VERSION["canon_version"],
    }
    return _build_output(0, "ok", payload=payload, entry_hash=identity_digest)


def _identity_digest(envelope):
    """The identifier-only journal_ref digest for an envelope (D-6b-4).

    step_id + scope identifiers only via canon INPUT_HASH_TAG (hash-vs-value:
    content never enters); always a 64-hex string.
    """
    return hash_payload(INPUT_HASH_TAG, {
        "step_id": envelope["step_id"],
        "scope": envelope["scope"],
    })


# WIP 3b (target-task impl-run-2026-12-25T00-05-00-1, decided posture): the
# closed set of recognized CLI flag tokens. Both flags live in ONE argv, in
# free order; the scanner below is the single source of their verdicts.
_RECOGNIZED_FLAGS = ("--data-dir", "--authoring-dir")


def _scan_argv_flags(argv):
    """Strict argv scanner for the recognized flag tokens (WIP 3b decided
    posture — ONE verdict for the whole argv, shared by both parsers).

    Returns a dict {flag_token: value_or_None} for a CLEAN argv (each
    recognized flag yields its value, or None when the flag is absent), or
    None when the argv is MALFORMED. Malformed conditions (any of):
    - an unrecognized token starting with ``--`` (unknown flag);
    - a recognized flag repeated (at most one occurrence each);
    - a recognized flag not immediately followed by exactly one value token;
    - a value token that is empty or starts with ``--`` (flag in value slot);
    - a stray non-``--`` token outside any value slot (no positional strays).

    None and [] are CLEAN (no flags, no strays) -> {flag: None for all}.
    Malformed -> None: fail-closed contamination, symmetric across parsers.
    """
    if argv is None:
        return None
    values = {flag: None for flag in _RECOGNIZED_FLAGS}
    tokens = list(argv)
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token.startswith("--"):
            if token not in _RECOGNIZED_FLAGS:
                return None                    # unknown flag -> malformed
            if values[token] is not None:
                return None                    # duplicate flag -> malformed
            if i + 1 >= len(tokens):
                return None                    # trailing flag, no value
            value = tokens[i + 1]
            if not value or value.startswith("--"):
                return None                    # empty or flag-in-value slot
            values[token] = value
            i += 2
            continue
        # Not a flag: only legal inside a value slot, which the loop above
        # already consumes — a non-``--`` token here is a positional stray.
        return None
    return values


def _parse_data_dir(argv):
    """Parse the optional ``--data-dir <path>`` flag (WIP 3b: shared strict
    scanner, target-task impl-run-2026-12-25T00-05-00-1). Both flags coexist
    in one argv in free order; malformed argv (unknown flag, duplicate flag,
    missing value, stray positional, ...) yields None for BOTH parsers — a
    fail-closed direction: operations needing a directory then exit 6 without
    writing anywhere, rather than guessing."""
    verdict = _scan_argv_flags(argv)
    if verdict is None:
        return None
    return verdict["--data-dir"]


def _parse_authoring_dir(argv):
    """Parse the optional ``--authoring-dir <path>`` flag (WIP 3b: shared
    strict scanner — the piggyback sweep's course authoring region, target-
    task impl-run-2026-12-25T00-05-00-1). Sibling of ``_parse_data_dir``
    over the SAME single verdict: malformed argv -> None means NO sweep and
    zero side effects, rather than guessing."""
    verdict = _scan_argv_flags(argv)
    if verdict is None:
        return None
    return verdict["--authoring-dir"]


def _typed_int(value):
    """Trusted-boundary typed parse (D-6b-2): digit-string -> int; absent or
    non-digit -> None. Bools are never strings here (the envelope admits only
    strings), so no bool carve-out is needed."""
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


def _dispatch(envelope, data_dir, authoring_dir=None):
    """Dispatch one validated envelope onto the landed libraries (D-6b-1).

    Returns ``(exit_value, out_envelope)`` where exit_value is the library's
    authoritative exit class (forwarded verbatim, never re-derived) and the
    envelope carries the precise namespaced library code. A missing
    --data-dir for a store operation, or an unknown operation string, fails
    closed at the internal catch-all WITHOUT constructing a store (no
    filesystem growth anywhere; D-6b-5 / AC-C7).

    Follow-up obligation 1 (target-task impl-run-2026-12-24T22-14-15-1):
    when ``authoring_dir`` is not None and the operation is store-class
    (announce/append/picture/version_token — NEVER echo), the lazy
    auto-discard sweep ``batch.sweep_abandoned`` runs over the course
    authoring region BEFORE the primary operation. The sweep is fail-soft
    (SUBJ-004): ANY exception inside it is swallowed and the result is
    ignored — the primary operation's exit and output are bit-identical to
    the no-sweep path. ``None`` (flag absent or malformed) means NO sweep and
    zero side effects. The batch import is lazy inside the hook to avoid any
    import-cycle coupling (batch.py is the batch surface's home; cli.py
    stays import-light at module level).
    """
    data = envelope["data"]
    operation = data.get("operation")
    if operation is None or operation == "echo":
        out = _accepted_output(envelope)
        return 0, out

    if operation not in _OPERATIONS or data_dir is None:
        # Unknown operation OR a write/read operation with no directory:
        # namespaced internal catch-all, NO store constructed, zero writes.
        return 6, _build_output(6, "rejected",
                                entry_hash=_identity_digest(envelope))

    # Piggyback sweep hook (SUBJ-004 fail-soft): store-class operation with
    # a caller-supplied authoring region — sweep the staging subtree before
    # the primary operation. course_id is a label only (the CRJ chain path is
    # region-local and no event body carries it), so None is passed; config
    # is None (the landed sentinel posture governs — no config plumbing here).
    if authoring_dir is not None and operation in _STORE_OPS:
        try:
            from technician import batch as _batch
            _batch.sweep_abandoned(authoring_dir, None, None)
        except Exception:  # noqa: BLE001 — SUBJ-004 fail-soft: any sweep
            pass          # fault is swallowed; the primary path is untouched

    store = ScopeStore(data_dir)  # default clock, default namespace map
    student_scope = envelope["scope"]["student_scope"]
    step_id = envelope["step_id"]

    if operation == "announce":
        purpose_flag = data.get("purpose_flag")
        if purpose_flag == "":
            purpose_flag = None
        res = gates.announce_step(store, step_id, student_scope,
                                  purpose_flag=purpose_flag,
                                  declared_token_count=(
                                      _typed_int(data.get(
                                          "declared_token_count"))))
    elif operation == "append":
        res = gates.append_token(
            store, step_id, student_scope,
            sense_id=data.get("sense_id"), item_id=data.get("item_id"),
            outcome=data.get("outcome"),
            feedback_delivered=(data.get("feedback_delivered") == "true"))
    elif operation == "picture":
        # Ordinary fresh read — the CLI presents no version_token (the layered
        # stale/abort state machine belongs to the library oracle, not here).
        res = readpath.read_picture(store)
    else:  # "version_token"
        res = readpath.derive_version_token(store)

    return _forward(res, envelope)


def _forward(res, envelope):
    """Resolve a library result into (process exit, emitted envelope).

    Forwarding rules (target-task AC-C1..C3, prompt rule 5):
    - the process exit is res["exit_class"] — forwarded, never re-derived;
      the exception is derive_version_token's ACCEPT dict, which carries no
      exit_class key (only its refusals go through _result): that case
      resolves through readpath.EXIT_CLASS like its refusals do.
    - the envelope result.code is the precise namespaced library code.
    - result.status is "ok" when the exit class is 0, else "rejected".
    - journal_ref.entry_hash is a 64-hex identifier digest: the gate result's
      own entry_hash when it supplies one, otherwise the identifier-only
      digest over step_id + scope (read-path results have none). Content and
      None never enter.
    Defense in depth (full output validation restored): the assembled
    envelope is passed through validate_output before emission; any error
    collapses to exit 6 with the internal catch-all shape. The sealed
    schemas' code pattern admits hyphens ([a-z0-9_.-] tail), so precise
    hyphen-bearing library codes traverse validation and forward verbatim —
    no schema-vs-library mismatch remains.
    """
    exit_class = res.get("exit_class")
    if exit_class is None:
        # derive_version_token accept path: resolve through the module-level
        # closed read-path table (same mapping its refusals use).
        exit_class = readpath.EXIT_CLASS.get(res.get("code"), 6)
    try:
        exit_class = int(exit_class)
    except (TypeError, ValueError):
        return 6, _build_output(6, "rejected",
                                entry_hash=_identity_digest(envelope))

    code = res.get("code")
    status = "ok" if exit_class == 0 else "rejected"

    entry_hash = res.get("entry_hash")
    if not (isinstance(entry_hash, str) and len(entry_hash) == 64
            and all(c in "0123456789abcdef" for c in entry_hash)):
        entry_hash = _identity_digest(envelope)

    out = {
        "schema_version": SCHEMA_VERSION,
        "result": {"status": status, "code": code},
        "journal_ref": {"entry_hash": entry_hash},
    }
    # Full output validation governs emission: a sound envelope forwards at
    # its own exit class; anything validate_output refuses collapses to the
    # internal catch-all shape (same posture as every other CLI failure).
    if not validate_output(out):
        return exit_class, out
    return 6, _build_output(6, "rejected",
                            entry_hash=_identity_digest(envelope))


def _invoke(payload_text, argv=None):
    """Core invocation logic. Returns (exit_value, output_dict).

    Order follows contract §4: startup format-version check before scope
    resolution, then transport parse, then envelope validation, then compute/
    dispatch (Phase 6b). An unexpected fault during dispatch resolves to the
    internal catch-all shape (defense in depth against a torn dispatch AFTER
    some library side effect already landed — the exit reports the fault,
    the envelopes record what happened).
    """
    # Startup format-version check (contract §4). The bundle's own pinned pair
    # is verified here; an external observed pair arrives with the journal
    # subsystem. Mismatch maps to code 3.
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

    # Operation dispatch onto the landed libraries (Phase 6b, D-6b-1). The
    # optional --authoring-dir flag (follow-up obligation 1) is parsed here
    # and forwarded as the sweep's region: malformed/absent -> None -> the
    # dispatch runs the NO-sweep path (bit-identical to today).
    try:
        exit_value, out = _dispatch(envelope, _parse_data_dir(argv),
                                    authoring_dir=_parse_authoring_dir(argv))
    except Exception:  # noqa: BLE001 — torn-dispatch posture: never raise
        return 6, _build_output(6, "rejected",
                                entry_hash=_identity_digest(envelope))

    return exit_value, out


def main(argv=None):
    """Entry point for `python3 -m technician`. Never lets exceptions escape.

    ``argv`` defaults to ``sys.argv[1:]``; the only parsed flag is
    ``--data-dir <path>`` (target-task pre-approval). Any unexpected failure
    maps to exit 6 (internal catch-all) with the namespaced tec.write.internal
    code and zero traceback on stdout/stderr.
    """
    if argv is None:
        try:
            argv = sys.argv[1:]
        except Exception:  # noqa: BLE001 — argv unreadable: behave as no flags
            argv = []
    if not isinstance(argv, (list, tuple)):
        argv = list(argv) if isinstance(argv, (str, bytes)) else []
    argv = [arg for arg in argv if isinstance(arg, str)]

    try:
        payload_text = sys.stdin.read()
    except Exception:  # noqa: BLE001
        payload_text = ""

    try:
        exit_value, out = _invoke(payload_text, argv=argv)
    except Exception:  # noqa: BLE001
        exit_value, out = 6, _build_output(6, "rejected")

    try:
        sys.stdout.write(json.dumps(out, separators=(",", ":"),
                                    ensure_ascii=True))
        sys.stdout.flush()
    except Exception:  # noqa: BLE001 — stdout unwritable: still coded exit
        pass

    return exit_value


if __name__ == "__main__":
    sys.exit(main())