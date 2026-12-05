# Consensus Document — Professor vocabulary workflow (sess-professor-vocabulary)

Session: sess-professor-vocabulary · Engine: operational v2.0.0 (fallback)
Roster: Architect, R&S, HCD (locked Core) + Data Stewardship & Compliance
Officer + Learning Science / Pedagogy Expert (operator-accepted analyzer
recommendations). One discussion round (moderate task).

## Verdict

**Resolved (concerns recorded).** All five roles: stance `support`; statuses
4 agree + 1 concerns (Data Stewardship: ledger-start-clock trigger, D-7). No
blocked roles, no opposing stances on any subject.

## Decisions

### D-1. Scope and ceiling (SUBJ-001) — agreed
Per-course enum scope (no course-family sharing: domain-dependent error
typologies; cross-domain sharing fragments telemetry and repetition
accuracy — LS; isolation prevents cross-contamination — Architect). The ≤6
ceiling is a **normative hard cap**, uniform across all Docent modes
(Study/Repetition/Consultation). Retirement frees a slot; replacement within
cap is ordinary. **No override clause** (Architect withdrew — authority path
undefinable within the external-actor boundary; HCD: plain hard cap is
Maximum Simplest; LS concurred existing Professor authentication suffices
if pressure ever emerges — future session, not now).

### D-2. Certification criterion — combined test (SUBJ-002) — agreed
A value is behavioural-certified iff its definition (a) **references at
least one structure-visible feature** of the learner's output or interaction
trace, and (b) **contains no term from the banned-term lexicon** (normative
appendix to the annex: cognitive-state words/dispositions/emotion terms;
English canon as spec language, per-course locale extensions by authoring —
positive test (a) catches what a lexicon misses). Mechanical load-time gate
checks (a) syntactically and (b) by token match. **Documented residual**
(R&S high, reaffirmed; LS agreement): the behaviour/cognition boundary is
mechanically undecidable at edges (e.g. "non-compliance_with_instruction")
— Professor attestation is final arbiter at load, distribution-drift
anomaly monitoring (human-reviewed alert, aggregate-only, non-adaptive,
within `technician-retention-dynamics` §8 consumer boundaries) is the
post-deployment detection path.

