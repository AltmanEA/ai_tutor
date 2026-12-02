# Item Bank
id: item-bank
Version: 0.1.3
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/item-bank.changes.md

Contract-level specification of the exam item bank and the selection
algorithm: bank structure and admission, item versioning and lifecycle, the
draw contract (`selection_record`), the binding knowledge-model coverage
matrix, and the content-alignment study. Decided by consensus
`sess-s2-item-bank` (2026-12-02, operator approve 2026-12-02), closing the
item-bank half of `project-concept` OQ-12; the operator clarification-pass
answers (bank = ticket set over covered material; student-visible question
list; SQ1=b draw model) are authoritative inputs. Principle-level exam
semantics live in `exam`; the integrity container is `evidence-record`; the
grade contract is `grading-model`. Numeric parameters are deferred
(`{value: null, required_before_pilot: true}`, the `grading-model` §8
pattern).

## 1. Scope

- In scope: bank composition and admission, item versioning and lifecycle,
  the selection algorithm and its audit artifacts, the coverage matrix, the
  content-alignment study, and the student-visible surface of these.
- Out of scope: attempt policy and the operative-grade rule (S3), dialogue
  bounds and the Examiner contract (S4), notice wording (S5), grading
  derivation (`grading-model`), and any external Professor workflow
  (`project-concept` §7 — provenance annotations only).

## 2. Bank composition and admission

- The bank is a **ticket set** over the course: each **ticket** is one exam
  question (or question cluster) whose content was covered in the main
  course. Questions beyond the covered material are not bank candidates.
- **OQ-12 answer: supplements.** The bank supplements, and does not replace,
  Docent-generated items beyond the Exam; formative checks stay with the
  Docent (`learning-process` §3).
- **Admission (structural filter).** Only items carrying a non-empty
  Professor-approval **provenance annotation** may enter the announced/exam
  set (annotation semantics: `project-concept` §7 — a clause naming the
  external approval, not a modeled workflow). Docent-produced items are
  admissible for formative use only and are excluded from the exam pool by
  this structural filter, not by a runtime review workflow.
- **Deterministic scope-check.** Before an item is stored, the Technician
  runs a non-blocking deterministic check: the item names its aligned
  knowledge-model units (§5) and passes structural validation (naming,
  link closure per `knowledge-model` §3–§4). The check catches data errors;
  it is not a content-quality gate — content validity remains the
  Professor's domain.
- **Sanitization at ingestion.** Item text consumed by the Examiner passes
  the data-never-instruction sanitization discipline of `evidence-record` §5
  at the Examiner ingestion boundary, on every item regardless of provenance
  (derived-copy rule applies; stored text untouched).

## 3. Item versioning and lifecycle

- An **item version** is an immutable revision: any change to item text,
  alignment, or metadata produces a new `item_version` with a distinct
  identity under the same `item_id`; old versions persist for evidence
  integrity.
- Every item version creation/revision emits a `bank_update_record` on the
  evidence chain (parallel to criteria pins, `grading-model` §5); the
  external informing process references (`bank_version_ref`) the latest
  such record at attempt open (`exam` §3 checklist). Downstream sessions
  MUST NOT assume a static bank across attempts.
- **Retirement** marks an `item_version` retired via a new chain record; a
  retired version can never enter a new announced set.
- **Grandfathering.** An active attempt keeps its announced set and pinned
  item versions frozen at attempt open regardless of later bank changes. If
  an item must be forcibly removed mid-attempt, its closure follows the
  zero-weighted closure path of `grading-model` §4 with the rationale
  naming the retirement.

## 4. Selection algorithm

- **Draw model (operator SQ1=b).** One **uniform random draw** of the
  attempt's ticket set from the announced set, driven by a per-attempt
  cryptographically seeded RNG (the selection truth). The presentation
  layer — tickets arranged in random order, the Student picking one from
  unseen tickets — is a separate logged step with no selection semantics
  (theater of the traditional pick; `exam` §4/§6 unaffected).
- **`selection_record`.** At attempt open the store appends:
  `{attempt_id, seed_hash, announced_count, drawn_items[],
  selection_timestamp}`. The raw seed is stored append-only in the attempt
  chain and is readable only through the `evidence-record` §7 audit channel
  (commit-reveal-lite: the hash commits at selection, the seed reveals to
  audit post-attempt).
