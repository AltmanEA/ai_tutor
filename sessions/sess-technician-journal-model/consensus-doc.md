# Consensus Document — Technician Journal Model

- **Session:** sess-technician-journal-model · **Date:** 2026-12-09
- **Engine:** v2.0.0 (fallback), Moderate, 1 discussion round + one targeted
  resolution exchange
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Operations Engineer (Extended, analyzer-recommended)
- **Brief:** v1 (CA-3 not intended)
- **Verdict:** Resolved, conditionally — all four roles support; HCD's three
  conditions are bound in §2/§5; no blocking reservations remain
- **Anchor:** `sess-technician-spec-readiness` consensus + three annexes
  (`write-gates` 0.1.0, `read-path` 0.1.0, `retention-dynamics` 0.2.0)

## Decision

**One naming clause and three independent substrate clauses — not one umbrella
journal.** Auditability decomposes into the **computation journal (CJ)**, the
**step audit journal (SAJ)** and the **correction-round journal (CRJ)**,
composed by an explicit non-overlap / double-enumeration rule. CJ is a
mandatory per-invocation, persistent per-scope append-only hash chain owned by
the Technician; SAJ and CRJ keep their landed owners, anchors and enumeration
rules. The five deliverables and the step-context handoff are fixed below.

### 1. Substrate map and non-overlap (SUBJ-001)

| Substrate | Owner | Scope | Event classes | Retention anchor | Enumeration rule |
|---|---|---|---|---|---|
| **CJ** — computation journal | Technician (mandatory, `sess-technician-form` SUBJ-003/006) | per invocation, one persistent chain per student-scope | every operation's computation record; refused-invocation class (startup version mismatch, wrong/mixed scope); chain-verification outcomes; rotation-anchor entries | the scope's course-lifecycle anchor; entries inherit the class of the step/scope they describe; survives purge as documented honest loss (§2, §5) | canon for **how the tool computed or refused**; never the learning-process audit enumeration; cross-surface references by pointer only |
| **SAJ** — step audit journal | `learning-process` §3, declared in `write-gates` §8 | per student, step-bound | flagged announcements, announced scopes, gate-chain rejected appends, accepted-append announcement scopes, `version_token` resolution events (`read-path` §7), purge entries (`retention-dynamics` §5) | inherits the originating step's retention class | **sole audit enumeration surface** for the learning-process substrate — no parallel log, no new category, no new field |
| **CRJ** — correction-round journal | Technician-owned, `material-authoring-contract` §4 | per course, authoring side | submission, rejection, correction round, batch discarded, checkpoint evaluation | course audit horizon (`mat` §4); not the learning-process classes | canon for authoring-side events; untouched by this session |

**Preamble (must land with the table).** The journals are **not** the
`learning-process` §4 stored inventory: the inventory and
no-new-stored-categories rules govern the *store*, not the audit journals.
CJ is mandated by `sess-technician-form`; SAJ and CRJ are named givens.

**Non-overlap clause (cite verbatim at landing).**

> Every fact belongs to exactly one substrate: facts about how the tool
> computed or refused → CJ; facts about the learning-process evidence
> lifecycle → SAJ; facts about material authoring → CRJ. An event enumerated
> on one surface is canonically true there and is referenced elsewhere by
> pointer (identifier) only; no personal or evidence value is copied across
> surfaces. Bare "the journal" is banned outside the substrate table; the
> canonical short names are **CJ**, **SAJ**, **CRJ**.

**Double-enumeration assignments.**

