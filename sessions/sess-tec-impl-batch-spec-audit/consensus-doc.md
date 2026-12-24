# Consensus Document — sess-tec-impl-batch-spec-audit

Session: spec-audit of the pilot-001 batch-commit gap (WIP "Material
batch-commit primitive" item 1).
Mode: operational/v4.0.0, fallback engine (`.council/fallback/index.md`).
Roles: Architect · Reliability & Security Specialist · Human-Centric
Designer (Core locked; analyzer skipped, Simple task; CA-3 not intended).
Rounds: 1 discussion round. Final statuses: all agree, stance support →
**Resolved**.

## Decisions

### SUBJ-001 — §3 inventory gap: CONFIRMED (spec defect, not only implementation gap)

- Finding (all roles): `technician-contract` §3 claims each inventory entry
  labels a call point or owning-annex behavior; the batch-commit primitive
  normatively mandated by `material-authoring-contract` §2–§3 is labeled
  nowhere — a pointer-without-label defect in the §2↔§3 closure.
- Minimal delta (minor bump 0.1.1 → 0.1.2, via Documentation Worker after
  operator Approve):
  1. §3 table gains ONE row:
     `Material batch commit & checkpoint evaluation | Assistant → Assistant
     | material-authoring-contract §2 write-boundary reuse; §3 batch-commit
     primitive (staging, atomic commit, discard); §5 checkpoint evaluation
     (Professor-triggered, Technician-executed, Professor-authenticated
     in-process channel)`
  2. §2 pointer-table `material-authoring-contract` entry extended to cite
     §2/§3/§4/§5/§6 (was §2/§4/§6) — same commit, pointer-discipline
     symmetry (HCD F-low).
  3. §3 preamble caller clause gains a distinguishing parenthetical:
     callers/consumers on the agent path stay "only Docent and Assistant";
     Professor-authenticated in-process operations (purge, vocabulary,
     retention-fold, checkpoint evaluation) are channel operations outside
     the agent-path caller taxonomy (Phase 6b operator-ruling precedent) —
     Security residual: the unqualified blanket clause is a documentation
     drift risk.
  4. §1 scope sentence untouched (abstract phrasing already covers it —
     Architect + HCD).
- Authority ordering (Security High, reaffirmed; Architect wording
  qualified): the bump lands BEFORE `sess-tec-impl-batch-decisions` opens
  and before any batch-commit code. Architect's distinction noted for the
  record: §3 is a label table, the annex is the authority source, so
  pre-bump implementation is inventory-skew (process-hygiene violation),
  not an authority violation; the ordering requirement holds either way.

### SUBJ-002 — checkpoint call point: option (b) + annotation

- Security's option (a) (Professor as formal caller / new row) RETRACTED in
  round 3: the Tier-1 gate-bypass finding is mooted by the Phase 6b
  precedent — Professor-authenticated in-process operations (purge per
  `retention-dynamics` §5, vocabulary, retention-fold) already live outside
  the §3 caller taxonomy; enforcement is the authentication gate on the
  channel, not the caller column.
- Checkpoint evaluation = deterministic idempotent predicate; it produces
  Tier-2 declared CRJ `checkpoint_evaluation` events under the existing
  journal model, not a write-gate path.
- Resolution: folded into the single §3 row label (wording above);
  caller→consumer stays `Assistant → Assistant`; caller-clause
  parenthetical per SUBJ-001 item 3.

### SUBJ-003 — CRJ defer: re-opened as explicit WIP deferred obligation (no spec change)

- Phase 6 "CRJ deferral stands" was circular (no producer absent the
  primitive). The defer becomes a named obligation attached to the
  batch-commit implementation cycle (WIP item 3).
- §6 substrate table untouched: the CRJ row already exists; the checkpoint
  is an event class within it (`material-authoring-contract` §4) — no new
  substrate, no non-overlap risk (all roles).

## Format-version ladder (Security Medium → retracted → recorded as forward condition)

- `technician/version.py` `FORMAT_VERSION` is the data/envelope format pair
  (`tec.in.v1`/`tec.out.v1`), not the spec document version; a spec-text
  bump changes no ladder rung. Legacy-bundle dispatch of an unknown
  operation fails closed (exit 6, zero writes — Phase 6b precedent).
- Forward condition bound into `sess-tec-impl-batch-decisions`: if the
  transport decision selects CLI envelope with arrays (`tec.in.v1` schema
  change), a `FORMAT_VERSION` bump is mandatory in the same atomic
  changeset.

## Reservations (recorded, non-blocking)

- Architect (concern, wording): "unauthorized boundary extension" overstates
  the pre-bump state; adopted formulation is inventory skew — ordering
  requirement unchanged.
- Security open items carried to `sess-tec-impl-batch-decisions`: (a)
  namespaced refusal-code posture for checkpoint auth failure
  (`mat.round.*` allocation is the owner's call); (b) transport-vs-row
  annotation refinement if in-process API is chosen.
- HCD open items resolved by the delta shape: preamble parenthetical chosen
  over table-caption footnote; §5 rides in the §2 pointer table.

## Action items

1. `scope: task` — Documentation Worker: land the 0.1.2 bump (three edits
   above + changelog + re-pin guides + manifest regen) in ONE atomic commit
   after operator Approve; blocks item 2 below.
2. `scope: task` — WIP: batch-commit task re-sequenced — bump lands first,
   then `sess-tec-impl-batch-decisions` (transport ruling + CRJ carrier +
   staging/decay/checkpoint decisions), then Implementation Worker cycle
   with CRJ landing simultaneous (Security recommendation adopted).
3. `scope: task` — WIP item 3 gains the bound condition: envelope-schema
   change ⇒ `FORMAT_VERSION` bump in the same changeset.

## Escalations

None.

## Critical findings downgraded for invalid justification

None.

## Backlog visibility

— No new cross-session findings; existing BLG items untouched.

footer-cost: touchpoints=2 (operator instruction turns) · phases=3 ·
replays=0 (role re-launch after provider model-tier error, not a protocol
replay)
