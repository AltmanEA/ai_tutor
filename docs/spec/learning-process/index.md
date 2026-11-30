# Learning Process
id: learning-process
Version: 0.1.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/learning-process.changes.md

The learning process of ai_tutor: recorded progress of senses and the
Docent's explanation rules; the lesson and its steps. Split from
`project-concept` v0.8.0 (sections 8–9 there); open questions on these
rules remain in the concept (`project-concept` §6).

## 1. Learning Progress

Progress is the fixation of the mastery level of senses for each
student. Per sense it accounts for: exposure to its atom, exposure to
linked atoms, answers to test questions and solutions of practical
tasks that require the sense; forgetting is additionally accounted
for by memory dynamics (model parameters and time base deferred,
`project-concept` OQ-6).

Progress is used to: evaluate atoms to be offered next for study or
repetition; formulate explanations using only senses familiar to the
Student; assign attestation grades.

Explanations of the Docent (concept-level invariants):

- A term is a familiar building block of an explanation when the Student
  was exposed to its atom and demonstrated at least one successful
  application (an answer or a solved assignment); a sense forgotten under
  memory dynamics ceases to be familiar. Success is verified
  deterministically from recorded progress evidence, not judged by the
  Docent; counts and windows are deferred (`project-concept` OQ-6, OQ-11).
- For a not-yet-mastered term the Docent substitutes a plain everyday
  description — except a term the Professor marked hazardous (everyday
  sense diverging from the term's sense, the `knowledge-model` §1 exception): the Docent
  never substitutes such a term, but describes it neutrally without
  everyday transfer or defers the explanation until the term is studied.
- Every substitution is recorded as evidence for the identified step (the
  term identifier and the step; format deferred); the substituted term
  carries an obligation of deferred disclosure — on reaching its
  definition the Docent reconciles the formal term with the earlier plain
  description.
- The level of a plain explanation is set by the Professor through the
  course materials, defaulting to the course's target-audience background.
  The Technician computes the familiar-sense set and candidate atoms; the
  pedagogical choice of what an explanation uses and the recording of
  substitutions belong to the Docent.

Concept-level invariants: progress is recorded as evidence per step — a
step is an identified unit and its evidence is counted once, so an
interrupted or repeated step neither loses nor duplicates it; grades
are derived from that recorded evidence and must be reproducible from
it. Progress and grades are personal data of the learning project, read
only within the scope of the student they belong to.

## 2. Lesson and Step

- A **lesson** is the study of some volume of material over a continuous
  period of time; a lesson consists of several steps.
- A **step** is the minimal unit of the learning process, corresponding
  to one Docent session. At the start of a step the Docent announces
  the new step to the Technician; all progress events until the next
  announcement belong to one step and are counted once.
- At the start of a step the Docent determines the next material from
  the learning materials, the Student's progress and the Student's
  wishes: for new material a whole segment (a portion ≈ one slide);
  for repetition and point requests individual atoms; or the need for a
  knowledge check (a test or a practical task).
- After choosing the step type the Docent loads the matching skill
  (explanation — `docent-explain`; control — to be described later).
  At an explanation step the Docent builds the explanation from senses
  familiar to the Student under the substitution rules of §1. At the end
  of the step the Docent updates the learning progress and uses the
  Technician to minimize context.
