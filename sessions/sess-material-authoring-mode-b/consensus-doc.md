# Consensus Document — sess-material-authoring-mode-b

- **Session:** sess-material-authoring-mode-b
- **Mode:** operational/v2.0.0, fallback Moderator (operator-in-the-loop)
- **Brief version:** v2 (CA-3) + operator arbitration round (Phase 4)
- **Verdict:** **Conditionally resolved** (all 4 roles support; Architect
  `concerns` = reservations, no block; operator rulings on A/B/C)
- **Date:** 2026-12-07
- **Deliverable:** mode-B section of spec `material-authoring`
  (0.2.0 → 0.3.0) — landed via Documentation Worker after operator Approve.

## Decision

Detailize authoring **mode B (materials derived from existing materials)**
on the mode-invariant core of `material-authoring`: there is **no atom-
import operation** — atoms are created from finished material by the
Assistant through the ordinary §3 submission; verification per batch runs
as a **three-stage flow** (Technician deterministic stage incl. the early
per-batch course-wide check set → Assistant logic-review with a weak-spot
annotation → Professor verifies-after-Assistant and approves) without
breaking §2's two-gate orthogonality; the name-clash policy (**OQ-C**) is
ordinary deterministic rejection plus Professor-approved rename proposals
whose closure-set completeness the Technician validates independently;
foreign-link dispositions and blocking per-atom provenance are contract
mandatory; the BLG-sess-mat-1 injection posture closes on a three-clause
residual-risk declaration; approval is one surface with a normative
review order.

## Subjects with Outcomes

| Subject | Outcome |
|---|---|
| SUBJ-001 entry & three-stage flow | agreed — no import operation; derivation via §3 submission; three-stage flow named as stages of the submission workflow, NOT a third automatic gate (gates §2 keep acceptance semantics); step loop external (cites §8 precedent); annotation = typed data object, surface-persistent within the batch (operator ruling A) |
| SUBJ-002 name clash (OQ-C) | agreed — clash = deterministic rejection with reason code; rename proposal (old_name, new_name, closure_set, link_type_map); Technician independently validates closure-set completeness over the destination index (inclusion predicate; incomplete ⇒ mandatory reject); pre-merge sequencing: intra-batch renames applied transitively → course-wide check set over resultant namespace → commit (atomic, no partial state); link closure is batch-cumulative (bounded window between commits, documented) |
| SUBJ-003 foreign-link disposition | agreed — disposition set: resolve-to-existing (Technician mechanical match), carry-in-as-new-atom, de-brace/drop, block-until-Professor; recursion of carry-in scoped to the batch (staged namespace); disposition fact + source identity are blocking provenance (write refused when missing, CA-3 Q4); completion indicator (resolved/pending) precedes item listing |
| SUBJ-004 approval & separable review | agreed — mode-A coherent-unit batches reused, ceiling parity ≤ one lecture (C9); one approval surface, normative review order: disposition section (+ go/no-go indicator) → prerequisite-gap listing → batch summary → approval act, each a distinct act of will; mode-B integer summary = mode-A scalars + constant-size additions (source count, disposition-type counts, unresolvable count); no content delta |
| SUBJ-005 BLG-sess-mat-1 posture | agreed — closes via three-clause residual-risk declaration (authenticity unverifiable post-hoc; adversarial phrasing may evade both reviewers; system guarantee = only dual-gate-passing content reaches Docent, not safety); weak-spot watching incl. adversarial-sounding phrasing is part of the Assistant logic-review stage (CA-3 Q3); pedagogical misfit folded into the same residual-risk category (LS); no detection machinery (boundary litmus) |
| SUBJ-006 delegation inventory | agreed — mode-B tasks classify under §1; named unclassifiable escalation classes: disposition-semantic-mismatch, structural-prereq-bridge, contradiction-detection (source/definition conflict = Professor judgment, never mechanical match); contradictions within source material escalate to the Professor (CA-3 Q2) |
| SUBJ-007 consistency & boundary | agreed — no contradiction with §1–§8; §7 cited, not redefined; annotation persistence scoped to the batch instance (operator ruling A), journal carries categories/counts not text; staging described as ordering property only (operator ruling B) |

