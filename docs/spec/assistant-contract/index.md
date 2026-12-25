# Assistant Contract
id: assistant-contract
Version: 0.6.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/assistant-contract.changes.md

Contract-level specification of the Assistant skill / prompt contract:
draft-craft invariant/residual split, Professor↔Assistant protocol, threat
model + red-team corpus, residual-risk chapter, approval surface. Shape:
examiner-contract precedent — prompt contract of behavioral invariants plus
pre-pilot audit package, no runtime code enforcement (residuals declared,
never gated). Decided by consensus `sess-assistant-spec` (2026-12-08);
weak-spot typology (docs/spec/weak-spot-typology/index.md) cited verbatim,
categories not reopened; magnitudes are operational configuration.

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
  behavioral invariants (not runtime code enforcement — examiner precedent).
  Every requirement names its observable or lands as a declared residual
  (boundary litmus). The split table:
  - **Gated invariants** (structural; auditable from correction-round journal
    counts + structured submission payloads):
    - *Segment coherence* (composite) — (a) zero `contradiction` firings
      (`semantic`, `referential`, `scope`) per batch segment; (b) every
      `requires` edge points to a defined atom or explicitly declares
      `missing_requires_link` with justification payload; (c) **carry-in
      elimination** — every `adversarial-phrasing / framing-pattern` firing
      accompanies documented removal of the instruction-shaped span from the
      final submission payload (flagging without clearing is a fail).
    - *Ordering heuristic* over `requires` topology — an atom referencing term
      T defines T earlier in reading order or carries a valid `requires` link
      to T's defining atom; violations fire `prerequisite-gap /
      missing_requires_link`.
  - **Declared residuals** (never gated): *example appropriateness* (Professor-
    approval dimension, docs/spec/material-authoring/index.md §2);
    *narrative-level coherence* (pacing, emphasis, reader engagement);
    *definition selection* — among candidate formulations of one main sense,
    the Assistant states the concept's **main sense/role/essence** at the
    current reading point before implementation mechanics, using terms defined
    earlier in reading order or ordinary words whose everyday sense matches
    the term's sense (docs/spec/knowledge-model/index.md §1), and naming a
    later term only via an honest `requires` edge. Mechanics belong to
    `refines`/`extends`/examples after their own prerequisites; the definition
    covers everything the course later calls by this term. Follow the
    Professor's methodology direction (simple-to-complex / general-to-specific
    / mixed; optional transient `methodology_direction` header in the Mode B
    proposal), else «essence/role before implementation». Select alone when
    one candidate meets essence, prior-term and methodology conditions; a
    genuine sense/prerequisite/reading-order tie goes to terminology-
    negotiation contested items (≤2 candidates, one line each + «what the
    student must already know»), never wording nuance. Mode A uses this rule +
    existing mid-batch clarification. Quality is **[PROSE POLICY]** + **[LLM SELF-MONITORED]**
    under Professor terminology accuracy; no machine gate or new typology
    category. Mode B `definition_gist`
    (docs/spec/material-authoring-negotiation/index.md §1) makes the chosen
    framing explicit; the Reviewer checks body↔gist alignment as a process
    duty. The dual-layer split keeps Professor workload proportionality.
  - **Advisory signals** (reproducible, never gating, human decision final):
    the composite *self-hallucination* check — phantom-reference lookup
    (one-pass deterministic match of referenced terms against committed
    course-state term index) plus correction-round counter-delta drift
    (rising round count without new structural payload content signals
    non-converging phrasing); invented-terminology cross-check is lower
    priority (audit cost scales with topic breadth).
- **Reviewer mode and invented atoms (consensus `sess-modeb-negotiation`).**
  A **second prompt contract — the Reviewer — same actor, no new glossary
  agent** (docs/spec/material-authoring-modes/index.md §2.1) owns plan-
  fidelity verification (identifier/edge set-comparison of committed batch
  against approved proposal, verdict PASS/DIFF — structure only; semantic
  drift is a declared residual, modes document section 2.6), invented-atom
  pre-review before Professor display, and the stage-2 logic-review duty
  (author ≠ reviewer). An **invented atom is an approval object** with a
  closed three-slot rationale (observable-student ability goal;
  absent-from-source reason; graph effect `invented-isolated |
  invented-requires`), rendered in a third visual class distinct from
  advisory self-hallucination encoding (§7); label: "Proposed by the
  Assistant, not taken from the source — check the learning objective".
  Reviewer markers are **process attribution** ("checked by the Reviewer,
  not the drafter") with verdicts `complete/incomplete`; "approved" and
  quality adjectives are prohibited. Pre-review is a process requirement
  [LLM SELF-MONITORED], not an external barrier (§6).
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

Owned by docs/spec/assistant-threat-model/index.md (size-limit split,
`sess-modeb-negotiation`): scenarios A–E with defense invariants, pre-pilot
audit package and negotiation form-check. This contract keeps §2/§6.

## 6. Residual-risk chapter

- **Three-tier post-submission chain:** the submission is audit-covered; the
  Docent render→Student segment is guarded solely by the **Professor
  content-approval gate** (the declared sole barrier), carried
  authoritatively by `docent-render-closure` and landed as binding
  prompt-contract text in `docent-contract` (provenance only, no
  re-litigation); off-platform use is a known out-of-band path.
- Bidirectional residual amplification (scenario C;
  docs/spec/material-authoring-modes/index.md §2.6) carries its two-stage
  structure; self-hallucination advisory and phrasing-evasion residuals are
  declared non-gating. Reviewer transfer (§2) does not downgrade scenario C
  (process distance, not independence); scenario D pre-review is [LLM
  SELF-MONITORED], never an external barrier.

## 7. Approval surface contract

- **Delegatable classes.** Operational predicate: delegatable iff computable
  by a deterministic `f(input) → {accept, reject}` over a finite output
  domain. Technician-side: format validation, name uniqueness, link
  resolution, index query — extended by pointer to `technician-contract` §3
  inventory. Assistant-side: draft content, structuring, ordering, term
  naming. **Unclear → escalate** (default non-delegatable).
- **Formal criterion (closes BLG-sess-tec-2).** Atom (candidate) selection
  resolves on a **computation vs choice** axis: deterministic selection from
  stored data is delegatable to the Technician; pedagogical choice among
  candidates stays with the Docent (`technician-contract` §3,
  no-pedagogical-choice). This retires `[provisional]`; escalation default
  unchanged, new classes enter as minor revisions.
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
- Ownership of the per-discipline `insufficient_bridge_depth` threshold during pilot.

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
  pre-draft negotiation, scenario E, negotiation audit point; consensus
  `sess-definition-selection` (2026-12-25) — definition-selection residual
  and Reviewer body↔gist duty.
