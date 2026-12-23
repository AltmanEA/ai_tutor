"""Journal layer for Technician: CJ chain writer and per-scope store (Phase 2).

Spec anchors:
- docs/spec/technician-contract/index.md §6 — journal model: CJ/SAJ non-overlap,
  input depth (closed field sets), hash-vs-value rule, whole-or-none ordering,
  verify-before-append fail-closed, refusal journaling (scope validation).
- docs/spec/technician-write-gates/index.md §8 — SAJ as the sole learning-process
  audit enumeration; gate rejects enumerate there, never as SAJ-in-CJ restatements.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ entry field
  set, namespaced codes, scope/atomicity/chain integrity, lifecycle envelope
  (persistent per-scope append-only hash chain).
- technician-impl-decisions/ADR.md Decision 2 (hash canon, chain-link
  construction via ``technician.canon.chain_hash`` under ``CJ_ENTRY_TAG``),
  Decision 4 (idempotent replay pointers), Decision 5 (UUID v4 identifiers).
- docs/spec/learning-process/index.md §4 — step evidence token schema (the
  content-bearing values this module never stores; gates owns their hashing).

Layout (everything under a caller-supplied ``data_dir``; constructing objects
touches nothing on disk — files appear only on first accepted write):

    <data_dir>/cj.jsonl            — CJ computation chain (JSONL)
    <data_dir>/saj.jsonl           — SAJ step-audit entries (JSONL)
    <data_dir>/store.jsonl         — step evidence token inventory (JSONL)
    <data_dir>/announcements.jsonl — step-open announcement records (JSONL)
    <data_dir>/scope.json          — scope marker {"student_scope": <uuid>}

Public surface (frozen by tests/test_tec_gates.py AC #1 — the module exports
exactly these five names; every helper lives behind an underscore so the
public ``vars()`` set stays exact):
- ``ScopeStore(data_dir, clock=None, namespace_map=None)`` with read helpers
  ``read_cj()``, ``read_saj()``, ``read_store()``, ``read_announcements()``.
- ``CjChain(path)`` with ``append(body_without_hash) -> stored entry dict``
  and ``verify() -> bool`` (chain file path exposed as ``.path``).
- ``ChainIntegrityError`` — internal fail-closed signal raised by
  verify-before-append; never a contract outcome (gates maps it to a code).
- ``CJ_KINDS`` / ``SAJ_KINDS`` — closed kind enums.

All digests go through ``technician.canon`` (no ad-hoc hashing here); all
file stores are ``technician.storage.JsonFilestoreBackend`` instances.
Timestamps come from the injected zero-arg clock (int epoch-ms), never
wall-clock.
"""
import json as _json
import os as _os
import time as _time

from technician import canon as _canon
from technician.storage import JsonFilestoreBackend as _Backend

__all__ = ["CJ_KINDS", "CjChain", "SAJ_KINDS", "ScopeStore",
           "ChainIntegrityError"]

# Closed CJ entry-kind enum (journal-model §1 substrate table event classes).
CJ_KINDS = ("computation", "refused-invocation", "chain-verification",
            "rotation-anchor")

# Closed SAJ entry-kind enum (learning-process §3 classes declared by
# write-gates §8: announced scopes, flagged announcements, rejected appends).
SAJ_KINDS = ("announced-scope", "flagged-announcement", "rejected-append",
             "version-token-resolution", "purge-event")


class ChainIntegrityError(Exception):
    """Verify-before-append failure signal (fail-closed, journal-model §4).

    Raised by ``CjChain.append`` when the persisted chain does not verify:
    NOTHING is appended (no silent truncate-and-continue). This is an internal
    signal only — the gate layer catches it and converts the call into a
    returned rejection dict; no traceback ever escapes across the contract.
    """


