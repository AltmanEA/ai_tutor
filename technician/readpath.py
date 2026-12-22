"""Read boundary for Technician: mastery picture, version_token lifecycle
(Phase 3).

Spec anchors:
- docs/spec/technician-read-path/index.md §2–§7 — mastery picture as a pure
  function of (retention levels, backed evidence tokens, knowledge-model
  structural state incl. the alias map); output neutrality; three never-collapsed
  derivations (per-sense evidence-version checksum, picture input-hash,
  ``version_token`` = {input_hash, last accepted step_id}); layered failed
  validation (one silent fresh re-read, second failure = ordinary step abort);
  cache invalidation by input-hash key (never authoritative); alias resolution
  at query time, stored records never retro-edited; read-path audit — SAJ
  enumeration under the EXISTING closed field set with ``tec.read.*`` reason
  codes plus one native CJ computation entry per journaled call.
- docs/spec/technician-contract/index.md §6 — verify-before-serving-picture
  fail-closed (a broken chain refuses serving AND derivation), ``tec.read.*``
  namespace, hash-vs-value rule, refusal journaling, no second truth.
- sessions/sess-technician-journal-model/consensus-doc.md §2 — version_token
  resolution events enumerate into SAJ; CJ records the invocation's OWN
  computation fact (native, never an audit restatement).
- technician-impl-decisions/ADR.md Decision 2 (every digest via
  ``technician.canon``: ``INPUT_HASH_TAG`` for identifier/structural hashes and
  the picture input-hash, ``EVIDENCE_CHECKSUM_TAG`` for the per-sense
  evidence-version checksum), Decision 4 (read-path exit classes 0/1/5).
- docs/spec/learning-process/index.md §4 — stored inventory + token identity
  tuple; views are recomputed, never stored.

Public surface (frozen by tests/test_tec_readpath.py AC #1 — the module exports
exactly these five names; every helper lives behind an underscore so the public
``vars()`` set stays exact):
- ``derive_version_token(store, levels_provider=None, km=None) -> dict`` —
  pure derivation; journals NOTHING; refuses on a broken chain.
- ``read_picture(store, levels_provider=None, km=None, cache=None,
  version_token=None) -> dict`` — the validation entry point / state machine.
- ``PictureCache`` — memory-only derived-view cache keyed by input-hash; never
  authoritative; construction touches nothing on disk.
- ``READ_CODES`` / ``EXIT_CLASS`` — the closed code enum and its ADR D4 exit
  table (accept/recovered -> 0; abort -> 1; chain fail-closed -> 5).

Result dicts carry exactly ``{"code", "exit_class", "picture", "token",
"attempts", "events"}``; derive dicts ``{"code", "input_hash", "step_id",
"token"}`` (the refusal form zeroes input_hash/token). Never raises on contract
outcomes — rejections are dicts and ``ChainIntegrityError`` is caught
internally. Content values (sense/item/outcome strings, student UUIDs) never
enter CJ/SAJ: token identities enter as hex digests only (hash-vs-value).
Library-only (Variant A): no CLI wiring.
"""
import os as _os

from technician.canon import (EVIDENCE_CHECKSUM_TAG as _EV_TAG,
                              INPUT_HASH_TAG as _IN_TAG,
                              canon_json as _canon_json,
                              hash_payload as _hash_payload)
from technician.journal import CjChain as _CjChain

__all__ = ["derive_version_token", "read_picture", "PictureCache",
           "READ_CODES", "EXIT_CLASS"]

# ---------------------------------------------------------------------------
# Closed outcome-code enum and the ADR D4 read-path exit table
# ---------------------------------------------------------------------------

#: Every code this module emits (all ``tec.read.*``, journal-model §3
#: allocation; distinguished from write codes purely by namespace).
READ_CODES = frozenset({
    "tec.read.accepted",
    "tec.read.recovered-fresh-reread",
    "tec.read.step-aborted",
    "tec.read.chain-verify-failed",
})

#: ADR D4 read-path logical exit classes: validated/accepted/recovered -> 0;
#: aborted step -> 1; chain fail-closed -> 5. gates.py's EXIT_CLASS untouched.
EXIT_CLASS = {
    "tec.read.accepted": 0,
    "tec.read.recovered-fresh-reread": 0,
    "tec.read.step-aborted": 1,
    "tec.read.chain-verify-failed": 5,
}

