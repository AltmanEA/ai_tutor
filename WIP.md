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
6. [x] Technician contracts (OQ-6) — trio complete 2026-12-05:
      **S-A write-gates, S-B read-path, S-C retention-dynamics** all landed
      as annexes 0.1.0 with pointers from learning-process (now 0.10.0);
      carried items all closed: AI-3 sess-retention-level, AI-2
      sess-progress-storage-v2 / sess-docent-explain-contract,
      BLG-sess-doc-2, BLG-sess-pro-1/3 resolved; OQ-11 disposed via
      technician-retention-dynamics 0.1.0 §7 (consensus initial values)
7. [x] Professor vocabulary workflow (AI-4) — landed 2026-12-05 as annex
     `professor-vocabulary` 0.1.0 (pointer from learning-process 0.11.0 §4,
     glossary 0.15.1 clause); BLG-sess-pro-2 resolved. Hard cap 6 per-course
     no override; certification = structure-visible-reference + banned-term
     lexicon (per-value gate); derivation-input exclusion (category inert for
     delivery); active-run append-only + between-run re-certified revision;
     lifecycle = course purge, ledger on journal horizon
8. [x] Guide pin sync — landed 2026-12-05: guide-exam 0.4.1,
     guide-material-format 0.2.11, principles 0.7.4 re-pinned to
     learning-process 0.11.0, glossary 0.15.1, project-concept 0.16.3;
     all 8 guide-stale findings cleared

## Calibration telemetry (sess-calibration-telemetry, 2026-12-05)

depends-on: technician-retention-dynamics (done 2026-12-05 — annex 0.1.0 §8
fixes the concept boundaries: new purpose, aggregate-only k>=5, firewall,
consumer-of-derived-state, adaptation boundary, parameter provenance)

1. [x] Design session (consensus Resolved; on-demand recomputation, signals
      failure-run-length + decay-crossing-rate survive, time-to-familiarity
      conditional on KM timestamp interface, frequency-base-sense-review FULLY
      rejected [operator ruling Conflict B], provenance via config-diffs,
      validation by human-operator with no numeric gates [operator ruling
      Conflict A removed n>=15 and structural feature-combination gate];
      workspace sessions/sess-calibration-telemetry/consensus-doc.md;
      landed via item 4, 2026-12-06)
2. [ ] Define pilot-entry validation: baseline values (threshold 0.7,
      practice-switch N 3, spacing 2) checked against first-test telemetry;
      Professor-default credibility audit (D-6 framing indistinguishability)
      BLOCKER: needs first pilot telemetry runs (not yet available);
      validation framework defined this session, comparison + D-6 audit deferred
3. [x] Aggregation retention basis resolved by operator directive 2:
      aggregates do NOT survive course-end purge on an independent basis —
      they live and die with the course; annex §8 "may survive purge" reversed;
      k>=5 / >=5-bins numeric form removed (directive 1). LANDING PENDING item 4
4. [x] Land spec changes via Documentation Worker — landed 2026-12-06: annex
      `calibration-telemetry` 0.1.0 + `technician-retention-dynamics` 0.2.0
      (§8 boundaries revised: k>=5/>=5-bins and survive-on-own-basis removed,
      pointer to annex), `learning-process` 0.12.0 pointer, `glossary` 0.16.0
      (term calibration telemetry), `professor-vocabulary` 0.1.1 (minimal
      k-anon sync, operator ruling), guides re-pinned (guide-exam 0.4.2,
      guide-material-format 0.2.12, principles 0.7.5)
5. [x] AI-1 — verified 2026-12-06: knowledge model (static curriculum, no
      time concept) exposes no first-inclusion timestamp; surrogate
      token-history anchor rejected on purge-truncation honesty risk —
      time-to-familiarity REJECTED outright per pre-agreed else-branch;
      synced in calibration-telemetry 0.1.1 (finding:
      sessions/sess-calibration-telemetry/ai1-finding.md)