class CjChain(object):
    """Append-only, hash-chained CJ entry writer for one chain file.

    Constructed with the chain FILE path (``<data_dir>/cj.jsonl``; exposed as
    ``.path``). Chain link construction (ADR D2 / canon-v1): genesis entry
    hash is ``hash_payload(CJ_ENTRY_TAG, body)`` (body excludes prev_hash/
    hash); every chained entry carries ``prev_hash`` (the predecessor's
    digest) and ``hash = chain_hash(body_minus_hash_and_prev, prev,
    CJ_ENTRY_TAG)`` so body + prev_hash are hashed together.

    Fail-closed discipline: every ``append`` verifies the existing chain
    first; on verification failure raises ``ChainIntegrityError`` without
    touching the file. ``verify()`` itself never raises — garbage content
    simply verifies False.
    """

    def __init__(self, path):
        self.path = path
        self._backend = _Backend(path)

    # -- writes -----------------------------------------------------------

    def append(self, body):
        """Persist one entry built from ``body`` (no hash/prev fields inside).

        Returns the stored entry dict (body + prev_hash/hash linkage). Raises
        ``ChainIntegrityError`` when the pre-append verification fails; the
        chain file stays byte-unchanged either way until the write succeeds.
        """
        if not self.verify():
            raise ChainIntegrityError(
                "CJ chain verification failed before append; refusing to "
                "extend a broken chain (fail-closed, journal-model §4)")
        entries = self._parsed_entries()
        prev = entries[-1].get("hash") if entries else None
        body_core = {k: v for k, v in body.items()
                     if k not in ("hash", "prev_hash")}
        if prev is None:
            entry_hash = _canon.hash_payload(_canon.CJ_ENTRY_TAG, body_core)
            entry = dict(body_core)
            entry["hash"] = entry_hash
        else:
            entry_hash = _canon.chain_hash(body_core, prev,
                                           _canon.CJ_ENTRY_TAG)
            entry = dict(body_core)
            entry["prev_hash"] = prev
            entry["hash"] = entry_hash
        self._backend.append_entry(entry)
        return entry

    # -- reads ------------------------------------------------------------

    def verify(self):
        """Walk every line recomputing digests and prev linkage; never raises.

        Empty chain verifies True. Any malformed JSON, missing or mislinked
        prev-hash linkage, or digest mismatch makes verification False.
        """
        expected_prev = None
        for raw in self._raw_lines():
            try:
                entry = _json.loads(raw)
            except ValueError:
                return False
            if not isinstance(entry, dict):
                return False
            entry_hash = entry.get("hash")
            prev = entry.get("prev_hash")
            if prev != expected_prev:
                return False
            body_core = {k: v for k, v in entry.items()
                         if k not in ("hash", "prev_hash")}
            if prev is None:
                recomputed = _canon.hash_payload(_canon.CJ_ENTRY_TAG,
                                                 body_core)
            else:
                recomputed = _canon.chain_hash(body_core, prev,
                                               _canon.CJ_ENTRY_TAG)
            if entry_hash != recomputed:
                return False
            expected_prev = entry_hash
        return True

    def _raw_lines(self):
        if not _os.path.exists(self.path):
            return []
        lines = []
        with open(self.path, encoding="utf-8") as fh:
            for raw in fh:
                stripped = raw.strip()
                if stripped:
                    lines.append(stripped)
        return lines

    def _parsed_entries(self):
        out = []
        for raw in self._raw_lines():
            try:
                out.append(_json.loads(raw))
            except ValueError:
                continue
        return out


def _default_clock():
    """Epoch-ms fallback clock (int); tests always inject their own."""
    return int(_time.time() * 1000)


class ScopeStore(object):
    """Per-scope journal/artifact store rooted at one data dir.

    Constructor touches nothing on disk. Every artifact lives under the same
    ``data_dir`` and every file store is a ``JsonFilestoreBackend``. The
    injected ``clock`` (zero-arg callable -> int epoch-ms, default a
    ``time.time`` based millisecond clock) supplies every timestamp; the
    injected ``namespace_map`` (``item_id -> bool``; ``None`` = all items
    live — the Phase 4 placeholder posture) decides item liveness for the
    retired-item mechanical gate role.

    Read helpers report parsed JSONL lists ([] when absent); the scope
    accessors expose the identity marker (written on the first accepted
    write, AC #8) for the gate layer's scope-validation precedence check.
    """

    def __init__(self, data_dir, clock=None, namespace_map=None):
        self.data_dir = data_dir
        self.clock = clock if clock is not None else _default_clock
        self.namespace_map = namespace_map
        self._cj = _Backend(_os.path.join(data_dir, "cj.jsonl"))
        self._saj = _Backend(_os.path.join(data_dir, "saj.jsonl"))
        self._store = _Backend(_os.path.join(data_dir, "store.jsonl"))
        self._announcements = _Backend(
            _os.path.join(data_dir, "announcements.jsonl"))
        self._scope_path = _os.path.join(data_dir, "scope.json")

    # -- read helpers ------------------------------------------------------

    def read_cj(self):
        """Parsed CJ chain entries in order ([] when absent)."""
        return self._cj.read_entries()

    def read_saj(self):
        """Parsed SAJ entries in order ([] when absent)."""
        return self._saj.read_entries()

    def read_store(self):
        """Parsed step-evidence token rows in order ([] when absent)."""
        return self._store.read_entries()

    def read_announcements(self):
        """Parsed step-open announcement records in order ([] when absent)."""
        return self._announcements.read_entries()

    # -- identity marker (AC #8) ------------------------------------------

    def get_scope(self):
        """The persisted scope UUID, or None while no accepted write happened."""
        if not _os.path.exists(self._scope_path):
            return None
        with open(self._scope_path, encoding="utf-8") as fh:
            try:
                marker = _json.load(fh)
            except ValueError:
                return None
        value = marker.get("student_scope") \
            if isinstance(marker, dict) else None
        return value if isinstance(value, str) else None

    def set_scope(self, student_scope):
        """Anchor the scope marker on the first accepted write (whole-or-none
        anchor for scope validation). Atomic replace over canonical JSON."""
        import tempfile
        _os.makedirs(self.data_dir, exist_ok=True)
        payload = _canon.canon_json({"student_scope": student_scope}) + "\n"
        fd, tmp_path = tempfile.mkstemp(dir=self.data_dir,
                                        prefix=".tec-scope-", suffix=".tmp")
        try:
            with _os.fdopen(fd, "w", encoding="utf-8") as tmp:
                tmp.write(payload)
                tmp.flush()
                _os.fsync(tmp.fileno())
            _os.replace(tmp_path, self._scope_path)
        except BaseException:
            try:
                _os.unlink(tmp_path)
            except OSError:
                pass
            raise

    # -- artifact append seams (private use by the gate layer) -------------

    def _append_cj(self, entry):
        self._cj.append_entry(entry)

    def _append_saj(self, entry):
        self._saj.append_entry(entry)

    def _append_store_row(self, row):
        self._store.append_entry(row)

    def _append_announcement(self, record):
        self._announcements.append_entry(record)