# Frozen reason codes carried inside the CLOSED SAJ field set (kind, step_id,
# reason_code, timestamp, retention_class) — read-path §7: events distinguished
# by context and reason_code only, never a new field.
_R_VALIDATED = "tec.read.token-validated"
_R_STALE = "tec.read.token-stale"
_R_FRESH_REREAD = "tec.read.fresh-reread"
_R_ABORTED = "tec.read.step-aborted"

# The native outcome code the write gates carry on accepted append entries —
# matched here by value (never imported from gates internals) to find the
# latest accepted-append computation entry for the version_token.
_ACCEPT_CODE = "tec.write.accepted"

# Native SAJ kind registered by the approved one-value journal.py extension.
_VTR_KIND = "version-token-resolution"

_DEFAULT_RETENTION = "formative"

_PICTURE_KEYS = {"weak_clusters", "repetition_queue", "staleness"}

# Token-identity field order (learning-process §4 tuple), hashed through the
# same construction the write gates stamp onto accepted CJ entries
# (gates._row_identity posture): a store row is BACKED iff the digest of these
# five fields equals some ACCEPTED computation CJ entry's input_hash. Orphan
# rows (no matching accepted entry) are never countable.
_IDENTITY_KEYS = ("step_id", "sense_id", "item_id", "outcome",
                  "feedback_delivered")


# ---------------------------------------------------------------------------
# Internal helpers — inputs normalization and derivations over stored inputs
# ---------------------------------------------------------------------------

def _empty_km():
    """Default structural knowledge model: no links, no aliases."""
    return {"links": [], "aliases": {}}


def _km_defaults(km):
    """Normalize an injected km to the frozen structural shape (missing keys
    fall back to empty structures; nothing else is consulted)."""
    if not isinstance(km, dict):
        km = {}
    links = km.get("links")
    aliases = km.get("aliases")
    return {
        "links": links if isinstance(links, list) else [],
        "aliases": aliases if isinstance(aliases, dict) else {},
    }


def _canonical_levels(levels_provider):
    """The provider result as a plain str->number mapping (deterministic
    iteration; bools excluded). The frozen contract injects a zero-arg
    callable; a bare dict also degrades safely rather than raising.
    Non-callables/non-mappings collapse to {}."""
    if levels_provider is None:
        return {}
    produced = levels_provider
    if not isinstance(produced, dict):
        if callable(produced):
            try:
                produced = produced()
            except Exception:  # noqa: BLE001 — a faulted provider reads empty
                produced = None
        else:
            produced = None
    out = {}
    if isinstance(produced, dict):
        for key in sorted(produced, key=lambda k: str(k)):
            value = produced[key]
            if isinstance(value, bool):
                continue
            if isinstance(value, (int, float)):
                out[str(key)] = value
    return out


def _chain_for(store):
    """A fresh chain object over this store's CJ artifact file (constructed
    per call — construction touches nothing on disk)."""
    return _CjChain(_os.path.join(store.data_dir, "cj.jsonl"))


def _chain_ok(store):
    """True when the persisted CJ chain verifies (contract §6 verify-first)."""
    try:
        return _chain_for(store).verify()
    except Exception:  # noqa: BLE001 — an unreadable chain fails closed
        return False


def _row_identity(entry):
    """Token identity hash of a store row (None when malformed) — the same
    construction the write gates stamp onto accepted CJ entries."""
    if not isinstance(entry, dict):
        return None
    if any(key not in entry for key in _IDENTITY_KEYS):
        return None
    return _hash_payload(_IN_TAG, {key: entry[key] for key in _IDENTITY_KEYS})


def _accepted_records(store):
    """ACCEPTED computation CJ entries in chain order."""
    return [entry for entry in store.read_cj()
            if entry.get("kind") == "computation"
            and entry.get("reason_code") == _ACCEPT_CODE]


def _backed_hashes(rows, accepted_ih):
    """Sorted identity hashes of the rows having a matching accepted CJ
    input_hash (orphans never countable — gates P5 posture)."""
    out = []
    seen = set()
    for row in rows:
        ih = _row_identity(row)
        if ih is None or ih not in accepted_ih or ih in seen:
            continue
        seen.add(ih)
        out.append(ih)
    out.sort()
    return out


