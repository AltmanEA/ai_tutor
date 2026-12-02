# Attempt Policy
id: attempt-policy
Version: 0.1.2
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/attempt-policy.changes.md

Contract-level exam attempt policy: termination classes and their evidence,
the one-active-attempt invariant, the operative-grade rule (best-of-N),
draw-similarity and ceiling-effect observability, retention parameters, and
the external read surface. Decided by consensus `sess-s3-attempt-policy`
(2026-12-02, operator approve pending). Authoritative operator rulings:
attempt counting, the attempt cap and its resets are **external**
(`project-concept` §7) — the system enforces no cap, keeps no counter,
offers no reset; the operative grade is the best of completed attempts;
cross-version comparison of attempts is permitted. Container semantics are
`evidence-record`, grade semantics `grading-model`, draw semantics
`item-bank`; principle-level attempt semantics stay in `exam` §7. Numeric
values are deferred (`{value: null, required_before_pilot: true}`, the
`grading-model` §8 pattern; the X1 family).

## 1. Scope

- In scope: the `termination_record` schema, the one-active-attempt
  invariant, the operative-grade derivation and its anchor record,
  draw-similarity/ceiling fields, retention/expiry parameters, and the
  audit-channel summary export.
- Out of scope: the attempt cap and any counting of attempts (external,
  `project-concept` §7); dialogue bounds and the Examiner contract (S4);
  notice wording (S5); grading derivation (`grading-model`); bank and draw
  mechanics (`item-bank`).

## 2. Termination classes

- Every attempt chain closes with a **`termination_record`** appended at
  close time — the sole source of truth for the attempt outcome:
  `{termination_class, trigger_actor, timestamp,
  server_health_at_closure, attempt_duration_seconds}`.
- `termination_class ∈ {completed, student_abort, technical_fault,
  expired}`. **completed** is the `exam` §7 predicate (every announced
  item presented, each with a recorded closure) plus the appended grade
  record; every other class yields no credit-bearing evidence
  (`exam` §7). Every attempt, however terminated, is recorded in its
  entirety.
- Corroboration fields are **server-side only**: client-side telemetry is
  excluded (student personal-data regime, `learning-process` §1;
  surveillance surface). Class assignment is self-reported at the
  Examiner/store boundary; misreporting is an accepted residual risk
  bounded by audit review — no internal gate is added.
- **Expiry** closes a stalled open chain as `expired` after
  `expiry_timeout_seconds: {value: null, required_before_pilot: true}`;
  until the value is set, a documented manual cleanup SOP applies.
  Expiry is cleanup, not capping.
- All fields `visible_to_student: false` (operator ruling SQ2): the
  Student sees the attempt outcome, not the class taxonomy.

## 3. One-active-attempt invariant

- Enforced at the **store append layer**: within the per-student append
  lock (`evidence-record` §4), a genesis record (`evidence-record` §2) is
  rejected while an unclosed chain exists for that student (a genesis
  without a `termination_record`).
- This is a structural consistency check — distinct from, and not a
  substitute for, the external attempt cap.

## 4. Operative-grade rule (best-of-N)

- Among the Student's attempts, the **operative grade** is the highest
  grade record over **eligible** attempts: an attempt is eligible when
  its chain carries `termination_record` with `class = completed`, a
  grade record, and the correction gate of `grading-model` §3 satisfied.
- Eligibility is **derived by chain scan**; no status field or enum is
  added to grade records (`grading-model`, operator ruling SQ1=b of S1).
- **Cross-version comparison is permitted** (operator ruling): the rule
  applies across `criteria_version_changed` / `bank_version_ref`
  boundaries; drift context remains recorded per `grading-model` §5 and
  `item-bank` §3. The drift log stays a qualitative free-form observation
  (operator ruling SQ1=a; `grading-model` §5 unamended); degraded
  version-hunting detectability is a recorded accepted risk.
- **Selector anchor.** After grade delivery the store appends an anchor
  record (operator ruling SQ3=a):
  `{selection_timestamp, best_attempt_id, criteria_version_hash,
  bank_version_ref}`. No mutable pointer lives on the grade record; the
  latest anchor wins. A grade correction (`grading-model` §3) triggers
  re-evaluation, which appends a new anchor; superseded anchors stay in
  the chain.

## 5. Draw-similarity and ceiling observability

- Binding on `selection_record` (`item-bank` §4, its open
  comparison-formula slot): `jaccard_similarity` — Jaccard index between
  the current drawn set and (i) the prior attempt's drawn set and (ii)
  the drawn set of the current best-of-N candidate — and
  `ticket_overlap_set` — the symmetric difference between the best
  attempt's drawn set and each other eligible attempt's drawn set.
  Observational chain fields; never gating.
- **Ceiling-effect predicate** recorded on the stability report
  (`item-bank` §5): `{expected_coverage_at_m, bank_draw_ratio}` with
  numerics `{value: null, required_before_pilot: true}` — the system
  observes; any governing action belongs to the external process.
- **First-exposure summary** computed as a derived view at selection time
  and recorded with the anchor: per-ticket prior-session occurrence
  counts aggregated to `{min, median, max}` over the drawn set; not
  stored per ticket.

## 6. Retention and external read surface

- `retention_period_days` (in `evidence-record` §6) and
  `expiry_timeout_seconds` (§2) are deferred parameters; until set, the
  manual cleanup SOP governs. The retention horizon for grade-bearing
  chains extends by a fixed parameterized margin
  (`{value: null, required_before_pilot: true}`) independent of any
  dispute state — the system never records dispute existence
  (`project-concept` §7 boundary).
- **Audit-channel export** (`evidence-record` §7 extension, read-only,
  key-gated): per-student attempt summary
  `{attempt_id, termination_class, grade_value|null, bank_version_ref,
  criteria_version_hash, selection_timestamp}` — the structured read
  path for external processes, including the external cap owner. No new
  API surface is introduced.

## 7. Boundary

- The system neither counts attempts nor enforces, resets, or exposes a
  cap: attempt-count governance occurs **outside the system**
  (`project-concept` §7; provenance annotation only — the `exam` §7
  Professor-review sentence is re-expressed accordingly).
- No dispute state, no cooldowns, no admin cap surface, no external
  workflow modeling (boundary litmus, `documentation-rules` §8).

## 8. Interface to downstream sessions

- Consumed without redefinition by S4 (Examiner contract: closure and
  termination writes; landed as `examiner-contract` 0.1.0, consensus
  `sess-s4-dialogue-bounds` — the Examiner signals, the store writes, and
  the store-side closure-coverage invariant extends §3's consistency
  checks) and S5 (notice fields: attempt-policy description,
  including what makes an attempt completed — consumed as
  required-disclosure checklist entries for the external informing
  process, `exam` §3; HCD framing inputs advisory — consensus
  `sess-s5-admin-notification`): `termination_record` schema, eligibility
  predicate, anchor record, export schema, deferred parameter names.
  The genesis record's text-only admission provenance annotation
  (`evidence-record` §2) is the sole in-system trace of the external
  admission act.
- Engineering (S0 layer) inherits: expiry SOP, seed-cryptographic
  parameters (`item-bank` §4 risk note), export format ownership.

## Cross-References

- `exam` §7 — principle-level attempt semantics this contract details.
- `evidence-record` §2/§4/§6/§7 — chain, append lock, retention, audit.
- `grading-model` §3/§5 — correction gate, drift log, no-status rule.
- `item-bank` §3–§5 — bank anchor, `selection_record`, stability report.
- `project-concept` §7 — system boundary (cap and disputes external).
- `glossary` — Examiner, Student, Professor, attempt terms.
