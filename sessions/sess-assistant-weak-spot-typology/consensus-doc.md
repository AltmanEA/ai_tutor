# Consensus Document — sess-assistant-weak-spot-typology

Date: 2026-12-08 · Engine: v2.0.0@fallback · Roster: Architect, Reliability
& Security Specialist, Human-Centric Designer, Learning Scientist/Pedagogy
Advisor · Rounds: 1 (no blocks; HCD conditional-agree satisfied by this
document) · Brief v2 (CA-3 D1–D5 merged) · **Outcome: Resolved**

Binding frame honored: this document defines **categories + criterion
predicates + sub-item schemas only**. Professor-facing label wording and
defense invariants remain reserved to the Assistant spec (AI-2, readiness
consensus Scope Ruling); landing form is decided at the propose step.

## Decision

A closed typed-annotation typology for the mode-B stage-2 logic-review
(`material-authoring-modes` §2.1) is adopted: three categories, each with a
criterion predicate, a closed one-level sub-item enumeration, and a
count-stability rule; a normative coverage rule (D4) maps every stage-2
observable to exactly one category or a declared §2.6 residual risk.

## Schema rules (normative, D2)

1. **Closed enumerations.** Each category carries a finite, named sub-item
   list fixed by this typology. Adding, renaming, or removing a sub-item is
   a **category revision** with journal consequences (prior-batch counts are
   not comparable across a revision).
2. **Depth ceiling: one level** (category → sub-items, no deeper). All
   four roles converged on depth 1; two levels permitted only by a future
   revision justified by independent consumer differentiation (none exists).
3. **Counting.** The journal (`material-authoring-contract` §4) records
   **category-level totals only** (`contradiction: 7`), never sub-item
   counts and never text; consumer blindness (§4) unchanged. Sub-items are
   a surface-visibility layer: the approval surface (§2.5 annotation
   section) MAY render the sub-item breakdown for the Professor (Architect
   ruling; RIS/LS concurring — LS's count-only-`semantic` proposal retired
   as moot, §4 never differentiates sub-items).
4. **Flag effect (D3).** A fired flag = journal category count +
   sub-item visibility on the approval surface; the Professor decides. No
   typology-level blocking or auto-escalation; landed §2.7 escalation
   inventory unchanged.
5. **Direction-phrase (D5a).** Every category predicate carries one
   service-level direction-phrase naming the kind of correction — working
   text for the Assistant/journal, not a Professor-facing label; AI-2 owns
   surface rendering (may reword presentation, not content).

## Categories (SUBJ-001, SUBJ-002)

### 1. `prerequisite-gap`
**Predicate.** Fires on `requires`-topology **sufficiency**, never on name
reachability (stage-1 `material-format` §6 catches targets that resolve
nowhere and self-links; disjoint observables — Architect [critical]
resolved by the existence-vs-proximity boundary). Stage 2 examines the
batch's course-state-aware transitive view: traverse `requires` backward
from the atom under review, collect transitively implied dependencies, and
compare against explicit upstream `requires` declarations and definition
positions in reading order.
**Sub-items (closed, each = a distinct Professor correction action):**
- `missing_requires_link` — a transitively implied dependency exists in the
  course state but no explicit `requires` edge names it within bridge
  depth; correction: add the edge.
- `insufficient_bridge_depth` — all implied targets exist but the bridging
  chain of definitions exceeds working-memory tolerance; correction:
  insert bridging atoms. Qualitative predicate; the hop threshold N is
  **operational configuration** (normative shape, operational value —
  mode-A correction-round-bound pattern; LS recommends N≈3 from
  `knowledge-model` §1 working-memory framing).
- `late_leaf_dependency` — a `requires` target's definition atom sits
  downstream of the dependent atom with no sense-establishing bridge
  upstream; correction: re-target the reference or move the definition
  upstream.
**Scoping rule (LS).** Example/assignment atoms implicitly require their
marker term (`material-format` §2); that intrinsic link never fires the
predicate (self-referential triviality). Scope: definition atoms' explicit
`requires` plus cross-atom implicit requires from examples/assignments to
upstream segments.
**Direction-phrase:** «name the missing requires link or provide the
preceding bridge atom».

### 2. `contradiction`
**Predicate.** Two claims assert incompatible predicates about the same
term (or terms mutually dependent via `requires`) within the batch's scope
(source material, source-vs-course state), so a reader meets genuinely
conflicting information. Cross-atom only — pure self-links are stage-1
§6 semantic errors (disjoint). §2.7 stays authoritative: contradictions
within the source escalate to the Professor; the Assistant never silently
smooths. The flag is observability, not a correctness gate (D3).
**Sub-items (closed, per D5b):**
- `semantic` — incompatible predicates on the same term (definitional
  clash; e.g. both injective and surjective asserted).
- `referential` — atoms referencing the same entity assign mutually
  incompatible properties.
- `scope` — a universal claim vs a narrowly-conditioned sibling claim with
  no stated boundary; **absorbs temporal/contextual conflicts** (LS
  ruling; Architect OQ2 closed — no fourth class).
**Exclusion.** Inter-source paraphrase variance (same concept, different
wording across derived materials) is NOT contradiction; it maps to the
§2.6 pedagogical-misfit residual (declared below). Over-typing paraphrase
would flood the surface (annotation fatigue failure mode).
**Direction-phrase:** «identify the incompatible claim pair; reconcile by
Professor judgment (never silent smoothing)».

