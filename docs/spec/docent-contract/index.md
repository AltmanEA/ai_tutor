# Docent Contract
id: docent-contract
Version: 0.1.1
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/docent-contract.changes.md

Contract-level specification of the Docent prompt contract. Decided by
consensus `sess-docent-spec` (2026-12-08); it composes `docent-explain`
§2–§7, `docent-control-pedagogy` §1–§10 and `docent-render-closure`
§1–§10 by pointer — never restated; the
explanation skill stays owned by `docent-explain`. Chapters: composition
rule; formative-check authoring; repetition-selection leakage; residual-
framing phrase set; abort/recovery surface; auditability split and pre-pilot
audit package. Compliance shape follows the examiner/assistant precedent:
prompt contract plus pre-pilot audit, no runtime code enforcement (operator
ruling; residuals declared, never gated). Magnitudes stay calibration-owned.

## 1. Scope

- In scope: the prompt-contract composition rule; formative-check authoring;
  repetition-selection leakage disposition; residual-framing phrase set; the
  Student-visible abort/recovery surface; the auditable-vs-promise split and
  pre-pilot audit package; landing obligations.
- Out of scope: the explanation-step procedure (`docent-explain` §2–§7); the
  control-skill pedagogy (`docent-control-pedagogy` §1–§10); the render pipeline
  internals (`docent-render-closure` §1–§10);
  storage schemas (the Technician contracts, `learning-process` §4); prompt
  texts and script wording beyond the mandated phrase set; numeric
  magnitudes, retry bounds and per-step-type enumeration; the exam side
  (`exam`, `examiner-contract`); external Professor workflows (provenance
  annotations only).

## 2. Composition and pointer discipline

Assembled, not re-derived, from these owners:

| Owner | Cited clauses |
| --- | --- |
| `docent-explain` §2–§7 | explanation procedure, brief review, farming bound, consolidation frame, error annotation, audit split |
| `learning-process` §1–§4 | mastery picture, substitution, Docent modes, stored evidence |
| `docent-control-pedagogy` §1–§10 | branch inheritance, step-type priorities, material ordering, guided-practice switch and exit, failure scope, recognition vs recall, decay-laundering invariant |
| `docent-render-closure` §1–§10 | render pipeline, `version_token` map, closed auditable subset, D5 opacity residual |
| `assistant-contract` §6 | threat-model deferral to the render→Student chain segment (consumed xref; separate commit) |
| `technician-read-path`, `technician-write-gates`, `technician-retention-dynamics` | token validation, write gates, calibration-owned values |
| `knowledge-model` | atom identities and `requires` closure |
| `material-authoring`, `material-authoring-contract`, `material-authoring-modes` | provenance facts |

**Pointer rule:** cite by stable pointer; no verbatim restatement; no second
source of truth; a cited norm changes with its owner and this contract
follows. **Dual-layer split:** every clause is structurally auditable (its
observable named) or a declared, never-gated behavioral promise; no claim
sits in the gap.

## 3. Prompt-contract composition rule

At a step boundary the Docent reads the mastery picture, validates the
`version_token`, applies branch inheritance and selection, loads the matching
skill inside the mode envelope, and forms output through the render pipeline
(§6).

- **Branch inheritance** (`docent-control-pedagogy` §1): in "study next"
  the Docent selects material under the step-type and material-selection
  ordering (failure → practice before re-explanation; depth before breadth →
  shortest `requires`-closure → diversification at the re-offer ceiling →
  coverage completeness); in "repeat unclear" the Student names the object
  and the Docent selects the handling. The invariants apply in both branches.
- **Candidate set:** the Technician computes the familiar-sense set and
  candidate atoms (`learning-process` §1); the Docent makes the pedagogical
  choice among the supplied candidates and does not independently enumerate
  `requires`-closure. The rule binds selection, not candidate generation.
- **No new magnitudes:** N, spacing, the familiarity threshold, the refresh
  shape and any formative item count stay calibration-owned
  (`technician-retention-dynamics` §7); the contract names invariants, never
  values.

## 4. Formative-check authoring

