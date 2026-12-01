#!/usr/bin/env python3
"""Regression tests for the guide-stale advisory finding message.

WIP guide-audit follow-up (2026-12-01): the stale-guide report printed the
wrong spec version — the message interpolated the loop variable ``ver`` from
the spec-indexing loop, so every finding quoted the LAST indexed spec's
version instead of the referenced spec's. The fix keeps a ``spec_raw`` map
(id → raw version string) and quotes ``spec_raw[spec_id]``.

Fixture style mirrors tests/test_check_all_manifest_source_drift.py: build an
isolated tree with an on-disk docs-manifest.yaml (check_guide_stale reads the
manifest directly; no source documents needed) and call the rule function.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    ".council", "tools"))

import check_all  # noqa: E402

_RULE = "guide-stale"

_MANIFEST = """\
documents:
- id: alpha
  type: spec
  version: 0.9.0
  path: docs/spec/alpha/index.md
- id: beta
  type: spec
  version: 3.4.5
  path: docs/spec/beta/index.md
- id: lagging-guide
  type: guide
  version: 0.1.0
  path: docs/guide/lagging-guide/index.md
  spec_refs:
  - id: alpha
    version: 0.2.0
"""


def _root_with_manifest(text):
    d = tempfile.mkdtemp()
    with open(os.path.join(d, "docs-manifest.yaml"), "w", encoding="utf-8") as fh:
        fh.write(text)
    return d


class GuideStaleMessageTest(unittest.TestCase):

    def _single_finding(self, manifest):
        findings = check_all.check_guide_stale(_root_with_manifest(manifest))
        self.assertEqual(len(findings), 1)
        f = findings[0]
        self.assertEqual(f["rule"], _RULE)
        self.assertEqual(f["severity"], "low")
        return f

    def test_message_quotes_referenced_spec_version_not_last_indexed(self):
        """Regression: 'spec is now at X' must name the referenced spec's
        version (alpha 0.9.0), not the last-indexed spec's (beta 3.4.5)."""
        f = self._single_finding(_MANIFEST)
        self.assertIn("spec is now at 0.9.0", f["description"])
        self.assertNotIn("3.4.5", f["description"])

    def test_message_shape(self):
        f = self._single_finding(_MANIFEST)
        self.assertEqual(
            f["file"], "docs/guide/lagging-guide/index.md")
        self.assertEqual(
            f["description"],
            "guide 'lagging-guide' pins spec 'alpha' at 0.2.0; "
            "spec is now at 0.9.0; update spec_refs.version in "
            "docs/guide/lagging-guide/index.md")

    def test_multi_ref_guide_each_ref_reports_own_version(self):
        manifest = """\
documents:
- id: alpha
  type: spec
  version: 0.9.0
  path: docs/spec/alpha/index.md
- id: beta
  type: spec
  version: 2.0.0
  path: docs/spec/beta/index.md
- id: two-ref-guide
  type: guide
  version: 0.1.0
  path: docs/guide/two-ref-guide/index.md
  spec_refs:
  - id: alpha
    version: 0.1.0
  - id: beta
    version: 1.0.0
"""
        findings = check_all.check_guide_stale(_root_with_manifest(manifest))
        self.assertEqual(len(findings), 2)
        by_spec = {}
        for f in findings:
            for sid in ("alpha", "beta"):
                if f"'{sid}'" in f["description"]:
                    by_spec[sid] = f["description"]
        self.assertEqual(set(by_spec), {"alpha", "beta"})
        self.assertIn("spec is now at 0.9.0", by_spec["alpha"])
        self.assertIn("spec is now at 2.0.0", by_spec["beta"])

    def test_fresh_guide_no_finding(self):
        manifest = """\
documents:
- id: alpha
  type: spec
  version: 0.9.0
  path: docs/spec/alpha/index.md
- id: beta
  type: spec
  version: 3.4.5
  path: docs/spec/beta/index.md
- id: current-guide
  type: guide
  version: 1.1.0
  path: docs/guide/current-guide/index.md
  spec_refs:
  - id: alpha
    version: 0.9.0
"""
        self.assertEqual(check_all.check_guide_stale(_root_with_manifest(manifest)), [])


if __name__ == "__main__":
    unittest.main()
