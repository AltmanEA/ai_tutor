# Grading Model
id: grading-model
Version: 0.2.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/grading-model.changes.md

Contract-level summative grading model for the Exam: how the grade is
derived from the Examiner's semantic judgment under Professor-approved
criteria, the grade-record schema pinned in the evidence chain, the
criteria-versioning contract, and the inter-rater calibration deliverable.
Closes the open remainder of `project-concept` OQ-10 (grade derivation),
per consensus `sess-s1-grading-model` (2026-12-02, operator approve
2026-12-02). Principle-level exam semantics live in `exam`; the
append-only container is `evidence-record`. Numeric parameters are
deferred (scale-agnostic per operator Q4: no pilot-scale numbers in the
model).

## 1. Scope

- In scope: the grade-derivation contract, the grade-record schema,
  criteria versioning/pinning, the closure-to-grade linkage, the
  proficiency→grade mapping, and the inter-rater calibration deliverable.
- Out of scope: item selection and bank (S2), attempt policy and the
  operative-grade rule (S3), dialogue bounds (S4), the §3 notice wording
  (S5), and the external dispute process (`project-concept` §7 —
  provenance annotations only, no modeled external workflows).

## 2. Derivation contract

- The Student answers in their own words (`exam` §5); correctness of a
  free-form answer requires semantic judgment. For each announced item the
  Examiner formulates a per-criterion semantic judgment against the pinned
  criteria version. The per-criterion judgment is exclusively the
  Examiner's semantic act: no deterministic mapping from raw response text
  to any score exists anywhere in the path.
- The summative grade is deterministic aggregation (rubric arithmetic)
  computed **only over the Examiner-formulated per-criterion judgments**
  (operator ruling Q1=b). The aggregation formula is data over judgments,
  never a text-to-score shortcut.
- The closure decision of `exam` §6 remains a separable procedural event;
  closure states are evidence, not grades.

## 3. Grade record

- One grade record per completed attempt (`exam` §7), appended to the
  evidence-record chain of the attempt, carrying:
  - `criterion_version_hash` + criteria version identifier — the pinned
    version the grade was rendered under (§5);
  - `item_refs`: per item `{item_id, seq_start, seq_end}` — machine-readable
    ranges into the attempt's evidence chain covering the verbatim responses
    and clarifying dialogue the judgment relied on (the extraction
    contract);
  - `closure_handling` — how the item's closure outcome entered the grade
    (§4);
  - `attempt_completeness`: `{announced_count, covered_count}` — derived
    from the closure records; incompleteness is visible from coverage, no
    parallel status enum (operator ruling SQ1=b);
  - `criteria_dependencies` — an annotation recording known dependencies
    among criteria as approved, enabling downstream auditors to flag
    suspected double-counting; it is not an intake gate (operator ruling
    SQ2=b);
  - `rationale` — a coherent judgment statement naming the criteria relied
    on and referencing the `item_refs` (`exam` §5 accountability).
- **Accountability and visibility.** The rationale is an internal audit
  guarantee (Student, Professor, and the named scoped read-only audit
  channel of `evidence-record` §7). Presenting grade rationale to the
  Student is not a system task (operator ruling Q3); Student-visible
  outputs are defined in §7.
- **Correction gate.** A grade record is corrected only through the
  evidence-record correction channel (§3 of that spec) and requires an
  authorized-actor governance gate: the correction carries `corrected_by`
  naming the authority plus a governance note; corrections require
  operator confirmation. Cryptographic signing mechanics are deferred to
  the `evidence-record` engineering layer (accepted-risk carry, action
  B5 of the consensus).

## 4. Closure-to-grade linkage

- The grading model binds each closure outcome of `exam` §6 to the
  arithmetic via `closure_handling`:
  - *understanding established* — the item contributes per the rubric
    arithmetic over the Examiner's per-criterion judgments;
  - *insufficient* — contributes zero-weighted judgment ranges
    (`item_refs` retained with zero weight), not excluded silently;
  - *not further verifiable within dialog bounds* — same zero-weighted
    treatment, flagged in the rationale.
