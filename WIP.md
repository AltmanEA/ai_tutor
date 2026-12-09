# WIP

## Post-pilot calibration validation (follow-on: sess-calibration-telemetry, opened 2026-12-06)

depends-on: calibration telemetry contract (closed 2026-12-06 — annex
`calibration-telemetry` 0.1.1 + `technician-retention-dynamics` 0.2.0 landed,
commits 049e0a7 / 126719b)

BLOCKER: items 2-4 require first pilot telemetry runs; no Technician/telemetry
implementation exists yet — re-evaluate at the next session

1. [ ] Prerequisite (implementation work, outside documentation scope):
      Technician read-path recomputation of the surviving signals
      (`failure-run-length`, `decay-crossing-rate`) + telemetry slices per
      `calibration-telemetry` annex §6; first pilot course run(s) producing
      real step evidence tokens
2. [ ] Operator-observed baseline-validation slice: judge the consensus
      initial values (`technician-retention-dynamics` §7: familiarity
      threshold 0.7, practice-switch N 3, spacing interval 2) against
      telemetry slices from pilot runs — human-operator judgement only,
      no numeric gates (operator directive 1, 2026-12-05)
3. [ ] D-6 credibility audit: Professor-default framing indistinguishability
      over the telemetry slices actually exposed; aggregates remain under the
      conditional non-personal clause of `calibration-telemetry` §5 — verify
      no per-student linkage is observable in the slices
4. [ ] Land the outcome via Documentation Worker: keep or revise
      `technician-retention-dynamics` §7 initial values (minor bump +
      changelog if revised; consensus session only if a boundary changes,
      not a value)
5. [ ] AI-2 (not pilot-dependent — may be scheduled earlier): separate
      Council session on adaptation gradualness ceiling (per-session change
      cap for the spacing and practice-switch knobs) + Professor-facing
      explainability (why a knob moved); deferred by operator directive 3,
      `calibration-telemetry` annex §4

## Docent spec track (opened from sess-docent-spec-readiness, 2026-12-08)

depends-on: — (readiness consensus Resolved; two prerequisite sessions
open first, spec opens behind both)

DS-1 — control-skill pedagogy session (prerequisite 1, CA-3 D1) — DONE
2026-12-08 (consensus Resolved, 4 roles, 1 round; see
sessions/sess-control-skill-pedagogy/consensus-doc.md):

 1. [x] Brief: criterion-level pedagogy decisions only — step-type
       selection priorities (failure → practice before re-explanation),
       material-selection principles under the mastery picture (valid
       dependency path / building block), guided-practice switch
       rationale (N stays calibration-owned,
       `technician-retention-dynamics` §7); no execution detail, no
       per-step-type enumeration (granularity OQ-B confirmed at opening)
 2. [x] Run the session; consensus output becomes a cited given for the
       Docent spec (branch-inheritance; step-type priorities; material
       tiebreak; guided-practice exit; failure scope; recognition vs recall;
       decay-laundering invariant; D5 rationale; audit split)

DS-2 — D-1 chain-closure session (prerequisite 2, CA-3 D3; re-shaped from
former D-1 reminder; operator approved re-shape 2026-12-08) — SESSION DONE
2026-12-08 (consensus Resolved, 4 roles, 1 round; see
sessions/sess-docent-chain-closure/consensus-doc.md):

 1. [x] Brief: seven deliverable invariant groups per readiness consensus
       §3 (valid-content boundary; re-expression prevention;
       version_token applicability map; Student-visible surface
       constraints; render-integrity; tone-consistency; abort/recovery
       phrasing) + `assistant-contract` threat-model xref update (minor
       bump) naming the continuation boundary + mandatory D5 pass-through
       residual declaration (origin not disclosed; trust calibration
       absent); opacity fallback = residual chapter per
       `material-authoring-modes` §2.6 analogy
 2. [x] Run the session; consensus landed: four-stage pipeline (build →
       tone-unification → final-check → emit), closed four-check auditable
       subset, version_token map (act-validates / acquisition-inherits),
       per-vector staging→replay residual, single neutral abort class,
       D5 opacity residual (§1–§10)
 3. [x] Land the `assistant-contract` §6 xref minor bump via Documentation
       Worker (names `sess-docent-chain-closure` as authoritative carrier;
       obligation recorded in consensus §9; landed 2026-12-09 as 0.1.1)

DS-3 — Docent spec session — SESSION DONE + LANDED 2026-12-09 (consensus
Resolved, 4 roles, 1 round; see sessions/sess-docent-spec/consensus-doc.md):

 1. [x] Brief: prompt contract in examiner/assistant precedent shape;
       working frame = readiness consensus §2/§4/§5/§6/§7 (composition vs
       white space; formative-check chapter with atom-anchored answer
       keys, verifier-schema declaration, quality-diversity bound,
       magnitude-free success condition, hard guided-practice switch;
       Повторение delivery invariants + declared residual + entropy-
       monitoring audit item; residual-framing lexicon authored AND bound
       here per operator OQ-A ruling 2026-12-08; dual-layer auditable-vs-
       promise split; progressive disclosure inherited from
       `assistant-contract` §7). Brief v2 with CA-3 D1–D5 operator answers
       (D1 lexicon = b; D2 structural non-triviality; D3 abort surface = a;
       D4 passive audit; D5 id/shape = a)
 2. [x] Run the session; landed spec `docent-contract` 0.1.0 (10 chapters)
       via Documentation Worker with operator approve of the four
       residual-framing phrases; closes BLG-sess-ret-1 and BLG-sess-doc-1
       (absorption closure points recorded in both backlog notes)

