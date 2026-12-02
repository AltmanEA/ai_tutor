# Task Brief — sess-s0-res-review
MODE: operational/v2.0.0 (scoped single-role review, not a Council session;
permitted under operator adjudication Q1 "no Council" — this is the R1
constraint sign-off, not a design session)
Date: 2026-12-02
Requested by: operator (option 3, 2026-12-02)

## Goal

Independent sign-off of the S0 engineering spec `docs/spec/evidence-record/index.md`
(evidence-record 0.1.0) against the four Reliability & Security constraints
of reservation R1 (consensus `sess-exam-detail-plan`).

## R1 constraints (verbatim, from consensus-doc.md §Role reservations)

> the S0 spec must satisfy: input-validation/prompt-injection gate, audit-key
> control + access logging, correction-vs-rewrite rule, concurrent-write
> semantics. Failure to pass reopens SUBJ-07 as a Council session.

Constraint-to-section mapping claimed by the spec:
1. input-validation/prompt-injection gate → §5 Sanitization Gate
2. audit-key control + access logging → §7 Audit Channel
3. correction-vs-rewrite rule → §3 Correction vs Rewrite
4. concurrent-write semantics → §4 Concurrent Closure Writes

## Context to read

- `docs/spec/evidence-record/index.md` (the artifact under review)
- `sessions/sess-exam-detail-plan/consensus-doc.md` (R1 text, Q1 adjudication)
- `sessions/sess-exam-detail-plan/review-reliability-security.md` (original
  Re/S findings whose failure modes this spec must close, especially the
  prompt-injection critical and the audit-channel scope-creep high)
- `docs/spec/exam/index.md` §5–§7 (the declared properties the container must
  realize: verbatim immutability, data-never-instruction, closure records,
  retention after completion, independent read-only audit channel)

## Review focus (named failure modes from the original Re/S review)

- injected commands altering grade output or evading the append-only record;
- audit trail subverted through shared/over-privileged credentials;
- post-commitment rollback/tamper indistinguishable from legitimate
  correction;
- torn or misordered concurrent closure writes breaking the §7 completion
  predicate.

## Output contract

Fallback output structure (single role), plus a per-constraint verdict table:
for each of the four R1 constraints: PASS / FAIL with evidence (section cite)
and, for FAIL, the specific gap and a concrete repair proposal.
Write the review to `sessions/sess-s0-res-review/review-reliability-security.md`.

## Overall verdict semantics

- **sign-off**: all four PASS and no critical/high findings against the spec.
- **no sign-off**: any FAIL or any unresolved critical/high finding → SUBJ-07
  reopens as a Council session per R1.

## Role set

- Reliability & Security Specialist (single role; scoped review, operator
  decision; Core-lock rule of full Council sessions does not bind a
  single-role sign-off).