## Agreed Decisions (spec-ready)

1. **No import operation.** Mode B creates atoms from finished materials
   (an earlier course, notes, finished files) through the ordinary §3
   structured input specification. Transformation labor: structure
   extraction, term selection, style normalization, rename and disposition
   proposals = Assistant; mechanical reading, format conformance, index
   queries, clash detection, closure-set validation, batch writes =
   Technician.
2. **Three-stage verification flow per batch** (operator CA-3 Q1, named
   contract flow, not a third gate): (i) Technician deterministic
   validation of the submission — per-file conformance plus the course-
   wide check set run early against the committed course state;
   (ii) Assistant logic-review producing a **weak-spot annotation**
   (typed object: category ∈ {prerequisite_gap, contradiction,
   adversarial-phrasing, …} with typed sub-items); (iii) Professor
   verifies the Assistant's review and grants content approval. §2's two
   gates remain the sole acceptance semantics.
3. **Weak-spot annotation lifecycle (operator ruling A):** surface-
   persistent **within the batch** — survives rejection so the Professor
   can compare prior flags against corrected material across the batch's
   correction rounds; discarded when the batch closes. Journal records
   annotation presence and per-category counts only, never text.
4. **Name clash / rename (OQ-C resolved):** clashing name = ordinary
   course-wide semantic rejection (reason code); correction = Assistant
   rename proposal carrying (old_name, new_name, closure_set,
   link_type_map); the Technician validates
   `all names matching old_name in the destination index ⊆ closure_set`
   as an independent deterministic predicate — incompleteness ⇒ mandatory
   rejection. Renames apply transitively in pre-merge:
   **renames → course-wide checks over the resultant namespace → atomic
   commit** (operator ruling B: the spec states this ordering property
   only; the staging mechanism belongs to the reconciliation contract).
   Link closure enforcement is batch-cumulative; the bounded validity
   window between commits is documented as inherent to batch atomicity.
5. **Foreign-link disposition:** every foreign link of a mode-B atom
   receives a mandatory disposition — resolve-to-existing-term (mechanical
   match by the Technician when semantic scope agrees), carry-in-as-new-
   atom (recursion scoped to the batch), de-brace/drop, or
   block-until-Professor. Provenance per atom (source material identity +
   per-link disposition) is **blocking**: the Technician refuses the write
   when missing. Divergent-definition matches are Professor escalations,
   never mechanical matches.
6. **One approval surface, normative order (CA-3 Q5б):** foreign-link
   disposition section (go/no-go completion indicator: resolved/pending,
   shown before item listing) → prerequisite-gap listing → batch integrity
   summary → approval act; each section a distinct act of will within one
   surface. Batch ceiling = mode-A parity (≤ one lecture). The mode-B
   summary extends the mode-A integer summary with constant-size fields:
   source count, disposition-type counts, unresolvable-disposition count.
7. **BLG-sess-mat-1 closure (residual-risk declaration, normative):**
   (a) provenance authenticity is unverifiable post-hoc (change-tracking
   ban); trust rests on the blocking provenance fact + Professor approval
   over final bytes; (b) adversarial phrasing may evade both the Assistant
   logic-review and the Professor's approval — weak-spot watching is a
   stage duty, not a system detector; (c) the system guarantees only that
   content passing both gates reaches the Docent view, not that it is
   safe. Pedagogical misfit shares this residual-risk category. Actors
   are not distinguished (operator ruling C): laundering by any trusted
   party is operational trust, outside contract enforcement.