### 3. `adversarial-phrasing`
**Predicate (surface-form only).** Fires on syntactic/structural markers
of framing/injection-shaped language in foreign-derived text — the
typology explicitly excludes intent evaluation and any attack-scenario
enumeration (AI-2 threat-model chapter owns those; RIS [critical]
boundary held).
**Sub-items (closed; observable-form classifiers, not threat names —
HCD [critical] resolved):**
- `framing-pattern` — imperative or meta-instruction syntax embedded in
  declarative pedagogical prose (instruction-shaped language in
  definition/example context).
- `foreign-injection` — lexical references to entities/provenance external
  to the course namespace without corresponding `requires` anchors,
  accompanied by address-to-reader or instruction framing.
**Scope.** Per §2.6 the category covers foreign-derived text. The
Assistant's self-generated phrasing artifacts are **out of category by
definition** — routed to AI-2 as an informational reliability dimension
(RIS OQ1 resolved, downgraded to informational).
**Direction-phrase:** «isolate the instruction-shaped span; judge the
source fragment's fitness before carry-in».

## Coverage rule (normative, D4; SUBJ-004)

Every stage-2-checkable observable maps to exactly one category sub-item or
a declared §2.6 residual; an unmapped observable is a typology defect. The
agreed mapping:

| Observable | Disposition |
|---|---|
| Link target resolving nowhere; self-link; format errors | Stage 1 (§6) — out of typology scope |
| Missing explicit requires edge for implied dependency | `prerequisite-gap / missing_requires_link` |
| Bridging chain exceeds working-memory tolerance | `prerequisite-gap / insufficient_bridge_depth` |
| Required definition arrives downstream, no bridge | `prerequisite-gap / late_leaf_dependency` |
| Incompatible same-term claims (batch scope) | `contradiction` (sub-type on surface) |
| Inter-source paraphrase variance | §2.6 residual: pedagogical misfit (extended note) |
| Carry-in structurally-clean latent mismatch (§2.4) | §2.6 residual: provenance + misfit (extended note; no predicate extension until a repeatable observable emerges — Architect/RIS convergence) |
| Cross-batch semantic mismatch; unconstructable bridge | §2.7 escalation inventory (below) |
| Instruction-shaped language in foreign text | `adversarial-phrasing` (sub-type on surface) |
| Phrasing evasion; provenance unverifiable post-hoc | §2.6 residuals (already declared) |

**§2.6 declaration extensions (informational notes, not new residuals):**
(i) inter-source paraphrase variance falls under pedagogical-misfit;
(ii) §2.4 carry-in latent mismatch falls under
provenance-authenticity/pedagogical-misfit.

## Escalation boundary (SUBJ-003; Architect ruling)

§2.7 `structural-prerequisite-bridge` remains a **distinct escalation
class, not absorbed** into `prerequisite-gap`: intra-batch topological
deficit is typified; a bridge that cannot be constructed without inventing
content (cross-batch/cross-source) requires operator/Professor arbitration
— distinct observables, §2.7 unchanged.

## Ownership reaffirmation (SUBJ-005)

This typology fixes content primitives only. Reserved to the Assistant
spec (AI-2): Professor-facing label wording (≤ ~20 words, self-describing,
may reword presentation of the direction-phrases), attack-scenario
enumeration and defense invariants (citing category/sub-item names
verbatim), red-team corpus (aligned to `adversarial-phrasing` sub-items),
rendering depth on the surface, and the self-hallucination reliability
dimension. HCD dependency-gap finding closed: category + sub-item +
direction-phrase suffice for the Professor's §2.5 act of will without
AI-2 prose.

## Residual/informational notes

1. `insufficient_bridge_depth` fires on a qualitative predicate; N is
   operational config — audit cannot deterministically re-derive firings
   across different N values (same accepted pattern as mode-A bounds).
2. `adversarial-phrasing` evasion remains a §2.6 declared residual
   (self-referential by design; watching is a stage duty, not a detector).
3. Indirect injection chain (Assistant→Docent→Student) stays AI-2's
   residual-risk chapter duty (readiness finding; not stage-2-checkable).

## Action Items

- **AI-4** (`scope: task`): Land the typology as normative spec text —
  landing form (extension of `material-authoring-modes` §2.1 vs new annex)
  decided at the Documentation Worker propose step with operator approval;
  content = this document's Schema rules, Categories, Coverage rule,
  Escalation boundary; §2.6 gets notes (i)–(ii) as declaration extensions.
- **AI-5** (`scope: task`): Update AI-2 (`sess-assistant-spec`) brief
  inputs: cite this typology verbatim as primitives; pick up the reserved
  items above (labels, threat chapter with `adversarial-phrasing`-aligned
  corpus, rendering, self-hallucination dimension).
- **AI-6** (`scope: task`): WIP — mark AI-1 done; AI-2 stays gated until
  AI-4 lands.

## Post-Council Clarifications

None qualified — HCD's condition (adversarial-phrasing enumeration + depth
ceiling) is satisfied inside this document; no material question survived
Round 1.

## Project-Wide Findings

— No cross-session findings.

## Transparency

- LS's count-only-`semantic` recommendation withdrawn in Round 1 after
  §4 re-reading (contract differentiates categories only) — convergence,
  not downgrade-for-justification.
- RIS OQ1 (self-hallucination) reclassified critical→informational by
  §2.6 scope argument — documented adjustment.
- Architect OQ1 (direct missing links) resolved by LS's stage-2-clean
  predicate; Architect [critical]×2 resolved by the stage-1/2 boundaries
  adopted above.
