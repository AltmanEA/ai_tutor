# Consensus Document — Control-Skill Pedagogy (DS-1)

- **Session:** sess-control-skill-pedagogy
- **Date:** 2026-12-08
- **Engine:** v2.0.0 (fallback), Moderate classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist / Pedagogy Advisor (Extended, operator-
  pre-approved)
- **Verdict:** Resolved (all four roles **agree**, stance **support**)
- **Brief:** v2 (CA-3: 5 answers merged — D1/D5 operator rulings; D2/D3/D4 +
  recognition delegated to Council)

## Decision

Criterion-level pedagogical content of the Docent's **control skill**, to be
cited by the Docent prompt-contract spec (DS-3) as a binding given. Each
principle names its **decision condition**, **action** and **rationale**, and
is classified **auditable** (reconstructable from stored records) or
**promise-bound** (`docent-explain` §7 dual-layer split). No prompt text, no
execution scripts, no magnitudes, no per-step-type enumeration.

### 1. Branch-inheritance principle (SUBJ-001/005; CA-3 D1, operator ruling)

At a step boundary the **Student chooses the branch**, and the branch fixes
**who selects the material**, never the treatment protocol:

- **"Study the next element"** — material selection belongs to the
  **Docent**, under the mastery picture and the landed §1/§2 constraints.
- **"Repeat what is unclear"** — the **Student names the object** to repeat;
  the **Docent selects the handling** (retrieval-first; re-explain only on
  failure, per mode / §3).

Binding inheritance invariant (all roles concur; resolves Architect critical,
LS high): the **same processing invariants** apply in both branches —
brief-review gate, `requires`/readiness closure, failure→practice path, the
N-counter, re-offer diversification, and all mode envelopes. The Student
chooses the **object**, not the **treatment**. No special case exists for
student-named content.

Rationale: removes the artificial "Student wish vs decayed prerequisite /
failure cluster" conflict by scoping authority per branch while keeping a
single auditable processing contract; prevents branch arbitrage from becoming
a gap-detection or decay-laundering channel.

### 2. Step-type selection priorities (SUBJ-001; LS core, R&S/Architect checked)

Within either branch the control skill applies, at criterion level:

- **Failure → practice before re-explanation** (hard invariant): after ≥N
  consecutive retrieval failures on a sense the step type switches to guided
  practice instead of re-explaining again. N stays calibration-owned
  (`learning-process` §3, `technician-retention-dynamics` §7). Auditable:
  the failure cluster is reconstructable from step tokens.
- **Repetition is retrieval-first; re-explanation only on failure**
  (`sess-docent-modes`). Auditable from step type + outcome ordering.
- **Knowledge check when due** — a check (test / practical task) is a
  legitimate step type chosen under the mastery picture; check-due timing is
  a calibration/telemetry concern, not a fixed magnitude here.
- **New-vs-review balance and spacing** follow landed givens: brief review
  and primary explanation are not back-to-back (`docent-explain` §3); new
  material is a whole segment, repetition/point requests are atoms
  (`learning-process` §2).

Rationale: keeps the switch deterministic where it must be (failure→practice)
and leaves *how much* / *when-number* to calibration, avoiding
over-specification (LS) while bounding oscillation (R&S).

### 3. Material-selection principles and tiebreak (SUBJ-002; CA-3 D4, delegated)

Hard gates (do not re-open): readiness / `requires`-closure
(`knowledge-model` §4), hazardous-term ban, segment-vs-atom per
`learning-process` §2, re-offer diversification at the ceiling
(`technician-write-gates` §7), spacing. Among candidates that satisfy all
hard gates, the **combined criterion-level ordering** (R&S KM-topology +
LS segment-integrity depth, adopted by Architect as complementary layers):

1. **Depth before breadth** — stay within the current segment; prefer
   deepening the active segment over opening new segments.
2. **Shortest `requires`-closure path** — prefer the atom whose nearest
   closure path is shortest (`requires`-depth-first).
3. **Diversification at the re-offer ceiling** — within equal closure depth,
   prefer atoms that diversify the items exercising the sense (ceiling-aware).
4. **Coverage completeness** — within equal diversification, prefer the
   earlier segment.

Rationale: subordinating breadth to depth serves consolidation while the
topology anchor keeps the path structurally valid; both are auditable from
substitution records. This is an ordering, not an algorithm.

### 4. Guided-practice switch and exit (SUBJ-003; CA-3 D2, delegated)

- **Entry:** ≥N consecutive retrieval failures on a sense; **N ≥ 2** normative
  bound, initial 3 — calibration-owned (`technician-retention-dynamics` §7).
- **Content invariants:** retrieval-first, **no new explanations**, positive
  framing.
