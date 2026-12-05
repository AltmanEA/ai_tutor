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
5. [x] Docent skill contract (docent-explain): consolidation-frame phrasing,
     prerequisite pre-check, farming bound (AI-2) — landed 2026-12-04 as
     annex spec `docent-explain` 0.1.0 (operator decision: annex over
     §7.3-ceiling growth); contract-text items (auditable-vs-promise
     enumeration, farm-detection-limits paragraph) shipped in it
6. [ ] Technician contracts (OQ-6) — decomposed 2026-12-05 into three
     Council sessions: **S-A write-gates → S-B read-path → S-C dynamics**
     (task blocks below); carried: AI-3 of sess-retention-level, AI-2 of
     sess-progress-storage-v2 and sess-docent-explain-contract, BLG-sess-doc-2,
     BLG-sess-pro-1/3, OQ-11
7. [ ] Professor vocabulary workflow (AI-4): initial ≤6-value behavioural
     error enum + extension/certification path (ties BLG-sess-pro-2)
8. [ ] Guide pin sync: guide-exam / guide-material-format / principles
     re-pin to learning-process 0.7.1, glossary 0.15.0, project-concept
     0.16.3 (guide-stale advisory currently 8 findings)

## Technician write-gates (S-A, 2026-12-05)

depends-on: (none; run first of the Technician trio)

1. [ ] Council session — write-boundary integrity floor: count-once step
     checksum, monotonic step ordering, purpose-flag review token rejection +
     zero-token audit signature (docent-explain §3), retention_class write
     enforcement (no exam-retention inheritance on shared substrate),
     re-offer counter {student, item, sense} with Professor-set ceiling
2. [ ] Decide BLG-sess-tec-1 / BLG-sess-tec-2 disposition (technician-track
     findings) or explicitly defer — boundary litmus check first
3. [x] Placement decided 2026-12-05 (operator): **three annexes, one per
     session** (precedents examiner-contract / docent-explain, Abstraction:
     format). Anti-stub rule: no annex below ~40 content lines — a thin S-A
     lands inside the S-B document at that same approve. `learning-process`
     keeps §4 stored-inventory ownership + pointers only (175/200 content
     lines, 25 headroom)
4. [ ] Approved changeset landed via Documentation Worker

## Technician read-path (S-B, 2026-12-05)

depends-on: Technician write-gates

1. [ ] Council session — mastery picture as pure function: contract
     f(levels, evidence, km) (repetition queue, staleness, weak-item clusters;
     no new stored categories), drift-check on query (checksum recompute,
     never second truth), version_token issuance + validation, cache
     invalidation (input-hash, atomic with append and KM structural edits),
     alias-resolved activation-trace query, step-count spacing measure,
     computable_exhausted ownership
2. [ ] Resolve BLG-sess-pro-1 (version_token unresolvable policy:
     abort/degrade/defer) — layer-1 floor unenforceable without it
3. [ ] Coordinate WIP item 7 boundary: which error kinds are mechanically
     derivable is the Technician contract; the enum itself is Professor-owned
4. [ ] Approved changeset landed via Documentation Worker

## Technician retention dynamics & lifecycle (S-C, 2026-12-05)

depends-on: Technician read-path

1. [ ] Council session — retention level computation from step evidence:
     refresh increment, capped explanation increment, diminishing-refresh
     invariant implementation (docent-explain §4), course-end purge vs sense
     retirement lifecycle
2. [ ] Resolve BLG-sess-doc-2 (diminishing-refresh cap floor for generic
     base senses)
3. [ ] Resolve BLG-sess-pro-3 (horizon for retired atom_id in the Technician
     namespace map)
4. [ ] OQ-6 magnitude decisions (decay curve shape, caps/windows,
     consecutive-substitution farm threshold, practice-switch N) + OQ-11
     familiarity threshold — per magnitude: fix now vs operational-config
5. [ ] Approved changeset landed via Documentation Worker

## Session conventions

- Boundary litmus (every task brief, sess-system-boundaries D5): *does this
  feature require a system component (state, UI, API, storage, alerting) to
  function?* No → outside scope, do not model. Provenance annotations of
  external actors are permitted; external workflows are not.

## Archived

- 2026-12-04: Stored learning-process data (sess-progress-storage-v2, re-run
  under clarified primary purpose = Docent mastery picture) — consensus
  Resolved; landed learning-process 0.7.0 (§4), glossary 0.14.0 (step evidence
  token, error category, retention class), project-concept 0.16.3 (OQ-4/OQ-6
  notes); operator APPROVE 1 2 3 → BLG-sess-pro-1/2/3; AI-2/3/4 (Technician
  + Docent + Professor-vocabulary contracts) carried to items 5/6. Guide pins
  now stale (guide-stale advisory) — sync pending.

- 2026-12-04: Exam redesign (operator decision 2026-12-01 withdrawal → rebuild) — principle spec `exam` 0.3.0 + guide 0.3.0; S0–S5 detailization landed (evidence-record 0.3.0, grading-model 0.1.1, item-bank 0.1.3, attempt-policy 0.1.2, examiner-contract 0.2.0; OQ-10/OQ-12 closed); S6 appeals WITHDRAWN (boundary); A3 closed ad hoc; A4 boundary conformance PASS; F4 chain-open SOP shipped (ops/exam-chain-open-sop.md); pre-pilot readiness carried to BLG-sess-exp-1
- 2026-12-01: Guide audit follow-ups — check_all.py guide-stale message defect (loop-variable leak; stale-guide report printed wrong spec version) fixed with regression test
- 2026-12-01: Exam block withdrawn (operator decision) — exam-mode, exam-dialogue specs, guide-exam-mode, Examiner role and rubric/assessor terms hard-deleted; summative grading reopened (OQ-10/OQ-12); superseded by "Exam redesign"
- 2026-12-01: Docent working modes (sess-docent-modes) — all items done
- 2026-12-01: Terminology assessor → оценщик — done (glossary 0.9.0, guides synced)
- 2026-11-30: Split project-concept (line-count §7.3) — knowledge-model + learning-process