- **Reconstructibility.** The draw is exactly reproducible from
  {seed, announced set, algorithm parameters}; an auditor can verify that
  the presented set matches the recorded draw.
- **Announced set vs drawn subset** are distinct: the announced set is the
  full bank question list published to the Student via the external
  informing process (`exam` §3); the drawn subset is what the attempt
  covers.

## 5. Coverage matrix (binding requirement)

- The coverage matrix maps each `item_version` to knowledge-model units
  (segments/atoms per `knowledge-model` §2–§3) and carries a **three-tier
  binding predicate**:
  1. **Mandatory units** (segments inside the announced exam scope): each
     is aligned to at least **1** bank item — a structural floor, not a
     deferred parameter;
  2. **Optional units**: never silently excluded — alignment status is
     recorded for every unit;
  3. **Weighted global alignment ratio**: a recorded aggregate with the
     same deferred-numeric pattern.
- The matrix is machine-checkable: re-validated on every `item_version`
  create/revise/retire (triggered by `bank_update_record`); a violated
  floor blocks readiness, not the chain append.
- Item-set **stability predicate** (S3 input, operator SQ4=a): given bank
  version, size N and draw size K, at least two distinguishable draws are
  possible for the re-attempt scenario. Comparison-formula fields are
  bound by `attempt-policy` §5 (`jaccard_similarity`,
  `ticket_overlap_set`, ceiling predicate) — consumed, not redefined
  here.

## 6. Content-alignment study

- Deliverable: the structured mapping table (`item_version` → units) plus
  per-unit coverage ratios, with the acceptance criterion structurally
  defined in §5 and numeric thresholds deferred per the §5 pattern.
- Go/no-go before the first live exam, mirroring the `grading-model` §8
  readiness gate: a human judgment reviews the study record before the gate
  flips (`visible_to_student: false`).

## 7. Student-visible outputs

- `visible_to_student: true` (delivered through the external informing
  process per `exam` §3 — required-disclosure checklist entries, not
  system-rendered content, consensus `sess-s5-admin-notification`): the
  full question list of the announced set (operator ruling); the
  `seed_hash` line shown at selection time alongside the ticket identity
  (operator SQ2=a, a trust signal proving the draw was committed before
  the pick); the date-stamped coverage-confirmed statement.
- `visible_to_student: false`: the raw seed (audit read only post-attempt),
  the coverage matrix itself, the content-alignment study, presentation
  internals.
- **Documented accepted exposure:** publishing the question list trades
  breadth-of-examination for preparation-memorization risk against
  free-form semantic judgment (`exam` §5); recorded as an intentional
  operator-chosen traditional-exam tradeoff. Anti-rehearsal probing is an
  Examiner-contract concern (S4 input).

## 8. Interface to downstream sessions

Binding outputs consumed without redefinition: S3 — `bank_version_ref`,
stability predicate, `selection_record` semantics, announced-vs-drawn
fields, `item_version` pins; S4 — anti-rehearsal inputs, deferred
difficulty-tier field (operator SQ3=b), presentation-layer arrangement
safety surface; S5 — §7 disclosure entries, consumed as required-disclosure
checklist items for the external informing process (`exam` §3, consensus
`sess-s5-admin-notification`); engineering (S0 layer) —
seed retention period, Examiner-ingestion sanitization classes.
- S4 handoffs consumed (consensus `sess-s4-dialogue-bounds`, 2026-12-02):
  anti-rehearsal carried by the depth bound of `examiner-contract` (its
  "Dialogue depth bound"); difficulty-tier placeholder reserved
  (`examiner-contract`, "Difficulty-tier placeholder");
  presentation-arrangement safety bound within the Examiner-channel
  surface (`examiner-contract`, "Examiner signals and in-session surface").

## Cross-References

- `exam` §3–§7 — notice, items, attempts this bank serves.
- `evidence-record` §2/§5/§7 — chain, sanitization, audit channel.
- `grading-model` §4–§5 (zero-weighted closure, criteria pins), §8
  (readiness-gate pattern) and its interface-contract section.
- `knowledge-model` §2–§4 — units, naming, links the matrix maps to.
- `project-concept` §6 OQ-12 (closed), §7 — boundary.
- `glossary` — item bank, ticket, announced set, Examiner, Professor,
  Docent, Technician, segment, atom.
