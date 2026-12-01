# Consensus Document — Docent Working Modes

- **Session:** sess-docent-modes
- **Date:** 2026-12-01
- **Engine:** v2.0.0 (fallback), Complex classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist (Extended, operator-approved)
- **Verdict:** Resolved (all roles agree, stance support; reservations recorded)
- **Brief:** v2 (CA-3: 5 operator answers merged)

## Decision

### 1. Mode taxonomy: 4 study modes + 1 terminal Diagnostic (SUBJ-001)
- The Docent's study modes are exactly four: **Изучение**, **Повторение**
  (alias «Закрепление» at guide level, positive framing: consolidation via
  active recall), **Экзамен**, **Консультация**.
- A **mode is a session-level envelope**: one session runs in one mode;
  switching is prohibited (§5).
- **Diagnostic** is added as a *terminal pre-course session type*, not a
  study mode: one-pass placement, no grade, outputs a starting retention
  profile used for routing; never coexists with study modes.
- **Практика/consolidation is NOT a mode**: practice is a step class inside
  Изучение (and Повторение): after ≥3 consecutive retrieval failures on a
  sense, the Docent switches the step type to guided practice
  (retrieval-first, no new explanations, positive framing) — reconciling LS
  (step-class, R1) and R&S (no fifth envelope).
- Mode ↔ step layering (SUBJ-002): the mode selects the *explanation core*
  and *grade policy*; the existing `learning-process` §2 per-step choice
  (new segment / repetition atoms / knowledge check) and skill dispatch
  remain inside the envelope. A `ModeContext`-style registry binds
  {mode, explanation core, step dispatch rules, grade policy}.

