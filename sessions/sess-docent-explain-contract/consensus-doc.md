# Consensus Document — sess-docent-explain-contract

## Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **mode:** operational
- **engine:** v2.0.0 (fallback)
- **arbiter:** n/a (conceptual design session, no gate)
- **session:** sess-docent-explain-contract
- **verdict:** Resolved (all four roles: support / agree, 1 discussion round)
- **roster:** Architect, Reliability & Security Specialist, Human-Centric
  Designer (Core); Learning Scientist (Extended, analyzer-recommended,
  operator confirmed)
- **date:** 2026-12-04

## Decisions and Rationale

### D-1 (SUBJ-002) — Prerequisite review: internal purpose-flagged sub-step
The decayed-prerequisite brief review is declared as an **internal sub-step
of the enclosing step** with a purpose classification (`purpose: brief_review`)
tied to the enclosing step's `step_id` space. Enforcement is mechanical, not
promised:
- the **Technician rejects every evidence token** originating from a
  purpose-flagged review announcement (refresh/increments excluded by gate,
  not by Docent good faith) (Reliability mechanical-gate requirement;
  Architect's non-step sub-phase conceded as under-audited — it leaves no
  forensic trace that a review occurred);
- the classification is **never announced or surfaced to the Student** —
  the Student experiences one continuous unified interaction (HCD: a visible
  separate step-type would telegraph failure-detection regardless of the
  evidence-free rule);
- Learning Scientist's merge-into-parent-tokens was rejected as sole
  mechanism (it sacrifices the mechanical guarantee); token-level exclusion
  via the purpose flag achieves the same zero-evidence outcome and preserves
  auditability (Reliability, accepted by LS in round 2);
- the review may never stand as the sole interactive content that closes a
  step (LS round 1, uncontested).

