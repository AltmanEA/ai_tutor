# Technician Contract
id: technician-contract
Version: 0.3.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/technician-contract.changes.md

Contract-level specification of the Technician (`project-concept` §3: supporting software, not an agent) as a composition shell over `technician-write-gates` §1–§8, `technician-read-path` §1–§7, `technician-retention-dynamics` §1–§9, `calibration-telemetry` §1–§6, `professor-vocabulary` (boundary only), `learning-process` §1–§4, `material-format` §6 and `material-authoring-contract` §2–§6, cited by pointer — never restated. Form per consensus `sess-technician-form` (2026-11-30); skeleton and two-tier enforcement per `sess-technician-spec-readiness` (2026-12-09, operator rulings D2/D4/D7); journal model and lifecycle per `sess-technician-journal-model` (2026-12-09); shell resolutions per `sess-technician-spec` (2026-12-09). Magnitudes are calibration/operations-owned configuration: named as bounds and invariants, never valued.

## 1. Scope

- In scope: composition rule; component shell and function inventory; invocation contract (incl. startup format-version check); generalized no-own-authority; tool-boundary runtime-gate observables; journal composition and lifecycle (CJ/SAJ/CRJ); audit split and two-channel output; residual aggregation and boundary litmus.
- Out of scope: annex internals; storage schemas, file layout, locking; APIs, transports, schedulers; packaging and delivery mechanics; magnitudes and schedules; prompt text; external Professor workflows and any external viewer (operator ruling D4; provenance annotations of external actors only); calibration adaptation (AI-2); `professor-vocabulary` behavioural enum values; `assistant-contract` §7 delegatable-class list (owned there; BLG-sess-tec-2 closed at this revision, 2026-12-09).
- **Magnitudes are calibration/operations-owned, never re-valued here** (`retention-dynamics` §7): OQ-6 values, thresholds, spacing, N, caps, windows, rotation intervals and verification frequencies appear nowhere in this document by value.
- Glossary terms verbatim (`glossary`): Professor, Assistant, Technician, Docent, Student, step evidence token, retention level, retention class; «Лаборант» = **Technician**.

## 2. Composition and pointer discipline

| Owner | Cited clauses |
| --- | --- |
| `technician-write-gates` §2–§8 | gate chain and {accept, reject} taxonomy; count-once checksum and blind-spot set; monotonic ordering; purpose-flag gate; default-deny `retention_class`; re-offer counter; SAJ as sole learning-process enumeration surface; uniformity promises |
| `technician-read-path` §2–§7 | mastery picture as pure function; `version_token` and failed-validation policy; cache invalidation; alias resolution; error-kind boundary; read audit |
| `technician-retention-dynamics` §2–§9 | level fold; diminishing refresh; purge and retirement (`§5`: sole purge authority); namespace map; magnitudes as configuration; calibration boundaries |
| `calibration-telemetry` §1–§6 | signals; on-demand placement and firewall; adaptation closure; aggregates and validation slice |
| `professor-vocabulary` §§2–3, 5–8 | boundary and governance only; enum values outside |
| `learning-process` §1–§4 | channels; step model; modes; stored inventory, token schema, no-new-stored-categories rule |
| `material-format` §6 | validation errors (errors, not warnings) |
| `material-authoring-contract` §2, §3, §4, §5, §6 | write enforcement; batch-commit primitive and staging lifecycle; CRJ ownership; checkpoint trigger obligation; crash-and-replay residual |
| `assistant-contract` §7 | label and progressive-disclosure pattern (consumed by pointer) |
| `project-concept` §3 | Technician is software; material-as-data; roles |
| `learning-process` §2 | step announcement, context finalization and progress call points |

- **Pointer rule:** cite by stable pointer; no restatement of any annex norm; no second source of truth; a cited norm changes with its owner and this contract follows. The `learning-process` §4 table stays the normative annex index — this contract adds no rival index (its sixth pointer lands there post-landing, not here).
- **Consensus provenance rule.** Consensus documents are decision provenance, never norm carriers: every clause binds from its own text and cites its deciding consensus name-inline only; no clause points into `sessions/`.
- **Dual-layer split:** every clause is structurally auditable (its observable named) or a declared, never-gated behavioral promise; no claim sits in the gap.

