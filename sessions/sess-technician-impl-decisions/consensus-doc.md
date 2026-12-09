# Consensus Document — Technician Implementation Decisions

- **Session:** sess-technician-impl-decisions · **Date:** 2026-12-09
- **Engine:** v2.0.0 (fallback), Moderate, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Operations Engineer (Extended, analyzer-recommended, operator-accepted)
- **Brief:** v1 (CA-3 not intended)
- **Verdict:** Resolved, conditionally — all four roles support; HCD's
  legibility conditions are bound in the SUBJ-001 acceptance gates; no
  blocking reservations remain
- **Anchor:** `technician-contract` 0.1.1 + consensus `sess-technician-journal-model`
  (binding givens); WIP "Technician implementation track" item 1

## Decision

**Six implementation decisions land as an ADR + JSON schema artifacts
outside Documenter scope (AGENTS.md §1.6). No spec text changes.** Every
decision realizes `technician-contract` §3–§7 and the journal-model consensus;
nothing here adds a component, a magnitude, or a spec claim.

### 1. Storage backend (SUBJ-001) — SQLite primary, JSON fallback

- **Primary:** stdlib `sqlite3`, WAL mode, `BEGIN IMMEDIATE` per call,
  `synchronous=FULL` (explicit — WAL does not guarantee durability at
  NORMAL), one DB per Learning-Project root. Store-write and CJ-append live
  in one transaction → whole-or-none and torn-refusal durability become
  engine-structural, not hand-coded.
- **Conditions conjoined from all four roles:** (a) logical-entry-format
  parity — the CJ entry body is canonical JSON in a TEXT column, so a chain
  segment is byte-identical whether it lives in SQLite or a JSONL file;
  (b) one-way JSON→SQLite importer with pinned-anchor provenance columns and
  chain re-verification after load (migration declared a rotation event);
  (c) HCD's **non-coder replay walk** as the first-pass acceptance gate —
  from one CJ entry + pinned config, name the artifacts a non-programmer
  opens and the checks they perform; the walk runs over exported logical
  entries and must pass before durability criteria are weighed; (d)
  `PRAGMA user_version` pinned to `bundle_version`, checked before opening
  any table; (e) `wal_checkpoint(TRUNCATE)` before backup; (f) single-writer
  per project stated as an explicit deployment precondition (NFS/shared-mount
  risk clause).
- **Fallback:** JSON file-per-student (write-temp → fsync → `os.replace()`
  + external lock; identical parity rules; identical durability vocabulary).
  Selected automatically when the startup environment probe finds `_sqlite3`
  absent or the WAL canary failing — the probe is three lines of stdlib and
  its decision is recorded in the startup output.
- **Scope of authority:** the Technician never purges; course-end purge is
  scoped deletes within the shared DB under retention-owner authority
  (`retention-dynamics` §5).

### 2. Hash canonisation (SUBJ-002) — SHA-256 + versioned canon

- **Digest:** `hashlib.sha256` over UTF-8 canonical JSON: RFC 8785-style
  (recursive key sort, compact separators `(",", ":")`, no whitespace
  padding, `ensure_ascii=True`, timestamps as fixed-precision ISO-8601 UTC
  or int epoch-ms). Serializer spec frozen byte-for-byte in the ADR.
- **Domain separation:** every hashed payload prefixed with a literal tag —
  `"tec-cj-entry/v1:"`, `"tec-input-hash/v1:"`, `"tec-evidence-checksum/v1:"`
  — closing the cross-context substitution vector.
- **Chain link:** `entry[i].hash = SHA256(tag || canon_json(body_i ||
  entry[i-1].hash))`; genesis = SHA256 of a scope-bound tag string; rotation
  anchors hash the previous segment head under the same construction.
- **Versioning:** `canon_version` bound into the bundle format-version pair;
  the startup check (§4) validates `{bundle_version, canon_version}` together
  before scope resolution; mismatch refuses writes with a dual observed-vs-
  required pair in the refused CJ entry; never reinterpret across canon
  versions; migration is rotate-at-anchor only.
- **Conformance proof:** the bundle ships a golden test-vector file (known
  digests for fixture entries); forced canon-drift simulation is a Phase-0
  acceptance test proving fail-closed refusal, not silent rehash.

### 3. Decay formula placeholder (SUBJ-003) — declarative, zero literals

- **Artifact shape (merged):** `{"formula": "power_law_v1", "slots": {...},
  "params": {...}, "params_version": "<semver>"}` — a closed-enum formula id
  selecting a compiled-in template with named slots (no `eval` on arbitrary
  strings); magnitudes live in config only, resolved through the parameter
  pointers CJ entries already carry.
- **Placeholder posture:** ships **unvalued** — named slots, declared bounds
  as named references, values inherited by pointer from `retention-dynamics`
  §7 consensus baselines post-pilot. Normative sentence: **any valued
  constant appearing in a spec-adjacent placeholder artifact is a defect.**
  Phase 4 is unblocked because the slot set is complete.
