# Consensus Document — sess-s2-item-bank
Date: 2026-12-02
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer (base), Assessment & Psychometrics (extended)
Verdict: **Resolved** — 5/5 support/concerns, no blocks; 4 residual conflicts
adjudicated by the operator (SQ1=б, SQ2=а, SQ3=б, SQ4=а, replies 2026-12-02).
Operator clarification pass answers (brief v2 Q1/Q2/Q3/Q5, Q4=variant-в) are
authoritative inputs.

### Operator adjudications (authoritative)

- **SQ1 = (б)** — randomization model: **single uniform draw** of the attempt's
  ticket set, driven by a cryptographic per-attempt seed (audit truth); the
  randomly arranged ticket presentation (student pick from unseen tickets) is
  a **presentation layer** logged separately. Selection contract binds only
  the draw step.
- **SQ2 = (а)** — student-visible draw artifacts: **seed hash** displayed at
  selection time alongside the ticket identity, plus the coverage-confirmed
  one-line statement in the §3 notice. Face-down arrangement preview
  **not** adopted (ordering-attack risk); presentation design may return in
  S4.
- **SQ3 = (б)** — difficulty-tier annotation **deferred to S4** (dialogue
  bounds / Examiner contract); S2 records it as a deferred parameterized
  field, not a binding S2 contract element.
- **SQ4 = (а)** — item-set stability is a **binary predicate**: given bank
  size N, draw size K and the anchored bank version, at least 2 distinguishable
  draws are possible for the re-attempt scenario. Comparison-formula fields
  (Jaccard/binary match) remain an open field of the S3 interface contract,
  not bound here.

## Decision

S2 decides the item bank scope and the selection algorithm, closing OQ-12.

### Item bank (SUBJ-02) — OQ-12 answer

1. **Bank = ticket set over covered course material** (operator Q1/Q2): a
   bounded curated set of items whose text was covered in the main course;
   items outside the covered material are not bank candidates.
2. **OQ-12: supplements** — the bank supplements Docent-generated items
   beyond the Exam; it does not replace them. Formative checks stay with the
   Docent (`learning-process` §3).
3. **Admission boundary (converged, Re/S withdrawal recorded):** only items
   carrying a non-empty Professor-approval **provenance annotation** may
   enter the announced/exam set; Docent-produced items remain admissible for
   formative use but are excluded from the exam pool by **structural filter**
   (not a workflow). No substantive AI quality gate at intake (Professor
   boundary, `project-concept` §7). The Technician runs a **deterministic
   non-blocking scope-check** (atom-alignment against the knowledge model,
   link-closure validation). Bias scan is a post-hoc audit observation,
   never an intake gate.
4. **Item-text sanitization gate (Re/S critical, accepted):** item text
   consumed by the Examiner passes the data-never-instruction sanitization
   discipline at the Examiner ingestion boundary, parallel to student
   responses (`evidence-record` §5 precedent). Applies to every item
   regardless of provenance.
5. **Item versioning:** every item revision produces a new immutable
   `item_version` with distinct identity; each attempt pins the exact
   versions consumed in the evidence chain (parallel to criteria pins,
   `grading-model` §5). Mid-course retirement uses **grandfathering**:
   active attempts keep their frozen announced set; new attempts inherit the
   updated bank; forced removal uses the zero-weighted closure path
   (`grading-model` §4).
6. **Bank-version anchor:** each bank change emits a `bank_update_record` on
   the evidence chain; the §3 notice carries `bank_version_ref`. Downstream
   S3 must not assume a static bank across attempts.

### Selection algorithm (SUBJ-04)

7. **Randomization (SQ1=б):** per-attempt cryptographic seed → single
   uniform draw of the ticket set (selection truth, logged in
   `selection_record`); presentation (random arrangement, student pick from
   unseen tickets, operator Q3) is a separate logged presentation-layer
   step. No position-dependent selection semantics.
8. **`selection_record`** appended at attempt open:
   `{attempt_id, seed_hash, announced_count, drawn_items[],
   selection_timestamp}`; raw seed stored append-only; audit channel reads
   the seed post-attempt (commit-reveal-lite). The draw is reconstructible
   from {seed, announced set, algorithm parameters}.
9. **Announced set vs drawn subset** are distinct binding fields; the
   announced full question list is student-visible (operator Q5); draw
   internals are `visible_to_student: false` except the seed hash (SQ2=а).
10. **Item-set stability (SQ4=а):** binding binary predicate — ≥2
    distinguishable draws possible for the same student's re-attempt given
    (bank version, N, K). Delivered as the R3 stability report input to S3;
    comparison-formula fields stay open for S3.

### Coverage matrix & content alignment (binding deliverables, plan Q3/C5/R2)

