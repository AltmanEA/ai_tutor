# Exam Dialogue
id: exam-dialogue
Version: 0.1.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/exam-dialogue.changes.md

The interactive layer of the Exam: the Examiner's clarifying and
contradiction-probing dialogue, its state machine, guards and caps.
Specified at idea level by Council session `sess-examiner-dialogue`
(2026-12-01), extending `exam-mode` §4; the Examiner role and grading
contracts belong to `exam-mode` §3 and `exam-mode` §6 and are inherited,
not restated.
Numeric parameters (caps, thresholds) stay deferred
(`project-concept` OQ-6, OQ-11).

## 1. Dialogue States and Caps

- The Exam keeps its two-phase rhythm {examine | explain}; interactive
  dialogue adds one enumerated dispatch token, **await-clarification**
  (a child state of the examine phase): topologically binary,
  forensically enumerated — every dialogue round is a logged dispatch
  transition, not a hidden loop inside `await-explain`.
- Item lifecycle: **emit → await-explain → [await-clarification ⟲ ≤ cap]
  → capture**. Transitions are **syntactic**: per-item turn counters
  held by the session-envelope binder, never by the model; the
  clarification-probe vs contradiction-probe distinction is a
  `dialogue_act_type` tag on the round, not a separate state.
- **Caps** (state-machine guards, never prompt instructions): per item
  at most 2 clarification rounds and 1 contradiction probe, 3 dialogue
  turns total on one shared counter; an absolute per-attempt cap
  bounds pathological cases. At a cap the dialogue closes and the
  recorded evidence is graded as-is. A round at cap is logged
  (`max_depth_reached`).
- During `await-clarification` the Examiner still produces **no
  explanatory output**; the escape channel of `learning-process` §3
  remains vacuous. Task-wording clarification (`exam-mode` §4) stays a
  separate logged act, outside these counters.
- Every dialogue turn is **verbatim captured**: the item response
  record is a `response_history` array of
  `{round_index, verbatim_text, type ∈ {initial, clarification, probe}}`
  (probe rounds `capture_tier: secondary`); the reproducibility chain
  of `exam-mode` §3 takes the full transcript blob as its verbatim
  element, one aggregate assessor invocation and one configuration
  snapshot per item.

## 2. Clarification Probes

- The Examiner probes an incomplete or imprecise answer like a human
  examiner: it asks the Student to elaborate, reformulate or
  explain-reasoning — to reveal understanding, never to teach.
- **Three-layer guard**, all layers mandatory:
  1. **probe_scope clamp** — each item carries `probe_scope ⊆
     checked_senses`, set at Professor bank approval (`exam-mode` §2);
     a probe may target no sense outside it.
  2. **Template whitelist** — probe utterances are selected from a
     fixed template registry; slots are filled **only with verbatim
     terms from the Student's own answer**; all acts are metacognitive
     (elaborate / restate / what-led-you); no free-prose generation on
     the dialogue channel; templates are authored so they cannot carry
     conceptual content, criterion vocabulary or examples.
  3. **Runtime lexical filter** — the emitted probe text is scanned
     against the substitution-term and sense-identifier lists of the
     open explanation core (`learning-process` §3); a match blocks
     emission and substitutes the vetted generic template; every block
     is logged as a security event.
- Quoting the Student's own terms back is measurement-valid
  metacognitive probing: it introduces no new information and is never
  a leak. The generic fallback template carries a `forbidden_signals`
  registry annotation (substituted terms, sense identifiers,
  equivalence-class names, criterion references, evaluative feedback)
  checked by the filter before emission.
- **Template grammar** (behavioral contract): acknowledgment →
  neutral inquiry → mandatory closure, in that order, always; no
  evaluative language ("incomplete", "wrong") anywhere in probe text.
- Probing triggers are **rule-gated protocol decisions**, not free
  adjudication: a probe round opens only on structured signals — the
  rubric engine's partial criterion coverage, or an assessor
  `partial` verdict count at threshold — with the trigger reason
  logged (`exam-mode` §3 OQ-10 boundary: procedural judgment yes,
  scoring judgment no).
- **Question-type items** receive clarification rounds too: the
  mechanical matcher is unchanged, operating over the full
  `response_history` blob (determinism = auditable derivation from
  recorded inputs, `exam-mode` §3). Guards: question-type probe
  templates are restricted to reformulation/elaboration acts (no
  example-requests or reasoning-tracing, which coax criterion
  vocabulary); the evidence ledger is never injected into the
  question-type match.

