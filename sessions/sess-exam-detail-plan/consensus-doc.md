# Consensus Document — sess-exam-detail-plan
Date: 2026-12-01
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer, Assessment & Psychometrics (extended),
Learning Sciences (extended)
Verdict: **Resolved (with reservations)** — operator adjudicated all open
conflicts at Phase 4 (Q1–Q6).

## Decision

The exam detailization proceeds as a plan of **six Council sessions plus one
engineering spec and external prerequisites**, ordered below. The session is
planning-only: no OQ was substantively resolved here; this document fixes the
aspect map, merges, and sequence.

### Operator adjudications (Phase 4, authoritative)

- **Q1** SUBJ-07 (evidence-record integrity) → **engineering spec, no Council
  session** (Wave 0). Re/S constraints become mandatory inputs (see Action A1).
- **Q2** Exam detailing runs **in parallel** with learning-model resolution;
  OQ-6/OQ-11 are **external prerequisites** (learning-process jurisdiction),
  recorded as blocking edges on numeric values only. **OQ-10 is closed at
  principle level**: Examiner/Docent separation and Professor item approval
  are already fixed by `exam` 0.1.0 §2/§4; residual details fold into S1.
  Closure to be proposed to the Documentation Worker as a `project-concept` §6
  amendment (Action A2).
- **Q3** Knowledge-model coverage matrix → **not a standalone subject**; a
  binding requirement inside the item-selection session (S2).
- **Q4** Appeals → **standalone** (S6): Professor paper-work outside the
  system; minimal spec-level contract retained (acknowledgment, reasoned
  decision, maximum turnaround — LS finding).
- **Q5** Item-lottery rules **first**: strict chain bank/selection (S2) →
  attempt policy (S3).
- **Q6** Scale accepted: **~8 sessions** including external prerequisites.

### Merges and structural decisions (converged, C1–C8)

1. SUBJ-09 + SUBJ-01 co-session; SUBJ-09 blocks SUBJ-01 internally (unanimous).
2. SUBJ-05 + SUBJ-06 one session; cognitive-load/pacing clause lands inside
   the Examiner contract (unanimous; Ops null).
3. SUBJ-08 loses standalone status; merges with SUBJ-10 into a late
   Announcement & Administration session (S5). The §3 notice is a dependency
   sink: no drafting before its binding fields are decided (HCD critical).
4. SUBJ-02 + SUBJ-04 batched (Ops/Architect/Assessment).
5. Psychometric validation = embedded deliverables, not a subject:
   inter-rater exemplar calibration → S1; content-alignment study → S2.
6. Every detailization session output carries `visible_to_student:` annotation
   (HCD; adopted Re/S, LS).
7. Traceability chain evidence → grading → grade → appeals verified at the
   final checkpoint; a broken link fails validation (Architect, Re/S).
8. SUBJ-12 (proficiency-to-grade mapping) is an output of SUBJ-01, not a
   subject (LS finding, uncontested).

### Session plan (ordered)

**Wave 0 — engineering (no Council):**
- **S0**: Evidence-record integrity spec — append-only/hash-linked mechanics,
  retention period, audit-channel scoping, sanitization gate for student text
  (data-never-instruction), correction-vs-rewrite rollback rule (Re/S NEW),
  concurrent closure-writes handling. Mandatory Re/S constraint review before
  acceptance (reservation R1). Runs parallel with everything.

**External prerequisites (learning-process track, outside this plan):**
- **X1**: OQ-6 (memory-dynamics model) and OQ-11 (familiarity threshold)
  resolution. Blocks numeric values in S3 and S4 only; behavioral contracts
  proceed without it (LS concession).
- **X2** (closed by operator, Q2): OQ-10 — principle-level closure; formalize
  via Documentation Worker patch (A2).

**Council sequence:**

| # | Session | Subjects | Blocked by |
|---|---------|----------|-----------|
| S1 | Grading Model & Criteria Versioning | SUBJ-01+09 (incl. proficiency→grade mapping, inter-rater deliverable) | — (OQ-10 closed) |
| S2 | Item Bank Scope & Selection Algorithm | SUBJ-02+04 (incl. coverage-matrix requirement, alignment deliverable) | OQ-12 decided here |
| S3 | Attempt Policy | SUBJ-03 (cap mechanics, abort-vs-fault, operative-grade rule) | S2 (lottery stability); numerics: X1 |
| S4 | Dialogue Bounds & Examiner Contract | SUBJ-05+06 (no-hint verification, closure rule, pacing clause, injection-handling ref to S0) | numerics: X1 |
| S5 | Administration & Notification | SUBJ-10+08 (enrollment, admin metadata, §3 notice final wording) | S1, S3, S4 |
| S6 | Appeals Mechanics + final traceability audit | SUBJ-11 standalone; chain evidence→grading→grade→appeals check | S0, S1, S2, S3 |

Dependency graph (blocking edges): S1 → S3 (grade semantics) → S5; S2 → S3
(item-set stability) → S6; X1 ⇢ numerics of S3/S4; S0 ⇢ S6 (evidence graph)
and referenced by S1/S4.

## Subject outcomes

- Agreed as sequenced: S1–S6 merges and order per operator Q1–Q6.
- Conditionally agreed: S0 as engineering-only (reservation R1); coverage
  matrix as embedded requirement (reservation R2); grade-comparability across
  attempts handled as mandatory S3 input (reservation R3).

## Role reservations (tied to subjects)

- **R1 (Re/S)**: accepts Q1 (engineering spec) only with a constraint review —
  the S0 spec must satisfy: input-validation/prompt-injection gate, audit-key
  control + access logging, correction-vs-rewrite rule, concurrent-write
  semantics. Failure to pass reopens SUBJ-07 as a Council session.
- **R2 (Learning Sciences)**: support conditional on the coverage matrix being
  a **binding deliverable** of S2, not advisory prose; and on S3 including the
  per-attempt item-set stability analysis.
- **R3 (Assessment)**: the operative-grade rule in S3 is valid only against
  the S2 selection spec (randomization model known); ceiling-effect check
  required.
- **R4 (HCD)**: no §3 notice draft may exist before S1/S3/S4 land; S5 is the
  sole notice-drafting point.

## Open questions (informational, non-blocking)

- OQ-O2/OQ-O3 (Ops): cohort size and first-live-exam timeline — answer needed
  before S0 acceptance, not before start.
- Enrollment-UX depth beyond clean flow (HCD) — resolve inside S5.
- Fairness definition beyond equal information (HCD) — resolve inside S1
  rationale requirements.

## Action items

- **A1** [scope: task] Carry Re/S integrity constraints (four items of R1)
  into the S0 engineering brief verbatim; require named Re/S reviewer sign-off.
- **A2** [scope: task] Propose `project-concept` §6 amendment closing OQ-10 at
  principle level (via Documentation Worker after operator Approve).
- **A3** [scope: task] Add `visible_to_student:` annotation field to the task
  brief template for all S1–S6 sessions.
- **A4** [scope: task] Embed inter-rater calibration deliverable in the S1
  brief; content-alignment study in the S2 brief; item-set stability analysis
  in the S3 brief.
- **A5** [scope: task] Side-channel inference assessment (timing/metadata
  leakage from Examiner scope) as a checklist item in the S4 brief (Re/S NEW).

## Escalations

None. No blocked-escalation stances; all conflicts resolved by operator Q1–Q6.

## Downgraded findings

None (all criticals carried justifications naming concrete failure modes).

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
