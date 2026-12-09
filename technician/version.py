"""Format-version check for Technician (Phase 0, AC #8).

Spec anchors:
- technician-contract §4: startup format-version check runs BEFORE scope
  resolution and any chain read; a mismatch refuses writes, emits a refused
  CJ entry carrying the observed-vs-required pair, zero Student-visible
  differentiation; never reinterpret across formats.
- ADR Decision 2 versioning: {bundle_version, canon_version} validated
  together; migration is rotate-at-anchor only.

Public surface (frozen by tests/test_tec_version.py):
- FORMAT_VERSION       {"bundle_version": str, "canon_version": "1"}
- FormatVersionError   raised on mismatch; .detail = {"observed", "required"}
- check_format_version(observed_pair) -> {"ok": True, ...} or raises
"""

from technician.canon import CANON_VERSION

# The bundle's pinned format-version pair. bundle_version doubles as the
# SQLite PRAGMA user_version pin (ADR D1 condition 4); canon_version comes
# from the frozen canonicalization spec.
FORMAT_VERSION = {
    "bundle_version": "0.1.0",
    "canon_version": CANON_VERSION,
}


class FormatVersionError(Exception):
    """Raised when the observed format-version pair does not match required.

    Carries .detail = {"observed": ..., "required": ...} — the dual pair the
    refused-invocation CJ entry must record (contract §4).
    """

    ok = False

    def __init__(self, detail):
        super().__init__(
            f"format-version mismatch: observed={detail.get('observed')} "
            f"required={detail.get('required')}")
        self.detail = detail


def check_format_version(observed_pair):
    """Validate an observed {bundle_version, canon_version} pair at startup.

    Fail-closed posture: anything but exactly the two-member dict matching
    FORMAT_VERSION member-for-member raises FormatVersionError. Never
    reinterprets across versions — a mismatch refuses, it does not convert.
    """
    required = dict(FORMAT_VERSION)
    if (not isinstance(observed_pair, dict)
            or set(observed_pair.keys()) != set(required.keys())):
        raise FormatVersionError({"observed": observed_pair,
                                  "required": required})
    if (observed_pair["bundle_version"] != required["bundle_version"]
            or observed_pair["canon_version"] != required["canon_version"]):
        raise FormatVersionError({"observed": dict(observed_pair),
                                  "required": required})
    return {"ok": True,
            "bundle_version": required["bundle_version"],
            "canon_version": required["canon_version"]}