## 3. Component shell

One deterministic Python-CLI tooling package (zero-install bundle, stdlib only, no daemon): stateless, one process per call, JSON stdin/stdout, no LLM inside (`sess-technician-form`). Delivered from Core as a versioned bundle; the core version is the sole compatibility artifact. Each inventory entry labels a call point it realizes (`learning-process` §2 announcement and progress points, per `sess-technician-form` SUBJ-004) or an owning annex's behavior it executes, and adds no format and no behavior beyond that label. Callers and consumers are only Docent and Assistant (`sess-technician-form` SUBJ-004); Professor-authenticated in-process operations (purge, vocabulary, retention-fold, checkpoint evaluation) are Professor-channel operations outside the agent-path caller taxonomy (operator rulings, `sess-technician-impl-phase6b`):

| Function | Caller → consumer | Label (call point / owning behavior) |
| --- | --- | --- |
| Material validation | Assistant → Assistant | `material-format` §6; `material-authoring-contract` §2 |
| Step announcement and counting | Docent → Docent | `learning-process` §2 step announcement; `write-gates` §3–§4 |
| Structural context minimization | Docent → Docent | `learning-process` §2 context finalization; §6 discard-trace shape |
| Progress write | Docent → Docent | `learning-process` §2 progress points; `write-gates` §2–§8 |
| Progress read (mastery picture) | Docent → Docent | `read-path` §2–§7 |
| Memory/forgetting computation, candidate selection | Docent → Docent | `read-path` §2; `retention-dynamics` §2–§4; the pedagogical choice stays with the Docent |
| Material batch commit & checkpoint evaluation | Assistant → Assistant | `material-authoring-contract` §2 write-boundary reuse; §3 batch-commit primitive (staging, atomic commit, discard; landing at the canonical `materials/` home); §5 checkpoint evaluation (Professor-triggered, Technician-executed, Professor-authenticated in-process channel) |

External-actor provenance annotation (consensus `sess-tec-material-publish-v2`): git fixation of published `materials/` bytes (`material-authoring-contract` §3 canonical home) is performed by the flow-executing principal outside this tooling; the tool never invokes `git` and holds no versioning authority — the annotation records an external workflow, it is not a call point.

