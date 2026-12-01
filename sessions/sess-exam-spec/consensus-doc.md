# Consensus Document — Exam Mode Specification

- **Session:** sess-exam-spec
- **Date:** 2026-12-01
- **Engine:** v2.0.0 (fallback), Complex classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist (Extended, operator-approved)
- **Verdict:** Conditionally resolved (all roles stance support, status
  concerns → reservations recorded; operator adjudicated D1–D4 at Phase 4)
- **Brief:** v2 (CA-3: 5 operator answers merged) + Phase-4 operator rulings
  (D1′:B, D2:A, D3:A, D4:A with pre-exam disclosure)

## Decision

### 1. Coverage model: validity lives in the bank (SUBJ-001)
- Content validity is a property of the **approved item bank**, not of a
  session's drawn sample. The bank must represent the whole course; a session
  draws a sample from it; the grade certifies **whole-course mastery**
  (operator CA-3 Q1).
- **Bank-composition invariants**, verified at Professor approval (structural,
  no numbers): (a) the bank contains **both item types** — question-type and
  assignment-type (each demonstrates a distinct dimension of sense mastery:
  recall/recognition vs applied use); (b) every item tags its prerequisite
  dependencies; selection validates coverage of prerequisite clusters via the
  `requires` topology (no concept chain is fully bypassable).
- Interleaving principle (conceptual distance between successive items) is
  **accepted at idea level, mechanism deferred** to the bank-selection
  algorithm specification.

### 2. Questioning during the Exam (SUBJ-001, SUBJ-004) — operator ruling
- **Substantive (conceptual) questions are prohibited during the Exam.** The
  escape channel of `learning-process` §3 is **vacuous in Exam**: no
  explanation of material is produced at any point between question emission
  and response capture. This is an **operator amendment** to the
  sess-docent-modes §6 escape rule (previously: filtered escape in Exam); the
  active-exam-scope filter is no longer needed in Exam and the
  interleaving-attack vector (R&S) is closed by prohibition.
- **Task-wording clarifications are permitted**: re-stating the task
  formulation ("what is asked", "may I answer with code"), since task text is
  visible to the Student (operator: the bank, like a paper exam, is not hidden
  from students). Permissible output: reformulation of the item's own text
  only — **no explanatory content**. Each clarification is logged to the step
  audit journal.
- **Expected-answer criteria (equivalence classes, rubric criteria) are not
  disclosed during the exam** (operator confirmed boundary).

### 3. Item bank (SUBJ-002)
- **Form:** a new artifact **referencing existing material** (atoms/senses by
  identity, `knowledge-model`/`material-format`), not re-authored atoms
  (operator CA-3 Q4).
- **Item fields:** checked senses (references to sense identifiers), type
  (question | assignment), expected-answer criteria **as structured fields**
  (required operations, accepted equivalence classes — never free prose:
  removes the natural-language injection surface into the AI verifier),
  prerequisite-dependency tags, provenance, **material-version stamp** taken
  at Professor approval (protects reference identity against later material
  evolution).
- **Lifecycle / approval:** items are not authored live by the teaching
  Docent (established); drafts may be prepared by the Assistant under the
  Professor's direction (`project-concept` §3); the Professor approves items
  for correctness, coverage, type balance, and criteria structure. Approval
  is versioned alongside the bank and material revision.
- **OQ-12 answer (idea level): the bank supplements, does not replace.** The
  bank is the exclusive item source for **Exam**; Docent-generated formative
  items inside Study/Repetition remain legitimate (per sess-docent-modes),
  with success still verified deterministically (BLG-sess-ret-1 channel;
  see §4).

### 4. Rubric, deterministic derivation, containment contract (SUBJ-003)
- **Rubric:** a **typed structured Professor artifact** — sense → evaluation
  criteria — machine-readable, versioned in the shared namespace alongside the
  bank. Natural-language rubrics violate the determinism invariant and are
  excluded at idea level.
- **Containment contract** (Architect critical + R&S convergence), applied at
  each graded step: (i) the Student's response is captured **verbatim** as an
  immutable step sub-record before any interpretation; (ii) the Docent's
  interpretation of practical-task answers, if any, is recorded as a
  **separately labeled audit field** — never an input to grading; (iii)
  grading is a **mechanical criterion lookup by the rubric engine (Technician
  responsibility) against the verbatim record only** (CA-3 Q3a hybrid
  preserved: the Docent interfaces and records, it does not adjudicate).
- **Reproducibility chain** (CA-3 Q3b: no-AI recomputation impossible ⇒ the
  AI-assisted verification is itself auditable): frozen rubric version + item
  identifiers + verbatim records + verification records carrying the
  verifier-contract/model version and inputs. Same chain ⇒ same grade.
- **Coverage gap:** an unrepresented sense is a **bank-approval defect**
  (§1 invariants) caught at approval, not a runtime condition; the Exam never
  falls back to Docent judgment for uncovered senses.

