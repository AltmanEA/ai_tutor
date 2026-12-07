# Material Authoring
id: material-authoring
Version: 0.2.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/material-authoring.changes.md

Principle-level model of the learning-material authoring process: how the
**Professor**, the **Assistant** and the **Technician** (glossary §5)
divide the work of producing material files in the `material-format`
grammar for a course. The model is common to two authoring modes —
**from scratch** (mode A) and **derived from an existing course** (mode B);
each mode is detailized in its own Council session, and the
Assistant↔Technician contract is fixed in a reconciliation session after
both (consensus `sess-material-authoring-principles`). Domain terms:
`glossary`; hierarchy and names: `knowledge-model`; file grammar:
`material-format`.

## 1. Division of Labor

- The **Professor** sets teaching intent and content and is the sole
  approver of material content. The **Assistant** performs all authoring
  work that is not algorithmizable — drafting definitions, examples and
  assignments, structuring topics and segments, ordering — under the
  Professor's direction. The **Technician** performs the
  well-algorithmizable operations and is the **sole writer of material
  files**.
- **Delegation rule.** A task belongs to the Technician when its result is
  verifiable by a deterministic predicate over the output (format-valid,
  name-unique, link-resolved); otherwise it belongs to the Assistant. A
  task neither can classify is escalated to the operator.
- Bypass of the Technician by the Assistant writing material files
  directly is mechanically impossible, not merely discouraged. The
  enforcement mechanism belongs to the deferred contract (§6).

## 2. Two Approval Gates

- **Conformance acceptance** is automatic and deterministic: the Technician
  validates every material file and course-wide batch before commit
  (`material-format` §6). Passing conformance never implies content
  acceptance.
- **Content approval** belongs exclusively to the Professor and covers at
  least: terminology accuracy, example appropriateness, segment coherence.
  Mode sessions may add dimensions, not narrow them.
- A material file becomes course material only after both gates: accepted
  for conformance and approved for content. Deterministic pre-clearance of
  conformance is what keeps the Professor's approval surface meaningful
  (expected scale: tens of atoms per lecture, hundreds per course;
  batching of approval is a mode-level detail).

## 3. The Assistant↔Technician Interaction

- Named endpoints (binding; bodies deferred): the Assistant supplies a
  **structured input specification** (atoms with typed markers, links,
  mandatory metadata); the Technician returns **acceptance or rejection
  with reason codes** and, on acceptance, the produced material files.
- **Batch atomicity.** All files produced for one correction round commit
  all-or-nothing; a partially committed round is impossible.
- **Write-gate reuse.** The material write boundary extends
  `technician-write-gates` semantics (per-token accept/reject with journal)
  and adds a batch-commit primitive above it. Introducing a parallel
  write-boundary surface requires documented justification escalated to
  the operator.
- **Correction-round journal.** Every material write producing a
  correction round appends one journal entry: file path(s), error scope
  (per-file / cross-file), error count, round number, and minimal
  delegation attribution (task type + delegation target). The journal
  exists by principle; its carrier and location belong to the deferred
  contract.

## 4. Mode-Invariant Core

Both modes share, unchanged:

- the §1–§3 invariants above;
- conformance by construction — content reaches storage only through the
  Technician's validated write path;
- the shared course name space and the link closure rule
  (`knowledge-model` §3–§4) enforced before commit;
- **provenance facts**, mandatory per atom and atomically coupled with the
  file write: authoring role; for mode B, additionally the source material
  identity and the disposition of every foreign link. The carrier is not
  fixed here;
- material text is data, never instruction (`project-concept` §3
  invariant), across all consumption channels including the Docent display
  path.

Fork points (named here, decided in mode sessions): pipeline entry
(Assistant drafting from Professor intent vs import of existing material);
mode-B-only pre-merge pass — link closure against the destination term
index and namespace clash detection (reject-vs-rename policy is an open
question of the mode-B session); approval granularity (segment/lecture
batching) within the hundreds-of-atoms scale (mode A decides it in §8).

The **Course Completion Checkpoint** (§7) is the shared endpoint of both
modes: no course is consumer-visible before it passes.

## 5. Roles at the Boundary

The authoring roles interact with the system through the interfaces above.
The Professor's private deliberation (why content was approved) stays
outside the system; the system records the outcome (approval, provenance
facts) only. The Assistant's drafting cognition is likewise external to
system components; what is in-system are its submissions, the Technician's
decisions and the journal.

