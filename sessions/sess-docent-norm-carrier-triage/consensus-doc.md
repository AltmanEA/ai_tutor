# Consensus Document — Docent Norm-Carrier Triage

- **Session:** sess-docent-norm-carrier-triage
- **Date:** 2026-12-09
- **Engine:** v2.0.0 (fallback), Moderate classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Operations Engineer (Extended, analyzer-recommended; Learning
  Scientist not activated — norm bodies are landed givens)
- **Verdict:** Resolved (all four roles support; Phase 2: 3 agree + 1 concerns,
  Phase 3: 4 agree; no blocks; the single inter-role divergence — two-step vs
  atomic commit — resolved in round 1 in favor of the atomic rule)
- **Brief:** v1 (CA-3 not intended; open questions are the triage output)
- **Subjects:** SUBJ-001 route · SUBJ-002 assistant-contract §6 · SUBJ-003
  transition discipline · SUBJ-004 draft-exit prerequisites · SUBJ-005
  audit/provenance hygiene

## Decision

### 1. Defect adjudication (SUBJ-001)

The `docent-contract` §2 owners-table rows naming `sess-control-skill-pedagogy`
§1–§10 and `sess-docent-chain-closure` §1–§10 as norm owners are a
**documentation defect**: consensus documents are decision provenance, never
norm carriers (AGENTS.md doctrine; landed precedent `technician-contract` §2,
landed-owners-only). The norms they carry live outside the manifest, outside
`check_all.py` coverage, and inside operator-cleanup territory
(`.council/fallback/index.md` §Session workspace lifecycle) — a pruned session
dir silently orphans them with zero signal to the sole error control (commit
audit). Roles' criticals (HCD: AGENTS.md §1 manifest-only reading path broken;
Ops: zero observability + lifecycle exposure) stand justified as-is.

### 2. Route ruling (SUBJ-001)

Route **(a) annex-per-consensus**, adopted unanimously: two new named
`docs/spec` carriers following the `material-authoring-modes` precedent.

- Route **(b) in-body absorption is arithmetically dead**: `docent-contract`
  measures exactly 200 content lines against the ≤200 ceiling (rule-1 high;
  orchestrator-verified); absorption breaches immediately. Pointer rewrites
  into that file must stay length-neutral.
- Route **(c) fold-in is ineligible** for both clusters: `docent-explain` §1
  places the control skill out of its scope and the render segment is a
  declared wrapper over it; a fold creates a second source of truth inside a
  spec whose scope table disowns the norm. `learning-process` stays the §4
  index entry only, never an owner.
- **Two annexes, not one combined carrier**: distinct consumer-invariant sets
  (selection/pedagogical-choice vs output-forming pipeline), independent
  version/changelog/revert boundaries, per-cluster pointer stability.
  Maximum simplicity governs machinery, not file count (same precedent
  applied twice).
- Working ids (operator may rename before landing): `docent-control-pedagogy`
  (DS-1 body) and `docent-render-closure` (DS-2 body).

### 3. Numbering and body fidelity (SUBJ-001, SUBJ-003)

Annex section numbering **keeps the consensus §1–§10 verbatim**: ~13 in-body
citations in `docent-contract` cite precise clause anchors (`§1`, `§6–§7`,
`§2/§4`, `§8`); renumbering silently invalidates every one with no audit
signal. Norm bodies are copied unchanged from the consensus Decision sections
with the auditable-vs-promise split preserved; the pointer rewrite is a pure
target swap, diff-auditable.

### 4. Provenance/supersession header (SUBJ-003)

Mandatory first content line of each annex: the norm binds here; the deciding
consensus (`sess-control-skill-pedagogy` / `sess-docent-chain-closure`,
2026-12-08) is decision provenance, not authority. This mirrors the landed
`technician-contract` §2 consensus-provenance rule. The consensuses stay
Resolved and immutable — no bilateral cross-notes, no consensus edits.

### 5. assistant-contract §6 (SUBJ-002)

The rewrite of "invariants are carried authoritatively by consensus
`sess-docent-chain-closure`" to point at the landed render-closure annex is
**carrier hygiene, not DS-2 re-litigation** — the DS-2 "no second bump"
prohibition governs reopening invariants, not naming a manifest-tracked
carrier. The replacement must preserve the "carried authoritatively by"
semantics verbatim (sole-barrier declaration; diff-review checklist item).

### 6. Commit structure (SUBJ-003)

**One atomic commit** for the whole migration: both annexes + manifest
regeneration + changelogs + `docent-contract` §2/header/§6 pointer flips +
`assistant-contract` §6 flip + `learning-process` §4 index additions. The
Architect's two-step was withdrawn in round 1: it leaves a committed
intermediate state where pointers cite `sessions/` while annexes exist — the
dual-citation window the migration exists to close. Revert-as-recovery
operates on the coherent bundle. Landing executes through the Documentation
Worker after operator approve (AGENTS.md §2).

### 7. Draft-exit prerequisite list (SUBJ-004)

