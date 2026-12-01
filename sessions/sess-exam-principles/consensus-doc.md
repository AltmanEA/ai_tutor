# Consensus Document — sess-exam-principles

Date: 2026-12-01 · Mode: fallback operational/v2.0.0 · Roles: Architect,
Reliability & Security Specialist, Human-Centric Designer, Operations Engineer
Draft reviewed: proposed `docs/spec/exam/index.md` v0.1.0 (r1 → r2 → r3)
Verdict: **Resolved (conditionally)** — round 2: Architect agree; R&S
block lifted; no blocked-escalation.

## Decision

Land the Exam spec at principle level as candidate **r3**, carrying the two
operator-restored principles (free-form answers → grading requires semantic
judgment; Examiner asks clarifying questions) plus the consensus fixes below.
Numeric parameters stay deferred (OQ-6/OQ-11); grading derivation and item
source remain open (OQ-10/OQ-12).

## Subjects with outcomes

- SUBJ-001 free-form/judgment — agreed (operator-directive framing;
  accountability: grade names criteria + rationale referencing the evidence
  record; Professor ultimately accountable; data-never-instruction;
  personal-data + audit access + append-only/hash-linked integrity class;
  retention until appeals window closes plus a defined period)
- SUBJ-002 clarifying dialogue — agreed (objective trigger replaces
  "Examiner doubts"; narrowing serves verification; questions must not
  reveal expected content; full dialogue in evidence; closure recorded with
  minimal rationale; closure is procedural, separable from grading,
  contestable via §8)
- SUBJ-003 role separation — agreed (no writes to progression record; no
  reads of Docent working data; student-scoped Technician-mediated access;
  administrative metadata allowed; audit = named scoped read-only channel)
- SUBJ-004 announcement — agreed (persistent written notice retained during
  session; includes size/length approximations, attempt policy incl.
  completion, evaluation approach, appeal path incl. filing)
- SUBJ-005 items — agreed (pre-approved by Professor; Docent-produced
  material a legitimate source pending OQ-12; item text visible; per-item
  criteria pinned at approval, unpublished during session, disclosed via
  Professor on appeal)
- SUBJ-006 attempts — conditionally agreed (single active attempt;
  completion defined via §6 closure; every attempt recorded in full;
  NO operative-grade default stated in the spec — selection rule, cap
  mechanics, abort/fault distinction deferred to OQ-11; principle-level
  guarantee: attempts do not continue indefinitely without Professor review)
- SUBJ-007 appeals — agreed (Professor adjudicates outside the system on
  version-pinned evidence tuple; acknowledgment + reasoned decision;
  turnaround deferred)
- SUBJ-008 deferral discipline — agreed (policy-vs-number boundary enforced:
  closure rationale, audit model, integrity mechanism class, indefinite-loop
  guarantee kept at principle level)
- SUBJ-009 consistency with landed specs — agreed

## Role reservations (tied to subjects)

- R&S: attempt-cap principle guarantee must survive into final text
  (SUBJ-006); integrity mechanism class named (SUBJ-001).
- Ops: audit access must be an explicit named exception, else §8 evidence
  chain unenforceable (SUBJ-003/007); closure rationale in evidence
  (SUBJ-002).
- HCD: no "last completed" anchor in spec text (SUBJ-006); access wording
  non-exclusionary (SUBJ-001).
- Architect: no passage-level trace obligation in rationale clause
  (SUBJ-001); closure cross-reference (SUBJ-002/006).

## Open questions (session-level)

- Appeal adjudication blind vs full-context (R&S) — left open, no consensus
  claim.
- Closure-of-insufficient vs attempt-completion closure identity (R&S) —
  treated as same recorded event with type field; confirm at OQ-11.

## Task Findings

All findings resolved into r3 wording or recorded reservations above.

## Project-Wide Findings

- [ ] BLG-sess-exa-p-1 · medium · Exam grade → retention level coupling
      undefined: does a summative grade feed learning-process retention? ·
      why: OQ-6/OQ-11 family will need the feed rule; silent now ·
      approve/dismiss/defer?
- [ ] BLG-sess-exa-p-2 · low · Criteria exposure posture beyond appeal
      (student-portal display of applied criteria) deferred with OQ-10 ·
      why: HCD trust asymmetry; OQ-10 owner should decide explicitly ·
      approve/dismiss/defer?

## Action items

1. Land `docs/spec/exam/index.md` 0.1.0 (r3 text, operator approval) —
   scope: task
2. Re-add **Examiner** glossary term in same changeset — scope: task
3. After spec lands: Russian guide `exam-basics` via spec_refs — scope: task
4. OQ-11 workstream to resolve: attempt cap mechanics, operative-grade rule,
   abort/fault distinction, closure event identity — scope: task

## Backlog visibility

No active BLG referenced by this brief. Operator gate reply (2026-12-01):
`DISMISS: 1 2` — both project-wide candidates dismissed; no backlog entries
promoted. Footer: 2 marks received, 0 retained.

## Critical findings downgraded for invalid justification

None.
