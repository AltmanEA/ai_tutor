# Consensus Document — sess-s1-grading-model
Date: 2026-12-02
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer (base), Assessment & Psychometrics (extended)
Verdict: **Resolved** — all roles support/concerns, no blocks; the 4 residual
conflicts adjudicated by the operator (SQ1–SQ4, replies 2026-12-02).

### Operator adjudications (authoritative)

- **SQ1 = (b)** — no parallel `grading_status` enum; completeness is derived
  from `attempt_completeness: {announced_count, covered_count}` over the
  closure records (single source of truth retained).
- **SQ2 = (b)** — criterion orthogonality is NOT an intake pre-condition; the
  grade record carries a `criteria_dependencies` annotation so downstream
  auditors can flag suspected double-counting. Criteria content validity
  remains the Professor's domain (boundary litmus).
- **SQ3 = (c)** — at criteria supersession the model requires a recorded
  drift-monitoring entry (qualitative is sufficient); no recalibration gate.
- **SQ4 = (b)** — no student-facing criteria-version change notice; the §3
  pre-session notice (S5) is the sole channel. HCD compromise 3 rejected;
  the black-box-verdict fairness limitation stays recorded and feeds S5.

## Decision

S1 defines the summative grading model at contract level, closing the OQ-10
remainder (grade derivation from the Examiner's semantic judgment). Binding
converged outcomes:

### Grading model (SUBJ-01)

1. **Derivation contract (Q1=b).** Grade = deterministic aggregation (rubric
   arithmetic) over Examiner-formulated per-criterion semantic judgments; the
   per-criterion judgment is exclusively the Examiner's semantic act — no
   deterministic text-to-score mapping anywhere in the path (exam §5).
2. **Grade-record schema (unified, 4 perspectives in one structure):**
   `{criterion_version_hash, item_refs: [{item_id, seq_start, seq_end}],
   closure_handling, attempt_completeness: {announced_count, covered_count},
   rationale, criteria_dependencies}` — the extraction contract: every grade
   component points machine-readably into the evidence-record hash chain,
   making external post-hoc review (exam §5, project-concept §7) reproducible
   rather than manual inference (Architect critical; Re/S high; convergent).
   No separate grading-status enum (SQ1=b); `criteria_dependencies` is an
   annotation, not an intake gate (SQ2=b).
3. **Closure-to-grade linkage is a binding S1 output:** the grading model
   MUST state how `insufficient` / `not-verifiable` closures (exam §6) affect
   the summative grade (zero-weighted ranges / excluded / flagged); closure
   stays a separable procedural event (Architect counter sustained), handled
   via `closure_handling` in the record + model clause (Re/S compromise 2;
   Assessment rec 5; Ops compromise 2 — converged).
4. **Proficiency→grade mapping (SUBJ-12 as SUBJ-01 output):** each
   proficiency band MUST carry at least one observable performance descriptor
   distinguishing it from adjacent bands (calibration anchoring; Assessment
   rec 3, Ops accepted — converged).
5. **Correction governance gate:** grade-record correction requires an
   authorized-actor gate; landed compromise: provenance-annotation convention
   `corrected_by` + governance note in the schema, with the binding requirement
   that corrections require operator confirmation; cryptographic signing
   mechanics deferred to S0/S3 engineering (Re/S critical → compromise 1;
   Ops/Assessment counters absorbed — see SQ note: residual concern logged).

### Criteria versioning (SUBJ-09)

6. **Pinning in-chain (operator Q5):** pinned criteria versions are anchored
   in the evidence-record hash chain (tamper-evident, same trust anchor as
   verbatim responses).
7. **Version identity in grade records:** each grade record carries the
   criteria version identifier + hash pair; cross-version ambiguity closed
   (Re/S low, conceded closed via Architect extraction contract).
8. **Supersession signal:** `criteria_version_changed: true/false` on grade
   records; S3 must not assume a single active criteria version for its
   operative-grade rule (converged across Architect/Ops/Assessment/Re-S).
   At supersession a **recorded drift-monitoring entry** (qualitative
   sufficient) is appended to the chain; no recalibration gate (SQ3=c).

### Calibration deliverable (embedded per A4)

9. **Metric family chosen now, threshold deferred (Q2):** the deliverable
   MUST name the inter-rater agreement statistic class (kappa-family or ICC;
   raw percent agreement rejected as inadequate) with justification; the
   numeric acceptance threshold T is a deferred parameter
   `{value: null, required_before_pilot: true}` (Assessment rec 2; Re/S and
   Architect accept — converged).
10. **Boolean readiness gate:** calibration complete → first live exam
    permitted, as a structural go/no-go condition in the model (Ops; HCD
    human-judgment wrapper layer; visible_to_student: false — converged).
11. **Synthetic-exemplar policy:** calibration exemplars are AI-synthesized
    or fully redacted — no reconstructible student personal data
    (Re/S rec 2; Assessment, HCD concur — converged).
12. **Exemplar storage:** append-only calibration sub-log keyed by criteria
    version pin, hash-referenced by grade records (Assessment OQ2 ⨯ Architect
    chain contract — converged).

### Student-facing outputs (within operator Q3 boundary)

13. Student-visible: grade; optional brief study recommendations at
    band/module level only (no criterion- or item-level detail —
    rationale-proxy rule; HCD compromise 2, Assessment corroborates).
14. **Universality rule:** if study recommendations are delivered, they are
    delivered uniformly to all Students (HCD compromise 1; visible_to_student:
    true — converged).
15. Grade rationale remains internal (exam §5 accountability record, audit
    channel only) — per operator Q3; **acknowledged open fairness limitation**:
    black-box-verdict friction persists (3-role convergence); resolution
    channel is S5 notice framing, not S1 (HCD final concern, recorded).

### Scale-agnosticism (operator Q4)

16. No pilot-scale numbers in the model; all numerics parameterized
    (threshold T, calibration event parameters).

### Interface contract (S1 → S3/S5)

17. Interface Contract appendix enumerates all fields/semantics consumed
    downstream: grade values + metadata, criteria-version reference,
    attempted-item list with closure outcomes, completeness indicator,
    `criteria_version_changed`, `closure_handling` (Ops rec 2; all accept).

## Subjects with outcomes

- SUBJ-01: agreed (items 1–5, 13–15, 17).
- SUBJ-09: agreed (items 6–8, 11–12); SQ2/SQ3 pending operator.

## Role reservations

- **Re/S**: correction-authority gate documented as provenance convention
  does not *enforce* authentication; residual gap to be closed at S0/S3
  engineering layer — recorded as accepted-risk carry, not blocking.
- **Assessment**: conditions SQ2/SQ3 adjudicated by operator (annotation,
  not pre-condition; qualitative drift log) — reservations discharged.
- **HCD**: fairness limitation (item 15) recorded; SQ4 adjudicated (no
  student-facing version notice) — S5 notice framing carries it forward.
- **Ops**: SQ1 adjudicated (counters, no enum) — reservation discharged.

## Operator adjudication requests

- **SQ1 [Ops ⨯ Re/S] Status observability form.** Machine-checkable
  `grading_status: completed|partial|aborted` enum (Ops: non-negotiable for
  anomaly detection) vs. derived `attempt_completeness:
  {announced_count, covered_count}` with no parallel enum (Re/S: enum risks
  divergence from closure-record single source of truth; incompleteness is
  self-evident from seq_range coverage). Options: (a) enum, (b) counters,
  (c) both.
- **SQ2 [Assessment ⨯ Architect] Criterion orthogonality strength.**
  (a) binding SUBJ-09 pre-condition: criteria package MUST include an
  orthogonality/non-redundancy argument before a version can be pinned
  (Assessment: content-validity foundation for arithmetic); vs.
  (b) annotation only: `criteria_dependencies` field lets downstream auditors
  flag suspected double-counting; criteria content validity stays Professor
  domain per boundary litmus (Architect). Note: (a) constrains Professor-
  approved material at intake gate — boundary-sensitive.
- **SQ3 [Assessment ⨯ Re/S ⨯ Ops] Recalibration mandate at criteria
  supersession.** (a) co-grading recalibration gate before new version
  accepts live grades (Assessment; originally n≥2, n dropped under Q4); vs.
  (b) mandatory *documented* recalibration event with outcome recorded in
  chain, no structural gate (Ops compromise 1); vs. (c) qualitative drift
  log only (Re/S floor).
- **SQ4 [HCD ⨯ Ops] Criteria-version change notice to Student on re-attempt.**
  (a) minimal visible line "new criteria version Y applies this attempt"
  anchored to chain pin (HCD: effort calibration, fairness perception); vs.
  (b) no student-facing notice; channel is the §3 pre-session notice, risk of
  informal rationale leakage through a visible version line (Ops: Q3-boundary
  conflict).

## Open questions (informational, non-blocking)

- Examiner prompt-audit (Re/S): pre-pilot adversarial test of the
  Examiner+sanitization path; advisory, not a model requirement (Architect
  reclassification accepted).
- Correction authority model beyond the governance gate (Re/S OQ1) → S0/S3.
- Examiner isolation enforcement layer, code vs. protocol (Re/S OQ2) → S4.
- Sanitization attack-class enumeration incl. Unicode normalization (Re/S
  OQ3) → S0 operational design.

## Action items

- **B1** [scope: task] Draft `grading-model` spec section(s) per items 1–5,
  17 for Documentation Worker changeset after operator Approve.
- **B2** [scope: task] Criteria-versioning contract per items 6–8, 11–12.
- **B3** [scope: task] Carry SQ outcomes into the spec drafts before
  proposal.
- **B4** [scope: task] Feed item-15 fairness limitation + SQ4 outcome into the
  S5 notice-framing brief (sess plan item 9).
- **B5** [scope: task] Re/S residual correction-authentication gap → S0/S3
  review input (accepted-risk carry).

## Escalations

One escalation raised in round 0 (Re/S, information-gap on correction
authorization) resolved en route via the governance-gate compromise; no
standing escalations.

## Downgraded findings

None.

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