- **Config integrity:** artifacts are digest-addressed (config checksum over
  canonical serialization); `params_version` resolved against the registry
  at append time — pointer integrity is validated, never assumed from a
  possibly-corrupted stdin.
- **Replay resolution:** pinned config snapshot is **offline-resolvable from
  the stored snapshot** — "configuration alone" (§7) means self-contained;
  the snapshot travels with the record, no out-of-band fetch.

### 4. JSON stdin/stdout schema (SUBJ-004) — two envelopes, disjoint exits

- **Envelope:** two objects, one per direction — `tec.in.v1` / `tec.out.v1`
  — with `additionalProperties: false` everywhere, shared `$defs` for
  identifier regexes and namespace-code patterns, in-envelope required
  `schema_version`, 128-char caps on free fields, and an output-side
  validator pass (defense in depth). Every input field is a closed-enum
  string, an identifier matching the registered alphabet, or a pointer —
  free text has no legal destination and fails validation with a namespaced
  code.
- **Professor channel:** `professor_summary` stays **in-process, off the
  agent-output path** (contract §7); the stdout envelope carries
  result/journal_ref/codes only. The in-bundle reason-code glossary ships as
  documentation-in-package (keyed by namespace owner, regenerated from
  allocations — honors the no-unified-registry rule), with annex pointers
  permitted in the shipped doc file (JSON-only rules govern emitted output,
  not bundled files).
- **Exit-code table (merged, disjoint):** `0` accept (+result/journal
  payload) · `1` gate-chain reject (SAJ per substrate rule) · `2`
  envelope-validation refusal (refused CJ if scope resolvable, else minimal)
  · `3` startup format-version/canon refusal (refused CJ scope-unresolved,
  observed-vs-required pair) · `4` scope-validation refusal (refused CJ,
  scope class) · `5` chain-verification failure (fail-closed, scope locked,
  verification-outcome CJ) · `6` internal error (catch-all, **no traceback
  or free text ever reaches stdout/stderr**, fail-closed, best-effort
  refused CJ — completeness is a declared residual). One outcome = exactly
  one namespaced code = exactly one exit class.
- **Idempotent replay:** same `step_id` + same inputs → byte-identical
  observable payload; the replay invocation leaves its **own minimal CJ
  entry** (fresh true timestamp, `replay-of` pointer to the original entry
  hash, retained retention class) written under the same transaction
  discipline — rejection/replay facts stay journaled before exit. Phase-0
  acceptance test: byte-identical repeated invocation.
- **Mechanical checks:** one-call-one-scope is schema-enforced (exactly one
  `student_scope` value; mixed scopes structurally unrepresentable → refusal
  collapses to schema violation); idempotency via a per-scope `step_id →
  result-pointer` index in the same transaction.

### 5. `student_id` format (SUBJ-005) — opaque UUID v4

- **Format:** UUID v4, lowercase canonical form, max length 36. Anchored
  version/variant-pinned regex `^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`
  applied after case normalization, **before any hashing, filename
  construction or SQL-key use**; whole-reject on mismatch (never a sanitized
  accept). ULID rejected — its timestamp prefix leaks enrollment-time
  correlation with no sorting requirement in the contract; recorded as
  ADR-deferred behind a concrete operator requirement, not a hypothetical.
- **No-composition rule (normative):** identity-bearing substrings (course
  code, surname initials, enrollment numbers) are forbidden — the id carries
  zero personal or curricular structure, satisfying the hash-vs-value
  posture by construction.
- **Operator triage:** any alias/triage surface is **operator-owned,
  outside the bundle** (Docent-side roster or operator tooling), referenced
  by pointer at most; never in CJ entries, never on the agent channel, and
  the Technician validates nothing about it. This keeps no-own-authority
  (§5) intact — no new lifecycle-bearing store inside the tool.

### 6. Bundle shipping (SUBJ-006) — per-Learning-Project

- **Decision:** one bundle per **Learning-Project**, built from pinned
  per-course artifacts under a single core version (the core version is the
  sole compatibility artifact, §3 — the bundle boundary aligns with it).
  Per-course distribution would force per-course bundle pinning forever and
  make the §4 format-version check ambiguous when course bundles disagree.
- **Build manifest (provenance-only metadata):** course source versions,
  core version, config digests, **and the verified ladder depth + anchor
  horizon** — the ladder-depth obligation becomes a deploy-time assertion,
  not per-rung tribal knowledge.
- **Ladder depth stated:** verify the immediately-preceding format up to
  its anchor boundary; deeper history is declared honest loss; one rung per
  bundle upgrade (journal-model §4).
- **Purge semantics:** course-end purge = scoped deletes within the shared
  project DB under retention-owner authority; no separate files.

## Subjects with outcomes

