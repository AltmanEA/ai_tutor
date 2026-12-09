"""Behavioral tests for Technician envelope validation (Phase 0, AC #9, #11).

Spec anchors:
- technician-impl-decisions/schemas/tec-in-v1.schema.json  (request envelope)
- technician-impl-decisions/schemas/tec-out-v1.schema.json (response envelope)
- ADR Decision 4 (SUBJ-004): additionalProperties:false everywhere, const
  schema_version, 128-char caps, namespaced reason codes, UUID v4 identifiers.
- ADR Decision 5 (SUBJ-005): UUID v4 lowercase, anchored regex, whole-reject.

Validator interface frozen by this suite:
- validate_input(obj)  -> list of error dicts [{"code": str, "message": str}, ...]
                          (empty list == accepted)
- validate_output(obj) -> list of error dicts (same shape; defense in depth)
- Both hand-rolled (stdlib only, no jsonschema — AC #9 constraint).
Error messages must carry no free text beyond structural descriptions; the
CLI maps any non-empty result to exit 2.
"""
import copy
import unittest

from technician import validate_input, validate_output

UUID_V4_A = "550e8400-e29b-41d4-a716-446655440000"
UUID_V4_B = "123e4567-e89b-42d3-b456-426614187654"
SCHEMA_VERSION = "1.0"


def _valid_input(**overrides):
    base = {
        "schema_version": SCHEMA_VERSION,
        "step_id": UUID_V4_A,
        "scope": {"student_scope": UUID_V4_B},
        "data": {},
    }
    base.update(overrides)
    return base


def _error_codes(errors):
    return [e["code"] for e in errors]


class InputEnvelopeHappyPathTest(unittest.TestCase):

    def test_minimal_valid_envelope_accepted(self):
        self.assertEqual(validate_input(_valid_input()), [])

    def test_data_with_string_fields_accepted(self):
        env = _valid_input(data={"operation": "progress_write",
                                  "rule_id": "gate-chain-3"})
        self.assertEqual(validate_input(env), [])

    def test_data_accepts_pointer_object(self):
        # Edge case from target-task: data containing a pointer object.
        env = _valid_input(data={
            "param_ref": {"key": "decay_rate", "version": "1.0.0"},
        })
        self.assertEqual(validate_input(env), [])

    def test_parameters_ptr_valid_key_semver_accepted(self):
        env = _valid_input(parameters_ptr={"retention": "decay_rate:1.0.0",
                                           "floor": "clamp_floor:2.3.11"})
        self.assertEqual(validate_input(env), [])

    def test_full_envelope_with_all_optional_fields(self):
        env = _valid_input(
            parameters_ptr={"a_b.c-d": "x:1.0.0"},
            data={"op": "announcement", "note_id": "n1"},
        )
        self.assertEqual(validate_input(env), [])


class InputEnvelopeMissingFieldTest(unittest.TestCase):

    def test_missing_schema_version_rejected(self):
        env = _valid_input()
        del env["schema_version"]
        self.assertTrue(validate_input(env))

    def test_missing_step_id_rejected(self):
        env = _valid_input()
        del env["step_id"]
        self.assertTrue(validate_input(env))

    def test_missing_scope_rejected(self):
        env = _valid_input()
        del env["scope"]
        self.assertTrue(validate_input(env))

    def test_missing_data_rejected(self):
        env = _valid_input()
        del env["data"]
        self.assertTrue(validate_input(env))

    def test_empty_object_rejected(self):
        self.assertTrue(validate_input({}))

    def test_scope_missing_student_scope_rejected(self):
        env = _valid_input(scope={})
        self.assertTrue(validate_input(env))


class InputEnvelopeAdditionalPropertiesTest(unittest.TestCase):

    def test_extra_top_level_field_rejected(self):
        env = _valid_input()
        env["extra"] = "not-allowed"
        self.assertTrue(validate_input(env))

    def test_extra_scope_field_rejected(self):
        env = _valid_input()
        env["scope"]["teacher_scope"] = UUID_V4_B
        self.assertTrue(validate_input(env))


class InputEnvelopeSchemaVersionTest(unittest.TestCase):

    def test_wrong_schema_version_rejected(self):
        for bad in ("1.1", "2.0", "", "1"):
            env = _valid_input(schema_version=bad)
            self.assertTrue(validate_input(env), f"accepted schema_version={bad!r}")

    def test_non_string_schema_version_rejected(self):
        env = _valid_input(schema_version=1.0)
        self.assertTrue(validate_input(env))


