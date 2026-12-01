# Consensus Document — Examiner Role and Non-Deterministic Grading

- **Session:** sess-examiner-role
- **Date:** 2026-12-01
- **Engine:** v2.0.0 (fallback), Complex classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist (Extended, operator-approved)
- **Verdict:** Resolved (all roles stance support; R&S and LS status agree,
  Architect and HCD concerns recorded as reservations; operator adjudicated
  D1:A, D2:accept at Phase 4)
- **Brief:** v2 (CA-3: 5 operator answers merged) + Phase-4 operator rulings
  (D1:A named Examiner role; D2:accept rationale schema)

## Decision

### 1. Grading model: hybrid two-path scoring (SUBJ-001) — replaces
###    "mechanical criterion lookup for all items" (operator ruling; reopens
###    and refines sess-exam-spec §4 determinism wording)
- **Question-type items** (recall/recognition) → **deterministic path**:
  mechanical rubric-engine match of the verbatim record against structured
  equivalence classes; no AI judgment. Determinism retained where the
  response format admits it.
- **Assignment-type items** (applied use, own-words answers) → **bounded
  AI-assessor path**: correctness of a free-form answer is a semantic
  judgment; a mechanical mapping from free text to score cannot preserve
  content validity (LS critical). The assessor:
  1. receives the rubric engine's deterministic **criterion coverage
     report** plus the **verbatim response** (only);
  2. emits **per-criterion verdicts** —
     `[{criteria_id, verdict: pass|partial|fail, reference: verbatim
     excerpt | "N/A"}]` — plus a `summary` bounded ≤200 characters
     (**operator D2 accepted**; this is the operator-mandated brief
     reasoning note; the same record is the exam-telemetry channel);
  3. does **not** compute the final score: the rubric engine aggregates
     the verdicts into the grade **mechanically** per the frozen rubric.
     Judgment is isolated in one bounded, logged step; the rubric's
     mechanical role is preserved (Architect+R&S+LS convergence).
- **Analytic scoring** per rubric dimension (≤5 dimensions), single rater
  with **gold-anchor calibration**: ≥3 anchor responses per dimension
  (top/mid/bottom bands) scored by the same locked assessor; anchor drift
  beyond threshold or a material-version-stamp change triggers recalibration
  / exception routing (LS rec. 2, R&S endorsed; parameters deferred).
- Both paths converge on one persisted grade-record schema:
  `{score, criteria_refs, verdicts, rationale}` + verbatim record.
- **Reproducibility semantics revised:** reproducibility of AI-assessed
  grades means **auditable derivation**, not bit-identical recomputation
  (R&S+Architect convergence; operator D1 framing). The chain has five
  elements: (a) frozen rubric version, (b) locked assessor configuration
  (model version, temperature=0, seed, frozen prompt/skill version,
  JSON-schema constraint), (c) verbatim records, (d) structured assessor
  output, (e) hash link binding (a)–(d) per evidence unit; the tamper-
  evidence mechanism stays deferred to operational design (sess-exam-spec
  R-1 inherited). "Same chain ⇒ same grade" holds for the recorded chain;
  re-running the model is not the reproducibility criterion.

### 2. Examiner as a named role (SUBJ-002, SUBJ-003) — operator ruling D1:A
- **Examiner** (Экзаменатор) joins the role model as a fifth role
  (`project-concept` §3, glossary §5): the AI agent that proctors the Exam
  session and adjudicates answers via the bounded assessor path against the
  Professor's rubric; it does not teach, does not explain material for
  learning purposes, and shares no state with the teaching Docent.
