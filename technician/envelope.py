"""Hand-rolled envelope validators for Technician (Phase 0, AC #9/#11).

Spec anchors:
- technician-impl-decisions/schemas/tec-in-v1.schema.json   (request envelope)
- technician-impl-decisions/schemas/tec-out-v1.schema.json  (response envelope)
- ADR Decision 4 (SUBJ-004): additionalProperties:false everywhere, const
  schema_version, 128-char caps, namespaced reason codes.
- ADR Decision 5 (SUBJ-005): UUID v4 lowercase anchored regex, whole-reject.

Stdlib only — no jsonschema dependency. Each validator returns a list of
error dicts {"code": str, "message": str}; an empty list means accepted.
Codes are namespaced (tec.write.* for input refusals, tec.read.* for output
defense-in-depth) per journal-model §3 registration. Validators are pure:
they never mutate the input object.
"""
import re

# Canonical UUID v4, lowercase, max 36 chars (ADR Decision 5). Applied before
# any hashing/filename/SQL-key use; whole-reject on mismatch (never sanitized).
UUID_V4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")

# Config pointer form key:semver (tec-in-v1 parameters_ptr rule).
POINTER_RE = re.compile(r"^[a-z0-9_.\-]+:[0-9]+\.[0-9]+\.[0-9]+$")

# Namespaced reason-code patterns ($defs of both schemas): registered prefix
# alternation + tail alphabet [a-z0-9_.-] — hyphen allowed in the tail
# (landed-library codes carry hyphens, e.g. tec.read.chain-verify-failed);
# the prefix alternation itself stays unchanged.
NAMESPACED_CODE_RE = re.compile(
    r"^(tec\.(write|read)\.|mat\.round\.|prof\.voc\.)[a-z0-9_.-]+$")

SCHEMA_VERSION_CONST = "1.0"

MAX_FREE_STRING = 128  # cap from schemas ("maxLength": 128), structural bound

_INPUT_TOP_KEYS = frozenset(
    ("schema_version", "step_id", "scope", "parameters_ptr", "data"))
_INPUT_REQUIRED_KEYS = ("schema_version", "step_id", "scope", "data")


def _err(code, message):
    return {"code": code, "message": message}


def _check_uuid_v4(value, field_code, field_label):
    """Whole-reject identifier check: string, <=36 chars, canonical UUID v4."""
    if not isinstance(value, str):
        return [_err(field_code, f"{field_label} must be a string")]
    if len(value) > 36 or not UUID_V4_RE.match(value):
        return [_err(field_code,
                     f"{field_label} must be lowercase canonical UUID v4")]
    return []


def validate_input(obj):
    """Validate a tec-in-v1 request envelope. Returns [] when accepted.

    Checks mirror tec-in-v1.schema.json structurally:
    - top level and scope are closed objects (additionalProperties: false);
    - schema_version const "1.0";
    - step_id / scope.student_scope UUID v4 whole-reject;
    - data values: closed-enum string (<=128 chars) or pointer object;
    - parameters_ptr values: "key:semver" pointer strings.
    """
    if not isinstance(obj, dict):
        return [_err("tec.write.envelope_not_object",
                     "envelope must be a JSON object")]

    errors = []

    # Closed top level (additionalProperties: false).
    for key in obj:
        if key not in _INPUT_TOP_KEYS:
            errors.append(_err("tec.write.unknown_field",
                               f"unknown top-level field '{key}'"))

    # Required members.
    for key in _INPUT_REQUIRED_KEYS:
        if key not in obj:
            errors.append(_err("tec.write.missing_field",
                               f"missing required field '{key}'"))
    if errors:
        return errors

    # schema_version const.
    sv = obj["schema_version"]
    if not isinstance(sv, str) or sv != SCHEMA_VERSION_CONST:
        errors.append(_err("tec.write.schema_version_unsupported",
                           "schema_version must equal '1.0'"))

    # step_id identifier (whole-reject).
    errors.extend(_check_uuid_v4(obj["step_id"],
                                 "tec.write.invalid_step_id", "step_id"))

    # Scope block: closed object, exactly one student_scope UUID v4.
    scope = obj["scope"]
    if not isinstance(scope, dict):
        errors.append(_err("tec.write.invalid_scope", "scope must be an object"))
    else:
        for key in scope:
            if key != "student_scope":
                errors.append(_err("tec.write.unknown_scope_field",
                                   f"unknown scope field '{key}'"))
        if "student_scope" not in scope:
            errors.append(_err("tec.write.missing_scope_field",
                               "scope.student_scope is required"))
        else:
            errors.extend(_check_uuid_v4(
                scope["student_scope"],
                "tec.write.invalid_student_scope", "scope.student_scope"))

    # data: operation-specific payload; every value is a closed-enum string
    # (<=128 chars) or a pointer object. Numbers/arrays/null have no legal
    # destination (hash-vs-value posture).
    data = obj["data"]
    if not isinstance(data, dict):
        errors.append(_err("tec.write.invalid_data", "data must be an object"))
    else:
        for key, value in data.items():
            if isinstance(value, str):
                if len(value) > MAX_FREE_STRING:
                    errors.append(
                        _err("tec.write.data_string_too_long",
                             f"data['{key}'] exceeds 128 characters"))
            elif isinstance(value, dict):
                pass  # pointer object — legal destination
            else:
                errors.append(
                    _err("tec.write.invalid_data_value",
                         f"data['{key}'] must be a string or pointer object"))

    # parameters_ptr: optional; every value is a "key:semver" pointer string.
    # The schema's additionalProperties pattern applies to values only; key
    # names are unconstrained at envelope level (resolution happens against
    # the config registry, see technician.config.validate_pointers).
    if "parameters_ptr" in obj:
        ptr = obj["parameters_ptr"]
        if not isinstance(ptr, dict):
            errors.append(_err("tec.write.invalid_parameters_ptr",
                               "parameters_ptr must be an object"))
        else:
            for key, value in ptr.items():
                if not isinstance(value, str) or not POINTER_RE.match(value):
                    errors.append(
                        _err("tec.write.invalid_parameter_pointer",
                             f"parameters_ptr['{key}'] must match key:semver"))

    return errors


