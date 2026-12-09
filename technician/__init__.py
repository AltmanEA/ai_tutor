"""Technician — deterministic supporting-software CLI bundle (Phase 0).

Zero-install, stdlib only, one process per call, JSON stdin/stdout. This
package realizes technician-contract §3–§7 through the six ADR decisions of
`sess-technician-impl-decisions`. The public import surface below is frozen by
the Phase 0 test suite; nothing else is re-exported on purpose.
"""

from technician.canon import (CANON_VERSION, CJ_ENTRY_TAG,
                              EVIDENCE_CHECKSUM_TAG, INPUT_HASH_TAG,
                              canon_json, chain_hash, domain_tag, hash_payload)
from technician.envelope import validate_input, validate_output
from technician.config import ConfigError, load_config, validate_pointers
from technician.storage import (JsonFilestoreBackend, SqliteBackend,
                                StorageBackend, probe_environment)
from technician.cli import EXIT_CODE_TABLE, main
from technician.version import (FORMAT_VERSION, FormatVersionError,
                                check_format_version)

__version__ = FORMAT_VERSION["bundle_version"]

__all__ = [
    # canon (ADR D2)
    "canon_json",
    "domain_tag",
    "hash_payload",
    "chain_hash",
    "CJ_ENTRY_TAG",
    "INPUT_HASH_TAG",
    "EVIDENCE_CHECKSUM_TAG",
    "CANON_VERSION",
    # envelopes (ADR D4/D5)
    "validate_input",
    "validate_output",
    # config (ADR D3)
    "ConfigError",
    "load_config",
    "validate_pointers",
    # storage (ADR D1)
    "StorageBackend",
    "JsonFilestoreBackend",
    "SqliteBackend",
    "probe_environment",
    # cli (ADR D4 exit table)
    "EXIT_CODE_TABLE",
    "main",
    # format version (contract §4)
    "FORMAT_VERSION",
    "FormatVersionError",
    "check_format_version",
]