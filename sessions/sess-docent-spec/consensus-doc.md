# Consensus Document — Docent Spec (DS-3)

- **Session:** sess-docent-spec
- **Date:** 2026-12-08
- **Engine:** v2.0.0 (fallback), Moderate classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist / Pedagogy Advisor (Extended, operator-
  pre-approved)
- **Verdict:** Resolved (all four roles **agree**, stance **support**; Phase 2
  carried HCD, R&S and LS `concerns`, all resolved in Discussion Round 1)
- **Brief:** v2 (CA-3: 5 operator answers D1–D5 merged — D1 lexicon authorship,
  D2 formative non-triviality, D3 abort surface, D4 passive audit, D5 spec
  id/shape)

## Decision

The **Docent specification** (`docent-contract`) — the skill / prompt-contract
spec of the Docent, examiner/assistant precedent shape. It **composes** over
the landed explanation contract (`docent-explain` §2–§7), the landed
control-skill pedagogy (DS-1 `sess-control-skill-pedagogy` §1–§10) and the
landed render→Student invariants (DS-2 `sess-docent-chain-closure` §1–§10), and
absorbs the in-spec obligations fixed by the readiness consensus
(`sess-docent-spec-readiness` §2, §4, §5, §6, §7). Each chapter names its
condition, action, rationale, and **auditable vs promise-bound** classification
(`docent-explain` §7 split). No prompt text beyond the mandated lexicon, no
execution scripts, no magnitudes, no per-step-type enumeration. DS-3 landing
closes **BLG-sess-ret-1** and **BLG-sess-doc-1**.

### 1. Spec shape and composition (SUBJ-001)

- **New spec `docent-contract`** (umbrella prompt-contract, version 0.1.0). The
  explanation skill stays owned by `docent-explain`; `docent-contract` cites it
  and does not re-define it. Compliance shape follows the examiner/assistant
  precedent: a prompt contract of behavioral invariants plus a pre-pilot audit
  package, **no runtime code enforcement** (operator ruling; residuals
  declared, never gated).
- **Composition, not redefinition:** pointer-based citation of
  `docent-explain` §2–§7, `learning-process` §1–§4, DS-1 §1–§10 and DS-2 §1–§10.
  No second pipeline; no duplicated procedure; no second source of truth. The
  contract is self-contained through an explicit pointer table, not through
  verbatim restatement (CA-3 D5).
- **Dual-layer split mandatory:** every claim is either structurally auditable
  (observable named) or a declared, never-gated behavioral promise. No claim
  hovers in the gap.
- **Boundary litmus:** no new stored state, queue, API, storage, alerting,
  renderer contract, or runtime gate. Leftover needs land as declared
  residuals.

Rationale: the white space is the assembly and the four new chapters
(formative-check, repetition-leakage, lexicon, audit package), not a
re-derivation of landed law. Pointer discipline prevents drift; the dual-layer
split prevents over-trust.

### 2. Docent prompt-contract composition (SUBJ-002)

The contract binds the Docent's behavior across the explanation skill, the
control skill and the mode envelope, with one composition rule:

1. At a step boundary the Docent reads the mastery picture and validates the
   `version_token` before acting (`learning-process` §4, `technician-read-path`).
2. It applies **DS-1 branch inheritance and selection**: in "study next" the
   Docent selects material under the DS-1 §2/§3 ordering (failure → practice
   before re-explanation; depth before breadth → shortest `requires`-closure →
   diversification at the re-offer ceiling → coverage completeness); in
   "repeat unclear" the Student names the object and the Docent selects the
   handling. The same processing invariants apply in both branches (DS-1 §1).
3. It loads the matching skill — explanation (`docent-explain`) or control
   (this contract) — inside the mode envelope (`learning-process` §3: Study,
   Repetition, Consultation; Diagnostic terminal).
4. Its output is formed through the DS-2 render pipeline (§5 below).

