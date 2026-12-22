# Technician Retention Dynamics
id: technician-retention-dynamics
Version: 0.2.1
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/technician-retention-dynamics.changes.md

Contract-level specification of the Technician's retention-dynamics and
lifecycle boundary (`learning-process` §1, §4): the level as a deterministic
fold with a separated time reference, the diminishing-refresh reset
(resolving `project-backlog` BLG-sess-doc-2), purge execution and the
retirement lifecycle with the retired-`item_id` horizon (resolving
BLG-sess-pro-3), the disposition of OQ-6/OQ-11 magnitudes, and the
concept-level boundaries of calibration telemetry. Decided by consensus
`sess-technician-retention-dynamics` (2026-12-05). The stored inventory and
token schema stay normative in `learning-process` §4; the write boundary in
`technician-write-gates`, the read boundary in `technician-read-path`; this
document binds dynamics and lifecycle behavior only, introduces no new stored
category, and leaves the behavioral error enum Professor-owned (planned).

## 1. Scope

- In scope: level recomputation and its time reference; the diminishing-
  refresh reset; step-boundary channel semantics and lazy decay; purge, the
  retirement lifecycle and the historical namespace-map horizon; the
  normative-bound / initial-value / configuration split; calibration
  telemetry boundaries; the dynamics auditable-vs-promise split.
- Out of scope (givens): the channels, familiarity predicate, sense carrier
  and single stored numeric (`learning-process` §1); the inventory and token
  schema (`learning-process` §4); the S-A and S-B annex contents; the error
  enum (Professor vocabulary, BLG-sess-pro-2); exam-side specs; telemetry
  pipeline mechanics, schedulers, config formats (implementation).

## 2. Retention level as deterministic fold

- The stored level is an evidence-derived cache, never independently edited:
  the stored checkpoint is the fold of (evidence, knowledge model) at the
  last write, with no time reference baked in; decay is applied lazily at
  read over the interval from the last step event to the observer's `t_ref`.
  Drift repair per `learning-process` §4 extends, never contradicts, this.
- Recomputation is deterministic and the formula is public: an auditor who
  pins `t_ref` to the latest `step_id`'s event time and uses the parameters
  in force at that instant reproduces the level exactly; live reads use the
  same formula at wall-clock now. Grade reproducibility (`learning-process`
  §1) rests on identical auditor pinning, not intrinsic value constancy.
- The exam side never consults the formative level: the grade record is
  pinned in the exam evidence chain at exam time (`grading-model`); no
  exam-side amendment attaches to this contract.
- The read-path view contracts (`technician-read-path` §2) gain `t_ref` as an
  implicit parameter on **decay-sensitive views only** (staleness, repetition
  queue); familiar-sense and grading reads use the pinned mode. `t_ref` is
  not an input to the cache input-hash (`technician-read-path` §3);
  wall-clock-dependent views are not cacheable behind the input-hash. No
  fourth derivation: checksum, input-hash and `version_token` are unchanged.
- The `version_token` certifies structural consistency at issuance, not
  staleness at act; no `t_ref` binding at act time — the read/act window
  remains the read-path interleave residual. Storage carries no wall-clock
  timestamps beyond the step tokens; there is no decay sweeper (decay is the
  absence of events, not an event).

## 3. Diminishing refresh and the verified-success reset

- The per-sense cumulative refresh counter **resets on a verified successful
  retrieval of that sense**, conditioned on **cross-item independence**: the
  success token's `item_id` differs from the `item_id` of the most recent
  reset-triggering success for that sense, derived purely from stored token
  data — no new stored state or field.
- Active retrieval renews the refresh budget; a lifetime monotonic counter
  would conflate retrieval with storage strength and starve generic base
  senses (BLG-sess-doc-2, resolved with the farming bound of
  `docent-explain` §4 and the re-offer ceiling of `technician-write-gates`
  §7).
- No non-zero floor: refresh is strictly diminishing (the `docent-explain`
  invariant), so deliberate fail-then-success cycling yields only trivially
  small increments — a **documented accepted residual** under the two-layer
  formative floor (`sess-progress-storage-v2`): formative refresh carries no
  grades, exploitation is bounded to consolidation quality.
