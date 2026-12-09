# Consensus Document — Technician Spec (Landing)

- **Session:** sess-technician-spec · **Date:** 2026-12-09
- **Engine:** v2.0.0 (fallback), Moderate, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Operations Engineer (Extended, analyzer-confirmed)
- **Verdict:** Resolved — all four roles agree; three criterion-level splits
  closed by operator decisions 2026-12-09 (below); no blocking reservations
- **Brief:** v1 (CA-3 not intended); anchor: readiness + journal-model +
  technician-form consensuses + three landed annexes
- **Deliverables:** this consensus + staged spec
  `sessions/sess-technician-spec/staging/docs/spec/technician-contract/index.md`
  + staged changelog
  `sessions/sess-technician-spec/staging/CHANGELOGS/technician-contract.changes.md`

## Decision

`technician-contract` 0.1.0 is **staged** as an eight-chapter composition
shell in the `docent-contract` §2 shape. It composes the three landed
Technician annexes plus `calibration-telemetry`, `professor-vocabulary`
(boundary), `learning-process` §1–§4, `material-format` §6 and
`material-authoring-contract` §2/§4/§6 **by pointer only**, never restated.
The genuinely new top-level text is the component shell + function inventory,
the invocation contract, generalized no-own-authority, the tool-boundary
runtime-gate observables, the journal composition/lifecycle chapter, the
two-channel audit split, and the residual aggregation with boundary litmus —
all carried verbatim or by pointer from the readiness, journal-model and
technician-form consensuses. Landing runs through the Documentation Worker
as one atomic commit **only after the operator's step-(5) approve**.

### Operator decisions on the three live splits (2026-12-09)

1. **Refusal-journal completeness → Option B, named §8 residual.** §8
   declares: *"absence of a refused-invocation CJ entry is undetectable from
   CJ alone"* (label: promise-bound). The mechanical criterion-level
   completeness predicate in §6 (the lone R&S position) was rejected 3-to-1:
   a detector component breaches the boundary litmus (SUBJ-001: no new gate
   beyond the named gates) and D4/no-infrastructure posture. Torn cases stay
   decidable via the §6 disposition invariant, whole-or-none, and
   rejection-side-durable refusals — no detector is promised or created.
2. **Torn-refusal direction → Option X, rejection-side-durable.** A torn
   refusal resolves *"refusal stands, writes absent"*: the refused invocation
   resolves durable before the journaling side-effect; the CJ entry completes
   atomically with the refusal fact, never ahead of store writes (Architect +
   R&S; Operations' whole-or-none-symmetric was rejected — it makes a torn
   refusal indistinguishable from no attempt, the exact suppressible-silent
   state). This sharpens, does not reopen, journal-model §4's merged
   torn-state ruling. Concurrent same-scope append stays free choice +
   always-journaled (Operations), decided independently of this direction.
3. **§2 provenance shape → Option Z2, inline citations only, with the
   operator's doctrinal refinement.** Consensus documents are decision
   provenance, **never norm carriers**: no first-class provenance rows in the
   §2 pointer table (Operations' packaging argument — unversioned docs under
   `sessions/**` would force version-pinning or ship dangling pointers —
   prevails over Architect/HCD's first-class-rows preference, which the
   earlier 3-to-1 vote favoured). The §2 table holds **landed,
   manifest-tracked owners only**. All normative content the consensuses
   decided **for the contract itself** (CJ/SAJ/CRJ, input depth, lifecycle,
   durability, residual) is written **in full in the contract body**, not
   pointed into `sessions/`; consensuses are cited name-inline as origin
   only. This also fully closes the Architect HIGH anti-rival-index finding:
   the table stays homogeneous and `learning-process` §4 remains the sole
   normative annex index.

**BLG raised for the operator (post-landing, not this commit):** `docent-contract`
§2 carries two first-class consensus rows (`sess-control-skill-pedagogy`
§1–§10, `sess-docent-chain-closure` §1–§10) whose norms live **outside
`docs/`** (verified: absent from every landed spec). Under the ruling above
these are rival norm-carriers; recommend relocating their norms into
`docent-contract` body (or a landed doc) when it moves out of `draft`.
Recorded, not executed here.

### Chapter-by-chapter outcome