`docent-contract` may flip `Status: active` when:
1. both annexes landed and manifest-tracked (ids, versions, changelogs);
2. zero `sessions/` citations remain in `docs/spec` text;
3. `check_all.py --root . --core-root .council` clean-or-known-baseline (the
   5 baseline lows are not to be "fixed" speculatively; any incidental
   closure is recorded, not assumed);
4. both consensuses' footer backlog obligations closed;
5. retention honored: `sessions/sess-control-skill-pedagogy/` and
   `sessions/sess-docent-chain-closure/` survive untouched until the
   migration commit lands (mandatory prerequisite; no cleanup schedule may
   fire against them before it);
6. guide pins: verify-don't-assume line — no guide pins `docent-contract` or
   `assistant-contract` today and the route touches no pinned spec, so no
   `guide-stale` obligation fires; future guide adoption of the annexes is a
   separate later decision (explicit in/out ruling, expected-advisory rule).

### 8. Audit-rule extension (SUBJ-005)

**Do not** add a `check_all` rule flagging active-spec references into
`sessions/`/`archive/` (Operations recommendation, unopposed): Maximum
simplicity — the defect class is closed by the provenance rule plus
diff-review checklist, and the post-migration steady state produces zero such
references. Revisit only if the pattern recurs.

## Subjects with outcomes

- SUBJ-001 — agreed (routes (b) and (c) ruled out with evidence; (a) ×2).
- SUBJ-002 — agreed (carrier hygiene; phrasing-preservation checklist item).
- SUBJ-003 — agreed (atomic commit binding; verbatim numbering; header).
- SUBJ-004 — agreed (operator ratified annex Status `active` and both ids,
  2026-12-09; prerequisite list as above).
- SUBJ-005 — agreed (no rule extension; baseline not speculatively touched).

## Reservations

- R&S: `material-authoring-modes` launched `draft` (verified) — the
  direct-active proposal deviates from precedent; resolved as operator
  ratification point, not a block.
- None other.

## Open questions

None — both points (annex `Status` at landing, final ids) ratified by the
operator on 2026-12-09: direct `active`, ids `docent-control-pedagogy` and
`docent-render-closure` confirmed.

## Action Items

- [ ] Execute migration via Documentation Worker (propose → operator approve →
      single atomic commit): annexes, manifest, changelogs, `docent-contract`
      §2/header/§6, `assistant-contract` §6, `learning-process` §4.
      `scope: task`
- [ ] Record retention note beside both session dirs' lifecycle (no cleanup
      before the migration commit). `scope: task`
- [ ] At landing: record `check_all` baseline comparison (any incidental
      closure of the 3 legacy lows) in the landing summary. `scope: task`
- [ ] Operator ratifies annex Status and ids (this document, Open questions).
      `scope: task`
- [ ] Sweep and fix remaining consensus-as-norm-carrier declarations in docs/spec
      `scope: project · origin: sess-docent-norm-carrier-triage/reliability-security · review: review-r-and-s · subjects: SUBJ-001,SUBJ-005 · severity: medium · summary: Sweep and fix remaining consensus-as-norm-carrier declarations in docs/spec · impact: status_label wording owned only by sess-s5 consensus doc · hash: sha256:8f9c971566524db97c3c3946cedf9521554dbd1e91c48e74f38d93fe8dbb33f2`
- [ ] Prohibit sessions/-pointed norm owners in documentation-rules
      `scope: project · origin: sess-docent-norm-carrier-triage/operations · review: review-operations · subjects: SUBJ-001,SUBJ-003 · severity: medium · summary: Prohibit sessions/-pointed norm owners in documentation-rules · impact: prevention; closes the class before more drafts accrue it · hash: sha256:09146293960b6ed3f80ade414dca768fd7482003299e57dcddae38f78cd0a8c1`
- [ ] Define draft-exit criteria convention for contract specs
      `scope: project · origin: sess-docent-norm-carrier-triage/architect · review: review-architect · subjects: SUBJ-004 · severity: low · summary: Define draft-exit criteria convention for contract specs · impact: docent-contract is first draft-exit; pattern will recur · hash: sha256:116994e3dc2bdbe0d53cab6a1e8a4610c868831f759b4e4382365c45b71e39d0`

## Project-Wide Findings

Operator gate reply (2026-12-09): `APPROVE: 1 2 3 · DISMISS: — · DEFER: —`
(3 marks received, 3 retained). Ratifications recorded: annex Status at
landing `active`; ids `docent-control-pedagogy`, `docent-render-closure`
confirmed. All three items promoted to Action Items with `scope: project`
below and extracted to the backlog by `extract_project_findings.py`.

## Backlog line

Active: BLG-sess-exp-1 (open) · resolved since previous session: BLG-sess-tec-2.

## Downgraded criticals (transparency)

None — both Phase-2 criticals (HCD SUBJ-001, Architect fold-in) carried
concrete failure modes and subject ids and were retained as stated.
