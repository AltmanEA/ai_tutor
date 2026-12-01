# Consensus Document — sess-examiner-dialogue
Date: 2026-12-01 · Mode: operational/v2.0.0 (fallback, 5 roles, CA-3 n/a — brief operator-authored, ca3 not intended)
Roles: Architect · Reliability & Security · Human-Centric Designer · Operations Engineer · Psychometrics & Assessment Specialist (operator-approved extended role)
Rounds: 1 individual + 1 discussion + 1 targeted (Ops×Psych, resolved)

## Decisions taken and rationale

Operator decision (input, not debated): the Examiner behaves like a real human
examiner — clarifying questions on incomplete/imprecise answers; grading
accounts for previous answers (already-disclosed content; contradictions);
contradictions trigger additional questions. The Council specifies the HOW.

### D1. Dialogue states — "topologically binary, forensically enumerated" (SUBJ-001)
The Exam remains the two-phase rhythm {examine | explain}; interactive dialogue
gets an enumerated child state `await-clarification` (third dispatch token),
enforced at engine dispatch. Per-item counters, incremented by the envelope
binder (never the model), make transitions syntactic: `emit → await-explain →
[await-clarification ⟲ ≤cap] → capture`. Clarification-probe vs
contradiction-probe is a `dialogue_act_type` tag, not a separate state
(Ops: shared mechanics; RelSec: enumeration required for audit). HCD's
"inline two-state" rejected at dispatch level (no forensic distinguishability);
Ops' four-state and RelSec's parameterized chart rejected as over-segmented.

### D2. Clarifying probes: three-layer guard (SUBJ-001, SUBJ-006)
(i) Bank-approved `probe_scope ⊆ item.checked_senses` (new item field,
Professor approval, check_all.py structural validation) clamps the possibility
space; (ii) whitelist templates, slots filled only from the Student's own
answer terms, metacognitive acts only — no free-prose generation on the
clarifying channel; (iii) runtime lexical filter (substituted-term/open-core
scan) blocks emission, falls back to a vetted generic template whose registry
entry carries `forbidden_signals` and is filter-checked at dispatch. Citing the
Student's own terms is valid metacognitive probing, never a leak (Psych).
Persona lives in the template grammar: acknowledgment → neutral inquiry →
mandatory closure; no evaluative language (HCD).

### D3. Question-type items get clarification rounds too — accept-with-guards (SUBJ-001)
Determinism = auditable derivation from recorded inputs (§3 definition), not
bit-identical first-answer matching. Guards: question-type probes restricted to
reformulation/elaboration acts (no example-requests, no reasoning-tracing —
they coax criterion vocabulary; Psych guard); matcher operates over the
complete hash-anchored `response_history` blob as-is; no evidence-ledger
injection for question-type (pure determinism; contradiction signals logged but
not fed to the matcher — Ops guard). DIF risk bounded by uniform caps +
simulation validation; criterion-referenced claim tolerates evidence-quantity
variance when evidence quality is matcher-guaranteed.

### D4. Contradiction handling — two-stage, verdict-correction semantics (SUBJ-004, SUBJ-005)
Stage A: deterministic Technician pass over the intra-session evidence buffer
(`checked_senses` overlap; no LLM) emits a structured signal
`{has_contradiction, pairs[{source_item, sense_id, excerpt_hash}], confidence,
template_id}`; activation thresholds live in the versioned Professor-approved
rubric artifact (not runtime config). Trigger-to-probe requires the Stage-A
signal; the Examiner only fills the Technician-selected template (no Examiner
answer-comparison — grader-independence preserved). The assessor confirms
genuine P/¬P vs imprecise-language pseudo-contradiction (Psych distinction);
assessor-only detection never triggers extra rounds. Resolution feeds back as
verdict corrections to the affected items — never a separately scored entity;
gold-anchor calibration guards against rhetoric bias. Unresolvable →
conservative mechanical scoring (shared-sense criteria → partial; stronger
assertion credited); Student-facing summary: "graded conservatively",
non-punitive (HCD).

