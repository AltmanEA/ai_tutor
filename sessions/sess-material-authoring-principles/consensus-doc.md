# Consensus Document — sess-material-authoring-principles

- **Session:** sess-material-authoring-principles
- **Mode:** operational/v2.0.0, fallback Moderator (operator-in-the-loop)
- **Brief version:** v2 (CA-3) + answers.md (Post-Council Clarifications)
- **Verdict:** **Resolved** (clarifications applied; no unresolved contradictions)
- **Date:** 2026-12-06
- **Deliverable:** draft spec `material-authoring` (staging/) + planned
  `glossary`/`project-concept` amendments — landed via Documentation Worker
  after operator Approve.

## Decision

Adopt a principle-level model of the learning-material authoring process as
a three-role pipeline — **Professor** (content authority, sole content
approver) → **Assistant** (AI, all non-algorithmizable authoring work) →
**Technician** (software, sole writer of material files + deterministic
validation) — whose invariants are mode-invariant across the two authoring
modes (A: from scratch step-by-step; B: derived from an existing course),
with contract mechanisms deferred to the two mode sessions plus a planned
reconciliation session.

## Subjects with Outcomes

| Subject | Outcome |
|---|---|
| SUBJ-001 division of labor | agreed — delegation rule fixed as one principle statement (deterministic-verifiable → Technician; judgment → Assistant); unclassifiable cases escalate to operator |
| SUBJ-002 approval model | agreed — two orthogonal gates: automatic conformance acceptance vs Professor content approval; Professor scope = 3 named quality dimensions; batch approval viable (course ≈ hundreds of atoms) |
| SUBJ-003 Assistant↔Technician contract | conditionally agreed — endpoints + outcome invariants fixed now; shape deferred (operator Q4) to post-mode reconciliation session |
| SUBJ-004 mode-invariant core | agreed — 11 core invariants (below); fork points enumerated, details deferred |
| SUBJ-005 system boundary | agreed — authoring roles modeled as system-mediated interactions per operator Q1; private human workflow provenance-only |
| SUBJ-006 spec consistency | agreed — no contradiction with landed specs; RIS injection-safety carried as project finding |

## Core Invariants (common to both modes)

1. **Sole-writer (outcome-level).** The Technician is the only writer of
   material files; Assistant bypass is mechanically impossible.
   Mechanism (ACL/capability/wrapper) deferred to contract.
2. **Batch atomicity.** All files of one correction round commit
   all-or-nothing. Transaction mechanism deferred.
3. **Gate-chain reuse.** Material write boundaries extend
   `technician-write-gates` semantics (per-token accept/reject/journal)
   plus an additive batch-commit primitive; parallel write-boundary
   surfaces require documented justification + operator escalation.
4. **Two gates, never conflated.** Deterministic pre-clearance =
   structural/format validity only; it never implies content acceptance.
   Content approval belongs exclusively to the Professor.
5. **Named endpoints.** Assistant → structured input spec (atoms, links,
   metadata); Technician → accept/reject with reason codes + produced
   files. Bodies of both are mode-session/contract work.
6. **Delegation rule.** One principle statement + operator escalation for
   unclassifiable tasks (operator Q2=B).
7. **Mode-B pre-merge validation.** Before storage commit: `requires`-link
   closure against the destination term index + namespace clash detection
   (reject/rename policy at mode level). Scope: failure prevention, never
   content judgment.
8. **Provenance minimal facts.** Per atom: authoring role; mode-B source
   identity + foreign-link disposition. Coupled atomically with the file
   write; carrier not fixed (operator Q5=A).
9. **Correction-round journal.** One entry per write producing a correction
   round: path(s), error scope (per-file/cross-file), error count, round
   number, delegation attribution (task type + target — minimal, operator
   Q3). Existence principle-mandated; location/format deferred.
10. **Mode-B approval visibly separable** from mode-A: content correctness
    and foreign-source disposition are distinct review obligations.
11. **Material text is data, never instruction** — reaffirmed across all
    consumption channels including the Docent display path (injection
    safety carried as BLG-1).

## Professor Review Scope (adopted, mode sessions may add but not narrow)

terminology accuracy · example appropriateness · segment coherence

## Mode Fork Points (named, deferred)

- entry into pipeline (Assistant drafts from Professor intent vs import of
  existing material); import pre-merge pass is mode-B-only;
- approval granularity within hundreds-of-atoms envelope (segment/lecture
  batching) — mode sessions decide;
