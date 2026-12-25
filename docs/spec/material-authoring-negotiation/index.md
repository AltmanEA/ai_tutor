# Material Authoring Negotiation
id: material-authoring-negotiation
Version: 0.3.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/material-authoring-negotiation.changes.md

The Mode B **terminology negotiation** (terminology & structure) contract: the
structured proposal the Assistant submits before drafting any atom body,
the Professor's approval of it as a binding plan, and the renegotiation
loop that keeps drafting faithful to that plan. Detailized out of
docs/spec/material-authoring-modes/index.md section 2.1 under the
documentation-rules size limit; the Mode B flow and the two approval gates
(docs/spec/material-authoring/index.md section 2) are assumed and not
redefined here. Decided by consensus `sess-modeb-negotiation` (2026-12-24).

## 1. The negotiation proposal

- Before drafting any atom body, the Assistant's **authoring mode**
  submits a structured **negotiation proposal** with a closed field set: the
  new-term table (term, atom type, origin label `source-derived |
  reorganized | invented` plus a source-fragment boolean, `definition_gist`,
  proposed `requires` edges), the segment skeleton, the atom inventory with
  invented atoms marked (rationale per
  docs/spec/assistant-contract/index.md section 2), and contested items
  listed for Professor decision.
- Each **definition** row carries closed field `definition_gist`: one line
  stating the chosen main sense/role of the term in plain or already
  introduced language, with no `{}` link syntax and no atom markers; required
  for definition rows, omitted for example/assignment rows. Candidate
  formulations are drafts only and are not stored; contested alternatives
  appear only in contested items (at most two, one line each plus what the
  student must already know).
- The proposal header carries the Professor's optional transient
  `methodology_direction` line (e.g. `simple-to-complex`,
  `general-to-specific`, `mixed`); free text under scenario E, not
  configuration or stored state. Absent it, the Assistant applies the
  essence-before-implementation floor (docs/spec/assistant-contract/index.md
  section 2).
- **Origin labels carry the term decision; source-frequency is not a
  contract field** — the frequency anchor ("frequent → important")
  suppresses the reorganization that is Mode B's purpose. The
  `reorganized` label is a visible authorship claim; it never hides in
  summary prose.
- The proposal is a **transient document with machine-checkable form**:
  it lives exactly the batch's staging lifetime, is consumed by the
  pre-merge plan-fidelity check (docs/spec/material-authoring-modes/
  index.md section 2.3), and is destroyed automatically at any terminal
  batch state (docs/spec/material-authoring-contract/index.md section 3);
  it owns no persistent carrier and no fourth spec. Journal identity per
  docs/spec/material-authoring-contract/index.md section 4
  (`plan_version_seq`).
- Form checks (closed fields, enum values, no extras, rationale present
  per invented atom, `definition_gist` present as one line without `{}`
  syntax or atom markers on each definition row, `methodology_direction`
  one line) are audited per docs/spec/assistant-threat-model/index.md §2;
  content completeness is prose policy, never machine-gated.
- The proposal payload is an injection surface: the carry-in invariant
  runs on it before drafting (scenario E,
  docs/spec/assistant-threat-model/index.md §1).

## 2. Binding plan and the renegotiation loop

- The Professor's approval of the proposal is an act of will; the
  approved plan **binds** drafting. The approved identifier and edge
  sets are the baseline the Reviewer's plan-fidelity check compares
  against (docs/spec/assistant-contract/index.md section 2).
- **Drift** — any change to the identifier or edge sets against the
  approved inventory (atom add / remove / rename, atom-type change,
  segment composition or order, `requires` edges added or removed), or any
  change to the chosen main sense/role or prerequisite basis in
  `definition_gist` — triggers a **delta re-approval round** with the
  Professor. An edge discovered legitimately during drafting is never
  forbidden and never silent: it routes through the delta round.
