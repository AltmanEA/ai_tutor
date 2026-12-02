# Consensus Document — sess-s4-dialogue-bounds
Date: 2026-12-02
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer (base), Assessment & Psychometrics, Learning Sciences
(extended; analyzer variant A, operator-approved)
Verdict: **Resolved** — 4/5 agree, 2 concerns (Re/S, HCD; no blocks);
residual conflicts adjudicated by the operator (SQ1=three-level Examiner
discretion, SQ2=b, SQ3=a, SQ4=a, replies 2026-12-02). Operator
clarification-pass answers (brief v2: prompt-contract isolation + pre-pilot
audit; Examiner signals / store writes; two-level depth; answer-only
assessment, pause = absence; room = Student + Examiner) are authoritative
inputs; SQ1 restates the depth mandate (see item 2) and supersedes the
brief's two-level formulation at operator authority.

### Operator adjudications (authoritative)

- **SQ1** — dialogue depth bound: maximum **three** follow-up levels;
  the Examiner **decides autonomously** how many levels to run per item
  (1, 2 or 3). Neither fixed-two nor automatic convergence round adopted;
  depth is Examiner judgment inside a hard structural ceiling of 3.
  The CA-3 two-level "sufficient understanding" statement is superseded
  by this ruling; 2 remains the expected default, 3 permitted when the
  Examiner judges it productive, 1 permitted when the answer is settled
  (or fundamentally mismatched) at first probe.
- **SQ2 = (b)** — closure taxonomy stays the three `exam` §6 states;
  causal distinction carried by a structured `closure_rationale_type`
  metadata field (no fourth enum member; Maximum simplicity).
- **SQ3 = (a)** — post-pause verbatim restatement **fully resets** the
  follow-up level counter (recovery priority; enlarged total budget
  recorded as accepted risk, bounded by the audit proportion metric).
- **SQ4 = (a)** — expiry operational-config default **1 hour**; the spec
  value stays `{value: null, required_before_pilot: true}`.

## Decision

S4 decides the exam dialogue bounds and the Examiner skill contract at
contract level.

### Dialogue bounds & closure (SUBJ-05)

