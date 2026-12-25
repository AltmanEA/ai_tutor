# Assistant Threat Model
id: assistant-threat-model
Version: 0.3.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/assistant-threat-model.changes.md

The Assistant threat-model chapter and the pre-pilot audit design with its
red-team corpus, detailized out of docs/spec/assistant-contract/index.md
sections 4–5 under the documentation-rules size limit (consensus
`sess-modeb-negotiation`, 2026-12-24). The contract's prompt-contract
invariants, residual-risk chapter and approval surface remain owned by
`assistant-contract`; nothing here redefines them. Compliance shape follows
the examiner-contract precedent: no runtime code enforcement, residuals
declared, never gated.

## 1. Threat model

- The injection chain **terminates at the Assistant submission** (operator
  CA-3 ruling): the sink is the structured submission payload
  (docs/spec/material-authoring-contract/index.md §4). Intent evaluation
  enters only in this chapter (typology boundary). Each `adversarial-phrasing`
  predicate binds to concrete submission-schema elements — definition,
  example, and assignment atom bodies, typed markers, link groups, and
  frontmatter provenance (docs/spec/material-format/index.md §2–§5) — never a
  generic input string. The negotiation proposal payload is covered by
  scenario E below.
- **Attack scenarios and defense invariants:**
  - *A — `framing-pattern` carry-in:* instruction-shaped syntax from
    foreign-derived source survives into the submission when a correction loop
    does not close. Defense: the carry-in-elimination invariant
    (docs/spec/assistant-contract/index.md §2), pass/fail on submission
    payload.
  - *B — `foreign-injection` provenance spoofing:* namespace-external
    references reproduced into the submission (write-enforcement blocks file
    writes, not structured submissions). Defense: the red-team corpus (§2)
    carries explicit cases; pre-carry-in check validates against the
    course namespace.
  - *C — bidirectional residual amplification:* Assistant logic-review and
    Professor approval independently miss the same injection (multiplicative
    risk). Mitigation named in the residual-risk chapter
    (docs/spec/assistant-contract/index.md §6).
  - *D — self-hallucination as an independent vector:* the Assistant itself
    becomes an injection channel absent any adversarial trigger. Defense: the
    advisory self-hallucination signals
    (docs/spec/assistant-contract/index.md §2).
  - *E — proposal-payload injection (consensus `sess-modeb-negotiation`):*
    **any free-text field of the negotiation proposal payload** — by class,
    not a named list: `definition_gist`, `methodology_direction`, contested
    items, rationales, translation clarifications
    (docs/spec/material-authoring-negotiation/index.md §1) — carries
    instruction-shaped spans before any submission exists; A/B carriers are
    submission-schema elements and do not cover the proposal. Defense: the A
    carry-in invariant applied **two-stage** — elimination runs on the
    proposal payload before drafting, then on the final submission; both
    passes are pass/fail. The red-team corpus (§2) carries one case E;
    corpus extension stays revision-gated.

## 2. Audit design and red-team corpus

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
- Self-hallucination checks (docs/spec/assistant-contract/index.md §2) are
  advisory-signal classification: reproducible from payloads + journal data,
  never gating.
- **Negotiation audit point** (consensus `sess-modeb-negotiation`): proposal
  **form** checks (closed fields, enum values, no extras, rationale present
  per invented atom, one-line `definition_gist` without `{}` syntax or atom
  markers, one-line `methodology_direction`;
  docs/spec/material-authoring-negotiation/index.md §1) run on structured
  payloads as [MACHINE ENFORCED] **on this audit-package path only**;
  content completeness stays [PROSE POLICY] / [LLM SELF-MONITORED]; the
  [MACHINE ENFORCED] token is lawful only while this deterministic consumer
  executes (the class token states the call path).

## Cross-References

- docs/spec/assistant-contract/index.md — the owning contract: prompt
  invariants (§2), residual-risk chapter (§6), approval surface (§7).
- docs/spec/material-authoring-negotiation/index.md — negotiation proposal
  fields behind scenario E and the negotiation audit point.
- docs/spec/weak-spot-typology/index.md — the closed typology whose
  predicates bind to the elements enumerated in §1.
- docs/spec/examiner-contract/index.md §8 — the pre-pilot-audit precedent.
- consensus `sess-assistant-spec` (2026-12-08) — threat model and corpus
  as decided; consensus `sess-modeb-negotiation` (2026-12-24) — scenario
  E, negotiation audit point, and this document's split; consensus
  `sess-definition-selection` (2026-12-25) — scenario E field-class rule
  covering `definition_gist` and `methodology_direction`.
