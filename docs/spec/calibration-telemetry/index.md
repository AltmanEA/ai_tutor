# Calibration Telemetry
id: calibration-telemetry
Version: 0.1.1
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/calibration-telemetry.changes.md

Contract-level specification of the calibration-telemetry **mechanism** within
the concept boundaries fixed by docs/spec/technician-retention-dynamics/index.md §8: the
per-student calibration signals derived over stored evidence, the on-demand
consumer-of-derived-state placement and firewall surface, the two permitted
adaptation knobs, the cross-student aggregate layer and its operator-observed
slice for validating the docs/spec/technician-retention-dynamics/index.md §7 consensus initial values, and the telemetry
auditable-vs-promise split. Decided by consensus `sess-calibration-telemetry`
(2026-12-05) under operator directives removing numeric cohort regulations and
binding aggregates to the course lifecycle. The boundaries (purposes,
consumer-of-derived-state placement, adaptation restriction to spacing and
practice-switch, parameter provenance) stay normative in
docs/spec/technician-retention-dynamics/index.md §8; the stored inventory and token schema stay
normative in `learning-process` §4; this document binds mechanism only,
introduces no new stored category, and models no pipeline scheduler or config
format (implementation).

## 1. Scope

- In scope: the surviving per-student signal set and each one's derived-quantity
  semantics over stored tokens; the on-demand recomputation mode and the
  firewall as a single read-path derivation; the adaptation closure (two knobs,
  monotonic and bounded by the docs/spec/technician-retention-dynamics/index.md §7 floors,
  config-diff provenance); the cross-student aggregate
  layer, its course-bound lifecycle and the operator-observed validation slice;
  the telemetry auditable-vs-promise split.
- Out of scope (givens): the telemetry purposes, firewall, adaptation
  restriction and parameter provenance (docs/spec/technician-retention-dynamics/index.md §8);
  the inventory, token schema and sole stored numeric (`learning-process` §4);
  the docs/spec/technician-retention-dynamics/index.md §7 normative floors and consensus initial values; pipeline schedulers, config formats,
  background materialization mechanics (implementation); the adaptation
  gradualness ceiling and Professor-facing explainability (deferred, docs/spec/technician-retention-dynamics/index.md §8 boundary — a separate contract); the exam side (`grading-model`).

## 2. Per-student calibration signals

- Signals are **derived quantities over stored evidence only** — step evidence
  tokens, journal events, wall-clock — recomputed at read; no signal introduces
  a new stored category or field (`learning-process` §4). A candidate signal
  that is not computable purely from stored state is rejected, never
  silently backed by a cache.
- **failure-run-length** survives: the count of consecutive distinct failed
  steps for a sense with no intervening success, derived from token `outcome`
  and `item_id` history (cross-item guard per
  docs/spec/technician-retention-dynamics/index.md §4).
- **decay-crossing-rate** survives as a candidate: how often a sense's lazily
  decayed level crosses below the familiarity threshold between steps over the
  wall-clock base (docs/spec/technician-retention-dynamics/index.md §4). Relevance is stronger
  for the spacing knob than for the practice-switch counter.
- **time-to-familiarity** is **rejected outright** (AI-1 verification,
  2026-12-06, closing the pre-agreed conditional): the elapsed wall-clock
  from a sense's first inclusion to its level first crossing the familiarity
  threshold has no computable source. The knowledge model is static
  curriculum structure and carries no time concept of any kind, so it
  exposes no readable first-inclusion timestamp; the canonical store keeps
  no inclusion event and no wall-clock beyond step tokens
  (docs/spec/technician-retention-dynamics/index.md §2). A surrogate
  anchored to the first `sense_id` in the monotonic `step_id` stream was
  considered and rejected: purge and retirement horizons
  (docs/spec/technician-retention-dynamics/index.md §5) truncate token
  history, silently degrading the measure to "elapsed from earliest
  surviving token" — corruption indistinguishable from truth, feeding
  adaptation knobs; an explicit rejection is safer than a mis-measured
  calibration input. A hidden seam over non-stored state is prohibited in
  any case (docs/spec/technician-retention-dynamics/index.md §8).
- **base-sense review frequency** is **rejected outright**: not computed, not
  surfaced. Rationale (consensus, all roles): confounded by curricular
  composition rather than student forgetting, adjacent to proxy profiling
  (docs/spec/technician-retention-dynamics/index.md §8 anti-profiling ban), a farming/gaming vector (`docent-explain` §4) and
  an amplification source for the adaptation loop. Not admitted even
  operator-observational.

## 3. On-demand placement and the firewall surface

- Telemetry is collected by **on-demand recomputation**: each signal is a pure
  query-time derivation over stored tokens, journal events and wall-clock,
  with **zero writes on the read path**. A background materialization pipeline
  is an optional implementation detail outside the canonical store and outside
  this contract surface; where it writes, its discipline is promise-bound (§6).
