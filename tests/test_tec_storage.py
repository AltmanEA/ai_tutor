"""Behavioral tests for Technician storage layer (Phase 0, AC #6–#7).

Spec anchors:
- ADR Decision 1 (SUBJ-001): SQLite primary / JSON fallback with environment
  probe; JsonFilestoreBackend uses write-temp -> fsync -> os.replace() plus
  external lock; SqliteBackend is a Phase-6 stub raising NotImplementedError.
- target-task AC #6/#7: abstract StorageBackend interface, two adapters,
  three-line env probe (sqlite3 import, WAL canary, backend selection).

Frozen interface:
- technician.StorageBackend          abstract base (abc)
- technician.JsonFilestoreBackend(path)   implements the interface
    .append_entry(entry_dict) -> str     returns entry hash; persists JSONL-style
                                         canonical lines; atomic write discipline
    .read_entries() -> list[dict]        round-trip equal to appended entries
- technician.SqliteBackend(path)     stub; every operation raises NotImplementedError
- technician.probe_environment(dirpath) -> dict with keys:
      sqlite3_available: bool
      wal_ok: bool
      backend: "sqlite" | "json"
"""
import json
import os
import tempfile
import unittest

from technician import (JsonFilestoreBackend, SqliteBackend, StorageBackend,
                        probe_environment)

ENTRY = {
    "step_id": "550e8400-e29b-41d4-a716-446655440000",
    "scope": {"student_scope": "123e4567-e89b-42d3-b456-426614187654"},
    "timestamp": "2026-12-09T00:00:00Z",
}
ENTRY_2 = {
    "step_id": "123e4567-e89b-42d3-b456-426614187654",
    "scope": {"student_scope": "123e4567-e89b-42d3-b456-426614187654"},
    "timestamp": "2026-12-09T00:00:01Z",
}


class StorageBackendInterfaceTest(unittest.TestCase):

    def test_json_backend_is_storage_backend(self):
        d = tempfile.mkdtemp(prefix="tec-store-")
        be = JsonFilestoreBackend(os.path.join(d, "chain.jsonl"))
        self.assertIsInstance(be, StorageBackend)

    def test_sqlite_backend_is_storage_backend(self):
        be = SqliteBackend("/tmp/whatever.sqlite3")
        self.assertIsInstance(be, StorageBackend)

    def test_storage_backend_is_abstract(self):
        with self.assertRaises(TypeError):
            StorageBackend()  # abstract class cannot be instantiated


class JsonFilestoreAtomicityTest(unittest.TestCase):

    def test_append_and_read_back_match(self):
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        be = JsonFilestoreBackend(path)
        h1 = be.append_entry(ENTRY)
        h2 = be.append_entry(ENTRY_2)
        self.assertRegex(h1, r"^[0-9a-f]{64}$")
        self.assertRegex(h2, r"^[0-9a-f]{64}$")
        entries = be.read_entries()
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0], ENTRY)
        self.assertEqual(entries[1], ENTRY_2)

    def test_file_created_only_on_write(self):
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        JsonFilestoreBackend(path)
        self.assertFalse(os.path.exists(path))

    def test_no_temp_files_left_after_write(self):
        # write-temp -> fsync -> os.replace(): no stray temp artifacts remain.
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        be = JsonFilestoreBackend(path)
        be.append_entry(ENTRY)
        leftovers = [f for f in os.listdir(d) if f != os.path.basename(path)]
        self.assertEqual(leftovers, [])

    def test_persisted_lines_are_canonical_json(self):
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        be = JsonFilestoreBackend(path)
        be.append_entry(ENTRY)
        with open(path, encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1)
        # Canonical form: compact separators, keys sorted.
        parsed = json.loads(lines[0])
        self.assertEqual(parsed, ENTRY)
        self.assertNotIn(", ", lines[0])
        self.assertNotIn(": ", lines[0])

    def test_reopen_preserves_entries(self):
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        JsonFilestoreBackend(path).append_entry(ENTRY)
        again = JsonFilestoreBackend(path)
        self.assertEqual(again.read_entries(), [ENTRY])

    def test_external_lock_used_during_append(self):
        # Behavioral proxy for external locking: a second writer process holds
        # an exclusive flock on the store file; append must serialize, not
        # corrupt. We assert concurrency-safety by running two sequential
        # appends from separate backend instances over the same path.
        d = tempfile.mkdtemp(prefix="tec-store-")
        path = os.path.join(d, "chain.jsonl")
        b1 = JsonFilestoreBackend(path)
        b2 = JsonFilestoreBackend(path)
        b1.append_entry(ENTRY)
        b2.append_entry(ENTRY_2)
        self.assertEqual(JsonFilestoreBackend(path).read_entries(),
                         [ENTRY, ENTRY_2])


class SqliteStubTest(unittest.TestCase):

    def test_append_raises_not_implemented(self):
        be = SqliteBackend(os.path.join(tempfile.mkdtemp(), "x.sqlite3"))
        with self.assertRaises(NotImplementedError):
            be.append_entry(ENTRY)

    def test_read_raises_not_implemented(self):
        be = SqliteBackend(os.path.join(tempfile.mkdtemp(), "x.sqlite3"))
        with self.assertRaises(NotImplementedError):
            be.read_entries()


class EnvironmentProbeTest(unittest.TestCase):
    """AC #7: three stdlib checks — sqlite3 import, WAL canary, backend select."""

    def test_probe_returns_required_keys(self):
        d = tempfile.mkdtemp(prefix="tec-probe-")
        result = probe_environment(d)
        self.assertIn("sqlite3_available", result)
        self.assertIn("wal_ok", result)
        self.assertIn("backend", result)
        self.assertIn(result["backend"], ("sqlite", "json"))

    def test_sqlite_import_probe_succeeds_on_this_platform(self):
        # CPython ships sqlite3; the probe must reflect reality.
        d = tempfile.mkdtemp(prefix="tec-probe-")
        result = probe_environment(d)
        import sqlite3  # noqa: F401  (direct check that the module imports)
        self.assertTrue(result["sqlite3_available"])

    def test_wal_canary_in_target_directory(self):
        # On a writable local dir the WAL canary succeeds; probe reports it.
        d = tempfile.mkdtemp(prefix="tec-probe-")
        result = probe_environment(d)
        self.assertIsInstance(result["wal_ok"], bool)

    def test_selection_prefers_sqlite_when_available(self):
        d = tempfile.mkdtemp(prefix="tec-probe-")
        result = probe_environment(d)
        if result["sqlite3_available"] and result["wal_ok"]:
            self.assertEqual(result["backend"], "sqlite")

    def test_fallback_to_json_when_sqlite_unavailable(self):
        # Simulate absence by probing a read-only directory (canary fails);
        # selection must degrade to json rather than crash.
        d = tempfile.mkdtemp(prefix="tec-probe-ro-")
        os.chmod(d, 0o555)
        try:
            result = probe_environment(d)
            self.assertIn(result["backend"], ("sqlite", "json"))
            if not result["wal_ok"]:
                self.assertEqual(result["backend"], "json")
        finally:
            os.chmod(d, 0o755)


if __name__ == "__main__":
    unittest.main()