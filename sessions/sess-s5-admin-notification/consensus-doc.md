# Consensus Document — sess-s5-admin-notification
Date: 2026-12-02
Mode: fallback (operational/v2.0.0)
Roster: Architect, Reliability & Security, Human-Centric Designer,
Operations Engineer (base; analyzer extended recommendations: none,
operator-approved)
Verdict: **Resolved** — 3 agree / 1 concerns (Re/S), no blocks; residual
conflicts adjudicated by the operator (SQ1=b, SQ2=a, SQ3=a, SQ4 dismissed,
replies 2026-12-02). Operator clarification-pass answers (brief v3: notice
wholly externalized incl. text generation — variant b; enrollment wholly
externalized, provenance annotation only — variant b) are authoritative
inputs; Q3/Q4 dismissed by the Q1 ruling, Q5 moot by the Q2 ruling.

### Operator adjudications (authoritative)

- **CA-3 Q1 = (б)** — **NOTICE EXTERNALIZED**: student informing is not a
  system task at all, including notice text generation. No system notice
  artifact, carrier, storage, timing, or integrity contract.
- **CA-3 Q2 = (б)** — **ENROLLMENT EXTERNALIZED**: admission is a wholly
  external act; no enrollment record object; provenance annotation only
  (parallel to attempt-count governance and appeals).
- **SQ1 = (б)** — genesis provenance is **text-only annotations**; no
  hash/fingerprint of the external checklist or notice (operator: notice
  integrity contract ruled overblown at CA-3). Re/S `source_actor_ref`
  accepted as a text field.
- **SQ2 = (а)** — `exam` §2 admin-metadata enumeration **shrinks to the
  general formula**: provenance annotations of external acts (admission
  source) are permitted; the enumerated examples "attempt count,
  enrollment" are removed as zombie terms.
- **SQ3 = (а)** — the consolidated pointer-amendment changeset is a
  **binding pre-pilot readiness requirement** (joins the examiner-contract
  §12 audit package family).
- **SQ4 dismissed** — pre-genesis admission auditability and mid-cohort
  re-informing are accepted boundary consequences (recorded, item 9).

## Decision

S5 re-expresses exam administration and prior announcement at the boundary:
both the §3 notice and enrollment leave the system; the session's deliverable
is the boundary statement, the required-disclosure checklist for the external
informing process, pointer amendments across landed specs, and the audit
consequences recorded as accepted risks.

### Notice externalization (SUBJ-08)

1. **System boundary statement**: the system does not inform the Student.
   `exam` §3 is re-expressed as: an **external process** informs the Student
   before the attempt; the spec carries the required-disclosure checklist
   (item 2) as a provenance annotation / statement of preconditions of that
   external process — no system artifact (CA-3 Q1=б).
