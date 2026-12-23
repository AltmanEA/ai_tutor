# SOP: Opening an Exam Evidence Chain (chain-open)

Status: operational guidance (implementation file, outside Documenter —
consensus `sess-s5-admin-notification`, Ops rec 4: "operational guidance,
WIP-level, not spec"). Carrier for the F4 action item.
Owner: Technician (per `exam` §2: student-scoped, Technician-mediated access).
Applies to: `evidence-record` §2 (genesis record), `attempt-policy` §2/§6.

## Purpose

The evidence chain for one exam attempt is append-only and hash-linked
(`evidence-record` §2); it cannot be rewritten. Its **first record — the
genesis record** is entered by a human Technician on the basis of an external
fact: the Professor admitted the Student to the exam (`project-concept` §7 —
admission is outside the system). This SOP fixes that manual action so every
chain opens the same way and the audit channel (`evidence-record` §7) can
reconstruct *who opened this chain, when, and on whose admission*.

## Preconditions (external, verified by Technician before opening a chain)

1. The Student is on the Professor-approved course roster; admission is
   decided by the **external** process (`project-concept` §7). The system
   neither routes, tracks, nor resolves admission — the Technician confirms
   the admission decision through the external channel (verbal or written
   confirmation from the Professor or their designee; the retrieval of that
   artifact is external-process design).
2. No unclosed chain exists for that Student (`attempt-policy` §3 — a genesis
   record is rejected while an unclosed chain exists; store-enforced
   one-active-attempt predicate). Confirm via the store's active-attempt query;
   if a chain is open, do **not** open a second — complete the existing one.
3. If a bank mid-cycle re-informing event occurred since the roster's
   announcement, verify through the external informing process that the Student
   was informed of the changed announced set (external-process obligation,
   consensus `sess-s5-admin-notification` item 9(iv); not modeled; not a system
   artifact — the bank-version disclosure entry itself is `item-bank` §7).

## Procedure

1. **Identify the actor.** Record your own identity as `source_actor_ref`
   (Technician identity per the operator-maintained Technician register; a
   person operating this tooling must be a named Technician, never an
   anonymous session).

2. **Identify the Student.** Resolve the intended `student_id` from the
   admission you confirmed in precondition 1 (the student reference comes from
   the external roster, never typed free-form).

3. **Create the genesis record.** Via the store's chain-open call (attempt
   opened), enter the genesis record's text-only **admission provenance
   annotation** (`evidence-record` §2, operator ruling SQ1=b — text-only, no
   hashes of external notice or roster):
   - `admission_source` — free-text naming the external admission event
     (e.g. "Professor <name>, course <id>, roster dated <date>").
   - `source_actor_ref` — the Technician identity (step 1) that confirms the
     external admission. **Not** the Professor's identity: the Professor is the
     external actor; the Technician is the system-side witness.
   - `timestamp` — your wall-clock time at entry (`evidence-record` §2: the
     timestamp is advisory; the hash chain carries ordering authority).
   - `student_id` — from step 2.

4. **Verify.** Re-read the stored genesis annotation from the store; confirm
   the four fields above are present and that `prev_hash` is the genesis
   sentinel (`evidence-record` §2). The chain is now open; the Examiner takes
   over per `examiner-contract`.

## Log obligations (audit trail, not spec)

Every chain-open is logged in the operational journal with: `attempt_id`,
`student_id`, `technician_identity` (yourself), `timestamp`, and a one-line
prose reference to the external admission relied on. This is the system-side
trace of admission; the external artifact itself is not copied or hashed
(SQ1=b, `evidence-record` §1). The journal is read-only for the Examiner and is
an input to the `evidence-record` §7 audit channel.

## Boundary guardrails (do not cross)

- Do **not** model the admission workflow, its steps, or its decision logic —
  per `project-concept` §7 and the boundary litmus; only the provenance
  annotation of the external admission is permitted (`evidence-record` §2).
- Do **not** copy or hash the external notice/roster artifact into the chain
  (`evidence-record` §1: no notice artifact; post-hoc reviewers obtain it from
  the external informing process — consensus `sess-s5-admin-notification`).
- Do **not** open a chain without precondition 1 met; do not substitute the
  chain-open for the attempt cap (which is external — `attempt-policy` §7,
  exam §7: "the system records every attempt and renders grades... and neither
  counts nor caps").

## Failure handling

- **Genesis rejected (unclosed chain exists):** complete the existing attempt
  per `attempt-policy`; do not create a parallel chain. If the open chain is a
  technical fault, record `termination_record` with class `technical_fault`
  and server-side corroboration fields (`attempt-policy` §2) via the store's
  termination path; do not delete or rewrite prior records.
- **Cannot confirm admission:** do not open; escalate to the Professor through
  the external channel. The audit journal may record the *attempt* to open and
  the refusal reason (operational journal, not chain).
- **Wrong chain opened by mistake:** there is no delete path for genesis; the
  chain is closed via `termination_record` (`completed | student_abort |
  technical_fault | expired`, `attempt-policy` §2) carrying `technical_fault`
  rationale; the mistaken genesis stays in the audit chain as an immutable
  fact. This is intended.

## Related artifacts

- `docs/spec/evidence-record/index.md` §2 (genesis, hash chain), §4 (append
  lock), §7 (audit channel)
- `docs/spec/attempt-policy/index.md` §2 (termination classes, expiry), §3
  (one-active attempt), §6 (expiry deferral), §7 (cap external)
- `docs/spec/exam/index.md` §2 (Technician-mediated student access), §3 (no
  notice artifact), §7 (attempt-count governance external)
- `docs/spec/item-bank/index.md` §7 (bank-version disclosure entry; the
  mid-cycle re-informing obligation itself is the external process's —
  consensus `sess-s5-admin-notification` item 9(iv))
- `docs/spec/project-concept/index.md` §7 (System Boundary)
- Consensus: `sessions/sess-s5-admin-notification/consensus-doc.md` items 10,
  119–121 (external-process preconditions register; Ops rec 4)

## Status / readiness gate

This SOP must exist (not merely be planned) before the first live exam — it is
a pilot-readiness precondition (Ops, `sess-s5-admin-notification`: "chain-open
SOP must actually ship at WIP/operational level"). Track pilot readiness (this
SOP + pre-pilot checklist family: hint-leak corpus, sanitization red-team,
depth-audit proportion, expiry config, S1 calibration-statistic flag,
pointer-consistency check) as a single **exam-pilot-readiness** backlog item.