- **Candidate set:** the Technician computes the familiar-sense set and the
  candidate atoms (`learning-process` §1); the **Docent makes the pedagogical
  choice** within the DS-1 ordering — it does not independently enumerate
  `requires`-closure. The composition rule therefore binds *selection among
  supplied candidates*, not candidate generation.
- **No new magnitudes:** N (≥ 2, initial 3), spacing, familiarity threshold and
  refresh shape stay calibration-owned (`technician-retention-dynamics` §7);
  this contract names invariants, never values.

Rationale: makes the assembly deterministic where it must be (failure →
practice) and leaves *how much / when-number* to calibration, without adding
execution detail (DS-1 §9, LS).

### 3. Formative-check authoring chapter (SUBJ-003; closes BLG-sess-ret-1)

A formative check is a Docent-authored, in-flow instrument, not a summative
exam item (`exam` §3 blind-authoring stays summative-only; formative
self-authorship remains legitimate).

- **Atom-anchored answer keys:** every formative item's correct answer is
  verifiable by cross-reference against `knowledge-model` atom identities —
  never free-text derived from model inference.
- **Verifier-schema declaration:** the deterministic verifier format is
  declared, not assumed (`learning-process` §4; `technician-write-gates`). The
  Docent contract binds **how it is applied**; storage format stays the
  Technician-side record model. The declaration distinguishes the
  **eligibility channel** (recognition vs recall) as the verifier's
  eligibility-criteria path — derived from the item/atom type and verifier,
  **not a new stored attribute and not a new outcome cardinality**; the token
  value space stays `{success, failure}`.
- **Recognition/recall containment (DS-1 §6):** recognition may earn a
  standard success token, but it **cannot close the familiarity gate alone and
  cannot reset the refresh budget**; the reset/exit criterion requires active
  reproduction (recall). This makes the DS-1 §7 dual-clause containment
  mechanically inspectable at the eligibility-criteria layer.
- **Structural non-triviality (CA-3 D2):** each item exercises a sense **not
  exercised via the same atom since the last verified success on that sense** —
  a magnitude-free, event-bounded window. This replaces a numeric window cap
  and prevents trivial-but-diverse cycling. No minimum-item count is fixed;
  that stays calibration-owned.
- **Quality-diversity bound:** successive items exercising a sense traverse
  **distinct atom-dependency paths**, auditable from substitution records
  (readiness §4).
- **Magnitude-free success condition:** count-once + generation-source bound +
  diversity floor; no dependence on deferred OQ-6/OQ-11 magnitudes.
- **Guided-practice switch is a hard behavioral invariant:** after N
  consecutive retrieval failures on a sense the step type changes to guided
  practice (retrieval-first, no new explanations, positive framing); N stays
  calibration-owned (DS-1 §2/§4).
- **Pre-pilot audit item (passive):** formative evidence tokens correlate with
  retained knowledge structure, reproducible from evidence alone — a passive
  read of the evidence-token schema joined against the knowledge-model
  hierarchy; no new collection or aggregation.

Rationale: a Docent that both authors and grades its own checks must not
self-validate upward movement (BLG-sess-ret-1). Atom anchoring, the eligibility
channel and the diversity floor bound that without a new component.

### 4. Repetition-selection leakage chapter (SUBJ-004; closes BLG-sess-doc-1)

- **Delivery invariants (promise-bound):** interleaving dispersion; neutral
  sense naming; no distinguishable queue signals; no tone shift keyed to decay
  beyond the consolidation frame (`docent-explain` §5).
- **Honest declared residual:** the structural channel is **not closed** and is
  **never gated** — a Student may still infer decay from selection patterns.
  This is partial mitigation plus a declared residual, not a closure claim.
- **Pre-pilot audit item (passive):** queue-selection entropy monitoring,
  reading dequeue timestamps from the **step audit journal**; passive,
  informational, never gating. It cannot distinguish organic topology from
  intentional laundering — that limit is declared.
