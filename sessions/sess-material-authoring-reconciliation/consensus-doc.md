# Consensus Document — sess-material-authoring-reconciliation

- **Session:** sess-material-authoring-reconciliation
- **Mode:** operational/v2.0.0, fallback Moderator (operator-in-the-loop)
- **Brief version:** v2 (CA-3 D1–D9 answered 2026-12-07, 0 dismissed)
- **Verdict:** **Resolved** (all 4 roles support/agree after Round 1; no
  blocks, no stance conflicts)
- **Date:** 2026-12-07
- **Deliverable:** Assistant↔Technician contract landed via Documentation
  Worker after operator Approve — new annex `material-authoring-contract`
  0.1.0 + `material-authoring` 0.3.0 → 0.4.0 (§3 commit-unit refinement,
  §6 resolution, §8-style pointer).

## Decision

Fix the deferred Assistant↔Technician contract at contract level per
operator CA-3 rulings D1–D9: Technician-side **write-authority verification
at the sole write boundary** is the enforcement invariant; the **batch is
the commit unit** (refining §3's correction-round wording — correction
rounds execute inside the batch's staging life, nothing commits per round);
**one staging area** shared by both modes (per-mode batch formats, modes
never concurrent) with the lifecycle `submitted → in-rounds → committed /
discarded`; **auto-discard** of abandoned batches on contract-named
conditions with a first-class journal cause; a **distinct in-repo journal
surface** owned by the Technician with course-lifecycle retention anchor,
five enumerable event classes, and a normative consumer-blindness rule; the
**checkpoint trigger is Professor-initiated only**, idempotent, recomputed
per invocation, with a two-value contract-visible state; crash-and-replay
is an accepted, harm-bounded residual risk.

## Subjects with Outcomes

| Subject | Outcome |
|---|---|
| SUBJ-001 write-enforcement | agreed — invariant: every path to material storage passes authority verification satisfied only by the Technician's write-authority (D1=b); posture named, stack unnamed; batch-commit primitive additive; structured-input-spec body = the data the Technician needs for deterministic reject-with-reason-code (atoms, typed links, mandatory metadata, provenance facts incl. blocking mode-B set); escalated task = submission cannot complete, nothing reaches the boundary |
| SUBJ-002 transaction/staging | agreed — batch = commit unit (D3, §3 refinement same changeset); one staging area, per-mode formats, no concurrency (D2); lifecycle states enumerated, terminal `committed`/`discarded` (torn commit structurally excluded, D7); rename mappings batch-transient (D4); abandonment conditions named shape-normative (round-cap, timeout, supersession, course-abandoned), auto-discard journaled with cause, no reclaim surface (D8); pending escalations never extend a batch past the abandonment condition |
| SUBJ-003 journal carrier | agreed — distinct surface (D5), different-substrate scoping of the "no parallel log" rule stated explicitly; in-repo (D6), Technician-owned; consumer-blindness normative: no Student/Docent read path enumerates or differentiates on any journal content (churn tallies, annotation categories, discards); authoring-side-only enumeration; event classes invariant: submission, rejection, correction_round, batch_discarded, checkpoint_evaluation; counts-only payload fields (`error_class`, annotation-category, discard cause); retention anchored to course lifecycle, magnitude deferred |
| SUBJ-004 checkpoint trigger | agreed — Professor-initiated only (D9); evaluation deterministic, idempotent, re-runnable; state signal recomputed per invocation from committed state, never stored independently; contract-visible signal two-valued (authoring-in-progress / checkpoint-passed), three-valued presentation is implementation choice; PASS certifies state-at-evaluation and is implicitly superseded by later commits; §7 fail-closed unchanged |
| SUBJ-005 batch-split ergonomics | agreed — ceiling ≤ one lecture is a drafting convention, not system state; no grouping machinery; approval surface carries no segmentation-aware labels ("partial"/"fragment"/"incomplete lecture" prohibited); staging states invisible to the Professor — the integer summary already carries all pre-checkpoint awareness (HCD) |
| SUBJ-006 consistency & boundary | agreed — §3 refinement flagged as required same-changeset edit; link-closure window closed by citing annex `material-authoring-modes` §2.3 (batch-cumulative); out-of-band exposure (incl. journal via git history) closed by citing `material-authoring` §7 residual-risk clause; crash-replay declaration cross-references the mode-B residual-risk declaration (orthogonal subspaces); no contradiction with `technician-write-gates` (extension, additive); boundary litmus held (no stack/format/API named) |

## Agreed Decisions (spec-ready)

1. **Write-enforcement invariant (D1=b).** The sole write boundary verifies
   a write-authority that only the Technician presents; the Assistant's
   endpoint is generate-only — no submission path reaches storage bytes.
   Mechanically impossible = authority verification at the boundary, not
   behavioral discouragement. Posture named; ACL/capability/DB stack
   unnamed (implementation).
2. **Batch is the commit unit (D3, refines §3).** All-or-nothing commit
   fires when a batch lands; correction rounds live entirely inside the
   batch's staging lifetime (rejections return reason codes; nothing
   commits mid-round). The journal keeps per-round entries. §3's
   "correction-round commit" wording is refined in the same changeset.
