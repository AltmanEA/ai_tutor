# Weak-Spot Typology
id: weak-spot-typology
Version: 0.1.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/weak-spot-typology.changes.md

Closed typed-annotation typology for the Assistant logic-review stage of the
mode-B three-stage verification flow (docs/spec/material-authoring-modes/index.md
section 2.1): three categories, each with a criterion predicate and a closed
one-level sub-item enumeration, plus the count-stability rules, the normative
coverage rule, and the escalation boundary. Decided by consensus
`sess-assistant-weak-spot-typology` (2026-12-08). The document defines
**content primitives only**: Professor-facing label wording, attack-scenario
enumeration and defense invariants, the red-team corpus, approval-surface
rendering depth, and the Assistant self-hallucination reliability dimension
are reserved to the Assistant skill contract (planned, `project-concept`
section 3 role table). Magnitudes are operational configuration where marked
(shape normative, value operational — the mode-A correction-round-bound
pattern).

## 1. Scope

- In scope: the category set, criterion predicates, closed sub-item
  enumerations, depth ceiling, journal counting granularity, per-category
  direction-phrases, the coverage rule mapping stage-2 observables to
  categories or declared residual risks, and the boundary against the
  section 5 escalation classes.
- Out of scope: Professor-facing label wording and surface rendering
  (Assistant skill contract); attack-scenario enumeration (Assistant skill
  contract, threat-model chapter); stage-1 deterministic validation errors
  (docs/spec/material-format/index.md section 6); annotation persistence and
  journal mechanics (docs/spec/material-authoring-contract/index.md
  section 4); example appropriateness (a Professor approval dimension,
  docs/spec/material-authoring/index.md section 2).

## 2. Schema rules

1. **Closed enumerations.** Each category carries a finite, named sub-item
   list fixed by this document. Adding, renaming, or removing a sub-item is
   a **category revision** with journal consequences: counts recorded under
   a prior enumeration are not comparable across the revision.
2. **Depth ceiling: one level** (category → sub-items, no deeper). A second
   level is permitted only by a future revision justified by independent
   consumer differentiation; no such case exists.
3. **Counting.** The correction-round journal
   (docs/spec/material-authoring-contract/index.md section 4) records
   **category-level totals only** (`contradiction: 7`), never sub-item
   counts and never text; consumer blindness stays unchanged. Sub-items are
   a surface-visibility layer: the mode-B approval surface
   (docs/spec/material-authoring-modes/index.md section 2.5) may render the
   sub-item breakdown for the Professor.
4. **Flag effect.** A fired flag writes a journal category count and makes
   the annotation visible on the approval surface; the Professor decides.
   No typology-level blocking or auto-escalation exists, and the section 5
   escalation inventory stays unchanged.
5. **Direction-phrase.** Every category carries one service-level
   direction-phrase naming the kind of correction — working text for the
   Assistant and the journal, not a Professor-facing label; the Assistant
   skill contract may reword presentation, not content.

## 3. Categories

### 3.1 `prerequisite-gap`

**Predicate.** Fires on `requires`-topology **sufficiency**, never on name
reachability: stage-1 catches link targets that resolve nowhere and
self-links (docs/spec/material-format/index.md section 6) — disjoint
observables. Stage 2 examines the batch's course-state-aware transitive
view: traverse `requires` backward from the atom under review, collect
transitively implied dependencies, and compare against explicit upstream
`requires` declarations and definition positions in reading order.

**Sub-items** (closed; each names a distinct Professor correction action):

- `missing_requires_link` — a transitively implied dependency exists in the
  course state but no explicit `requires` edge names it within bridge
  depth; correction: add the edge.
- `insufficient_bridge_depth` — all implied targets exist but the bridging
  chain of definitions exceeds working-memory tolerance; correction: insert
  bridging atoms. Qualitative predicate; the hop threshold is **operational
  configuration** (normative shape, operational value).
- `late_leaf_dependency` — a `requires` target's definition atom sits
  downstream of the dependent atom with no sense-establishing bridge
  upstream; correction: re-target the reference or move the definition
  upstream.

**Scoping rule.** Example and assignment atoms implicitly require their
marker term (docs/spec/material-format/index.md section 2); that intrinsic
link never fires the predicate (self-referential triviality). The checkable
scope is definition atoms' explicit `requires` plus cross-atom implicit
requires from examples and assignments to upstream segments.

**Direction-phrase:** "name the missing requires link or provide the
preceding bridge atom".

### 3.2 `contradiction`

