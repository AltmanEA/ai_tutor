# Consensus Document — sess-assistant-spec-readiness

Date: 2026-12-07 · Engine: v2.0.0@fallback · Roster: Architect, Reliability
& Security Specialist, Human-Centric Designer, Learning Scientist/Pedagogy
Advisor · Rounds: 1 + targeted resolution (LS, de-blocked) · Brief v2 (CA-3
D1–D5 merged) · **Outcome: Resolved**

Per CA-3 D1 (operator ruling): the classifications below are **binding
after operator approval** of this document — they land in `WIP.md` as
Action Items and are consumed as data by the future Assistant-spec brief;
re-classification requires returning the item to the operator.

## Decision

The Assistant role specification session (skill / prompt-contract spec of
the Assistant, examiner-contract precedent shape) can open after exactly
**one hard prerequisite**: the mode-B typed weak-spot annotation typology
session. Everything else raised converges to absorbed-in-spec or adjacent.

## Subject Outcomes

### SUBJ-001 — Completeness inventory (composition vs white space)
Agreed. Landed specs already fix: role duties (`material-authoring` §1),
endpoint shape and sole-writer posture (`material-authoring-contract`),
mode-A step loop, mode-B three-stage flow incl. Assistant logic-review
(`material-authoring-modes`). White space the spec invents: draft-craft
invariants (example appropriateness as untyped prose invariant, segment
coherence, ordering heuristics over `requires` topology), Professor↔
Assistant interaction protocol, threat-model + audit-design chapter,
escalation-notice surface, delegatable-class list.

### SUBJ-002 — BLG cluster
- **BLG-sess-tec-1** (trust model / injection-via-content, high): **ABSORBED** (operator D2). Threat vectors are informational input to the spec's threat-model chapter; not a prerequisite. Backlog note to record: `consumed-by: assistant-spec`.
- **BLG-sess-tec-2** (formal algorithmizability criterion, medium): **ADJACENT**. Spec defines a minimal operational predicate for the delegation clause; the full formal criterion stays open in backlog.
- **BLG-sess-mat-2** (delegation ambiguity, medium): **ABSORBED as a mandatory in-spec clause** (RIS conceded in Round 1): the spec must define delegatable task classes operationally and require visible escalation (bounded notice: reason-code + estimated effort category, HCD). Mechanical enforcement stays with `material-authoring-contract` §2 write-enforcement. Entry stays open until the spec lands.

### SUBJ-003 — project-concept §6 OQs
All non-blockers: OQ-1 (name matching) and OQ-7 (cyclic links) — absorbable
draft conventions / Technician-side deterministic checks (Architect, LS
concurring); OQ-2, OQ-3, OQ-9 — adjacent KM naming/compatibility details,
deferred downstream. No §6 OQ is an Assistant-spec prerequisite.

### SUBJ-004 — Enforceability shape (examiner-precedent transfer)
Agreed with refinement. Prompt contract + pre-pilot audit transfers, but
audit instruments must be rebuilt on the Assistant's actual observables —
correction-round journal counts and structured submission payloads, not
dialogue telemetry (RIS; Architect substitute-observables proposal). The
**red-team corpus** is an output artifact of the in-spec audit-design
chapter, coordinated with the typology session so adversarial-phrasing
test cases align with the category set (RIS adjustment). No separate
audit session.

### SUBJ-005 — Professor↔Assistant protocol
**IN-SPEC by precedent analogy** (operator D5). Binding shape notes for
the future brief (converged HCD/Architect/LS): (a) metadata-not-deltas
discipline — Professor sees counts and count-deltas, never content diffs;
(b) mid-batch clarification must be a structured query-response within the
metadata frame, not open-ended content consumption (HCD, high); (c) draft
quality and Professor workload are coupled — draft-quality invariants
double as workload-proportionality bounds (LS, medium).

### SUBJ-006 — Sequencing
Agreed order: **① typology session → ② Assistant-spec session**. Pilot
tracks (exam readiness BLG-sess-exp-1, post-pilot calibration) are
independent and do not gate either.

## The Typology Prerequisite — Scope Ruling (Round-1 resolution)

Owner split accepted by all four roles:
- **Typology session owns**: named categories + criterion predicates.
  Minimum category set (mode-B §2.1): `prerequisite-gap`, `contradiction`,
  `adversarial-phrasing`, each with criterion predicate and sub-item
  schema. Landing form (extension of `material-authoring-modes` vs new
  annex) is decided at that session's propose step.
- **Assistant spec owns**: Professor-facing self-describing label wording
  (≤ ~20 words each, HCD) and the threat-model chapter's attack-scenario
  enumeration + defense invariants, which take the category names as
  primitives and cite the finished typology verbatim. No second session
  (Architect; RIS/LS/HCD concur).
- **Example-appropriateness does NOT join the typed set** — it is a
  Professor-approval dimension (`material-authoring` §2), incompatible with
  typed-criteria discipline (LS blocking question, resolved in Round 1).

## Recorded Residual Findings (feed the spec's residual-risk chapter)

1. [high] Indirect injection chain Professor-source → Assistant draft →
   Docent render → Student is tracked by no current spec; the Professor
   content-approval gate is declared the sole barrier and must be named so
   in the spec's residual-risk chapter (RIS, refined medium→chain
   enumeration; Architect concurs high for the declaration duty).
2. [medium] Bidirectional residual amplification: `material-authoring-modes`
   §2.6 declaration now applies both to what the Assistant reads and to
   what it generates (RIS).
3. [medium] Label-vs-definition ownership: settled by the owner split
   above; carried so the typology session does not produce labels it does
   not own (RIS).

## Action Items

- **AI-1** (`scope: task`): Schedule **sess-assistant-weak-spot-typology**
  (or mode-B extension) as hard prerequisite of the Assistant spec; scope
  per the ruling above; must state it closes the typology white space for
  both the annotation schema and the threat taxonomy.
- **AI-2** (`scope: task`, depends-on AI-1): Open
  **sess-assistant-spec** with scope: prompt contract (draft-craft +
  injection-defense invariants mapped to typology categories), interaction
  protocol (D5 analogy + shape notes a–c), threat-model + audit-design
  mandatory chapter (D3; red-team corpus as its artifact), residual-risk
  chapter (chain declaration above), delegatable-class list (mat-2
  clause), escalation notice surface.
- **AI-3** (`scope: task`): Backlog notes — tec-1 `consumed-by:
  assistant-spec`; mat-2 note `absorbed-by: assistant-spec clause`;
  tec-2 unchanged-adjacent. (Orchestrator applies at WIP update.)

## Post-Council Clarifications

None qualified — no role's material question survived Round 1 (all
resolved in-discussion). Learning round: n/a.

## Project-Wide Findings

— No cross-session findings. (BLG cluster disposition handled in-place:
tec-1/mat-2 absorbed-with-note, tec-2 adjacent; no new BLG marks earned
the promotion gate.)

## Transparency

- Critical findings downgraded for invalid justification: none.
- RIS P2 [high] blind-spot finding refined to [medium] chain-enumeration
  duty by convergence; Architect P2 [critical] resolved by CA-3 D3 and
  downgraded to [high] audit-mapping duty (documented adjustments, not
  downgrades-for-justification).