- contract bodies and all mechanisms (per operator-confirmed table);
- reconciliation session after both mode sessions fixes the A↔T contract.

## Role Reservations

- **RIS:** injection-safety inline-gap open until mode sessions state how
  imported content enters the Docent view (BLG-1); batch-commit primitive
  must actually ship in the contract, not just be named.
- **HCD:** delegation log kept minimal — accepted for now; re-open if
  journal triangulation shows delegation errors; approval-fatigue at
  hundreds-of-atoms mitigated by batching permission, to be validated in
  mode sessions.
- **Ops:** coherence of deferred items now rests on the reconciliation
  session (operator-confirmed); mode-session briefs MUST declare they are
  resolving authoring-principles deferred items (BLG-3).
- **Architect:** no residual; fully aligned after Q2 confirmation.

## Open Questions

- OQ-A: canonical form of the structured input spec (deferred to contract).
- OQ-B: journal carrier (in-repo vs external) — deferred to contract
  session (RIS asks for access-control parity if in-repo).
- OQ-C: rename-vs-reject as the namespace-clash policy for imports — mode B
  session decides.

## Action Items

- AI-1 `scope: task`: draft spec `material-authoring` + glossary terms
  (authoring mode A/B) + `project-concept` §5 pointer; land via
  Documentation Worker after Approve. *(this session)*
- AI-2 `scope: task`: mode-A session brief (from-scratch step-by-step),
  citing this consensus and the deferred-items list.
- AI-3 `scope: task`: mode-B session brief (derived from existing course),
  same; must resolve OQ-C and the inline-sanitization statement.
- AI-4 `scope: task`: reconciliation session fixes the A↔T contract
  after AI-2 and AI-3 conclude (operator ruling, answers Q2).
- AI-5 `scope: task`: when writing mode briefs, each declares resolution
  of authoring-principles deferred items (Ops low finding).
- AI-6 `scope: project · origin: sess-material-authoring-principles/reliability-security · review: review-reliability-security · subjects: SUBJ-006,SUBJ-004 · severity: critical · summary: Mode-B imported atom bodies reach Docent as opaque data unhardened · impact: Docent display channel is a live data!=instruction path · hash: sha256:527f312649fa4d60a6e175d24cdf64699675eee6a490f315e18dfa3617043226`
- AI-7 `scope: project · origin: sess-material-authoring-principles/architect · review: review-architect · subjects: SUBJ-001 · severity: medium · summary: Delegation rule relies only on operator escalation for ambiguous tasks · impact: Mode sessions may flood or silently skip escalation · hash: sha256:b184b334d2af0241de70f63413787929ae345b0e049fd7fb6d4aa610b7afec6e`
- AI-8 `scope: project · origin: sess-material-authoring-principles/operations · review: review-operations · subjects: SUBJ-003 · severity: medium · summary: Deferred contract and rollback lack a per-brief resolution duty · impact: Mode briefs may re-invent instead of declaring resolution · hash: sha256:61f86b193e0d2bb118d4174c36af0e41d2ba6c69952b67778aa2419f28cefbf3`

## Project-Wide Findings

Operator gate (Phase 5): `APPROVE: 1 2 3` — all three promoted as
project-scope Action Items (AI-6…AI-8).

- [x] BLG-1 · [critical] · Material bodies (esp. mode-B imports) reach the
      Docent as opaque data; inline (non-fenced) injection protection not
      yet specified beyond fenced-block inertness · why: Docent-display
      channel is a live consumption path of the data≠instruction invariant ·
      approved
- [x] BLG-2 · [medium] · Delegation-rule ambiguity is shared by all
      downstream sessions; escalation-to-operator is the only current
      release valve · why: mode sessions may flood or skip escalation ·
      approved
- [x] BLG-3 · [medium] · Two simultaneously deferred contracts (shape +
      rollback) without a declared reconciliation step invite incoherent
      mode designs · why: operator added reconciliation (AI-4), but the
      declaration duty per mode brief needs project-wide standing ·
      approved

## Critical Findings Downgraded for Invalid Justification

- Architect SUBJ-006 [critical] → high (no failure mode named); substantive
  content (consistency PASS) unaffected.

## Footer

- Backlog: promoted this session — BLG-1 (critical), BLG-2, BLG-3 (medium)
  → extracted as BLG-sess-material-authoring-principles-* entries.
  None resolved this session.
- Clarifications: 3 answered, 0 dismissed, 0 unresolved.
