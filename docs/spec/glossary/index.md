# Glossary
id: glossary
Version: 0.17.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/glossary.changes.md

Canonical domain terms of the ai_tutor project. The English form is
authoritative; Russian renderings follow the glossary's parenthesized
equivalents (normative entry grammar, documentation-rules Glossary
Management). The retired RU mirror lives at `docs/archive/ru-legacy/`
(observational history, not authority).

## 1. Knowledge

- **sense** (смысл) — Information containing elements and connections
  between them that fits into the working memory of a human brain.
- **concept** (понятие) — A unit of knowledge uniting several senses of
  one entity, denoted in language by a term.
- **term** (термин) — A word by which a concept is denoted in language.
- **hazardous term** (опасный термин) — A term the Professor has marked
  because its everyday word-sense diverges from its term-sense, so using
  the everyday word in its place risks a misconception; the Docent must
  not substitute a plain everyday description for such a term. See:
  `knowledge-model` §1, `learning-process` §1.
- **name** (имя) — A unique identifier of an atom, a term or a sense
  within a course.

## 2. Learning material structure

- **atom** (атом) — The minimal unit of learning material: a definition,
  an example or an assignment.
- **definition** (определение) — An atom that introduces a term and the
  main sense of a concept.
- **example** (пример) — An atom that illustrates the use of a term.
- **assignment** (задание) — An atom that asks the Student to perform
  practical work to consolidate or check a sense.
- **topic** (тема) — A section of a lecture containing several segments.
- **segment** (сегмент) — A part of a topic: a group of atoms, one
  portion of new material at an explanation step.
- **lecture** (лекция) — A file of learning material; the top level of
  the material hierarchy, consisting of topics.
- **item bank** (банк заданий) — The curated set of exam tickets whose
  content was covered in the main course; supplements Docent-generated
  items beyond the Exam. See: `item-bank` §2.
- **ticket** (билет) — One exam question (or question cluster) in the item
  bank; the unit drawn into an attempt. See: `item-bank` §2, §4.
- **announced set** (анонсированный набор) — The full bank question list
  published in the pre-session notice (`exam` §3); distinct from the drawn
  subset an attempt actually covers. See: `item-bank` §4.

Material hierarchy: lecture → topic → segment → atom.

## 3. Links

- **link** (связь) — A directed reference from one atom to another,
  expressing a sense dependency between them.
- **refines** (уточняет) — A directed link type (связь «уточнения») by
  which a new concept (denoted by a new term) is introduced by adding a
  refining sense to the source concept.
- **extends** (расширяет) — A directed link type (связь «расширения») by
  which a new sense (with its own unique name in the name space) is
  added to an existing concept without introducing a new term.
- **requires** (опирается) — A directed link type (связь «опора»)
  indicating that understanding a definition requires prior
  understanding of the target term (concept).

## 4. Learning process

- **progress** (прогресс) — The recorded state of a Student's command of
  each sense, tracked over time with account of memory dynamics; its
  per-sense value is the retention level.
- **retention level** (уровень запоминания) — The single continuous
  per-sense quantity held by a Student for a sense: how firmly it is
  consolidated. Raised by the Docent's explanation, by successful tests
  and assignments, and by use as a building block of an explanation
  (secondary, capped); lowered by repeated unrecovered failures and by
  decay over time. A Student-invisible value, readable by the Professor
  and used by the Docent as operational input. See: `learning-process` §1.
- **familiar** (знакомый, о смысле) — A derived predicate on a sense, not
  a stored quantity: its retention level exceeds the familiarity
  threshold. See: `learning-process` §1.
- **lesson** (занятие) — A continuous stretch of the learning process
  during which the Student studies a given volume of material; consists
  of a sequence of steps.
- **step** (шаг) — The minimal unit of the learning process, within
  which progress events are recorded once.
- **step evidence token** (доказательство шага) — The atomic
  progress-bearing record counted once per step: `{step_id, sense_id,
  item_id, outcome, feedback_delivered}` plus the deterministic verifier. The
  sole stored unit of learning-process evidence; the Technician recomputes
  the retention level from tokens. See: `learning-process` §4.
