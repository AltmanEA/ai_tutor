# Consensus Document — sess-progress-storage

## Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **mode:** operational
- **engine:** v2.0.0 (fallback)
- **arbiter:** n/a (conceptual design session, no gate)
- **session:** sess-progress-storage
- **verdict:** Resolved (conditionally — reservations recorded)
- **date:** 2026-12-04

## Decisions and Rationale

### D-1 (SUBJ-001) — Canonical store; snapshot is a checkpoint, not a second truth
The canonical state of learning-side data is the **minimal set of step
evidence records** from which the Technician deterministically recomputes
every derived quantity (retention level, familiarity, segment mastery,
profiles). A stored retention-level **snapshot is permitted only as a
verifiable checkpoint** appended at each step boundary inside the same
append-only log: (a) derived from evidence by canonical recomputation,
(b) periodically reconciled against evidence traversal (parity with
`evidence-record` §2 verification), (c) deviation from recomputation is an
**integrity fault**, surfaced, never auto-healed, (d) it is never writable
outside the chain. All roles converged (LS conceded "competing truth";
Reliability conceded the bounded verified variant; Architect and Stewardship
endorse: checkpoint is an audit asset, not surplus personal data).
- **Redundancy rule (Architect):** a candidate primary record earns storage
  only if removing it breaks recomputation; independently cached derived
  values (familiarity, mastery, staleness) are prohibited as a second truth.

### D-2 (SUBJ-002) — Step evidence record content; no formative verbatim
The primary learning-side record is a **step evidence token**:
`{step_id, sense_id(s), outcome_type, timestamp}` plus provenance (who/what
verified, per the deterministic-verification invariant of `learning-process`
§1). `outcome_type` is the sole mechanism for the contingent-failure rule
(sess-retention-level D-3 channel 4):
`{explanation_success, test_success, test_failure_resolved,
test_failure_unresolved}`; corrective-feedback semantics ride on the enum
plus step linkage — no separate record class (LS R2, unanimous).
- **Raw formative-check response text is not stored** (unanimous 5/5):
  verified outcome suffices for all stated purposes (progress computation,
  reproducibility, audit). Text is transient: processed through a
  **sanitization gate** (parity with `evidence-record` §5) before any agent
  consumes it, then discarded. LS withdrew the "diagnostic value" exception
  (post-sanitization reconstruction cannot preserve misconception nuance).

### D-3 (SUBJ-003) — Unified substitution record with lifecycle tags
One append-only, hash-linked record type carries the substitution facts with
**purpose tags** `{usage-refresh, disclosure-obligation}` and a state
machine `open → disclosed | expired` (Architect's compromise, accepted by
Reliability/Stewardship; supersedes the Phase-2 two-entity split):
- the **usage-refresh** facet follows ordinary formative-evidence retention
  (purged at course termination);
- the **disclosure-obligation** facet is a critical-immutable subset:
  purge-exempt until the **closure event**; fallback expiry at course
  termination when the Student never reaches the formal definition
  (Stewardship reconciliation of "purge-exempt" with minimization).
- A minimal **closure token** (`{term_id, reconciled_at}`) persists after
  purge so the reconciliation moment stays expressible (HCD).