- **No retroactive propagation**: a reset affects only the tested sense's own
  future refreshes; building-block senses inside the answer earn nothing
  retroactively (incidental citation is not demonstrated retrieval; parallel
  to the read-path no-retro-edit rule).
- Operating symptom (not a defect): base-sense-heavy curricula may cycle
  explanation and brief-review frequently; remediation is curricular or
  configuration, not contract.

## 4. Step-boundary channel semantics and the time base

- Increments are triggered by stored token fields only (`outcome`,
  `feedback_delivered`, purpose flag per `technician-write-gates` §5) — no
  new field. The repeated-failure decrement fires at the next-step-boundary
  evidence scan over a cluster of **at least two distinct failed steps with
  no intervening success** (normative; magnitudes §7).
- Time base **wall-clock is normative** (forgetting tracks elapsed real time;
  study-time prohibited as default, advanced-config only later); decay shape
  **power-law/log-time normative, naive uniform exponential rejected**
  (`learning-process` §1, `sess-retention-level`); rate constants configurable.
- A sense decayed below familiarity between steps is legitimate state,
  returned as consolidation per `docent-explain` §3; decay never becomes
  observable.

## 5. Purge execution and the retirement lifecycle

- **One purge event per scope, atomic in storage, effective at a
  contract-declared horizon.** Course end purges at the course-end boundary
  of the Professor-owned course-state transition (`course-complete`); sense
  retirement — the knowledge-model edit **is** the Professor-authenticated
  act — schedules removal of that sense's records at the next lesson boundary
  or course end. The Technician executes reactively and holds no independent
  purge authority: **only Professor-authenticated acts cause a purge** and
  the Technician rejects purge requests outside those flows. Phased
  effectiveness preserves the consolidation frame (no "reappears as new").
- The purge is **journaled** in the step audit journal (`learning-process`
  §3, sole enumeration surface) as one audit-only-class entry, horizon =
  course retention, carrying exactly purge event, purged-step count, scope
  classification, timestamp — no content, no item breakdown (proof of
  intentional destruction, distinct from crash).
- The level, personal data of the learning project (`learning-process` §1),
  is **destroyed at purge with its evidence and substitution records** — no
  orphan persistence; retirement purges only the retiring sense's records.
  Post-course portability/transcript is **documented out of scope** and does
  not silently block purge; a future purpose reopens it by a new contract.
- **Documented honest loss** (parallel to the write-gates zero-token and
  read-path consistency-not-authentication bounds): after purge the journal
  survives under inherited classes while its evidentiary substrate does not;
  recomputational audit of purged scope is unavailable, stated here rather
  than implying auditability.
- **Accepted residual** (operator ruling): a purge may fire while a step is
  announced-open; no "no open step" precondition — the journal retains the
  announced scope under its inherited class, unpersisted tokens never
  arrive, the Student sees zero differentiation.

## 6. Historical namespace map and retired identifiers

- The historical namespace map (identifier↔name metadata, **no personal
  data**) is **decoupled from the evidence purge**, expiring on its own
  lifecycle act at the **later** of (a) post-purge audit-window close and
  (b) course end plus one post-course audit-review term — the term's notion
  and purpose (resolving deferred audit reads referencing retired identifiers)
  fixed here; its length is configuration, required non-null before first
  live pilot (operator ruling).
- Four-phase lookup: full resolution pre-purge; audit-window post-purge,
  resolution for audit replay only; after expiry, a static "retired"
  response; and gate-logic rejections of appends referencing retired
  identifiers are **self-contained** (decided without map lookup, unaffected
  by expiry). Knowledge-model rename historical identifiers share the horizon.
- The re-offer counter keeps "dies with the evidence it counts"
  (`technician-write-gates` §7): after purge or retirement, a recomputed zero
  count is contract-indistinguishable from a natural zero; side-channel
  flags disclosing *why* zero are prohibited.

## 7. Magnitudes: normative bounds, consensus initial values, calibration

