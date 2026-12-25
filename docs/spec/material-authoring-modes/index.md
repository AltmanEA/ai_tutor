# Material Authoring Modes
id: material-authoring-modes
Version: 0.4.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/material-authoring-modes.changes.md

Mode detailizations of the learning-material authoring process, split out
of docs/spec/material-authoring/index.md under the documentation-rules
size limit. The **mode-invariant core** — division of labor, the two
approval gates, the Assistant↔Technician interaction, the shared
invariants, roles at the boundary, deferred items, and the Course
Completion Checkpoint (all in docs/spec/material-authoring/index.md
sections 1–7) — is assumed throughout; nothing here redefines it.

## 1. Mode A — Authoring from Scratch, Step by Step

- **Two step notions.** An *authoring step* is one logical Assistant
  draft pass of a self-contained pedagogical unit — typically a segment
  or a topic heading range, never a bare atom. A *review step* is one
  Professor content-approval action on a batch of at most one lecture,
  assembled from authored units into a coherent pedagogical whole; the
  two need not align. Atoms remain the Technician's write unit.
- **The step loop is external.** Step progression is the external
  Professor↔Assistant workflow; the system carries no step state.
  Drafting any step is permitted in any order; approval of one step
  never blocks drafting of another. Journal round-numbered entries are
  the sole in-system provenance of draft order.
- **Approval batches** are coherent pedagogical units: the Professor's
  review dimensions in docs/spec/material-authoring/index.md section 2
  (terminology accuracy, example appropriateness, segment coherence) are
  exercised together per batch. When pedagogical coherence and review
  fatigue conflict, coherence wins; fatigue is mitigated by batching and
  the Professor's right to split a batch. Batch boundaries map onto the
  file/topic structure; no additional grouping machinery.
- **Pre-approval integrity summary.** At each content approval the
  Professor sees an integer summary of the batch: total atoms,
  correction rounds executed, and syntax vs semantic error-code counts.
  It is a property of the content-approval surface, not a monitoring
  component: no correction-path narrative, no content delta.
- **Correction-round loop.** The journal stays minimal per
  docs/spec/material-authoring/index.md section 3 plus `error_class`
  counts (syntax/semantic per round); no per-round content hash or
  digest. A per-step correction-round upper bound **must exist** (shape
  normative); its value is operational configuration. Limits (normative):
  the journal records *that* errors were corrected, never *what changed
  semantically*; Professor content approval over the final committed
  bytes is the sole semantic-equivalence guarantee (accepted residual
  risk, consensus `sess-material-authoring-mode-a`).
- **Step ordering.** The Assistant typically proposes ordering following
  pedagogical patterns (prerequisite-first, simple-to-complex);
  non-normative — the Professor retains full sequencing authority
  (docs/spec/material-authoring/index.md section 5: drafting cognition is
  external).
- **Delegation.** Mode-A tasks classify cleanly under
  docs/spec/material-authoring/index.md section 1: format, link, index
  and name-uniqueness checks to the Technician; drafting, structuring,
  ordering and term-naming proposals to the Assistant; the
  operator-escalation path stays callable.

## 2. Mode B — Derived from Existing Materials

Mode B creates course material from finished material — an earlier course,
lecture notes, finished files. There is **no atom-import operation**: the
Assistant reads the material and produces atoms through the ordinary
docs/spec/material-authoring/index.md section 3 structured input
specification; the Technician writes them through the same validated path
as mode A. Structure extraction, term selection, style normalization,
rename and disposition proposals are Assistant work (judgment); mechanical
reading, format conformance, index queries, clash detection, closure-set
validation and batch writes are Technician work
(docs/spec/material-authoring/index.md section 1). The step loop is
external, as in section 1 above.

### 2.1 Terminology negotiation and the three-stage verification flow

Each batch passes a **terminology negotiation** followed by three named
stages (a workflow flow, not a third gate — the two gates of
docs/spec/material-authoring/index.md section 2 remain the sole
acceptance semantics; the system carries no step state):

0. **Terminology negotiation (stage 0 of the flow)**: the authoring mode
   submits the negotiation proposal, the Professor approves it, the plan
   **binds** drafting (deviations run the delta re-approval round);
   contract: docs/spec/material-authoring-negotiation/index.md.
 1. **Technician deterministic validation** of the submission: per-file
   conformance plus the course-wide check set of `material-format`
   section 6 **run early** against the committed course state (the
   docs/spec/material-authoring/index.md section 4 pre-merge pass is this
   stage);
2. **Assistant Reviewer logic-review**: the Reviewer mode
   (docs/spec/assistant-contract/index.md section 2 — same actor, second
   prompt contract; the drafter does not review its own work) checks the
   logic of the changes and marks weak spots as a **typed annotation**
   per the closed typology of docs/spec/weak-spot-typology/index.md
   (categories prerequisite-gap, contradiction, adversarial-phrasing,
   each with closed typed sub-items), on the approval surface;
3. **Professor verifies after the Reviewer** and grants content approval
   (docs/spec/material-authoring/index.md section 2) over the annotation
   and the material together.

The annotation is **surface-persistent within the batch**: it survives
rejection so the Professor can compare prior flags against corrected
material across correction rounds, and is discarded when the batch
closes. The journal records annotation presence and per-category counts
only, never text (section 1 limits).

### 2.2 Name clash and rename (OQ-C resolved)