### D-4 (SUBJ-004) — Retention classes per category
Retention is **per-category**, driven by purpose (Stewardship taxonomy,
Architect's three-tier as surface labels):
| Category | Expiry driver |
|---|---|
| Graded/exam evidence | fixed post-attempt period (`evidence-record` §6) |
| Step evidence tokens (formative) | course termination |
| Substitution disclosure facet | closure event; fallback course termination |
| Audit metadata (mode selections, rejections, aborts) | course termination |
| Diagnostic profile payload | course termination + bounded dispute-grace |
| Retention-level snapshots | live with the log they checkpoint |
Purge executes under correction-vs-rewrite discipline (no rewrites ever).

### D-5 (SUBJ-005) — Integrity parity; single substrate, typed records
The learning-side evidence log obtains concept-level **parity with
`evidence-record`**: append-only, hash-linked, canonical ordering authority,
correction records (`corrects: <seq>` + written reason) never rewrites,
periodic verification. Without this the one-count guarantee is not
mechanically verifiable post-hoc (unanimous 5/5).
- **One evidence substrate** for learning and exam sides with typed records
  (`record_class: {exam_attempt, step_progress, diagnostic_profile, ...}`)
  and per-record **retention-class annotation**; shared mechanics
  (append/correct/verify), isolated retention lifecycles (Architect primary,
  Reliability conceded with the classification-boundary condition,
  Stewardship: single audit path gives cleaner purpose limitation).

### D-6 (SUBJ-005, HCD) — Student view and audit read path are distinct channels
- **Student-facing derived view** (trust channel): qualitative
  lesson-boundary summary — senses worked on, consolidation status in
  positive qualitative terms, substituted terms used. No numerics, no
  retention values, no `outcome_type` vocabulary, no raw responses
  (Stewardship: aggregates and direction indicators only). Delivered
  passively at lesson boundary; bounded scrollback (HCD R2).
- **Audit channel** (forensic channel) for the learning side, modeled on
  `evidence-record` §7: named individually-held revocable read-only keys,
  per-read logging; scope differentiates Professor/operator full audit from
  the Student's derived view. The two channels are documented as serving
  different guarantees; neither substitutes for the other (HCD/Stewardship
  R2 consensus).

## Task Findings (accepted)
- Convergence 5/5: no formative verbatim; append-only/correction parity;
  snapshot-as-verified-checkpoint; enum-only failure semantics; per-category
  retention. Convergence 4/5 (LS/HCD silent): single typed substrate.
- Reliability NEW (accepted): Student post-hoc summary is itself an agent-
  assembled read path — it must pass the sanitization gate and be logged.

## Project-Wide Findings
- [ ] BLG-cand-1 · [medium] · Sanitization gate is stated per-channel
  (exam chain, formative, Student summary); should be a system-wide invariant
  for ALL Student-origin text entering ANY agent context · why: per-channel
  mandates leak; a future channel without the gate reopens injection
  (project-concept §3) · approve/dismiss/defer?
- [ ] BLG-cand-2 · [medium] · Append-lock ownership under a single substrate
  (Docent step appends vs Examiner attempt appends) unowned; global
  serialization vs per-subject locks unspecified · why: `evidence-record` §4
  binds one Examiner per attempt; learning side has no writer-identity rule
  · approve/dismiss/defer?

## Reservations (tied to subjects)
- Architect (SUBJ-001/005): checkpoint verification trigger (scheduled
  Technician vs on-demand audit) and tolerance (exact equality vs delta
  band while OQ-6 defers parameters) must be settled in the Technician
  contracts.
- Reliability (SUBJ-005): Student read key must be a separate named key
  family from Professor audit keys; verification procedure unification
  across learning/exam left open.
- Stewardship (SUBJ-003): closure-event definition (definition-encounter
  only vs also closing on demonstrable correct usage of the term) deferred;
  snapshot content (full per-sense vector vs state hash) deferred.
- Learning Scientist (SUBJ-002): whether `test_failure_resolved` requires a
  same-step subsequent success or corrective feedback suffices — deferred to
  Technician contracts (OQ-6 family).
- HCD (SUBJ-005): multi-day lesson granularity — summary at session end vs
  Docent's formal lesson close; deferred to docent skill contract.

## Open Questions (carried)
- OQ-6 family: verification cadence/tolerance; snapshot frequency (per-step
  vs per-lesson) and content (vector vs hash); `resolved` semantics.
- OQ-11 dependency: closure trigger "sense reaches familiarity" must be
  expressed parametrically until the threshold is fixed.
- Disclosure closure via correct usage vs definition encounter only.

## Action Items
- AI-1 `scope: task` — Documentation changeset (via Documentation Worker,
  after operator approval): `learning-process` new §(Stored learning-process
  data) — canonical store + checkpoint rule D-1, step evidence token D-2,
  substitution record lifecycle D-3, retention classes D-4, integrity parity
  D-5, channel separation D-6; `glossary` §4 — step evidence token,
  substitution record, snapshot/checkpoint terms; `evidence-record`
  cross-reference note (single substrate, retention-class annotation).
- AI-2 `scope: task` — Technician contracts (extends WIP item 6): canonical
  recomputation function over step evidence; checkpoint verification
  procedure; per-class purge workflow.
- AI-3 `scope: task` — Docent skill contract (extends WIP item 5): lesson-
  boundary qualitative summary generation (sanitized, logged); closure-
  token emission on disclosure reconciliation.

## Downgraded Critical Findings (transparency)
- None (all critical findings carried valid justification).

## Cross-Session Backlog Footer
- BLG-sess-ret-1 · open · BLG-sess-tec-1 · open · BLG-sess-tec-2 · open
  (none resolved this session).