- A grade never consumes an item without a recorded closure (`exam` §7);
  stale closures from a prior criteria version are never reused as
  evidence for a new grade — each attempt grades only closures recorded
  in its own chain under its own pinned version.

## 5. Criteria versioning

- Criteria are Professor-approved material (`exam` §2/§4): the Professor
  is an external actor whose approval is a provenance annotation, not a
  modeled workflow (`project-concept` §7).
- Each criteria version is pinned **in the evidence-record hash chain**
  (operator ruling Q5): the pinned version is tamper-evident under the
  same trust anchor as verbatim response records. A pinned version is
  immutable; supersession appends a new pin, never edits an old one.
- Every grade record names its criteria version identifier and hash (§3);
  two grades citing the same human-facing criteria name but different
  versions are unambiguous.
- **Supersession signal.** When a re-attempt runs under a different pinned
  version than a prior completed attempt, its grade record carries
  `criteria_version_changed: true`. S3 (attempt policy) MUST NOT assume a
  single active criteria version when selecting the operative grade.
- **Drift monitoring.** At each supersession a recorded drift-monitoring
  entry is appended alongside the new pin; a qualitative observation is
  sufficient (operator ruling SQ3=c). No recalibration gate blocks the new
  version.
- Criteria content validity, including non-redundancy of criteria, is the
  Professor's domain; the model records `criteria_dependencies` for audit
  rather than gating intake (SQ2=b).

## 6. Proficiency→grade mapping

- The mapping is an output of the grading model (consensus C8): the
  criteria package defines proficiency bands, and the grade is rendered
  into a band by the rubric arithmetic over the Examiner's judgments.
- Each band MUST carry at least one observable performance descriptor
  distinguishing it from adjacent bands — labels alone are invalid, since
  calibration exemplars anchor on demonstrable behavior.

## 7. Student-facing outputs

- Visible to the Student (`visible_to_student: true`): the grade; and
  optional brief study recommendations.
- Study recommendations reference course modules or proficiency bands
  only — no criterion-level or item-level detail (rationale-proxy rule);
  and if delivered, they are delivered uniformly to all Students
  (universality rule).
- No student-facing criteria-version change notice (operator ruling
  SQ4=b): the pre-session notice (`exam` §3, external informing process,
  wording an operational choice of that process) is the
  sole channel. The residual black-box-verdict fairness limitation is
  recorded in the consensus and feeds S5 notice framing (action B4).

## 8. Inter-rater calibration deliverable

- Calibration mechanics are part of the model; the acceptance threshold
  value is a deferred numeric parameter `{value: null,
  required_before_pilot: true}` (operator rulings Q2, Q4).
- The agreement statistic is a structural choice made now: a kappa-family
  or intraclass-correlation statistic over criterion-level judgments,
  named in the calibration contract with justification; raw percent
  agreement is rejected as inadequate (no chance correction).
- **Boolean readiness gate:** calibration complete → first live exam
  permitted, as a structural go/no-go condition; human judgment reviews
  the calibration record before the gate flips
  (`visible_to_student: false`).
- **Synthetic exemplars:** calibration exemplars are AI-synthesized or
  fully redacted — no response text from which identifiable personal data
  can be reconstructed (personal-data regime: `learning-process` §1).
- **Exemplar storage:** calibration material lives in an append-only
  sub-log keyed by criteria-version pin, hash-referenced by grade records;
  per-attempt chains are not bloated with calibration content.

### 8.1 Calibration contract (consensus `sess-s1-calibration-contract`)

- **Statistic/unit.** Unit = exemplar×criterion cell; value = ordinal
  per-criterion judgment anchored on §6 band descriptors; closure rationale
  types stratify only, all three recorded. Per stratum a tuple: AC1 primary,
  QWK secondary; single aggregated index invalid. Rejections named with
  reasons in the mandatory `justification` (negative space): raw percent
  agreement, ICC(2,k), Fleiss kappa; fixed-rater assumption named there.
