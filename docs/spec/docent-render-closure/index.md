# Docent Render→Student Closure
id: docent-render-closure
Version: 0.1.0
Status: active
Abstraction: format
changelog-path: CHANGELOGS/docent-render-closure.changes.md

Normative carrier for the Docent render→Student segment invariants, decided by consensus `sess-docent-chain-closure` (2026-12-08, Resolved). The norm binds here; that consensus document is decision provenance, not authority. Body copied verbatim from its Decision section, §1–§10 numbering preserved for citation stability; in-text mentions of "this consensus document" or "DS-3" refer to that provenance record and to `docent-contract`. Cited by pointer from `docent-contract` §6 and `assistant-contract` §6; never restated.

Criterion/invariant-level closure of the **Docent render→Student segment (D-1)** — the below-submission defense segment that `assistant-contract` §1/§6 deferred to the Docent contract. D-1 is an **output-forming surface wrapper** over the landed explanation procedure (`docent-explain` §2–§7), plus **one operator-authorized stage-set** (`build → tone-unification → final-check → emit`). Each invariant group names its **condition**, **action**, **rationale**, and **auditable vs promise-bound** classification (`docent-explain` §7 split). No prompt text, no execution scripts, no magnitudes, no per-render enumeration. The standalone residual/opacity chapter follows the `material-authoring-modes` §2.6 shape. DS-3 cites this document as a binding given.

### 1. Segment scope and valid-content boundary (SUBJ-001; Architect core)

- **Begin:** the Professor content-approval gate passes an approved structured payload to the Docent. **End:** the explanation is emitted to the Student.
- **Composition, not a second pipeline:** `docent-explain` §2–§7 (version_token validation, familiarity pre-check, substitution rules, brief-review, consolidation framing, audit split) stay **binding givens**; D-1 does not redefine the procedure. Its scope is the **output-forming surface** layered on top of that procedure (Architect critical, disposition §2).
- **Valid-content boundary:** only content that passed **both** authoring gates (`material-authoring-contract` §2/§4 write enforcement + the Professor content-approval gate) and the mastery-picture / read-consistency checks (`learning-process` §4, `technician-read-path` §3) may enter the segment. The Professor gate is the **sole barrier** and is an **opaque pass-through** (inherited, not re-opened).
- **No write capability below submission:** the segment transmits content between Professor and Student; it does not write. Therefore provenance cannot be *injected* below submission; the surviving vector is latent adversarial framing **approved by the Professor**, which is the `material-authoring-modes` §2.6 residual (R&S, §9).

### 2. Ordered render pipeline and per-stage classification (SUBJ-002/005/006; D1 + HCD/LS/R&S convergence)

The authorized stage-set, ordered (supersedes CA-3 D1's single generic "final-check" wording by inserting HCD's tone-unification stage *before* it, so the final-check stays structural-only per LS):

1. **build** — substitution-driven composition of the approved payload under `learning-process` §1 (plain substitutions recorded, hazardous terms never substituted, deferred disclosure owed). **Promise-bound** (prompt composition).
2. **tone-unification** — single-register normalization of *all* constituent text (Professor-authored atoms, substituted explanations, auto-generated bridge content) before the integrity check. **Promise-bound**: no structural observable exists post-reexpression; source-keyed lexical selection is prohibited (§7). Pre-pilot audit may inspect **source-attribution metadata completeness** only as a proxy — never a tone test.
3. **final-check (assembly-integrity)** — **structural observables only**; the closed four-check subset of §6. Semantic quality, drift magnitude, pedagogical coherence and partial-inconsistency judgement are **promise- bound** (see §3, §6). Duration/retry bounded in DS-3.
4. **emit** — procedural handoff. If the final-check fails, **no partial output is emitted**; the path is an ordinary step abort (§8), not a retry-within- build (LS OQ-LS-1 resolved: retry mechanics are DS-3 execution detail).

Rationale: reconciles HCD's single-register requirement with LS's structural-only constraint and R&S's closed auditable subset, without a new component (boundary litmus, §10).

### 3. Re-expression prevention (SUBJ-002; CA-3 D1, R&S high)