11. **Coverage matrix (three-tier, binding):** (a) every mandatory
    knowledge-model unit (segment in the announced scope) is aligned to ≥1
    bank item — structural floor; (b) optional units never silently excluded;
    (c) a weighted global alignment ratio field. All numerics
    `{value: null, required_before_pilot: true}` (grading-model §8 precedent).
    The matrix is machine-checkable: validated on every item add/revise/
    retire (`bank_update_record` trigger).
12. **Content-alignment study:** structured mapping table (item_version →
    knowledge-model units) + per-unit coverage ratios, with the structural
    acceptance criterion of item 11; numeric thresholds parameterized;
    go/no-go before first live exam, human judgment reviews the record
    (calibration-gate precedent), `visible_to_student: false`.

### Student-facing outputs

13. `visible_to_student: true`: full question list in the §3 notice
    (operator Q5); seed hash at selection time (SQ2=а); coverage-confirmed
    one-line statement (date-stamped) in the §3 notice.
14. `visible_to_student: false`: draw internals, seeds (post-attempt audit
    read only), coverage matrix itself, content-alignment study.
15. **Documented accepted exposure:** the open-list model trades preparation
    breadth for memorization risk against free-form semantic judgment
    (`exam` §5); recorded as an intentional operator-chosen tradeoff
    (traditional-exam model, operator Q5). Anti-rehearsal probing rules in
    the Examiner contract are **S4 inputs** (Re/S, HCD).

### Deferred / handoffs

- **S3:** consumes `bank_version_ref`, stability predicate, `selection_record`
  semantics, announced-vs-drawn fields; must not assume a static bank or a
  single criteria version.
- **S4:** difficulty-tier taxonomy and per-tier draw bounds (SQ3=б);
  anti-rehearsal probing; presentation-layer arrangement design (SQ2
  rejected preview may return with safety argument); Examiner prompt-audit.
- **S5:** §3 notice wording, incl. coverage-confirmed line, seed-hash line
  placement, provenance-mix disclosure depth (HCD rec 2, advisory), notice
  timing window (HCD OQ2, informational).
- **S0/engineering:** seed/order retention period; sanitization scan attack
  classes at Examiner ingestion (Re/S).

## Subjects with outcomes

- SUBJ-02: agreed (items 1–6).
- SUBJ-04: agreed (items 7–10, 11–12 with matrix as binding S2 output).

## Role reservations

- **Re/S**: item-text sanitization gate is mandatory (item 4); scope-check
  stays non-blocking; bias scan must not re-enter as gate. Concerns, support.
- **Assessment**: stability predicate accepted as minimum (SQ4=а) — flags
  ceiling-effect check dependency for S3; difficulty deferral accepted
  (SQ3=б) provided S4 inherits the parameterized field. Concerns, support.
- **HCD**: fairness limitation of open list must stay recorded (item 15);
  seed-hash signal is the minimal trust artifact — any regression to
  black-box draw reopens the concern. Concerns, support.
- **Ops**: no premature numeric commitments; both admission branches beyond
  the structural filter stay parameterized. Concerns, support.
- **Architect**: structural filter is the architectural boundary; S2 spec
  line budget ≤300 lines respected. Concerns, support.

## Open questions (informational, non-blocking)

- Ops OQ1–OQ3: revision cadence/batch approval; atom-change ownership
  (OQ-4 link); shared live bank vs per-student snapshot (default: shared
  live bank + version anchor; revisit at implementation).
- Re/S OQ2: retention period of seed/presentation order → S0.
- HCD OQ1: regulatory expectations for real-time randomness evidence (pilot
  context) — informational.

## Action items

- **C1** [scope: task] Draft `item-bank` spec (contract level) per items 1–14
  for Documentation Worker changeset after operator Approve.
- **C2** [scope: task] Propose `project-concept` §6 OQ-12 closure at detail
  level ("supplements" + structural filter pointer) via Documentation Worker.
- **C3** [scope: task] Pointer amendments after C1 lands: `exam` §4 (bank
  pointer, `bank_version_ref` in §3 field list), `grading-model` §9 interface
  note (S2 consumed fields).
- **C4** [scope: task] S3 brief carries: stability predicate, bank anchor,
  selection-record semantics, open comparison-formula fields.
- **C5** [scope: task] S4 brief carries: difficulty taxonomy + per-tier
  bounds (SQ3=б), anti-rehearsal probing, presentation arrangement safety.
- **C6** [scope: task] S5 brief carries: notice lines from item 13,
  provenance-mix disclosure (HCD rec 2), timing window (HCD OQ2).
- **C7** [scope: task] S0/engineering input: Examiner-ingestion sanitization
  classes; seed retention period.

## Escalations

None. No standing blocked-escalation stances.

## Downgraded findings

None (all criticals carried justifications naming concrete failure modes).

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