- **Variance report (S3 D6).** Mandatory: bootstrap CIs (criterion-stratified;
  iterations an operational parameter), σ² components exemplar/rater/residual
  + per-rater bias terms, per-criterion agreement distribution
  (min/median/max), category prevalence beside the statistic. Raw per-rater
  judgments stored in the record; recomputation at audit controls the claim
  (mismatch = integrity fault, chain-mismatch class). Completeness predicate
  (any gap keeps the gate off): full raters×anchor-cell crossing under the
  current pin; ≥m votes/cell (`m {value: null, required_before_pilot:
  true}`); statistic name, CI bounds, variance components non-null; variance
  report present even degenerate (null with reason, never absent).
  `gate_state` = checklist completeness only, never statistic-derived;
  verdict fields/rendered verdicts invalid. Counterfactual re-grading: a
  named deferred extension, excluded (boundary test, `project-concept` §7).
- **Exemplars.** Regimes distinct: AI-synthesized (no source student data;
  prompt/model provenance) vs redacted-from-real (`evidence-record` §5 +
  `learning-process` §1 + re-identification review `re_identification_review
  ∈ {passed, n/a-synthetic}` with reviewer identity, before admission).
  Per exemplar: `origin`, own pin hash; coverage = each band descriptor and
  adjacent-band boundary pair; counts deferred. Retention: redacted inherit
  `evidence-record` §6; synthetic an accepted-risk retention parameter.
- **Record/placement.** Dedicated project-level append-only log outside the
  attempt-chain namespace, keyed by criteria-version pin, read via the
  `evidence-record` §7 audit channel; grade records hash-reference exemplar
  hashes; a new `evidence-record` record class is rejected (chain unit =
  attempt; calibration has no genesis). Minimum fields: `statistic_name`,
  `justification`, `raters[]` (≥2 named — structural, not pilot numeric —
  typed human/Examiner-instance, instance/config named), `n_exemplars`
  (deferred), `variance_report`, `criteria_version_pin_hash`, `gate_state`,
  exemplar hash refs, timestamps. Currency shown as `{record_pin,
  active_pin, pins_match}`, recomputed at read; no recalibration gate
  (SQ3=c — staleness viewable, decision human).
- **Flip/enforceability.** Human go/no-go via audit channel, recorded as
  appended entry `{entry_type: gate_flip_decision, reviewer_identity,
  reviewer_timestamp, decision: flip|hold, rationale, record_hash}`. Per
  `documentation-rules` guarantee marking: [MACHINE ENFORCED] only for
  deterministic checks with an executing component (pin equality at display,
  non-null completeness, recomputation); gate decision, rater independence,
  exemplar quality, assembly are [PROSE POLICY]. Declared residuals: self-
  certification (any log writer may author a record; commit audit detects
  post hoc, never prevents; two-named-actor pre-flip is a prose convention);
  review acts leave no observable field beyond the flip entry.

## 9. Interface to downstream sessions

The following fields/semantics are the binding S1 output consumed by
S3 (attempt policy) and S5 (administration & notification): grade value
and band; criteria version identifier + hash; `criteria_version_changed`;
attempted-item list with closure outcomes; `closure_handling`;
`attempt_completeness`; `item_refs`; `criteria_dependencies`; the
calibration readiness gate. Downstream sessions consume these and do not
redefine them. S3 additionally consumes the `item-bank` outputs
(`bank_version_ref`, stability predicate, `selection_record` semantics,
announced-vs-drawn fields, `item_version` pins) alongside these.

## Cross-References

- `exam` §4–§7 — criteria pinning, accountability, closure, attempts.
- `evidence-record` §2–§3, §7 — the hash chain, correction channel, audit
  channel this model builds on.
- `project-concept` §6 OQ-10 (closed here), §7 — system boundary.
- `glossary` — Examiner, Exam, Student, Professor, Docent, Technician.
