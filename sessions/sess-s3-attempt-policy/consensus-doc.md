# Consensus Document — sess-s3-attempt-policy
Date: 2026-12-02
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer (base), Assessment & Psychometrics (extended)
Verdict: **Resolved** — Ops agree, 4/5 support+concerns, no blocks; 3
residual conflicts adjudicated by the operator (SQ1=а, SQ2=а, SQ3=а, replies
2026-12-02). Operator clarification-pass answers (brief v2: best-of-N; cap
and counting external; cross-version comparison permitted; §7 wording →
annotation) are authoritative inputs.

### Operator adjudications (authoritative)

- **SQ1 = (а)** — drift monitoring at criteria supersession stays the S1
  SQ3=c **free-form qualitative observation**; structured category fields
  rejected (Maximum simplicity). Version-hunting detectability is degraded
  by design; recorded as accepted risk — the external process may
  correlate attempt cadence itself.
- **SQ2 = (а)** — **no student-visible termination signal beyond the
  attempt outcome itself**: termination_class and corroboration fields are
  `visible_to_student: false` (chain/audit only). HCD confirmation-line and
  "best of completed" label proposals are **not adopted as S3 bindings**;
  notice framing stays wholly S5-owned (see handoffs).
- **SQ3 = (а)** — operative-grade selection recorded as a **separate
  anchor record** appended after grade delivery:
  `{selection_timestamp, best_attempt_id, criteria_version_hash,
  bank_version_ref}`; no mutable field on the grade record (S1 SQ1=b
  preserved). Re-evaluation after a grade correction appends a new anchor
  record (latest anchor wins; history preserved).

## Decision

S3 decides the exam attempt policy at contract level under the operator
ruling that **attempt counting, cap and its resets are external
(`project-concept` §7)** — the system enforces no cap, keeps no counter,
offers no reset surface.

### Termination classes (SUBJ-03a)

1. **`termination_record`** appended at chain close, the sole source of
   truth for attempt outcome: `{termination_class ∈ completed |
   student_abort | technical_fault | expiry, trigger_actor, timestamp,
   server_health_at_closure, attempt_duration_seconds}` (Ops unified
   schema; Re/S corroboration converged to server-side fields only —
   client telemetry rejected as a student-surveillance surface).
2. **Completed** = the `exam` §7 predicate (every announced item reached a
   recorded closure) and the grade record appended; any other class yields
   no credit-bearing evidence (unchanged `exam` §7), and every attempt,
   completed or not, is recorded in its entirety (`exam` §7 preserved).
3. Termination-class assignment is **self-reporting at the Examiner/store
   boundary**; corroborated only by the server-side fields; misreporting
   is an accepted residual risk bounded by audit review (Re/S critical
   acknowledged; no internal gating added).
4. **Expiry** is an in-system termination class (cleanup, not capping):
   a stalled open chain is closed as `expiry` after
   `expiry_timeout_seconds: {value: null, required_before_pilot: true}`;
   until the value is set, a manual cleanup SOP applies (Ops; X1-compliant).

### One-active-attempt invariant (SUBJ-03b)

5. Enforced at the **store append layer**: within the per-student append
   lock, a genesis record is rejected while an unclosed chain exists for
   that student (genesis predicate, Re/S rec-4 + Ops rec-2 + Architect
   converged). Structural consistency check — not cap policy; distinct
   from the external counting ruling.

### Operative-grade rule (SUBJ-03c)

6. **best-of-N (operator Q1=a):** the operative grade is the highest grade
   among COMPLETED attempts (those with `termination_record`
   class=completed + grade record + correction gate satisfied). Eligibility
   is **derived by chain scan** — no parallel status field or enum on grade
   records (S1 SQ1=b honored).
7. **Selector trace (SQ3=а):** post-delivery anchor record
   `{selection_timestamp, best_attempt_id, criteria_version_hash,
   bank_version_ref}`; latest anchor wins; correction-triggered
   re-evaluation appends a new anchor (Architect model adopted).
8. **Cross-version comparison permitted** (operator Q3): no cohort
   restriction; drift context remains recorded via
   `criteria_version_changed` / `bank_version_ref`; drift log stays
   qualitative free-form (SQ1=а, S1 SQ3=c unamended).

### Ceiling effect & draw-similarity (SUBJ-03d; item-bank §5 open fields)

