# Exam Mode
id: exam-mode
Version: 0.1.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/exam-mode.changes.md

The Exam mode of the Docent: summative check over the whole course
material producing a grade. Specified at idea level by Council session
`sess-exam-spec` (2026-12-01), extending `learning-process` §3; the
boundaries fixed by `sess-docent-modes` are inherited, not restated.
Numeric parameters (thresholds, windows, weights, selection magnitudes)
stay deferred (`project-concept` OQ-6, OQ-11).

## 1. Certification Model

- Content validity is a property of the **approved item bank**, not of a
  session's drawn sample: the bank represents the whole course, a session
  draws a sample, and the grade certifies **whole-course mastery**.
- **Bank-composition invariants**, verified at Professor approval
  (structural, ratio-free): the bank contains both item types —
  question-type (recall/recognition) and assignment-type (applied use);
  every item tags its prerequisite dependencies and the selection function
  validates coverage of prerequisite clusters along the `requires`
  topology, so no concept chain is fully bypassable.
- Interleaving between successive items is a principle; the ordering
  mechanism is deferred to the selection-algorithm specification.
- An unrepresented sense is a **bank-approval defect** caught at approval,
  not a runtime condition; the Exam never falls back to Docent judgment
  for uncovered senses.

## 2. Item Bank

- The bank is an artifact **referencing existing material** (atoms and
  senses by identity, `knowledge-model` / `material-format`); items are
  not re-authored atoms.
- **Item fields:** checked senses (references to sense identifiers); type
  (question | assignment); expected-answer criteria as **structured
  fields** (required operations, accepted equivalence classes — never free
  prose, so criteria never enter the verifier as natural-language
  instruction); prerequisite-dependency tags; provenance; and a
  **material-version stamp** taken at Professor approval, pinning the
  referenced identities against later material evolution.
- **Lifecycle:** the teaching Docent authors no exam items live
  (`learning-process` §3); drafts are prepared by the Assistant under the
  Professor's direction (`project-concept` §3); the Professor approves
  items for correctness, coverage, type balance and criteria structure,
  versioned alongside the bank and the material revision.
- The bank is the **exclusive** item source for the Exam. Beyond the Exam
  it **supplements, not replaces**: Docent-generated formative items
  inside Study and Repetition remain legitimate, with success still
  verified deterministically (`project-concept` OQ-12 answered this way).
- Item text is visible to the Student (as on a paper exam); answer
  criteria are not.

## 3. Grading

- **Professor's rubric:** a typed structured artifact mapping each sense
  to its evaluation criteria; machine-readable, versioned in the shared
  name space alongside the bank. A natural-language rubric is excluded:
  it cannot be applied deterministically.
- **Containment contract** at each graded step: (i) the Student's response
  is captured **verbatim** as an immutable step sub-record before any
  interpretation; (ii) the Docent's interpretation of a practical-task
  answer, if any, is a separately labeled **audit-only** field and never
  an input to grading; (iii) the grade is a mechanical criterion lookup by
  the rubric engine (Technician responsibility) against the verbatim
  record only. The Docent interfaces and records; it does not adjudicate
  (`project-concept` OQ-10 answered this way).
- **Reproducibility chain:** frozen rubric version, item identifiers,
  verbatim records, and verification records carrying the verifier
  contract/model version and inputs; the same chain yields the same
  grade. AI-assisted verification of answer correctness is retained and
  made auditable rather than eliminated.
- The AI verifier reads only structured item fields and verbatim Student
  text (the material-is-data invariant, `project-concept` §3).

## 4. Step Phases and Questioning

- Exam step phases: **item request → emission → await → response
  captured → post-factum explanation**. The phase lock is a two-state
  machine {emit | await-explain} enforced at engine dispatch in the mode
  registry binding (`learning-process` §3), not a behavioral convention.
- During `await-explain` the Docent produces no explanatory output. The
  escape channel of `learning-process` §3 is **vacuous in the Exam**:
  substantive conceptual questions are prohibited (operator amendment to
  `sess-docent-modes` §6; the active-exam-scope filter is thereby
  unnecessary in this mode).
- **Task-wording clarification is permitted**: restating the item's own
  formulation only (what is asked, answer format), with no explanatory
  content; each clarification is logged to the step audit journal.
- Explanations for an item become available only after that item's
  response is captured; the open core's surviving invariants —
  substitution recording, deferred disclosure, hazardous-term ban — apply
  to them verbatim (`learning-process` §3).

## 5. Session Protocol

- **Pre-exam announcement.** Before the lesson locks, the entry consent
  (`learning-process` §3) announces the exam rules in advance: summative
  whole-course scope; sampling from the Professor-approved bank; no
  substantive questions during the exam (wording clarifications allowed);
  per-attempt independence; and the appeal posture — grade disputes are
  handled with the Professor outside this system (a constative statement
  that establishes no in-system procedure).
- **Repeat attempts.** Each Exam is a fully independent session: a fresh
  draw per attempt (an attempt's item sequence is never reused in a
  later draw); scores do not combine across attempts — the latest
  completed attempt is the current certification record.
- **Abort.** Partial progress earns no evidence (`learning-process` §3);
  the abort is logged to the step audit journal.
- **Evidence store is append-only across attempts**: a new attempt can
  neither overwrite nor prune prior attempts' records; the tamper-evidence
  mechanism is deferred to operational design.
- Repeats are narrated as fresh opportunities, never as penalty history
  (consistent with the non-punitive framing of `learning-process` §3);
  exact phrasing is a UX deliverable.

## 6. Integrity and Certification Scope

- **Grader is not the teacher**: enforced within the session by the §3
  containment contract — the Docent controls no adjudication input beyond
  verbatim capture.
- **Consultation between attempts stays open** (operator decision): the
  arbitrage risk (targeted gap-closing against the sampling distribution)
  is accepted at idea level; the step audit journal provides
  detectability.
- **Provenance disclosure** to the Student: the senses and items
  encountered in this attempt, the count of verified interactions, the
  whole-course certification claim, and per-attempt independence. Never
  disclosed: the selection algorithm, weights, cross-attempt coverage
  guarantees, and answer criteria during the exam.
- The Exam is entitled to certify **whole-course mastery of the course
  material**, reproducible from the §3 chain. It is not entitled to serve
  as placement (the role of the Diagnostic), to expose or certify
  per-sense retention levels (`learning-process` §1 invisibility), or to
  certify anything absent from the recorded evidence.
- **Independent students:** any Student may take the Exam; absent
  progress history is a normal state (the Exam reads retention levels for
  no grading purpose). The distinction from the Diagnostic is carried by
  the §5 announcement, not by an entry gate.

## Cross-References

- `learning-process` §3 — mode envelope, open explanation core, abort,
  entry consent; this document specializes the Exam entry.
- `project-concept` §3 roles and oversight; §6 OQ-6/OQ-10/OQ-11/OQ-12.
- `knowledge-model` §1–§4 — senses, atoms, `requires` topology;
  `material-format` — referenced atom identities.
- `glossary` — Exam-mode terms (rubric, verbatim capture, item bank).
