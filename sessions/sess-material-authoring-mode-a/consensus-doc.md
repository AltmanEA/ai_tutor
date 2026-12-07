# Consensus Document — sess-material-authoring-mode-a

- **Session:** sess-material-authoring-mode-a
- **Mode:** operational/v2.0.0, fallback Moderator (operator-in-the-loop)
- **Brief version:** v2 (CA-3) + operator arbitration round (Phase 4)
- **Verdict:** **Resolved** (all roles agree/support; operator rulings on A/B/C)
- **Date:** 2026-12-07
- **Deliverable:** mode-A section of spec `material-authoring` (0.1.0 → 0.2.0)
  — landed via Documentation Worker after operator Approve.

## Decision

Detailize authoring **mode A (from scratch, step by step)** on the
`material-authoring` 0.1.0 mode-invariant core: the step loop is purely
external Professor↔Assistant workflow; a mode-invariant, contract-named,
fail-closed **Course Completion Checkpoint** gates consumer visibility;
steps are self-contained pedagogical units with an authoring-step /
review-step split; approval batches are coherent pedagogical units
(≤ one lecture) with an integer integrity summary on the Professor's
approval surface; the correction-round journal stays minimal plus an
`error_class` counts field, and its provability limits are documented.

## Subjects with Outcomes

| Subject | Outcome |
|---|---|
| SUBJ-001 step entry | agreed — step = self-contained pedagogical unit (segment/topic), not atom; authoring step (Assistant draft pass, free order) vs review step (Professor approval batch ≤ one lecture); sequence progression entirely external, zero in-system step state (CA-3 Q1/A, Q3); Assistant sequencing heuristics non-normative prose only |
| SUBJ-002 incremental construction | agreed — forward-link window ends at the Course Completion Checkpoint; hard closure: content invisible to the Docent until the checkpoint passes (CA-3 Q2); checkpoint is a contract-named, **mode-invariant** event; fail-closed normative, trigger mechanism deferred |
| SUBJ-003 approval granularity | agreed — batches = coherent pedagogical units (segment/lecture wholes, ≤ one lecture), coherence wins ties, Professor may split; batch boundaries map onto file/topic structure, no grouping machinery; integer integrity summary on approval surface (operator ruling B) |
| SUBJ-004 correction-round loop | agreed — journal stays minimal + `error_class` counts (operator rulings A=a, C=a); per-step correction-round cap exists (shape normative), value = operational configuration; journal provability-limits section normative; laundering residual risk reaffirmed (CA-3 Q5) |
| SUBJ-005 delegation inventory | agreed — mode-A task classification clean (format/link/index/name checks → Technician; drafting/structuring/ordering/naming proposals → Assistant); no genuinely unclassifiable mode-A class; operator-escalation path stays callable (BLG-2 latent, not activated) |
| SUBJ-006 consistency & boundary | agreed — no contradiction with landed specs; boundary litmus applied throughout; no mode-B leakage; completion checkpoint lifted to mode-invariant (shared with future mode B) |

## Agreed Decisions (spec-ready)

1. **Course Completion Checkpoint** (mode-invariant, named): deterministic
   predicate over committed course state — all files committed, per-file
   conformance passed, full course-wide check set per `material-format` §6
   (unresolvable links, cross-file duplicate names, self-links, multi-target
   refines/extends). PASS is the precondition of consumer visibility;
   predicate failure = **fail closed**. Trigger mechanism (who/what invokes,
   automation) is implementation, not contract.
2. **Hard closure boundary:** visibility gate binds at the Docent
   consumer-facing read endpoint; out-of-band channels (direct repo access,
   git history, caches, backups) are a documented residual risk under
   operational controls, not contract enforcement. The trade-off that the
   Professor likewise lacks Docent-render formative preview during
   authoring is documented intentionally.
3. **Step model:** *authoring step* = one logical Assistant draft pass of a
   self-contained unit (segment/topic), any order, never blocked by pending
   approvals (CA-3 Q3 iterative decree); *review step* = Professor
   content-approval action on a batch of ≤ one lecture assembled from
   authored units; the two need not align. No in-system step state; journal
   round-numbered entries are the sole draft-order provenance
   (`draft_order` frontmatter REJECTED).
