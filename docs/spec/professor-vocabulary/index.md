# Professor Vocabulary
id: professor-vocabulary
Version: 0.1.1
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/professor-vocabulary.changes.md

Contract-level specification of the Professor-owned behavioural error
vocabulary (`learning-process` §4, glossary `error category`): the initial
enum shape and ceiling, the behavioural-certification criterion and
load-time acceptance gate, the derivation-input prohibition that keeps the
category inert for delivery, the append-only evolution path with
between-run revision, and the vocabulary's lifecycle bound to course
content (resolving `project-backlog` BLG-sess-pro-2). Decided by consensus
`sess-professor-vocabulary` (2026-12-05). The field itself, its producers
and the no-free-text rule stay normative in `learning-process` §4; the
observational-annotation gate stays in `docent-explain` §6; this document
binds vocabulary governance only, introduces no new stored category, and
models no Professor-internal workflow (external-actor boundary,
`project-concept`).

## 1. Scope

- In scope: enum shape, scope and ceiling; certification criterion and
  load-time gating; provenance of certification; derivation-input
  exclusion; evolution path (active-run append-only, between-run revision);
  vocabulary lifecycle and audit ledger; adjacent-boundary clauses
  (exam, telemetry, templates); the governance auditable-vs-promise split.
- Out of scope (givens): the nullable `error_category` field, its
  producers, and no-free-text/no-cognitive-label rules
  (`learning-process` §4); the `computable_exhausted` observational gate
  and no-surface phrasing obligations (`docent-explain` §6); the write gate
  chain (`technician-write-gates`); read-path derivations
  (`technician-read-path` §3); telemetry pipeline mechanics
  (`technician-retention-dynamics` §8, `calibration-telemetry`); the
  Professor's authoring process
  (external workflow, not modelled); config formats and authoring UI
  (implementation).

## 2. Enum shape, scope and ceiling

- The vocabulary is **per-course**: each course carries its own behavioural
  error enum, owned by the Professor as curriculum authority
  (`project-concept` §2). No course-family sharing: error typologies are
  domain-dependent and sharing fragments diagnostics and telemetry
  accuracy.
- The enum is **finite with a hard cap of six values** per course
  (normative; no override clause — an exception authority is undefined
  within the external-actor boundary). The cap forces prioritization of
  the most frequent, intervention-distinctive failure classes.
- The cap is **uniform across Docent modes** (Study, Repetition,
  Consultation, `learning-process` §3): consultation's broader question
  landscape does not justify a separate controlled set.
- Each value declares, at authoring, its **producer domain**:
  `structure_visible` (Technician-derived kinds) or `observational`
  (Docent-annotated kinds per `docent-explain` §6). Both domains pass the
  identical certification criterion (§3): observational kinds are
  curricular but remain behavioural.
- Values physically live in Professor-authored course content; the system
  accepts them only through the load-time gate (§3). Where and how the
  Professor drafts values is external; the contract binds acceptance.

## 3. Certification criterion and the load-time gate

- A value is **behavioural-certified** iff its definition (a) references at
  least one **structure-visible feature** of the learner's output or
  interaction trace — something evidenced in a step record (e.g. token
  position, numeric sign, ordering, formatting) — and (b) contains no term
  from the **banned-term lexicon**: cognitive-state words, dispositions
  and emotional conditions attributed to the Student. The lexicon is a
  normative appendix to this spec (English canon, the spec language);
  authors of other locales verify equivalence at authoring — criterion (a)
  is the locale-independent backstop.
- The system's load-time gate checks (a) syntactically against the
  structure-visible reference test and (b) by token match against the
  lexicon, for **every** value regardless of producer domain.
- Gating is **per-value**: a non-compliant value is rejected individually
  with a warning log and the enum loads without it; the **whole enum** is
  rejected only on structural emptiness — both producer domains empty
  (a vocabulary with no values cannot function).
