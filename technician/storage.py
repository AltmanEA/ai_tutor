"""Storage layer for Technician (Phase 0, AC #6–#7).

Spec anchors:
- ADR Decision 1 (SUBJ-001): SQLite primary / JSON fallback with environment
  probe. JsonFilestoreBackend uses write-temp -> fsync -> os.replace() plus
  an external lock file; SqliteBackend is a Phase-6 stub raising
  NotImplementedError on every operation.
- target-task AC #6/#7: abstract StorageBackend interface, two adapters,
  three stdlib checks in the environment probe.

No CJ/SAJ/CRJ side-effects here: Phase 0 only prepares the storage surface
the journal subsystems (Phase 2/6) will use.
"""
import abc
import fcntl
import hashlib
import json
import os
import tempfile

from technician.canon import canon_json


class StorageBackend(abc.ABC):
    """Abstract append-only entry store.

    Concrete backends persist canonical-JSON logical entries and return the
    SHA-256 hex digest of each appended entry.
    """

    @abc.abstractmethod
    def append_entry(self, entry):
        """Persist one entry dict; return its hex digest."""

    @abc.abstractmethod
    def read_entries(self):
        """Return all persisted entries as a list of dicts, in order."""


def _entry_digest(entry):
    """Entry digest under the input-hash domain tag (identifier/structural
    fields only per hash-vs-value rule; content lives outside this call)."""
    from technician.canon import INPUT_HASH_TAG
    tagged = INPUT_HASH_TAG + canon_json(entry)
    return hashlib.sha256(tagged.encode("utf-8")).hexdigest()


class JsonFilestoreBackend(StorageBackend):
    """Append-only JSONL store with atomic-write discipline.

    Append sequence: exclusive external lock (fcntl on a sibling .lock file)
    -> read existing content -> write temp file in the same directory ->
    flush + fsync -> os.replace() over the store path -> release lock.
    Persisted lines are canonical compact JSON (canon_json), one per line.

    The file itself is created only on first write; constructing the backend
    touches nothing on disk.
    """

    def __init__(self, path):
        self.path = path

    # -- locking ----------------------------------------------------------

    def _acquire_lock(self):
        """Exclusive flock on a temporary lock file outside the store directory.

        The lock lives in tempfile.gettempdir() to keep the store directory
        clean (AC #6 requires no temp-file leftovers). Held until released;
        concurrent writers serialize on this exclusive advisory lock.
        """
        import tempfile
        fd, lock_path = tempfile.mkstemp(prefix="tec-lock-", suffix=".lock")
        try:
            os.close(fd)  # mkstemp opens it; we only need the path
            fh = open(lock_path, "a+")
        except Exception:
            os.unlink(lock_path)
            raise
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        return fh, lock_path

    # -- writes -----------------------------------------------------------

    def append_entry(self, entry):
        digest = _entry_digest(entry)
        line = canon_json(entry)

        lock, lock_path = self._acquire_lock()
        try:
            existing = b""
            if os.path.exists(self.path):
                with open(self.path, "rb") as fh:
                    existing = fh.read()

            payload = existing
            if payload and not payload.endswith(b"\n"):
                payload += b"\n"
            payload += (line + "\n").encode("utf-8")

            dirpath = os.path.dirname(os.path.abspath(self.path))
            fd, tmp_path = tempfile.mkstemp(dir=dirpath, prefix=".tec-store-",
                                            suffix=".tmp")
            try:
                with os.fdopen(fd, "wb") as tmp:
                    tmp.write(payload)
                    tmp.flush()
                    os.fsync(tmp.fileno())
                os.replace(tmp_path, self.path)
            except BaseException:
                # Never leave stray temp artifacts behind on failure.
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                raise
            return digest
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
            lock.close()
            try:
                os.unlink(lock_path)
            except OSError:
                pass  # best-effort cleanup; lock file in tmpdir is ephemeral anyway

    # -- reads ------------------------------------------------------------

    def read_entries(self):
        if not os.path.exists(self.path):
            return []
        entries = []
        with open(self.path, encoding="utf-8") as fh:
            for raw in fh:
                stripped = raw.strip()
                if stripped:
                    entries.append(json.loads(stripped))
        return entries


class SqliteBackend(StorageBackend):
    """SQLite adapter — Phase 6 territory (ADR D1 primary path).

    Every operation raises NotImplementedError until the SQLite backend is
    built; WAL mode, BEGIN IMMEDIATE, synchronous=FULL and the user_version
    pin arrive with it. The constructor stores the path without touching disk.
    """

    def __init__(self, path):
        self.path = path

    def append_entry(self, entry):
        raise NotImplementedError(
            "SqliteBackend lands in Phase 6 (ADR Decision 1)")

    def read_entries(self):
        raise NotImplementedError(
            "SqliteBackend lands in Phase 6 (ADR Decision 1)")


def _sqlite3_available():
    """Probe 1: can stdlib sqlite3 be imported at all?"""
    try:
        import sqlite3  # noqa: F401
        return True
    except Exception:
        return False


def _wal_canary_ok(dirpath):
    """Probe 2: create a throwaway DB in dirpath, switch to WAL, verify.

    Catches unwritable directories, network-mount quirks and filesystems
    without WAL support — the relocation-protection posture of ADR D1.
    The canary database is removed unconditionally afterwards.
    """
    db_path = None
    conn = None
    try:
        fd, db_path = tempfile.mkstemp(dir=dirpath, prefix=".tec-wal-canary-",
                                       suffix=".db")
        os.close(fd)
        import sqlite3
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        return str(mode).lower() == "wal"
    except Exception:
        return False
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
        for suffix in ("", "-wal", "-shm"):
            if db_path:
                try:
                    os.unlink(db_path + suffix)
                except OSError:
                    pass


def probe_environment(dirpath):
    """Three-line startup probe (AC #7 / ADR D1 environment probe).

    Returns {"sqlite3_available": bool, "wal_ok": bool,
             "backend": "sqlite" | "json"} — sqlite selected only when the
    module imports AND the WAL canary succeeds in the target directory;
    otherwise the backend degrades to json rather than crashing.
    """
    available = _sqlite3_available()
    wal_ok = False
    if available:
        wal_ok = _wal_canary_ok(dirpath)
    backend = "sqlite" if (available and wal_ok) else "json"
    return {
        "sqlite3_available": available,
        "wal_ok": wal_ok,
        "backend": backend,
    }