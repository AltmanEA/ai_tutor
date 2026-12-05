# Consensus Document — Technician write-gates (sess-technician-write-gates)

Date: 2026-12-05 · Mode: operational fallback v2.0.0 · Roles: Architect,
Reliability & Security Specialist, Human-Centric Designer (Core) + Data
Stewardship Compliance Specialist (Extended, analyzer-recommended, accepted)

## Verdict

**Resolved** — all four roles `agree` / `support` after one discussion round.
No blocks, no disagreements, no critical findings downgraded.

## Decisions

### D-1 · Single gate-chain model with {accept, reject} taxonomy (SUBJ-001..005)
All five mechanisms are one uniform append-boundary gate chain evaluated per
token append. Minimal reject taxonomy: **{accept, reject}** with a reason code
identifying the failed gate; no quarantine (rejected whole; quarantine states
were rejected as a second-truth/UX-leak surface). Silent passes prohibited:
every append attempt produces accept or reject; rejects enumerate into the
step audit journal.

### D-2 · Count-once checksum anchored in the step-open announcement (SUBJ-001)
The "announced step scope" is the **step-open announcement event** logged in
the existing step audit journal (`learning-process` §3 precedent — rejections
and mode selections already log there; not a new stored category;
`version_token` NOT used — S-B ownership respected). Auditor reconciliation:
announce-event declared scope vs evidence tokens carrying that `step_id` →
equality check. The checksum's **catch-set** (duplicate/misfiled tokens) and
**blind-spot-set** (a Docent silently withholding tokens) must be stated
explicitly in the annex; withheld-token surplus/deficit by a compromised
Docent is a **documented residual risk** under the two-layer formative floor
(D-5): bounded to formative context, no cross-substrate leak.

### D-3 · Monotonic ordering owned by the Technician (SUBJ-002)
Mechanical sequence check at append against last-seen `step_id`;
out-of-order/duplicate appends are rejected. The **logical ordering envelope
is owned by the Technician**, not reassembled by readers; gaps in stored
`step_id`s are tolerated and recorded. Post-hoc insertion / replay is
undetected without a hash chain — **documented accepted residual risk** under
D-5's proportionate formative floor (no crypto guarantees promised).

### D-4 · Purpose-flag immutability; zero-token audit via journal (SUBJ-003)
A purpose flag (`brief_review`) emitted on an announcement is **irrevocable
and non-mutable** — committed alongside the opening announcement; no
transition log exists (nothing mutable to log; closes the retraction/
relabeling laundering vector). The zero-token audit signature is
**negatively auditable, bounded by positive proof**: flagged announcements are
enumerable from the step audit journal; the stored fact is "for every flagged
announcement in the journal, zero evidence tokens carry its `step_id`".
Audit secrecy extends to the **output layer** (HCD): evidence-free steps
carry zero Student-visible differentiation from evidence-bearing steps
(turn structure, acknowledgment patterns, tone) — classified **promise-bound**
per docent-explain §7, written as a binding self-enforced prohibition, not
an auditability claim.

### D-5 · retention_class: default-deny, structurally separated exam class (SUBJ-004)
Unclassified writes **fail closed** (default-deny, aligned with storage-v2
D-4 substrate rejection of unannotated writes). The exam-retention class may
be assigned **only by Professor-authenticated exam-side workflows**; the
formative append path is **structurally incapable** of carrying the exam tag
(the gate rejects exam-class values outside the exam write flow) — inheritance
impossible by construction, not advisory. Class correctness is audit-replayable
via the recorded class matched against write-path provenance already on the
token (no new field).

### D-6 · Re-offer counter is a pure derived read (SUBJ-005)
No stored counter state: the `{student, item, sense}` re-offer count is
recomputed from stored step-evidence tokens plus the Professor-set ceiling
config. Consequences accepted: lifetime is automatic (dies with the evidence
— no purge residue, no closure marker), minimization satisfied structurally.
Ceiling reading obligates the Docent to diversify; the diversification
obligation targets **semantic-contextual novelty**, not surface renaming —
promise-bound, documented alongside docent-explain's farm-detection honesty
limit. Mechanical enforcement at the boundary: rejects referencing retired
`item_id`s (silent non-increment vs rejection signal deferred to drafting).

### D-7 · Step audit journal as sole audit enumeration surface (cross-cut)
Flagged announcements and rejected writes enumerate into the **existing step
audit journal** (`learning-process` §3) — no parallel log, no new category.
Journal entries inherit the retention class of their originating step; purge
execution defers to S-C.