def _structural_projection(links, aliases):
    """Name-only-insensitive projection of the km structural state: each link
    restricted to {src, dst, rel} (any other link-entry metadata ignored —
    read-path §2: a name-only edit changes neither hash nor picture), the
    projected list canon-sorted, plus the full alias map (§4 invalidation)."""
    projected = []
    for link in links:
        if not isinstance(link, dict):
            continue
        projected.append({"src": link.get("src"), "dst": link.get("dst"),
                          "rel": link.get("rel")})
    projected.sort(key=_canon_json)
    return {"links": projected, "aliases": dict(aliases)}


def _picture_input_hash(levels, backed, km_structural):
    """Derivation 2 (read-path §3): the picture input-hash over
    {levels, backed token identity hashes, km structural projection}; governs
    cache coherence."""
    return _hash_payload(_IN_TAG, {
        "levels": levels,
        "tokens": backed,
        "km_structural": km_structural,
    })


def _latest_accepted_step(store):
    """step_id of the LATEST ACCEPTED-APPEND computation entry — accepted
    entries whose input_hash is a real store-row token identity (announce and
    other non-token computations never bind; replay entries re-state their
    original's identity). Monotonic never-reused step_ids carry the temporal
    property (write-gates §4); None on a scope without any backed append."""
    accepted_ih = set()
    rows = store.read_store()
    row_identities = set()
    for row in rows:
        ih = _row_identity(row)
        if ih is not None:
            row_identities.add(ih)
    step_id = None
    for entry in store.read_cj():
        if entry.get("kind") != "computation":
            continue
        if entry.get("reason_code") != _ACCEPT_CODE:
            continue
        ih = entry.get("input_hash")
        if ih is None or ih not in row_identities:
            continue  # not an append-backing computation
        accepted_ih.add(ih)
        sid = entry.get("step_id")
        if sid is not None:
            step_id = sid
    return step_id, accepted_ih


def _resolve(sense_id, aliases):
    """Alias resolution at QUERY time (read-path §5): the CURRENT alias map
    resolves alias id -> canonical sense id; identity when absent. Stored
    records are never retro-edited."""
    resolved = aliases.get(sense_id)
    if isinstance(resolved, str):
        return resolved
    return sense_id


def _token_context(store, levels_provider, km):
    """One derivation pass over current stored inputs (three derivations live
    together; the third — the per-sense evidence checksum — stays query-time
    per learning-process §4 and the module's internal ``_evidence_checksum``).

    Returns ``(ih_by_row_index, input_hash, token, picture)`` where
    ``ih_by_row_index`` maps each store-row index to its backed status (None
    for orphan/malformed rows) — shared by the snapshot walk below."""
    km_norm = _km_defaults(km)
    levels = _canonical_levels(levels_provider)
    rows = store.read_store()
    records = _accepted_records(store)
    accepted_ih = {rec.get("input_hash") for rec in records}
    step_id, append_ih = _latest_accepted_step(store)
    backed_rows = [_row_identity(row) for row in rows]
    ih_by_row = [ih if (ih is not None and ih in accepted_ih) else None
                 for ih in backed_rows]
    backed = _backed_hashes(rows, accepted_ih)
    input_hash = _picture_input_hash(
        levels, backed,
        _structural_projection(km_norm["links"], km_norm["aliases"]))
    token = {"input_hash": input_hash, "step_id": step_id}
    picture = _build_picture(levels, rows, ih_by_row, km_norm)
    return ih_by_row, input_hash, token, picture


# ---------------------------------------------------------------------------
# Internal helpers — mastery picture construction
# ---------------------------------------------------------------------------

def _connected_components(nodes, edges):
    """Union-find components over undirected edges; returns a deterministic
    list of sorted member lists (components ordered by their smallest id)."""
    parent = {node: node for node in nodes}

    def find(x):
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    for src, dst in edges:
        ra, rb = find(src), find(dst)
        if ra != rb:
            parent[rb] = ra
    groups = {}
    for node in sorted(nodes):
        groups.setdefault(find(node), []).append(node)
    members = [sorted(group) for group in groups.values()]
    members.sort(key=lambda ids: ids[0])
    return members