### D5. Cross-item credit — Integrated Evidence Ledger pipeline (SUBJ-003)
Append-only intra-attempt ledger keyed by sense_id
`{sense_id, first_demonstrated_at, evidence_strength, source_items[]}`,
updated by the Technician after each capture (destroyed at attempt end —
per-attempt independence of §5 untouched). Assignment-type: ledger snapshot →
assessor `novel_evidence` flag per criterion → rubric engine dedup via
deterministic formula stored in the rubric artifact (major rubric-version
upgrade; magnitude deferred OQ-6/OQ-11). No double-count, no front-load
penalty, bank-owned validity preserved. Question-type: no ledger injection;
mechanical matcher over full response_history. Cross-item text reaches the
assessor only as hash-verified verbatim excerpts with a deterministic
length-capped extraction (RelSec R3a × Architect compromise) — never
Examiner paraphrase; the rubric aggregation path is prose-free (deduction
formula only), closing RelSec's narrative-manipulation vector.

### D6. Verbatim capture & reproducibility chain (SUBJ-002)
Item record extends to `response_history[]`
(`{round_index, verbatim_text, type ∈ {initial, clarification, probe}}`);
chain element (c) = full dialogue transcript blob. ONE aggregate assessor
invocation per item after dialogue concludes — one config snapshot per item,
shallow hash tree (Ops); tree migration must be a single coherent change
(RelSec): flat 5-element chain → per-item tree (verbatim branch, assessor
branch, contradiction-signal branch, aggregate hash). Contradiction probes are
captured verbatim (`capture_tier: secondary`).

### D7. Caps and injection defense — spec-level mandates (SUBJ-001, SUBJ-005, SUBJ-006)
Per item: ≤2 clarification rounds + ≤1 contradiction probe, ≤3 dialogue turns
total (shared counter), plus an absolute per-attempt cap (DoS guard);
enforced as envelope state-machine integers, never prompt instructions.
Four mandatory controls (RelSec, accepted all): JSON-schema validation of ALL
Examiner dialogue outputs (extend §3(ii)); data-never-instruction extended to
multi-turn dialogue context (structural delimiters + role labels before
Student-origin text); syntactic caps at state machine; typed per-turn audit
logging (act_type, turn_index, probe_source signal ref, template_id+slots,
state transition, hash_link_prev). Probe-activation-rate monitor post-exam
(>3σ flags).

### D8. Disclosure — observable experience yes, decision logic no (SUBJ-007)
§5 announcement adds: viva voce format; up to two short follow-up questions per
assignment-type item; once during the exam, apparent differences between
answers may be clarified; answers evaluated as a complete exchange; everything
recorded and auditable; purpose is understanding knowledge, not catching
errors. §6 provenance adds: probe-round counts per item, contradiction flags,
multi-turn basis of graded items. Hidden: triggers, thresholds, template IDs,
ledger mechanics, detection algorithms (gameable). Contradiction probe framing:
"we note a difference… help us understand", never "you contradicted yourself";
closure line mandatory after every probe sequence.

## Subjects with outcomes
- SUBJ-001 agreed (D1, D2, D3, D7) · SUBJ-002 agreed (D6) · SUBJ-003 agreed (D5)
- SUBJ-004 agreed (D4) · SUBJ-005 agreed (D2, D4, D7 — procedural judgment
  bound as rule-gated protocol decisions; scoring stays mechanical) ·
  SUBJ-006 agreed (D2, D7) · SUBJ-007 agreed (D8)

## Role reservations (non-blocking)
- Architect: probe-trigger predicates marked "to be specified at operational
  design"; Stage-A lexical overlap misses nuanced contradictions (assessor
  confirmation is the acknowledged safety net); rubric dedup formula =
  rubric-major-version upgrade with careful versioning.
- RelSec: chain→tree migration coherence with the deferred tamper-evidence
  mechanism must land in the operational-design deliverable, not ad infinitum;
  prompt-injection surface is bounded, never eliminated — if any future draft
  swaps structural enforcement for prompt-level guards on a CRITICAL, escalate.
