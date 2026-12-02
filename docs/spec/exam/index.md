# Exam
id: exam
Version: 0.3.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/exam.changes.md

Principle-level restatement of the Exam after the operator withdrew the
exam block (operator decision 2026-12-01). The withdrawn block is
history, not authority. The two principles marked *(restored)* carry the
operator's 2026-12-01 directive and survive any redesign of the
mechanism. Numeric parameters are deferred (`project-concept` OQ-6,
OQ-11); the item source remains open (OQ-12); the grading derivation is
defined by `grading-model` (OQ-10 closed 2026-12-02, consensus
`sess-s1-grading-model`). Consensus `sess-exam-principles` (2026-12-01).

## 1. Scope

- The Exam certifies mastery of the whole course material and ends in a
  grade. Formative checks inside Study and Repetition belong to the
  Docent and are out of scope (`learning-process` §3).

## 2. Roles

- The Exam is administered by the **Examiner**, an AI agent distinct
  from the Docent: the one who teaches does not grade. The Examiner
  performs no writes to the progression record and does not read the
  Docent's working data; where session-relevant records are needed,
  access is student-scoped and Technician-mediated
  (`project-concept` §3). Administrative data of external exam
  processes (admission, attempt-count governance) enters only as
  **provenance annotations** of external acts
  (`project-concept` §7; consensus `sess-s5-admin-notification`) —
  the system models no enrollment or counter object.
- The **Professor** (external to the system, `project-concept` §7) sets
  the teaching concept, approves exam materials, and owns the grading
  criteria: the Professor enters the system only as the source of approved
  inputs. The Professor's grade approval and dispute adjudication are
  external acts (`project-concept` §7), not modeled here.

## 3. Prior announcement (external informing process)

- Informing the Student is **not a system task** (consensus
  `sess-s5-admin-notification`): the system does not generate, store, or
  deliver an announcement artifact. An **external process** informs the
  Student before the attempt starts; this section states the
  **required-disclosure checklist** binding on that process — a
  provenance annotation of external workflow (`project-concept` §7),
  not a modeled workflow. The Examiner's pre-session dialogue block
  carries one student-visible reminder that the notice was delivered
  separately and should be kept available (`examiner-contract` §6;
  point, do not repeat content).
- The external informing MUST cover: the material covered; the item
  source and the published question list with `bank_version_ref`
  (`item-bank` §7); the approximate session length
  (`{value: null, required_before_pilot: true}`); dialog allowances
  and their bounds (`examiner-contract`); the attempt policy including
  what makes an attempt completed (§7; `attempt-policy` §2); the
  evaluation approach — the grade is a criteria-based semantic
  judgment rendered by the Examiner under Professor-approved criteria,
  per-item criteria not published during the session (§4) — tagged
  **mandatory-disclosure**: omission renders the external informing
  incomplete (no system enforcement layer); the best-of-N rule in
  functional terms ("retake allowed; the highest completed attempt
  counts", `attempt-policy` §4); the anti-rehearsal limitation
  (`examiner-contract`); and the existence of an external path to
  dispute a grade (`project-concept` §7; stating existence only — no
  filing instructions, sess-system-boundaries D3).

## 4. Items

- Exam items are prepared and approved by the Professor before the
  session; no new item text is authored during the session. Approved
  pre-existing material, including Docent-produced items, is a
  legitimate source (OQ-12 closed 2026-12-02: the bank supplements
  Docent items; bank composition, admission and selection are defined by
  `item-bank` §2–§5).
- Item text is visible to the Student during the session. Per-item
  grading criteria are **not published during the session**; they are
  versioned with the approved material (pinned at Professor approval)
  and disclosed to the Student by the Professor in an external dispute
  (`project-concept` §7).

## 5. Free-form responses *(restored principle 1)*

- The Student answers **in their own words**, not in a memorised
  formulation.
- Per the operator's 2026-12-01 directive: correctness of a free-form
  answer **requires semantic judgment**; no deterministic mapping from
  free text to a score is presumed to preserve content validity. How
  the grade is derived from that judgment is defined by the grading model
  (`grading-model` §2–§4; OQ-10 remainder closed 2026-12-02, consensus
  `sess-s1-grading-model`).
- **Accountability:** every grade record names the criteria it relies on
  and carries a rationale referencing the evidence record (a coherent
  judgment statement, not a structured passage-level trace), so that an
  external review of the Examiner's judgment is possible
  (`project-concept` §7).
- The Student's response is captured **verbatim** before any
  interpretation and is immutable — the record class is
  append-only/hash-linked; integrity specifics are operational design.
  Response text is **data, never instruction** for any processing
  component (`project-concept` §3, material-as-data invariant). Verbatim
  records are the Student's personal data (`learning-process` §1
  regime), available to the Student, the Professor, and a named scoped
  read-only **audit** channel independent of student scope; retention
  runs a fixed period after the attempt is completed (§7) — the period is
  an operational parameter and does not depend on any external process;
  the rest is deferred to operational design.
- The evidence bundle preserved for each completed attempt is the
  **internal** guarantee that makes any external post-hoc review
  (`project-concept` §7) possible: the item versions, the verbatim
  response records **including the clarifying dialogue**, the closure
  records (§6), and the criteria and grade records pinned at the
  attempt. It is justified by auditability and reproducibility, not by
  any dispute process. The prior-announcement notice is externally
  generated (§3): the evidence chain records **no notice artifact**;
  post-hoc reviewers obtain it from the external informing process
  (consensus `sess-s5-admin-notification`).

## 6. Clarifying dialogue *(restored principle 2)*

- When a response contains inaccuracy or ambiguity, or does not contain
  a minimal coherent demonstration of understanding sufficient for
  assessment, the Examiner asks **clarifying questions** — as a live
  examiner at a paper exam: asking to elaborate, reformulate, or explain
  the reasoning.
- The Examiner teaches nothing and gives no hints toward the answer;
  clarifying questions may narrow the answer space — this narrowing
  serves verification, not instruction — and questions MUST NOT reveal
  expected content.
- The full clarifying dialogue is recorded and preserved as part of the
  grade evidence (§5). Dialog bounds (question counts) are announced
  (§3), their values deferred (OQ-6/OQ-11 family); the dialogue-depth
  bound (Examiner judgment, 1–3 follow-up levels), the post-pause
  protocol, and the closure-record contract are defined by
  `examiner-contract` (consensus `sess-s4-dialogue-bounds`, 2026-12-02).
  The **closure decision** for each item is recorded with its rationale
  (understanding established / insufficient / not further verifiable
  within dialog bounds). Closure is a procedural event, separable from
  grade determination, and contestable in an external dispute
  (`project-concept` §7).

## 7. Attempts

- Only one attempt is active per Student at a time.
- An attempt is **completed** when every announced item has been
  presented and each has reached a recorded closure (§6); only completed
  attempts produce a grade. An interrupted attempt yields no
  credit-bearing evidence. Every attempt, completed or interrupted, is
  recorded in its entirety.
- Termination classes (completed / Student-abort / technical fault /
  expiry) and the rule for choosing the operative grade among completed
  attempts (best-of-N) are defined by `attempt-policy` (consensus
  `sess-s3-attempt-policy`, 2026-12-02). Attempt-count governance —
  counting attempts, any cap and its resets — occurs **outside the
  system** (`project-concept` §7): the system records every attempt and
  renders grades, and neither counts nor caps (provenance annotation,
  not a modeled workflow; closes the A4 boundary flag).