| Event | Canon | Other surface |
|---|---|---|
| Gate-chain reject on a validly scoped append | SAJ (`write-gates` §2/§8) | CJ records its own computation of the invocation (native content, deterministic result; not an audit restatement) |
| Wrong/mixed-scope refusal | CJ refused-invocation class | SAJ untouched — no valid originating step exists; an SAJ entry requires a step/scope and inherited class, and writing into a foreign scope's SAJ is a cross-scope privacy breach |
| Startup format-version refusal | CJ refused-invocation class (scope unresolved) | SAJ untouched — precedes scope, step and evidence |
| Chain-verification failure | CJ | SAJ untouched |
| Rotation-anchor entry | CJ | — |
| Purge event | SAJ (`retention-dynamics` §5) | CJ records the executing call's own outcome, if any |
| Purge-during-write conflict | split by fact: purge occurrence → SAJ; the conflicted call's outcome → CJ | — |
| `version_token` resolution events | SAJ (`read-path` §7) | CJ records the call's computation |
| Correction-round events | CRJ (`mat` §4) | — |

Why CJ, not SAJ, for scope refusals: scope validation is **invocation-level**
(one call = one student) and not one of the five gate-chain predicates
(`write-gates` §2); SAJ entries bind an originating step and inherit its
retention class (`write-gates` §8), and a wrong-scope call has none. Zero
writes erases the store effect, not the audit fact.

**Annex disposition: none.** The top-contract naming clause and this
assignment resolve the `read-path` §7 / `write-gates` §8 ambiguity; both
annexes keep their scoped meaning (SAJ remains the sole learning-process
surface; "no new field" holds). The operator-approved one-sentence reserve
(2026-12-09) stays unused by default. Readiness §5's "derived solely from the
journal" lands as **"derived solely from CJ entries"**.

### 2. Input depth and minimization (SUBJ-002)

**Concept-level field set of a CJ entry:**

- `step_id` — or a `scope: unresolved` marker on refused invocations;
- scope class / identifier (never a student identity value);
- input hashes **over identifier/structural fields only**;
- in-force-parameter **pointers** (never values);
- applied-rule identifiers;
- per-dropped-element records `{dropped_id, applying_rule_id}` — the
  structural exclusion category derives from the rule identifier, never a
  separate enum owner;
- result / namespaced reason code;
- timestamp;
- retention-class annotation (inherited, never chosen by the entry);
- rotation-anchor entries additionally carry the previous segment's head as a
  continuity pin.

**Hash-vs-value rule (three-way, must-change classification).**

- *Never stored anywhere:* raw personal values, free text, material content,
  narrative payload, cognitive-state labels.
- *Hashed:* inputs whose only identifying form is content-bearing — digests
  over identifier/structural fields, never over raw content.
- *Stored plain:* identifiers, structural enums, rule ids, namespaced codes,
  parameter pointers, timestamps, retention annotations.
- A field that cannot be expressed as an identifier or structural enum does
  not enter CJ. This closes the offline-preimage / shadow-store vector: any
  plausible preimage was already retained-or-purged alongside the evidence.

**Retention inheritance and purge.** A CJ entry inherits the retention class
of the step/scope it describes, exactly as SAJ entries do; a refusal with no
resolvable scope carries the course-lifecycle class. CJ **survives purge under
inherited classes while its evidentiary substrate does not** — the same
documented honest loss as `retention-dynamics` §5, stated for CJ rather than
implied. Because no values enter CJ, the surviving residue is not a shadow
store.

**Summary field sufficiency (HCD condition).** The Professor-facing in-process
closed-enum summary is derived **solely from CJ entries** and consumes exactly
five sources: (i) outcome/reason code, including namespaced refusal codes;
(ii) applied-rule id set; (iii) per-dropped-element `{id, applying-rule-id}`;
(iv) scope-validation disposition; (v) an **`audit-fidelity` closed enum
(`live` / `evidence-limited`) derived from existing annotations** (purge-entry
presence + surviving class of referenced entries) — a projection, never a
stamped field and never a new stored category. Deterministic, non-additive,
off the agent-output path.

**Replay and its honest limit.** CJ (hashes, parameter pointers, applied
rules) + stored records + pinned parameters reproduces the computation; replay
**cannot** certify pre-hash authenticity, post-purge reconstruction, or
dropped rationale beyond rule identity — declared `read-path` §7 style.