**Predicate.** Two claims assert incompatible predicates about the same
term (or terms mutually dependent via `requires`) within the batch's scope
(source material, source vs committed course state), so a reader meets
genuinely conflicting information. Cross-atom only: pure self-links are
stage-1 semantic errors (docs/spec/material-format/index.md section 6),
disjoint. The flag is observability, not a correctness gate;
docs/spec/material-authoring-modes/index.md section 2.7 stays authoritative
— contradictions within the source escalate to the Professor and the
Assistant never silently smooths them.

**Sub-items** (closed):

- `semantic` — incompatible predicates on the same term (definitional
  clash).
- `referential` — atoms referencing the same entity assign mutually
  incompatible properties.
- `scope` — a universal claim against a narrowly-conditioned sibling claim
  with no stated boundary; absorbs temporal and contextual conflicts (no
  fourth class exists).

**Exclusion.** Inter-source paraphrase variance (the same concept worded
differently across derived materials) is not contradiction: it maps to the
declared pedagogical-misfit residual
(docs/spec/material-authoring-modes/index.md section 2.6, coverage rule
note i). Over-typing paraphrase would flood the approval surface.

**Direction-phrase:** "identify the incompatible claim pair; reconcile by
Professor judgment (never silent smoothing)".

### 3.3 `adversarial-phrasing`

**Predicate (surface-form only).** Fires on syntactic or structural markers
of framing- or injection-shaped language in foreign-derived text. The
typology explicitly excludes intent evaluation and any attack-scenario
enumeration: those belong to the Assistant skill contract's threat-model
chapter.

**Sub-items** (closed; observable-form classifiers, not threat names):

- `framing-pattern` — imperative or meta-instruction syntax embedded in
  declarative pedagogical prose (instruction-shaped language in a
  definition or example context).
- `foreign-injection` — lexical references to entities or provenance
  external to the course namespace without corresponding `requires`
  anchors, accompanied by address-to-reader or instruction framing.

**Scope.** Per docs/spec/material-authoring-modes/index.md section 2.6 the
category covers foreign-derived text. Phrasing the Assistant generates
itself is out of category by definition; it is routed to the Assistant
skill contract as an informational reliability dimension.

**Direction-phrase:** "isolate the instruction-shaped span; judge the
source fragment's fitness before carry-in".

## 4. Coverage rule (normative)

Every stage-2-checkable observable maps to exactly one category sub-item or
to a declared residual risk of docs/spec/material-authoring-modes/index.md
section 2.6; an unmapped observable is a typology defect.

| Observable | Disposition |
|---|---|
| Link target resolving nowhere; self-link; format errors | Stage 1 (docs/spec/material-format/index.md section 6) — out of scope here |
| Missing explicit `requires` edge for an implied dependency | `prerequisite-gap / missing_requires_link` |
| Bridging chain exceeds working-memory tolerance | `prerequisite-gap / insufficient_bridge_depth` |
| Required definition arrives downstream with no bridge | `prerequisite-gap / late_leaf_dependency` |
| Incompatible same-term claims (batch scope) | `contradiction` (sub-item on surface) |
| Inter-source paraphrase variance | Section 2.6 residual: pedagogical misfit (note i) |
| Structurally clean carry-in latent mismatch (modes section 2.4) | Section 2.6 residual: provenance and misfit (note ii) |
| Cross-batch semantic mismatch; unconstructable bridge | Section 5 escalation classes |
| Instruction-shaped language in foreign text | `adversarial-phrasing` (sub-item on surface) |
| Phrasing evasion; provenance unverifiable post-hoc | Section 2.6 residuals (already declared) |

**Section 2.6 declaration extensions** (informational notes, not new
residuals): (i) inter-source paraphrase variance falls under
pedagogical-misfit; (ii) the section 2.4 carry-in latent mismatch falls
under provenance-authenticity and pedagogical-misfit.

## 5. Escalation boundary

`structural-prerequisite-bridge`
(docs/spec/material-authoring-modes/index.md section 2.7) remains a
**distinct escalation class, not absorbed** into `prerequisite-gap`:
intra-batch topological deficit is typified here; a bridge that cannot be
constructed without inventing content (cross-batch or cross-source)
requires operator or Professor arbitration — distinct observables, the
escalation inventory stays unchanged.

## Cross-References

- docs/spec/material-authoring-modes/index.md sections 2.1, 2.5, 2.6, 2.7 —
  the stage-2 flow this typology fills, the approval surface, the residual
  declarations, and the escalation inventory.
- docs/spec/material-authoring-contract/index.md section 4 — the journal
  counting and consumer-blindness rules this typology binds to.
- docs/spec/material-format/index.md sections 2 and 6 — implicit marker
  requires and the stage-1 error set disjoint from these predicates.
- docs/spec/material-authoring/index.md sections 1–2 — delegation and the
  Professor approval dimensions assumed here.
- consensus `sess-assistant-weak-spot-typology` (2026-12-08) — the decision
  this document lands.
