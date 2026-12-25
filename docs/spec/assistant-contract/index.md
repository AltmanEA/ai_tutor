# Assistant Contract
id: assistant-contract
Version: 0.5.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/assistant-contract.changes.md

Contract-level specification of the Assistant skill / prompt contract: the
draft-craft invariant/residual split table, the Professor↔Assistant
interaction protocol, the threat-model chapter with its red-team corpus, the
residual-risk chapter with the sole-barrier declaration, and the approval
surface contract (Professor-facing labels, progressive disclosure, bounded
escalation notice). Compliance shape follows the examiner-contract precedent:
a prompt contract of behavioral invariants plus a pre-pilot audit package,
with no runtime code enforcement (operator ruling; residuals declared, never
gated). Decided by consensus `sess-assistant-spec` (2026-12-08). The
weak-spot typology (docs/spec/weak-spot-typology/index.md) is landed and cited
verbatim as primitives; this document does not reopen its categories. Magnitudes
are operational configuration where marked.

## 1. Scope

- In scope: the Assistant draft-craft prompt contract (invariant vs residual
  vs advisory-signal split), the Professor↔Assistant interaction protocol,
  the threat-model chapter (attack-scenario enumeration + defense invariants
  + red-team corpus), the residual-risk chapter, the delegatable-class list
  with the escalation-notice surface, and the Professor-facing label wording
  and rendering depth reserved to this contract by the typology.
- Out of scope: the weak-spot category set (typology, cited verbatim);
  stage-1 deterministic validation (docs/spec/material-format/index.md §6);
  journal mechanics (docs/spec/material-authoring-contract/index.md §4);
  the Docent render→Student chain segment (deferred to the Docent contract);
  any external Professor workflow (provenance annotations only).

## 2. Assistant prompt contract

