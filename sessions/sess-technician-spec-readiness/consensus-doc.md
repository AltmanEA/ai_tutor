# Consensus Document — Technician Spec Readiness

- **Session:** sess-technician-spec-readiness
- **Date:** 2026-12-09
- **Engine:** v2.0.0 (fallback), Moderate classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Operations Engineer (Extended, analyzer-recommended)
- **Verdict:** Resolved (all four roles support; operator rulings 2026-12-09
  closed the D4/D7/D2 conditions — in-process closed-enum channel,
  top-contract namespacing, one-sentence annex touch; the per-scope
  journal-chain question stays with item 3)
- **Brief:** v1 (CA-3 not intended; open questions are the audit output)

## Decision

### 1. Readiness verdict (SUBJ-007)

`technician-contract` 0.1.0 may open after **one pre-drafting prerequisite**
(`sess-technician-journal-model`, WIP item 3), with **one short pre-landing
session** (`sess-technician-step-context`, WIP item 4, narrowed) and **no
task-attribution session**: WIP item 2 is dropped as a prerequisite;
BLG-sess-tec-2 routes to a post-landing minor extension of
`assistant-contract` §7. The contract is a composition shell in the
`docent-contract` §2 shape plus a two-tier enforcement ruling (§3 below).
Item 1 of the WIP track closes here.

### 2. Composition vs white space (SUBJ-001)

| Owner / area | Composed by pointer | Genuinely new at top level |
|---|---|---|
| `technician-write-gates` | gate chain, reject taxonomy, count-once checksum, monotonic ordering, `retention_class`, re-offer counter, audit-journal rule, uniformity promises | — |
| `technician-read-path` | mastery-picture views, `version_token` derivation/validation, failed-validation policy, cache invalidation, read queries, read-side audit | — |
| `technician-retention-dynamics` | level fold/decay, diminishing reset, purge/retirement, OQ-6/OQ-11 disposition, calibration boundaries | — |
| `calibration-telemetry` | signal set, on-demand placement, firewall, adaptation closure, aggregates, operator slice | — |
| `professor-vocabulary` | error-vocabulary governance (certification, cap, lifecycle) | — |
| `learning-process` §1–§4 | substrate, step, modes, stored inventory, token schema, five annex pointers | — |
| `material-format` §6, `material-authoring-contract` §2/§4 | validation errors, write enforcement, correction-round journal | — |
| Component shell | — | pointer table + magnitudes-are-calibration-owned line; deterministic function inventory with caller/consumer; invocation contract (stateless, one call = one student, JSON + exit code, machine-only output, `f(data, step_id, parameters) → (result, journal)`); no-own-authority rule |
| Runtime-gate enforcement | — | two-tier ruling (§3); exit-code/reason-code vocabulary; hash-chain verification; startup format-version check and failure posture; scope validation / atomicity |
| Journal model | — | substrate naming + non-overlap; input depth; lifecycle envelope; registry namespacing (item 3) |
| Two-channel audit output | — | human-readable summary derived solely from the journal, deterministic, non-additive, off the agent-output path |
| Step announcement | announce semantics already fixed (`learning-process` §2, `write-gates` §3–§4) | context minimization + discard-trace shape (item 4, narrowed) |
| Residual-risk chapter | — | aggregation of annex residuals by pointer, no new claims |

The two obligations that had no spec owner — **machine-readable-only output**
and **generalized no-own-authority** — bind as shell clauses once, by pointer
to `sess-technician-form` SUBJ-003/005 and the owning annex instances
(`retention-dynamics` §5 purge authority; `project-concept` §3 data-not-
instruction), following the `docent-contract` §2 cite-consensus-by-pointer
precedent. Proposed skeleton: (1) Scope · (2) Composition and pointer
discipline · (3) Component shell · (4) Invocation contract · (5) No-own-
authority · (6) Runtime-gate enforcement and journal lifecycle · (7) Audit
split and two-channel output · (8) Residual-risk and boundary litmus.

### 3. Enforcement-shape ruling (SUBJ-002)

**Two tiers, not one inherited split.**

1. **Runtime-gate tier — the Technician's own product behavior.** Bind:
   five-predicate append chain, fail-closed `retention_class`, monotonic
   ordering, count-once checksum, layered `version_token` validation,
   purge-authority rejection, scope validation (wrong scope → reason code),
   atomic whole-reject / no observable partial append, startup format-version
   check, JSON-only agent-facing output, idempotent re-invocation. Each clause
   names gate, outcome vocabulary (accept/reject + reason code) and
   observable; verification is mechanical replay of the hash-chained journal.
