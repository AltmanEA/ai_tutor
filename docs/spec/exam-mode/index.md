# Exam Mode
id: exam-mode
Version: 0.3.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/exam-mode.changes.md

The Exam session: a summative check over the whole course material
producing a grade, administered by the **Examiner** (a role distinct from
the Docent, `project-concept` §3). Specified at idea level by Council
sessions `sess-exam-spec` and `sess-examiner-role` (2026-12-01),
extending `learning-process` §3; the boundaries fixed by
`sess-docent-modes` are inherited, not restated. Numeric parameters
(thresholds, windows, weights, selection magnitudes) stay deferred
(`project-concept` OQ-6, OQ-11).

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
  not a runtime condition; the Exam never falls back to ad hoc Examiner
  judgment for uncovered senses.

## 2. Item Bank

- The bank is an artifact **referencing existing material** (atoms and
  senses by identity, `knowledge-model` / `material-format`); items are
  not re-authored atoms.
- **Item fields:** checked senses (references to sense identifiers); type
  (question | assignment); expected-answer criteria as **structured
  fields** (required operations, accepted equivalence classes — never free
  prose, so criteria never enter the verifier as natural-language
  instruction); prerequisite-dependency tags; provenance; a
  **material-version stamp** taken at Professor approval, pinning the
  referenced identities against later material evolution; and
  **`probe_scope`** (`⊆ checked_senses`, `exam-dialogue` §2).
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
  it cannot be applied mechanically.
- **Hybrid two-path grading** (consensus `sess-examiner-role`): correctness
  of a free-form answer is an irreducible semantic judgment; a mechanical
  mapping from free text to a score cannot preserve content validity. The
  item type selects the path, and both paths persist one grade-record
  schema (`score`, `criteria_refs`, `verdicts`, `rationale`) over the
  verbatim record:
  - **Question-type items** (recall/recognition) — deterministic path: the
    rubric engine matches the verbatim record against the structured
    equivalence classes and scores directly; no AI judgment.
  - **Assignment-type items** (applied use) — bounded-assessor path: a
    constrained AI assessor, run by the Examiner, receives only the rubric
    engine's deterministic **criterion-coverage report** plus the
    **verbatim response**, and emits **per-criterion verdicts**
    (`{criteria_id, verdict ∈ {pass, partial, fail}, reference}` where
    `reference` is a verbatim excerpt or `N/A`) plus a `summary` bounded
    to ≤200 characters (the brief reasoning note, also the exam-telemetry
    channel). The assessor does **not** compute the score: the rubric
    engine aggregates the verdicts into the grade mechanically per the
    frozen rubric. Judgment is isolated in one bounded, logged step; the
    rubric's mechanical role is preserved. Scoring is **analytic** per
    rubric dimension (≤5 dimensions), single-rater with **gold-anchor
    calibration** (≥3 anchor responses per dimension; anchor drift or a
    material-version change triggers recalibration or exception routing;
    magnitudes deferred).
- **Assessor containment contract** (the assessor that reads raw Student
  text): (i) the Student's response is captured **verbatim** as an
  immutable step sub-record before any interpretation; (ii) the assessor
  runs with strict capability limits — no network, no filesystem writes
  beyond the append-only audit journal, **no tool-use or function-calling**
  — and its output is **validated against a JSON schema before persistence**
  (invalid output is rejected and flagged, never silently accepted); (iii)
  the assessor's system prompt enforces that Student answer text is
  **data, never instruction** (the material-as-data invariant of
  `project-concept` §3 extended across the grading pipeline); the assessor
  reads only structured rubric fields and verbatim text; (iv) every
  assessor invocation is logged to the step audit journal with its
  locked-configuration identifiers; (v) the grade is the rubric engine's
  mechanical aggregation over the verbatim record and the assessor's
  verdicts only — the Examiner interfaces and records, it does not
  adjudicate by free judgment (`project-concept` OQ-10 answered this way).
- **Intra-session evidence ledger** (consensus `sess-examiner-dialogue`): a
  Technician sense-keyed ledger drives cross-answer grading —
  `exam-dialogue` §3.