- The Assistant's authoring behavior is bound by a **prompt contract** of
  behavioral invariants (not runtime code enforcement — examiner precedent,
  operator ruling). Every requirement names its observable or lands as a
  declared residual (boundary litmus). The split table:
  - **Gated invariants** (structural; auditable from correction-round journal
    counts + structured submission payloads):
    - *Segment coherence* (composite) — (a) zero `contradiction` firings
      (`semantic`, `referential`, `scope`) within any batch segment; (b) every
      `requires` edge points to a defined atom or explicitly declares
      `missing_requires_link` with a justification payload; (c) **carry-in
      elimination** — every `adversarial-phrasing / framing-pattern` firing is
      accompanied by documented removal of the instruction-shaped span from the
      final submission payload (flagging without clearing is a fail).
    - *Ordering heuristic* over `requires` topology — an atom referencing term
      T defines T earlier in reading order or carries a valid `requires` link
      to T's defining atom; violations fire `prerequisite-gap /
      missing_requires_link`. Deterministic from payloads; the principal guard
      against the `insufficient_bridge_depth` cascade.
  - **Declared residuals** (never gated): *example appropriateness* (a
    Professor-approval dimension, docs/spec/material-authoring/index.md §2 —
    the prompt contract disclaims guaranteeing it); *narrative-level coherence*
    (pacing, emphasis, reader engagement — Professor judgment). The dual-layer
    split keeps Professor workload proportionality intact.
  - **Advisory signals** (reproducible, never gating, human decision final):
    the composite *self-hallucination* check — phantom-reference lookup
    (one-pass deterministic match of referenced terms against the committed
    course-state term index) plus correction-round counter-delta drift
    (a rising round count without new structural payload content signals
    non-converging phrasing). Invented-terminology cross-check is lower
    priority (audit cost scales with topic breadth).
- **Reviewer mode and invented atoms (consensus `sess-modeb-negotiation`).**
  The Assistant operates a **second prompt contract — the Reviewer — same
  actor, no new glossary agent** (negotiation plan,
  docs/spec/material-authoring-modes/index.md §2.1). The Reviewer owns:
  plan-fidelity verification (identifier/edge set-comparison of the
  committed batch against the approved negotiation proposal, verdict
  PASS/DIFF — structure only; semantic drift is a declared residual,
  modes document section 2.6); invented-atom pre-review before Professor
  display; the
  stage-2 logic-review duty (author ≠ reviewer). An **invented atom is an
  approval object** with a closed three-slot rationale (observable-student
  ability goal; absent-from-source reason; graph effect
  `invented-isolated | invented-requires`), rendered with a third visual
  class distinct from advisory self-hallucination encoding (§7); label:
  "Proposed by the Assistant, not taken from the source — check the
  learning objective". Reviewer markers are **process attribution**
  ("checked by the Reviewer, not the drafter") with verdicts
  `complete/incomplete`; the word "approved" and quality adjectives are
  prohibited. Pre-review is a process requirement [LLM SELF-MONITORED],
  not an external barrier (§6).
- Compliance is verified by the pre-pilot audit
  (docs/spec/assistant-threat-model/index.md §2), not by runtime gates.

## 3. Professor↔Assistant interaction protocol

- **Metadata-not-deltas:** the Professor sees category counters and
  count-deltas, never content diffs (shape note a).
- **Structured mid-batch clarification:** a query-response within the metadata
  frame, not open-ended content consumption (shape note b).
- **Pre-draft negotiation (second request type).** The negotiation proposal /
  approval of docs/spec/material-authoring-modes/index.md §2.1 is a
  query-response in the same metadata frame. Routing is hard: the
  pre-draft channel exists only before the batch's first draft pass;
  after it, questions ride mid-batch clarification only, and a plan
  deviation surfaced from an answer enters drafting again solely as a
  Reviewer-detected delta re-approval round — never as free-text
  renegotiation outside the metadata window.
- **Workload proportionality:** the §2 draft-quality invariants double as
  bounds on Professor correction load (shape note c).
- A counter spike is contextualized by a source-attribution anchor tied to the
  atom/batch reference field (§6); no separate disambiguation channel;
  exceptional queries ride the structured clarification channel.

## 4–5. Threat model, audit design and red-team corpus (relocated)

Sections 4 and 5 are owned by docs/spec/assistant-threat-model/index.md
(split under the documentation-rules size limit, consensus
`sess-modeb-negotiation`): attack scenarios A–E with their defense
invariants, and the pre-pilot audit package (red-team corpus,
sanitization-gate red-team, correction-round depth audit, operational-
config population check, negotiation form-check point). This contract keeps
the invariants they police (§2) and the residual declarations (§6).

## 6. Residual-risk chapter

- **Three-tier post-submission chain:** the submission is audit-covered; the
  Docent render→Student segment is guarded solely by the **Professor
  content-approval gate** (the declared sole barrier). That segment's
  invariants are carried authoritatively by `docent-render-closure` at this
  revision (decided by consensus `sess-docent-chain-closure`; provenance only)
  and are landed as binding prompt-contract text by pointer in
  `docent-contract` — no re-litigation, no
  second bump; off-platform use is a known out-of-band path.
- Bidirectional residual amplification (scenario C; docs/spec/material-authoring-modes/index.md §2.6 declaration) is declared with its
  two-stage structure. The self-hallucination advisory dimension and
  phrasing-evasion residuals are declared with their non-gating status.
  The Reviewer transfer (§2) does not downgrade scenario C: two modes of
  one actor are process distance, not independence. Scenario D is named
  explicitly: the Reviewer's invented-atom pre-review is a process
  requirement [LLM SELF-MONITORED], never an external barrier.

## 7. Approval surface contract

- **Delegatable classes.** Operational predicate: a task is delegatable iff
  computable by a deterministic `f(input) → {accept, reject}` over a finite
  output domain. Technician-side classes: format validation, name uniqueness,
  link resolution, index query — extended at the BLG-sess-tec-2 closure by
  pointer to the `technician-contract` §3 function inventory (every entry is
  deterministic computation by its label). Assistant-side classes: draft
  content, structuring, ordering, term naming. **Unclear → escalate**
  (default non-delegatable).
- **Formal criterion (closes BLG-sess-tec-2).** The borderline case named in
  that backlog entry — atom (candidate) selection — resolves on a
  **computation vs choice** axis: deterministic candidate selection from
  stored data is delegatable to the Technician; the pedagogical choice among
  candidates is non-delegable and stays with the Docent (`technician-contract`
  §3, no-pedagogical-choice). This criterion retires the list's
  `[provisional]` status; the escalation default is unchanged and new classes
  enter only as minor revisions of this contract.
- **Escalation notice (bounded):** a fixed field set — reason-code, a closed
  difficulty-category enum (no time or numeric promises), the atom/batch
  reference, and a direction-phrase-derived correction pointer.
- **Rendering:** the default view shows category-level counters (journal
  semantics); the sub-item breakdown appears only behind an explicit Professor
  drilldown toggle (progressive disclosure — the annotation-fatigue guard).
  Self-hallucination indicators use distinct visual encoding from typed
  annotations.
- **Labels:** three Professor-facing self-describing labels (≤ ~20 words each,
  stating what was detected and the required action), reworded from the
  typology direction-phrases (presentation only). The typology identifiers
  (`prerequisite-gap`, `contradiction`, `adversarial-phrasing`, and their
  sub-items) are preserved verbatim as machine-readable wire values.

## 8. Open questions (drafting-time)

- Pre-carry-in `foreign-injection` check: staged (pre-merge namespace) or
  committed namespace baseline.
- Counter-delta drift signal robustness across crash-and-replay; atom-count
  delta as alternative baseline.
- Red-team corpus extension: revision-gated only or emergency-add path.
- Progressive disclosure: toggle-sufficiency or a hard volume cap.
- Ownership of the per-discipline `insufficient_bridge_depth` threshold during
  pilot.

## Cross-References

- docs/spec/weak-spot-typology/index.md — the closed category/sub-item
  primitives cited verbatim; the reserved surface, threat-model, and
  self-hallucination duties this contract discharges.
- docs/spec/material-authoring-modes/index.md sections 2.1, 2.5–2.7 — the
  stage-2 flow, approval surface, residual declarations, escalation inventory.
- docs/spec/material-authoring-contract/index.md §2, §4 — write enforcement
  and the submission payload / journal the audit reads.
- docs/spec/material-authoring/index.md §1–§2 — delegation and Professor
  approval dimensions.
- docs/spec/examiner-contract/index.md — the prompt-contract + pre-pilot-audit
  enforcement precedent.
- docs/spec/technician-contract/index.md §3 — the function inventory the
  Technician-side delegatable list is extended by pointer to (BLG-sess-tec-2
  closure, 2026-12-09).
- consensus `sess-assistant-spec` (2026-12-08) — the decision this document
  lands; consensus `sess-modeb-negotiation` (2026-12-24) — Reviewer mode,
  pre-draft negotiation, scenario E, negotiation audit point.