2. **Declared-residual tier.** Student-visible uniformity promises,
   diversification targeting, post-course portability, authenticity-of-origin
   limits — consumed by pointer from the annexes, honestly labelled, never
   gated.

The Docent/Assistant prompt-contract precedent (`docent-contract` §9,
`examiner-contract` §8) governs the **consumer agents** and tier 2 only; it
does **not** transfer to the tool itself. The pre-pilot audit package still
exists as passive reads over tier-1 named fields (journal timestamps,
evidence-token schema); the audit sits atop the gates, not instead of them.
A non-coder Professor must be able to reproduce a result from journal +
stored records + config alone.

### 4. Prerequisite list (SUBJ-003/004/005)

- **Item 3 — `sess-technician-journal-model`: CONFIRMED, sole pre-drafting
  gate.** Scope: (a) distinct substrate naming and non-overlap clause
  (operation-scoped computation journal ≠ step audit journal ≠ correction-
  round journal), mirroring `material-authoring-contract` §4's scoped-
  substrate pattern; (b) input depth — hashes + in-force-parameter pointers,
  retention-class inheritance, **never raw personal values** (purge-integrity
  argument, `retention-dynamics` §5); (c) reject/reason-code **namespacing**
  ownership (`tec.write.*`, `tec.read.*`, `mat.round.*`, `prof.voc.*`), each
  existing owner unchanged, no unified registry (operator ruling 2026-12-09);
  `professor-vocabulary`'s behavioural error enum stays outside; (d) one-call-one-student scope
  validation and atomicity observables; (e) journal lifecycle recommendation
  (per-scope horizon anchored to the course lifecycle, chain-verification
  obligation, rotation only via recorded anchor; magnitudes are
  configuration). Annex-touch permission is **narrow** (operator-approved
  2026-12-09): at most one clarifying scoping sentence in `read-path` §7 and
  `write-gates` §8, no substantive change; default no annex change.
- **Item 4 — `sess-technician-step-context`: CONFIRMED, narrowed to a short
  pre-landing session gated on item 3.** Announcement semantics are already
  fixed (`learning-process` §2; `write-gates` §3–§4) and are absorbed into
  the landing. Only structural context minimization + discard-trace shape
  remains (identifiers + applied rules; magnitudes deferred). If item 3's
  input-depth ruling leaves only shape rules, absorb into the landing.
- **Item 2 — `sess-technician-task-attribution`: DROPPED as a prerequisite.**
  `assistant-contract` §7 `[provisional]` predicate (computable
  `f(input) → {accept, reject}`, unclear → escalate) suffices for the
  contract; attribution only decides caller/consumer membership. BLG-sess-
  tec-2 stays open/adjacent and closes by a post-landing minor extension of
  the `[provisional]` list; the `assistant-contract` xref bump happens then,
  not as a separate prerequisite commit.

### 5. In-spec clauses (SUBJ-006 and residual questions)

- **Version-check failure posture** (Operations): bind fail-closed, a
  machine-readable reason code carrying observed-vs-required format version,
  never silent downgrade, zero Student-visible differentiation; name the
  bundle↔store alignment outcome (refusal vs acceptance). Packaging,
  transport and upgrade mechanics stay implementation. No separate session.
- **Isolation/concurrency** (R&S / Operations): bind scope-validation
  behaviour and the observable atomicity rule (torn/partial append never
  observable; conflicting same-scope appends yield both-or-one-reject, all
  decidable post-hoc from the journal). Locking technology and file-level
  partitioning stay implementation residuals; item 3 decides whether these
  ride its scope-validation deliverable.
- **Two-channel audit output** (HCD): bind a short chapter — the agent-facing
  channel is strictly machine JSON; the Professor-facing summary is an
  **in-process structured closed-enum JSON field** derived solely from the
  journal, deterministic, non-additive, off the agent-output path;
  readability via closed enums + the `assistant-contract` §7 label pattern.
  External viewer not chosen (operator ruling 2026-12-09). Rendering
  mechanics are implementation; the no-NL rule guards the agent path, not
  the human audit path. No prerequisite.
- **Magnitude trap** (Architect): the pointer table and Scope carry an
  explicit "magnitudes are calibration-owned, never re-valued" line; the
  function inventory never mentions spacing, N, thresholds or caps by value.
  Carry `learning-process` §4's annex list forward so it does not become a
  rival index after WIP item 6.