### D-3. Producer domains and load-time gating (SUBJ-002) — agreed
Each value declares producer domain (`structure_visible` | `observational`)
at authoring; both producer subsets face the **identical certification test**
(observational kinds are curricular but still behavioural — no lighter
standard). Gating is **value-level**: non-compliant values rejected
individually with warning log, enum accepted if valid values survive;
**whole-enum reject** only on structural emptiness (both subsets empty)
(Architect's convergence from R1 whole-enum refusal; LS lockout objection).

### D-4. Certification provenance — 3-field schema (SUBJ-002) — agreed
`{value, criterion_ref, timestamp}` where `criterion_ref` is a **stable
clause identifier** in the annex spec (mechanically verifiable presence
against the spec index — R&S), not free text, not cryptographic hash (DS/
R&S convergence; binding-by-location: the attestation is authored into the
Professor-authenticated course revision that carries the enum — same
authentication analogue as `technician-retention-dynamics` §5). No student
references, no narrative, no workflow capture (boundary litmus satisfied).

### D-5. Branching-key prohibition → auditable clause (SUBJ-002/005) — agreed
`error_category` values shall not appear in **any derivation input tuple**
enumerated by the read-path contract; no evidence-token derivation, store
path, or telemetry consumer input may use category identity as a conditional
branching key — aggregate aggregation only. Elevates no-surface from
self-enforced promise to a **declarative auditable constraint** (audit =
enumerate read-path derivation inputs, confirm absence — HCD critical
finding, closed). Consequence (LS): category-keyed escalation/routing needs
no contract (dissolves LS OQ2); error kind is audit/diagnostic + aggregate
telemetry metadata only; pedagogical severity/response metadata stays
banned (stored-category ban, LS low).

### D-6. Extension/retirement path (SUBJ-003) — amended by operator clarification 2026-12-05
Only **Professor-authenticated course-revision acts** change the enum
(authentication analogue `technician-retention-dynamics` §5). **Active
course run: enum is append-only** — values may be added into free slots up
to the ≤6 hard cap, effective at next step announcement, never retroactive;
**values are never retired mid-run**. Retirement/replacement exists only at
**between-run reactivation**, where the revised enum passes the full D-2
certification again. **Dwell-time floor deleted** (operator ruling on HCD
dissent: mid-course deletion ban removes the churn vector the floor
protected; between-run revision is ordinary evolution, not churn). Reject
code `retired_enum_value` deleted — only `out_of_enum` (self-contained, no
ledger lookup). *(Inline diff: R1/round-1 4:1 dwell-time decision and its
self-contained reject code superseded; HCD dissent resolved in favor.)*

### D-7. Enum lifecycle = course content, not namespace map (SUBJ-004) — amended by operator clarification 2026-12-05
The enum is Professor-authored curriculum content (curriculum-intent↔label,
not identifier↔name metadata): it **dies with the course evidence purge**;
`technician-retention-dynamics` §6 decoupling does NOT bind (DS argument
accepted unanimously). Surviving artifact: minimal course-scoped ledger
reduced to **certification provenance records + between-run revision log**
`{enum_value, criterion_ref, timestamp, revision_ref}`, which **shares the
step journal's post-course audit horizon** — no independent clock, no
90-day figure (operator ruling: the ledger's sole consumer is journal
audit; lifecycle unified with the journal, honest-loss posture per
`technician-retention-dynamics` §5). Null-vs-retired reconstruction clause
**dropped as moot by construction** (D-6: stored tokens only ever carry
active values; audit distinguishes {null, active} without state
reconstruction). Dead-value accumulation concern closed: no dead values can
exist mid-run.

### D-8. Regulatory posture (SUBJ-004/005) — agreed
No external regulatory retention is assumed; audit is internal,
purpose-limited; honest-loss posture inherited (`technician-retention-
dynamics` §5). External compliance claim later = new purpose + new contract
(operator approval), not contract drift (DS position statement; R&S OQ
folded).

### D-9. Adjacent boundaries (SUBJ-005) — agreed
Exam side: formative `error_category` never crosses to exam evidence —
prohibition stated in this annex's acceptance surface (Architect low).
Telemetry: error-kind aggregates are consumer-side under §8 (drift monitor
= advisory human-reviewed report); k-anonymity guards apply to category
bins (low-count bins dropped — R&S/DS side-channel note). Glossary: one
clause appended to `error category` after landing. Templates: any
pre-approved value set is **non-normative guidance**, certification applies
identically (no certification-by-copying — HCD/LS).

## Subject Outcomes
- SUBJ-001: agreed (D-1) · SUBJ-002: agreed (D-2/D-3/D-4/D-5) ·
  SUBJ-003: agreed post-amendment (D-6, operator ruling — dwell-time
  deleted, append-only mid-run) · SUBJ-004: agreed post-amendment
  (D-7/D-8) · SUBJ-005: agreed (D-9)

## Reservations
- None outstanding (clarification round 1 resolved both: DS ledger-clock
  unified with journal horizon; HCD dwell-time dissent adopted).

## Open Questions (post-council clarification candidates)
- Q1 (DS, Architect, R&S — material): regulatory retention — proposed
  landing: D-8 posture as operator ruling (no external framework assumed;
  operator confirms).
- Q2 (DS — material): ledger start-clock trigger — proposed landing:
  "course-end purge event" (single unambiguous anchor, same boundary as
  evidence purge).
- Q3 (HCD — material): dwell-time necessity — proposed landing: keep floor
  as invariant (R&S+DS+LS convergence), length config; or accept HCD
  position (audit-flag only).
- Q4 (HCD): lexicon locale scope — proposed landing: English canon
  normative in spec, positive test (a) is locale-independent backstop.
- Q5 (LS): consultation-mode error landscape — proposed landing: uniform
  cap already covers (D-1); consultation shares the same controlled set.

## Action Items
- AI-1 `scope: task` — land annex `professor-vocabulary` 0.1.0 (D-1..D-9)
  with pointer from `learning-process` §4 (0.10.0 → 0.11.0); glossary
  `error category` clause; resolve BLG-sess-pro-2.
- AI-2 `scope: task` — banned-term lexicon as normative appendix (English
  canon seed list; authoring guidance examples showing structure-visible
  references).

## Project-Wide Findings
— (no project-wide marks survived adjudication; Architect's R1 marks
retired by convergence — retention-model consistency resolved by D-7's
explicit domain-distinction rationale, hard-cap pressure resolved by D-1/
D-6; implicit-boundary finding resolved by D-9 acceptance-surface clause)

## Downgraded Critical Findings
- None. (HCD R1 critical stood: undecidable at edges — converted into
  D-5/D-2 accepted-residual structure by consensus.)

## Backlog Visibility
- Resolved by this session: **BLG-sess-pro-2** (enum governance — D-1..D-7).
- Active carried: BLG-sess-tec-1/2 (deferred), BLG-sess-ret-1, BLG-sess-doc-1,
  BLG-sess-exp-1 — untouched here.

## Open Questions (post-council clarification candidates)
— None remaining (Q1/Q2/Q3 answered by operator 2026-12-05, see
answers.md; Q4 lexicon-locale and Q5 consultation-cap disposed inside
D-2/D-1 respectively).

## Footer
Resolved — supplement_rounds_used: 1/2. Learning round 1 (DS/R&S/HCD):
all three position deltas **agree**, no VAL.amendment_contradiction.
- HCD: critical (promise→invariant via D-5) closed; null-vs-retired
  dissolved by construction; authoring usability stands.
- DS: unified ledger horizon stronger minimization than own 90-day
  proposal; append-only kills churn-paradox. Hygiene carried to annex:
  ledger schema strictly `{value, criterion_ref, timestamp, revision_ref}`
  — zero per-student/behavioural fields; between-run entries same minimal
  tuple.
- R&S: mid-run injection attack structurally eliminated; residual =
  between-run revision (re-certified, authenticated); undecidable-purity
  residual + drift monitor stand as the annex's accepted-residual text.