### 3. Reject/reason-code namespacing (SUBJ-003)

| Namespace | Owner | Covers |
|---|---|---|
| `tec.write.*` | Technician | append-boundary and write-refusal outcomes: gate-chain rejects, scope-validation refusals, format-version write refusal, chain-failure block on append |
| `tec.read.*` | Technician | read-path validation and read refusals: `version_token` failures, read-time validation, chain-failure block on picture reads |
| `mat.round.*` | material-authoring contract | correction-round events |
| `prof.voc.*` | `professor-vocabulary` | vocabulary boundary; its behavioural enum **values** stay outside the contract |

- **Allocation rule:** each namespace owner allocates and extends its own
  codes; the top contract registers **namespaces and ownership only** — no
  literal code enumeration, no unified registry. A new namespace requires the
  contract owner's allocation and operator approval at landing.
- **No cross-namespace reuse**; the same condition carries the same code
  inside its namespace; prefixes disambiguate collisions; a code is opaque
  outside its namespace. The prefix is chosen by the **operation being
  refused** (append → `tec.write.*`, read → `tec.read.*`), not by the cause.
- **Journal recording:** each outcome carries exactly one namespaced reason
  code; refusal entries carry the code with the minimal refusal field set; no
  content.

### 4. Scope validation, atomicity, chain integrity (SUBJ-004)

- **One call = one student-scope.** Scope validation precedes the gate chain;
  wrong or mixed-scope identifiers → whole rejection, namespaced code, zero
  writes, one CJ refused-invocation entry (scope class, code, timestamp; no
  identity, no content). SAJ untouched.
- **Whole-or-none.** No store write without its CJ disposition and no CJ entry
  without its store-side disposition; a torn or partial state resolves toward
  **rejection** and is never observable as partial success. Recovery is
  **idempotent re-invocation of the whole call**, never partial resurrection;
  no automatic rollback is contracted. Orphan tokens are never countable
  (count-once checksum / chain mismatch).
- **Concurrent same-scope appends:** deterministic resolution or whole reject,
  and the conflict outcome leaves a CJ trace decidable post-hoc. Locking and
  file layout stay implementation.
- **Chain verification:** verify-before-append and before serving a picture.
  A broken chain fails **closed at scope level** — new appends and
  picture-reads rejected with a namespaced code, no silent truncate-and-
  continue, no restart; recovery at an anchor boundary. Cross-rotation
  verification uses the anchor pins. Full-history rewrite resistance against a
  principal holding write access is a **declared residual** (continuity from
  the last verified anchor is what the chain certifies). Verification schedule
  and trigger are configuration.
- **Crash / purge-during-write:** a call completes only against surviving
  substrate and inherits the surviving class; otherwise it rejects whole with
  its refusal journaled; the purge occurrence is SAJ-canon. No shadow content
  post-purge.
- **Bundle upgrade:** the format-version check runs **before** scope
  validation and any chain read. Mismatch → refuse-writes with the
  observed-vs-required pair, zero Student-visible differentiation; never
  delete, reinterpret or append across formats; legacy segments stay readable
  until their anchor boundary. Every bundle **must verify the immediately
  preceding format up to its anchor boundary**; deeper history is honest loss;
  ladder depth is configuration.
- **Contract-observable set:** (1) wrong/mixed-scope reject with zero writes;
  (2) whole-or-none with decidable torn-state resolution; (3) verify-before-
  append, fail-closed; (4) every refusal journaled once on its owner's
  surface. Locking, layout, schedules and rotation mechanics stay
  implementation/configuration.

### 5. Lifecycle envelope (SUBJ-005)

- **Persistent per-scope CJ chain**, append-only, hash-chained. The
  ephemeral-per-call-with-anchor alternative is rejected: it moves the trust
  anchor into external bookkeeping (a second authority over what the chain
  claims) and forces crash reconciliation across two artifacts.