### 6. OQ and BLG dispositions

- OQ-9 partially closed by the version-check/alignment clauses; OQ-5
  deferred (namespace/scoping, fails the feature-level litmus); OQ-6
  magnitudes already disposed as configuration bounds by
  `technician-retention-dynamics` §7. No `project-concept` §6 OQ blocks the
  contract.
- BLG-sess-tec-1: resolved; consumed by pointer; not a blocker.
- BLG-sess-tec-2: open, adjacent/post-landing; not a blocker.
- Calibration adaptation (AI-2) and Post-pilot calibration validation stay
  outside this track — pointer only.

## Subjects with outcomes

- SUBJ-001 conditionally agreed (composition table and shell skeleton) ·
  SUBJ-002 agreed (two-tier enforcement ruling) · SUBJ-003 agreed (item 3
  sole pre-drafting gate; journal composition) · SUBJ-004 conditionally
  agreed (item 4 narrowed; absorb-if-shape-only) · SUBJ-005 agreed
  (item 2 dropped; BLG post-landing) · SUBJ-006 agreed (in-spec deployment/
  isolation clauses; OQ-5 deferred) · SUBJ-007 agreed (readiness verdict;
  operator rulings 2026-12-09 recorded below).

## Reservations

- **HCD:** D4 binding target is a top-contract chapter, not a pointer or a
  prerequisite; satisfied by the operator ruling (in-process closed-enum
  JSON field) and the chapter wording in Decision §5.
- **Operations:** D7 registry authority and D4 rendering placement are closed
  by the operator rulings below; the per-scope chain question
  (persistent-per-student vs ephemeral-per-call-with-anchor) remains with
  item 3, which must close it before pilot go/no-go.
- **R&S:** support conditional on the two-tier ruling staying explicit and
  on item 3 settling input depth, registry namespacing and isolation; both
  recorded here.
- **Architect:** no structural objection; composition shell and pointer
  discipline adopted.

## Operator rulings (2026-12-09)

- **D2 annex touch:** approved — at most one clarifying scoping sentence in
  `technician-read-path` §7 and `technician-write-gates` §8; default no annex
  change.
- **D7 registry:** `technician-contract` owns **namespacing only**
  (`tec.write.*`, `tec.read.*`, `mat.round.*`, `prof.voc.*`); existing
  owners unchanged; `professor-vocabulary`'s behavioural error enum stays
  outside.
- **D4 channel:** in-process structured closed-enum JSON field; external
  viewer not chosen.

## Open questions

- Per-scope computation journal: persistent append-only chain keyed by
  student/scope vs ephemeral per-call journal with a hash anchor. Item 3
  settles; affects replay and purge analysis.

## Action items

- [ ] WIP: mark item 1 done; confirm item 3 as sole pre-drafting; narrow
  item 4; drop item 2 to post-landing BLG disposition; update item 5/6
  scope. — implementation file, `scope: task`
- [ ] Write `sess-technician-journal-model` brief (five deliverables of
  Decision §4, narrow annex-touch permission, lifecycle recommendation). —
  `scope: task`
- [ ] After item 3: write `sess-technician-step-context` brief (short,
  narrowed to minimization + discard-trace shape; absorb-if-shape-only). —
  `scope: task`
- [ ] `sess-technician-spec` landing brief: adopt Decisions §2/§3/§5 as the
  binding working frame; no task-attribution prerequisite; close
  BLG-sess-tec-2 only in the post-landing revision. — `scope: task`
- [ ] BLG-sess-tec-2: keep open until the post-landing minor extension of
  `assistant-contract` §7; record the closure point. — `scope: task`
- [ ] Post-pilot calibration validation (AI-2): untouched, pointer only. —
  `scope: task`

## Project-Wide Findings

— None raised this session (no new BLG marks at capture).

## Backlog line

- BLG-sess-tec-1 · resolved (unchanged) · BLG-sess-tec-2 · open (closure
  point: post-landing minor revision of `assistant-contract` §7; not a
  prerequisite).

## Downgraded criticals (transparency)

- R&S finding on the journal model was raised as critical and self-downgraded
  to **verified-bounded** in Discussion Round 1 after Architect/Operations
  established that the three surfaces compose by scoping (naming defect, not
  content conflict). No invalid-justification downgrade applied; the
  consequence is the narrowed item-3 scope above.