- **error category** (категория ошибки) — A nullable field on a step evidence
  token naming the kind of a failed attempt from a finite Professor-owned
  behavioural vocabulary; no free text, no cognitive-state labels. See:
  `learning-process` §4; vocabulary governance (certification, cap, inertness,
  lifecycle): `professor-vocabulary`.
- **retention class** (класс хранения) — A mandatory write-time annotation on
  each learning-process record driving its purge lifecycle, enforced at the
  write boundary so formative records never inherit exam retention. See:
  `learning-process` §4.
- **brief review** (краткое повторение) — A mandatory non-punitive
  re-presentation of a decayed prerequisite before forward progress, executed
  as an internal sub-step of the enclosing step and mechanically excluded
  from step evidence. See: `learning-process` §1, `docent-explain` §3.
- **purpose flag** (флаг назначения) — Ephemeral announcement-time
  classification marking a brief-review sub-step inside the enclosing step's
  step_id space, so the Technician rejects its evidence tokens; never
  Student-visible. See: `docent-explain` §3.
- **explain-farming bound** (ограничение накрутки объяснений) — The rule
  that an explanation step earns the refresh increment only when it advances
  understanding, enforced as a conjunction of activation-trace novelty,
  structural delta and the diminishing-refresh invariant. See:
  `learning-process` §1, `docent-explain` §4.
- **Docent mode** (режим Доцента) — The envelope of a lesson, fixed at
  its start and binding every step of it: study, repetition or
  consultation; the mode selects the explanation core and the grade
  policy. See: `learning-process` §3.
- **diagnostic** (диагностический срез) — A terminal pre-course session
  type, not a study mode: one pass with no grade, outputting a starting
  retention profile for routing. See: `learning-process` §3.
- **open explanation core** (открытый контур объяснения) — The
  explanation dispatch used by the Docent during Consultation, which
  suspends the familiarity gate only; substitution recording, deferred
  disclosure and the hazardous-term ban still apply. See:
  `learning-process` §3.
- **calibration telemetry** (калибровочная телеметрия) — A read-only
  consumer of derived learning-process state serving per-student adaptation
  (spacing and practice-switch only) and cross-student aggregate statistics;
  it never writes the canonical inventory, and its aggregates live and die
  with the course. See `technician-retention-dynamics`
  (Calibration telemetry boundaries); mechanism: `calibration-telemetry`.

## 5. Roles

- **Professor** (Профессор) — A human who sets the teaching concept and
  methodology and the core content of the course; the authority over
  the curriculum; may intervene at any point.
- **Docent** (Доцент) — An AI agent that acts as the teacher during study:
  explains, forms assignments and checks, controls mastery and adjusts
  the program under the Professor's oversight.
- **Examiner** (Экзаменатор) — An AI agent that administers the Exam:
  presents items, records responses verbatim, asks clarifying questions
  and records closures; it does not teach and keeps the teaching/grading
  separation from the Docent. See: `exam` §2.
- **Assistant** (Ассистент) — An AI agent that helps the Professor prepare
  materials: drafts of definitions, examples and assignments, an
  approximate study order. In authoring it performs all non-algorithmizable
  work and never writes material files directly. See: `material-authoring`.
- **Technician** (Лаборант) — Software that performs well-algorithmizable
  tasks in aid of the Assistant and the Docent; in authoring it is the sole
  writer of material files. See: `material-authoring`.
- **authoring mode** (режим создания материалов) — The provenance class of
  a material-authoring run: mode A, from scratch step by step with the
  Professor; mode B, derived from the materials of an already existing
  course, requiring pre-merge link closure and namespace clash detection.
  Both share the invariants of `material-authoring` §4; each is
  detailized in its own Council session. See: `material-authoring`.

## 6. Projects and participants

- **Core Project** (Проект ядра) — Also «Ядро» / Core: the repository and
  the set of artifacts that define the teaching methodology and the
  learning tools.
- **Learning Project** (Учебный проект) — The target project (the
  course working directory) into which Core components are deployed
  and in which learning materials and Student progress data are stored.
- **Student** (Студент) — A human who studies the learning materials of
  a course; the subject for whom progress is recorded.
