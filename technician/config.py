"""Config loader for Technician (Phase 0, AC #5).

Spec anchors:
- ADR Decision 3 (SUBJ-003): magnitudes live in config only; zero hardcoded
  values in code; digest addressing via config checksum over canonical
  serialization; params_version resolved against registry at append time —
  pointer integrity validated, never assumed from stdin.
- target-task AC #5: loader reads JSON config (--config); all magnitudes
  externalised.

Public surface (frozen by tests/test_tec_config.py):
- ConfigError           exception on any load/validation failure
- load_config(path)     -> dict (raises ConfigError)
- validate_pointers(ptr_map, config) -> list[{code, message}] error dicts
"""
import json
import re

# Required top-level keys of a Technician config artifact (ADR D3 shape).
_REQUIRED_KEYS = ("formula", "slots", "params", "params_version", "integrity")

# Pointer form key:semver — same alphabet as tec-in-v1 parameters_ptr.
_POINTER_RE = re.compile(r"^[a-z0-9_.\-]+:[0-9]+\.[0-9]+\.[0-9]+$")


class ConfigError(Exception):
    """Raised when a config artifact cannot be loaded or is structurally invalid."""


def load_config(path):
    """Load and structurally validate a JSON config artifact.

    Raises ConfigError on: missing file, unreadable content, invalid JSON,
    non-object top level, or any missing required key. Returns the parsed
    dict on success. Extra keys are tolerated (prose fields such as
    formula_description / params_note ride along harmlessly).
    """
    try:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    except OSError as exc:
        raise ConfigError(f"cannot read config file '{path}': {exc}") from exc

    try:
        doc = json.loads(raw)
    except (json.JSONDecodeError, ValueError) as exc:
        raise ConfigError(f"config file '{path}' is not valid JSON: {exc}") from exc

    if not isinstance(doc, dict):
        raise ConfigError("config top level must be a JSON object")

    missing = [key for key in _REQUIRED_KEYS if key not in doc]
    if missing:
        raise ConfigError(
            "config missing required keys: " + ", ".join(sorted(missing)))

    return doc


def validate_pointers(ptr_map, config):
    """Validate parameter pointers against a loaded config (ADR D3 posture).

    Each pointer value must have the frozen "key:semver" form; the key must
    resolve against the config's declared slots (and/or params registry).
    Never assumes pointer validity from possibly-corrupted stdin.
    Returns a list of {"code", "message"} error dicts ([] == accepted).
    """
    errors = []
    known_keys = set()
    for section in ("slots", "params"):
        block = config.get(section)
        if isinstance(block, dict):
            known_keys.update(block.keys())

    if not isinstance(ptr_map, dict):
        return [{"code": "tec.write.invalid_parameters_ptr",
                 "message": "parameters pointer map must be an object"}]

    for key, value in ptr_map.items():
        if not isinstance(value, str) or not _POINTER_RE.match(value):
            errors.append({
                "code": "tec.write.invalid_parameter_pointer_format",
                "message": f"pointer '{key}' must match key:semver form",
            })
            continue
        target = value.split(":", 1)[0]
        if target not in known_keys:
            errors.append({
                "code": "tec.write.unresolved_parameter_pointer",
                "message": f"pointer target '{target}' does not resolve "
                           "against config slots/params",
            })

    return errors