- HCD: residual equity risks (ESL/neurodivergent cognitive load) must be
  acknowledged in-spec as deferred accommodations; template grammar
  completeness and RU wording are UX deliverables.
- Operations: Stage-A false-positive burden asymmetry mitigated by confidence
  threshold in rubric artifact; generic-fallback stays acceptable only with the
  `forbidden_signals` registry gate + hard-vetted sentinel probe backstop.
- Psychometrics: agree; simulation validation is a launch gate.

## Open questions (deferred; magnitudes per OQ-6/OQ-11 convention)
1. Per-attempt absolute turn cap value; Stage-A confidence threshold value.
2. Professor-configurable per-item depth vs universal default.
3. probe_difficulty_estimate metadata at bank approval (Psych Q5) — deferred.
4. Stage-A prior-item scan indexing at large N (Ops Q1).
5. RU probe-template localization parameterization (Ops Q4).

## Action Items
- A1 (scope: task) — exam-mode spec revision 0.3.0: D1–D8 as idea-level
  normative text (extended §4 dialogue section; §2 probe_scope field; §3
  response_history/ledger/chain-tree; §4 three-token machine; §5/§6
  disclosure) via Documentation Worker — operator approved 2026-12-01.
- A2 (scope: task) — glossary: new terms (clarification probe, await-clarification,
  evidence ledger, novel-evidence flag, contradiction signal); guide re-pin later.
- A3 (scope: task) — Examiner skill contract: template registry (whitelist,
  forbidden_signals, closure grammar), filter hooks, caps plumbing.
- A4 (scope: task) — rubric artifact schema upgrade: contradiction thresholds,
  dedup formula slots (rubric-major versioning).
- A5 (scope: task) — pre-launch simulation validation harness (equivalent
  mastery profiles × randomized probe depth → certification-rate parity).
- `scope: project · origin: sess-examiner-dialogue/architect · review: review-architect · subjects: SUBJ-001,SUBJ-006 · severity: critical · summary: Lexical substitution-leak filter missing; required for every Examiner utterance · impact: Latent teaching-channel leak in generative Examiner speech · hash: sha256:5e192c7fe351425a174e7369076763ddd08a156c74531a89ed0cf8fa61292f37`
- `scope: project · origin: sess-examiner-dialogue/reliability-security · review: review-reliability-security · subjects: SUBJ-002 · severity: high · summary: Chain flat-to-tree migration must be atomic with dialogue-capture rollout · impact: Partial migration breaks appeal evidence reconstruction · hash: sha256:09cc684f926dea6065d2b990d21a389abca74d3b87c013ba2417705ff27b62e9`
- `scope: project · origin: sess-examiner-dialogue/reliability-security · review: review-reliability-security · subjects: SUBJ-004,SUBJ-006 · severity: medium · summary: Probe-activation-rate fairness monitoring belongs to cross-session telemetry · impact: Detector bias is invisible within a single attempt · hash: sha256:e185073f49e26a4c7343f5527bdb69275d644e9360b643307d55337fde63f46d`

## Project-Wide Findings
- [x] BLG candidate 1 · [critical] · Open-core substitution-leak filter exists nowhere in the codebase; every Examiner utterance channel needs the lexical filter · why: latent teaching-channel leak vector under any generative Examiner speech · Architect/RelSec/Ops converged — APPROVED (operator)
- [x] BLG candidate 2 · [high] · Reproducibility chain flat→tree migration must be atomic with dialogue-capture rollout; partial migration breaks audit reconstruction · why: a split here corrupts appeal evidence · RelSec — APPROVED (operator)
- [x] BLG candidate 3 · [medium] · Probing-intensity/activation-rate fairness monitoring belongs in a cross-session telemetry concern, not only the exam · why: systemic detector bias is invisible per-attempt · RelSec/HCD — APPROVED (operator)

## Backlog visibility
— No prior cross-session findings resolved by this session (BLG-sess-exa-3/4/5 remain open and informed by D2/D4/D5).
