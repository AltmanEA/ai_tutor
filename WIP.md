# WIP

## Retention level concept (sess-retention-level, 2026-11-30)

1. [x] Council session (fallback, 5 roles) — consensus: retention level is
     the per-sense value of progress; channels, guards, visibility decided
     at idea level
2. [x] Approved changeset landed: learning-process 0.2.0, glossary 0.5.0,
     project-concept 0.10.0
3. [x] BLG-sess-ret-1 promoted to backlog (operator APPROVE)
4. [x] Russian guides updated: principles 0.4.0 (retention-level prose,
     learning-process added to spec_refs), guide-material-format 0.2.2
     (spec_refs re-pinned); all guide-stale cleared
5. [ ] Docent skill contract (docent-explain): consolidation-frame phrasing,
     prerequisite pre-check, farming bound (AI-2)
6. [ ] Technician contracts (OQ-6): retention computation from step evidence,
     caps/windows, decay curve (AI-3); OQ-11 threshold value

## Exam redesign (operator decision 2026-12-01: exam block withdrawn)

depends-on: — (replaces the withdrawn sess-exam-spec / sess-examiner-role /
sess-examiner-dialogue / rubric-format tracks; all exam artifacts deleted)

0. [x] Council session sess-exam-principles (fallback, 4 roles) — exam
     restated at principle level: exam spec 0.1.0 landed, glossary 0.12.0
     re-adds Examiner (Экзаменатор); project-wide findings dismissed
     (operator); guide unblocked — depends on the landed spec only
1. [x] Russian guide «Как устроен экзамен» (docs/guide/exam/index.md,
     spec_refs: exam@0.1.0, glossary@0.12.0, project-concept, learning-process)
2. [x] Council session sess-exam-detail-plan (fallback, 6 roles) —
     detailization plan only: aspect map, merges, session sequence; operator
     adjudicated Q1–Q6 (evidence record → engineering spec; exam tracks run
     parallel to learning-model work; coverage matrix embedded in S2; appeals
     standalone; lottery before attempt policy; ~8 sessions) — consensus-doc
     in sessions/sess-exam-detail-plan/
3. [x] S0 Evidence-record integrity engineering spec (no Council; append-only
     mechanics, retention, audit-channel scoping, sanitization gate,
     correction-vs-rewrite rule) — Re/S constraint sign-off required (R1)
     — `evidence-record` 0.2.0; R1 sign-off obtained (scoped Re/S review,
     sessions/sess-s0-res-review/: v0.1.0 constraint-2 FAIL → revocation
     guardrail (operator approve 2026-12-02) → v0.2.0 all four PASS)
4. [x] A2 Close OQ-10 at principle level in `project-concept` §6 (Examiner/
     Docent separation fixed by exam §2/§4 at 0.2.0; grade-derivation
     remainder → S1) — closed via Documentation Worker, operator approve
     2026-12-02, project-concept 0.15.0 → 0.16.0
5. [x] S1 Council: Grading Model & Criteria Versioning (SUBJ-01+09;
     proficiency→grade mapping; inter-rater calibration deliverable) —
     consensus `sess-s1-grading-model` (5 roles; conditionally-resolved →
     operator adjudicated SQ1=b SQ2=b SQ3=c SQ4=b; CA-3 Q1–Q5), operator
     approve 2026-12-02: `grading-model` 0.1.0 landed; project-concept
     0.16.1 (OQ-10 closed), exam 0.2.1 (pointer); guide pins synced.
     Carries: correction-auth gap → S0/S3 (B5); fairness limitation + SQ4
     → S5 brief (B4); S3 consumes grading-model §9 interface contract
