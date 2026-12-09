# Learning Process
id: learning-process
Version: 0.14.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/learning-process.changes.md

The learning process of ai_tutor: recorded progress of senses and the
Docent's explanation rules; the lesson and its steps. Split from
`project-concept` v0.8.0 (sections 8–9 there); open questions on these
rules remain in the concept (`project-concept` §6).

## 1. Learning Progress

Progress is the fixation, for each Student, of a **retention level**
(уровень запоминания) for every sense: one continuous per-sense quantity
held by the Student. The retention level is the value of progress; no
parallel quantity is tracked (Maximum simplicity). The carrier of the
level is the **sense** — not the atom (a delivery vehicle; the same
sense may recur in other atoms) and not the concept (an aggregate whose
single number would hide the independent retention of its senses).

Channels that move the retention level (idea level; all parameters,
magnitudes, curve shape and windows deferred, `project-concept` OQ-6,
OQ-11):

- (+) The Docent's explanation of the sense — the primary acquisition
  increment, smaller than the increment of a verified application.
- (+) A successful test answer or solved assignment involving the sense —
  the dominant strengthener; success is verified deterministically from
  recorded evidence, not judged by the Docent, and one generation source
  validates at most one success per sense per window.
- (+) Use of a sense as a building block of an explanation of another
  sense — secondary maintenance: a small capped increment with
  diminishing returns; the senses used in an explanation are identified
  from Docent substitution records and directly referenced atoms, not
  from the static link taxonomy (links describe authored structure, not
  per-step usage).
- (−) Failed tests and assignments — contingent: an isolated failure is
  neutral or slightly negative, especially when followed by corrective
  feedback; the level decreases only on repeated failure without
  remediation (threshold deferred, OQ-6, OQ-11).
- (−) Decay over time — continuous, independent of activity, along the
  forgetting/retention curve; a uniform exponential decay is not assumed
  as the conceptual default (shape and time base deferred, OQ-6).