- **Reuse, not re-claim:** group 2 anchors to the existing substitution-level promises (`learning-process` §1; `docent-explain` §7) via **xref**. There is **no new auditable claim** at the individual substitution level.
- **Render-level invariant:** *sanitized-in must not become instruction-shaped- out*. The final-check inspects the **aggregation** for post-substitution drift and partial inconsistency after substitution (the operator-authorized addition, CA-3 D1/Q1).
- **Explicit residual (R&S critical, LS critical — retained, not dropped):** there is **zero structural evidence that a re-expression did *not* occur**. Substitution records show a record exists per step; **semantic equivalence to the Professor input is not auditable from tokens alone**. Prompt-composition drift across aggregated substitutions is **promise-bound** — a behavioral contract (prompt text), not a structural predicate. Anchoring rule for DS-3: "every Professor-approved atom reaching render produces a substitution record; the final-check verifies zero instruction-shaped constructs emerge from the aggregation" — recorded as promised, not a fabricated predicate.
- **Declined:** inline-injection detection machinery (`material-authoring-modes` §2.6, boundary litmus).

### 4. `version_token` applicability map (SUBJ-003; CA-3 D4)

Two row classes; `version_token` = {input-hash, last step_id}, validated at act (`technician-read-path` §3):

| Render→Student sub-context | Class | Failure policy |
|---|---|---|
| live render | `act-validates` | single silent fresh re-read → second failure = ordinary step abort |
| brief review | `act-validates` | same |
| re-explanation | `act-validates` | same |
| cached derived view | `act-validates` | cache never authoritative; re-derive/reject regardless of cache → same |
| staged replay of an already-formed render | `acquisition-inherits` | trust-on-acquisition; **replay inherits token validity at assembly time, not replay time**; declared residual |