def _build_picture(levels, rows, ih_by_row, km_norm):
    """The mastery picture — pure function of (levels, backed token senses,
    km structural state). Frozen keys only; weak_clusters are thematic
    groupings over connected components of the alias-resolved link graph
    (senses outside any link form singletons); the queue carries zero ordering
    semantics beyond the mechanical sort (selection is Docent pedagogy);
    staleness is canonical-id-keyed with the latest backed step per sense."""
    aliases = km_norm["aliases"]

    cluster_nodes = set()
    edges = []
    for link in km_norm["links"]:
        if not isinstance(link, dict):
            continue
        src = _resolve(link.get("src"), aliases)
        dst = _resolve(link.get("dst"), aliases)
        cluster_nodes.add(src)
        cluster_nodes.add(dst)
        edges.append((src, dst))

    backed_senses = set()
    latest_seen = {}
    for idx, row in enumerate(rows):
        if ih_by_row[idx] is None or not isinstance(row, dict):
            continue
        raw_sense = row.get("sense_id")
        if not isinstance(raw_sense, str):
            continue
        sense = _resolve(raw_sense, aliases)
        backed_senses.add(sense)
        sid = row.get("step_id")
        if isinstance(sid, str):
            current = latest_seen.get(sense)
            if current is None or sid > current:
                latest_seen[sense] = sid

    # Sense ids appearing in backed tokens or levels but absent from km links
    # form singleton components (read-path §2) — resolved first so all ids are
    # canonical.
    population = {_resolve(s, aliases)
                  for s in (cluster_nodes | backed_senses | set(levels))}

    weak_clusters = _connected_components(population, edges)

    queue = [{"sense_id": s, "level": levels.get(s)} for s in sorted(population)]
    queue.sort(key=lambda e: ((e["level"] is None),
                              (e["level"] is not None and e["level"]),
                              e["sense_id"]))

    staleness = [{"sense_id": s, "last_seen_step": latest_seen[s]}
                 for s in sorted(backed_senses)]

    return {"weak_clusters": weak_clusters,
            "repetition_queue": queue,
            "staleness": staleness}


def _evidence_checksum(store, sense_id):
    """Derivation 1 (read-path §3 / learning-process §4): the per-sense
    evidence-version checksum — ``EVIDENCE_CHECKSUM_TAG`` over the sense's
    BACKED token identity hashes; recomputed per query, drift recomputed from
    evidence, never a second truth. Internal by design: the frozen public
    surface is AC #1."""
    identities = []
    records = _accepted_records(store)
    accepted_ih = {rec.get("input_hash") for rec in records}
    for row in store.read_store():
        ih = _row_identity(row)
        if ih is None or ih not in accepted_ih:
            continue
        if row.get("sense_id") != sense_id:
            continue
        identities.append(ih)
    return _hash_payload(_EV_TAG, {
        "sense_id": sense_id,
        "token_identities": sorted(identities),
    })


def _matches_history(store, levels_provider, km, presented):
    """True when the presented token matches ANY consistent historical
    {input_hash, step_id} derivation this scope ever held (the stale side of
    the oracle's stale-vs-abort distinction — see ``read_picture``)."""
    return any(snap.get("input_hash") == presented.get("input_hash")
               and snap.get("step_id") == presented.get("step_id")
               for snap in _historical_tokens(store, levels_provider, km))


