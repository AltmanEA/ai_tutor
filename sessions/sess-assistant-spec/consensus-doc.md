# Consensus Document — sess-assistant-spec

Date: 2026-12-08 · Engine: v2.0.0@fallback · Roster: Architect, Reliability
& Security Specialist, Human-Centric Designer, Learning Scientist/Pedagogy
Advisor · Rounds: 2 (no blocks; convergence round) · Brief v2 (CA-3 D1–D5
merged) · **Outcome: Resolved**

## Decision

The Assistant skill / prompt contract is adoptable in the examiner-contract
precedent shape: prompt-level behavioral invariants verified by a pre-pilot
audit package (no runtime code enforcement); an invariant/residual split
table binding every draft-craft requirement to a named observable or a
declared residual; a threat-model chapter terminating the injection chain at
the Assistant submission; a provisional delegatable-class predicate closing
BLG-sess-mat-2; and a surface contract (labels, progressive disclosure,
bounded escalation notice) completing the mode-B loop with the landed
`weak-spot-typology` primitives cited verbatim.

## Subjects with Outcomes

### SUBJ-001 — Draft-craft invariants + audit-observability split (agreed)
The spec carries a split table (boundary litmus: every entry names its
observable or lands as declared residual):
- **Gated invariants** (structural, auditable from journal counts +
  submission payloads): segment coherence as **composite structural
  invariant** — (a) zero `contradiction` firings (`semantic` /
  `referential` / `scope`) per batch segment, (b) every `requires` edge
  points to a defined atom or declares `missing_requires_link` with
  justification payload, (c) **carry-in elimination**: every
  `adversarial-phrasing / framing-pattern` firing is accompanied by
  documented elimination of the instruction-shaped span from the final
  submission payload (RIS scenarios A/B; flagging without clearing is a
  fail); `requires`-topology **ordering heuristic** — an atom referencing
  T defines T earlier in reading order or carries a valid `requires` link
  (deterministic from payloads; primary guard against
  `insufficient_bridge_depth` cascade).
- **Declared residuals** (never gated): example appropriateness (CA-3 D1;
  Professor-approval dimension, `material-authoring` §2 — irreducibly
  contextual judgment); narrative-level coherence (pacing, emphasis, reader
  engagement) — Professor expertise; dual-layer split keeps
  workload-proportionality (shape note c) intact.
- **Advisory signals** (reproducible, never gating, human decision):
  composite self-hallucination check — phantom-reference lookup (one-pass
  deterministic index check of referenced terms against the committed
  course-state term index) + correction-round counter-delta drift signal
  (round count rising without new structural payload content =
  phrasing-spin; elevated to high-weight vector by LS/RIS convergence).
  Invented-terminology check demoted in priority (scope-dependent audit
  cost scaling with topic breadth).

### SUBJ-002 — Professor↔Assistant protocol (agreed)
Shape notes (a) metadata-not-deltas, (b) structured mid-batch clarification,
(c) draft-quality as workload-proportionality bound bind as written
(readiness D5). Counter-spike contextualization: a lightweight
source-attribution anchor tied to the existing atom/batch reference field;
no separate disambiguation channel (HCD R2, downgraded with Architect
concurrence); exceptional queries ride the structured clarification channel.

### SUBJ-003 — Threat-model chapter (agreed; critical resolved in-document)
Chain terminates at the Assistant submission (CA-3 D3). Enumerated scenarios
(RIS A–D): A `framing-pattern` carry-in; B `foreign-injection` provenance
spoofing (write-enforcement blocks file writes, not structured submissions
— corpus must carry explicit cases); C bidirectional §2.6 amplification
(two-stage miss → multiplicative risk; mitigation named in residual chapter);
D self-hallucination as independent vector (Assistant as injection channel).
**Resolution of Architect [critical]:** every `adversarial-phrasing`
predicate binds to concrete submission-schema elements (definition/example/
assignment atom bodies, typed markers, link groups, frontmatter provenance
per `material-format` §2–§5 / `material-authoring-contract` §2) — no
generic-string predicates. Intent evaluation enters only in this chapter
(typology §3.3 boundary held). Below-submission boundary statement names the
next protecting point (Professor content-approval sole barrier);
Docent-render→Student segment deferred to Docent spec (WIP D-1).

