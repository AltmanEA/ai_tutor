"""Behavioral tests for the Technician format-version check (Phase 0, AC #8).

Spec anchors:
- technician-contract §4: startup format-version check runs BEFORE scope
  validation and any chain read; mismatch refuses writes, emits refused CJ
  entry with observed-vs-required pair, zero Student-visible differentiation.
- ADR Decision 2 versioning: {bundle_version, canon_version} validated
  together; never reinterpret across canon versions.
- target-task AC #8/#10 + Key Constraints: mismatch -> exit 3 (stub in Phase
  0: refuse + log, no CJ side-effect yet) mapped to exit 6 until the journal
  subsystem exists; bundle_version pinned to PRAGMA user_version for SQLite.

Frozen interface:
- technician.FORMAT_VERSION = {"bundle_version": <str>, "canon_version": <str>}
- technician.check_format_version(observed_pair) -> dict
      accepted: {"ok": True, ...}
      mismatch: {"ok": False, "observed": {...}, "required": {...}}
      raises FormatVersionError on mismatch (refuse + log posture)
- technician.check_scope_before_version is NOT used — ordering assertion is
  behavioral: a bad version payload never reaches scope logic (CLI-level).
"""
import unittest

from technician import FORMAT_VERSION, FormatVersionError, check_format_version


class MatchingPairTest(unittest.TestCase):

    def test_current_pair_is_accepted(self):
        result = check_format_version(dict(FORMAT_VERSION))
        self.assertTrue(result["ok"])

    def test_canon_version_is_v1_string(self):
        self.assertEqual(FORMAT_VERSION["canon_version"], "1")

    def test_bundle_version_present_and_nonempty(self):
        self.assertIsInstance(FORMAT_VERSION["bundle_version"], str)
        self.assertTrue(FORMAT_VERSION["bundle_version"])

    def test_pair_has_exactly_two_members(self):
        self.assertEqual(set(FORMAT_VERSION), {"bundle_version", "canon_version"})


class MismatchTest(unittest.TestCase):

    def test_wrong_canon_version_raises(self):
        observed = dict(FORMAT_VERSION, canon_version="999")
        with self.assertRaises(FormatVersionError) as ctx:
            check_format_version(observed)
        err = ctx.exception
        self.assertFalse(getattr(err, "ok", True))
        detail = getattr(err, "detail", None) or {}
        self.assertEqual(detail.get("observed", {}).get("canon_version"), "999")
        self.assertEqual(detail.get("required", {}).get("canon_version"),
                         FORMAT_VERSION["canon_version"])

    def test_wrong_bundle_version_raises(self):
        observed = dict(FORMAT_VERSION, bundle_version="0.0.0-different")
        with self.assertRaises(FormatVersionError):
            check_format_version(observed)

    def test_missing_member_raises(self):
        observed = {"bundle_version": FORMAT_VERSION["bundle_version"]}
        with self.assertRaises(FormatVersionError):
            check_format_version(observed)

    def test_observed_vs_required_pair_carried_in_error(self):
        # Contract §4: refused entry carries dual observed-vs-required pair.
        observed = {"bundle_version": "9.9.9", "canon_version": "2"}
        try:
            check_format_version(observed)
            self.fail("mismatch did not raise")
        except FormatVersionError as exc:
            detail = getattr(exc, "detail", None) or {}
            self.assertEqual(detail["observed"], observed)
            self.assertEqual(detail["required"], dict(FORMAT_VERSION))

    def test_never_reinterprets_across_versions(self):
        # A non-dict observed value must also refuse (fail-closed).
        with self.assertRaises(FormatVersionError):
            check_format_version(None)
        with self.assertRaises(FormatVersionError):
            check_format_version({"bundle_version": FORMAT_VERSION["bundle_version"],
                                  "canon_version": FORMAT_VERSION["canon_version"],
                                  "extra": "x"})


if __name__ == "__main__":
    unittest.main()