## Session conventions

- Boundary litmus (every task brief, sess-system-boundaries D5): *does this
  feature require a system component (state, UI, API, storage, alerting) to
  function?* No → outside scope, do not model. Provenance annotations of
  external actors are permitted; external workflows are not.

## Archived
- 2026-12-08: Assistant spec track (opened from sess-assistant-spec-readiness) — all 5 items done: AI-1 typology session (Resolved), AI-2 sess-assistant-spec (Resolved, 4 roles, 2 rounds, no blocks; CA-3 D1–D5) landed spec `assistant-contract` 0.1.0 (prompt contract split table, protocol shape notes, threat-model A–D bound to submission payload fields, red-team corpus, sole-barrier residual chapter, [provisional] delegatable predicate, labels + progressive disclosure), AI-3/AI-4 done earlier, AI-5 brief prepared (brief v2). BLG-sess-tec-1/mat-2 resolved, tec-2 stays adjacent. Five drafting-time open questions attach to future landing/drafting; below-submission chain segment carried to "Docent spec track" D-1. Consensus: sessions/sess-assistant-spec/consensus-doc.md.

- 2026-12-08: Assistant weak-spot typology (sess-assistant-weak-spot-typology) — Resolved (4 roles, 1 round, no blocks; HCD conditional-agree satisfied in-document). Closed mode-B stage-2 typed-annotation typology: categories prerequisite-gap (missing_requires_link / insufficient_bridge_depth / late_leaf_dependency), contradiction (semantic / referential / scope), adversarial-phrasing (framing-pattern / foreign-injection); depth ceiling 1; journal counts categories only (§4); per-category direction-phrase; normative coverage rule + two §2.6 declaration-extension notes; §2.7 structural-prerequisite-bridge stays distinct escalation; AI-2 reserved labels/threat-model/rendering/self-hallucination. Consensus: sessions/sess-assistant-weak-spot-typology/consensus-doc.md. Carried to "Assistant spec track" AI-4 (spec-text landing) / AI-5 (AI-2 brief inputs).
- 2026-12-07: Assistant spec readiness (sess-assistant-spec-readiness) — Resolved (4 roles, 1 round + targeted resolution for Learning Scientist). Readiness audit for the Assistant skill/prompt-contract spec: one hard prerequisite (mode-B weak-spot typology session — categories prerequisite-gap/contradiction/adversarial-phrasing + criteria), everything else absorbed-in-spec or adjacent; BLG cluster disposition tec-1 absorbed / mat-2 absorbed-clause / tec-2 adjacent; no project-concept §6 OQ blocks; examiner-precedent audit shape transfers with Assistant observables. Carried to "Assistant spec track" AI-1/AI-2/AI-3.
- 2026-12-07: Material authoring mode detailization (opened 2026-12-06) —
  all 4 items done: mode A (sess-material-authoring-mode-a Resolved), mode B
  (sess-material-authoring-mode-b Conditionally resolved, operator Split →
  annex `material-authoring-modes` 0.1.0), AI-4 reconciliation
  (sess-material-authoring-reconciliation Resolved → annex
  `material-authoring-contract` 0.1.0 + parent `material-authoring` 0.4.0),
  and RU guide `guide-material-authoring` 0.1.0. Commits ad92f47 / 8ff450e /
  3447154 / (this). BLG-sess-mat-1/3 resolved, BLG-sess-mat-2 open-with-note.
- 2026-12-06: Calibration telemetry (sess-calibration-telemetry) — contract
  closed: design session consensus Resolved (5 roles), landed annex
  `calibration-telemetry` 0.1.0→0.1.1 + `technician-retention-dynamics` 0.2.0
  (§8 k>=5/>=5-bins and survive-on-own-basis removed per operator directives
  1-2, pointer to annex), `learning-process` 0.12.0, `glossary` 0.16.0 (term),
  `professor-vocabulary` 0.1.1 (k-anon prose sync), guides re-pinned; AI-1
  resolved time-to-familiarity → rejected outright (KM has no time concept;
  surrogate anchor rejected on purge-truncation honesty risk); operator
  rulings Conflict A (no numeric cohort gates) + Conflict B (base-sense review
  frequency fully rejected); BLG-new-1/2 dismissed; commits 049e0a7 + 126719b.
  Post-pilot validation + AI-2 carried to "Post-pilot calibration validation".
- 2026-12-06: Retention level concept (sess-retention-level, opened 2026-11-30)
  — all 8 items done: retention-level concept landed; docent-explain 0.1.0;
  Technician trio S-A/S-B/S-C annexes 0.1.0 (write-gates, read-path,
  retention-dynamics); professor-vocabulary 0.1.0; guide pin syncs; BLG-sess-
  ret-1/doc-2/pro-1/2/3 resolved, OQ-6/OQ-11 disposed.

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
