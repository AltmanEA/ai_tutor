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

## Docent working modes (sess-docent-modes, 2026-12-01)

1. [x] Council session (fallback, 4 roles) — consensus: 4 study modes
   (study/repetition/exam/consultation) as session envelopes + terminal
   diagnostic; open explanation core (familiarity gate only suspended);
   exam = Professor rubric × evidence pipeline + item bank
2. [x] Approved changeset landed: learning-process 0.3.0 (new §3 modes),
   project-concept 0.11.0 (OQ-8 partial answer, OQ-12), glossary 0.6.0
   (4 new terms); guides re-pinned
3. [x] BLG-sess-doc-1 promoted to backlog (operator APPROVE)
4. [x] Docent mode skills: open-explanation-core skill contract with
   phase lock + escape filter — specified at idea level by sess-exam-spec
   (escape made vacuous in Exam, phase-lock state machine; exam-mode spec)
5. [x] Exam item bank format and Professor approval workflow (OQ-12) —
   answered: bank supplements, exclusive for Exam (exam-mode §2)

## Exam mode specification (sess-exam-spec, 2026-12-01)

1. [x] Council session (fallback, 4 roles, CA-3, 1 round) — consensus:
   bank-owned content validity; vacuous escape + wording clarification;
   containment contract (verbatim capture, mechanical rubric engine);
   phase-lock two-state machine; independent attempts; pre-exam
   announcement incl. appeal-out-of-scope notice
2. [x] Approved changeset landed (commit 4009e63): exam-mode 0.1.0 (new
   spec, operator-approved split from learning-process §3),
   learning-process 0.4.0, project-concept 0.12.0 (OQ-10/OQ-12 answered),
   glossary 0.7.0; manifest regenerated
3. [x] Phase 5 promotion gate (operator): APPROVE P-1, P-2 → BLG-sess-exa-1,
   BLG-sess-exa-2 (extract_project_findings.py exit 0); DISMISS P-3;
   BLG-sess-ret-1 → resolved (containment contract)
4. [x] Guide session (operator decision): re-pins (principles → 0.5.0
   with exam-mode 0.2.0 added to spec_refs, guide-material-format →
   0.2.4) + Exam prose in principles guide + guide-exam-mode 0.1.0
   created (combined with sess-examiner-role item 4, operator-approved)
5. [ ] Follow-up sessions: rubric format spec; bank-selection algorithm
   (interleaving mechanism, coverage validation); UX phrasing deliverable
   (pre-exam announcement, repeat framing)

## Examiner role and non-deterministic grading (sess-examiner-role, 2026-12-01)

1. [x] Council session (fallback, 4 roles, CA-3, 1 round) — consensus:
   hybrid two-path grading (question→mechanical; assignment→bounded assessor
   with per-criterion verdicts + mechanical rubric aggregation), auditable
   reproducibility chain (5 elements, locked assessor), assessor containment
   contract, named Examiner role (D1:A), D2 rationale schema
2. [x] Phase 5 promotion gate (operator): APPROVE P-1, P-2, P-3 →
   BLG-sess-exa-3, BLG-sess-exa-4, BLG-sess-exa-5 (extract tool exit 0)
3. [x] Approved changeset landed: exam-mode 0.2.0, learning-process 0.5.0,
   project-concept 0.13.0 (OQ-10 completed), glossary 0.8.0; manifest
   regenerated
4. [x] Guide session (combined with sess-examiner-role item 4): re-pins
   (principles 0.5.0, guide-material-format 0.2.4) + Examiner/Exam prose
   in guides; new guide guide-exam-mode 0.1.0 «Как устроен экзамен»
   (operator-approved)
5. [ ] Follow-ups: rubric-format spec (verdict enums, per LS/R&S open
   questions); anchor-set design (≥3 gold anchors/dimension, recalibration
   cadence — LS OQ1/OQ2); Examiner skill contract + handoff protocol
   (operational); UX framing of derivation trace (HCD R-2); bank-selection
   algorithm and pre-exam announcement wording (carried from sess-exam-spec
   item 5)

## Examiner dialogue (sess-examiner-dialogue, 2026-12-01)

1. [x] Council session (fallback, 5 roles incl. Psychometrics, CA-3 n/a,
   2 rounds + targeted) — consensus: await-clarification child state with
   syntactic caps; three-layer probe guard (probe_scope/templates/filter);
   question-type clarification with guards; Technician contradiction signal
   + verdict corrections; evidence ledger + novel-evidence dedup; operator
   decision on inclusion not debated
2. [x] Phase 5 promotion gate (operator): APPROVE P-1, P-2, P-3 →
   BLG-sess-exa-6, BLG-sess-exa-7, BLG-sess-exa-8 (extract tool exit 0)
3. [x] Approved changeset landed: exam-mode 0.3.0, new spec exam-dialogue
   0.1.0 (operator-approved split S1 at Documentation Worker escalation,
   §7.3 line limit), glossary 0.10.0 (5 terms); manifest regenerated
4. [ ] Guide pass: guide-exam-mode prose for the viva voce dialogue +
   spec_refs re-pin (exam-mode 0.3.0, exam-dialogue 0.1.0, glossary 0.10.0)
5. [ ] Follow-ups (consensus action items): Examiner skill contract —
   template registry (whitelist, forbidden_signals, closure grammar),
   filter hooks, caps plumbing (A3); rubric artifact schema upgrade —
   contradiction thresholds, dedup formula slots, rubric-major versioning
   (A4); pre-launch simulation validation harness (A5); carry-over:
   rubric-format spec and bank-selection algorithm (from
   sess-exam-spec/sess-examiner-role items)

## Terminology: assessor → оценщик (follow-up to guide session, 2026-12-01)

1. [x] Operator chose RU term «оценщик» over «ассессор» (false-friend risk)
2. [x] Glossary 0.9.0: new term assessor (оценщик) added (§4, after
   criterion verdict record); guides principles 0.5.1, guide-exam-mode
   0.1.1, guide-material-format 0.2.5 synced (assessor → оценщик,
   glossary pin 0.9.0) — operator-approved Card C

## Archived

- 2026-11-30: Split project-concept (line-count §7.3) — knowledge-model + learning-process