A name clashing with the destination name space
(docs/spec/knowledge-model/index.md section 3) is
an ordinary course-wide semantic rejection with a reason code — there is
no special import or rename machinery. Correction follows the ordinary
correction loop: the Assistant proposes a rename carrying
(`old_name`, `new_name`, `closure_set`, `link_type_map`); the Professor
approves the new name (renaming is content judgment,
docs/spec/material-authoring/index.md section 2); the Technician executes
the rename and rewrites link targets deterministically. The Technician
**independently validates** closure-set completeness — every name in the
destination index matching `old_name` must be in the `closure_set` — as a
deterministic predicate; an incomplete set is a mandatory rejection, never
a trusted proposal.

### 2.3 Pre-merge ordering (property)

Within the pre-merge stage, renames approved in the current batch are
applied transitively, the course-wide check set runs over the **resultant
namespace**, and only then does the atomic commit land (no partial state;
docs/spec/material-authoring/index.md section 3 atomicity). The mechanism
that holds transitive pre-commit state belongs to the deferred contract
(docs/spec/material-authoring/index.md section 6). Link-closure
enforcement is **batch-cumulative**: a reference to a term changed in an
earlier batch is validated against accumulated committed state at the next
pre-merge run, so a bounded validity window exists between commits —
inherent to batch atomicity and closed for good at the Course Completion
Checkpoint (docs/spec/material-authoring/index.md section 7). The
Reviewer's plan-fidelity check (negotiation document section 2) runs
**before** the batch-commit primitive fires, while the proposal still
lives; destruction follows the terminal state, never precedes the check.

### 2.4 Foreign-link disposition

Every foreign link (a link to a term of the source material) of a mode-B
atom receives a **mandatory disposition**: resolve to an existing
destination term (a Technician mechanical match when the semantic scope
agrees); carry the target in as a new atom (recursion scoped to the
current batch — carry-in is evaluated against the staged namespace, cross-
batch effects wait for the next pre-merge); de-brace (drop the link); or
block until the Professor rules. A same-name match whose definition scope
diverges between source and destination is Professor judgment, never a
mechanical match. The per-atom provenance fact
(docs/spec/material-authoring/index.md section 4: source material
identity + per-link disposition) is **blocking**: the Technician refuses
the write when it is missing.

### 2.5 One approval surface

Mode B reuses the section 1 batch model: coherent pedagogical units,
ceiling of at most one lecture (parity with mode A). Disposition review is
**visibly separable** (core invariant 10) as a distinct surface section,
not a second queue; the normative review order is:
**terms section** → disposition section (with a resolved/pending go/no-go
indicator shown before item listing) → weak-spot annotation → batch
integrity summary → approval act, each a distinct act of will. The terms section
(«Terms introduced/changed in this batch»; contract:
docs/spec/material-authoring-negotiation/index.md section 3) is an
**independent execution check** against the approved plan. The
plan-fidelity verdict (PASS/DIFF plus category
divergence counts) is a constant-size field of the batch integrity
summary, not a second surface. The integrity summary extends
the section 1 integer summary with constant-size fields: source count,
disposition counts by type, unresolvable-disposition count — no content
delta, no correction-path narrative.

### 2.6 Residual risk (normative declaration)

The system guarantees only that content passing both gates reaches the
Docent view; it does not guarantee content safety. Specifically:
provenance authenticity is unverifiable post-hoc (the section 1
change-tracking ban is not lifted); adversarial phrasing in foreign-derived
text may evade both the Assistant's logic-review and the Professor's
approval — watching for it is a stage duty, not a system detector;
pedagogical misfit of borrowed content shares this residual-risk category.
No distinction is drawn between laundering actors: authenticity is
operational trust for every party. Inline-injection detection machinery is
declined as a system component (boundary litmus). This declaration closes
BLG-sess-mat-1. Two informational declaration extensions bind here (the
weak-spot typology coverage rule, docs/spec/weak-spot-typology/index.md
section 4): (i) inter-source paraphrase variance — the same concept worded
differently across derived materials — falls under pedagogical misfit;
(ii) the section 2.4 carry-in latent mismatch (structurally clean borrowed
content) falls under provenance authenticity and pedagogical misfit. Two
negotiation declarations bind here: **semantic drift** (content departing
from the plan's intent while approved identifiers and edges are kept) is
undetectable under the change-tracking ban; and the Reviewer is a
**process distance, not independence** — the stage-2 duty transfer does
not lower scenario C and the invented-atom pre-review is no external
barrier against scenario D (both named in
docs/spec/assistant-contract/index.md section 6). Category counters are
**observability data, never controls**.

### 2.7 Escalation inventory (mode-B)

Genuinely unclassifiable task classes escalate to the operator per
docs/spec/material-authoring/index.md section 1:
disposition-semantic-mismatch, structural-prerequisite-bridge, and
contradiction-detection. Contradictions within the source material
escalate to the Professor for judgment; the Assistant never silently
smooths them.

## Cross-References

- docs/spec/material-authoring/index.md — the mode-invariant core assumed
  here (sections 1–7); its Course Completion Checkpoint is the shared
  endpoint of both modes.
- docs/spec/glossary/index.md sections 2 and 5 — atoms, hierarchy, roles;
  authoring mode.
- docs/spec/material-format/index.md sections 5 and 6 — link grammar and
  the two-level error set.
- docs/spec/weak-spot-typology/index.md — the closed stage-2 typed
  annotation typology referenced by section 2.1 and the section 2.6
  declaration extensions.
- docs/spec/knowledge-model/index.md sections 3 and 4 — shared name space,
  link closure rule.
- consensus `sess-material-authoring-mode-a` (mode A), consensus
  `sess-material-authoring-mode-b` (mode B), consensus
  `sess-modeb-negotiation` (terminology negotiation, Reviewer mode, terms
  section).