**Familiarity** is a derived predicate on the retention level, not a
stored quantity: a sense is familiar when its retention level exceeds
the familiarity threshold (OQ-11). A sense may lose familiarity between
steps through decay alone — a legitimate state, not data loss; the level
decays without regard to recent success. Decay must not silently block
dependent material: before building an explanation the Docent verifies
the required senses, and a decayed prerequisite is returned as a brief
non-punitive review (not counted as the Student's step evidence) before
forward progress. An explanation step earns refresh for its building
blocks only when it advances understanding — introduces at least one
unfamiliar sense or a previously uncovered aspect — otherwise the
increment is suppressed.

Retention-level values are personal data of the learning project:
readable by the Professor, used by the Docent as operational input, and
invisible to the Student, who sees only the Docent's next action; a
re-presentation caused by decay is framed as consolidation, never as
loss.

Progress is used to: evaluate atoms to be offered next for study or
repetition; formulate explanations using only senses familiar to the
Student; assign attestation grades.

Explanations of the Docent (concept-level invariants):

- A term is a familiar building block of an explanation when its sense is
  above the familiarity threshold: the gate reads the retention level,
  which is fed by exposure to the atom and by verified applications (an
  answer or a solved assignment); a sense decayed below the threshold
  ceases to be familiar. Success is verified deterministically from
  recorded progress evidence, not judged by the Docent; counts and
  windows are deferred (`project-concept` OQ-6, OQ-11).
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
  (explanation — `docent-explain`, its behavioral contract in the
  `docent-explain` specification; control — to be described later).
  At an explanation step the Docent builds the explanation from senses
  familiar to the Student under the substitution rules of §1. At the end
  of the step the Docent updates the learning progress and uses the
  Technician to minimize context.

## 3. Docent Working Modes

A **Docent mode** is the envelope of a lesson: the mode is fixed at the
lesson's start and every step of that lesson runs within it; a Student
cannot switch modes mid-lesson (the abort of §3 is a restart, not a
switch). The mode selects the explanation core and the grade policy and
wraps the per-step choice of §2: the mode registry binds
{mode, explanation core, step dispatch rules, grade policy}. The three
study modes:

- **Study** (изучение) — the Docent explains one segment, answers the
  Student's arising questions, asks control questions and offers
  assignments for consolidation. Practice is a step class inside this
  mode (and inside Repetition), not a mode: after ≥N consecutive
  retrieval failures on a sense (magnitude deferred, `project-concept`
  OQ-6) the Docent switches the step type to guided practice —
  retrieval-first, no new explanations, positive framing — instead of
  re-explaining again.
- **Repetition** (повторение; guide alias «закрепление», framed
  positively, never as loss) — the Technician surfaces stale senses by
  their retention levels; the Docent questions the Student on them,
  retrieval-first: re-explains only on failure. Each re-explanation
  after a failure is a discrete step with its own evidence token,
  earning only the capped explanation increment (§1). Selection is
  framed as consolidation and individual senses are named neutrally.
- **Consultation** (консультация) — answers questions across the course
  without regard to knowledge level; each step records one
  query→response→confirmation cycle and its explanation earns the capped
  explanation increment.

**Diagnostic** (диагностический срез) is a terminal pre-course session
type, not a study mode: one pass, no grade, outputting a starting
retention profile for routing; it never coexists with a study mode.

**Explanation cores.** The standard core enforces the §1 familiarity
gate. The **open explanation core** (открытый контур объяснения), used
by the Docent during Consultation, suspends that gate only: substitution
recording, deferred disclosure and the hazardous-term ban apply verbatim.
One engine dispatches both cores, selected by the envelope.

**Entry, abort, escape.** Before the first interactive step the Docent
announces the mode and its selection rationale; the Student may confirm
or request a single alternative before the lesson locks. The Professor
configures mode availability per course; the Student requests a mode
and the Docent accepts within policy (`project-concept` OQ-8). Any
participant may abort and restart the lesson; partial progress earns no
evidence, and mode selections, rejections and aborts are logged to the
step audit journal. In every mode the Student may ask one direct
conceptual question without changing the mode.

## 4. Stored Learning-Process Data

Decided by `sess-progress-storage-v2` at concept level; the primary purpose is
the Docent's mastery picture (repetition selection, problem-area detection),
audit and grade reproducibility secondary. The canonical store holds only the
per-sense **retention level** (§1, the sole stored numeric, carrying an
evidence-version checksum the Technician recomputes per query so drift is
caught and recomputed from evidence, never a second truth), **step evidence
tokens**, and §1's substitution records. Operational views (repetition queue,
staleness, weak-item clusters) are not stored — pure functions of (levels,
evidence, knowledge model) computed per query, cacheable only behind
input-hash invalidation atomic with each append and knowledge-model edit.
A **step evidence token** is counted once per §2 step: `{step_id, sense_id,
item_id, outcome, feedback_delivered}` plus the deterministic verifier.
`item_id` is the atom's immutable identity anchor; `feedback_delivered` is
mandatory or §1's failure contingency silently over-penalises a corrected
failure. A nullable **error category** names a failure's kind from a finite
Professor-owned behavioural vocabulary (no free text, no cognitive-state
labels): the Technician derives structure-visible kinds mechanically, the
Docent annotates observational kinds. Raw formative text is never stored
(§3 material-as-data). Retention keys to the purpose: step evidence
and substitution records live to course end or sense retirement, whichever
first; every write carries a **retention class** the store enforces at the
write boundary, so formative records never inherit exam retention on the
shared substrate; a `{student, item, sense}` re-offer counter with a
Professor-set ceiling forces item diversity. The formative read path carries
a proportionate floor, not the exam's hash chain: monotonic step ordering, a
`version_token` the Docent validates before acting, and a per-step count-once
checksum. The write-boundary acceptance contract for these records is the
`technician-write-gates` annex; the read-path (`version_token`) contract is the
`technician-read-path` annex; the retention-dynamics and lifecycle contract
(computation, purge, retired-identifier horizon, calibration boundaries) is the
`technician-retention-dynamics` annex; the calibration-telemetry mechanism
(signals, on-demand placement, aggregate lifecycle, operator validation
slice) is the `calibration-telemetry` annex; the behavioural-error vocabulary
governance (certification criterion, cap, inertness, lifecycle) is the
`professor-vocabulary` annex. The contract-level composition shell over
these annexes (component shell, invocation contract, journal composition,
two-channel audit output) is the `technician-contract`; the Docent control-skill pedagogy norms are the `docent-control-pedagogy` annex; the Docent render→Student segment invariants are the `docent-render-closure` annex.