### 5. Skill contract: phases of an Exam step (SUBJ-004)
- Phases: **item request → emission → await → `response_captured` →
  post-factum explanation**. The phase lock is a **two-state machine
  {emit | await_explain} enforced at engine dispatch** in the mode-registry
  binding — not a behavioral suggestion.
- During `await_explain`: no explanatory output; only §2 wordings
  (task-text reformulation, logged).
- The open core's surviving invariants apply verbatim in post-factum
  explanations: substitution recording, deferred disclosure, hazardous-term
  ban (established).
- Post-factum explanation for an item becomes available only after that
  item's `response_captured`.

### 6. Session protocol (SUBJ-005)
- **Pre-exam announcement (operator D4):** before locking, the entry consent
  announces the **exam rules in advance**: summative whole-course scope,
  sampling from the Professor-approved (visible) bank, no substantive
  questions during the exam (wording clarifications allowed), per-attempt
  independence, and the **appeal posture — grade disputes are handled with
  the Professor outside this system** (constative phrasing; establishes no
  in-system procedure; CA-3 Q5 keeps appeal out of scope).
- **Repeat attempts:** each Exam is a fully **independent session** (CA-3
  Q2): fresh draw per attempt (isolation: prior attempt's item sequence is
  not reused in a new draw); **scores do not combine across attempts** —
  each attempt certifies independently (the latest completed attempt is the
  current certification record).
- **Abort:** partial progress earns no evidence (established); the abort is
  logged to the step audit journal.
