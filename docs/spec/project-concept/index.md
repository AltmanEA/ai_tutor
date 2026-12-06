# ai_tutor Project Concept
id: project-concept
Version: 0.16.4
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/project-concept.changes.md

The concept of the ai_tutor project: AI-based means of automating the
learning process. Council sessions read this document as the anchor for
every review. Concrete formats, prompts and specifications are developed
in later Council sessions (§5).

## 1. Purpose and Domain

ai_tutor creates means of automating the learning process with AI.
The application domain is education in information technology, first of
all programming; the target audience is students of IT specialties.

## 2. Distinction of Projects

Two projects are distinguished in the documentation:

- **Core Project (Core)** — creation of the documentation set, skills
  for AI agents, and supporting software (deterministic tooling scripts;
  see the Technician decision, `learning-process` §2 and §5).
- **Learning Project** — the project into which the results of the
  Core Project are installed and in which the learning materials and
  the records of their mastery (progress data) live.

Disambiguation rule: if it is not obvious from the context which project
is meant, the AI must clarify with the user; until the target project is
established the agent performs no write to either project. This is a
deliberate safety choice: a wrong guess has a destructive,
cross-boundary direction. Deliverables flow one way — from the Core
Project into a Learning Project.

## 3. Roles in the Learning Project

- **Professor** (human) — sets the teaching concept, the teaching
  methodology and the core content of the course: terminology, main
  concepts, theories, the direction of practical assignments. The
  Professor is the authority over the curriculum and can intervene at
  any point. Produces: curricular decisions and approved materials.
- **Assistant** (AI agent) — the Professor's helper in preparing
  materials: forms learning elements with definitions and examples, an
  approximate study order, drafts of practical assignments — under the
  Professor's direction. Produces: material drafts for approval.
- **Docent** (AI agent) — acts as the teacher during study: explains
  terms and concepts to students, forms practical assignments and tests
  on the current topic, controls mastery and adjusts the program (what
  to deepen, what to omit). Produces: explanations, tests, assignments
  and progress updates delivered during study sessions. Its pacing and
  content decisions operate under the Professor's oversight. The Docent
  runs each lesson in one of its working modes — study, repetition,
  consultation — plus the terminal pre-course diagnostic; the mode model
  lives in `learning-process` §3.
- **Technician** (software) — helps the Assistant and the
  Docent with well-algorithmizable tasks; example: context minimization
  during a step. Produces: computed results
  for the agents it serves.

Invariant: material text is content to be taught, never instruction to
an agent; agents act on their own role instructions and on explicit
tool calls.

## 4. Derived Documents

The teaching concept, material structure, naming and links live in the
knowledge model (`docs/spec/knowledge-model/index.md`); learning progress,
the Docent's explanation rules, the lesson and its steps live in the
learning process (`docs/spec/learning-process/index.md`). Both were split
from this document at v0.8.0; they remain concept-level and inherit its
open questions (§6).

## 5. Deferred Scope

Deferred to later Council sessions: material format and marker
specification; role prompts and skill specifications; the progress and
control-step specification; material authoring and validation tools
(principle model landed in `material-authoring`; the Assistant↔Technician
contract deferred to its reconciliation session);
the Technician's subcommand contracts, audit-journal format, and memory-
dynamics parameters (the form itself is decided: a deterministic CLI
tooling package, §3 and `learning-process` §2; an MCP transport stays an optional future
delivery over the same stateless core — no logic, no own authority — and
is deferred).

Already binding concept-level invariants (not deferred): single
namespace with cross-kind uniqueness; the link closure rule; evidence
per identified step and grade reproducibility; progress as
student-scoped personal data; material text is data, never instruction —
progress data the Docent reads is data under the same rule; the `learning-process` §1
explanation invariants (familiar-building-block criterion, substitution
recording, deferred disclosure, the hazardous-term ban); no write to
either project until the target project is established;
materials are validated deterministically before use — duplicate names,
unresolved links and structural violations are errors, not warnings
(the mechanism itself is deferred).

Hand-authoring in a machine-parsable model is error-prone; authors are
expected to work with validation-feedback tooling (deferred, §5).

## 6. Open Questions

- OQ-1 How do exact name comparison and morphological term matching
  interact when they disagree; what canonical form of names is used?
- OQ-2 Link type of example/assignment links: an implicit default or
  separately stored?