def _historical_tokens(store, levels_provider, km):
    """Every consistent historical {input_hash, step_id} token this scope ever
    held (chronological replay of committed states; consumed only by the
    layered failed-validation policy in ``read_picture``).

    A store row is durably written BEFORE its accepting CJ entry (whole-or-none
    write order, contract §6), so the CJ sequence alone carries the chronology:
    at each accepted append's chain position the snapshot state is
    {backed-token inventory including that row, latest announced step}. The
    currently injected levels and km ride every snapshot — they are per-call
    injections this layer cannot date (no level history exists here), which is
    deterministic either way. Snapshots dedupe to distinct pairs."""
    km_norm = _km_defaults(km)
    structural = _structural_projection(km_norm["links"], km_norm["aliases"])
    levels = _canonical_levels(levels_provider)

    rows = store.read_store()
    identities = [_row_identity(row) for row in rows]

    identity_pos = {}  # token identity -> store-row index (first occurrence)
    for idx, ih in enumerate(identities):
        if ih is not None and ih not in identity_pos:
            identity_pos[ih] = idx

    history = []
    emitted = set()
    accepted_ih = set()   # countable token identities settled so far
    visible = 0           # rows durably visible at the current position

    def settle(step_id):
        backed = sorted({ih for ih in identities[:visible]
                         if ih in accepted_ih})
        snapshot = _picture_input_hash(levels, backed, structural)
        key = (snapshot, step_id)
        if key not in emitted:
            emitted.add(key)
            history.append({"input_hash": snapshot, "step_id": step_id})

    for entry in store.read_cj():
        if entry.get("kind") == "computation" \
                and entry.get("reason_code") == _ACCEPT_CODE:
            ih = entry.get("input_hash")
            sid = entry.get("step_id")
            if ih is not None:
                accepted_ih.add(ih)
                pos = identity_pos.get(ih)
                if pos is not None and pos + 1 > visible:
                    visible = pos + 1  # its backing row preceded this accept
            if isinstance(sid, str):
                settle(sid)
    # Final settle: everything durable is visible now (current state included);
    # orphan rows (never countable) contribute nothing at any position. When no
    # accepted append ever landed the scope is fresh: the derivation binds
    # step_id None (target-task §Derivations rule 3), settled over the empty
    # inventory — announcements alone do NOT bind a step (announce computations
    # carry announcement input-hashes, never token identities).
    records = _accepted_records(store)
    if records:
        latest_step = None
        for rec in records:
            sid = rec.get("step_id")
            if sid is not None:
                latest_step = sid
        visible = len(rows)
        settle(latest_step)
    else:
        settle(None)
    return history


# ---------------------------------------------------------------------------
# Internal helpers — result shaping and best-effort journaling
# ---------------------------------------------------------------------------

def _result(code, picture, token, attempts, events):
    """The frozen result dict; exit_class derives from the closed table."""
    return {"code": code,
            "exit_class": EXIT_CLASS[code],
            "picture": picture,
            "token": token,
            "attempts": attempts,
            "events": events}


def _refusal_result(code):
    """Refusal result: no picture, no token, zero attempts, no events."""
    return _result(code, None, None, 0, [])


def _draw_ts(store):
    """The single per-invocation timestamp draw (clock failures degrade to
    None rather than escaping — journalling stays best effort)."""
    try:
        return store.clock()
    except Exception:  # noqa: BLE001
        return None


def _inherit_retention(store, step_id):
    """The retention class inherited from the referenced step's announcements
    (read-path §7 precedent: rejected-append entries inherit the step class);
    "formative" when unknown."""
    if step_id is not None:
        for record in store.read_announcements():
            if record.get("step_id") == step_id:
                rc = record.get("retention_class")
                if isinstance(rc, str):
                    return rc
    return _DEFAULT_RETENTION


def _journal_saj_vtr(store, step_id, reason_code, ts):
    """One SAJ version-token-resolution entry under the EXISTING closed field
    set. Best effort: a journalling fault never converts a read into a
    traceback."""
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        store._append_saj({
            "kind": _VTR_KIND,
            "step_id": step_id,
            "reason_code": reason_code,
            "timestamp": ts,
            "retention_class": _inherit_retention(store, step_id),
        })
    except Exception:  # noqa: BLE001 — best-effort journaling, never raises
        pass


def _journal_cj_computation(store, step_id, input_hash, reason_code, ts):
    """One native CJ computation entry recording THIS invocation's own
    computation fact (journal-model §2 closed field set; consensus §2 — never
    an audit restatement). Step binding follows the token's referenced step,
    "unresolved" when None (target-task CJ field-set rule). Best effort."""
    body = {
        "kind": "computation",
        "step_id": step_id if step_id is not None else "unresolved",
        "scope_class": "student",
        "input_hash": input_hash,
        "parameters_ptr": {},
        "applied_rules": [],
        "dropped": [],
        "reason_code": reason_code,
        "timestamp": ts,
        "retention_class": _DEFAULT_RETENTION,
    }
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        _chain_for(store).append(body)
    except Exception:  # noqa: BLE001 — includes ChainIntegrityError
        pass


