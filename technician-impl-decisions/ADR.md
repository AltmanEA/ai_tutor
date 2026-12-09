# Technician Implementation Decisions — ADR

**Status:** Accepted  
**Date:** 2026-12-09  
**Consensus:** `sess-technician-impl-decisions` (fallback Council, Moderate, 1 discussion round)  
**Contract anchor:** `technician-contract` 0.1.1 + `sess-technician-journal-model` consensus  
**Scope:** Implementation artifacts outside Documenter control (AGENTS.md §1.6)

---

## Context

The Technician (`project-concept` §3: supporting software, not an agent) requires six system-component decisions before Phase 0 implementation: storage backend, hash canonisation, decay formula placeholder, JSON stdin/stdout schema, `student_id` format, and bundle shipping model. These decisions realize `technician-contract` §3–§7 and the journal-model consensus without adding components, magnitudes, or spec claims.

**Boundary litmus (WIP session conventions):** No new system component — no stored state, UI, API, storage, alerting, renderer contract, scheduler or runtime gate beyond the named gates.

---

## Decision 1: Storage Backend (SUBJ-001)

### Decision

**SQLite primary, JSON fallback with automatic environment probe.**

- **Primary:** stdlib `sqlite3`, WAL mode, `BEGIN IMMEDIATE` per call, `synchronous=FULL` (explicit — WAL does not guarantee durability at NORMAL), one DB per Learning-Project root.
- **Fallback:** JSON file-per-student (write-temp → fsync → `os.replace()` + external lock).

### Rationale

The contract's core durability requirement (§6) is *no store write without its CJ disposition and no CJ entry without its store-side disposition* — a two-artifact cross-store invariant. SQLite puts both in one transaction, making whole-or-none and torn-refusal durability engine-structural rather than hand-coded. JSON file-per-student requires manual atomicity discipline (temp+fsync+rename) and external locking, which is recoverable but adds custom machinery.

### Conditions (conjoined from all four roles)

1. **Logical-entry-format parity:** CJ entry body is canonical JSON in a TEXT column; chain segment byte-identical whether in SQLite or JSONL.
2. **One-way JSON→SQLite importer** with pinned-anchor provenance columns and chain re-verification after load (migration declared a rotation event).
3. **Non-coder replay walk** as first-pass acceptance gate: from one CJ entry + pinned config, name artifacts a non-programmer opens and checks they perform; walk runs over exported logical entries and must pass before durability criteria are weighed.
4. **`PRAGMA user_version`** pinned to `bundle_version`, checked before opening any table.
5. **`wal_checkpoint(TRUNCATE)`** before backup.
6. **Single-writer per project** stated as explicit deployment precondition (NFS/shared-mount risk clause).

### Environment probe

At startup, three lines of stdlib:
```python
import sqlite3  # probe 1: module present?
# probe 2: WAL canary in target directory
# probe 3: select backend (SQLite → JSON fallback)
```
Decision recorded in startup output alongside `bundle_version`/`canon_version`.

### Deployment preconditions (resolved 2026-12-09)

- **Pilot filesystem:** local disk — WAL works as designed; probe retained for future relocation protection.
- **Purge semantics:** one course per project — truncate/destroy entire project DB; scoped deletes remain universal mechanism for future multi-course projects.
- **Technician never purges;** course-end purge executes under retention-owner authority (`retention-dynamics` §5).

### Migration path

Logical-entry-format parity makes the backend choice reversible. If pilot reality shows SQLite costs dominate (readability, upgrade ladder), flip to JSONL + flock with documented torn-tail reconciliation — parity of entry format makes the flip cheap either direction.

---

## Decision 2: Hash Canonisation (SUBJ-002)

### Decision

**SHA-256 over RFC 8785-style canonical JSON with domain-separation tags and versioned canon.**

### Canon rules

- **Digest:** `hashlib.sha256` over UTF-8 canonical JSON:
  - Recursive key sort
  - Compact separators `(",", ":")`
  - No whitespace/newline padding
  - `ensure_ascii=True`
  - Timestamps as fixed-precision ISO-8601 UTC or int epoch-ms
- **Serializer spec frozen byte-for-byte** in this ADR.

### Domain separation

Every hashed payload prefixed with literal tag:
- `"tec-cj-entry/v1:"` — CJ chain entries
- `"tec-input-hash/v1:"` — input hashes (identifier/structural fields only)
- `"tec-evidence-checksum/v1:"` — evidence-version checksums

Closing the cross-context substitution vector.

### Chain link construction

```
entry[i].hash = SHA256(tag || canon_json(body_i || entry[i-1].hash))
```

- Genesis hash = SHA256 of scope-bound tag string
- Rotation anchors hash previous segment head under same construction

### Versioning