Agent-facing output is strictly machine JSON plus exit code, never natural language (`sess-technician-form` SUBJ-005 — extends the material-as-data invariant to the Technician's output). Idempotency is keyed by `step_id`; the inventory carries no magnitude, by value or by name.

## 4. Invocation contract

- **Shape:** `Technician = f(data, step_id, parameters) → (result, journal)` (`sess-technician-form` SUBJ-002); inputs explicit, no state between calls; **one call = one student-scope** (SUBJ-005).
- **Idempotency:** same `step_id` → same observable result, no duplicate side effect.
- **Transport:** JSON stdin/stdout plus exit code; natural language never on the agent-facing path.
- **Startup format-version check** runs **before** scope validation and any chain read (`sess-technician-journal-model` §4). A mismatch refuses writes and emits a CJ refused-invocation entry (scope-unresolved) carrying the **observed-vs-required** version pair, with zero Student-visible differentiation; never delete, reinterpret or append across formats; legacy segments stay readable to their anchor boundary — every bundle must verify the immediately preceding format up to that boundary, deeper history is honest loss (§8). Observed-vs-required and zero-differentiation promises attach to scope-resolved paths and to this refused-entry record only — no Student-visible claim for a session that does not exist.
- Packaging, transport and upgrade mechanics stay implementation.

## 5. No-own-authority

The Technician holds no authority beyond executing deterministic computation in the named stores (`sess-technician-form` SUBJ-003/005; `project-concept` §3 material-as-data): **no write authority** beyond the `learning-process` §4 named stores; **no purge authority** (purge executes only under `retention-dynamics` §5); **no eviction authority** (the tooling holds no independent eviction authority; growth bounds bind as invariants, windows and schedules are configuration, `sess-technician-journal-model` §5); **no pedagogical choice** (computation is the Technician's, the choice among candidates is the Docent's, SUBJ-002/003).

## 6. Runtime-gate enforcement and journal lifecycle

**Two-tier enforcement** (`sess-technician-spec-readiness` §3). Tier 1 — runtime gates for the tool's own behavior; each gate names its outcome vocabulary (abstract `accept`/`reject` + one namespaced reason code) and its observable; verification is mechanical replay of the hash-chained journal. Named gates: five-predicate append chain, fail-closed `retention_class`, monotonic ordering, count-once checksum (`write-gates` §2–§6); layered `version_token` validation (`read-path` §3); purge-authority rejection (`retention-dynamics` §5); scope validation; atomic whole-reject; startup format-version check (§4); JSON-only output; idempotent re-invocation. Tier 2 — declared residuals (§8) consumed by pointer, honestly labelled, never gated. The prompt-contract no-gate precedent governs consumer agents and tier 2 only, not the tool; the audit (§7) sits atop the gates, not instead of them.

### Journal model (consensus `sess-technician-journal-model`)

The journals are **not** the `learning-process` §4 stored inventory: those rules govern the *store*, not the audit journals; CJ is mandated by `sess-technician-form`, SAJ and CRJ are named givens.

| Substrate | Owner | Scope | Retention anchor |
|---|---|---|---|
| **CJ** — computation journal | Technician | one persistent append-only hash chain per student-scope, entries per invocation | course-lifecycle anchor; inherits class of described step/scope; survives purge as documented honest loss |
| **SAJ** — step audit journal | `learning-process` §3, declared in `write-gates` §8 | per student, step-bound | inherits originating step's retention class |
| **CRJ** — correction-round journal | `material-authoring-contract` §4 | per course, authoring side | course audit horizon (`mat` §4) |

CJ event classes: computation records; refused-invocation class (startup version mismatch, wrong/mixed scope); chain-verification outcomes; rotation-anchor entries. SAJ: flagged announcements, announced scopes, gate-chain rejected appends, `version_token` resolution (`read-path` §7), purge entries (`retention-dynamics` §5). CRJ: submission, rejection, correction round, batch discarded, checkpoint evaluation.

**Non-overlap** (verbatim, consensus `sess-technician-journal-model` §1):

> Every fact belongs to exactly one substrate: facts about how the tool computed or refused → CJ; facts about the learning-process evidence lifecycle → SAJ; facts about material authoring → CRJ. An event enumerated on one surface is canonically true there and is referenced elsewhere by pointer (identifier) only; no personal or evidence value is copied across surfaces. Bare "the journal" is banned outside the substrate table; the canonical short names are **CJ**, **SAJ**, **CRJ**.

**Double-enumeration assignments** (same consensus §1):

| Event | Canon | Other surface |
|---|---|---|
| Gate-chain reject, validly scoped append | SAJ (`write-gates` §2/§8) | CJ records its own computation natively, not an audit restatement |
| Wrong/mixed-scope refusal | CJ refused-invocation class | SAJ untouched |
| Startup format-version refusal | CJ refused-invocation class (scope unresolved) | SAJ untouched |
| Chain-verification failure; rotation-anchor entry | CJ | SAJ untouched |
| Purge event | SAJ (`retention-dynamics` §5) | CJ records the executing call's own outcome |
| Purge-during-write conflict | purge occurrence → SAJ | conflicted call's outcome → CJ |
| `version_token` resolution | SAJ (`read-path` §7) | CJ records the call's computation |
| Correction-round events | CRJ (`mat` §4) | — |

**Top-level binding clauses** (auditable, name-only surfaces; consensus `sess-technician-spec`, 2026-12-09):

1. **Cross-scope enumeration ban:** no event may be enumerated on a substrate outside its validated scope; the ban binds CJ, SAJ and CRJ.
2. **Disposition invariant (observable-posture form):** at no observation instant may a store disposition exist without its corresponding CJ entry; intervening windows resolve toward rejection.
3. **Self-contained retention annotation:** every CJ entry carries its retention-class annotation in full (inherited, never chosen by the entry), readable independent of the survival of entries it refers to.

**Input depth** (consensus §2). A CJ entry carries: `step_id` (or a `scope: unresolved` marker on refused invocations); scope class/identifier (never a student identity value); input hashes over identifier/structural fields only; in-force-parameter pointers (never values); applied-rule identifiers; per-dropped-element records `{dropped-id, applying-rule-id}` (the structural exclusion category derives from the rule identifier, never a separate enum owner); result or namespaced reason code; timestamp; retention-class annotation; rotation-anchor entries carry the previous segment's head as a continuity pin.

**Hash-vs-value rule.** Never stored anywhere: raw personal values, free text, material content, narrative payload, cognitive-state labels. Hashed: content-bearing identifiers only, over identifier/structural fields, never raw content. Stored plain: identifiers, structural enums, rule ids, namespaced codes, parameter pointers, timestamps, retention annotations. A field not expressible as identifier or structural enum does not enter CJ.

**Namespacing registration** (operator ruling D7). The contract registers namespaces and ownership only — no literal codes, no unified registry; each owner allocates its own; a new namespace needs this contract owner's allocation plus operator approval: `tec.write.*` (append-boundary and write-refusal outcomes), `tec.read.*` (read-path validation and refusals), `mat.round.*` (`material-authoring-contract`), `prof.voc.*` (`professor-vocabulary` boundary; enum values outside). No cross-namespace reuse; the prefix is chosen by the operation refused, not the cause; each outcome carries exactly one code; refusal entries carry the minimal field set, no content.

**Scope, atomicity, durability.** Scope validation precedes the gate chain; wrong or mixed-scope identifiers → whole rejection, namespaced code, zero writes, one CJ refused-invocation entry (scope class, code, timestamp; no identity, no content); SAJ untouched. **Whole-or-none** (verbatim, consensus §4): no store write without its CJ disposition and no CJ entry without its store-side disposition; a torn or partial state resolves toward **rejection** and is never observable as partial success; recovery is **idempotent re-invocation of the whole call**, never partial resurrection; no automatic rollback is contracted; orphan tokens are never countable. **Torn-refusal durability** (operator ruling, `sess-technician-spec`): a torn refusal resolves **rejection-side-durable** — "refusal stands, writes absent": the refused invocation resolves durable before the journaling side-effect; the CJ entry completes atomically with the refusal fact, never ahead of store writes. **Concurrent same-scope appends:** conflict posture free choice among deterministic contracts, always journaled; every outcome leaves a CJ trace decidable post-hoc; locking and file layout stay implementation. **Chain verification:** verify-before-append and before serving a picture; broken chain fails closed at scope level (appends and picture-reads rejected with a namespaced code, no silent truncate-and-continue); recovery at an anchor boundary; rotation only via a recorded CJ anchor entry carrying the previous segment's head as continuity pin; verification schedule is configuration. **Crash/purge-during-write:** a call completes only against surviving substrate and inherits the surviving class, otherwise rejects whole with its refusal journaled; purge occurrence is SAJ-canon; no shadow content post-purge.

**Lifecycle envelope** (consensus §5). Persistent per-scope CJ chain; per-call-ephemeral with an external anchor is rejected (second authority). Anchor: per-scope horizon tied to the course lifecycle; chain content lifetime never exceeds its anchor's; unbounded growth prohibited in principle (finite bound contract-normative; window sizes, rotation intervals, verification frequency and archive lengths are configuration — named, never valued). CJ entries inherit retention class; a scope-less refusal carries the course-lifecycle class; **CJ survives purge under inherited classes while its evidentiary substrate does not** — the same documented honest loss as `retention-dynamics` §5; with no values in CJ the residue is not a shadow store. **Readability bound:** the verifiable readable span of a chain stays within the configured verification window; exceeding it escalates toward fail-closed, never silent truncate-and-continue (value configuration-owned). **Refusal journaling** (verbatim, consensus §5): every refused invocation produces exactly one CJ refused-invocation entry with the minimal field set (scope class or `unresolved`, namespaced code, observed-vs-required version pair where applicable, timestamp). No identity, no content. **Uniformity** (consensus §5): scope-bound lifecycle observables — chain-verification failures, rotation-anchor writes, purge entries, purge-during-write recoveries, concurrent-conflict outcomes and scope-bound refusals — produce **zero Student-visible differentiation** from ordinary continuation (turn structure, acknowledgment patterns, tone), promise-bound with the stated honesty limit that structural checks cover structure only. Scope-less refusals need fail-closed posture and refusal journaling, **not** a uniformity clause: no Student session exists to differentiate against. **Ownership split:** anchor, rotation-trigger existence, verification obligation and purge survival are contract; magnitudes and schedules are configuration.

**Discard-trace shape** (absorbed from WIP item 3, consensus §6): per-dropped-element `{dropped-id, applying-rule-id}`, identifiers only, no raw content, magnitudes deferred.

## 7. Audit split and two-channel output

- **Agent channel:** strictly machine JSON plus exit code (§3/§4).
- **Professor channel:** an in-process structured **closed-enum JSON field** (operator ruling D4; no external viewer chosen), derived **solely from CJ entries**, deterministic, non-additive, off the agent-output path. Consumption is always mediated by the agent/Docent render; the contract binds field shape only and disclaims pixel-level rendering (implementation).
- **Five sources** (consensus §2): outcome/reason code (incl. namespaced refusal codes); applied-rule id set; per-dropped-element `{id, applying-rule-id}`; scope-validation disposition; and an `audit-fidelity` closed enum (`live`/`evidence-limited`) **derived** from existing annotations (purge-entry presence plus surviving class of referenced entries) — a projection, never a stamped field, never a new stored category. Labels follow the `assistant-contract` §7 self-describing convention; progressive-disclosure parity is a criterion-level disclosure discipline bound to the closed-enum labels themselves — category first, sub-items behind drilldown semantics where applicable — a promise-bound duty sitting with the render, structure-only honesty limit. `evidence-limited` is the expected correct state for a correctly purged scope and never denotes malfunction (promise-bound).
- **Split:** tier-1 gate outcomes and named journal observables are structurally auditable; uniformity, disclosure-parity and non-malfunction readings are declared never-gated promises; §8 residuals are declared, never gated.
- **Pre-pilot audit package:** passive reads over named fields only — CJ timestamps and the evidence-token schema (`learning-process` §4); no new collection, aggregation or alerting exists.
- A non-coder Professor must be able to reproduce a result from the CJ, the stored records and the configuration alone (readiness §3; journal-model §2 replay).

## 8. Residual risk and boundary litmus

**Aggregated residuals** (by pointer to their owners; no new claims, no fabricated predicates; all declared, never gated): read-path uniformity and error-kind boundary (`read-path` §6–§7); chain verification continuity-only — full-history rewrite resistance is not certified (consensus `sess-technician-journal-model` §4); post-upgrade verification beyond the anchor boundary is honest loss (same §4); verification debt — skipped verification outgrowing one ladder rung becomes permanent honest-loss history (aggregates the item above; consensus `sess-technician-spec`); dropped rationale beyond rule identity (journal-model §2); checksum blind-spot set (`write-gates` §3); lifecycle magnitudes as configuration (journal-model §5; `retention-dynamics` §7); telemetry and calibration boundaries (`retention-dynamics` §8; `calibration-telemetry` §3–§6); **refusal-journal completeness** — absence of a refused-invocation CJ entry is undetectable from CJ alone (operator decision, consensus `sess-technician-spec`, 2026-12-09; promise-bound). The disposition invariant, whole-or-none and rejection-side-durable refusals (§6) decide torn cases; no completeness detector is promised or created.

**Boundary litmus** (WIP session conventions; `sess-system-boundaries` D5): no new system component — no stored state, UI, API, storage, alerting, renderer contract, scheduler or runtime gate beyond the named gates. Provenance annotations of external actors permitted; external workflows not modeled.

**Landing obligations** (recorded, not executed here): the `learning-process` §4 sixth pointer and guide pin checks are the separate post-landing sync (WIP item 5); BLG-sess-tec-2 closed post-landing at `assistant-contract` 0.2.0 (WIP item 6, 2026-12-09); manifest regeneration and landing go through the Documentation Worker in one atomic commit after operator approve; per-course vs per-Learning-Project bundle shipping is packaging mechanics — an open question for the first pilot, outside contract text.
