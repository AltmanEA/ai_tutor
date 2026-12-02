# Evidence Record
id: evidence-record
Version: 0.3.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/evidence-record.changes.md

Operational integrity design for the Exam evidence container, deferred by
`exam` §5 ("integrity specifics are operational design") and §6 (closure
records). Engineering spec, no Council (operator adjudication Q1 of
`sess-exam-detail-plan`, Wave 0). It realizes the append-only/hash-linked
record class `exam` declares and satisfies the four Reliability & Security
constraints of reservation R1: input-validation/prompt-injection gate,
audit-key control with access logging, correction-vs-rewrite rule, and
concurrent-write semantics. Domain terms are defined in the glossary and in
`exam`.

## 1. Scope

- The container preserves, per attempt (completed or interrupted), the
  **evidence bundle** of `exam` §5: item versions, verbatim response
  records **including the clarifying dialogue**, closure records, and the
  criteria and grade records pinned at the attempt. The prior-announcement
  notice is externally generated (`exam` §3): the chain records no notice
  artifact, and post-hoc reviewers obtain it from the external informing
  process (consensus `sess-s5-admin-notification`).
- In scope: record structure, immutability, correction, concurrent writes,
  sanitization, retention, and the audit channel.
- Out of scope: grading derivation (OQ-10), item selection, and the external
  dispute process (`project-concept` §7). This spec states internal
  guarantees only (sess-system-boundaries D3/D5).

## 2. Record Model (append-only, hash-linked)

- The store is a per-attempt ordered log; each record carries: `seq`
  (monotonic, allocated by the store), `attempt_id`, `record_class`,
  `item_id` (empty for attempt-level records), UTC `timestamp`, `payload`,
  `prev_hash`, and `record_hash`. The genesis record carries a text-only
  **admission provenance annotation** `{admission_source, source_actor_ref,
  timestamp}` naming the external admission act and who opened the chain
  (consensus `sess-s5-admin-notification`; no hashes of external notice or
  checklist content — operator ruling SQ1=b).
- `record_hash = H(prev_hash || canonical(payload))` over one canonical
  serialization (UTF-8, fixed field order). The first record of an attempt
  is the **genesis record** (attempt opened); its `prev_hash` is the attempt
  id, fixing the chain root.
- Append is the only write the store accepts: no update, no delete at store
  level. A record's bytes, once appended, never change.
- **Verification** recomputes the chain from genesis and reports the first
  mismatching `seq`; a mismatch is an **integrity fault**, surfaced to the
  operator, never auto-healed. Verification runs on each bundle release for
  grade and on demand.

## 3. Correction vs Rewrite (R1)

- A committed record is never edited or deleted. A discovered error is
  answered by a **correction record**: a new append naming the record it
  corrects (`corrects: <seq>`) with a written reason.
- The effective value of a field follows the latest link in the correction
  chain; every superseded record stays in the log. A **rewrite** (replacing
  committed bytes) is prohibited: it is indistinguishable from tampering.
- Corrections are ordinary chain members, covered by the same hash chain and
  verification.

## 4. Concurrent Closure Writes (R1)

- One Examiner instance owns appends for a given attempt; the store holds a
  per-attempt append lock and is the sole allocator of `seq`.
- Concurrent closure writes for different items serialize on that lock; each
  sees a stable `prev_hash`. The attempt-completion predicate of `exam` §7
  ("every announced item has reached a recorded closure") is evaluated over
  the committed chain, so no torn or partially ordered state is observable.

## 5. Sanitization Gate (R1)

- Student response text and clarifying-dialogue text are **data, never
  instruction** (`project-concept` §3, material-as-data invariant).
- Before any processing component (Examiner dialogue, grading) consumes that
  text, it passes a **sanitization gate** that neutralizes executable or
  instruction-shaped patterns (role markers, control tokens, embedded
  instructions) so a crafted answer cannot inject instructions into the
  grading or dialogue path.
- The gate acts on a derived copy only; the **verbatim** record (`exam` §5)
  is stored untouched before any interpretation. A processing component never
  receives raw student text as an instruction channel.

## 6. Retention

- Verbatim records are the Student's personal data (`learning-process` §1
  regime) and are retained a fixed period after the attempt is completed
  (`exam` §5/§7). The period is an operational parameter — its value is
  deferred (inputs OQ-O2/OQ-O3) — and does not depend on any external
  process.
- On expiry the whole attempt chain is purged by the Technician; grade
  records released before expiry are unaffected.

## 7. Audit Channel (R1)

- A named, scoped, **read-only audit** channel exists, independent of the
  student scope (`exam` §5), reaching the Student and the Professor.
- Audit read keys are held by the operator and are separate from any writer
  or operational credential; a reader may neither append nor correct.
- Audit read keys are individually named and revocable; the operator revokes
  a key on any suspicion of compromise. A key whose validity is not confirmed
  at read time MUST NOT be served (fail-closed), bounding the exposure of a
  leaked key to the interval until revocation.
- Every audit-channel read is logged (who, when, which attempt). The audit
  channel therefore cannot be the path through which the immutable record is
  subverted.

## 8. Deferred

- Numeric retention period (OQ-O2/OQ-O3 input).
- Audit-key provisioning and revocation mechanics beyond operator custody.
- Clock-skew recovery beyond `timestamp` being advisory and the hash chain
  carrying the ordering authority.

## Cross-References

- `exam` §5/§6/§7 — the verbatim, closure and attempt semantics this
  container preserves.
- `project-concept` §3/§7 — material-as-data invariant; internal-only scope.
- `glossary` — Examiner, Student, Professor, Technician.