6. [x] S2 Council: Item Bank Scope & Selection Algorithm (SUBJ-02+04; OQ-12
     decided here; knowledge-model coverage matrix as binding requirement;
     content-alignment deliverable) — consensus `sess-s2-item-bank` (5 roles;
     5/5 support/concerns; operator adjudicated SQ1=b SQ2=a SQ3=b SQ4=a),
     operator approve 2026-12-02: bank = ticket set over covered course
     material, OQ-12 answer "supplements" (formative checks stay Docent's);
     admission = structural filter (Professor-annotated only in announced
     set) + deterministic scope-check + Examiner-ingestion sanitization gate;
     SQ1=b uniform seeded draw + presentation-layer permutation;
     `selection_record` audit reconstructibility; bank-version anchor +
     immutable item versions, grandfathering; three-tier binding coverage
     matrix, numerics `{value: null, required_before_pilot: true}` (S1 §8
     precedent). C1–C3 landed 2026-12-02 (operator approve «спецификация
     item-bank и закрытие OQ-12», commit 230edce): `item-bank` 0.1.0,
     glossary 0.13.0, project-concept 0.16.2 (OQ-12 closed), exam 0.2.2,
     grading-model 0.1.1, guide pins synced. Carries: S3 brief inputs
     (stability predicate, bank anchor, selection_record semantics); S4
     brief inputs (SQ3=b difficulty taxonomy deferred, anti-rehearsal
     probing); S5 notice lines; S0 seed retention + sanitization classes
7. [x] S3 Council: Attempt Policy (SUBJ-03; needs S2 item-set stability;
     operative-grade rule; ceiling-effect check; numerics need X1) —
     consensus `sess-s3-attempt-policy` (5 roles; Ops agree, 4 support/
     concerns; operator adjudicated SQ1=a SQ2=a SQ3=a), operator approve
     2026-12-02: attempt counting/cap/reset EXTERNAL (exam §7 Professor-
     review wording → provenance annotation, closes A4 flag);
     `termination_record` event (completed/student_abort/technical_fault/
     expiry + server-side corroboration, client telemetry rejected);
     one-active-attempt enforced at store via genesis predicate; best-of-N
     operative grade derived by chain scan (no status fields, S1 SQ1=b
     kept) + anchor record (SQ3=a); cross-version comparison permitted,
     drift log stays qualitative (SQ1=a); jaccard/overlap + ceiling
     predicate bind item-bank §5 open slot (observational, X1 numerics);
     audit-channel export for external cap process; retention/expiry
     X1-deferred + manual SOP. D1–D3 landed 2026-12-02 (operator approve
     «спецификация attempt-policy и правки exam/item-bank»):
     `attempt-policy` 0.1.0, exam 0.2.3 (§7 cap-external prose, A4
     closure; §3 fields), item-bank 0.1.1, guide-exam pins synced.
     Carries: D4–D6 S4/S5/S0 brief inputs + S1 calibration
     readiness flag (inter-rater variance before pilot)
8. [x] S4 Council: Dialogue Bounds & Examiner Contract (SUBJ-05+06; pacing
     clause; side-channel inference checklist; numerics need X1) —
     consensus `sess-s4-dialogue-bounds` (6 roles; analyzer variant A;
     4 agree / 2 concerns, no blocks; operator adjudicated SQ1=three-level
     Examiner discretion SQ2=b SQ3=a SQ4=a), operator approve 2026-12-02:
     `examiner-contract` 0.1.0 landed (prompt contract + depth bound 1-3
     Examiner judgment, level-3 hard ceiling; post-pause check-in + verbatim
     restatement full reset SQ3=a; closure_record 3 states + structured
     rationale_type SQ2=b; single-writer Examiner-signals/store-writes +
     store-side closure-coverage invariant; A5 checklist enumerated incl.
     LLM-native vectors; pre-pilot audit package - hint-leak corpus,
     sanitization red-team, depth-audit proportion, expiry config default
     1h SQ4=a; difficulty-tier placeholder). Pointer amendments: exam 0.2.4
     (6 pointer), item-bank 0.1.2 (8 S4-handoff closure), attempt-policy
     0.1.1 (8 consumed-by); guide-exam pins synced. Carries: E4 S5 brief
     inputs (status_label distinctness binding, anti-rehearsal limitation
     paragraph, dialogue-allowance fields); E5 S0 brief inputs
     (sanitization over-stripping, audit false-negative sign-off,
     idle-vs-expiry, audit-tool ownership); E3 pre-pilot checklist incl. S1
     calibration-statistic flag; E6 boundary note for A4 re-audit
9. [x] S5 Council: Administration & Notification (SUBJ-10+08) — consensus
     `sess-s5-admin-notification` (4 base roles; 3 agree/1 concerns, no
     blocks; operator adjudicated CA-3 notice+enrollment EXTERNALIZED,
     SQ1=b SQ2=a SQ3=a SQ4 dismissed), operator approve 2026-12-02
     «правки спецификаций S5»: notice & enrollment wholly externalized
     (informing is not a system task — no system notice/enrollment
     artifact, carrier, timing, integrity; `exam` §3 → external-informing
     required-disclosure checklist; evidence bundle drops notice referent
     w/ explicit externality statement; genesis carries text-only admission
     provenance annotation {admission_source, source_actor_ref, timestamp},
     no hashes SQ1=b; `exam` §2 admin-metadata enumeration → general
     provenance formula SQ2=a; examiner pre-session reminder line;
     pointer-consistency check binding pre-pilot SQ3=a). Landed 2026-12-02:
     exam 0.3.0, evidence-record 0.3.0, item-bank 0.1.3, attempt-policy
     0.1.2, examiner-contract 0.2.0, guide-exam 0.3.0 (pins synced).
     Carries: F4 chain-open manual SOP (WIP/operational, not spec); F6 A4
     re-audit input (no residual system notice/enrollment refs).
10. [~] S6 Council: Appeals Mechanics standalone — **WITHDRAWN** (sess-system-boundaries 2026-12-02): appeals are outside the system boundary (`project-concept` §7), not modeled; replaced by A4 traceability audit over internal evidence guarantees (needs S0, S1, S2, S3).
11. [x] A3 Add `visible_to_student:` annotation field to task-brief template
     for S1–S6 sessions — **CLOSED 2026-12-04, purpose achieved ad hoc**: rule
     6 of sess-exam-detail-plan applied across all S1–S6 (every consensus-doc
     carries the annotation; bindings landed in examiner-contract,
     attempt-policy, item-bank, grading-model); template unchanged — the field
     is project-domain (ai_tutor Student/Examiner ontology) and does not belong
     in the generic council-dist engine template (`fallback/` is a vendored
     framework artifact, AGENTS.md §1.5); no upstream request (operator
     decision 2026-12-04).
 12. [x] A4 Boundary conformance (sess-system-boundaries D5): re-audit existing
     specs (learning-process notification wording; project-concept OQ-11
     "Professor review" attempt cap) against the `project-concept` §7 boundary
     clause and documentation-rules §8 Boundary rule. Final traceability audit:
     evidence → grading → grade (no appeals node). — **PASS 2026-12-04**
     (read-only audit, no defects): both named candidates clean (learning-
     process Professor mentions are provenance annotations; the OQ-11
     "Professor review" cap wording no longer exists — the flagged text lived
     in exam §7, already re-expressed at 0.2.3); no modeled external process
     across docs/spec/**; traceability chain complete, appeals node absent
     (attempt-policy "no dispute state", exam §5 "not by any dispute
     process"). Carried out (operator-level, not A4 blockers): BLG-sess-sb-1
     disposition (audit found no violations beyond exam line — grounds for
     dismiss); sess-system-boundaries Q2 (audit-channel standalone vs reduced
     export, operational design); 2 low wording notes (unspecified "human
     judgment" actor at item-bank §6 / grading-model §8 readiness gates —
     optional propose via Documentation Worker if operator wants them named).
 - Boundary litmus (every task brief, sess-system-boundaries D5): *does this
   feature require a system component (state, UI, API, storage, alerting) to
   function?* No → outside scope, do not model. Provenance annotations of
   external actors are permitted; external workflows are not.
- X1 (external, learning-process track): OQ-6 + OQ-11 resolution — blocks
  numeric values in S3/S4 only; see Retention-level task item 6

## Archived

- 2026-12-01: Guide audit follow-ups — check_all.py guide-stale message defect (loop-variable leak; stale-guide report printed wrong spec version) fixed with regression test
- 2026-12-01: Exam block withdrawn (operator decision) — exam-mode, exam-dialogue specs, guide-exam-mode, Examiner role and rubric/assessor terms hard-deleted; summative grading reopened (OQ-10/OQ-12); superseded by "Exam redesign"
- 2026-12-01: Docent working modes (sess-docent-modes) — all items done
- 2026-12-01: Terminology assessor → оценщик — done (glossary 0.9.0, guides synced)
- 2026-11-30: Split project-concept (line-count §7.3) — knowledge-model + learning-process