- **Anchor:** per-scope horizon tied to the course lifecycle; a chain's
  content lifetime never exceeds its anchor's lifetime; unbounded growth is
  prohibited in principle.
- **Rotation:** only via a recorded CJ anchor entry carrying the previous
  segment's head as a continuity pin. Rotation changes locality, never trust;
  cross-rotation verification is continuous.
- **Growth:** contract-normative finite bound; window sizes, rotation
  intervals, verification frequency and archive lengths are **configuration**
  (named, never valued). The tooling holds no independent eviction authority.
- **Purge:** CJ survives under inherited classes (documented honest loss); the
  purge event is SAJ-canon; a purge-during-write call rejects whole.
- **Refusal journaling:** every refused invocation produces exactly one CJ
  refused-invocation entry with the minimal field set (scope class or
  `unresolved`, namespaced code, observed-vs-required version pair where
  applicable, timestamp). No identity, no content.
- **Uniformity (HCD condition):** scope-bound lifecycle observables —
  chain-verification failures, rotation-anchor writes, purge entries,
  purge-during-write recoveries, concurrent-conflict outcomes and scope-bound
  refusals — produce **zero Student-visible differentiation** from ordinary
  continuation (turn structure, acknowledgment patterns, tone), as a
  promise-bound clause with the stated honesty limit that structural checks
  cover structure only. Scope-less refusals need fail-closed posture and
  refusal journaling, not a uniformity clause: no Student session exists to
  differentiate against.
- **Ownership split:** anchor, rotation-trigger existence, verification
  obligation and purge survival are **contract**; the corresponding
  magnitudes/schedules are **configuration**.

### 6. Landing shape, annex disposition, step-context handoff (SUBJ-006)

- **Landing:** the journal model lands in `technician-contract` chapter 6
  (runtime-gate enforcement and journal lifecycle): substrate table +
  non-overlap + double-enumeration, input depth + summary field sufficiency,
  namespacing registration, scope/atomicity/chain, lifecycle. Chapter 7 (audit
  split) carries the summary derivation incl. `audit-fidelity`; chapter 4
  (invocation contract) carries version-check ordering and failure posture;
  chapter 5 (no-own-authority) carries the no-eviction line. Annexes are
  cited by pointer, never restated; magnitudes are named, never valued.
- **Annex change:** none (§1). The narrow operator-approved reserve stays
  unused unless the landing session finds that an annex sentence reads as if
  CJ were SAJ; in that case at most one clarifying scoping sentence per
  `read-path` §7 / `write-gates` §8, nothing substantive.
- **Step-context handoff:** input depth fixes the discard-trace shape —
  per-dropped-element `{dropped-id, applying-rule-id}`, identifiers only, no
  raw content, magnitudes deferred. The remaining `sess-technician-step-context`
  scope is **shape-only** and **absorbed into the landing**; no separate
  consilium runs. **No spec text lands here**; this document is the landing's
  binding input.

## Subjects with outcomes

| Subject | Status | Note |
|---|---|---|
| SUBJ-001 substrate map | Agreed | three clauses + naming + double-enumeration; annex untouched |
| SUBJ-002 input depth | Agreed | three-way field rule; HCD five-source summary + derived `audit-fidelity` |
| SUBJ-003 namespacing | Agreed | four registered namespaces; owners unchanged; no literal codes |
| SUBJ-004 scope/atomicity | Agreed | four contract-observable bindings; bundle-upgrade clause |
| SUBJ-005 lifecycle | Agreed | persistent per-scope chain; rotation anchor; magnitudes configuration |
| SUBJ-006 landing/handoff | Agreed | chapter placement; no annex change; step-context absorbed |

## Conflicts and disagreements