8. **Escalation inventory (BLG-2 duty):** named unclassifiable classes —
   disposition-semantic-mismatch, structural-prereq-bridge,
   contradiction-detection; contradictions within the source material
   escalate to the Professor; the Assistant never silently smooths them.

## Role Reservations

- **Architect (status concerns):** prefers strictly surface-local
  annotations; overruled by operator ruling A(b) — accepts batch-scoped
  persistence provided the journal carries only categories/counts (no
  text) and persistence never crosses the batch boundary; requires the
  spec to phrase persistence as *surface-of-the-batch* property, not
  stored component.
- **RIS:** BLG-sess-mat-1 closure accepted only with the three-clause
  wording of decision 7 verbatim in spirit; expects the batch-cumulative
  window (decision 4) to be explicitly acknowledged, not implicit.
- **HCD:** satisfied by the go/no-go indicator and the constant-size
  summary; reserves that the disposition section must stay visually and
  procedurally separated within the surface (no blending into content).
- **Learning Scientist:** prerequisite-gap listing must remain typed
  (not prose) so the Professor's judgment is actionable without any
  automated pedagogical predicate; spot-check feasibility at derivation
  scale rests on the ≤ one-lecture ceiling.

## Operator Rulings (Phase 4 arbitration)

- **A (annotation lifecycle):** (b) surface-persistent within the batch —
  survives rejection within the batch instance; journal carries
  per-category presence counts only.
- **B (staging buffer):** (a) the spec states the ordering property only
  (renames → course-wide checks → atomic commit); the staging mechanism
  is a reconciliation-session contract matter.
- **C (laundering actors):** (a) not distinguished — provenance
  authenticity is an operational-trust matter for all parties.

## Open Questions

- OQ-F: annotation regeneration on correction rounds (full vs delta) —
  left to the external Professor↔Assistant workflow; contract only fixes
  that prior flags stay visible on the surface until the batch closes
  (decision 3). (RIS OQ1, LS OQ1 — same knot; non-blocking.)
- OQ-G: whether the mode-B summary needs per-source atom counts beyond
  source count — parked (constant-size scalars suffice for v0.3.0).

## Action Items

- AI-1 `scope: task`: draft the mode-B section of `material-authoring`
  (0.2.0 → 0.3.0, minor): mode-B section (three-stage flow, no-import
  statement, clash/rename policy, disposition set, one-surface review),
  §4 provenance blocking note, §6 bookkeeping (mode B resolved; carried
  requirements for reconciliation); BLG-sess-mat-1 → resolved via the
  residual-risk declaration; glossary check (no new terms expected;
  «weak-spot annotation» stays descriptive unless wording settles).
- AI-2 `scope: task`: carry to reconciliation session (AI-4): ordering
  property of decision 4 becomes its staging-model requirement; journal
  carrier must carry annotation-category counts; completion-indicator
  and summary scalars are approval-surface properties (no new machinery).
- AI-3 `scope: task`: mode-B session consumed §7 as mode-invariant given
  — no carry-back to checkpoint semantics.

## Project-Wide Findings

None promoted this session (all role findings resolved within task
scope; RIS laundering finding is the content of the decision-7 residual-
risk declaration, not a new project-wide finding).

## Critical Findings Downgraded for Invalid Justification

- RIS Phase-1 critical (SUBJ-005 laundering) — retained critical with
  proper justification (concrete attack scenario + subject named);
  dispositioned into decision 7 wording rather than downgraded.

## Footer

- Backlog: BLG-sess-mat-1 → **resolved** (residual-risk declaration,
  decision 7; subject to operator backlog gate at landing). BLG-sess-mat-2
  remains open (delegation ambiguity — escalation inventory shipped as
  decision 8, principle unchanged). BLG-sess-mat-3 — this brief discharged
  its per-brief resolution duty (declaration above); resolvable on
  closure. No new BLG promotions (operator gate: none offered).
- Clarifications: CA-3 5 answered, 0 dismissed; Phase-4 arbitrations
  A/B/C answered.