- **No new K-cap magnitude:** the re-offer ceiling
  (`technician-write-gates` §7) and the diversification obligation already
  bound the channel; a second calibration-owned cap would violate
  maximum-simplicity and the boundary litmus.

Rationale: BLG-sess-doc-1 is closed as partial mitigation + declared residual,
consistent with the readiness §5 disposition; the residual is stated, never
hidden.

### 5. Render→Student segment chapter (SUBJ-005; DS-2 by pointer)

`docent-contract` **lands DS-2 §1–§10 as prompt-contract text by pointer** — no
re-litigation, no mandatory second `assistant-contract` bump (DS-2 §9):

- **Four-stage pipeline:** build → tone-unification (promise) → final-check
  (structural only) → emit; a failed final-check emits no partial output and
  routes to an ordinary step abort.
- **Closed four-check auditable subset:** (a) `version_token` validated at act;
  (b) post-substitution structural completeness + substitution record per step
  + no zero-length payload; (c) count-once checksum match; (d) purpose-flagged
  `brief_review` carries zero evidence.
- **`version_token` map:** `act-validates` (live render, brief review,
  re-explanation, cached derived view; failed validation → single silent fresh
  re-read → second failure = ordinary step abort) vs `acquisition-inherits`
  (staged replay: replay inherits assembly-time validity, not replay-time);
  three-vector staging→replay residual declared.
- **D5 opacity residual** with its tone-unification precondition; **OQ-DS2-3
  resolved factually:** per-atom **provenance facts** (authoring role; mode-B
  source material identity + per-link disposition) are a blocking metadata set
  (`material-authoring` §4; `material-authoring-contract` §2/§4;
  `material-authoring-modes` §2.4), so the metadata-completeness audit proxy is
  a **passive read** of the existing payload; tone-unification *quality* stays
  promise-bound.

Rationale: the render segment is the below-submission defense that
`assistant-contract` §1/§6 deferred here; DS-2 closed it and DS-3 adopts it
verbatim by pointer.

### 6. Residual-framing lexicon chapter (SUBJ-006; CA-3 D1 = b)

- The lexicon is **authored AND bound here**, in a Docent communication-behavior
  chapter parallel to `docent-explain` §5. It holds **3–5 approved phrases**
  (≤ ~20 words each, assistant-label convention) the Docent may use when a
  Student **presses on content provenance** — never naming the Professor
  content-approval gate (the sole barrier) or implying hidden layers.
- **Authorship/approval path:** Council drafts the phrase set; each phrase
  carries a **one-line opacity rationale**; **HCD validates every candidate**
  against its five constraints (no provenance tell, no blame, no hidden-layer
  implication, no punitive feel, preservation of the consolidation frame)
  **before operator approval**; **landing is gated on operator approval of the
  exact set**. No numeric cadence limits — phrase quality is semantic.
- **Draft phrase set (for operator approval at landing):**
  1. "This is part of your course material, and I'm here to help you work
     through it." — *Rationale:* frame at course level; no authoring or gate
     layer disclosed; keeps focus on learning.
  2. "Everything I share comes from what this course covers — let's keep
     building on what you know." — *Rationale:* course-level origin only, no
     hidden-layer implication; consolidation frame.
  3. "I work from this course's material; tell me what feels unclear and we'll
     go through it together." — *Rationale:* redirects from provenance to
     learning; no blame; no system-state reveal.
  4. "This belongs with the material you're studying here. If something seems
     off, say so and we'll work through it." — *Rationale:* invites scrutiny
     without revealing a verification layer or implying unchecked content.

Rationale: the lexicon is the one place the contract emits operator-visible
Student-facing wording; the approval gate keeps the D5 opacity claim honest.

### 7. Student-visible surface and abort/recovery (SUBJ-007; DS-1 §8 + DS-2 §5/§8)

- **D5 opacity, single voice, no provenance tell:** no disclosure of the
  Professor gate, the sole barrier, or hidden layers; no source-keyed lexical
  selection or register switch.