_OUTPUT_TOP_KEYS = frozenset(("schema_version", "result", "journal_ref"))
_OUTPUT_RESULT_KEYS = frozenset(("status", "code", "payload"))
_STATUS_ENUM = ("ok", "rejected")


def validate_output(obj):
    """Validate a tec-out-v1 response envelope (defense in depth).

    Structural mirror of tec-out-v1.schema.json: closed objects, schema_version
    const, result.status enum, namespaced result.code, journal_ref.entry_hash
    as 64-char lowercase hex.
    """
    if not isinstance(obj, dict):
        return [_err("tec.read.output_not_object",
                     "output envelope must be a JSON object")]

    errors = []

    for key in obj:
        if key not in _OUTPUT_TOP_KEYS:
            errors.append(_err("tec.read.unknown_field",
                               f"unknown top-level field '{key}'"))

    for key in _OUTPUT_TOP_KEYS:
        if key not in obj:
            errors.append(_err("tec.read.missing_field",
                               f"missing required field '{key}'"))
    if errors:
        return errors

    sv = obj["schema_version"]
    if not isinstance(sv, str) or sv != SCHEMA_VERSION_CONST:
        errors.append(_err("tec.read.schema_version_unsupported",
                           "schema_version must equal '1.0'"))

    # result block.
    result = obj["result"]
    if not isinstance(result, dict):
        errors.append(_err("tec.read.invalid_result",
                           "result must be an object"))
    else:
        for key in result:
            if key not in _OUTPUT_RESULT_KEYS:
                errors.append(_err("tec.read.unknown_result_field",
                                   f"unknown result field '{key}'"))
        status = result.get("status")
        if not isinstance(status, str) or status not in _STATUS_ENUM:
            errors.append(_err("tec.read.invalid_status",
                               "result.status must be 'ok' or 'rejected'"))
        code = result.get("code")
        if not isinstance(code, str) or not NAMESPACED_CODE_RE.match(code):
            errors.append(_err("tec.read.unnamespaced_code",
                               "result.code must carry a registered namespace"))
        if "payload" in result:
            payload = result["payload"]
            if not isinstance(payload, dict):
                errors.append(_err("tec.read.invalid_payload",
                                   "result.payload must be an object"))
            else:
                for key, value in payload.items():
                    if isinstance(value, str):
                        if len(value) > MAX_FREE_STRING:
                            errors.append(
                                _err("tec.read.payload_string_too_long",
                                     f"result.payload['{key}'] exceeds "
                                     "128 characters"))
                    elif isinstance(value, bool) or not isinstance(
                            value, (int, float, list)):
                        errors.append(
                            _err("tec.read.invalid_payload_value",
                                 f"result.payload['{key}'] must be a string, "
                                 "number or string array"))
                    elif isinstance(value, list) and not all(
                            isinstance(item, str) for item in value):
                        errors.append(
                            _err("tec.read.invalid_payload_value",
                                 f"result.payload['{key}'] array items must "
                                 "be strings"))

    # journal_ref block.
    ref = obj["journal_ref"]
    if not isinstance(ref, dict):
        errors.append(_err("tec.read.invalid_journal_ref",
                           "journal_ref must be an object"))
    else:
        for key in ref:
            if key not in ("entry_hash", "replay_of"):
                errors.append(_err("tec.read.unknown_journal_ref_field",
                                   f"unknown journal_ref field '{key}'"))
        # entry_hash is required and must be valid hex-64.
        if "entry_hash" not in ref:
            errors.append(_err("tec.read.missing_entry_hash",
                               "journal_ref.entry_hash is required"))
        else:
            value = ref["entry_hash"]
            if (not isinstance(value, str) or not re.match(r"^[0-9a-f]{64}$", value)):
                errors.append(_err("tec.read.invalid_entry_hash",
                                   "journal_ref.entry_hash must be 64-char "
                                   "lowercase hex"))

        # replay_of is optional but must be valid when present.
        if "replay_of" in ref:
            value = ref["replay_of"]
            if (not isinstance(value, str) or not re.match(r"^[0-9a-f]{64}$", value)):
                errors.append(_err("tec.read.invalid_replay_of",
                                   "journal_ref.replay_of must be 64-char "
                                   "lowercase hex"))

    return errors