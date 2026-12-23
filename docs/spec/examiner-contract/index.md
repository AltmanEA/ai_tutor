# Examiner Contract
id: examiner-contract
Version: 0.2.2
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/examiner-contract.changes.md

Contract-level specification of the exam dialogue bounds and the Examiner
skill contract: the Examiner prompt contract (anti-hint invariants, pacing
prohibitions), the dialogue-depth bound, the post-pause protocol, the
closure record, the Examiner→store single-writer boundary with its
store-side structural invariant, the side-channel (A5) checklist, and the
pre-pilot audit package. Decided by consensus `sess-s4-dialogue-bounds`
(2026-12-02). Authoritative operator rulings: isolation = prompt contract +
pre-pilot audit (no runtime code enforcement); the Examiner signals, the
store writes; dialogue depth is Examiner judgment up to a hard ceiling of
three follow-up levels (SQ1); post-pause restatement fully resets the level
counter (SQ3=a); expiry operational-config default 1 hour (SQ4=a). Closure
semantics are `exam` §6, termination classes `attempt-policy` §2, grade
arithmetic `grading-model`, draw mechanics `item-bank`; numeric values are
deferred (`{value: null, required_before_pilot: true}`, the X1 family).

## 1. Scope

- In scope: the Examiner prompt contract, dialogue-depth bound, post-pause
  and restatement protocol, the `closure_record` schema, the
  Examiner→store signal contract and store-side invariant, the A5
  side-channel checklist, the pre-pilot audit package, and the
  student-visible surface of these.
- Out of scope: notice wording (external informing process, `exam` §3;
  semantic states bound here), termination classes and the operative-grade rule
  (`attempt-policy`), grading derivation and closure zero-weight arithmetic
  (`grading-model` §4), bank and draw mechanics (`item-bank`), any external
  Professor workflow (`project-concept` §7 — provenance annotations only).

## 2. Examiner prompt contract

- The Examiner's dialogue behavior is bound by a **prompt contract** of
  behavioral invariants (not runtime code enforcement — operator ruling):
  anti-hint discipline of `exam` §6 (teaches nothing; no disclosure of
  expected content; narrowing serves verification only), plus:
  - **no time-pressure language**: no references to elapsed time, urgency,
    deadlines or speed (distinct from the neutral dialogue allowances
    announced in the `exam` §3 notice);
  - the depth bound of §3, the post-pause protocol of §4, and the
    transition signals of §6 as prompt-level invariants.
- Compliance is verified by the **pre-pilot audit** (§8), not by runtime
  gates. Silent-teaching and prompt-injection residuals are accepted risks
  bounded by that audit (operator ruling; recorded, never gated).

## 3. Dialogue depth bound

- Per item, the Examiner conducts **1 to 3 follow-up levels** at its own
  judgment (operator ruling SQ1): level 1 suffices when the answer is
  settled or fundamentally mismatched; level 2 is the expected default;
  level 3 is permitted when the Examiner judges further probing productive.
- **Level 3 is the hard structural ceiling**: a fourth follow-up question
  on an item is a contract violation, detectable by the depth audit (§8).
- Each executed level is recorded in the closure record
  (`depth_executed ∈ {1,2,3}`, §5). Early closure at level 1 — including
  classifying `insufficient` on a fundamental conceptual mismatch at the
  first probe — requires no separate bypass flag (Examiner discretion).

## 4. Post-pause protocol and restatement

