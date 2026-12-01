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
1. [ ] Russian guide «Как устроен экзамен» (docs/guide/exam/index.md,
     spec_refs: exam@0.1.0, glossary@0.12.0, project-concept, learning-process)
2. [ ] Council session: model of summative grading — how the grade is
     derived from semantic judgment (OQ-10); owner of thresholds
3. [ ] Council session: item source and bank scope (reopens OQ-12);
     attempt policy: cap mechanics, operative-grade rule, abort-vs-fault
     (OQ-11 family; principle-level guarantee against indefinite attempts
     already in exam §7)
4. [ ] Follow-on sessions as the above resolve (selection algorithm,
     dialogue bounds values, skill contract, UX wording)

## Guide audit follow-ups (2026-12-01)

1. [x] check_all.py guide-stale message defect — stale-guide report prints
     the wrong spec version (loop-variable leak, `f"spec is now at {ver}"`;
     fix + regression test on the finding message)

## Archived

- 2026-12-01: Exam block withdrawn (operator decision) — exam-mode, exam-dialogue specs, guide-exam-mode, Examiner role and rubric/assessor terms hard-deleted; summative grading reopened (OQ-10/OQ-12); superseded by "Exam redesign"
- 2026-12-01: Docent working modes (sess-docent-modes) — all items done
- 2026-12-01: Terminology assessor → оценщик — done (glossary 0.9.0, guides synced)
- 2026-11-30: Split project-concept (line-count §7.3) — knowledge-model + learning-process