Five conflicts arose in the discussion round and all are resolved in
Decision §1/§4: umbrella vs three clauses; wrong/mixed-scope surface;
startup-refusal surface; backward-read after bundle upgrade; torn-state
resolution. [Full conflict texts in Appendix B.]

Task findings and the downgrade log: [Appendix A].

## Reservations

- **HCD:** conditional on the five-source summary clause, the derived
  `audit-fidelity` enum (no stamped field), per-item drop attribution and
  lifecycle-wide uniformity — all bound in §2/§5; closes at landing verbatim.
- **R&S:** conditional on the never-stored rule (§2) and fail-closed chain
  posture (§4); full-history rewrite resistance stays a declared residual.
- **Operations:** conditional on the one-generation backward-read obligation
  (§4) and on every lifecycle magnitude staying configuration (§5).
- **Architect:** no structural objection; annex reserve unused by default.

## Open questions

- None blocking. Declared residuals: post-upgrade verification beyond the
  anchor boundary (honest loss), dropped rationales beyond rule identity,
  full-history rewrite resistance, lifecycle magnitudes (configuration).

## Action items

- [ ] WIP: mark item 2 done with this consensus; mark item 3 absorbed into the
  landing; update item 4's brief to carry the discard-trace shape clause. —
  `scope: task`
- [ ] `sess-technician-spec` landing: adopt §1–§5 as binding; no annex change
  by default; apply the one-sentence reserve only if the annex ambiguity
  persists. — `scope: task`
- [ ] Post-landing sync (WIP item 5) and BLG-sess-tec-2 (WIP item 6) stay
  unchanged. — `scope: task`

## Project-Wide Findings

— None raised this session (no project-wide marks at capture).

## Backlog line

- BLG-sess-tec-1 · resolved · BLG-sess-tec-2 · open (closure: post-landing
  minor extension of `assistant-contract` §7; not a prerequisite).

## Appendix A: task findings and downgrade log

**Task findings.**

- Convergent (all four roles): the three-surface composition is real and must
  be named explicitly; no umbrella.
- Convergent (R&S + HCD + Operations): journal survival after purge must be
  explicit, value-free and honestly bounded; the summary must not imply live
  auditability.
- Convergent (Architect + R&S + Operations): bundle-upgrade and chain failure
  need named failure postures, not implicit ones.
- Isolated (HCD): the summary's fields are a contract concern (what CJ must
  make available), not an implementation rendering detail.

**Downgraded critical findings.**

- **R&S hash-depth CRITICAL** — self-downgraded to a must-change field-set
  rule after the Architect and HCD showed identifier-only hashes compose with
  per-item drop attribution; the rule survives as §2's never-stored half. No
  invalid-justification downgrade applied.
- **Architect umbrella CRITICAL** — not downgraded; adopted as the decision.
- **Operations bundle-upgrade CRITICAL** — not downgraded; resolved by the §4
  clause.

## Appendix B: conflicts and disagreements (full text)

1. **Umbrella vs three clauses** — Architect CRITICAL for three independently
   bound substrate clauses; adopted unanimously after the purge-asymmetry
   argument (CJ's honest loss vs SAJ's inherited-class survival).
2. **Wrong/mixed-scope surface** — Architect first CJ, then SAJ, then CJ;
   Security SAJ → CJ; Operations split gate-rejects (SAJ) from scope failures
   (CJ). Final: CJ refused-invocation class; gate-chain rejects stay SAJ.
3. **Startup version refusal surface** — Architect/Security CJ; Operations SAJ
   → CJ. Final: CJ refused-invocation class.
4. **Backward-read after bundle upgrade** — Operations: contract obligation;
   Architect/Security: honest-loss residual. Final compromise: obligation for
   the immediately preceding format up to its anchor boundary; deeper history
   honest loss.
5. **Torn-state resolution** — R&S "resolves toward rejection"; Operations
   "store-side orphan detection". Merged: store-side orphans are never
   countable, the call is rejected whole, recovery is idempotent
   re-invocation.