- `canon_version` bound into bundle format-version pair
- Startup check (§4) validates `{bundle_version, canon_version}` together before scope resolution
- Mismatch refuses writes with dual observed-vs-required pair in refused CJ entry
- Never reinterpret across canon versions; migration is rotate-at-anchor only

### Conformance proof

- Bundle ships golden test-vector file (known digests for fixture entries)
- Forced canon-drift simulation is Phase-0 acceptance test proving fail-closed refusal, not silent rehash

---

## Decision 3: Decay Formula Placeholder (SUBJ-003)

### Decision

**Declarative closed-enum template with named slots; zero valued literals.**

### Artifact shape (merged)

```json
{
  "formula": "power_law_v1",
  "slots": {
    "decay_rate": {"bound": "[named bound refs only]"},
    ...
  },
  "params": {...},
  "params_version": "<semver>"
}
```

- Closed-enum formula id selects compiled-in template (no `eval` on arbitrary strings)
- Magnitudes live in config only, resolved through parameter pointers CJ entries carry

### Placeholder posture

- Ships **unvalued** — named slots, declared bounds as named references
- Values inherited by pointer from `retention-dynamics` §7 consensus baselines post-pilot
- **Normative sentence:** any valued constant appearing in a spec-adjacent placeholder artifact is a defect
- Phase 4 unblocked because slot set is complete

### Config integrity

- Artifacts digest-addressed (config checksum over canonical serialization)
- `params_version` resolved against registry at append time
- Pointer integrity validated, never assumed from possibly-corrupted stdin

### Replay resolution

Pinned config snapshot **offline-resolvable from stored snapshot** — "configuration alone" (§7) means self-contained; snapshot travels with record, no out-of-band fetch.

---

## Decision 4: JSON stdin/stdout Schema (SUBJ-004)

### Decision

**Two envelopes with disjoint exit table; professor channel in-process.**

### Envelope shape

Two objects, one per direction:
- `tec.in.v1` — request envelope
- `tec.out.v1` — response envelope

Requirements:
- `additionalProperties: false` everywhere
- Shared `$defs` for identifier regexes and namespace-code patterns
- In-envelope required `schema_version`
- 128-char caps on free fields
- Output-side validator pass (defense in depth)

Every input field is:
- Closed-enum string, OR
- Identifier matching registered alphabet, OR
- Pointer (config key + version)

Free text has no legal destination and fails validation with namespaced code.

### Professor channel

`professor_summary` stays **in-process, off the agent-output path** (contract §7). Stdout envelope carries result/journal_ref/codes only.

In-bundle reason-code glossary ships as documentation-in-package (keyed by namespace owner, regenerated from allocations — honors no-unified-registry rule). Annex pointers permitted in shipped doc file (JSON-only rules govern emitted output, not bundled files).

### Exit-code table (merged, disjoint)

| Code | Meaning | Journal side-effect |
|---|---|---|
| 0 | accepted (+result/journal payload) | computation record appended |
| 1 | gate-chain reject | SAJ per substrate rule |
| 2 | envelope-validation refusal (input schema invalid) | refused-invocation CJ if scope resolvable, else minimal |
| 3 | startup format-version/canon mismatch refusal | refused CJ (scope-unresolved), observed-vs-required pair |
| 4 | scope-validation refusal | refused CJ (scope class) |
| 5 | chain-verification failure — fail-closed, scope locked | verification-outcome CJ |
| 6 | internal error — catch-all, no traceback, fail-closed | best-effort refused CJ; completeness is declared residual |

**One outcome = exactly one namespaced code = exactly one exit class.**

No traceback or free text ever reaches stdout/stderr (catch-all internal-error mapping).

### Idempotent replay

- Same `step_id` + same inputs → byte-identical observable payload
- Replay invocation leaves **own minimal CJ entry**: fresh true timestamp, `replay-of` pointer to original entry hash, retained retention class
- Written under same transaction discipline — rejection/replay facts stay journaled before exit
- Phase-0 acceptance test: byte-identical repeated invocation

### Mechanical checks

- **One-call-one-scope:** schema-enforced (exactly one `student_scope` value; mixed scopes structurally unrepresentable → refusal collapses to schema violation)
- **Idempotency:** per-scope `step_id → result-pointer` index in same transaction

---

## Decision 5: `student_id` Format (SUBJ-005)

### Decision

**Opaque UUID v4, lowercase canonical form.**

### Format

- UUID v4
- Lowercase canonical form
- Max length 36
- Anchored version/variant-pinned regex:
  ```
  ^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$
  ```
- Applied after case normalization, **before any hashing, filename construction or SQL-key use**
- Whole-reject on mismatch (never sanitized accept)

### ULID rejected

