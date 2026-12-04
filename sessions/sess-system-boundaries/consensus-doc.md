# Consensus Document — sess-system-boundaries

Date: 2026-12-02
Mode: fallback (subagents), MODE: operational/v2.0.0
Roster: Architect, Reliability & Security Specialist, Human-Centric Designer,
Operations Engineer (all Core tier, locked).
Result: **Resolved** (Phase 3 resolution round closed the HCD block;
HCD reservations recorded below).

## Decision

**D1 — Boundary statement location and form (SUBJ-01).** The system boundary
is stated in `project-concept` (anchor document) as a new short section
"System Boundary": a positive-scope statement of ≤5 sentences (the system
automates the learning cycle — study, repetition, examination — for a
course; human roles interact through defined interfaces; all decisions about
curriculum authority, grade approval, appeals, and accountability are made
outside the system) plus a short exclusion list (grade approval, appeals
workflows, dispute resolution, and any process not modeled as an automated
step). No separate boundary document; no audit hook in
`documentation-rules` — prevention is prose + task-brief checklist (Maximum
simplicity, unanimous).

**D2 — Demarcation (SUBJ-02).** Inside the system: Docent teaching and
formative checks; Examiner administration — presentation of approved items,
clarifying dialogue, and **assignment of the Examiner's own grade record**;
prior-announcement notice (in-system interaction: the Student reads it
in-session); verbatim capture, closure records, evidence preservation,
criteria version pinning; Student access to their own response records.
Outside the system: Professor's approval of a grade, appeal filing and
adjudication, accountability for the final grade, informing the Student
about external processes beyond a one-line existence notice. Criterion
adopted (RelSec): **a specification MUST NOT model a process whose
execution occurs outside the project boundary; provenance annotations are
permitted ("criteria approved by the Professor", "disputes are resolved
externally" — single clauses), step-wise workflows of external actors are
not** ("Professor acknowledges receipt and issues a reasoned decision" —
prohibited). The Examiner assigning a grade record stays inside: it is an
automated step; *approval* of that grade is the external act.

**D3 — Exam spec cleanup (SUBJ-03).** Subtraction only, no new entities:
- §8 Appeals: deleted; surviving content collapses to (a) one provenance
  clause in a scope/roles context — "grade disputes are resolved by the
  Professor outside the system" — and (b) internal preservation guarantees
  already in §5.
- §3: notice keeps "existence of an external appeal path"; "including how
  to file" and the acknowledgment/decision machinery removed.
- §2: "adjudicates grade disputes outside the system" removed from the
  Professor's in-system role line; the Professor appears only as provider
  of approved inputs (materials, criteria). External activities live in the
  boundary section's exclusion list, not in the role list.
- §5: "ultimate accountability for grading rests with the Professor"
  removed (unverifiable claim, RelSec CRITICAL); grade-record rationale
  stays (it is the artifact that makes external review possible); retention
  re-anchored from "until the appeals window closes" to a system-controllable
  event (attempt closure + fixed period, N deferred to operational design).
- §4/§8 criteria pinning survives as an internal guarantee justified by
  auditability/reproducibility, not by appeals.

**D4 — Evidence obligations independent of appeals (SUBJ-04).** Preserved,
decoupled from any external process: append-only/hash-linked verbatim
records; closure records; criteria version pinning; Student personal-data
access (learning-process §1) — including after the attempt, during the
retention period (HCD item, accepted). The named audit channel is decoupled
from appeals: retained as a compliance capability or deferred to operational
design without an appeal-linked justification (Ops/RelSec; specifics
operational).

**D5 — Prevention (SUBJ-05).** (a) Prose principle in `documentation-rules`
(one clause, per D2 criterion); (b) task-brief litmus test recorded in WIP
session conventions: *does this feature require a system component (state,
UI, API, storage, alerting) to function? No → out of scope.* HCD
reservation accepted: the boundary section carries one concrete example
pair — provenance clause vs workflow ("disputes resolved externally" one
line OK; step-by-step filing instructions not OK).

## Subject outcomes

- SUBJ-01: agreed (D1)
- SUBJ-02: agreed (D2)
- SUBJ-03: agreed (D3)
- SUBJ-04: agreed (D4)
- SUBJ-05: agreed (D5), with HCD example-pair requirement

## Role reservations

- HCD: intensional provenance/workflow criterion needs the concrete
  example pair to be self-auditable (folded into D5); guide must carry the
  boundary in natural human language with positive rights phrasing
  ("вы можете оспорить оценку у Профессора") and an unsoftened limitation
  statement ("система не ведёт споры в своём контуре; доказательства
  сохраняются").
- Ops: removal must not create silent gaps — evidence preservation and
  disclosure remain internal obligations (folded into D4).

## Open questions (operator-level, not blocking)

- Q1: numeric retention period N after attempt closure (operational design,
  OQ-family deferral).
- Q2: does the audit-channel concept survive as an independent compliance
  capability, or reduce to student-scoped read-only export (RelSec open Q;
  deferred to operational design).

## Action items

1. [task] project-concept: add "System Boundary" section per D1/D2
   (minor bump, semantic).
2. [task] exam spec: apply D3 subtraction (minor bump, semantic); remove
   §8 entirely.
3. [task] guide-exam: sync human-language boundary per D5/HCD (operator-
   assigned version, §7.8).
4. [task] documentation-rules: add one-clause prose principle per D5
   (framework doc — core-root).
5. [task] WIP.md: supersede S5/S6 framing — S6 (Appeals Mechanics
   standalone) withdrawn; S5 notice scope excludes filing instructions;
   add boundary litmus to session conventions.
6. [project] Re-audit existing specs for external-process imports against
   the new boundary clause (candidates: learning-process notification
   language; project-concept OQ-11 "Professor review" attempts cap
   wording). — severity-first, 1 line.

## Project-Wide Findings

- [x] BLG-sess-sb-1 · [high] · Specs across the project import external
  processes (accountability/attribution clauses) absent a boundary clause;
  boundary section now exists in project-concept only · why: other specs
  may carry similar imports unchecked · DISMISS 2026-12-04 (operator): A4
  audit (WIP 2026-12-04, commit fa9be29) swept docs/spec/** — no modeled
  external process found; all external-actor mentions are permitted
  provenance annotations; boundary rule institutionalized
  (documentation-rules §8).

## Backlog visibility

— No prior cross-session findings resolved this session.

## Critical findings downgraded

None (justifications complete).