### D-2 (SUBJ-002) — Spacing principle for the inserted review
The inserted review and the primary explanation are not delivered back-to-back
as a single exposure: a principle-level interleaving/retrieval interval
separates them, **measured in step-count** as proxy (wall-clock impractical
for unbounded sessions; study-time would require idle instrumentation, out of
scope — LS; compatible with HCD's "must not feel like separable turns").
Magnitude deferred to OQ-6.

### D-3 (SUBJ-003) — Farming bound: three-layer defense-in-depth
The `sess-retention-level` D-5.2 bound ("≥1 unfamiliar sense or new aspect")
is necessary but insufficient (all roles; Reliability reservation formally
re-evaluated and closed here). The executable check is a **conjunction, all
layers derivable from existing stored records** (substitution records,
activation traces) — no new stored category:
1. **Alias-resolved activation-trace novelty** — the claimed unfamiliar sense
   must not have been activated under any alias in the current revision
   context (LS; Architect: structurally equivalent to his substitution term-set
   delta metric — adopted framing; closes the identity hole).
2. **Structural delta** — the substitution term-set must differ structurally
   from prior explanations of the same sense, not merely flip
   familiar↔unfamiliar (Architect; closes the content hole of syntactic
   rearrangement).
3. **Diminishing-refresh cap as conceptual contract invariant** — refresh is
   a strictly diminishing function of cumulative refreshes per sense across
   all steps; magnitudes stay OQ-6, the *shape* is normative (Reliability;
   closes the base-sense perpetual-motion attractor directionally).
Plus the already-decided **re-offer counter ceiling** (storage-v2 D-4) as the
mechanical diversity complement to pedagogical judgment (HCD).
Residual honesty clause: genuinely subtle but substantive re-expressions
remain promise-bound — no mechanical catch exists short of full semantic
comparison; the limit must be *documented in the contract*, not hidden by
deferment (Reliability).

### D-4 (SUBJ-001) — Consolidation-frame phrasing contract
Binding on **semantic direction**, free on **stylistic expression**: the
consolidation frame (strengthening, never loss), thematic presentation of
weak clusters, and neutral sense naming are binding obligations; approved
phrasings are **illustrative examples, not mandatory scripts** (HCD +
Architect convergence — prevents catchphrase ossification and perceived
insincerity). One-line valence rule: `feedback_delivered` drives internal
tone valence only, never Student-visible vocabulary. These obligations are
explicitly marked **self-enforced, not mechanically auditable**.

### D-5 (SUBJ-004) — Error-annotation rules
- Observational categories are **mutually exclusive** with computable kinds:
  the Docent annotates an observational kind only when no computable category
  fits; otherwise the annotation stays null and the Technician-derived kind
  stands alone (LS; prevents redundancy-noise, protects the mastery picture's
  statistical value — Architect's prolonged-null finding).
- Mechanism: a `computable_exhausted` check (structure examined, nothing
  fits) gates observational use; where the check is false, observational
  annotation is prohibited. **Storage/ownership of the check is deferred to
  the Technician contract** (must not silently become a new stored category;
  HCD flagged schema ownership belongs on the storage side).
- Null-category failure responses follow a conversational guideline:
  acknowledge effort without diagnostic labeling (HCD).
- No-surface rule reaffirmed: enum values and `feedback_delivered` never in
  Student-facing language (storage-v2 D-6/D-7).

### D-6 (SUBJ-005) — Contract honesty: auditable/promise split + audit secrecy
The contract document must **explicitly enumerate which obligations are
mechanically auditable from stored records vs behavioral promises**
(Reliability: without the split, reviewers over-trust the record — only a
minority survive record-based audit). New mechanically-auditable obligations
created here: (a) review-flagged announcements carry zero evidence tokens;
(b) `version_token` validated before the Docent acts (read-path confirmed
unchanged). **Audit-secrecy clause**: the purpose flag and review
classification are internal-only — they must never appear in any
Student-facing artifact or language (HCD: audit-pipeline leakage would
reintroduce the failure-detection signal D-1 removes). The version_token
failure branch remains carried (BLG-sess-pro-1).

## Task Findings (accepted)
- Convergence 4/4: SUBJ-002 mechanical evidence-free gate + Student-invisible
  classification; SUBJ-003 farming bound insufficient alone, three-layer
  conjunction accepted; consolidation frame binding-by-direction not script.
- Movement within session: Architect conceded non-step sub-phase (no forensic
  trace); LS conceded merge-only and the computable_exhausted mechanism;
  RelSec conceded Student-invisibility of the purpose classification.

## Project-Wide Findings
(cap ≤3, severity-first; operator gate pending)
- [ ] BLG-cand-1 · [medium] · Generic base senses ("function", "variable")
  may exhaust the diminishing-refresh cap before structural-delta engages;
  exception path or cap floor undefined · why: legitimate building-block
  senses starve, misdirecting repetition · approve/dismiss/defer?
- [ ] BLG-cand-2 · [medium] · Farm-detection limits (subtle substantive
  re-expression is promise-bound) required to be documented; no named owner
  or location yet · why: an undocumented mechanical limit invites over-trust
  in audit · approve/dismiss/defer?
- [ ] BLG-cand-3 · [low] · `computable_exhausted` ownership (skill-side check
  vs stored field on the evidence substrate) unsettled · why: silent
  promotion to stored category would breach the storage-v2 inventory
  (learning-process §4) · approve/dismiss/defer?

## Reservations (tied to subjects)
- Reliability (SUBJ-003): farm-detection-limits documentation must actually
  land in the contract text (folded into D-3; carried as BLG-cand-2).
- LS (SUBJ-003): generic-term cap-floor exception open (BLG-cand-1).
- HCD (SUBJ-002): audit-secrecy clause must be verbatim in the contract
  (folded into D-6); purpose-flag schema ownership on the storage side
  (BLG-cand-3).
- Architect (SUBJ-005): version_token failure branch still open — existing
  BLG-sess-pro-1, not re-raised.
- HCD (SUBJ-001): self-enforcement risk on phrasing accepted as bounded by
  illustrative-example framing.

## Open Questions (carried)
- OQ-6 family (Technician contracts): spacing step-count magnitude, cap shape
  parameters, consecutive-substitution farm threshold.
- OQ-11: familiarity threshold (unchanged dependency of the novelty check).
- Perceptible recognition of repeated same-item re-offer stays a
  Docent-skill framing risk (HCD, carried from storage-v2).

## Action Items
- AI-1 `scope: task` — Documentation changeset via Documentation Worker
  (after operator approve): normative Docent explanation contract surface —
  D-1…D-6 — in `learning-process` (subject to the §7.3 line-ceiling
  placement decision, see below); `glossary` §4 — brief review, purpose
  flag (audit-secrecy), consolidation frame if not already present.
  **Operator escalation embedded**: `learning-process` sits exactly at the
  200-line ceiling; placement (compact new section vs annex document) is an
  operator decision, not a session one.
- AI-2 `scope: task` — Technician contracts (extends WIP item 6): review
  purpose-flag token rejection gate, zero-token audit signature for reviews,
  alias-resolved activation-trace query, step-count spacing measure,
  diminishing-refresh invariant implementation, `computable_exhausted`
  check ownership.
- AI-3 `scope: task` — Contract-text authoring note: auditable-vs-promise
  obligation enumeration and farm-detection-limits paragraph (D-6, D-3) are
  mandatory parts of the contract body.

## Downgraded Critical Findings (transparency)
- None. (Round-1 high findings carried valid justification; none self-declared
  critical.)

## Cross-Session Backlog Footer
- BLG-sess-ret-1 · open · BLG-sess-tec-1 · open · BLG-sess-tec-2 · open ·
  BLG-sess-pro-1/2/3 · open (BLG-sess-pro-1 cited in D-6, not re-raised).