2. **Required-disclosure checklist** (binding content list for the external
   informing process; each item points at its source spec; ordering guidance
   = cognitive urgency, HCD rec 3):
   (a) material covered (`exam` §3);
   (b) question list + `bank_version_ref` (`item-bank` §7);
   (c) approximate session length (`{value: null, required_before_pilot:
   true}`, X1 family);
   (d) dialogue allowances and bounds (`examiner-contract`);
   (e) completion rules in operational terms (`attempt-policy` §2, `exam` §7);
   (f) evaluation approach incl. black-box-criteria limitation
   (`grading-model`) — tagged **mandatory-disclosure**: omission renders the
   external informing incomplete (HCD rec 1 softened per round 1; no system
   enforcement layer);
   (g) existence of an external dispute path (`project-concept` §7; naming
   the Professor and timelines are outside the checklist — boundary D3);
   (h) best-of-N, functional wording ("retake allowed; highest completed
   attempt counts") — conceptual line, X1-independent (HCD rec 4);
   (i) anti-rehearsal limitation, plain statement (HCD rec 5, `examiner-
   contract` LS invariant).
3. **Evidence-bundle amendment**: `exam` §5 and `evidence-record` §1 drop
   "the notice (§3) governing the attempt" from the preserved-records list
   and state explicitly: the prior-announcement notice is externally
   generated; the chain records no notice artifact; post-hoc reviewers
   obtain it from the external informing process (Re/S rec 1; Architect
   round-1 adoption; verbatim-capture+sha256 proposal **rescinded** —
   contradicts operator ruling).
4. **Examiner opening line** (HCD rec 2, adjusted): the `examiner-contract`
   pre-session dialogue block carries one student-visible line — "your
   pre-session notice was delivered separately before the exam began; keep
   it available during the session" (`visible_to_student: true`). Point, do
   not repeat content. Replaces the withdrawn navigational stub (rejected
   boundary-litmus D5 by Architect/Re/S; HCD withdrew).
5. **`item-bank` §7 / `attempt-policy` §8 reframing**: "student-visible
   notice fields" / "S5 notice fields" become required-disclosure checklist
   entries for external delivery, not system-rendered content (consistency
   findings, not reopened decisions).

### Enrollment externalization (SUBJ-10)

6. **No enrollment record**: admission is an external act; the system keeps
   no enrollment object, admin write surface, or status fields. Structural
   controls remain `attempt-policy` §3 genesis predicate (one active
   attempt, store-enforced) + full attempt recording (`exam` §7).
7. **Genesis provenance annotation (SQ1=б, text-only)**: the genesis record
   carries an annotation `{admission_source: "external", source_actor_ref
   (text, who opened the chain — Re/S), timestamp}`. Metadata on the
   existing record class; no new record class, no hashes (SQ1=б; Ops rec 2,
   Architect round-1 adoption; checklist-version fingerprint field rejected).
8. **`exam` §2 enumeration shrink (SQ2=a)**: admin-metadata sentence becomes
   the general provenance-annotation formula; "attempt count, enrollment"
   examples removed.
9. **Accepted boundary consequences** (SQ4 dismissed, Re/S findings recorded):
   (i) post-hoc audit cannot establish what the Student was promised
   (notice absent from chain) — trust boundary, external process owns it;
   (ii) unauthorized attempt initiation is bounded by audit review of
   genesis provenance (no prevention layer — externalized-model
   consistent); (iii) pre-genesis admission events are not auditable
   in-system; (iv) mid-cohort bank-update re-informing is an external-
   process obligation, not modeled (Re/S OQs).

### External-process preconditions register (Ops Q1)

10. The specs reference these external obligations as preconditions for a
    valid attempt (no new system surfaces): informing delivered per the
    item-2 checklist; admission decided externally (recorded only as genesis
    annotation); expiry cleanup manual SOP (`attempt-policy` §2/§6, already
    covered); audit-channel export for the external cap owner
    (`attempt-policy` §13/evidence-record §7, already covered). Manual
    chain-open procedure (Technician confirms external admission, logs
    student_id / technician_identity / timestamp in the genesis annotation)
    lands as **operational guidance (WIP-level), not spec** (Ops rec 4).

### Pointer-amendment changeset (binding pre-pilot, SQ3=а)

11. One consolidated changeset via the Documentation Worker: `exam` §2
    (item 8), §3 (items 1–2), §5 (item 3); `evidence-record` §1 (item 3);
    `item-bank` §7 (item 5); `attempt-policy` §8 (item 5);
    `examiner-contract` pre-session block (item 4) + §8 note that genesis
    carries the admission provenance annotation (item 7). Status: pilot-
    blocking readiness requirement (joined the pre-pilot audit family).

## Subjects with outcomes

- SUBJ-08: agreed — items 1–5 (boundary re-expression form).
- SUBJ-10: agreed — items 6–10.

## Role reservations

- **Re/S**: accepts externalization as operator authority; requires items
  3/7/11 executed with the stated exactness (explicit externality sentence,
  source_actor_ref, pilot-blocking status); unauthorized-attempt injection
  is an accepted residual risk bounded by audit (medium, accepted); retains
  informational OQs as accepted consequences (SQ4 dismissed). Concerns,
  support.
- **Architect**: rescinded notice-capture proposal; evidence bundle must not
  keep dangling referents (Re/S Q3 adopted); genesis annotation is the sole
  in-system trace of admission. Agree.
- **HCD**: mandatory-disclosure label on item (f) is guidance for the
  external process, not a system gate; opening line satisfies trust
  calibration without new surfaces. Agree.
- **Ops**: satisfied that preconditions register + genesis annotation keep
  pilot reconstructible at zero new artifacts; notes session was near-empty
  of novel decisions (post-ruling); chain-open SOP must actually ship at
  WIP/operational level. Agree.

## Open questions (informational, non-blocking)

- External informing artifact retrieval during dispute review — who holds
  it, how referenced (external process design; SQ4 consequence (i)).
- Per-student checklist-version variance (with no hashes per SQ1=б, same-
  "version" text divergence is an accepted residual ambiguity for pilot).
- Delivery medium/readability norms of the external notice — external
  process concern (HCD OQ1, transferred).

## Action items

- **F1** [scope: task] Draft the `exam` §3 boundary re-expression + required-
  disclosure checklist (items 1–2) and evidence-bundle amendment (item 3)
  for the Documentation Worker changeset after operator Approve.
- **F2** [scope: task] Consolidated pointer-amendment changeset (item 11)
  across `exam`/`evidence-record`/`item-bank`/`attempt-policy`/
  `examiner-contract`; marked pilot-blocking (SQ3=а).
- **F3** [scope: task] Genesis provenance annotation prose (item 7,
  text-only) in `attempt-policy`/`evidence-record` interface notes.
- **F4** [scope: task] Chain-open manual SOP as operational guidance
  (WIP-level), not a spec (item 10).
- **F5** [scope: task] Guide-sync: any Russian guide text stating the system
  delivers the notice must be re-pinned/reworded via Documentation Worker in
  the same changeset family (consistency with F1/F2).
- **F6** [scope: project] A4 re-audit input: boundary litmus applied to S5
  outputs — verify no residual system-facing notice/enrollment references
  survive F2 anywhere in the spec tree (evidence → grading → grade chain
  check unaffected).

## Escalations

None standing. No blocked-in-scope or blocked-escalation stances in any
round.

## Downgraded findings

- Re/S "notice integrity gap" (high at capture) reclassified to **accepted
  boundary consequence** per operator CA-3 ruling (transparency: driven by
  operator authority, consistent with SQ4 dismissal).
- Architect "notice capture + sha256" recommendation rescinded by its author
  in round 1 against the operator ruling (not a downgrade; self-correction).

---
*Backlog: — No cross-session findings (no Project-Wide marks at capture).*