- Each parameter is disposed as **contract-normative bound + consensus
  initial value + configuration inside the bound**, each value naming the
  invariant it serves. Normative and permanent: refresh strictly diminishing
  (`docent-explain`); practice-switch at **N ≥ 2** consecutive retrieval
  failures before guided practice (`learning-process` §3); spacing of **at
  least one step** between brief-review and primary explanation
  (`docent-explain` §3); failure cluster of at least two distinct steps;
  wall-clock base and power-law/log-time shape (§4).
- **Consensus initial values** (pilot baselines): familiarity threshold
  **0.7** on the 0–1 scale, increment anchors verified-success 0.40,
  explanation 0.15, capped building-block refresh at most 0.05 and
  diminishing (defaults honoring the `learning-process` §1 ordering success >
  explanation > capped refresh). The threshold sits **above one verified
  success and below two**: one lucky retrieval never opens the familiarity
  gate; two demonstrated retrievals do. Practice-switch initial **N = 3**;
  spacing initial **2 steps**.
- Initial values are calibration baselines: configuration inside their
  bounds, moved thereafter only by §8 calibration, never by contract drift.
  Unnamed magnitudes (caps, windows, farm thresholds beyond stated bounds)
  stay configuration under the same bound-naming discipline
  (`project-concept` OQ-6, OQ-11).

## 8. Calibration telemetry boundaries

- Telemetry serves the operator-declared purposes of **per-student
  adaptation** and **cross-student aggregate statistics**. Cross-student
  analytics is a **new data purpose**, not derivable from the primary purpose
  of `learning-process` §4; it rests on its own purpose-limitation basis.
- **Form**: aggregate-only (distributions, quantiles, modal frequencies);
  no individual-level cross-student linkage; per-student raw records
  discarded after aggregation. **No numeric cohort or bin-count regulation is
  fixed here** (operator directive 2026-12-05): anonymization is a
  conditional non-personal status under human-operator judgement
  (`calibration-telemetry` §5). Aggregates carry **no independent retention
  basis** — they live and die with the course at course-end purge; there is
  no survive-on-own-basis clause. An explicit **firewall between the
  formative store and the telemetry layer** binds both implementations.
- **Placement**: telemetry is a **consumer of derived state** — query-time
  recomputations and existing journal events — with provenance annotations,
  **never a source**; it never writes the canonical inventory
  (`learning-process` §4); its own logs live outside the canonical store
  (implementation). The collection mode, firewall surface, signal set,
  validation slice and telemetry auditable-vs-promise split are the
  `calibration-telemetry` annex.
- **Anti-profiling**: parameter-fit aggregates permissible; any metric
  enabling reconstruction of an individual cognitive profile, behavioral
  clustering, or proxy labels is prohibited (`learning-process` §1 ban).
- **Adaptation boundary**: automatic per-student calibration is restricted to
  the spacing interval and the practice-switch counter threshold; adjustments
  are monotonic, bounded by the §7 floors, interpolated gradually across
  sessions, read from configuration. Mode availability and all else
  Professor-configured stay Professor-set (`learning-process` §3): the
  Technician computes, the Docent decides, the Professor configures. The
  gradualness ceiling and Professor-facing explainability are contracted in
  `calibration-telemetry` §4 (consensus `sess-calibration-adaptation-gradualness`).
- **Parameter provenance**: recomputational replay uses the parameters in
  force at the pinned instant, not current values; the reference rule is
  concept, versioning mechanics are implementation.

## 9. Dynamics auditability and Student-facing bounds

- Mechanically auditable from stored records: deterministic replay (recompute
  at pinned `t_ref` and in-force parameters reproduces levels); the
  purge-journal entry as positive proof of intentional destruction; the reset
  rule and cross-item guard (from token `item_id` history).
- Promise-bound (self-enforced, no forensic trace; same split as the
  write-gates and read-path uniformity rules): phased-removal invisibility —
  purge produces no Student-visible transition when retirement horizons
  hold; purged-zero re-offer views indistinguishable from natural zero;
  decay never observable in interaction rhythm; calibration adaptation
  gradual, no step-change. The honesty limit is stated: these are promises,
  mechanical checks cover structure only.
