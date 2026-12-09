"""Behavioral tests for Technician config loading (Phase 0, AC #5).

Spec anchors:
- ADR Decision 3 (SUBJ-003): declarative decay placeholder, zero valued
  literals; magnitudes live in config only; digest addressing via config
  checksum over canonical serialization; params_version resolved against
  registry at append time.
- technician-impl-decisions/config/decay.placeholder.json (reference shape).
- target-task AC #5: config loader reads JSON from --config flag; all
  magnitudes externalised; zero hardcoded magnitudes in code.

Loader interface frozen by this suite:
- load_config(path) -> dict   (raises ConfigError on any failure)
- technician.ConfigError      exception type
- Required top-level keys: formula, slots, params, params_version, integrity
- validate_pointers(pointers_dict, config) -> list of error dicts
    pointers map key -> "key:semver" string per tec-in-v1 parameters_ptr rules
"""
import json
import os
import tempfile
import unittest

from technician import ConfigError, canon_json, load_config, validate_pointers

MINIMAL_CONFIG = {
    "formula": "power_law_v1",
    "slots": {
        "decay_rate": {"bound_ref": "retention-dynamics §7"},
    },
    "params": {},
    "params_version": "0.0.0",
    "integrity": {"digest_addressing": "config checksum over canonical serialization"},
}


def _write_tmp(content, name="config.json"):
    d = tempfile.mkdtemp(prefix="tec-cfg-")
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as fh:
        if isinstance(content, str):
            fh.write(content)
        else:
            json.dump(content, fh)
    return path


class LoadConfigHappyPathTest(unittest.TestCase):

    def test_valid_config_loaded(self):
        cfg = load_config(_write_tmp(MINIMAL_CONFIG))
        self.assertEqual(cfg["formula"], "power_law_v1")
        self.assertEqual(cfg["params_version"], "0.0.0")
        self.assertIn("slots", cfg)

    def test_shipped_placeholder_config_is_loadable(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shipped = os.path.join(root, "technician-impl-decisions", "config",
                               "decay.placeholder.json")
        if not os.path.isfile(shipped):
            # Fallback: some worktrees resolve decisions dir one level up.
            alt = os.path.join(os.path.dirname(root), "technician-impl-decisions",
                               "config", "decay.placeholder.json")
            if os.path.isfile(alt):
                shipped = alt
        cfg = load_config(shipped)
        self.assertEqual(cfg["params_version"], "0.0.0")
        # Normative sentence (ADR D3): the placeholder ships unvalued.
        self.assertEqual(cfg["params"], {})


class LoadConfigFailureTest(unittest.TestCase):

    def test_file_not_found_raises(self):
        missing = os.path.join(tempfile.gettempdir(), "no-such-tec-config-9x.json")
        with self.assertRaises(ConfigError):
            load_config(missing)

    def test_invalid_json_raises(self):
        path = _write_tmp("{not valid json,,}")
        with self.assertRaises(ConfigError):
            load_config(path)

    def test_top_level_array_raises(self):
        path = _write_tmp("[1, 2, 3]")
        with self.assertRaises(ConfigError):
            load_config(path)

    def test_missing_required_keys_raise(self):
        for key in ("formula", "slots", "params", "params_version", "integrity"):
            cfg = {k: v for k, v in MINIMAL_CONFIG.items() if k != key}
            path = _write_tmp(cfg)
            with self.assertRaises(ConfigError,
                                   msg=f"config loaded without required '{key}'"):
                load_config(path)

    def test_empty_object_raises(self):
        path = _write_tmp({})
        with self.assertRaises(ConfigError):
            load_config(path)


class MagnitudesExternalisedTest(unittest.TestCase):
    """AC #5 / ADR D3: no valued constants in spec-adjacent artifacts."""

    def test_placeholder_has_no_valued_constants(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        shipped = os.path.join(root, "technician-impl-decisions", "config",
                               "decay.placeholder.json")
        if not os.path.isfile(shipped):
            alt = os.path.join(os.path.dirname(root), "technician-impl-decisions",
                               "config", "decay.placeholder.json")
            if os.path.isfile(alt):
                shipped = alt
        with open(shipped, encoding="utf-8") as fh:
            doc = json.load(fh)
        # params must be empty — values are inherited by pointer post-pilot.
        self.assertEqual(doc["params"], {})

    def test_minimal_config_roundtrips_through_canon(self):
        # Digest addressing needs stable bytes: canonical form is deterministic.
        a = canon_json(MINIMAL_CONFIG)
        b = canon_json(json.loads(json.dumps(MINIMAL_CONFIG)))
        self.assertEqual(a, b)


class DigestAddressingTest(unittest.TestCase):

    def test_same_config_same_checksum(self):
        c1 = canon_json(load_config(_write_tmp(MINIMAL_CONFIG)))
        c2 = canon_json(load_config(_write_tmp(MINIMAL_CONFIG)))
        self.assertEqual(c1, c2)

    def test_different_config_different_checksum(self):
        other = dict(MINIMAL_CONFIG, params_version="1.2.3")
        d1 = canon_json(load_config(_write_tmp(MINIMAL_CONFIG)))
        d2 = canon_json(load_config(_write_tmp(other)))
        self.assertNotEqual(d1, d2)


class PointerValidationTest(unittest.TestCase):
    """params_version resolution: pointers validated, never assumed (ADR D3)."""

    def setUp(self):
        self.cfg = load_config(_write_tmp(MINIMAL_CONFIG))

    def test_valid_pointer_accepted(self):
        errors = validate_pointers({"decay_rate": "decay_rate:1.0.0"}, self.cfg)
        self.assertEqual(errors, [])

    def test_pointer_with_unknown_key_rejected(self):
        errors = validate_pointers({"nope": "nope:1.0.0"}, self.cfg)
        self.assertTrue(errors)

    def test_pointer_bad_semver_rejected(self):
        errors = validate_pointers({"decay_rate": "decay_rate:abc"}, self.cfg)
        self.assertTrue(errors)

    def test_error_shape_is_code_message(self):
        errors = validate_pointers({"nope": "nope:1.0.0"}, self.cfg)
        for err in errors:
            self.assertIsInstance(err, dict)
            self.assertRegex(err["code"], r"^tec\.")


if __name__ == "__main__":
    unittest.main()