# Glossary
id: glossary
Version: 0.10.0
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
- **Docent mode** (режим Доцента) — The envelope of a lesson, fixed at
  its start and binding every step of it: study, repetition or
  consultation; the mode selects the explanation core and the grade
  policy. The Exam is not a Docent mode: it is a session type
  administered by the Examiner. See: `learning-process` §3.
- **diagnostic** (диагностический срез) — A terminal pre-course session
  type, not a study mode: one pass with no grade, outputting a starting
  retention profile for routing. See: `learning-process` §3.
- **open explanation core** (открытый контур объяснения) — The
  explanation dispatch used by the Examiner during the Exam and by the
  Docent during Consultation, which suspends the familiarity gate only;
  substitution recording, deferred disclosure and the hazardous-term ban
  still apply. See: `learning-process` §3.
- **exam item bank** (банк экзаменационных заданий) — The
  Professor-approved pool of items from which Exam questions are drawn;
  the teaching Docent authors no exam items live. See: `learning-process`
  §3, `exam-mode` §2.
- **Professor's rubric** (рубрика Профессора) — The typed structured
  Professor artifact mapping each sense to its evaluation criteria; the
  rubric engine aggregates criterion verdicts into the grade mechanically
  over the recorded evidence. See: `exam-mode` §3.
- **verbatim capture** (дословная запись ответа) — The immutable recording
  of a Student's response as a step sub-record before any interpretation;
  the sole answer input to Exam grading under the containment contract.
  See: `exam-mode` §3.
- **criterion verdict record** (запись вердикта по критерию) — The
  structured assessor output per rubric criterion for an assignment-type
  item: `{criteria_id, verdict ∈ {pass, partial, fail}, reference}`, the
  reference being a verbatim excerpt of the Student's answer; the rubric
  engine aggregates verdicts mechanically. See: `exam-mode` §3.
- **assessor** (оценщик) — The bounded AI component run by the Examiner
  during assignment-type grading: it receives only the verbatim record
  and the rubric engine's criterion-coverage report and emits criterion
  verdict records plus a bounded summary; it does not compute the grade,
  which the rubric engine aggregates mechanically. See: `exam-mode` §3.
- **auditable reproducibility chain** (цепочка аудируемой
  воспроизводимости) — The five-element hash-bound evidence unit for an
  AI-assessed grade: frozen rubric version, locked assessor configuration,
  verbatim records, structured assessor output, and the binding hash;
  reproducibility of AI-mediated decisions is auditable derivation, never
  a recomputation promise. See: `exam-mode` §3.
- **clarification probe** (уточняющий вопрос) — A template-selected
  metacognitive question the Examiner asks on an incomplete or imprecise
  answer, slots filled only with the Student's own terms, clamped to the
  item's probe_scope and scanned by the runtime lexical filter; it probes
  understanding without teaching. See: `exam-dialogue` §2.
- **await-clarification** (ожидание уточнения) — The enumerated child
  state of the Exam examine phase hosting clarification and
  contradiction-probe rounds under syntactic turn caps; topologically
  binary with the two-phase rhythm, forensically enumerated in the
  dispatch log. See: `exam-dialogue` §1.
- **evidence ledger** (журнал свидетельств, intra-session) — The
  Technician-maintained, sense-keyed, append-only ledger of senses
  demonstrated during one attempt, confined to that attempt; assessor
  input for cross-answer grading and the basis of mechanical rubric
  deduplication. See: `exam-dialogue` §3.
- **novel-evidence flag** (признак нового свидетельства) — The per-criterion
  assessor output stating whether an answer added genuinely new
  demonstration of a sense already recorded in the evidence ledger; the
  rubric engine deduplicates mechanically through the frozen formula.
  See: `exam-dialogue` §3.
- **contradiction signal** (сигнал противоречия) — The structured output of
  the deterministic Technician pass comparing overlapping senses across
  an attempt's verbatim records; the only lawful trigger of a
  contradiction probe, with confidence thresholds versioned in the
  Professor's rubric. See: `exam-dialogue` §3.

## 5. Roles

- **Professor** (Профессор) — A human who sets the teaching concept and
  methodology and the core content of the course; the authority over
  the curriculum; may intervene at any point.
- **Docent** (Доцент) — An AI agent that acts as the teacher during study:
  explains, forms assignments and checks, controls mastery and adjusts
  the program under the Professor's oversight. Does not administer or
  grade the Exam.
- **Examiner** (Экзаменатор) — An AI agent that proctors the Exam session
  and adjudicates Student answers against the Professor's rubric through a
  bounded assessment step; it does not teach and shares no state with the
  teaching Docent. See: `project-concept` §3, `exam-mode` §3–§6.
- **Assistant** (Ассистент) — An AI agent that helps the Professor prepare
  materials: drafts of definitions, examples and assignments, an
  approximate study order.
- **Technician** (Лаборант) — Software that performs well-algorithmizable
  tasks in aid of the Assistant and the Docent.

## 6. Projects and participants

- **Core Project** (Проект ядра) — Also «Ядро» / Core: the repository and
  the set of artifacts that define the teaching methodology and the
  learning tools.
- **Learning Project** (Учебный проект) — The target project (the
  course working directory) into which Core components are deployed
  and in which learning materials and Student progress data are stored.
- **Student** (Студент) — A human who studies the learning materials of
  a course; the subject for whom progress is recorded.
