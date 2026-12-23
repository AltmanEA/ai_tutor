# Calibration gate review SOP (operator observation checklist)

Owner: operator. Implementation file, outside Documenter scope (AGENTS.md §1.6).
Norm source: `grading-model` §8.1 (consensus `sess-s1-calibration-contract`).
This SOP is [PROSE POLICY]: nothing here is machine-enforced; it lists what
the human reviewer observably checks before appending the `gate_flip_decision`
entry that permits the first live exam.

## Reading order (before any flip)

1. **Provenance header** — criteria version + pin, assembly timestamp, rater
   list: every rater named, typed (human expert / Examiner instance with
   instance+configuration named). Independence is a prose claim — note it.
2. **Pin parity** — `{record_pin, active_pin, pins_match}` as recomputed at
   read. Mismatch => do not flip; calibration belongs to a superseded
   version (drift entry expected per `grading-model` §5).
3. **Completeness checklist** (all yes, else `gate_state` is incomplete):
   - full crossing: every rater judged every anchor cell under this pin;
   - m votes per cell present (m per the pre-pilot numeric assignment);
   - per-stratum statistic tuple (AC1 + QWK) present for all three closure
     rationale strata;
   - CI bounds, variance components (exemplar/rater/residual), per-rater
     bias terms present (null with stated reason allowed only in the
     degenerate case);
   - per-criterion agreement distribution and category prevalence present;
   - raw per-rater judgments embedded;
   - every exemplar carries `origin` + pin hash; redacted ones carry
     `re_identification_review: passed` with reviewer identity;
   - band coverage: each band descriptor and each adjacent-band boundary
     pair has at least one exemplar.
4. **Disagreement matrix, worst-first** — read the largest-rater-divergence
   cells before any aggregate number.
5. **Recomputation spot-check** — recompute the stratum statistics from the
   embedded raw judgments; any mismatch = integrity fault, do not flip,
   escalate.
6. **Residuals acknowledgment** — the record's declared residuals
   (self-certification, unobservable review act) are accepted by the
   flipping reviewer; two named persons participate in the pre-flip
   convention (author and reviewer are distinct).

## Flip act

Append to the calibration log:
`{entry_type: gate_flip_decision, reviewer_identity, reviewer_timestamp,
decision: flip|hold, rationale, record_hash}` — `record_hash` names the
exact reviewed record version.

## Notes

- Adjudication by a third party post hoc is allowed but never replaces the
  second independent rater (`n_raters` >= 2 is structural).
- Counterfactual re-grading is a named deferred extension, not required.
- Threshold T is filled as a pre-pilot operator decision, never invented at
  review time.
