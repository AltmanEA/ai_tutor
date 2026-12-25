# Material Authoring Contract
id: material-authoring-contract
Version: 0.5.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/material-authoring-contract.changes.md

Assistant↔Technician contract shape and mechanisms for learning-material
authoring, fixed by consensus `sess-material-authoring-reconciliation` after
both mode sessions concluded (operator ruling, consensus
`sess-material-authoring-principles`). The mode-invariant core
(docs/spec/material-authoring/index.md sections 1–7) and the mode
detailizations (docs/spec/material-authoring-modes/index.md) are assumed
throughout; nothing here redefines them. Contract level only: normative
properties and guarantees — no storage formats, no APIs, no enforcement
technology stack; numeric bounds are shape normative, magnitudes operational.

## 1. Scope

- In scope: the write-enforcement invariant, the batch-commit primitive and
  staging lifecycle, the correction-round journal surface (carrier, event
  inventory, access rules, retention anchor), the Course Completion
  Checkpoint trigger obligation, and the crash-and-replay residual risk.
- Out of scope: enforcement technology (ACL/capability/wrapper choices),
  byte formats, CLI/API, prompt text, timeout and retention magnitudes,
  consumer-side rendering of state labels; the delegation-ambiguity
  principle (BLG-sess-mat-2) — section 6 notes one constrained symptom only.

## 2. Write-enforcement invariant

- The sole material write boundary **verifies a write-authority that only
  the Technician presents**; the Assistant's endpoint is generate-only —
  no Assistant submission path reaches storage bytes. Mechanically
  impossible means authority verification at the boundary, not behavioral
  discouragement (core section 1, invariant 1). The property is named here;
  the mechanism stack is implementation.
- The **batch-commit primitive is additive** over
  (`technician-write-gates`): per-token accept/reject semantics are reused
  unchanged; no parallel write-boundary surface exists (core section 3).
- The structured input specification body is exactly what the Technician
  needs to validate deterministically and reject with reason codes: atoms
  with typed markers, links, mandatory metadata, and the provenance facts
  of core section 4 (blocking set included). The Technician judges
  conformance only, never content (two-gate orthogonality).

## 3. Staging lifecycle and the batch-commit primitive

- **The batch is the commit unit.** The commit event fires when a batch
  lands, all-or-nothing; correction rounds execute entirely inside the
  batch's staging lifetime — a rejected round returns reason codes and
  commits nothing. This refines core section 3's correction-round commit
  wording (landed same changeset); per-round journal entries remain.
- **One staging area, per-mode formats.** Both modes stage in a single
  region; batch formats are mode-specific (mode A draft batches, mode B
  pre-merge batches); the modes never run concurrently on one course, so no
  sub-region split exists.
- **Batch states:** `submitted`, `in-rounds`, `committed`, `discarded`;
  the latter two terminal. The all-or-nothing promise binds **at the
  gate**: a batch is accepted whole or rejected whole, and no unvalidated
  byte ever lands (consensus `sess-tec-material-publish-v2`). Landing
  itself is per-file atomic (canonical-home bullet below): an interrupted
  landing leaves only whole, gate-validated files and is completed by
  idempotent re-invocation — never observable as partial success.
- **Canonical home of committed bytes: the bundle's git-tracked
  `materials/` folder**, addressed by pedagogical structure (one topic per
  file per `material-format` §1). The commit lands gate-validated bytes
  directly at `materials/`; authoring-internal identifiers (`batch_id`,
  `meta.json` and any service identifier) never enter published paths or
  payloads. Authoring-internal state — staging, discarded, per-batch
  metadata, the correction-round journal (§4) — stays in the service
  region, wholly untracked (consensus `sess-tec-material-publish-v2`,
  operator requirements R2/R4). Git fixation of `materials/` (add +
  commit) is bundle policy executed by an external flow actor, never by
  the Technician; the per-batch git commit (message naming the batch
  identity) is the rollback unit (`git revert`) and the correspondence
  carrier on the history plane. Superseding a published file happens only
  through a Professor-approved batch carrying an explicit supersession
  mode (collision refusal: `material-format` §6).
- **Rename mappings are batch-transient:** the transitive rename state
  required by the annex pre-merge ordering property (annex section 2.3)
  lives only within its batch's staging and commits or is discarded
  atomically with it; no stale mapping can outlive the batch. Checkpoint
  failure therefore rejects the evaluated batch and preserves the
  previously committed batches (core section 7 selective recovery,
  restated at batch granularity).
- **Negotiation proposals are batch-transient** (consensus
  `sess-modeb-negotiation`): an approved negotiation proposal lives exactly
  its batch's staging lifetime, is consumed by the pre-merge plan-fidelity
  check (annex section 2.3) **before** the batch-commit primitive fires,
  and is destroyed automatically at any terminal batch state; no
  proposal outlives its batch and no separate carrier exists.