6. [ ] AI-2: separate session — adaptation gradualness ceiling (spacing/N
      per-session change cap) + explainability (Professor sees why a knob
      moved); deferred by operator directive 3

## Session conventions

- Boundary litmus (every task brief, sess-system-boundaries D5): *does this
  feature require a system component (state, UI, API, storage, alerting) to
  function?* No → outside scope, do not model. Provenance annotations of
  external actors are permitted; external workflows are not.

## Archived

- 2026-12-05: Guide pin sync (WIP item 8) — routine re-pin of three guides'
  spec_refs (learning-process 0.11.0, glossary 0.15.1, project-concept
  0.16.3); patch bumps guide-exam 0.4.1, guide-material-format 0.2.11,
  principles 0.7.4; no body changes; guide-stale findings 8 -> 0

- 2026-12-05: Professor vocabulary workflow (sess-professor-vocabulary) —
  consensus Resolved (5 roles, 1 round + operator clarification round);
  landed annex `professor-vocabulary` 0.1.0 + `learning-process` 0.11.0
  pointer + `glossary` 0.15.1 clause; BLG-sess-pro-2 resolved. Operator
  rulings in clarification round: ledger shares the journal audit horizon
  (no independent clock, 90-day figure removed); active-run enum append-only
  with no mid-run retirement at all (dwell-time floor deleted, retired-value
  reject code deleted, null-vs-retired moot by construction); no external
  regulatory retention assumed. Consensus: per-course hard cap 6 uniform
  across modes, no override; combined certification criterion with per-value
  load gate and dual-empty whole-enum reject; provenance {value,
  criterion_ref, timestamp} bound by location; drift monitor advisory-only;
  templates non-normative; no project-wide findings survived adjudication

- 2026-12-05: Technician retention dynamics S-C (sess-technician-retention-
  dynamics) — consensus Resolved (5 roles, 1 round + operator clarification
  round); landed annex `technician-retention-dynamics` 0.1.0 +
  `learning-process` 0.10.0 pointer; BLG-sess-doc-2 resolved (verified-
  success diminishing-counter reset with cross-item independence guard, no
  floor, no retroactive propagation); BLG-sess-pro-3 resolved (namespace map
  decoupled from purge, horizon = later of audit-window close and course end
  + post-course audit term); level = fold with lazy decay + pinned-instant
  auditor replay; purge atomic-effective-at-horizon, Professor-authenticated
  only, journaled, level destroyed with evidence, honest loss; operator
  rulings: consensus initial values 0.7 / N=3 / spacing 2 + telemetry
  validation from first tests (mechanism -> WIP), term notion in annex /
  length config, exam self-contained, purge open-step accepted residual;
  telemetry boundaries concept-fixed (annex section 8); BLG-new-1/2 dismissed

- 2026-12-05: Technician read-path S-B (sess-technician-read-path) —
  consensus Resolved; landed annex `technician-read-path` 0.1.0 +
  `learning-process` 0.9.0 pointer; BLG-sess-pro-1 resolved (layered
  failed-validation: stale act forbidden + single silent fresh re-read,
  second failure = ordinary step abort); three derivations kept distinct
  (checksum / input-hash / version_token={hash, last step_id}); journal
  carries validation events, both attempts, consistency-not-authentication
  bound; alias edits never retro-edit stored records; promise-bound
  read-side uniformity; operator rulings: one re-read / both entries /
  fix retro-edit ban in contract; BLG-new-1 dismissed (carrier + bound ship
  in annex §7)

- 2026-12-05: Technician write-gates S-A (sess-technician-write-gates) —
  consensus Resolved; landed annex `technician-write-gates` 0.1.0 +
  `learning-process` 0.8.0 pointer; BLG-sess-tec-1/2 deferred, BLG-new-1
  dismissed; operator rulings per-token gate / step_ids never reused /
  journal-scope left to drafting; read-path given carried to S-B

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