- **Documented residual** (accepted): the behaviour/cognition boundary is
  mechanically undecidable at edges — a definition phrased as observable
  behaviour yet functioning as a mental-state attribution (e.g. "avoidance
  of instruction") passes the mechanical gate. The Professor's
  authenticated attestation is the final arbiter at load; the detection
  path is the human-reviewed aggregate drift monitor (§7).
- **Certification provenance** is a three-field record attached to the
  load-time acceptance event: `{enum_value, criterion_ref, timestamp}`,
  where `criterion_ref` is a stable clause identifier of this spec
  (mechanically verifiable against the spec's clause index) — not free
  text, not a cryptographic digest. The attestation is bound by location:
  it is authored into the Professor-authenticated course revision that
  carries the enum, the same authentication surface as the purge authority
  (`technician-retention-dynamics` §5).

## 4. The category is inert for delivery (derivation-input exclusion)

- An `error_category` value **shall not appear in any derivation input
  tuple** enumerated by the read-path contract
  (`technician-read-path` §3), and may serve as a **conditional branching
  key for nothing** Student-affecting: no evidence-token derivation,
  view, queue order, pacing, feedback length or correction cadence may
  condition on category identity. Aggregate analytics only (§7).
- This elevates the no-surface rule (`docent-explain` §6) from a
  behavioral promise to a **declarative auditable constraint**: audit
  consists of enumerating the read-path derivation inputs and confirming
  the field's absence — a structural check, not a behavioral expectation.
- Consequence: category-keyed escalation or routing needs no contract —
  there is no mechanism in which it could live. Repetition escalation
  remains driven by the existing level and failure-cluster signals
  (`technician-retention-dynamics` §4). Pedagogical metadata on values
  (severity, recommended response) is banned: it would add stored
  categories and reintroduce branching through the back door.

## 5. Evolution: append-only in the run, revision between runs

- The enum changes only through **Professor-authenticated course-revision
  acts** (authentication analogue, `technician-retention-dynamics` §5);
  the store rejects vocabulary changes arriving through any other channel.
- **During an active course run the enum is append-only**: values may be
  added into free slots up to the cap of six, effective at the next step
  announcement, never retroactive; values are **never retired mid-run**.
  Mid-run deletion is banned outright, which removes the taxonomy-churn
  vector (no dwell-time machinery is needed or provided).
- **Retirement and replacement exist only at between-run reactivation**
  (reopening a completed course for a new cohort): the revised enum passes
  the full §3 certification again — retirement confers no grandfathering,
  and between-run revision is a fresh authenticated act, not a continuation.
- Append with an out-of-enum value is rejected with the self-contained
  code `out_of_enum` (decided without any ledger lookup, parallel to the
  self-contained rejects of `technician-write-gates` §7); since stored
  tokens can only ever carry active values, no retired-value code or
  historical-resolution machinery exists.
- Null-vs-retired: no stored token ever references a retired value by
  construction, so audit classification of stored categories is {null,
  active} only — no reconstruction view is required.

## 6. Lifecycle and the audit ledger

- The enum is Professor-authored **curriculum content**
  (curriculum-intent↔behavioural-label, functionally an authored artifact
  like atom definitions): it **dies with the course evidence purge**
  (`technician-retention-dynamics` §5). The historical namespace-map
  decoupling (`technician-retention-dynamics` §6) does **not** bind: the
  map is non-personal identifier↔name metadata with a distinct audit
  purpose; the vocabulary is course content and shares its fate.
- Surviving artifact: a minimal course-scoped **enum audit ledger** —
  certification provenance records `{enum_value, criterion_ref,
  timestamp, revision_ref}`, one per load-time acceptance, plus one entry
  per between-run revision. The ledger schema is closed: zero per-student,
  per-step or behavioral fields in any entry.
- The ledger's **sole consumer is audit of the step journal**; its
  lifecycle is therefore **unified with the journal's post-course audit
  horizon**: created at course activation, survives evidence purge with
  the journal, expires on the journal horizon. No independent clock, no
  numeric ledger-specific figure.
- Post-expiry, recomputational resolution of historical enum state is
  unavailable — a **documented honest loss** in the same register as the
  purge-journal substrate loss (`technician-retention-dynamics` §5),
  stated rather than implying auditability.
- **Regulatory posture**: no external regulatory retention obligation is
  assumed (operator ruling); audit is internal and purpose-limited. A
  future external compliance claim is a new data purpose requiring a new
  contract with operator approval — never contract drift of this annex.

## 7. Adjacent boundaries

- **Exam isolation**: a formative `error_category` never crosses into exam
  evidence; the prohibition binds the acceptance surface of this contract
  (stated at the contract, not only in prose, per the shared-substrate
  risk), alongside `learning-process` §4's formative-only inventory.
- **Telemetry**: error-kind distributions are consumer-side aggregates
  under `technician-retention-dynamics` §8 and `calibration-telemetry` §5 —
  aggregate-only; bin granularity and leak-prevention (vocabulary revisions
  must not be inferable from bin sizes) rest on the conditional non-personal
  clause and human-operator judgement of `calibration-telemetry` §5, not on a
  numeric floor. The **drift monitor** for the §3 residual is a human-reviewed
  advisory report over those aggregates producing alerts, never automatic
  adaptation (§8 adaptation remains restricted to spacing and practice-switch).
- **Template libraries** (pre-approved illustrative value sets by domain)
  are **non-normative guidance**: copying a template value exempts
  nothing — every value passes §3 at load. There is no
  certification-by-copying.
- **Glossary**: the `error category` entry gains one clause — the
  vocabulary's governance (certification, cap, inertness, lifecycle) is
  the `professor-vocabulary` annex.

## 8. Governance auditability and promises

Mechanically auditable from stored records plus course content: the
load-time gate outcome per value (accept/reject-with-warning log); the
three-field provenance record per loaded value, with `criterion_ref`
verifiable against the spec clause index; the derivation-input exclusion of
§4 (enumeration check against the read-path derivation list); the
append-only invariant within a run (journal shows additions only, no
removals); the single reject code `out_of_enum`.

Promise-bound (self-enforced, no forensic trace; same split as
`docent-explain` §7 and the read-path uniformity rules): the Professor's
good faith at the undecidable boundary (attested, monitored via the
drift-alert advisory, not guaranteed); the drift monitor staying advisory
rather than becoming automated behavioural control; the lexicon remaining
a stable normative appendix rather than being quietly weakened — its
changes are themselves Professor-authenticated revisions auditable from
content. The honesty limit is stated: mechanical checks cover structure,
not semantic intent.