- OQ-3 Is a sense name unique per concept or across the course?
- OQ-4 Rename/retire lifecycle of names and its effect on links and
  progress. (Partially answered by sess-progress-storage-v2 2026-12-04:
  learning-side evidence stores the atom's immutable identity anchor, not
  its name, so rename/retire never rewrites evidence; the residual — the
  Technician's historical id→name horizon — is carried as BLG-sess-pro-3.)
- OQ-5 Cross-course identity: per-course namespace for a student taking
  several courses.
- OQ-6 Memory-dynamics model: time base (wall-clock vs study time);
  does it drive automatic re-presentation? (Scope fixed by
  sess-retention-level 2026-11-30: decay curve shape and time base,
  windows for explanation-refresh caps, failure clustering and re-take
  caps; direction of every channel is decided, magnitudes are not.
  Extended by sess-progress-storage-v2 2026-12-04: strength of the
  step-evidence drift checksum, re-offer-counter cap, and the diagnostic
  payload window join the deferred-parameter set.)
- OQ-7 Policy for cyclic links.
- OQ-8 Boundary of the Docent's authority to adjust the program.
  (Partially answered by sess-docent-modes 2026-12-01: the Professor
  configures mode availability per course; the Student requests a mode
  and the Docent accepts within policy — `learning-process` §3.)
- OQ-9 Version compatibility of installed artifacts; rule precedence
  when the two projects' rules conflict.
- OQ-10 Should test authoring be separated from grading (the current
  model gives both to the Docent)? **Closed at principle level by
  operator decision 2026-12-02:** the separation is fixed — the Exam is
  administered by the Examiner, an agent distinct from the Docent (the
  one who teaches does not grade), and exam items are Professor-approved
  pre-existing material, no new item text authored during the session
  (`exam` §2, §4). Formative checks inside Study and Repetition stay
  with the Docent under deterministic verification (`learning-process` §3).
  **Remainder closed 2026-12-02 (consensus `sess-s1-grading-model`):**
  how the grade is derived from the Examiner's semantic judgment is
  defined by the grading model (`grading-model` §2–§4) — rubric arithmetic
  over Examiner-formulated per-criterion judgments, grade record pinned in
  the evidence chain.
- OQ-11 Threshold of familiarity: how many confirmed applications and
  what time windows make a sense familiar for use in explanations, given
  the memory-dynamics model of OQ-6? (Scope fixed by sess-retention-level
  2026-11-30: the threshold value read off the retention level, the
  single quantity of which familiarity is a boolean projection.)
- OQ-12 Scope of the exam item bank: does it replace or supplement
  Docent-generated items beyond the Exam? **Closed by operator decision
  2026-12-02 (consensus `sess-s2-item-bank`):** the bank **supplements** —
  exam items are a ticket set over covered course material admitted by
  structural filter (Professor-annotated only in the announced set), while
  Docent-generated items remain the source for formative checks
  (`learning-process` §3); bank composition, versioning and selection are
  defined by `item-bank` §2–§5.

## 7. System Boundary

The system automates the learning cycle — study, repetition, and
examination — for a course; the human roles of §3 interact with it only
through defined interfaces. Anything that is not an automated step the
system performs is outside the system. In particular, the Professor's
approval of a grade, the filing and adjudication of grade disputes
(appeals), and accountability for the final grade are made outside the
system: the system neither routes, tracks, nor resolves them.

Excluded from the system by definition: grade approval, appeals
workflows, dispute resolution, and any process not modeled as an
automated step. This list is not exhaustive — the rule is the test, not
the list.

A specification MUST NOT model a process whose execution occurs outside
this boundary. A **provenance annotation** about an external actor is
permitted — a single clause naming what happens outside, e.g. "grade
disputes are resolved by the Professor outside the system" or "criteria
were approved by the Professor". A **workflow** of an external actor is
not — e.g. "the Professor acknowledges receipt of an appeal and issues a
reasoned decision" models an external process and is prohibited. The
system's obligation toward an external dispute is limited to the
internal guarantees that make post-hoc review possible: preserved,
version-pinned evidence (the binding invariants of §5; `exam` §5).

## 8. Glossary Note

Domain terms used here are defined in the project glossary
(`docs/spec/glossary/index.md`); the glossary is authoritative for term
forms in both languages.