class InputEnvelopeIdentifierTest(unittest.TestCase):

    def test_step_id_v1_uuid_rejected(self):
        env = _valid_input(step_id="550e8400-e29b-11d4-a716-446655440000")
        self.assertTrue(validate_input(env))

    def test_step_id_uppercase_v4_rejected_whole_reject(self):
        upper = UUID_V4_A.upper()
        env = _valid_input(step_id=upper)
        errors = validate_input(env)
        self.assertTrue(errors)

    def test_step_id_not_a_uuid_rejected(self):
        for bad in ("step-001", "", "550e8400-e29b-41d4-a716-44665544000",
                    "550e8400e29b41d4a716446655440000",
                    "gggg8400-e29b-41d4-a716-446655440000"):
            env = _valid_input(step_id=bad)
            self.assertTrue(validate_input(env), f"accepted step_id={bad!r}")

    def test_step_id_v4_wrong_variant_nibble_rejected(self):
        # variant nibble must be [89ab]; 'c'..'f' are invalid.
        env = _valid_input(step_id="550e8400-e29b-41d4-c716-446655440000")
        self.assertTrue(validate_input(env))

    def test_student_scope_v1_uuid_rejected(self):
        env = _valid_input(scope={"student_scope":
                                  "123e4567-e89b-12d3-a456-426614174000"})
        self.assertTrue(validate_input(env))

    def test_student_scope_uppercase_rejected(self):
        env = _valid_input(scope={"student_scope": UUID_V4_B.upper()})
        self.assertTrue(validate_input(env))

    def test_student_scope_non_uuid_rejected(self):
        env = _valid_input(scope={"student_scope": "student-42"})
        self.assertTrue(validate_input(env))


class InputEnvelopeDataCapsTest(unittest.TestCase):

    def test_free_text_over_128_chars_rejected(self):
        env = _valid_input(data={"text": "x" * 129})
        self.assertTrue(validate_input(env))

    def test_string_exactly_128_chars_accepted(self):
        env = _valid_input(data={"text": "x" * 128})
        self.assertEqual(validate_input(env), [])

    def test_non_string_non_object_data_value_rejected(self):
        # numbers/arrays have no legal destination in input data (hash-vs-value)
        for bad in (42, ["a"], None, True):
            env = _valid_input(data={"v": bad})
            self.assertTrue(validate_input(env),
                            f"accepted data value {bad!r}")


class InputEnvelopeParametersPtrTest(unittest.TestCase):

    def test_pointer_bad_format_rejected(self):
        for bad in ("decay_rate", "decay_rate:", ":1.0.0",
                    "decay_rate:1.0", "Decay:1.0.0", "decay rate:1.0.0"):
            env = _valid_input(parameters_ptr={"k": bad})
            self.assertTrue(validate_input(env), f"accepted ptr {bad!r}")

    def test_pointer_non_string_value_rejected(self):
        env = _valid_input(parameters_ptr={"k": 123})
        self.assertTrue(validate_input(env))


class ValidatorOutputShapeTest(unittest.TestCase):

    def test_errors_are_code_message_dicts(self):
        env = _valid_input()
        del env["step_id"]
        errors = validate_input(env)
        self.assertIsInstance(errors, list)
        self.assertTrue(errors)
        for err in errors:
            self.assertIsInstance(err, dict)
            # Input-envelope refusal codes are tec.write.* per journal-model §3.
            self.assertRegex(err["code"], r"^tec\.write\.[a-z0-9_.]+$")
            self.assertIsInstance(err.get("message"), str)

    def test_validator_does_not_mutate_input(self):
        env = _valid_input()
        snapshot = copy.deepcopy(env)
        validate_input(env)
        self.assertEqual(env, snapshot)


class OutputEnvelopeTest(unittest.TestCase):

    def _valid_output(self):
        return {
            "schema_version": SCHEMA_VERSION,
            "result": {"status": "ok", "code": "tec.write.accepted"},
            "journal_ref": {"entry_hash": "a" * 64},
        }

    def test_valid_output_accepted(self):
        self.assertEqual(validate_output(self._valid_output()), [])

    def test_output_with_payload_and_replay_of_accepted(self):
        out = self._valid_output()
        out["result"]["payload"] = {"mastery": 0.75, "items": ["i1", "i2"]}
        out["journal_ref"]["replay_of"] = "b" * 64
        self.assertEqual(validate_output(out), [])

    def test_missing_journal_ref_rejected(self):
        out = self._valid_output()
        del out["journal_ref"]
        self.assertTrue(validate_output(out))

    def test_missing_entry_hash_rejected(self):
        out = self._valid_output()
        del out["journal_ref"]["entry_hash"]
        self.assertTrue(validate_output(out))

    def test_entry_hash_not_64_hex_rejected(self):
        for bad in ("A" * 64, "a" * 63, "a" * 65, "z" * 64, ""):
            out = self._valid_output()
            out["journal_ref"]["entry_hash"] = bad
            self.assertTrue(validate_output(out), f"accepted hash {bad[:8]!r}")

    def test_status_enum_enforced(self):
        out = self._valid_output()
        out["result"]["status"] = "maybe"
        self.assertTrue(validate_output(out))

    def test_result_code_must_be_namespaced(self):
        out = self._valid_output()
        out["result"]["code"] = "generic-error"
        self.assertTrue(validate_output(out))
        # mat./prof. namespaces are legal for output codes per tec-out-v1.
        out = self._valid_output()
        out["result"]["code"] = "mat.round.checkpoint_evaluated"
        self.assertEqual(validate_output(out), [])

    def test_additional_property_in_result_rejected(self):
        out = self._valid_output()
        out["result"]["extra"] = 1
        self.assertTrue(validate_output(out))


if __name__ == "__main__":
    unittest.main()