3. **Single staging area with a named lifecycle (D2/D4/D7).** One staging
   region for both modes; batch formats are mode-specific; the modes never
   run concurrently on one course. Batch states: `submitted`, `in-rounds`,
   `committed`, `discarded`; the latter two terminal — no partial commit
   exists by state construction. Transitive rename mappings exist only
   within their batch's staging and commit or die atomically with it.
4. **Auto-discard rule (D8).** A staged batch not reaching commit is
   discarded by contract-named abandonment conditions (shape normative,
   magnitudes deferred): correction-round cap reached (mode-A cap reused),
   operational timeout, supersession by resubmission, course abandoned.
   Discard fires a `batch_discarded` journal event carrying the cause;
   no operator-reclaim surface exists; administrative removal of staged
   or journaled data is out-of-band, under the §7 operational-controls
   precedent.
5. **Journal surface (D5/D6).** Distinct from the learning step audit
   journal — declared a different substrate, so `technician-write-gates`
   §8 "no parallel log, no new category" is scoped to the learning
   substrate and does not extend here. In-repo, Technician-owned.
   Consumer-blindness guarantee: no Student/Docent-facing surface may
   enumerate or differentiate on journal content. Enumeration (authoring
   side only) must cover five event classes: `submission`, `rejection`,
   `correction_round`, `batch_discarded`, `checkpoint_evaluation`; payloads
   stay counts-only (`error_class` counts, annotation-category counts,
   discard causes). Retention horizon anchored to the course lifecycle
   (anchor normative, magnitude deferred); the journal dies with the
   course, not with the student data horizon.
6. **Checkpoint trigger (D9).** Professor-initiated only; no automatic
   on-commit evaluation. Guarantees fixed contract-ly: the evaluation is
   the §7 deterministic predicate over committed state — idempotent and
   re-runnable (repeated invocations cannot flip visibility); the state
   signal is recomputed per invocation and never stored independently of
   the predicate result; the contract-visible state is two-valued
   (authoring-in-progress / checkpoint-passed); PASS certifies
   state-at-evaluation and is implicitly superseded by any later commit.
7. **Escalation does not extend lifecycle.** A task pending delegation
   escalation prevents the submission from completing; a staged batch
   awaiting an operator ruling is still discarded when an abandonment
   condition fires. (BLG-sess-mat-2 note; the delegation principle itself
   stays open.)
8. **Residual risk (crash-and-replay, normative declaration).** After a
   crash, a resubmission is indistinguishable from a new submission
   (hash comparison banned by the change-tracking rule). Accepted residual
   risk, harm-bounded: an unapproved batch cannot reach consumer
   visibility regardless (fail-closed §7); the journal grows with replay
   entries under the course-anchored horizon. The declaration
   cross-references the mode-B inline-injection declaration (orthogonal
   risk subspaces — replay indistinguishability vs provenance opacity).
9. **Surface-neutrality (HCD).** Approval surfaces carry no
   segmentation-aware labels; coherent-unit ceilings are drafting
   conventions, not enforced grouping state; staging internals never
   surface to the Professor.

## Role Reservations

- **RIS (non-blocking note):** the two-value surface signal conflates
  "never evaluated" and "evaluated-fail" at the presentation layer; audit
  distinction lives in journal timestamps; accepted — semantic imprecision
  bounded, fail-closed posture identical either way.
- **Operations Engineer (non-blocking note):** "course abandoned" is a
  shape-only lifecycle cause; if no abandonment mechanism ever ships, the
  journal cause simply never fires.
- **Architect:** fully converged (Round 1: no reservations).
- **HCD:** fully converged (Round 1: full support after binary-set
  resolution).

## Open Questions

None material — all Round-1 open questions closed by citation
(link-closure window → annex `material-authoring-modes` §2.3; git-history
exposure → `material-authoring` §7), by operator ruling (D1–D9), or as
implementation choices (three-valued presentation, timeout magnitudes,
retention magnitudes).

## Action Items

- AI-1 `scope: task`: land the contract — new annex
  `material-authoring-contract` 0.1.0 (decisions 1–9), parent
  `material-authoring` 0.3.0 → 0.4.0: §3 commit-unit refinement, §6
  deferred item resolved (pointer to annex), §8 pointer extended;
  BLG-sess-mat-3 → resolved (per-brief resolution duty discharged and
  the deferred contract fixed); changelogs + manifest via tools; land via
  Documentation Worker after operator Approve.
- AI-2 `scope: task`: BLG-sess-mat-2 stays open — carry note that the
  contract fix (decision 7) constrains one symptom (escalation-mid-batch
  lifecycle) without re-deciding the delegation principle.

## Project-Wide Findings

None marked by any role in Phases 2–3. — No cross-session findings.

## Critical Findings Downgraded for Invalid Justification

None.

## Footer

- Backlog: BLG-sess-mat-3 → **resolved** (deferred contract fixed by this
  session; per-brief duty discharged). BLG-sess-mat-2 remains open
  (decision 7 recorded as constraining note). BLG-sess-mat-1 resolved
  2026-12-07 (sess-material-authoring-mode-b). No new BLG promotions
  (operator gate: none offered).
- Clarifications: CA-3 9 answered, 0 dismissed; no Phase-4 arbitrations
  needed (all roles converged to support/agree in Round 1).