Timestamp prefix leaks enrollment-time correlation with no sorting requirement in contract. Recorded as ADR-deferred behind concrete operator requirement, not hypothetical.

### No-composition rule (normative)

Identity-bearing substrings forbidden:
- Course code
- Surname initials
- Enrollment numbers

Id carries zero personal or curricular structure, satisfying hash-vs-value posture by construction.

### Operator triage

Any alias/triage surface is **operator-owned, outside the bundle** (Docent-side roster or operator tooling), referenced by pointer at most:
- Never in CJ entries
- Never on agent channel
- Technician validates nothing about it

Keeps no-own-authority (§5) intact — no new lifecycle-bearing store inside tool.

---

## Decision 6: Bundle Shipping (SUBJ-006)

### Decision

**Per-Learning-Project bundle built from pinned per-course artifacts.**

### Rationale

Core version is sole compatibility artifact (§3) — bundle boundary aligns with it. Per-course distribution would force per-course bundle pinning forever and make §4 format-version check ambiguous when course bundles disagree.

### Build manifest (provenance-only metadata)

- Course source versions
- Core version
- Config digests
- **Verified ladder depth + anchor horizon**

Ladder-depth obligation becomes deploy-time assertion, not per-rung tribal knowledge.

### Ladder depth stated

- Verify immediately-preceding format up to its anchor boundary
- Deeper history is declared honest loss
- One rung per bundle upgrade (journal-model §4)

### Purge semantics (resolved 2026-12-09)

- **One course per project:** course-end purge = truncate/destroy entire project DB
- Scoped deletes remain universal mechanism for future multi-course projects
- Course-end purge executes under retention-owner authority; Technician never purges

---

## Resolved Open Questions (2026-12-09)

### OQ-1: Pilot filesystem

**Question:** Shared/network storage in play?  
**Answer:** Local disk — SQLite WAL works as designed; environment probe retained in ADR as protection against future relocation; JSON fallback is insurance, not primary path.

### OQ-2: Courses per Learning-Project

**Question:** More than one course per Learning-Project?  
**Answer:** One course — purge operates as truncate/destroy of project DB; chain carries single anchor regime; build manifest simplifies.

### OQ-3: Rotation-anchor following

**Question:** Mechanical or stated limit for human replay walk?  
**Answer:** Tooling required — anchor-following is not mechanical for non-coder Professor; replay tool follows anchors automatically; ADR states honest limit (human walks via tooling, not by hand).

---

## Consequences

### Positive

- SQLite delivers whole-or-none structurally; torn-refusal durability engine-guaranteed
- Canonical hashing with domain tags closes substitution vectors
- Declarative decay placeholder unblocks Phase 4 without false precision
- Two-envelope schema with disjoint exits prevents agent-channel leaks
- Opaque UUID v4 satisfies hash-vs-value posture by construction
- Per-Learning-Project bundle aligns with core version boundary

### Negative / Mitigations

- SQLite readability for non-coder Professor degraded → mitigated by logical-entry-format parity + replay tool
- WAL companion files (`-wal`, `-shm`) complicate backup → mitigated by `wal_checkpoint(TRUNCATE)` precondition
- JSON fallback requires manual atomicity → mitigated by identical parity rules and durability vocabulary
- Zero-literals constraint may feel restrictive → mitigated by named-slot completeness (Phase 4 unblocked)

### Neutral

- Environment probe adds three lines of stdlib (negligible cost, high value)
- Golden test-vector file ships in bundle (cheap provenance, aligns with build-manifest philosophy)

---

## Compliance

- **Boundary litmus:** No new system component — all decisions realize existing contract §3–§7
- **Magnitudes as configuration:** Decay placeholder zero literals; all magnitudes config-owned
- **No-own-authority (§5):** Technician never purges; triage surface operator-owned, outside bundle
- **Documenter scope:** This ADR + JSON schemas are implementation artifacts (AGENTS.md §1.6), not tracked by manifest, not routed through Documentation Worker

---

## Approval

**Operator approve:** 2026-12-09 (in-chat reply "одобряю" to the approve object: «ADR + JSON schemas по consensus `sess-technician-impl-decisions`»)

**Unlocks:** Phase 0 — Infrastructure (WIP "Technician implementation track" item 2)

---

## References

- `technician-contract` 0.1.1 (`docs/spec/technician-contract/index.md`)
- Consensus `sess-technician-journal-model` (`sessions/sess-technician-journal-model/consensus-doc.md`)
- Consensus `sess-technician-impl-decisions` (`sessions/sess-technician-impl-decisions/consensus-doc.md`)
- WIP "Technician implementation track" (`WIP.md`)
- AGENTS.md §1.6 (Documentation Separation)
- `retention-dynamics` 0.2.0 §7 (consensus baselines, post-pilot values)