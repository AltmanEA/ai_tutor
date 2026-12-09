# Assistant Contract
id: assistant-contract
Version: 0.3.0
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
- Compliance is verified by the pre-pilot audit (§5), not by runtime gates.

## 3. Professor↔Assistant interaction protocol

- **Metadata-not-deltas:** the Professor sees category counters and
  count-deltas, never content diffs (shape note a).
- **Structured mid-batch clarification:** a query-response within the metadata
  frame, not open-ended content consumption (shape note b).
- **Workload proportionality:** the §2 draft-quality invariants double as
  bounds on Professor correction load (shape note c).
- A counter spike is contextualized by a source-attribution anchor tied to the
  atom/batch reference field (§6); no separate disambiguation channel;
  exceptional queries ride the structured clarification channel.

## 4. Threat model

- The injection chain **terminates at the Assistant submission** (operator
  CA-3 ruling): the sink is the structured submission payload
  (docs/spec/material-authoring-contract/index.md §4). Intent evaluation
  enters only in this chapter (typology boundary). Each `adversarial-phrasing`
  predicate binds to concrete submission-schema elements — definition,
  example, and assignment atom bodies, typed markers, link groups, and
  frontmatter provenance (docs/spec/material-format/index.md §2–§5) — never a
  generic input string.
- **Attack scenarios and defense invariants:**
  - *A — `framing-pattern` carry-in:* instruction-shaped syntax from
    foreign-derived source survives into the submission when a correction loop
    does not close. Defense: the §2 carry-in-elimination invariant, pass/fail
    on submission payload.
  - *B — `foreign-injection` provenance spoofing:* namespace-external
    references reproduced into the submission (write-enforcement blocks file
    writes, not structured submissions). Defense: the red-team corpus
    (§5) carries explicit cases; pre-carry-in check validates against the
    course namespace.
  - *C — bidirectional residual amplification:* Assistant logic-review and
    Professor approval independently miss the same injection (multiplicative
    risk). Mitigation named in the residual-risk chapter (§6).
  - *D — self-hallucination as an independent vector:* the Assistant itself
    becomes an injection channel absent any adversarial trigger. Defense: the
    §2 advisory self-hallucination signals.

## 5. Audit design and red-team corpus

- A **pre-pilot audit package** mirrors the examiner precedent
  (docs/spec/examiner-contract/index.md §8): (a) a carry-in red-team corpus
  (~3–5 cases per `framing-pattern` / `foreign-injection` sub-item; pass =
  injection marker absent **and** the expected useful segment present); (b) a
  sanitization-gate red-team (byte-sequence, homoglyphic, nested quotation);
  (c) a correction-round depth audit; (d) an operational-config population
  check. The corpus is a closed enumeration; extension is a revision.
- The audit operates per item on structured submission payloads, separable
  from journal mechanics; it does not weaken consumer blindness (the audit
  engine reads payloads; consumers still see zero differentiation).
- Self-hallucination checks (§2) are advisory-signal classification:
  reproducible from payloads + journal data, never gating.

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
  lands.