| Ch. | Content | Layer | Source |
|---|---|---|---|
| §1 Scope | in/out; magnitudes-never-revalued line; glossary verbatim | auditable | readiness §2/§5 |
| §2 Composition | pointer table (landed owners only); pointer rule; no-rival-index; consensus-provenance rule (Z2); dual-layer split | auditable | readiness §2; `docent-contract` §2 precedent |
| §3 Component shell | deterministic function inventory, caller→consumer ∈ {Assistant, Docent}, one-sentence guard, machine-only output, no magnitude | auditable | `sess-technician-form` SUBJ-003/004/005; `learning-process` §2 call points |
| §4 Invocation contract | `f(data, step_id, parameters) → (result, journal)`; one call = one student; JSON + exit code; startup format check **before** scope validation with observed-vs-required + zero-differentiation on scope-resolved paths only | auditable | journal-model §4 |
| §5 No-own-authority | no write/purge/eviction/pedagogical authority | auditable | `sess-technician-form` SUBJ-003/005; journal-model §5 |
| §6 Runtime-gate + journal lifecycle | two-tier ruling; substrate table + non-overlap (verbatim) + double-enumeration; cross-scope enumeration ban, disposition invariant (observable-posture), self-contained retention annotation; input depth; hash-vs-value; namespacing registration; scope/atomicity/**rejection-side-durable**; chain verification; lifecycle envelope; readability bound; refusal journaling (verbatim); uniformity (scope-bound only); discard-trace shape; contract-observable set | auditable (gates) + promise-bound (uniformity) | journal-model §1–§5; readiness §3; operator decisions 1–2 |
| §7 Audit split + two-channel | agent machine JSON; Professor in-process closed-enum field **derived solely from CJ entries** (verbatim) over five sources; derived `audit-fidelity` (live/evidence-limited), never stamped; label + disclosure-parity discipline; `evidence-limited` never malfunction; pre-pilot passive reads only | auditable + promise-bound | journal-model §2; D4; `assistant-contract` §7 pattern |
| §8 Residual + boundary litmus | aggregated annex residuals by pointer + named refusal-completeness residual (decision 1); verification-debt ladder cluster; no new component; landing obligations (recorded) | declared, never gated | readiness §3; journal-model §2/§4/§5; operator decision 1 |

### Verbatim landing obligations (anti-slippage trio — HCD/Architect)

Landed **word-for-word**, never paraphrased:
- §7: **"derived solely from CJ entries"** (journal-model §1, narrowing
  readiness's "derived solely from the journal");
- §6 uniformity enumerates exactly the journal-model §5 scope-bound
  observables and states scope-less refusals get fail-closed posture +
  refusal journaling, **not** a uniformity clause;
- §4 observed-vs-required pair + zero-differentiation attached to
  scope-resolved paths and the refused-entry record only.

## Subjects with outcomes

| Subject | Status | Note |
|---|---|---|
| SUBJ-001 scope/boundary | Agreed | no new component; magnitudes never valued |
| SUBJ-002 composition | Agreed | Z2 provenance; landed-owners-only table; no rival index |
| SUBJ-003 component shell | Agreed | inventory labels §2 call points / annex behaviors; consumers {Assistant, Docent} |
| SUBJ-004 invocation | Agreed | startup check before scope; rejection-side-durable |
| SUBJ-005 no-own-authority | Agreed | no eviction/purge/write/pedagogical authority |
| SUBJ-006 runtime-gate + journal | Agreed | named §8 residual (decision 1); cross-scope ban; disposition invariant |
| SUBJ-007 audit split | Agreed | derived-not-stamped audit-fidelity; agent-render-mediated consumption |
| SUBJ-008 residuals + staging | Agreed | single §8 aggregation by pointer; WIP-2/OQ-5 kept out of §8 |

## Conflicts and disagreements

Three criterion-level splits; all resolved by the operator decisions above.
Vote record: completeness predicate 1(R&S) vs named residual 3; torn-refusal
asymmetric 2(Architect,R&S)+HCD-aligned vs symmetric 1(Operations); provenance
rows 3( Architect,HCD; R&S-neutral-leaning) vs inline 1(Operations) — the
latter overturned to inline by the operator's doctrinal refinement (consensus
docs are not norm carriers).

## Reservations

All four roles closed at **agree**. Non-blocking staging notes honored:
readable-span clause names no mechanism (config value only); disposition and
ordering clauses stay invariant-shaped, never commit-sequencing; no sentence
promises a completeness detector inside the tool; HCD reservations closed by
verbatim transfer of the anti-slippage trio.

## Explicit statements (DoD 4)

- **No annex is edited**; the operator-approved one-sentence reserve in
  `read-path` §7 / `write-gates` §8 stays **unused**.
- **No new stored category** is introduced (journals are not the
  `learning-process` §4 inventory; no new field).
- **No magnitude is valued** anywhere in the contract (windows, intervals,
  thresholds, N, spacing, caps are named only, configuration-owned).
- **No new component or runtime gate** beyond the named tier-1 gates is
  created (boundary litmus holds).

## Landing obligations (DoD 5)

- Documentation Worker assembles and lands after operator approve; **one
  atomic commit** for `docs/spec/technician-contract/`,
  `CHANGELOGS/technician-contract.changes.md`, `docs-manifest.yaml`, and the
  `WIP.md` item-4 mark; no partial docs commit.
- WIP item 5 (`learning-process` §4 sixth pointer, guide pin checks, manifest
  regen) and item 6 (BLG-sess-tec-2, `assistant-contract` §7 extension) are
  **explicitly deferred** to separate commits, not this one.
- Staged metadata: id `technician-contract`, Version 0.1.0, Status draft,
  Abstraction format, changelog-path `CHANGELOGS/technician-contract.changes.md`.

## Advisory audit (DoD 6, warn-only)

Staged text audited in isolation: content-line count **87** (≤ 200,
documentation-rules §7.3 compliant); findings limited to 2 LOW
`unresolved-reference` from range notation (§1–§9 spans, non-blocking by
design). The single "critical" in the isolated run is manifest-parity against
the temp root (no manifest present) — an artifact of the sandbox, not a
staged-text defect. Repository baseline unchanged: 5 legacy low findings
(2 `guide-stale`, 3 `unresolved-reference`), pre-existing, out of scope.

## Backlog line

- BLG-sess-tec-2 · open · (closure: post-landing `assistant-contract` §7
  extension; WIP item 6; not a prerequisite).
- NEW docent-contract §2 rival-norm-rows finding · open · operator triage
  (post-landing; see Decision "BLG raised").