4. **Approval surface (operator ruling B):** at each content approval the
   Professor sees an integer integrity summary of the batch — total atoms,
   correction rounds executed, syntax vs semantic error-code counts. It is
   a property of the §2/§3 content-approval gate, not a monitoring
   component; no correction-path narrative, no content delta.
5. **Journal (operator rulings A=a, C=a):** minimal entry per §3 plus
   `error_class` counts (syntax/semantic per round). NO per-round content
   hash/digest (operator ruling A — rejected as change-tracking beyond
   CA-3 Q5). Normative limits section: the journal records that errors were
   corrected, never what changed semantically; Professor content approval
   over final committed bytes is the sole semantic-equivalence guarantee.
6. **Round cap (all roles):** a per-step correction-round upper bound MUST
   exist (shape normative); its value is operational configuration
   (prevents unbounded resubmission loops without dictating policy).
7. **Selective checkpoint recovery:** requirement handed to the
   reconciliation session's staging model — at checkpoint failure, reject
   the failing step(s), preserve the approved remainder; consistent with §3
   batch atomicity (atomicity governs correction-round commits; checkpoint
   recovery is reconciliation-session transaction design).
8. **Sequencing heuristics:** non-normative prose — the Assistant typically
   proposes prerequisite-first / simple-to-complex ordering; Professor
   retains full sequencing authority (boundary: Assistant cognition is
   external, `material-authoring` §5).

## Role Reservations

- **RIS:** wanted `round_hash_digest` for loop detection; overruled by
  operator ruling A(a) — accepts round cap + error_class counts as
  mitigation; expects the cap (decision 6) to actually ship normative-shape.
- **HCD:** hidden-churn finding downgraded critical→medium on CA-3 Q5
  acceptance; satisfied by integer summary (decision 4); asks the
  reconciliation session to honor batch-split ergonomics at segment breaks
  (recorded as requirement, not mode-A design).
- **Learning Scientist:** heuristics downgrade accepted; semantic coherence
  across out-of-order authoring is pure Professor responsibility (checkpoint
  catches structure only) — accepted as inherent, not defect.
- **Architect:** checkpoint must remain fail-closed normative even with
  trigger deferred; journal limits section is non-optional.

## Operator Rulings (Phase 4 arbitration)

- **A (journal digest):** (a) NO hash digest — minimal journal preserved;
  detection of churn relies on round counts, `error_class`, and the
  normative round cap.
- **B (pre-approval summary):** (b) integer summary — atoms, rounds,
  syntax/semantic counts.
- **C (error_class):** (a) syntax/semantic counts in the journal entry.

## Open Questions

- OQ-D: checkpoint trigger ergonomics (Professor-initiated vs automatic) —
  deferred to reconciliation/implementation (identical observable behavior;
  roles non-blocking).
- OQ-E: whether pre-approval summary should include remaining unresolved
  forward-link count per batch — parked; forward links are guaranteed
  resolved at checkpoint, batch-level count is informational only.

## Action Items

- AI-1 `scope: task`: draft mode-A section for `material-authoring`
  (0.1.0 → 0.2.0, minor), incl. Course Completion Checkpoint section
  marked mode-invariant; glossary check (authoring-mode-A term? none needed
  — extend existing 'authoring mode' entry if wording shifts); land via
  Documentation Worker after operator Approve.
- AI-2 `scope: task`: carry to reconciliation session (AI-4 of principles):
  batch-split ergonomics at segment breaks; selective checkpoint recovery
  in staging model; trigger mechanism; journal carrier (unchanged list,
  now also error_class counts field).
- AI-3 `scope: task`: carry to mode-B session: checkpoint is mode-invariant
  (do not re-define it there; cite mode-A landing).

## Project-Wide Findings

None promoted this session (all role findings resolved within task scope;
RIS inline-injection finding BLG-sess-mat-1 remains mode-B-scoped in
backlog, untouched).

## Critical Findings Downgraded for Invalid Justification

- RIS Phase-1 critical (checkpoint bypass via side channels) → retained
  as high, dispositioned: contract gate at Docent endpoint + documented
  out-of-band residual risk (decision 2); concrete failure mode and
  subjects were named, so no protocol downgrade applied.

## Footer

- Backlog: no new BLG promotions (operator gate: none offered);
  BLG-sess-mat-1 unchanged (mode-B scope). No backlog entries resolved.
- Clarifications: CA-3 5 answered, 0 dismissed; Phase-4 arbitrations A/B/C
  answered.