## 6. Deferred

- Assistant↔Technician contract shape and mechanisms (write-enforcement
  technology, transaction/staging model, journal carrier and location):
  fixed in a **reconciliation session after both mode sessions conclude**
  (operator ruling, consensus `sess-material-authoring-principles`).
  Carried requirements from mode A (consensus `sess-material-authoring-mode-a`):
  batch-split ergonomics at segment breaks; selective checkpoint-failure
  recovery in the staging model; checkpoint trigger mechanism; journal
  carrier now additionally carrying the `error_class` counts field (§8).
- Mode B process detailization: separate session; its brief declares the
  deferred items it resolves. Mode A is detailized in §8 (resolved;
  consensus `sess-material-authoring-mode-a`).
- Inline (non-fenced) injection hardening of atom bodies for consumer
  agents: carried as project finding BLG-sess-mat-1; the mode-B session
  must state how imported content enters the Docent view.

## 7. Course Completion Checkpoint (mode-invariant)

- The **Course Completion Checkpoint** is the named contract event
  transitioning a course from authoring-in-progress to consumer-visible
  state. It is mode-invariant: every authoring mode ends in it.
- Evaluation is a deterministic predicate over committed course state:
  all files committed; per-file conformance passed; and the full
  course-wide check set of `material-format` §6 — unresolvable link
  targets, cross-file duplicate names, self-links, multi-target
  `refines`/`extends`. Per-file checks keep running per commit as
  baseline; the checkpoint is where all course-wide checks are enforced
  simultaneously.
- **Fail closed.** A PASS is the precondition of consumer visibility; on
  predicate failure the course stays invisible. The trigger mechanism
  (who or what invokes the evaluation, and its automation) is
  implementation, not contract.
- **Hard closure boundary.** Visibility binds at the Docent
  consumer-facing read endpoint. Direct repository access, git history
  inspection, caches and backups are acknowledged out-of-band channels:
  a documented residual risk under operational controls, not contract
  enforcement. The corollary — the Professor likewise lacks a
  Docent-render formative preview during authoring — is an intentional
  trade-off.
- At checkpoint failure the failing step(s) are rejected and the approved
  remainder preserved; recovery semantics belong to the reconciliation
  session's staging model (§6), consistent with §3 batch atomicity
  (atomicity governs correction-round commits).

## 8. Mode A — Authoring from Scratch, Step by Step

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
  §2 review dimensions (terminology accuracy, example appropriateness,
  segment coherence) are exercised together per batch. When pedagogical
  coherence and review fatigue conflict, coherence wins; fatigue is
  mitigated by batching and the Professor's right to split a batch.
  Batch boundaries map onto the file/topic structure; no additional
  grouping machinery.
- **Pre-approval integrity summary.** At each content approval the
  Professor sees an integer summary of the batch: total atoms,
  correction rounds executed, and syntax vs semantic error-code counts.
  It is a property of the content-approval surface, not a monitoring
  component: no correction-path narrative, no content delta.
- **Correction-round loop.** The journal stays minimal per §3 plus
  `error_class` counts (syntax/semantic per round); no per-round content
  hash or digest. A per-step correction-round upper bound **must exist**
  (shape normative); its value is operational configuration. Limits
  (normative): the journal records *that* errors were corrected,
  never *what changed semantically*; Professor content approval over the
  final committed bytes is the sole semantic-equivalence guarantee
  (accepted residual risk, consensus `sess-material-authoring-mode-a`).
- **Step ordering.** The Assistant typically proposes ordering following
  pedagogical patterns (prerequisite-first, simple-to-complex);
  non-normative — the Professor retains full sequencing authority
  (§5: drafting cognition is external).
- **Delegation.** Mode-A tasks classify cleanly under §1: format, link,
  index and name-uniqueness checks to the Technician; drafting,
  structuring, ordering and term-naming proposals to the Assistant; the
  operator-escalation path stays callable.

## Cross-References

- `glossary` §2, §5 — atoms, hierarchy, roles; authoring mode.
- `material-format` — the grammar the Technician enforces.
- `knowledge-model` §3–§4 — name space, links.
- `project-concept` (§3) roles and invariants; `project-concept` (§5)
  deferrals; `project-concept` (§7) boundary.
- `technician-write-gates` — write-gate semantics extended here.