## 3. Contradiction Dialogue

- **Intra-session evidence ledger** (consensus `sess-examiner-dialogue`):
  the Technician maintains an append-only ledger keyed by sense
  (`{sense_id, first_demonstrated_at, evidence_strength,
  source_items[]}`), updated after each response capture and confined
  to one attempt (destroyed at attempt end; `exam-mode` §5 per-attempt
  independence untouched). For assignment-type items the ledger
  snapshot is assessor input; the assessor emits a per-criterion
  **novel-evidence flag**, and the rubric engine deduplicates
  mechanically through a deterministic weight formula stored in the
  frozen rubric artifact (no double-count, no front-load penalty,
  bank-owned validity preserved). Prior-answer text reaches the
  assessor only as hash-verified verbatim excerpts with a bounded
  deterministic extraction — never Examiner paraphrase; the rubric
  aggregation path carries no prose at all.
- Cross-answer consideration is a **Technician-mediated** operation:
  the Examiner never compares answers itself. After a response
  capture, a deterministic Technician pass over the intra-session
  evidence ledger (`exam-mode` §3) compares overlapping senses and
  emits a structured **contradiction signal**
  `{has_contradiction, pairs: [{source_item_id, sense_id,
  excerpt_hash}], confidence, template_id}`; activation confidence
  thresholds live in the versioned Professor's rubric artifact, not in
  runtime configuration.
- A probe is triggered **only** by the Technician signal; the Examiner
  fills the Technician-selected template with the pair excerpts — a
  formatting pass, no comparison judgment. Probe framing is neutral
  ("we note a difference between your responses… help us understand"),
  never accusatory, and the mandatory closure template always follows.
- The assessor **confirms** the signal — genuine opposition (P vs ¬P)
  versus imprecise-language pseudo-contradiction — and resolves it
  into **verdict corrections** on the affected items: a contradiction
  never becomes a separately scored entity. Resolution quality is
  judged by the same criterion-coverage mechanism, gold-anchor
  calibrated, so the dialogue measures knowledge, not rhetoric.
- An assessor-detected contradiction without a Technician signal is
  noted in the verdict but never triggers an extra probe round (no
  double loop).
- If the Student cannot resolve a contradiction, the rubric engine
  scores conservatively (shared-sense criteria to `partial`, the
  stronger assertion credited); the Student-facing summary line reads
  "graded conservatively" — non-punitive framing.

## 4. Dialogue Integrity

- Containment extends to the dialogue channel: JSON-schema validation
  of every Examiner dialogue act before dispatch; the
  data-never-instruction invariant applied to multi-turn context
  (structural delimiters and role labels around Student-origin text);
  typed per-turn audit entries (`act_type`, `turn_index`,
  `probe_source` signal reference, `template_id` + slot values, state
  transition, hash link) under `origin_examiner` (`exam-mode` §3, `exam-mode` §6).
- Post-exam **probe-activation-rate monitoring** flags systemic
  detector or trigger bias across students and items (fairness
  audit).
- Pre-launch validity gate: simulated Students with equivalent
  sense-demonstration profiles must reach statistically comparable
  certification rates under randomized probe depth (rule-uniform
  protocol validated empirically).
- The pre-exam announcement (`exam-mode` §5) and provenance disclosure
  (`exam-mode` §6) treat the dialogue as **observable experience** —
  follow-up availability, the per-item cap ("up to two"), the
  one-exchange difference clarification, complete-exchange evaluation,
  full recording — never decision logic: no trigger rules, thresholds,
  template identifiers or ledger mechanics.

## Cross-References

- `exam-mode` — item bank and `probe_scope` (`exam-mode` §2), grading pipeline,
  evidence ledger and chain (`exam-mode` §3), announcement and provenance
  (`exam-mode` §5, `exam-mode` §6).
- `learning-process` §3 — Exam envelope, open explanation core,
  substitution/hazardous-term invariants inherited verbatim.
- `project-concept` §3 — Examiner, Technician roles; OQ-6/OQ-10/OQ-11 in `project-concept` §6.
- `glossary` — clarification probe, await-clarification, evidence
  ledger, novel-evidence flag, contradiction signal.