def _journal_chain_refusal(store, ts):
    """Best-effort CJ chain-verification record for a refused read. On a
    broken chain the verify-before-append discipline leaves the chain file
    byte-unchanged (nothing appended, no growth on refusal); either way a
    journalling fault never escapes."""
    body = {
        "kind": "chain-verification",
        "step_id": "unresolved",
        "scope_class": "student",
        "input_hash": None,
        "parameters_ptr": {},
        "applied_rules": [],
        "dropped": [],
        "reason_code": "tec.read.chain-verify-failed",
        "timestamp": ts,
        "retention_class": _DEFAULT_RETENTION,
    }
    try:
        _os.makedirs(store.data_dir, exist_ok=True)
        _chain_for(store).append(body)
    except Exception:  # noqa: BLE001 — refusal journaling stays best-effort
        pass


def _cache_get(cache, input_hash):
    """Cache lookup guarded against foreign-cache faults (the cache is never
    authoritative anyway: any miss simply rebuilds)."""
    if cache is None:
        return None
    try:
        return cache.get(input_hash)
    except TypeError:
        return None


def _cache_put(cache, input_hash, picture):
    if cache is None:
        return
    try:
        cache.put(input_hash, picture)
    except Exception:  # noqa: BLE001 — cache is disposable, never load-bearing
        pass


def _serve_picture(cache, input_hash, rebuilt):
    """Serve-through-the-cache AFTER re-derivation already happened upstream:
    the cache only skips picture CONSTRUCTION, never the token check. Poisoned
    entries can never be served — anything lacking the frozen three picture
    keys falls through to the re-derived truth."""
    cached = _cache_get(cache, input_hash)
    if isinstance(cached, dict) and set(cached.keys()) == _PICTURE_KEYS:
        return cached
    _cache_put(cache, input_hash, rebuilt)
    return rebuilt


# ---------------------------------------------------------------------------
# Public surface
# ---------------------------------------------------------------------------

def derive_version_token(store, levels_provider=None, km=None):
    """Pure derivation of the current version_token (read-path §3).

    Verifies the CJ chain FIRST — a pure derivation must never read a broken
    chain (contract §6 fail-closed) — then recomputes the picture input-hash
    from current stored inputs and binds the step_id of the latest accepted
    append. Journals NOTHING; cache-independent; deterministic; never raises
    on contract outcomes."""
    if not _chain_ok(store):
        refusal = _refusal_result("tec.read.chain-verify-failed")
        refusal["input_hash"] = None
        refusal["step_id"] = None
        return refusal
    _, input_hash, token, _ = _token_context(store, levels_provider, km)
    return {"code": "tec.read.accepted",
            "input_hash": input_hash,
            "step_id": token["step_id"],
            "token": token}