| Subject | Status | Note |
|---|---|---|
| SUBJ-001 storage backend | Agreed | SQLite primary + conjoined conditions + auto JSON fallback |
| SUBJ-002 hash canon | Agreed | SHA-256 + RFC 8785-style canon + domain tags + canon_version pair |
| SUBJ-003 decay placeholder | Agreed | declarative closed-enum + zero literals + digest-addressed config |
| SUBJ-004 JSON schema | Agreed | two envelopes + disjoint exit table + in-process professor channel |
| SUBJ-005 student_id | Agreed | opaque UUID v4 + no-composition + out-of-bundle triage |
| SUBJ-006 bundle shipping | Agreed | per-Learning-Project + provenance build manifest |

## Conflicts and disagreements

Resolved in Discussion Round 1: (1) ULID vs UUID v4 — conceded to UUID v4;
(2) exit-code table collision — merged into R&S's disjoint 0–6 table;
(3) formula string vs declarative params block — merged into closed-enum
template + named slots; (4) alias map ownership — operator-owned, outside
the bundle, Technician validates nothing; (5) replay journaling — own
minimal CJ entry with `replay-of` pointer, byte-identical copied payload.

## Reservations

- **HCD:** conditional on the non-coder replay walk as a first-pass gate,
  zero-literals in placeholder artifacts, and the in-process professor
  channel — all bound in the decisions above; closes at landing.
- **R&S:** conditional on canon_version in the format-version pair and the
  catch-all no-traceback guarantee — bound in SUBJ-002/004.
- **Operations:** conditional on the environment probe and the build-manifest
  ladder assertion — bound in SUBJ-001/006.
- **Architect:** no structural objection; parity rule makes the backend
  choice reversible.

## Open questions

- ~~Pilot filesystem: shared/network storage in play?~~ **Resolved:**
  local disk — SQLite WAL works as designed; environment probe retained in
  ADR as protection against future relocation; JSON fallback is insurance,
  not the primary path.
- ~~First pilot: more than one course per Learning-Project?~~ **Resolved:**
  one course — purge operates as truncate/destroy of the project DB (scoped
  deletes remain the universal mechanism for future multi-course projects);
  chain carries a single anchor regime; build manifest simplifies.
- ~~Rotation-anchor following for the human replay walk: mechanical or
  stated limit?~~ **Resolved:** tooling required — anchor-following is not
  mechanical for a non-coder Professor; the replay tool follows anchors
  automatically; the ADR states the honest limit (human walks via tooling,
  not by hand).

## Action items

- [ ] Produce the ADR document + JSON schema files as implementation
  artifacts (outside Documenter scope, AGENTS.md §1.6); operator approve
  unlocks Phase 0. — `scope: task`
- [ ] WIP.md: mark implementation-track item 1 done with this consensus;
  Phase 0 ready. — `scope: task`
- [ ] Deployment precondition to record in the ADR risk section: single
  writer per project; `_sqlite3` absence ⇒ JSON fallback primary. —
  `scope: task`

## Project-Wide Findings

— None raised this session (no project-wide marks at capture).

## Backlog line

- — No cross-session findings.

## Appendix A: task findings and downgrade log

**Task findings.**

- Convergent (all four roles): SQLite delivers whole-or-none structurally;
  JSON file-per-student needs hand-rolled atomicity — SQLite primary, JSON
  fallback.
- Convergent (Architect + R&S + Operations): canon version must ride inside
  the format-version pair; unversioned canon drift is an availability or
  idempotency outage.
- Convergent (HCD + R&S + Operations): zero valued literals in placeholder
  artifacts; digest-addressed config; offline-resolvable snapshots.
- Convergent (Architect + R&S): opaque UUID v4; ULID's temporal prefix and
  course-scoped strings both leak structure.
- Convergent (Architect + Operations): per-Learning-Project bundle built
  from pinned per-course artifacts; ladder depth as a manifest assertion.

**Downgraded critical findings.**

- None. No invalid-justification downgrades applied; the Architect's
  SUBJ-001 high finding was adopted as the decision, not downgraded.

## Appendix B: conflicts and disagreements (full text)

1. **Storage backend** — Phase 2: Architect SQLite-first with migration
   path; Operations SQLite WAL per-project; R&S SQLite with fsync ordering;
   HCD acceptable-but-legibility-gated. Round 1: conjoined conditions,
   auto-fallback probe, replay walk as first gate. Resolved.
2. **student_id** — Architect ULID-if-sorting; R&S UUID v4 flatly; HCD
   alias map for triage. Round 1: UUID v4 conceded; alias surface moved
   outside the bundle (operator-owned). Resolved.
3. **Exit codes** — Operations {0–4}; R&S disjoint {0, 2–7}. Round 1:
   merged into R&S's locus-disjoint 0–6 table with journal side-effects.
   Resolved.
4. **Decay placeholder** — Operations declarative params block; Architect
   formula string with named slots; HCD zero-literals ban. Round 1: merged
   — closed-enum template + named slots + digest-addressed config +
   normative defect sentence. Resolved.
5. **Replay journaling** — Architect: own minimal CJ entry per replay;
   R&S: byte-identical payload + rejection-side-durable; Operations: not
   blocking. Round 1: replay = own CJ entry (`replay-of` pointer, fresh
   timestamp), copied payload byte-identical. Resolved.