- **Per-vector residual (R&S, adopted by all; no new storage):** (i) **cross-Student cached render leakage** (render served to a different Student), (ii) **intra-Student stale replay** (mastery state mutated between staging and replay → LS's pedagogical impact: **mismatched difficulty calibration** for the Student), (iii) **cache-coherence race** (staging→replay interleave). The existing at-act validation does **not retroactively close** the staging→replay window; that window is declared, never gated.
- **Scope:** cross-Student leakage is **within D-1 scope** (it concerns what reaches the Student through the render→Student channel — Architect counter to R&S's "adjacent handoff" framing, adopted); remediation mechanism is the existing `technician-read-path` freshness path — no new token-provenance storage (boundary litmus).

### 5. Student-visible surface constraints (SUBJ-004; CA-3 D5, HCD)

- **Opacity:** no disclosure of the Professor content-approval gate, the sole barrier, or hidden layers; the Docent speaks in **one voice**.
- **No provenance tell:** no source-keyed lexical selection, no register switch keyed to mediated vs auto-generated origin. This is a **precondition** for the D5 opacity claim (§9): the residual is honest *only if* the tone-unification invariant (§2, §7) holds.
- **D5 pass-through residual (mandatory, per readiness §3/§6):** origin of content is **not disclosed** to the Student; trust calibration is **absent**; declared, never gated. The residual-framing lexicon (3–5 approved phrases) is **authored AND bound in DS-3** (readiness §6, OQ-A resolved); D-1 points to it by stable pointer and stands on its own without the phrase set.

### 6. Render integrity — no half-formed explanation reaches the Student (SUBJ-005; CA-3 D1/D2)

- **Coverage:** both a **pre-render stall** (familiarity / brief-review gate, `docent-explain` §3) **and in-flight drift** (mid-generation instruction-shaped output or aggregation collapse) are in scope; both are caught by the **same** final-check stage (§2) and route to the same abort path (§8).
- **Closed auditable subset — exactly four executable checks** (R&S, consolidated from its Phase-2 and Discussion-round enumerations, adopted by all):
  1. **`version_token` validated at act** — pass/fail from token-match records (SUBJ-003).
  2. **Post-substitution structural completeness** — every atom referenced in the build appears in the emitted output; a substitution record exists per step; **no zero-length payload** (merges R&S's "structural completeness" and "zero-length rejection" formulations; `learning-process` §4 store).
  3. **Count-once checksum match per step** — structural truncation detection from the evidence-token audit journal (`technician-read-path` §7).
  4. **Purpose-flagged `brief_review` carries zero evidence** — mechanically verifiable, excluded from every counter (`docent-explain` §3; DS-1 §5).
- **Promise-bound:** mid-stream quality degradation (explanation starts strong then collapses), drift magnitude, partial-inconsistency judgement, over- correction avoidance. **No new stored state** — the step's evidence tokens and journal already exist.

### 7. Tone-consistency boundaries across sources (SUBJ-006; CA-3 D2 hybrid; HCD critical)

- **Invariant:** no register switching across professor-mediated vs auto- generated sources; all sources are re-expressed under a **single unified register** before the assembly-integrity check (§2 stage 2).
- **Classification:** **promise-bound** — there is no concrete observable for register detection short of inline-injection machinery (declined). The **structural** half of the constraint is the **prohibition on source-keyed lexical selection** (HCD OQ-2); the **quality** half is promise-bound.
- **Pre-pilot audit:** source-attribution **metadata completeness** only, as a proxy — never a tone test. If attribution metadata is not already carried by the submission payload, the proxy is dropped and unification stays fully promise-bound (OQ-DS2-3).
- **Residual:** the register channel remains open; a Student may perceive differently-worded content as coming from different actors — the trust cost recorded in readiness R-2, declared, never gated.

### 8. Abort/recovery phrasing (SUBJ-005/007; CA-3 D3)

- **(a) prerequisite-shortfall** → **brief-review** (non-punitive consolidation cadence), as landed (`docent-explain` §3); **not** an abort.
- **(b) render blockage** ("cannot be built") and **(c) in-flight drift** (caught by the final-check) → **ordinary step abort**, inside the learning- mode envelope (no mid-mode switching); resumption follows DS-1 step-type selection (§1–§6).
- **One neutral-phrasing class** (HCD, LS, Architect): a shared phrase-family drawn from `docent-explain` §3's audit-secrecy discipline, instantiated per cadence context. No enum values, no diagnostic labels, no "why"/"gap detected"/anomaly semantics. Brief-review vs ordinary abort is a **cadence difference** (consolidation pause vs internal delay), **not** a fault-class the Student can perceive. `docent-explain` §3 audit-secrecy is **extended** to the abort path.
- **Constraints:** not disguised as repetition; **no new Student-facing error-state**; the Student perceives a **single interruption type**.
- Retry mechanics (including any retry bound) are **DS-3 execution detail**.

### 9. `assistant-contract` xref and opacity fallback shape (SUBJ-007; CA-3 D5)

- **Landing obligation (recorded, not executed here):** `assistant-contract` §6 minor bump (0.1.0 → 0.1.1) whose xref names **this consensus document** (canonical session id `sess-docent-chain-closure`) as the **authoritative carrier** of the render→Student invariants **at this revision**. The xref states explicitly that **DS-3 lands them as binding prompt-contract text by pointer** — no re-litigation, **no mandatory second bump**. This closes the injection chain at revision time without a doubly-distant forward reference. (Actual spec edit is routed through the Documentation Worker with operator approval — see Action items.)
- **Opacity fallback chapter (mandatory):** analogous to `material-authoring-modes` §2.6 — enumerated permissible outputs plus a per-vector **no-mitigation rationale**, and a statement of **why the existing at-act validation does not retroactively close the staging→replay window** (§4).
- **Conditionality (HCD):** the residual chapter must state that opacity holds **under the tone-unification invariant** (§2/§7); absent it, stylistic register divergence would undermine the claim. The residual names its own precondition.

### 10. Boundary litmus, DS-3 consumption, auditability split (SUBJ-008; Architect/R&S)

- **No new component:** no new stored state, queue, API, storage, alerting, or renderer contract; no runtime gate (`examiner-contract` §8 precedent). The boundary litmus is satisfied — leftover needs land as declared residuals.
- **DS-3 consumption:** DS-3 binds these invariants as prompt-contract text and may elaborate HOW-execution detail up to the granularity boundary, but must not introduce calibration magnitudes, retry bounds, or the lexicon text here.
- **Auditability split (final):**
  - *Auditable* — the four checks of §6, plus substitution-record existence and token-validation events in the audit journal.
  - *Promise-bound* — tone-unification quality, drift detection quality, partial-inconsistency judgement, corrective/non-punitive framing, single- interruption perception, source-keyed-lexical-selection prohibition (behavioral).
  - *Declared residuals* — re-expression non-occurrence (§3), staging→replay window with three vectors (§4), register channel (§7), D5 opacity/trust calibration (§5).
- **Pre-pilot audit = exactly four executable checks plus declared residuals.** No fabricated seven pass/fail predicates (CA-3 D2).