- The **firewall** between the formative store and the telemetry layer is a
  **single read-path derivation operation** drawn from the same views available
  to the Professor (`technician-read-path` §2); telemetry gets no privileged
  read channel, no cache and no asynchronous write on the read path.
- Telemetry remains a **consumer of derived state, never a source**
  (docs/spec/technician-retention-dynamics/index.md §8): it never writes the canonical
  inventory; its own logs live outside the canonical store (implementation).

## 4. Adaptation closure

- Signals feed exactly the **two permitted knobs** — the spacing interval and
  the practice-switch counter — and nothing else
  (docs/spec/technician-retention-dynamics/index.md §8, `learning-process` §3). Mode
  availability and all Professor configuration stay Professor-set: the
  Technician computes, the Docent decides, the Professor configures.
- Adjustments are **monotonic**, bounded by the docs/spec/technician-retention-dynamics/index.md §7 floors, and **read from
  configuration**. Anti-oscillation is carried by the combination of
  monotonicity, the docs/spec/technician-retention-dynamics/index.md §7 floors and the self-dampening of the diminishing-refresh
  reset (docs/spec/technician-retention-dynamics/index.md §3); **no additional numeric gate is
  defined** (see §5 for the removed candidate gates).
- **Parameter provenance** for recompute/replay uses the parameter values in
  force at the pinned instant (docs/spec/technician-retention-dynamics/index.md §8); the history
  of knob values is read from **configuration diffs** — an existing artifact —
  with no new stored category. A value change is mechanically auditable via
  config diffs; the policy governing the rate of change is promise-bound (§6).
- The **gradualness ceiling** (per-session change cap on spacing/N) and
  **Professor-facing explainability** (whether a Professor may see why a knob
  moved) are **out of scope** — deferred to a separate contract under the docs/spec/technician-retention-dynamics/index.md §8 adaptation boundary.

## 5. Aggregate layer, lifecycle and validation slice

- Cross-student analytics stays a distinct data purpose
  (docs/spec/technician-retention-dynamics/index.md §8), served by **aggregate-only** outputs
  (distributions, quantiles, modal frequencies) with no individual-level
  cross-student linkage; per-student raw records are discarded after
  aggregation.
- Aggregates carry **no independent retention basis**: they live and die with
  the course, destroyed at course-end purge alongside the course's other data.
  There is no surviving-on-own-basis clause and no separate destruction trigger
  or aggregate-specific audit clock.
- The claim that aggregates are non-personal is **conditional**, not absolute:
  an aggregate retains non-personal status **only while** its bin granularity
  cannot enable identification of a sub-cohort by elimination given a known
  enrollment list, and the operator does not cross-reference the slice with
  external logs. When that condition fails, the aggregate degrades to a
  `restricted-data` handling posture (same course lifecycle, coarser
  visibility) — the judgement is the **human operator's**, never an automatic
  rule.
- **No numeric publication gate exists.** The removed candidates are the
  k≥5 / ≥5-bins form and any "minimum X units before publication" structural
  gate: a threshold counting students/courses/runs is prohibited by operator
  directive, and a structural minimum is likewise removed (operator ruling);
  anonymization rests on the conditional clause above plus operator judgement
  only.
- The **baseline-validation slice** for the docs/spec/technician-retention-dynamics/index.md §7 initial values (familiarity
  threshold, practice-switch N, spacing) is an operator-facing view of the
  surviving signals' distributions over pilot runs. The **human operator**
  judges adjustment within the docs/spec/technician-retention-dynamics/index.md §7 bounds — no automatic decision rule. A
  **construct-validity filter** (not a numeric gate) reads cross-item spread:
  failures clustered on repeated `item_id` attribute to a curriculum anomaly
  (discard); failures spread across distinct `item_id` indicate a genuine
  student pattern. Professor-default framing-indistinguishability (D-6) hooks
  are left here for measurement; its audit is a separate work item.

## 6. Telemetry auditability and Student-facing bounds

- **Mechanically auditable** from stored state: output-content determinism
  (replay reproduces a slice), and parameter provenance via configuration
  diffs. Where a background pipeline exists, an aggregation act may be
  journaled in the existing step audit journal as one audit-only entry
  (`{timestamp, bin_count, payload_hash}`) with no per-student identifiers,
  no bin-membership mapping and no statistic values — and only where the
  act genuinely writes; pure on-demand derivation leaves no act to journal.
- **Promise-bound** (self-enforced, no forensic trace; the same split as the
  write-gates and read-path uniformity rules): the disk-zero discipline for
  discarded raw per-student records, background pipeline timing honesty,
  firewall-crossing discipline where a pipeline writes, and rhythm integrity —
  calibration produces no Student-observable step-change and decay stays
  unobservable (docs/spec/technician-retention-dynamics/index.md §9). The honesty limit is
  stated: these are promises; mechanical checks cover structure only.
