# Material Authoring
id: material-authoring
Version: 0.1.0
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
batching) within the hundreds-of-atoms scale.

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
- Mode A and mode B process detailization: separate sessions; each brief
  declares the deferred items it resolves.
- Inline (non-fenced) injection hardening of atom bodies for consumer
  agents: carried as project finding BLG-sess-mat-1; the mode-B session
  must state how imported content enters the Docent view.

## Cross-References

- `glossary` §2, §5 — atoms, hierarchy, roles; authoring mode.
- `material-format` — the grammar the Technician enforces.
- `knowledge-model` §3–§4 — name space, links.
- `project-concept` (§3) roles and invariants; `project-concept` (§5)
  deferrals; `project-concept` (§7) boundary.
- `technician-write-gates` — write-gate semantics extended here.