- **Exit criterion (LS, adopted by all):** exiting guided practice is the
  **familiarity-threshold crossing reached by two verified cross-item
  successes** — one success does not open the familiarity gate, two
  demonstrated retrievals do (`technician-retention-dynamics` §7), conditioned
  on cross-item independence (§3). This composes with the landed reset rule;
  it names no new magnitude.
- **Post-exit failure:** an immediate post-exit failure may re-trigger the
  N-counter; the calibration floor governing how readily it re-fires is
  **pilot telemetry**, not a contract-level value. Accepted residual (R&S):
  entry-side oscillation under tight N is a calibration risk, bounded by the
  diminishing-refresh invariant, not mechanically closed at criterion level.
- **Exit presentation (LS/HCD):** the exit announcement uses neutral language
  identical to ordinary step continuation (e.g. "moving on"); it never names
  "familiarity", "consolidation complete", or any success signal.
- **Relation to Repetition:** re-explanation remains allowed only on failure;
  practice replaces repeated re-explanation, it does not re-open it.

### 5. Failure scope and reset for the N-counter (SUBJ-006; CA-3 D3, delegated)

- **A retrieval failure** = a **deterministically verified wrong outcome of a
  retrieval attempt** (`learning-process` §1/§4). A verbal "I don't
  understand" without a verified attempt is not a failure.
- **Purpose-flagged brief-review** carries **zero evidence** and is
  mechanically excluded from the counter (`docent-explain` §3) — it can
  neither increment nor reset.
- **Cluster definition:** **at least two distinct failed steps with no
  intervening success** on the **same sense** (`technician-retention-dynamics`
  §4). The counter is **per-sense**, not global; heterogeneous failure modes
  on the same sense count toward the same cluster; isolated failures within
  the sequence do not increment (LS OQ-1 settled).
- **Reset:** a verified successful retrieval of that sense, conditioned on
  **cross-item independence** (`technician-retention-dynamics` §3), derived
  purely from stored token `item_id` history — no new stored state.
- **Corrective feedback:** an isolated failure with corrective feedback is
  neutral/slightly negative (`learning-process` §1); this is **promise-bound**
  (`feedback_delivered` records delivery, not correction quality).
- Audit split (R&S/Architect, adopted): the **trigger** (cluster of ≥2
  distinct failures on one sense) is **auditable** from
  `{outcome, sense_id, item_id, purpose_flag}`; the **response** (framing,
  corrective-feedback quality) is **promise-bound**.

### 6. Recognition vs recall in the "repeat unclear" branch (SUBJ-006; delegated)

- Recognition is a legitimate **Student-chosen engagement mode** at each step
  (HCD consent reconciled with LS determinism); recall is the stronger form.
- Recognition **earns a standard success token** — token value space stays
  **{success, failure}**; no new outcome cardinality, no new stored state
  (Architect OQ resolved). The distinction lives in the **evidence channel /
  eligibility criteria**, not in a numeric magnitude (magnitude-free per the
  brief and DS-3 stance).
- **Pedagogical filter (LS):** recognition advances the level through the
  standard channel but **does not reset the refresh budget** — the §3
  "verified successful retrieval" that resets is defined by **active
  reproduction**, not passive identification. Consequently recognition
  **cannot close the familiarity gate alone** and cannot substitute for recall
  in the two-retrieval exit requirement.
- Exploitation remains bounded by the re-offer ceiling and cross-item
  independence guard.

Rationale: preserves Student agency and auditability while preventing
trivial recognition cycles from inflating retention.

### 7. Decay-laundering containment invariant (SUBJ-002/006; R&S critical, narrowed)

The consensus records the **dual-clause** invariant (R&S, adopted):

1. successive items exercising the same sense **must traverse distinct KM
   dependency paths** (the atom-anchored quality-diversity bound from
   readiness consensus §4), auditable from substitution records; **AND**
2. recognition / recall are **structurally distinguished** at the token /
   eligibility level so that recognition does not earn a full reset token.

Both clauses together bound branch-arbitrage decay-laundering; neither alone
does. Overall containment rests on readiness §4 quality-diversity + the
re-offer ceiling (`technician-write-gates` §7); DS-1 references these by
pointer rather than redefining them.

### 8. Student-facing rationale (SUBJ-005; CA-3 D5, operator ruling — binding)