A formative check is a Docent-authored, in-flow instrument for consolidation,
not a summative exam item (`exam` §3 blind-authoring stays summative-only).

- **Atom-anchored answer keys:** every formative item's correct answer is
  verifiable by cross-reference against `knowledge-model` atom identities —
  never free-text derived from model inference.
- **Verifier-schema declaration:** the deterministic verifier format is
  declared, not assumed (`learning-process` §4, `technician-write-gates`);
  the contract binds application, storage stays Technician-side. It
  distinguishes the **eligibility channel** (recognition vs recall) from the
  item/atom type and verifier — not a new stored attribute or outcome
  cardinality; the token space stays `{success, failure}`.
- **Recognition containment** (`docent-control-pedagogy` §6–§7):
  recognition may earn a standard success token but cannot close the
  familiarity gate alone or reset the refresh budget; reset and exit require
  active reproduction (recall).
- **Structural non-triviality:** each item exercises a sense not exercised
  via the same atom since the last verified success on that sense — an
  event-bounded, magnitude-free window.
- **Quality-diversity and magnitude-free success:** successive items on a
  sense traverse distinct atom-dependency paths (auditable from substitution
  records); success is count-once, generation-source bound and diversity
  floor, with no deferred magnitudes.
- **Guided-practice switch is a hard behavioral invariant:** after N
  consecutive retrieval failures on a sense the step type changes to guided
  practice (retrieval-first, no new explanations, positive framing); N stays
  calibration-owned (`docent-control-pedagogy` §2/§4).
- **Pre-pilot audit item (passive):** formative evidence tokens correlate
  with retained knowledge structure, reproducible from evidence alone — a
  passive read of the evidence-token schema joined against the
  `knowledge-model` hierarchy; no new collection or aggregation.

## 5. Repetition-selection leakage

- **Delivery invariants (promise-bound):** interleaving dispersion; neutral
  sense naming; no distinguishable queue signals; no tone shift keyed to
  decay beyond the consolidation frame (`docent-explain` §5).
- **Honest declared residual:** the structural channel is not closed and is
  never gated — a Student may still infer decay from selection patterns.
  This is partial mitigation plus a declared residual, not a closure claim.
- **Pre-pilot audit item (passive):** queue-selection entropy monitoring,
  reading dequeue timestamps from the step audit journal; passive,
  informational, never gating. It cannot distinguish organic topology from
  intentional laundering — that limit is declared.
- **No new K-cap magnitude:** the re-offer ceiling
  (`technician-write-gates` §7) and the diversification obligation already
  bound the channel; a second calibration-owned cap would violate maximum
  simplicity and the boundary litmus.

## 6. Render→Student segment (consumed by pointer)

`docent-render-closure` §1–§10 lands as binding prompt-contract text
by pointer (decided by consensus `sess-docent-chain-closure`; provenance only) — no re-litigation, no second
`assistant-contract` bump.

- **Four-stage pipeline:** build → tone-unification (promise) → final-check
  (structural only) → emit; a failed final-check emits no partial output and
  routes to an ordinary step abort.
- **Closed auditable subset:** (a) `version_token` validated at act;
  (b) post-substitution structural completeness, a substitution record per
  step and a non-zero payload; (c) count-once checksum match; (d) a
  purpose-flagged `brief_review` carries zero evidence.
- **`version_token` map:** `act-validates` (live render, brief review,
  re-explanation, cached derived view; failed validation → a single silent
  fresh re-read → second failure = ordinary step abort) vs
  `acquisition-inherits` (staged replay inherits assembly-time validity);
  the three-vector staging→replay residual is declared.
- **D5 opacity residual** with its tone-unification precondition.
  Source-attribution metadata: per-atom **provenance facts** (authoring role;
  mode-B source material identity and per-link disposition) are a blocking
  metadata set (`material-authoring` §4, `material-authoring-contract` §2/§4,
  `docs/spec/material-authoring-modes/index.md` §2.4); the
  metadata-completeness audit proxy is a passive read of the existing
  payload. Tone-unification quality stays promise-bound.

## 7. Residual-framing phrase set