### D-8 · BLG-sess-tec-1 / BLG-sess-tec-2 boundary disposition (plan item 2)
Litmus run by all roles, unanimous: **both stay deferred**. BLG-sess-tec-1
(material-author trust / prompt-injection via content) — a token-boundary gate
is the wrong carrier for content trust; requires an input-validation layer
(material pipeline), no write-boundary component. BLG-sess-tec-2
(well-algorithmizable task attribution) — a classification/policy decision with
no system-component requirement at this boundary. Provenance annotations only.
Operator disposes formally.

## Subjects — outcomes
- SUBJ-001 count-once checksum — agreed (D-2)
- SUBJ-002 monotonic ordering — agreed (D-3)
- SUBJ-003 purpose-flag gate + zero-token + secrecy — agreed (D-4)
- SUBJ-004 retention_class enforcement — agreed (D-5)
- SUBJ-005 re-offer counter mechanics — agreed (D-6)

## Role reservations (non-blocking)
- Architect: journal spec must guarantee the step-open event carries an
  explicit expected-scope value (else D-2 anchor is ambiguous) — verify at
  annex drafting.
- R&S: zero-token is negative audit bounded by journal enumeration; §7a
  wording in docent-explain must not overstate completeness.
- HCD: output-layer uniformity promise-bound; dev-mode/debug surfaces must
  not expose per-step token counts (configuration gate).
- Data Stewardship: journal entries for never-appended (immediately rejected)
  steps — existence unconditional; BLG-sess-pro-3 stale-lookup ambiguity
  carried.

## Open questions — operator disposition (2026-12-05)
- OQ-A (journal scope value, dev-mode channels): **left to drafting** —
  resolved in annex text (operator ruling); annex §3/§8 record the announce
  scope and journal enumeration; dev-mode exposure is an implementation
  guard, not a concept-level decision.
- OQ-B (gate granularity): **per-token** — annex §2 binds per-token
  evaluation (operator ruling).
- OQ-C (`step_id` reuse on abort): **never reused** — annex §4 (operator
  ruling).

## Promotion gate disposition (operator, 2026-12-05)
- BLG-new-1 (§7a overstatement): **DISMISS** — resolved in-session: the
  bounded wording shipped directly in annex §5 (no backlog entry; AI-3
  closed by landing, `docent-explain` §7a text untouched, bound carried by
  the S-A annex pointer context).
- BLG-sess-tec-1 / BLG-sess-tec-2: **defer** confirmed (D-8) — remain open
  in backlog with litmus provenance.

## Action items
- AI-1 (`scope: task`): draft annex spec `technician-write-gates` 0.1.0
  (Abstraction: format; precedents docent-explain / examiner-contract) from
  D-1..D-7; pointer from `learning-process` §4. Anti-stub check at approve.
- AI-2 (`scope: task`): verify step audit journal wording in
  `learning-process` §3 supports scope-bearing announce events; adjust
  pointer phrasing only (ownership stays with learning-process).
- AI-3 (`scope: project`): docent-explain §7a zero-token claim needs
  bounded wording ("negative audit bounded by journal enumeration") — small
  prose amendment to a landed annex. `scope: project · origin:
  sess-technician-write-gates/reliability-security-specialist · review: R1 ·
  subjects: SUBJ-003 · severity: medium · summary: §7a zero-token audit
  overstates completeness of negative proof · impact: reviewers may
  over-trust absence-only evidence · hash: sha256:pending`
- AI-4 (`scope: task`): carry to S-B — version_token issuance/validation +
  BLG-sess-pro-1 policy; confirm no S-A decision assumed a read-path token
  field.

## Project-Wide Findings
- [ ] BLG-new-1 · [medium] · docent-explain §7a zero-token audit overstates
  completeness of negative proof · why: absence-only evidence risks
  over-trust in audits · approve/dismiss/defer?
  (dup of AI-3; promotion gate below)

## Backlog visibility
BLG-sess-tec-1 disposed deferred (D-8) · BLG-sess-tec-2 disposed deferred
(D-8) · BLG-sess-pro-1 open (S-B) · BLG-sess-pro-3 open (S-C, referenced D-6)
· BLG-sess-ret-1 · BLG-sess-doc-1 · BLG-sess-exp-1 · BLG-sess-pro-2 ·
BLG-sess-doc-2 — unchanged this session.