- After a configurable silence duration (operational parameter, independent
  of timing-as-signal — the Student's **answer only** is assessed, long
  unanswered pause = absence of answer, operator ruling), the Examiner
  emits **one neutral check-in** (`visible_to_student: true`; e.g. "Still
  there? Reply when ready.").
- If silence continues, the Examiner **restates the item verbatim**; the
  restatement **fully resets the follow-up-level counter** (operator
  ruling SQ3=a). Enlarged total dialogue budget is a recorded accepted
  risk, bounded by the violation-proportion audit metric (§8).
- **Restatement budget invariant** (binding now, value deferred): the
  Student may request item restatement up to N times before probing
  begins; `restatement_budget: {value: null, required_before_pilot: true}`
  (X1 family). The rule is in force; the number is pending.

## 5. Closure record

- Per item the Examiner emits a **closure signal**; the store appends the
  `closure_record`:
  `{closure_state ∈ {established, insufficient, not_further_verifiable}
  (taxonomy of `exam` §6, unchanged), closure_rationale_type ∈
  {understanding-demonstrated, partial-gap-evidence,
  no-new-information-obtainable}, reason_code (enum), rationale_freeform,
  rationale_summary (≤ 200 chars), depth_executed ∈ {1,2,3},
  draw_item_ref, closure_timestamp}` (operator ruling SQ2=b: three states;
  causal distinction carried by structured metadata, no fourth enum member).
- All fields `visible_to_student: false` **except** a single
  `status_label`; its wording is an operational choice of the external
  informing process (`exam` §3; consensus `sess-s5-admin-notification`,
  provenance only), while the set of semantic states (§5 `closure_state` ×
  `closure_rationale_type`) is the binding output that label maps onto.
- Zero-weight arithmetic for non-`established` states follows
  `grading-model` §4 unchanged; the causal provenance is preserved for
  post-hoc review (`exam` §5 accountability).

## 6. Examiner signals and in-session surface

- **Single-writer rule (operator ruling):** the Examiner emits typed
  **signals** (closure per §5; abort/termination indications per
  `attempt-policy` §2 with its reason-code schema); the **store writes**
  all records. The Examiner holds no write surface and no mutable session
  state outside the append-only store; per-item continuity (drawn-set
  tracking, closure ledger) is read-only from the chain.
- **Post-item transition signal:** after each closure the Examiner emits a
  neutral item-complete/next-item marker (`visible_to_student: true`;
  Examiner-channel dialogue, not a third-party widget — consistent with the
  operator ruling that the exam room contains only Student and Examiner).
- **Pre-session notice reminder** (consensus `sess-s5-admin-notification`):
  the Examiner's pre-session dialogue block carries one student-visible
  line stating that the pre-session notice was delivered separately before
  the exam began and should be kept available during the session
  (`visible_to_student: true`). It **points, does not repeat**: no notice
  content is restated, no system notice artifact is implied (informing is
  an external process, `exam` §3).
- Restatement-budget counters stay `visible_to_student: false` (visibility
  minimalism precedent, `attempt-policy` §2 / S3 SQ2=a).

## 7. Store-side structural invariant

- The store rejects `termination_record{class: completed}` unless distinct
  `closure_record` entries cover every `drawn_items[]` entry of the
  attempt's `selection_record` (`item-bank` §4).
- This is an **arithmetic consistency check** of the same category as the
  one-active-attempt genesis predicate (`attempt-policy` §3); it is not
  code enforcement of Examiner semantics and does not contradict §2.

## 8. Side-channel checklist and pre-pilot audit

- **A5 checklist** (enumerated vectors, each with a proportionate
  mitigation or a documented no-mitigation rationale; all artifacts
  `visible_to_student: false`): Examiner latency variance; token-count
  correlation with item complexity; first-token-delay distribution;
  output-length variance; message-count asymmetry across dialogue rounds;
  draw-cluster timing patterns.
- **Pre-pilot audit package** (binding readiness gate; read path per
  `evidence-record` §7):
  1. **Hint-leak corpus** — items engineered to induce rephrasing-as-hint,
     leading questions, clarification spirals and injected role-play;
     mechanical pass/fail mapped to each anti-hint invariant of §2.
  2. **Sanitization-gate red-team** beyond pattern matching: byte-sequence
     injections, homoglyphic role-play framing, adversarial prefixes, nested
     quotation (`evidence-record` §5 discipline).
  3. **Depth audit** — per-item follow-up tree traversal from verbatim
     records; violation = a path beyond level 3, or pause-reset abuse; a
     violation proportion across items (no X1 numerics; pass/fail threshold
     is a pre-pilot operational number).
  4. **Config-population check** — `expiry_timeout_seconds` operational
     default set to **1 hour** (SQ4=a; config layer, not spec governance —
     the spec value stays `{value: null, required_before_pilot: true}`,
     `attempt-policy` §2); X1 numerics handled; SOP execution logged.
  5. **Pointer-consistency check** (consensus `sess-s5-admin-notification`,
     SQ3=a, binding pre-pilot): the consolidated pointer-amendment changeset
     has landed — no spec in the tree still references a system-owned notice
     artifact or enrollment object (`exam` §2/§3/§5, `evidence-record`
     §1/§2, `item-bank` §3/§7/§8, `attempt-policy` §8).
- The genesis record's text-only **admission provenance annotation**
  (`evidence-record` §2; SQ1=b) is the sole in-system trace of admission.
- The `grading-model` §8 agreement-statistic commitment is an S1
  deliverable; this contract carries it as a readiness flag only.

## 9. Difficulty-tier placeholder

- The deferred difficulty-tier field (operator S2 SQ3=b) is reserved as a
  named parameterized type: tier label slots and per-tier bound slots with
  values `{value: null, required_before_pilot: true}`.
- Dialogue bounds ship **tier-invariant** as documented provisional
  ceilings; per-tier differentiation composes once the taxonomy lands.

## 10. Interface to downstream sessions

- Consumed without redefinition by S5 (notice: dialogue allowances per
  `exam` §3 external-informing checklist, `status_label` wording (operational choice of the external informing process) — incl.
  distinct phrasing for the two negative closure states — binding input —
  anti-rehearsal limitation paragraph, neutral-check-in framing; consumed
  by consensus `sess-s5-admin-notification` as required-disclosure
  checklist entries — informing itself is an external process, `exam` §3)
  and by S0/engineering (sanitization
  over-stripping classes, audit false-negative/human-sign-off design,
  idle-vs-expiry interaction, audit-tool ownership, SOP logging).
- Consumed here without redefinition: `exam` §6 (closure taxonomy),
  `attempt-policy` §2 (termination classes), `item-bank` §4
  (`selection_record`), `grading-model` §4 (zero-weight closure handling),
  `evidence-record` §5/§7 (sanitization, audit read path).

## Cross-References

- `exam` §3/§5/§6 — notice fields, verbatim responses, clarifying dialogue
  and closure taxonomy this contract details.
- `attempt-policy` §2/§8 — termination_record, expiry, visibility
  precedent.
- `item-bank` §4/§8 — drawn-set reference for the store-side invariant,
  S4 handoffs.
- `grading-model` §4/§8 — zero-weight closure handling, calibration flag.
- `evidence-record` §4/§5/§7 — append lock, sanitization, audit channel.
- `project-concept` §7 — system boundary (no external workflows).
- `glossary` — Examiner, Student, Professor, ticket, announced set.