def read_picture(store, levels_provider=None, km=None, cache=None,
                 version_token=None):
    """The read boundary: verify-before-serving-picture and the layered
    failed-validation state machine (read-path §3, operator ruling
    2026-12-05).

    Flow: (1) chain verify FIRST — a broken chain refuses serving with the
    exit-5 fail-closed code (plus one best-effort CJ chain-verification
    record; SAJ untouched, chain not extended); (2) re-derive the current
    token from stored inputs regardless of cache contents; (3) presented-token
    match -> validated serve; mismatch -> ONE silent fresh re-read: acting on
    the stale picture is forbidden internally, the picture is recomputed from
    current stored evidence, and recovery either proceeds on corrected data
    (exit 0, both SAJ entries under the step, identical result shape apart
    from code/events) or — a token matching NEITHER the pre-call derivation
    NOR any historical consistent derivation (i.e. unresolvable) — aborts as
    an ordinary step (exit 1, picture None, zero evidence growth). Omitted
    token: ordinary fresh read in validated posture (attempts 1).

    Journaled calls grow exactly the prescribed entries: validated/fresh
    +1 SAJ +1 CJ; recovered +2 SAJ +1 CJ; abort +1 SAJ +1 CJ. Returns the
    frozen result dict; never raises on contract outcomes."""
    if not _chain_ok(store):
        _journal_chain_refusal(store, _draw_ts(store))
        return _refusal_result("tec.read.chain-verify-failed")

    _, input_hash, token, rebuilt = _token_context(store, levels_provider, km)

    if version_token is None:
        # Ordinary fresh read — validated posture (state machine rule 3).
        ts = _draw_ts(store)
        _journal_saj_vtr(store, token["step_id"], _R_VALIDATED, ts)
        _journal_cj_computation(store, token["step_id"], input_hash,
                                "tec.read.accepted", ts)
        return _result("tec.read.accepted",
                       _serve_picture(cache, input_hash, rebuilt), token,
                       1, ["validated"])

    presented = version_token if isinstance(version_token, dict) else {}
    if presented.get("input_hash") == input_hash \
            and presented.get("step_id") == token["step_id"]:
        # Validated: BOTH token fields match the fresh derivation.
        ts = _draw_ts(store)
        _journal_saj_vtr(store, token["step_id"], _R_VALIDATED, ts)
        _journal_cj_computation(store, token["step_id"], input_hash,
                                "tec.read.accepted", ts)
        return _result("tec.read.accepted",
                       _serve_picture(cache, input_hash, rebuilt), token,
                       1, ["validated"])

    # First failed validation -> the single silent fresh re-read (state machine
    # rule 2). The oracle's stale-vs-abort distinction: STALE = the presented
    # token is a genuine derivation of an earlier consistent state of THIS
    # scope — its {input_hash, step_id} PAIR matches one this scope actually
    # held before committed writes moved past it; the fresh re-read reconciles
    # and the step proceeds on corrected data. ABORT = the pair matches no
    # current AND no historical consistent derivation (fabricated values):
    # unresolvable by any reread, so recovery is structurally impossible from
    # this call's inputs. Pair semantics are strict on purpose: either field
    # alone matching nothing real is not reconciliation — a plausible-looking
    # half-token (real hash with a fabricated step, or vice versa) never was a
    # derivation of this scope and aborts. A second re-derivation of unchanged
    # stored state can never differ from the first — attempting one would be
    # theater, not validation.
    if _matches_history(store, levels_provider, km, presented):
        # Recovered on corrected data: BOTH SAJ entries under the step's
        # step_id (operator ruling 2026-12-05), one native CJ computation.
        ts = _draw_ts(store)
        _journal_saj_vtr(store, token["step_id"], _R_STALE, ts)
        _journal_saj_vtr(store, token["step_id"], _R_FRESH_REREAD, ts)
        _journal_cj_computation(store, token["step_id"], input_hash,
                                "tec.read.recovered-fresh-reread", ts)
        return _result("tec.read.recovered-fresh-reread",
                       _serve_picture(cache, input_hash, rebuilt), token,
                       2, ["stale", "fresh-reread"])

    # Second failed validation: ordinary step abort. No evidence is recorded on
    # a rejected picture; the abort's own journaling is the only write side
    # effect (store/announcements/scope stay byte-identical).
    ts = _draw_ts(store)
    _journal_saj_vtr(store, token["step_id"], _R_ABORTED, ts)
    _journal_cj_computation(store, token["step_id"], None,
                            "tec.read.step-aborted", ts)
    return _result("tec.read.step-aborted", None, None, 2,
                   ["stale", "aborted"])


class PictureCache(object):
    """Memory-only cache of derived views keyed by the picture input-hash
    (read-path §4). Disposable: invalidation by key change is inherent,
    ``invalidate()`` empties it, construction touches nothing on disk, and the
    cache is NEVER authoritative — every read re-derives from stored inputs
    regardless of cache contents, so poisoned entries can never outrank
    re-derived truth."""

    def __init__(self):
        self._entries = {}

    def get(self, input_hash):
        """The cached picture for ``input_hash``, or None on a miss."""
        return self._entries.get(input_hash)

    def put(self, input_hash, picture):
        """Store one derived view under its input-hash key."""
        self._entries[input_hash] = picture

    def invalidate(self):
        """Empty the cache (every subsequent read re-derives)."""
        self._entries.clear()

    def __len__(self):
        return len(self._entries)