1. **Examiner prompt contract** (binding behavioral invariants, values
   X1-deferred where numeric): anti-hint invariants (`exam` §6 consumed:
   teaches nothing, no expected-content disclosure, narrowing for
   verification only); **prohibition of time-pressure language** (no
   elapsed-time, urgency, deadline or speed references; distinct from
   the §3 notice's neutral allowances — LS rec-5, adopted).
2. **Depth bound (operator SQ1):** per item the Examiner runs 1–3
   follow-up levels at its own judgment; **level 3 is a hard structural
   ceiling** (a fourth follow-up is a contract violation, auditable).
   Each executed level recorded (`depth_executed`, 1..3). Expected
   default 2 (retained pedagogy from the CA-3 answer); early closure at
   1 permitted — including level-one fundamental-mismatch classification
   as `insufficient`, no separate bypass flag needed (Assessment rec-3
   absorbed: Examiner discretion makes it moot).
3. **Post-pause protocol** (LS rec-2 + HCD rec-4 merged): after a
   configurable silence duration, the Examiner emits one neutral
   check-in (`visible_to_student: true`, e.g. "Still there? Reply when
   ready."); if silence continues, the Examiner restates the item
   **verbatim**; the restatement **fully resets** the level counter
   (SQ3=a). Pause duration is an operational parameter (independent of
   timing-as-signal; operator Q4 holds: only the student's answer is
   assessed; long pause without recovery = absence of answer → the item
   closes via the `exam` §6 closure mechanics).
4. **Restatement budget invariant ships now, value deferred:** the
   Student may request item restatement up to N times before probing
   begins (`{value: null, required_before_pilot: true}`, X1 family; the
   rule binding, the number pending — HCD rec-2).
5. **Closure record** (`closure_record` appended per item; SQ2=b):
   `{closure_state ∈ {established | insufficient | not_further_verifiable}
   (exam §6), closure_rationale_type (structured distinction:
   partial-gap-evidence | no-new-information-obtainable |
   understanding-demonstrated), reason_code enum, rationale_freeform,
   rationale_summary (≤200 chars), depth_executed 1..3, draw_item_ref,
   closure_timestamp}`. All fields `visible_to_student: false` except a
   single `status_label` (wording S5-owned, semantic states S4-owned —
   the S4/S5 ownership split is binding). Zero-weight arithmetic of
   `grading-model` §4 unchanged; causal provenance preserved
   (Assessment critical resolved via metadata, not taxonomy).
6. **Post-item transition signal:** after each closure the Examiner
   emits a neutral item-complete/next-item marker (`visible_to_student:
   true`; Examiner-channel dialogue, not a third-party widget —
   operator Q5 consistent; HCD rec-1).
7. **Item-to-item continuity:** the Examiner contract declares carried
   state across items within one attempt (drawn-set tracking,
   closure ledger) read-only from the chain; no Examiner-owned mutable
   session state outside the append-only store (Architect finding 4).

### Examiner contract & store boundary (SUBJ-06)

8. **Single-writer rule (operator Q2, fixed):** the Examiner emits
   closure/abort **signals** (typed events with the reason-code schema
   of item 5); the **store writes** all records (`closure_record`,
   `termination_record`). No Examiner write surface.
9. **Store-side structural invariant (C1):** the store rejects
   `termination_record{class: completed}` unless distinct `closure_record`
   entries cover every `drawn_items[]` entry of the `selection_record`
   — arithmetic consistency of the same category as the
   `attempt-policy` §3 genesis predicate; not code-enforced isolation of
   Examiner semantics (Re/S rec-1 + Architect rec-1 converged).
10. **Isolation model (operator Q1, fixed):** anti-hint/anti-teach
    discipline = prompt contract + pre-pilot adversarial prompt-audit;
    no runtime code enforcement committed. Residual risks (silent
    teaching via framing; prompt injection) accepted with the bounded
    controls of items 11–12 (Re/S reconciliation).
11. **A5 side-channel checklist (explicit enumeration):** latency
    variance, token-count correlation, first-token-delay distribution,
    output-length variance, message-count asymmetry, draw-cluster
    timing; each with proportionate mitigation or documented
    no-mitigation rationale; LLM-native vectors included (Architect
    rec-5 + Re/S rec-2). All `visible_to_student: false`.
12. **Pre-pilot audit package** (binding readiness gate, evidence-record
    §7 read path): (a) hint-leak corpus — items engineered to induce
    rephrasing-as-hint, leading questions, clarification spirals,
    injected role-play; mechanical pass/fail mapped to each anti-hint
    invariant (Assessment rec-4 + Re/S); (b) sanitization-gate red-team
    beyond pattern matching: byte-sequence, homoglyphic role-play,
    adversarial prefixes, nested quotation (Re/S rec-5); (c) depth-audit
    traversal: per-item follow-up tree, violation = path beyond level 3
    or reset-abuse, reported as violation proportion across items
    (Ops rec-2); (d) config-population check: expiry default set (item
    14) and X1 numerics handled (Ops rec-5).
13. **Difficulty-tier placeholder:** tier field reserved as named
    parameterized type (tier label slots + per-tier bound slots, values
    `{value: null, required_before_pilot: true}`); dialogue bounds ship
    tier-invariant as provisional ceilings with documented provisional
    status (Architect rec-4, Assessment rec-3; S2 SQ3=b consumed).
14. **Expiry:** operational-config default **1 hour** for
    `expiry_timeout_seconds` (SQ4=a; config layer, not spec governance);
    spec keeps `{value: null, required_before_pilot: true}`; manual
    cleanup SOP until X1 numerics; manual SOP execution logged
    (attempt-policy §2/§6 consumed, not redefined).

### Student-facing surface (A3 annotations)

15. `visible_to_student: true`: check-in message (item 3), post-item
    transition marker (item 6), per-item `status_label` (item 5, wording
    S5-owned). `visible_to_student: false`: closure taxonomy internals,
    reason codes, rationale fields, depth ledger, A5 artifacts, tier
    fields. Notice-field additions hand to S5 (HCD fairness framing:
    distinct labels for the two negative states, anti-rehearsal
    limitation paragraph — advisory inputs, S5 owns wording).

## Subjects with outcomes

- SUBJ-05: agreed — items 1–7.
- SUBJ-06: agreed — items 8–14; surface 15.

## Role reservations

- **Re/S**: prompt-injection residual accepted per operator Q1, bounded
  by items 11–12; asks that audit false-negative limits (mechanical
  audit cannot prove resistance to unseen variants) be stated in the
  audit plan; sanitization over-stripping risk (legitimate metaphor /
  code-in-text / quoted material) handed to S0. Concerns, support.
- **Assessment**: SQ1 supersedes two-level sufficiency — recorded as
  operator authority; residual: no runtime anti-hint enforcement, hint
  leakage remains the top validity threat (bounded by 12a, accepted).
  Calibration-statistic commitment is S1's (flag E3); calibration
  reviewer = named calibrator authority, Professor annotates provenance
  only (OQ3 resolved). Support/concerns.
- **HCD**: closure `status_label` distinctness for the two negative
  states is a binding input to S5 (not just advisory): the student must
  perceive why an item ended. Restatement-budget visibility kept opaque
  (S3 SQ2=a precedent). Support/concerns.
- **Ops**: expiry 1h config default + SOP logging mandatory;
  violation-proportion pass/fail threshold to be set before pilot
  (advisory pre-pilot number, not spec); owner of export/audit tooling
  format TBD. Agree.
- **Architect**: no Examiner-owned mutable state anywhere; store-side
  invariant is the only validation layer added. Support/concerns.
- **Learning Sciences**: SQ3=a full reset accepted with recorded risk
  of budget enlargement (bounded by audit proportion); anti-rehearsal
  limitation against public list = accepted limitation, surfaced via S5
  notice paragraph. Agree.

## Open questions (informational, non-blocking)

- Audit false-negative ceiling: human judgment role in prompt-audit
  sign-off (Re/S OQ1).
- Attacker-sophistication assumption for the residual-risk model
  (Re/S OQ2) → S0 threat-model input.
- Convergence-gaming of level 3 by prepared students (LS OQ1) — bounded
  by depth audit; revisit with X1 numerics.
- Per-item idle vs attempt-level expiry interaction (Architect OQ2) →
  S0 operational design.

## Action items

- **E1** [scope: task] Draft the Examiner skill-contract + dialogue-bounds
  spec sections per items 1–15 for the Documentation Worker changeset
  after operator Approve (new spec document `examiner-contract`; closes
  `exam` §6 dialogue-bounds deferral family with pointers).
- **E2** [scope: task] `exam` §6 pointer amendment (dialogue bounds and
  closure-record contract now defined by the S4 spec) + `item-bank` §8
  S4-handoff closure note + `attempt-policy` §8 consumed-by note.
- **E3** [scope: task] Pre-pilot readiness checklist (item 12): hint-leak
  corpus, sanitization red-team, depth audit, config population,
  `grading-model` §8 statistic-commitment flag (S1 dependency carried).
- **E4** [scope: task] S5 brief carries: `status_label` semantic states
  (distinctness binding for negative states), anti-rehearsal limitation
  paragraph (LS), dialogue-allowance announcement fields (`exam` §3),
  notice-pacing boundary (neutral check-ins are Examiner-channel).
- **E5** [scope: task] S0 brief carries: sanitization over-stripping
  classes, audit false-negative/human-sign-off design, idle-vs-expiry
  interaction, export/audit-tool ownership, SOP logging.
- **E6** [scope: project] Boundary-litmus note for A4 re-audit: item 14
  expiry is cleanup (not capping), consistent with the S3 external-cap
  ruling; Examiner-channel pacing signals are not external surfaces.

## Escalations

None standing. Re/S round-0 escalation claim reconciled and dropped in
round 1; HCD blocked-in-scope downgraded to concerns in round 1.

## Downgraded findings

- Assessment closure-state critical resolved to accepted structure
  (SQ2=b). Re/S prompt-injection critical reclassified to accepted
  residual risk per operator Q1 with bounded controls (transparency:
  reclassification driven by operator authority, not severity argument).

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