- **Reproducibility chain:** reproducibility of an AI-assessed grade means
  **auditable derivation**, not bit-identical recomputation. The chain
  binds five elements into an atomic evidence unit (hash-linked; for
  dialogue items a per-item hash tree, one aggregate assessor invocation
  and one config snapshot — `exam-dialogue` §1): (a) the
  frozen rubric version, (b) the locked assessor configuration (model
  version, temperature=0, seed, frozen prompt/skill version, JSON-schema
  constraint), (c) the verbatim records, (d) the structured assessor
  output, and (e) the hash linking (a)–(d). The tamper-evidence mechanism
  for the hash is deferred to operational design (inherit `exam-mode` §5
  append-only invariant). AI-assisted verification of answer correctness is
  retained and made auditable rather than eliminated; the same chain yields
  the same recorded grade, and re-running the model is not the criterion.

## 4. Step Phases and Questioning

- The **Examiner** proctors the Exam session and speaks to the Student
  during the exam: it emits items and receives responses. The teaching
  Docent takes no part in the session.
- Exam step phases: **item request → emission → await → response
  captured → post-factum explanation**. The phase lock is enforced at
  engine dispatch in the Exam session-envelope binding
  (`learning-process` §3), not a behavioral convention. The rhythm is
  topologically two-phase {examine | explain}; the dialogue child state
  **await-clarification** extends examine — human-examiner dialogue
  (clarifying questions, cross-answer grading, contradiction probing;
  operator decision `sess-examiner-dialogue`): `exam-dialogue` §1–§3.
- During `await-explain` and `await-clarification` the Examiner
  produces no explanatory output. The escape channel of
  `learning-process` §3 is **vacuous in the Exam**: substantive
  conceptual questions are prohibited (operator amendment to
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

- **Pre-exam announcement.** Before the session locks, the entry consent
  (`learning-process` §3) announces the exam rules in advance: summative
  whole-course scope; sampling from the Professor-approved bank; no
  substantive questions during the exam (wording clarifications allowed);
  the viva voce dialogue and its observable-experience-only disclosure
  boundary (`exam-dialogue` §4);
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

- **Grader is not the teacher**: enforced **structurally** — the Exam is
  administered by the **Examiner**, a role distinct from the teaching
  Docent (`project-concept` §3), with its own system prompt and skill, no
  shared state with the teaching context, and all Exam audit records
  carrying the `origin_examiner` origin; within the session the §3
  containment contract further bounds the assessment step.
- **Consultation between attempts stays open** (operator decision): the
  arbitrage risk (targeted gap-closing against the sampling distribution)
  is accepted at idea level; the step audit journal provides
  detectability.
- **Provenance disclosure** to the Student: the senses and items
  encountered in this attempt, the count of verified interactions, the
  whole-course certification claim, per-attempt independence, and the
  **grading method** — mechanical rubric matching for question-type items,
  bounded AI-assisted judgment for constructed responses, per-item verdict
  records captured and auditable (consensus `sess-examiner-role`), with
  dialogue items graded over the complete `response_history` exchange
  (probe rounds and contradiction flags per item,
  `sess-examiner-dialogue`). The
  Student sees criteria references plus one narrative summary line per
  item; the full per-criterion verdict mapping is audit-trail material for
  the Professor, which makes the out-of-system appeal evidence-backed.
  Never disclosed: the selection algorithm, weights, cross-attempt
  coverage guarantees, and answer criteria during the exam.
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

- `learning-process` §3 — Exam session envelope, open explanation core,
  abort, entry consent; this document specializes the Exam entry.
- `project-concept` §3 roles and oversight (Examiner); §6
  OQ-6/OQ-10/OQ-11/OQ-12.
- `knowledge-model` §1–§4 — senses, atoms, `requires` topology;
  `material-format` — referenced atom identities.
- `glossary` — Exam-mode terms (rubric, verbatim capture, item bank,
  examiner, criterion verdict, auditable reproducibility chain).
- `exam-dialogue` — interactive dialogue layer (clarification probes,
  await-clarification, evidence ledger, contradiction dialogue).
