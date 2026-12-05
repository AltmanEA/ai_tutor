# Consensus Document — Technician retention dynamics & lifecycle (sess-technician-retention-dynamics)

Date: 2026-12-05 · Mode: operational fallback v2.0.0 · Roles: Architect,
Reliability & Security Specialist, Human-Centric Designer (Core) + Data
Stewardship Compliance Specialist, Learning Scientist (Pedagogy) (Extended,
analyzer-recommended, operator-accepted)

## Verdict

**Resolved** — all five roles `support` / `agree` after one discussion round
plus one operator clarification round (D-6 amended by operator authority;
learning pass 1 returned no contradictions; four roles delivered one-line
deltas). Round-1 tensions (Architect stability claim vs R&S replay finding;
LS success-reset vs R&S farming vector; HCD retirement-window vs Architect
atomic purge; HCD fix-now vs LS bound-not-value) all converged; no residual
blocks. One formal deviation normalized: HCD emitted `agreed-rounds`
(non-canonical) → read as `agree`.

## Decisions

### D-1 (SUBJ-001) · Level as deterministic fold; `t_ref` contract
The stored level is an evidence-derived cache, never independently edited
(extends `sess-progress-storage-v2` D-1 drift-recompute): the stored
checkpoint is `fold(evidence, km)` evaluated at the last write, with **no
time reference baked in**; decay is applied **lazily at read**:
`level = decay(fold(evidence, km), t_ref − t_evidence)`.
- Grade reproducibility = every auditor anchors identically at
  `t_ref = max(step_times)` of the folded evidence (deterministic public
  formula, not intrinsic value constancy — Architect R1 "stability" claim
  corrected in R2); live-facing reads use `t_ref = wall-clock now`.
- The S-B view tuple gains an **implicit `t_ref` on decay-sensitive views
  only** (staleness, repetition queue); familiar-sense evaluation and grading
  reads are the pinned-replay mode. `t_ref` does **not** enter the cache
  input-hash (wall-clock in a hash breaks coherency); wall-clock-dependent
  views are not cacheable behind the input-hash. No fourth derivation
  (`technician-read-path` §3 stands).
- No new stored timestamps beyond what step tokens already carry; no decay
  sweeper. `version_token` certifies structural consistency at issuance, not
  staleness-at-act — within the S-B accepted interleave residual; no `t_ref`
  binding at act time.

