# Technician Read-Path
id: technician-read-path
Version: 0.1.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/technician-read-path.changes.md

Contract-level specification of the Technician's read boundary
(`learning-process` §4): the mastery picture as a pure function of stored
records, the `version_token` the Docent validates before acting — its
derivation, validation semantics and the unresolvable-token policy
(resolving `project-backlog` BLG-sess-pro-1) — cache invalidation for the
operational views, the read queries `docent-explain` consumes
(alias-resolved activation-trace novelty, step-count spacing,
`computable_exhausted`), and the read-side audit split. Decided by consensus
`sess-technician-read-path` (2026-12-05). The stored inventory and token
schema stay normative in `learning-process` §4; the write boundary stays
normative in `technician-write-gates`; this document binds read behavior only
and introduces no new stored category. Retention-level computation, decay,
purge execution and the retired-`item_id` horizon are owned by the S-C
contract; the behavioral error enum itself is Professor-owned (planned).

## 1. Scope

- In scope: the mastery-picture view contracts and their determinism, the
  `version_token` derivation and validation boundary, the failed-validation
  step policy, cache invalidation semantics, the read queries
  `docent-explain` consumes, the mechanical/observational error-kind boundary,
  and the auditable-vs-promise split of read-side obligations.
- Out of scope: retention dynamics and purge (S-C); the error-enum values and
  their governance (Professor vocabulary session, BLG-sess-pro-2); the
  retired-`item_id` horizon (BLG-sess-pro-3, S-C); storage formats, cache
  technology, token serialization and transport; exam-side specs.

## 2. Mastery picture as a pure function

- The operational views — repetition queue, staleness, weak-item clusters —
  are pure functions of (retention levels, step evidence tokens, knowledge
  model) recomputed per query; nothing view-shaped is stored (§4, no second
  truth). Determinism is the audit anchor: recomputation from the same stored
  records reproduces the same picture, which is what makes grades and progress
  reproducible (`learning-process` §1 invariant).
- A knowledge-model **structural** edit (link-topology change per `refines`,
  `extends`, `requires`) is a view input change and re-derives the picture; a
  name-only edit does not.
- Output neutrality (read-side secrecy affordance): the Technician delivers
  structurally-framed data — weak-item senses as thematic groupings derived
  from knowledge-model topology, stable canonical sense identifiers (invariant
  across alias edits and cache invalidations), and orderings carrying zero
  classification or queue-position semantics. Selection, presentation order
  and consolidation phrasing remain Docent pedagogy (`docent-explain` §5):
  Technician computes, Docent decides.

## 3. `version_token`: derivation, validation, and the failed-validation policy

- Three distinct derivations, never collapsed: the per-sense
  **evidence-version checksum** (`learning-process` §4) guards stored-record
  integrity at the evidence boundary; the **input-hash** over {retention
  levels, evidence tokens, knowledge-model structural state including the
  alias-resolution mapping} governs cache coherence (§4); the
  **`version_token`** is derived as {input-hash, last `step_id`} and is the
  Docent↔Technician read-consistency bridge. The temporal property rides on
  monotonic, never-reused `step_id`s (`technician-write-gates` §4); no
  separate sequence is kept. All three are recomputed derivations, not stored
  categories.
- Validation semantics: the Docent presents the token it read with the
  picture it holds; the Technician re-derives from current stored inputs and
  accepts only on match ("validated before acting", `docent-explain` §2 and §7).
- Failed validation (stale or unresolvable token) is a **layered failure**:
  acting on the stale mastery picture is **forbidden** (integrity abort at the
  consistency layer), and recovery is a **single silent fresh re-read** — the
  picture recomputed from current stored evidence — after which the step
  proceeds on corrected data with zero Student-visible differentiation (§7).
  A second failed validation is an ordinary step abort (`learning-process` §3
  precedent: partial progress earns no evidence, the abort logs; operator
  ruling, 2026-12-05).
- The interleave window (an append committed between the fresh read and the
  act) is a **documented accepted residual** under the two-layer formative
  floor (`sess-progress-storage-v2` D-5): exploitation requires a writer
  acting inside the step's own formative context, there is no cross-substrate
  leak, and no evidence is ever recorded on a rejected picture.

## 4. Cache invalidation

- The cache holds disposable derived views keyed by the input-hash; it is
  never authoritative and never outranks §3: any act on a picture whose token
  fails re-derivation is rejected regardless of cache contents.
- Invalidation events: every evidence append; every knowledge-model
  structural edit (name-only operations are not invalidation events); alias
  mappings are inside the hash inputs, so alias-affecting edits invalidate
  deterministically.
- "Atomic with each append and knowledge-model edit" means: once an append or
  structural edit is committed, no Docent act observes a pre-edit view — a
  contract-level coherence bound, not a transactional-locking promise.

## 5. Alias resolution and historical records

- The stored record sets (substitution records, evidence tokens) are **never
  retro-edited** on alias changes (operator ruling, 2026-12-05): the
  activation-trace novelty check (`docent-explain` §4) and all views resolve
  aliases against the **current** knowledge-model alias graph at query time.
  Historical records keep the identifiers they were written with; the
  historical identifier→sense horizon for retired identities is S-C
  (BLG-sess-pro-3, carried).

## 6. Ephemeral derivations and the error-kind boundary

- `computable_exhausted` (`docent-explain` §6), alias-resolved
  activation-trace novelty, the step-count spacing measure (§3 of
  `docent-explain`) and the fresh re-read are **ephemeral per-query
  derivations leaving no stored artifact** (derived-over-stored, following
  `technician-write-gates` §7).
- Mechanically derivable error kinds are exactly those mapped purely to stored
  structure (token fields, activation traces, journal sequence); any
  derivation that would infer cognitive state is prohibited
  (`learning-process` §1) and the kind falls to the Docent's observational
  annotation gated by `computable_exhausted`. The enum itself and its
  governance stay Professor-owned; this contract fixes only the boundary.

## 7. Read-path audit and uniformity

- `version_token` resolution events — validated, and validation-failed with
  the fresh re-read taken — enumerate into the existing **step audit journal**
  (`learning-process` §3), the sole enumeration surface per the
  `technician-write-gates` audit-journal rule: no parallel log, no new
  category, no new field; events are distinguished by context, not schema. An
  entry binds to the token's referenced `step_id` and inherits that step's
  retention class (precedent: the `technician-write-gates` entries for
  immediately rejected appends). A failed-then-successful recovery records
  **both** entries under
  the step's `step_id` (operator ruling, 2026-12-05); entries carry token
  references only, never picture content (minimization).
- Bounded honesty, consistent with the `technician-write-gates` §5 model: the
  journal certifies **that the consistency check occurred** against stored
  inputs before the step acted; it does not certify the token's origin —
  within the no-hash-chain formative floor, validation assures content
  consistency, not authenticity. Absence of authentication is not hidden by
  the §7d auditable label.
- Read-side uniformity is a **binding promise-bound prohibition** (parallel
  to the `technician-write-gates` output-uniformity rule): every read-path resolution path — silent
  fresh re-read after rejection, the valid-token path, drift-recompute repair —
  produces zero Student-visible differentiation from ordinary continuation
  (turn structure, acknowledgment cadence, tone); violating it breaches this
  contract, not a UX preference. Diagnostic and dev-mode exposure of
  read-path failure signals is an implementation configuration guard, not a
  concept-level obligation.