9. Bind the open comparison-formula slot on `selection_record`:
   `jaccard_similarity` (current draw vs prior draw and vs best-candidate
   draw) + `ticket_overlap_set` (best vs others). Observational chain
   fields, never gating.
10. **Ceiling-effect observational predicate** on the stability report:
    `{expected_coverage_at_m, bank_draw_ratio}` with
    `{value: null, required_before_pilot: true}` numerics; system observes,
    external process acts (best-of-N is operator mandate).
11. **First-exposure summary** (`{min, median, max}` prior-session ticket
    occurrence counts) computed as a derived view at selection time and
    recorded with the anchor; not stored per ticket (Assessment R1
    converged).

### Retention & external read surface

12. Retention and expiry numerics are X1-deferred
    (`{value: null, required_before_pilot: true}`); manual cleanup SOP
    until set (Ops). Time-horizon extension of the retention period
    (e.g., +90 days) replaces the withdrawn dispute-token idea (boundary
    violation, Re/S rec-5 reframed); post-purge dispute gap = accepted
    boundary-separation limitation.
13. **External processes** (including the external cap owner) are served
    by an **audit-channel extension**: per-student attempt summary export
    `{attempt_id, termination_class, grade_value|null, bank_version_ref,
    criteria_version_hash, selection_timestamp}` — read-only, key-gated,
    no new surface (Ops rec-3 converged into evidence-record §7 precedent).

### Boundary re-expression (A4)

14. `exam` §7 "Attempts do not continue indefinitely without Professor
    review" is replaced by internal mechanics + provenance annotation:
    attempt-count governance occurs **outside the system**
    (`project-concept` §7); the system records every attempt and renders
    grades per this contract, and neither counts nor caps. A4 re-audit
    input: the replacement prose ships with the spec landing (action D2).

## Subjects with outcomes

- SUBJ-03: agreed — (a) items 1–4; (b) item 5; (c) items 6–8; (d) items
  9–11; plus 12–14.

## Role reservations

- **Re/S**: self-reported termination class is a bounded accepted risk;
  server-side corroboration fields mandatory (item 1); seed-hash
  brute-force risk documented for S0. Support/concerns.
- **Assessment**: SQ1=а accepted as operator authority — cross-version
  "best" auditability degraded, recorded; requires S1 calibration
  deliverable to include inter-rater variance (not only point estimate)
  before pilot readiness (sequencing flag). Support/concerns.
- **HCD**: termination/visibility minimalism accepted per SQ2=а; fairness
  story (completion signal, "why this number", external-governance line)
  transfers wholly to S5 notice framing as input, not S3 binding.
  Support/concerns.
- **Ops**: expiry SOP until X1 numerics exist; export format owner TBD
  (external interface). Agree.
- **Architect**: no parallel status fields anywhere; anchor-record model
  adopted. Support/concerns.

## Open questions (informational, non-blocking)

- Pilot concurrency scale for the append-lock predicate (Ops OQ1).
- Export format (CSV/JSON/view) and its interface owner (Ops OQ3).
- Seed entropy/salt baseline at pilot (Re/S OQ3) → S0.

## Action items

- **D1** [scope: task] Draft `attempt-policy` spec sections per items 1–13
  for the Documentation Worker changeset after operator Approve (new spec
  document, contract level; `exam` §7 deferral closure).
- **D2** [scope: task] `exam` §7 replacement prose per item 14 (A4 input)
  + pointer to `attempt-policy`; `exam` §3 attempt-policy notice fields
  list → S5 brief (incl. HCD framing inputs: completion signal,
  'why this number', external-governance line — all advisory for S5).
- **D3** [scope: task] `item-bank` §5 pointer amendment: comparison-formula
  fields bound by `attempt-policy` (consume, not redefine).
- **D4** [scope: task] S5 brief carries D2 field list + HCD framing; S0
  brief carries: seed parameters, retention numerics, expiry SOP, export
  format support.
- **D5** [scope: task] S4 brief note: anti-rehearsal probing unchanged;
  termination_record fields consume attempt-policy contract.
- **D6** [scope: project] S1 calibration-readiness sequencing flag:
  inter-rater variance requirement before pilot (Assessment OQ2).

## Escalations

None standing.

## Downgraded findings

None (all criticals carried justifications naming concrete failure modes).

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