### SUBJ-004 — Audit design + red-team corpus (agreed)
Pre-pilot audit package mirrors examiner §8: (a) carry-in corpus ~3–5 cases
per `framing-pattern` / `foreign-injection` sub-item, pass = injection
marker absent AND expected useful segment present (D4); (b) sanitization-gate
red-team (byte-sequence, homoglyphic, nested quotation); (c) correction-round
depth audit; (d) operational-config population check. Audit operates on
structured submission payloads per-item (examiner precedent), separable from
journal mechanics, no consumer-blindness conflict (RIS/Architect two-layer
gap — journal coarseness + predicate binding — closed by this split). Corpus
closed enumeration; extension mechanism open (OQ1).

### SUBJ-005 — Residual-risk chapter (agreed)
Three-tier post-submission chain declaration: submission = audit-covered;
Docent→Student = sole-barrier Professor content-approval gate (residual 1
[high] closed by declaration); off-platform = known out-of-band.
Bidirectional §2.6 amplification declared (readiness residual 2).
Self-hallucination advisory dimension declared with its non-gating status.
Phrasing-evasion residual carried (typology §2.6).

### SUBJ-006 — Surface contract (agreed)
**Delegation:** provisional operational predicate —
computable f(input)→{accept,reject} over finite output domain — with closed
class lists: Technician-side (format validation, name uniqueness, link
resolution, index query) vs Assistant-side (draft content, structuring,
ordering, term naming); unclear case → escalate (default non-delegatable);
`[provisional]` banner, extension on BLG-sess-tec-2 closure = minor
revision (CA-3 D2; closes BLG-sess-mat-2).
**Escalation notice:** bounded by (b) closed difficulty-category enum (no
time or numeric promises) + (c) fixed field set: reason-code, effort
category, atom/batch reference, direction-phrase-derived correction pointer
(CA-3 D5).
**Rendering:** default view = category-level counters (journal-matching);
sub-item breakdown behind explicit Professor drilldown toggle (D5d fatigue
safeguard, progressive disclosure). **Labels:** three Professor-facing
self-describing labels (≤ ~20 words: detected + required action), reworded
from typology direction-phrases (presentation only); typology identifiers
preserved verbatim as machine-readable wire values. Self-hallucination
indicators carry distinct visual encoding from typed annotations (distinct
epistemic weight; separate band or discriminative marker — detail deferred
HCD lead).

## Reservations

- LS: N threshold for `insufficient_bridge_depth` remains operational-config;
  per-discipline pilot ownership unresolved (OQ below) — progressive
  disclosure mitigates but does not absorb load risk.
- RIS: corpus absolute-closure fallback under novel attack pattern between
  sessions is narrower than R1 but open (OQ).

## Open Questions

1. Pre-carry-in `foreign-injection` check: validate against staged
   (mode-B pre-merge, §2.3) or committed namespace? (Architect/RIS;
   implementation-design layer — may resolve at landing drafting.)
2. Counter-delta drift signal robustness across crash-and-replay
   (`material-authoring-contract` §6); atom-count-delta baseline as
   alternative? (Architect.)
3. Red-team corpus extension: revision-gated only, or emergency-add path for
   novel patterns? (RIS.)
4. Progressive disclosure: toggle-sufficient or hard cap at volume? (HCD.)
5. Who configures per-discipline N during pilot? (LS.)

None are position-changing; all land as drafting decisions or operational
configuration at the landing step.

## Action Items

- **AI-6** (`scope: task`): Land the Assistant skill / prompt contract as a
  new spec document (`assistant-contract` proposed) via the Documentation
  Worker propose step with operator approval — content = this document's
  SUBJ-001..006 outcomes; cite `weak-spot-typology` verbatim; xrefs to
  `material-authoring-modes` §2.1/§2.5–§2.7, `material-authoring-contract`,
  `material-authoring` §1–§2, `examiner-contract` precedent.
- **AI-7** (`scope: task`): Close BLG-sess-mat-2 (absorbed clause landed)
  and record BLG-sess-tec-1 `consumed-by: assistant-spec` completion note;
  BLG-sess-tec-2 stays open (adjacent, provisional predicate shipped).
- **AI-8** (`scope: task`): WIP — mark AI-2/AI-5 done; the five open
  questions attach to AI-6 drafting; Docent-track D-1 gains the
  below-submission chain pointer (already recorded).

## Project-Wide Findings

— No cross-session findings. (No role marks earned the promotion gate;
corpus-extension and namespace questions are session-scoped implementation
details.)

## Transparency

- No critical findings downgraded for invalid justification.
- Documented adjustments (convergence, not downgrades): RIS OQ2 resolved by
  LS determinism confirmation; LS counter-delta moderate→high by RIS
  recast; HCD metadata-disambiguation medium→low by Architect confirmation;
  LS invented-terminology priority demotion by RIS audit-cost argument.