- **Exam exits the Docent's mode set**: `learning-process` §3 registers
  three Docent study modes (study, repetition, consultation); the Exam
  becomes a **session type with its own envelope** administered by the
  Examiner, following the Diagnostic precedent ("a terminal session type,
  not a study mode"). The sentence "the Docent runs each lesson in one of
  its working modes — study, repetition, exam, consultation" is removed from
  `project-concept` §3.
- **Enforcement is structural**: role boundary = separate agent identity,
  separate skill/system prompt, separate audit-trail origin
  (`origin_examiner` on all Exam audit records). Zero shared state between
  Examiner and teaching context is an invariant, not a convention.
- Teacher≠examiner is thereby visible in specs, logs and the Student's
  mental model ("tutor taught; a different agent graded") — the named-role
  position of LS/R&S/HCD; Architect's mode-binding alternative rejected
  3:1 by the Council, operator ratified D1:A.
- **Deferred to operational design:** Examiner prompt/skill content; the
  handoff protocol from lesson to exam session; anchor-set authoring
  workflow. (Maximum simplicity: role introduced at idea level only.)
- The **Technician** retains its mechanical responsibilities: criterion
  coverage report, verdict→score aggregation, schema validation, chain
  hashing. The Examiner is the judgment owner; the rubric engine stays the
  aggregation owner.

### 3. Assessor containment contract (SUBJ-004) — Council answer to open
###    CA-3 Q2
- The assessor step runs with strict capability limits: no network, no
  filesystem writes beyond the append-only audit journal, **no tool-use /
  function-calling**; output **JSON-schema-validated before persistence**,
  invalid output rejected and flagged (never silently accepted).
- System prompt carries an explicit behavioral prohibition: student answer
  text is **data, never instruction** (material-as-data invariant extended
  across the grading pipeline — cf. BLG-sess-tec-1 lineage, P-1 of
  sess-exam-spec).
- The verbatim record remains the sole answer input; the assessor reads
  structured rubric fields + verbatim text only (inherited invariant).
- Every assessor invocation logged to the step audit journal with the
  locked-configuration identifiers.

### 4. Disclosure of the grading method (SUBJ-001, SUBJ-004) — within CA-3
###    Q5 scope limits (no new pre-exam announcement obligations)
- The **post-exam provenance record** and the grade record disclose the
  method honestly: mechanical rubric matching for question-type items;
  AI-assisted, rubric-bounded judgment for constructed responses; per-item
  reasoning captured and auditable (HCD rec. 3; fixes the trust gap between
  the old "mechanical" claim and prose rationales).
- Student-visible: criteria references + one narrative summary line per
  item. Full per-criterion verdict mapping → audit trail, Professor-
  reviewable. The appeal posture is unchanged (disputes with the Professor
  outside the system) but is now evidence-backed: the verdict rows with
  verbatim excerpts make out-of-system review substantive (LS compromise 3).
- Optional first-exam-item preamble naming the examining agent: allowed,
  not mandated (HCD); pre-exam announcement content itself untouched
  (operator CA-3 Q5).

## Subjects with outcomes
- SUBJ-001 agreed (hybrid grading, auditable reproducibility, D2 schema)
- SUBJ-002 agreed (named Examiner role, D1:A)
- SUBJ-003 agreed (role-model + mode-registry edits)
- SUBJ-004 agreed (containment contract, disclosure in provenance)
- SUBJ-005 agreed (role pays for itself at minimal cost; heavy parts
  deferred)

## Reservations
- R-1 (Architect): prefers staged introduction — accepts named role but
  wants bias-audit data reviewed post-deployment; recorded, non-blocking.
- R-2 (HCD): status concerns remain about presentation-level trust framing
  (derivation-trace wording of rationales); UX-deliverable level, not
  architectural.
- R-3 (R&S): rationale `summary` free-text field (≤200 chars) is the only
  generative free text admitted into the grade record; accepted because
  bounded, logged and schema-gated; residual risk policed by audit.
- R-4 (LS): anchor agreement threshold (e.g. r≥0.7) and recalibration
  cadence deferred to parameter level (joins OQ-6/OQ-11 family).

## Open questions
- No new architectural open questions. Deferred to format/parameter level:
  - Anchor-set authoring and recalibration cadence (LS OQ1) — operational.
  - Assessor prompt content and handoff protocol (deferred per §2).
  - Whether `verdict` enums {pass|partial|fail} vs {satisfied|insufficient|
    not_addressed} are final — format-level, rubric-format spec session.

## Task Findings
- [critical→resolved] Containment-contract contradiction (mechanical-only
  grading vs semantic judgment) — closed by §1 hybrid two-path (Architect;
  converged LS, R&S, HCD).
- [critical→resolved] Psychometric untenability of deterministic lookup for
  constructed responses — closed by §1 bounded AI-assessor + analytic
  scoring (LS).
- [critical→resolved] Prompt injection via raw student answer into assessor
  — closed by §3 containment contract (R&S; converged Architect).
- [critical→mitigated] Grading nondeterminism vs reproducibility chain —
  closed by §1 auditable-reproducibility semantics + locked configuration
  (R&S+Architect); R&S moved to agree.
- [high→resolved] Rubric gaming via self-serving rationale — closed by
  D2 structured verdict schema: score is mechanical, verdicts carry verbatim
  excerpts (R&S rec. 2/4, operator D2).
- [high→resolved] Role-model confusion (Docent runs exam) — closed by §2
  named Examiner role (D1:A).
- [medium→resolved] Audit-trail weak link of generative rationale — bounded
  per §3/§4 (schema-gated, logged, hashed at invariant level).
- [medium→resolved] Appeal posture without reviewable evidence — closed by
  §4 provenance disclosure (HCD, LS).

## Project-Wide Findings
- [x] P-1 · [critical] · Judgment-bearing steps in deterministic pipelines
  must be isolated: bounded input, locked configuration, schema-validated
  structured output, mechanical aggregation downstream · why: generalizes
  beyond Exam to any AI-assisted verification (BLG-sess-tec-1 /
  sess-exam-spec P-1 lineage) · **APPROVE (operator)**
  `scope: project · origin: sess-examiner-role/architect · review: review-architect · subjects: SUBJ-001,SUBJ-004 · severity: critical · summary: Isolate judgment steps: bounded input, locked config, schema output, mech agg · impact: contract for every AI-assisted verification pipeline · hash: sha256:94d27f07055ae055762ddc95642b1b4561af753434683086cc52a0bab3630222`
- [x] P-2 · [high] · Reproducibility of AI-mediated decisions should be
  specified as auditable-derivation chains (frozen config + structured
  records + hash binding), never as recomputation promises · why: every
  future AI-in-the-loop artifact inherits the false-determinism defect
  otherwise · **APPROVE (operator)**
  `scope: project · origin: sess-examiner-role/reliability-security-specialist · review: review-r-and-s · subjects: SUBJ-001 · severity: high · summary: AI reproducibility = auditable-derivation chain, never recomputation promise · impact: kills false-determinism wording in future AI artifacts · hash: sha256:110f1bea1631df1dbce3ea7319c0ad9eb71a85dbae04a719b9a60b8a5a1d9341`
- [x] P-3 · [medium] · When a role-identity confusion is documented in
  normative text, fix it structurally (rename/split the entity), not by
  clarifying prose · why: prose omissions reproduce the misreading across
  every downstream document and prompt · **APPROVE (operator)**
  `scope: project · origin: sess-examiner-role/learning-scientist · review: review-learning-scientist · subjects: SUBJ-002,SUBJ-003 · severity: medium · summary: Fix documented role-identity confusion structurally, not by clarifying prose · impact: prevents downstream misreading in specs and prompts · hash: sha256:1ef8ffe738923548e7b0dae72ae5b883310fd698f78cbcc3709f738437a5ae65`

*Gate log: 3 marks received, 3 retained (cap ≤3 respected). Operator reply:
APPROVE: 1 2 3 (2026-12-01).*

## Action items
- [ ] `project-concept` §3: add Examiner role (fifth role); amend Docent
  entry (remove exam from its modes sentence); OQ-10 annotation: grading
  separation completed by named Examiner (v0.13.0). — `scope: task`
- [ ] `learning-process` §3: Docent modes reduced to three; Exam re-registered
  as Examiner-administered session type (Diagnostic precedent); mode-registry
  binding wording (v0.5.0). — `scope: task`
- [ ] `exam-mode`: §3 grading rewritten to §1 hybrid two-path + 5-element
  auditable chain; §4 proctor = Examiner; §6 "Grader is not the teacher"
  upgraded from containment-only to structural role separation; new assessor
  containment subsection (v0.2.0). — `scope: task`
- [ ] `glossary` §4–§5: add examiner (Экзаменатор), assessor containment /
  criterion verdict record, auditable reproducibility chain; amend
  Docent-mode and exam-item-bank entries; Professor's rubric entry re-pinned
  (v0.8.0). — `scope: task`
- [ ] WIP.md updates (implementation file): close exam-mode follow-ups
  touched here; add rubric-format spec session (verdict enums), anchor-set
  design, Examiner skill contract, UX framing deliverable. — implementation
  file
- [ ] Project-wide carriers (if operator APPROVE at gate): provenance runs
  per fallback index Phase 5 Extension. — `scope: task`

## Backlog line
- BLG-sess-doc-1 open · BLG-sess-tec-1 open · BLG-sess-tec-2 open ·
  BLG-sess-exa-1 open · BLG-sess-exa-2 open · — no backlog entries resolved
  since sess-exam-spec.

## Post-Council Clarifications
- None material: roles' residual questions classified as deferred
  format/parameter items above.

## Downgraded criticals (transparency)
- None. All critical findings carried concrete failure modes + subject ids.