- **`definition_gist` binds semantically**, not structurally: synonymous
  rewording preserving sense and prerequisite basis is ordinary correction;
  doubt about equivalence leans to the delta round (cheap: only changed
  rows, no correction-budget consumption). Wording taste never escalates.
  Body↔gist alignment is a Reviewer process duty
  (docs/spec/assistant-contract/index.md section 2), not a plan-fidelity
  verdict; mismatch is a visible signal, not a structural violation.
  Declared residual: an invisible-to-Reviewer substitution of the approved
  gist during drafting is not covered by the structural verdict; Professor
  content approval is the sole semantic authority (cf. semantic drift,
  docs/spec/material-authoring-modes/index.md section 2.6).
- **Wording inside already-approved slots is an ordinary correction**
  while it preserves the approved gist sense/prerequisite basis, and
  triggers no act of will.
- **Delta-only display**: a renegotiation request shows only changed
  rows against the approved plan under their prior row numbers; the
  full skeleton never re-renders. After the first round, every later
  round packages all deviations accumulated since the previous round.
- Rounds are **separate Professor acts of will**, journalized as the
  independent integer counter `renegotiation_rounds`
  (docs/spec/material-authoring-contract/index.md section 4); they never
  consume the batch's correction-round budget (silence-bias guard:
  asking the Professor must not cost the Assistant its correction
  budget).
- **Ceiling**: `renegotiation_rounds_cap` is operational configuration
  (`{value: null, required_before_pilot: true}`, per-discipline
  permitted, owner this document; values outside the spec tree).
  Reaching it discards the batch with cause
  `renegotiation_cap_reached` plus the bounded escalation notice
  (docs/spec/assistant-contract/index.md section 7).
- Post-hoc weak-spot typology covers missing prerequisites after the
  fact; it is **not** a basis for bypassing the delta round for
  deviations from the approved plan.

## 3. The terms section on the approval surface

- The approval surface of
  docs/spec/material-authoring-modes/index.md section 2.5 leads with
  «Terms introduced/changed in this batch»: an **independent execution
  check**, not a re-approval of terms and not an echo of the approved
  table — plan/fact counters (approved-vs-committed term and
  invented-atom counts) plus the delta list with per-row causes, framed
  "execution conforms to the approved plan: zero structural deviations /
  deviation list"; a term never renders without its comparison status. This
  verdict compares identifier and edge sets only; body↔gist semantic
  alignment is not verified by it (Reviewer process duty and Professor
  content approval cover it).
- Proposal and section render through a **three-level render-cascade**:
  aggregate counters plus contested items; per-row inventory with the
  invented marker, `definition_gist`, and one-line rationales; full
  drilldown behind the progressive-disclosure toggle
  (docs/spec/assistant-contract/index.md section 7). There is **no numeric
  table cap** — the fatigue guard is the mechanism, not a constant.

## 4. What the terminology negotiation is not

- Not a third gate: the two gates of
  docs/spec/material-authoring/index.md section 2 remain the sole
  acceptance semantics; the system carries no step state — the journal
  counters above are the only in-system trace.
- Not a negotiation channel after drafting starts: routing is hard per
  docs/spec/assistant-contract/index.md section 3 (pre-draft channel
  closes at the batch's first draft pass; later plan deviations surface
  only as Reviewer-detected delta rounds).

## Cross-References

- docs/spec/material-authoring-modes/index.md section 2.1 — the Mode B
  flow the terminology negotiation opens; sections 2.3, 2.5, 2.6 — fidelity
  ordering, terms
  section, residual declarations.
- docs/spec/assistant-contract/index.md sections 2, 3, 7 — Reviewer
  mode, invented atoms as approval objects, pre-draft negotiation
  routing, escalation notice; scenario E is owned by
  `assistant-threat-model`.
- docs/spec/material-authoring-contract/index.md sections 3–4 — batch
  lifecycle of the proposal and the two journal counters.
- docs/spec/material-authoring/index.md sections 1–2 — division of
  labor and the two gates, assumed.
- consensus `sess-modeb-negotiation` (2026-12-24) — the decision this
  document lands; consensus `sess-definition-selection` (2026-12-25) —
  `definition_gist`, semantic binding, structural-verdict non-coverage.