- **Evidence store is append-only across attempts** at invariant level
  (prior attempts' records cannot be overwritten or pruned by a new attempt);
  tamper-evidence **mechanism** (hash chains etc.) deferred to operational
  design (Architect counter: below idea level, Maximum simplicity).
- **Framing:** repeats are narrated as fresh opportunities (gain-framed),
  never as penalty history; exact phrasing is a UX deliverable.

### 7. Integrity and certification scope (SUBJ-006)
- **Grader ≠ teacher** holds within the session via the §4 containment
  contract: the Docent controls no adjudication input beyond verbatim capture.
- **Injection defense boundary:** the AI verifier reads **only structured
  item fields + verbatim Student text**; free-text criteria are excluded from
  the bank schema (§3).
- **Consultation arbitration between attempts is accepted at idea level**
  (operator D2:A): Consultation stays open; the step audit journal
  (consultation logs) provides detectability; **BLG-sess-doc-1 remains open**
  as the carrier. No cooling period, no mode-lock guard introduced.
- **Provenance disclosure** (operator D3:A): the Student is told — the
  senses/items encountered **in this attempt**, the count of verified
  interactions, the whole-course certification claim, and per-attempt
  independence. Never disclosed: selection algorithm, weights, cross-attempt
  coverage guarantees, answer criteria during the exam.
- **The Exam is entitled to certify:** whole-course mastery of the course
  material (per CA-3 Q1), reproducible from the §4 chain. **It is not
  entitled to:** serve as placement (Diagnostic's role), expose or certify
  per-sense retention levels (Student-invisible invariant), or certify
  anything not present in the recorded evidence.

### 8. Independent students and the Diagnostic (SUBJ-007)
- **No entry gate**: any Student may take the Exam; absence of progress
  history is a normal state for the Exam (scope ignores retention levels —
  established; the Exam reads levels for no grading purpose).
- **Anti-substitution by framing, not gating:** the pre-exam announcement
  distinguishes semantics — "the Exam certifies mastery of the full course;
  for a starting-point profile before study, use the Diagnostic" — no stigma
  for self-learners (HCD+LS convergence).

## Subjects with outcomes
- SUBJ-001 agreed · SUBJ-002 agreed · SUBJ-003 agreed · SUBJ-004 agreed ·
  SUBJ-005 agreed · SUBJ-006 conditionally agreed (arbitrage accepted at
  idea level, R-5) · SUBJ-007 agreed.

## Reservations
- R-1 (Architect): cross-session tamper-evidence kept at invariant level
  only; cryptographic mechanism deferred to operational design.
- R-2 (R&S): wording-clarification permission is bounded strictly to
  reformulation of the item's own text; every clarification logged; residual
  drift risk policed by audit, accepted at idea level.
- R-3 (Learning Scientist): interleaving mechanism (conceptual-distance
  enforcement) deferred to the selection-algorithm spec; principle recorded.
- R-4 (HCD): announcement and framing phrasing is a UX deliverable; the
  *pre-exam* disclosure requirement itself is architectural and binding.
- R-5 (R&S): consultation-arbitrage between attempts remains exploitable;
  carried by open BLG-sess-doc-1.

## Open questions
- No new **architectural** open questions (session goal met). Deferred to
  format/parameter level:
  - Rubric composition: one rubric per course vs composable bank-level
    rubrics — rubric-format spec session (Architect OQ1).
  - Where verifier-contract/model version is stored (alongside evidence vs
    separate audit artifact) — format-level.
  - Bank-selection algorithm (ordering, distance, coverage validation
    mechanics) — deferred; magnitudes stay OQ-6/OQ-11.

## Task Findings
- [critical→resolved] Hybrid grading determinism — closed by §4 containment
  contract (Architect; converged with R&S, LS, HCD).
- [critical→resolved] Item-type skew content-validity gap — closed by §1(b)
  bank invariant (LS).
- [critical→mitigated] Free-text criteria injection surface — closed by §3
  structured-fields schema (R&S).
- [critical→resolved] Silent appeal absence — closed by §6 pre-exam
  announcement (HCD; operator D4).
- [high→resolved] Phase-lock as behavioral-only prohibition — closed by §5
  two-state dispatch machine (Architect).
- [high→resolved by prohibition] Escape-filter interleaving attack — escape
  channel made vacuous in Exam by operator ruling D1′:B.
- [medium→resolved] Cross-attempt evidence tampering — closed by §6
  append-only invariant (mechanism deferred, R-1).
- [medium→accepted] Consultation arbitration between attempts — R-5.
- [low→resolved] Provenance leakage — bounded disclosure per §7 (HCD
  counter accepted over R&S aggregate-only position).

## Project-Wide Findings
- [x] P-1 · [critical] · Material text read by AI as operational context is
  an injection surface; assessment/verification pipelines must read only
  structured fields · why: material-as-data invariant breach generalizes to
  every AI-assisted check over course content (BLG-sess-tec-1 lineage) ·
  **APPROVE (operator)**
- [x] P-2 · [critical] · Any assessment bank is invalid unless composed for
  both recall and application item types (structural, ratio-free) · why:
  content-validity determinant for every future summative artifact ·
  **APPROVE (operator)**
- [ ] P-3 · [high] · Graded systems must disclose their appeal/escalation
  posture to the Student before, not after, the grade · why: trust breach at
  peak-vulnerability moment generalizes beyond Exam · **DISMISS (operator)**
  — retained at task level only (§6 pre-exam announcement already carries it)

*Gate log: 3 marks received, 2 retained (cap ≤3 respected).*

## Action items
- [ ] `learning-process` §3: expand the Exam subsection — coverage model
  (bank-owned validity + composition invariants), vacuous escape +
  wording-clarification rule, phase state machine, containment contract,
  append-only evidence invariant, repeat semantics, pre-exam announcement.
  Bump version. — `scope: task`
- [ ] `project-concept` §6: **OQ-10 answered** (grading separated from
  authoring: Professor rubric + Technician rubric engine; Docent records
  only); **OQ-12 answered** (bank supplements: exclusive for Exam,
  formative generation elsewhere retained). Bump version. — `scope: task`
- [ ] Glossary: candidate terms — exam item bank fields refinement,
  rubric (рубрика Профессора), containment contract / verbatim capture
  (запись ответа дословно), pre-exam announcement — finalize during the
  Documentation Worker pass. — `scope: task`
- [ ] Material text read by AI as operational context is an injection
      surface; assessment/verification pipelines must read only structured
      fields
      `scope: project · origin: sess-exam-spec/reliability-security-specialist · review: review-r-and-s · subjects: SUBJ-002,SUBJ-003 · severity: critical · summary: AI-read material text is an injection surface; verifiers read structured fields · impact: material-as-data breach generalizes to AI content checks · hash: sha256:ec371784d27a5c6127610694a96f2f586b4021c78522e7a30d72c4ae42fa5523`
- [ ] Any assessment bank is invalid unless composed for both recall and
      application item types (structural, ratio-free)
      `scope: project · origin: sess-exam-spec/learning-scientist · review: review-learning-scientist · subjects: SUBJ-001,SUBJ-002 · severity: critical · summary: Banks need both recall and application item types (structural, ratio-free) · impact: content-validity determinant for future summative artifacts · hash: sha256:6e39932e26f0cfc3b06fad10e73b1e9b8e5f918cb3e8c2401bb76624aee6c8d5`
- [ ] WIP.md: close items 4–5 of sess-docent-modes as superseded by this
  session; add follow-ups: rubric-format spec session, bank-selection
  algorithm spec, UX phrasing deliverable. — implementation file.

## Backlog line
- BLG-sess-exa-1 · open (added this session) · BLG-sess-exa-2 · open (added
  this session) · **resolved since previous session: BLG-sess-ret-1**
  (containment contract) · BLG-sess-doc-1 open · BLG-sess-tec-1 open ·
  BLG-sess-tec-2 open.

## Post-Council Clarifications
- None material: roles' open questions were resolved in Round 1 or classified
  as deferred format/parameter items above.

## Downgraded criticals (transparency)
- None. All four criticals carried concrete failure modes + subjects and
  were adjudicated as recorded above.