### 2. Explanation cores (SUBJ-004)
- Two dispatch modes of **one** explanation engine, chosen by the envelope:
  - **Standard core** (Изучение, Повторение): familiarity gate of
    `learning-process` §1 in force.
  - **Open core** (Экзамен, Консультация): only the familiarity gate is
    suspended — the Docent may explain unexposed material. **All other §1
    invariants survive verbatim**: substitution recording, deferred
    disclosure, hazardous-term ban. (Operator CA-3 answer: "different
    core" is bounded to this single toggle.)
- **Phase lock** in Экзамен: no explanatory output between question
  emission and `response_captured`; explanation only after the response is
  recorded — closes the answer-leakage channel.
- The open core carries an explicit prose contract (enumerated permissible
  outputs per phase, hazardous-term list inheritance, substitution recording
  under the open core); single model instance permitted, contract is the
  containment barrier, audit-enforced.

### 3. Экзамен (SUBJ-004, SUBJ-006)
- Purpose: summative **grade** (operator CA-3 Q3), valid for independently
  studying students; "without regard to knowledge level" governs *scope of
  content covered*, not grading method.
- Grade = Professor-defined **rubric** (per-sense pass criteria, a
  Professor artifact under `project-concept` §3 authority) applied
  deterministically to **recorded step evidence** through the standard
  evidence pipeline (reproducibility invariant of §1 preserved).
- **Blind item authoring**: exam items come from a Professor-approved item
  bank; no live self-authored exam questions by the teaching Docent —
  insulates summative validity from the teaching agent (formative checks
  inside Изучение remain legitimate).
- Grade provenance disclosed to the Student ("grade based on N verified
  interactions against the course rubric; Professor oversight applies").

### 4. Повторение (SUBJ-005)
- Mechanics (operator CA-3 Q4): retrieval first; the Docent re-explains
  **only on failure**.
- Each re-explanation-after-failure is a discrete step with its own
  evidence token; explanation earns only the capped (+) increment (§1) —
  farming caps apply across sessions.
- Stale-sense selection by the Technician stays non-punitive; framing rule:
  surface as consolidation, individual senses named neutrally (see
  reservation R-2).
- After ≥3 failed retrievals without successful application → guided-
  practice step class (per §1 of this decision), not further re-explanation.

### 5. Mode selection, entry, and exit (SUBJ-003)
- **Entry consent**: before the first interactive step the Docent announces
  the mode and its selection rationale; the Student may confirm or make a
  single alternative request before the session locks.
- **Authority default**: Professor policy configures available modes per
  course; Student may request a mode, Docent accepts within policy; this
  partial answer feeds OQ-8 (full boundary remains open).
- **No mid-session switching** (operator CA-3 Q5). Correction paths: (a)
  entry consent prevents mis-entry; (b) **abort/restart** — any participant
  may abort; partial progress is not recorded as evidence; the attempted
  mode and reason are logged.
- All mode selections, rejections, aborts are logged to the step audit
  journal.

### 6. Intra-mode question escape (SUBJ-002)
- In every mode the Student may ask one direct conceptual question without
  changing mode; the Docent answers and returns to the flow.
- **In Экзамен the escape is filtered**: answered only if the topic does
  not intersect the session's active exam-scope senses (closes the
  consultation-arbitrage channel); in all other modes the filter is
  vacuous. Hazardous-term ban applies on the escape path.
- Консультация remains a distinct mode for extended cross-topic querying;
  its steps record one query→response→confirmation cycle each, explanations
  earn the capped (+) increment under the open core.

## Subjects with outcomes
- SUBJ-001 agreed · SUBJ-002 agreed · SUBJ-003 conditionally agreed
  (authority default adopted; OQ-8 boundary stays open) · SUBJ-004 agreed ·
  SUBJ-005 agreed · SUBJ-006 agreed (quality loop: study → in-mode practice
  → spaced retrieval → attest, plus pre-course Diagnostic).

## Reservations
- R-1 (Architect): abort/restart judged operational rather than
  architectural — included for completeness, keep thin.
- R-2 (R&S): Повторение selection-pattern leakage only partially mitigated
  (framing + neutral naming); residual reverse-inference risk accepted at
  idea level, revisit at parameter design.
- R-3 (HCD): whether the Student's alternative request at entry is always
  honored or policy-gated — deferred to Professor-policy design.

## Open questions
- OQ-8 remains open; this session supplies a partial answer (Professor
  configures available modes; Student request + Docent acceptance).
- New: does the exam item bank replace or supplement Docent-generated
  formative items (bank scope beyond Экзамен)?
- New: escape-filter definition of "active exam scope" (whole course vs
  this session's sampled senses) — resolved at exam-specification session.

## Action items
- [ ] Update `learning-process`: new section "Docent working modes" (mode
  envelopes, two explanation cores + invariants, phase lock, Повторение
  mechanics, entry consent/abort, escape rule + Экзамен filter, Diagnostic
  terminal). Bump version. — `scope: task`
- [ ] Update `project-concept` §3 Docent role: modes enumerated briefly,
  cross-ref `learning-process`; OQ-8 note (partial answer: Professor
  configures mode availability); consider new OQ for item-bank scope. —
  `scope: task`
- [ ] Glossary: add terms — режим Доцента (Docent mode), Диагностический
  срез (Diagnostic), открытый контур объяснения (open explanation core),
  банк экзаменационных заданий (item bank). — `scope: task`
- [ ] Student can reverse-infer hidden retention levels from Повторение
  selection patterns despite consolidation framing
  `scope: project · origin: sess-docent-modes/reliability-security-specialist · review: review-r-and-s · subjects: SUBJ-005 · severity: medium · summary: Retention levels inferable from Повторение selection patterns · impact: §1 invisibility guarantee eroded structurally not by framing · hash: sha256:1d04e3283a4bf54b79c6a3a89743c9b5dc029418b9814773f6f820f285696bfd`
- [ ] WIP.md: add tasks "Docent modes spec update" and follow-up exam-spec
  session. — implementation file.

## Project-Wide Findings
- [ ] BLG-cand · [medium] · Student can reverse-infer hidden retention
  levels from Повторение selection patterns despite consolidation framing ·
  why: invisibility guarantee of §1 is eroded structurally, not by framing ·
  approve/dismiss/defer?

## Backlog line
- BLG-sess-doc-1 · open (added this session) · BLG-sess-ret-1 open ·
  BLG-sess-tec-1 open · BLG-sess-tec-2 open.

## Downgraded criticals (transparency)
- None: both R&S criticals were justified (invalid-grade vector; core
  containment) and are resolved by Decision §3/§2; no downgrade applied.