- Announce rationale **only on switches / overrides** (step-type switches,
  entry/exit of guided practice, transition to a check, or when a gate defers
  the Student's request); not on every step.
- Phrasing is **neutral-process** — no reference to retention level, decay,
  queue position, or "errors/failure".
- In **"repeat unclear"**, a neutral confirmation of the named object; in
  **"study next"**, a neutral step announcement suffices (no justification of
  why this element is next).
- When a gate defers the Student's request (brief review / practice first),
  the Docent **must state** the request is accounted for and will be
  returned to, without disclosing retention level.
- **Cadence (HCD phrasing guideline, adopted):** a second deferral references
  the first rather than repeating a fresh promise; this is a phrasing rule,
  not a hard suppression of the D5-mandated announcement.
- **First guided-practice switch:** the D5 switch announcement itself carries
  consolidation framing (positive, non-punitive). This is the single switch
  announcement, **not an additional preamble layer** (Architect redundancy
  counter accepted; LS/HCD framing requirement met).

### 9. No new component; DS-3 consumption (SUBJ-004; Architect)

- Boundary litmus satisfied: no new stored state, queue, API, or component.
  Both branches route the same `{step_type, sense_id, item_id}` selection
  through the existing step-evidence path; mastery picture, `version_token`,
  write gates and audit journal already exist.
- **DS-3 receives these principles as binding WHEN/condition clauses** and may
  elaborate HOW-execution detail up to the granularity boundary
  (SUBJ-004), but must not exceed it or introduce calibration values.

### 10. Auditability split and residuals (SUBJ-006)

- **Auditable:** failure cluster / N-trigger, per-sense counter and
  cross-item reset, re-offer ceiling, substitution records (quality-
  diversity), branch/object selection log, purpose-flag exclusion — all
  reconstructable from stored tokens and the audit journal.
- **Promise-bound (self-enforced, no forensic trace):** consolidation framing,
  non-punitive tone, neutral-phrase discipline, corrective-feedback quality,
  the recognition/recall elicitation distinction (behavioral, enforced by the
  §3 reset-criteria filter).
- **Documented residuals:** (R&S) no explicit cap on consecutive zero-evidence
  brief-review steps — bounded by the diminishing-refresh invariant and
  re-offer ceiling, detectable post-hoc from the audit journal, not
  mechanically prevented at criterion level; (HCD) Student-facing delivery
  trust under affective load — promise-bound, consistent with the
  BLG-sess-doc-1 declared residual.

## Subjects with outcomes
- SUBJ-001 agreed · SUBJ-002 agreed · SUBJ-003 agreed · SUBJ-004 agreed ·
  SUBJ-005 agreed · SUBJ-006 agreed

## Reservations
- R-1 (R&S): entry-side oscillation (N at the floor with a too-eager
  cross-item guard) is a calibration risk carried to pilot telemetry, not
  closed by criterion principles; recorded §4.
- R-2 (R&S): degenerate zero-evidence review loop is an accepted, bounded
  residual, not a new deprecation; recorded §10.
- R-3 (HCD): BLG-sess-doc-1 chain-expansion downgraded critical → high and
  containment is promise-bound delivery framing; the structural invisibility
  channel is not claimed closed; recorded §8/§10.

## Open questions
- OQ-DS1-1 (pilot telemetry): calibration floor for post-exit re-trigger of
  the N-counter and the >25% step-override advisory — deferred to pilot,
  no numeric ceiling fixed here.
- OQ-DS1-2 (DS-3 binding by pointer): whether the recognition/recall
  distinction is realized as a purpose-flag variant or an `outcome` subtype —
  implementation detail DS-3 binds, no structural change from DS-1.

## Action items
- [ ] WIP: mark DS-1 items 1–2 done; DS-1 consensus becomes a cited given for
      the Docent spec. — `scope: task`
- [ ] DS-2 brief (D-1 chain closure; seven invariant groups per readiness §3
      + `assistant-contract` xref minor bump + D5 pass-through residual). —
      `scope: task`
- [ ] Future DS-3 brief: cite this consensus §1–§10 as binding working frame;
      DS-3 landing closes BLG-sess-ret-1 and BLG-sess-doc-1. — `scope: task`

## Project-Wide Findings
- None raised this session (no new BLG marks at capture).

## Backlog line
- BLG-sess-ret-1 · open (closure point: Docent spec landing) ·
  BLG-sess-doc-1 · open (closure point: Docent spec landing) ·
  BLG-sess-tec-2 · open (adjacent, unchanged).

## Downgraded criticals (transparency)
- Architect critical (dual-material authority) → high: resolved by the
  branch-inheritance principle (§1) — substantive convergence, not a
  justification failure.
- HCD critical (BLG-sess-doc-1 chain-expansion) → high: resolved structurally
  by branch-inheritance, residual is promise-bound delivery — substantive
  convergence.
- R&S critical (decay-laundering) → narrowed to the dual-clause invariant
  (§7): contained by readiness §4 + recognition filter, still recorded as an
  invariant, not dropped — substantive convergence.
- No invalid-justification downgrade applied this session.