- **A single parallel-template family** expresses both abort channels — a
  **system-initiated redirect** (failure cluster / gate deferral) and
  **Student-named-object handling** under DS-1 branch inheritance — via slot
  substitution only, sharing sentence rhythm and a word-count band, with no
  channel-specific discourse markers. No numeric cadence limit (CA-3 D3 = a,
  CA-3 D1 discipline).
- **Scope boundary (LS):** the explicit structural distinction binds at the
  **switch-entry** moment (where framing *is* the switch announcement); at
  **exit**, ordinary neutral continuation language applies (DS-1 §8). The
  D3/DS-1 §8 tension dissolves because they govern different flow points.
- **Neutral-process rationale only on switches/overrides** (DS-1 §8); no
  reference to retention level, decay, queue position, or failure; no "gap /
  deficiency / error" vocabulary; no new Student-facing error-state.
- **Declared residuals:** the **interaction-pattern side channel**
  (timing-frequency leakage) is promise-bound with no forensic guardrail; the
  **single-interruption-type perception** is a design target validated at
  pilot, not an a priori empirical invariant (perception-of-uniformity
  residual).

Rationale: preserves Student predictability and agency without turning the
abort surface into a diagnostic channel.

### 8. Enforceability, pre-pilot audit package, auditability split (SUBJ-008)

- **Enforcement:** prompt contract + pre-pilot audit, **no runtime gates**
  (`examiner-contract` §8 precedent); residuals declared, never gated.
- **Auditable (structurally reconstructable):** the four render checks (`§5`);
  substitution-record existence; `version_token` validation events; the
  formative eligibility channel (recognition/recall) and atom-anchored key
  match; quality-diversity from substitution records; purpose-flag zero-evidence
  exclusion.
- **Promise-bound (no forensic trace):** tone-unification quality, re-expression
  non-occurrence, register channel, consolidation framing, neutral-phrasing
  discipline, interaction-pattern side-channel avoidance, single-interruption
  perception, cognitive depth of formative items.
- **Declared residuals:** re-expression non-occurrence; staging→replay window
  (three vectors); register channel; D5 opacity / trust calibration;
  repetition interleaving dispersion; recognition/recall cognitive-depth limit.
- **Pre-pilot audit package** enumerates **only concrete passive reads over
  named fields** plus declared residuals — no fabricated pass/fail predicates
  (CA-3 D2 honesty precedent). Named reads: (i) step-audit-journal timestamps
  (queue-selection entropy); (ii) evidence-token schema
  `{step_id, sense_id, item_id, outcome, feedback_delivered}` joined against
  the knowledge-model hierarchy (formative correlation). **No new collection,
  aggregation, or alerting** (CA-3 D4 = a; boundary litmus).
- **Progressive disclosure** (`assistant-contract` §7): category counters
  default, sub-items behind an explicit drilldown toggle.

Rationale: an honest audit names what it can actually see; the split keeps
reviewers from over-trusting the record.

### 9. Cross-doc landing obligations and backlog closure (SUBJ-008)

- **Consume** the `assistant-contract` §6 xref minor bump (0.1.0 → 0.1.1)
  recorded in DS-2 §9: it names `sess-docent-chain-closure` as the authoritative
  carrier of the render→Student invariants at this revision and states that
  DS-3 lands them as binding prompt-contract text **by pointer** (no
  re-litigation, no second bump). The bump is a **separate Documentation Worker
  commit**, not bundled into DS-3 landing (CA-3 D5).
- **Land** the new spec `docs/spec/docent-contract/index.md` (0.1.0) with its
  changelog and manifest entry via the **Documentation Worker**, gated on
  operator `approve`.
- **Close BLG-sess-ret-1 and BLG-sess-doc-1** at landing: the extraction tool
  updates both backlog notes to `resolved` with the absorption closure point.
- **WIP:** mark the DS-3 items done; record the landing and xref obligations.