### D-2 (SUBJ-002) · Diminishing-refresh reset — resolves BLG-sess-doc-2
The per-sense cumulative-refresh counter **resets on verified successful
retrieval of that sense**, conditioned on **cross-item independence**: the
success `item_id` differs from the `item_id` of the most recent
reset-triggering success for that sense (derivable from stored token data;
no new state). Learning-science ground: active retrieval renews the refresh
budget (spacing/stability literature); a lifetime monotonic counter conflates
retrieval- with storage-strength and starves generic base senses.
- **No non-zero floor** (LS over R&S's alternative): the asymptotic
  diminishing curve plus the `docent-explain` §4 structural-delta/novelty
  bound plus the re-offer ceiling already drive the farm residual below the
  D-5 formative floor.
- **No retroactive propagation**: reset affects only the tested sense's own
  future refreshes; building-block senses earn nothing retroactively
  (incidental citation ≠ demonstrated retrieval; mirrors the
  `technician-read-path` no-retro-edit rule).
- Documented accepted residuals: fail-then-success cycling yields at most
  trivial increments (guard + asymptotic bound); base-sense-heavy curricula
  may cycle explanation↔brief-review frequently — operating-as-designed
  symptom, remediable at curricular/config level, not contract.

### D-3 (SUBJ-003) · Channel semantics at step boundary
Decay is not an event: it is the absence of events, integrated lazily over
the interval from the last step event to `t_ref`; nothing sweeps, nothing new
is stamped. The repeated-failure decrement fires on the next-step-boundary
evidence scan (`sess-progress-storage-v2` D-2) over clusters of **≥ 2
distinct steps with no intervening success** (normative definition;
magnitudes OQ-6). Time base **wall-clock is normative** (forgetting is
biological elapsed time; study-time prohibited as default, advanced-config at
most); decay shape **power-law/log-time normative, naive uniform exponential
rejected** (`sess-retention-level` D-3 reaffirmed); rate constants
configurable.

### D-4 (SUBJ-004) · Purge execution and lifecycle
- **Single purge event per scope, atomic in storage**, **effective at a
  contract-declared horizon**: sense retirement schedules removal at the
  next lesson boundary or course end (phased removal preserves the
  consolidation frame; no Student-visible "reappears as new"); course-end
  purge fires at the course-end boundary.
- **Purge authority = Professor-authenticated acts**, no separate auth
  machinery: course end via the Professor-owned course-state transition
  (`course-complete`); sense retirement — the KM edit itself **is** the
  authenticated act; the Technician executes reactively (explicit
  Professor-authentication phrasing per R&S, composite with Architect's
  state-machine framing).
- **The purge is journaled**: one step-audit-journal entry, audit-only
  retention class, horizon = course retention, carrying exactly the
  minimization-clean proof of intentional destruction:
  `{event: purge, count_purged_steps, scope classification, timestamp}` —
  no content, no item breakdown.
- **Personal-data destruction**: the retention level (learning-process §1
  personal data) is destroyed at purge together with its evidence tokens and
  substitution records — no orphan persistence; retirement purges only the
  retiring sense's records. Post-course portability/transcript: **documented
  out of scope** — does not silently block purge (future purpose reopens).
- **Post-purge recomputational auditability is a documented honest loss**:
  the journal survives under inherited classes; its evidentiary substrate
  does not; the annex states this rather than implying auditability
  (bounded-honesty family: write-gates §5, read-path §7).
- **Accepted residual (operator ruling OQ-D)**: a purge may fire while a
  step is announced-open — no "no open step" precondition; the journal
  retains the step's announced scope under its inherited class, zero
  Student-visible effect (D-5 formative floor).

### D-5 (SUBJ-004, BLG-sess-pro-3) · Namespace-map horizon — resolves BLG-sess-pro-3
The historical namespace map (id↔name metadata, **no personal data**) is
**decoupled from the evidence purge** and expires on its own lifecycle act
at horizon = the later of (a) post-purge audit-window close and (b) course
end plus **one post-course audit-review term** (operator ruling OQ-B: the
notion and its purpose — resolving deferred audit reads after purge — are
fixed in the annex; the term length is operational configuration with a
non-null-before-pilot obligation). Four-phase lookup policy: (i) pre-purge
full resolution; (ii) post-purge audit window — resolution for audit replay
only; (iii) after horizon — static "retired" response, self-contained reason
codes (gate-logic rejects without map lookup). **KM rename historical ids
share this horizon** (S-B AI-3 closed). Re-offer counter keeps "dies with
the evidence it counts"; after purge, purged-zero is contract-indistinguishable
from natural-zero (side-channel flags disclosing *why* zero are prohibited).

### D-6 (SUBJ-005) · Magnitudes: normative shape, consensus initial values, telemetry calibration
**[Amended by operator clarification 2026-12-05 — supersedes the null-slot
composite of Round 2.]** Every OQ-6/OQ-11 parameter is disposed as
**contract-normative bound + consensus initial value + calibration by
telemetry from first live tests**. The annex fixes shape/monotonicity
invariants and initial baselines; values remain operational configuration
inside the bounds, each naming the invariant it serves.

Normative bounds (permanent): practice-switch N ≥ 2; spacing ≥ 1 step
between brief-review and primary explanation; failure cluster ≥ 2 distinct
steps with no intervening success; refresh strictly diminishing in
cumulative refreshes (existing invariant, `docent-explain` §4); wall-clock
time base; power-law/log-time decay shape.

**Consensus initial values (Learning Scientist R3, adopted):**
familiarity threshold **0.7** on a 0–1 scale, with increment anchors
verified-success 0.40, explanation 0.15, capped building-block refresh
≤ 0.05 diminishing (operational defaults honoring the `learning-process` §1
ordering success > explanation > capped refresh); practice-switch N **3**;
spacing **2 steps**.
- Threshold bound restated during consolidation: **above a single-success
  increment and below two successes** — familiarity requires demonstrated
  repeated retrieval (one lucky pass never opens the gate; two demonstrated
  retrievals ≈ 0.80 clear it). This supersedes the Round-2 phrasing
  "below the success-increment ceiling" (unreachable-else starvation
  reading) with the operator-confirmed intent.

Calibration (operator ruling OQ-A): the installation adapts to the current
student (per-student calibration) and collects cross-student aggregate
statistics; validation starts at first live tests. Telemetry mechanism =
separate work unit (WIP plan); its **concept-level boundaries** are fixed
here in D-8.

### D-7 (SUBJ-006) · Dynamics auditable-vs-promise split
Mechanically auditable from stored records: deterministic replay
(recompute-from-evidence at pinned `t_ref` **and parameters in force at
that instant** reproduces levels); the purge-journal entry as positive proof
of intentional destruction; reset and cross-item guard verifiable from token
`item_id` history; k-anonymity of telemetry bins (structural property of
the aggregate). Promise-bound: phased-removal invisibility (one uniformity
sentence: purge produces no Student-visible transition when retirement
horizons hold — invisibility by construction preferred over uniformity by
promise); zero-differentiation of purged-zero re-offer views; decay never
observable; calibration adaptation gradual (no rhythm step-changes).

### D-8 (operator amendment) · Telemetry boundaries
- **New data purpose**: cross-student analytics is a distinct processing
  purpose, not derivable from the primary purpose (Docent mastery picture,
  audit, grade reproducibility) — separate basis under purpose limitation.
- **Form**: aggregate-only (histograms, quantiles, mode-frequency);
  ≥ 5 bins per quantity; **k-anonymity k ≥ 5 per bin** else the bin is
  dropped; no individual-level cross-student linkage; per-student raw
  calibration records discarded after aggregation; anonymization before
  telemetry leaves the course boundary; properly aggregated statistics are
  no longer personal data and may survive the course-end purge on their own
  basis; an explicit **firewall between the formative store and the
  telemetry pipeline** binds the annex.
- **Placement**: telemetry is a **consumer of derived state** (query-time
  recomputation or existing journal events) with provenance annotations,
  **never a source**; it never writes into the canonical inventory
  `{levels, evidence, km}`; operational logs live outside the canonical
  store (implementation, provenance annotation only).
- **Anti-profiling**: parameter-fit aggregates permissible; any metric
  enabling reconstruction of individual cognitive profiles, behavioral
  clustering, or proxy labels is prohibited (learning-process §1 ban).
- **Adaptation boundary**: Technician-auto (invisible) calibration is
  restricted to spacing and practice-switch N (counter threshold), monotonic
  and bounded by the contract floors, read from operational configuration;
  mode availability remains exclusively Professor-set (learning-process §3);
  adaptation interpolates gradually across sessions; collection is
  fire-and-forget with zero student-visible latency (Technician computes,
  Docent decides, Professor configures — unbreached).
- **Parameter provenance for reproducibility**: recomputational replay uses
  the parameter set in force at the pinned instant, not current values;
  config versioning is implementation, the reference rule is concept
  (Architect R3).

### D-9 · Boundary litmus
Purge scheduler mechanics, timer services, wall-clock source, config file
formats, cooling-period mechanics, telemetry pipeline implementation, config
versioning mechanics: implementation (provenance annotations only). Contract
trigger, authenticated actor, audit trace, horizon formulation, telemetry
purpose/form/boundary: concept — all contracted above.

## Subjects — outcomes
- SUBJ-001 fold + time reference — agreed (D-1)
- SUBJ-002 diminishing reset — agreed (D-2) — **BLG-sess-doc-2 resolved**
- SUBJ-003 channel semantics, lazy decay — agreed (D-3)
- SUBJ-004 purge + lifecycle — agreed (D-4) — BLG-sess-pro-3 → D-5
- SUBJ-004/BLG-sess-pro-3 map horizon — agreed (D-5) — **BLG-sess-pro-3 resolved**
- SUBJ-005 magnitudes disposition — agreed (D-6, amended by operator OQ-A)
- SUBJ-006 auditability/uniformity — agreed (D-7)
- (amendment) telemetry purpose/form/boundary — agreed (D-8, clarification round)

## Role reservations (non-blocking)
- Architect: annex names the view-tuple seam explicitly (which views are
  wall-clock-dependent); exam-side reproducibility handled exam-side (OQ-C
  closed: exam self-contained, grading-model pins grade record at exam time).
- R&S: explicit Professor-authentication phrasing in the annex purge section
  (folded into D-4); residual documentation inline, not a separate register.
- HCD: telemetry collection fire-and-forget (no timing artifacts);
  adaptation by gradual interpolation; side-channel prohibition wording in
  the uniformity section.
- Data Stewardship: purge-journal payload stays exactly the four fields;
  formative-store/telemetry-pipeline firewall explicit in the annex;
  k ≥ 5 bin rule binding.
- Learning Scientist: wall-clock default normative (study-time only later
  advanced config); reset rule wording verbatim from R2; initial baselines
  0.7 / N=3 / spacing 2 with the restated threshold bound (above a single
  success, below two).

## Open questions — operator disposition (2026-12-05)
- OQ-A (pilot-critical values): **operator ruling** — consensus initial
  values now (0.7 / 3 / 2, LS R3), telemetry validation from first tests,
  per-student adaptation + cross-student aggregates; telemetry mechanism to
  WIP plan (D-8 boundaries concept-fixed).
- OQ-B (term length): **accepted recommendation** — notion + purpose in the
  annex, length operational config, non-null before pilot (D-5).
- OQ-C (exam-side reproducibility): **no** — exam side self-contained
  (grading-model pins grade record in the evidence chain; S1 closed); exam
  specs untouched.
- OQ-D (purge vs open step): **variant 1** — accepted residual under D-5,
  no precondition (D-4).

## Action items
- AI-1 (`scope: task`): draft annex spec `technician-retention-dynamics`
  0.1.0 (Abstraction: format; precedents technician-write-gates /
  technician-read-path) from D-1..D-8; pointer from `learning-process` §4
  (0.9.0 → 0.10.0). Anti-stub check at approve (≥~40 content lines).
- AI-2 (`scope: task`): backlog — BLG-sess-doc-2, BLG-sess-pro-3 → resolved
  via extract-tool status path with notes.
- AI-3 (`scope: task`): WIP — new planned work unit: telemetry for parameter
  calibration (per-student adaptation + cross-student aggregates) within the
  D-8 boundaries; recorded by orchestrator in WIP.md.
- AI-4 (`scope: task`): carry to WIP item 7 (Professor vocabulary) — none
  new; item 8 (guide pins) unchanged.

## Project-Wide Findings
- [x] BLG-new-1 · [medium] · `required_before_pilot`/credibility-audit
  obligations lack a formative-side enforcement point · **DISMISS (operator,
  2026-12-05)** — mooted by OQ-A: pilot-critical values are fixed by
  consensus now (no null slots to police); the telemetry calibration plan
  (WIP) carries the empirical validation.
- [x] BLG-new-2 · [low] · post-course purposes unadjudicated while purge is
  destructive · **DISMISS (operator, 2026-12-05)** — portability stays
  documented out of scope; no backlog entry.

## Backlog visibility
BLG-sess-doc-2 **resolved** (D-2) · BLG-sess-pro-3 **resolved** (D-5) ·
BLG-sess-pro-2 open (WIP item 7) · BLG-sess-tec-1/tec-2 deferred ·
BLG-sess-ret-1 open (Exam track) · BLG-sess-doc-1 open · BLG-sess-exp-1 open
(unchanged) · BLG-new-1/BLG-new-2 dismissed this session (no entries).