The Docent may use one of the approved phrases below when a Student presses
on content provenance. A phrase never names the Professor content-approval
gate (the sole barrier) and never implies hidden layers; it carries no
provenance tell and stays in the single Docent voice.

- "This is part of your course material, and I'm here to help you work
  through it."
- "Everything I share comes from what this course covers — let's keep
  building on what you know."
- "I work from this course's material; tell me what feels unclear and we'll
  go through it together."
- "This belongs with the material you're studying here. If something seems
  off, say so and we'll work through it."

The set holds 3–5 phrases (≤ ~20 words each, assistant-label convention);
selection is semantic, never source-keyed; no numeric cadence limit. Council
drafts the set, Human-Centric Design validates each candidate against its
opacity constraints before approval, and landing is gated on operator approval.

## 8. Student-visible surface and abort/recovery

- **D5 opacity, single voice, no provenance tell:** no disclosure of the
  Professor gate, sole barrier or hidden layers; no source-keyed lexical
  selection or register switch.
- **Single parallel-template family:** both abort channels — a
  system-initiated redirect (failure cluster or gate deferral) and
  Student-named-object handling under `docent-control-pedagogy` §1 branch
  inheritance — are expressed through slot substitution only, sharing
  sentence rhythm and a word-count band, with no channel-specific discourse
  markers and no numeric cadence limit.
- **Scope boundary:** the explicit structural distinction binds at the
  switch-entry moment; at exit, ordinary neutral continuation language
  applies (`docent-control-pedagogy` §8). The two obligations govern
  different flow points.
- **Neutral-process rationale only on switches and overrides**
  (`docent-control-pedagogy` §8); no reference to retention level, decay,
  queue position or failure; no "gap", "deficiency" or "error" vocabulary; no
  new Student-facing error-state.
- **Declared residuals:** the interaction-pattern side channel
  (timing-frequency leakage) is promise-bound with no forensic guardrail; the
  single-interruption perception is a pilot-validated design target, not an a
  priori empirical invariant.

## 9. Auditability split and pre-pilot audit package

- **Enforcement:** prompt contract plus pre-pilot audit, no runtime gates
  (`examiner-contract` §8); residuals declared, never gated.
- **Structurally auditable:** the four render checks (§6); substitution-record
  existence; `version_token` validation events; the formative eligibility
  channel and atom-anchored key match; quality-diversity from substitution
  records; purpose-flag zero-evidence exclusion.
- **Promise-bound (no forensic trace):** tone-unification quality;
  re-expression non-occurrence; register channel; consolidation framing;
  neutral-phrasing discipline; interaction-pattern side-channel avoidance;
  single-interruption perception; cognitive depth of formative items. These
  are also the declared residuals, joined by the staging→replay window
  (three vectors), D5 opacity and trust calibration, repetition interleaving
  dispersion, and the recognition/recall cognitive-depth limit.
- **Pre-pilot audit package** enumerates only concrete passive reads over
  named fields plus declared residuals — no fabricated pass/fail predicates.
  Named reads: (i) step-audit-journal timestamps (queue-selection entropy);
  (ii) the evidence-token schema `{step_id, sense_id, item_id, outcome,
  feedback_delivered}` joined against the `knowledge-model` hierarchy
  (formative correlation). No new collection, aggregation or alerting exists.
- **Progressive disclosure** (`assistant-contract` §7): category counters by
  default, sub-items behind an explicit drilldown toggle.

## 10. Boundary litmus and calibration boundary

- **No new component:** no new stored state, queue, API, storage, alerting,
  renderer contract or runtime gate. Leftover needs land as declared
  residuals.
- **Calibration-owned:** N, spacing, the familiarity threshold, the refresh
  shape and any formative item count — including their initial values — are
  named as invariants, never re-valued (`technician-retention-dynamics` §7).
- **Landing obligations:** this spec lands through the Documentation Worker;
  the `assistant-contract` §6 xref minor bump is a separate commit naming
  `sess-docent-chain-closure` (carrier now `docent-render-closure`); BLG-sess-ret-1 and BLG-sess-doc-1 close here.