### 10. Boundary litmus, calibration boundary, DS-3 consumption (SUBJ-001/008)

- **No new component** anywhere: no stored state, queue, API, storage,
  alerting, renderer contract, or runtime gate. The boundary litmus is
  satisfied; leftover needs are declared residuals.
- **Calibration-owned:** N (≥ 2, initial 3), spacing, familiarity threshold,
  refresh shape, and any formative item-count are named as invariants, never
  re-valued.
- **DS-3 consumption:** the spec binds these chapters as prompt-contract text
  and may elaborate HOW-execution detail up to the granularity boundary, but
  must not introduce calibration magnitudes, retry bounds, or lexicon text
  beyond the approved set.

## Subjects with outcomes
- SUBJ-001 agreed · SUBJ-002 agreed · SUBJ-003 agreed · SUBJ-004 agreed ·
  SUBJ-005 agreed · SUBJ-006 agreed · SUBJ-007 agreed · SUBJ-008 agreed

## Reservations
- R-1 (R&S): the residual-framing lexicon and the interaction-pattern
  side-channel remain promise-bound with **no forensic guardrail**; honesty is
  the mitigation — recorded §6/§7/§8.
- R-2 (HCD): single-interruption perception is a design target validated at
  pilot, not an a priori invariant; opacity carries a trust cost — recorded
  §7.
- R-3 (LS): the structural non-triviality criterion bounds authorship
  integrity, not cognitive depth; genuinely shallow-but-diverse items remain
  promise-bound (`docent-explain` §4 limit) — recorded §3/§8.
- R-4 (Architect): the lexicon landing gate is a deliberate conditional — the
  spec is not self-contained until the operator approves the exact phrase set
  — recorded §6/§9.

## Open questions
- OQ-DS3-1 (pilot telemetry, non-gating): efficacy of the approved lexicon
  phrases; detectability of the interaction-pattern side channel; whether
  perception-of-uniformity holds at scale.
- OQ-DS3-2 (calibration): N, spacing, familiarity threshold, refresh shape and
  any formative item-count stay calibration-owned (`technician-retention-
  dynamics` §7).
- OQ-DS3-3 (implementation): the verifier-schema **carrier** stays the
  Technician-side record model; the Docent contract declares application, not
  storage schema.

## Action items
- [ ] WIP: mark DS-3 items 1–2 done; this consensus becomes the landing basis
      for `docent-contract`. — `scope: task`
- [ ] Land `docent-contract` 0.1.0 (spec + changelog + manifest) via the
      Documentation Worker with operator `approve`; close BLG-sess-ret-1 and
      BLG-sess-doc-1 at landing. — `scope: doc`
- [ ] Execute the `assistant-contract` §6 xref minor bump (0.1.0 → 0.1.1) as a
      **separate** Documentation Worker commit naming `sess-docent-chain-
      closure`. — `scope: doc`
- [ ] On landing, run the extraction tool to update the two backlog notes to
      `resolved`. — `scope: task`

## Project-Wide Findings
- None raised this session (no new BLG marks at capture). Adjacent note:
  `BLG-sess-tec-2` (formal criterion) unchanged; the recognition/recall
  formalization here does not extend its scope.

## Backlog line
- BLG-sess-ret-1 · open (closure point: `docent-contract` landing) ·
  BLG-sess-doc-1 · open (same closure point) · BLG-sess-tec-2 · open
  (adjacent, unchanged).

## Downgraded criticals (transparency)
- HCD critical (D3 dual-channel interaction-pattern side channel) → resolved
  by the single parallel-template family plus a promise-bound side-channel
  residual and a perception-of-uniformity pilot residual — substantive
  convergence, not a justification failure.
- Architect critical (lexicon landing block) → resolved as a deliberate
  operator-approval gate (CA-3 D1) with per-phrase opacity rationale and HCD
  validation — substantive convergence.
- No invalid-justification downgrade applied this session.