- **Auto-discard.** A staged batch not reaching commit is discarded on
  contract-named abandonment conditions (shape normative, magnitudes
  deferred): correction-round cap reached (the mode-A round cap applies),
  operational timeout, supersession by resubmission, course abandoned
  before commit. The discard fires a `batch_discarded` journal event
  carrying the cause. No operator-reclaim surface exists; administrative
  removal of staged or journaled data is out-of-band, under the core
  section 7 operational-controls precedent. Mode-B adds one abandonment
  cause: `renegotiation_cap_reached` (annex section 2.1 terminology
  negotiation ceiling).
- **Escalation does not extend lifecycle.** A task pending delegation
  escalation prevents the structured input specification from completing,
  so nothing reaches the write boundary; a staged batch awaiting an
  operator ruling is discarded when an abandonment condition fires like
  any other.

## 4. Correction-round journal

- **A distinct surface, Technician-owned, in-repo.** The material
  correction-round journal is a different substrate from the learning step
  audit journal; the "no parallel log, no new category" rule
  (`technician-write-gates` section 8) is scoped to the learning-process
  substrate and does not extend here.
- **Consumer blindness (normative).** No Student-facing or Docent-facing
  read path may enumerate or differentiate on any journal content —
  correction churn, `error_class` tallies, annotation-category counts,
  discard events, checkpoint outcomes. Surfaces produce zero
  differentiation from ordinary interaction (uniformity property, same
  secrecy boundary as `technician-write-gates` section 8).
- **Event inventory (conformance invariant).** Enumeration, available to
  authoring-side principals only, must cover five event classes:
  `submission`, `rejection` (reason code), `correction_round` (fields of
  core section 3 plus `error_class` counts), `batch_discarded` (cause),
  `checkpoint_evaluation` (outcome). Payload fields stay counts-only —
  annotation categories and counts, never text; no semantic change
  narrative (change-tracking ban). Mode-B `submission` events additionally
  carry two constant-size integers (consensus `sess-modeb-negotiation`):
  `plan_version_seq` (the approved negotiation plan version for this batch,
  non-decreasing within the batch — the identity baseline surviving
  crash-and-replay) and `renegotiation_rounds` (Professor plan
  re-approval acts, an independent counter never consuming the
  correction-round budget).
- **Retention anchor.** The journal's horizon is anchored to the course
  lifecycle: entries persist through authoring and end with the course's
  audit horizon; magnitude is operational policy. The anchor is named, the
  schedule is not, and the journal does not share the learning substrate's
  retention classes (distinct-substrate scoping).

## 5. Checkpoint trigger obligation

- The Course Completion Checkpoint evaluation is invoked **by the
  Professor explicitly**; no automatic on-commit trigger exists.
- Guarantees fixed here: the evaluation is the core section 7 deterministic
  predicate over committed state — the published `materials/` tree
  (§3 canonical home): the certified artifact **is** the consumed artifact
  (consensus `sess-tec-material-publish-v2`) — **idempotent and
  re-runnable**; repeated or interleaved invocations cannot flip
  visibility spuriously.
  The state signal is **recomputed per invocation** from committed state
  and never stored independently of the predicate result.
- The contract-visible checkpoint state is **two-valued**:
  authoring-in-progress vs checkpoint-passed. A PASS certifies
  state-at-evaluation and is implicitly superseded by any later commit;
  presentations may distinguish "not yet evaluated" from
  "evaluated-failed" — implementation choice outside the contract.
- The authoring surfaces carry no segmentation-aware labels ("partial",
  "incomplete lecture" and similar): coherent-unit ceilings are drafting
  conventions, not enforced grouping state, and staging internals never
  surface to the Professor.

## 6. Residual risk — crash-and-replay

After a crash, a resubmission is indistinguishable from a new submission
(hash comparison is banned by the change-tracking rule, core section 6
history). Accepted residual risk: harm is bounded because an unapproved
batch cannot reach consumer visibility regardless of replay (fail-closed
core section 7); the journal grows with replay entries under the course-
anchored horizon. This risk subspace (replay indistinguishability) is
orthogonal to, and cross-referenced with, the provenance-opacity
declaration of the modes annex (section 2.6).

## Cross-References

- docs/spec/material-authoring/index.md sections 1–7 — the mode-invariant
  core this contract completes; section 3 refinement landed alongside.
- docs/spec/material-authoring-modes/index.md — mode detailizations;
  sections 1 and 2.1 (journal fields, round cap), 2.3 (pre-merge ordering
  property), 2.6 (provenance-opacity residual risk).
- docs/spec/weak-spot-typology/index.md — the closed stage-2 typed
  annotation typology whose category-level totals the section 4 payload
  fields count.
- docs/spec/technician-write-gates/index.md section 8 — the reused gate
  semantics and secrecy boundary, scoped to the learning substrate.
- docs/spec/material-format/index.md section 6 — the two-level error set
  the journal's error_class counts classify.
