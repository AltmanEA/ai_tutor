# Docent Explanation Contract
id: docent-explain
Version: 0.1.0
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/docent-explain.changes.md

Contract-level specification of the Docent explanation skill
(`docent-explain`, `learning-process` §2): the ordered procedure of an
explanation step, the prerequisite brief-review sub-step, the
explain-farming bound, consolidation-frame phrasing obligations, and the
error-annotation rules. Decided by consensus `sess-docent-explain-contract`
(2026-12-04). The conceptual anchors — retention level, familiarity,
substitution rules, the storage inventory — stay normative in
`learning-process` §1–§4; this document binds skill behavior only
("концепт что vs skill как", `sess-docent-explanation-grounding`).
Magnitudes are deferred (`project-concept` OQ-6, OQ-11).

## 1. Scope

- In scope: the ordered explanation-step procedure, the brief-review
  sub-step and its evidence exclusion, the spacing principle, the
  three-layer farming bound, phrasing obligations, error-annotation rules,
  and the auditable-vs-promise split of these obligations.
- Out of scope: prompt texts and script wording; storage schemas (the
  Technician contracts own the record model, `learning-process` §4); the
  control skill; the exam side (`exam`, `examiner-contract`).

## 2. Explanation-Step Procedure

At an explanation step the Docent acts in this order:

1. Read the mastery picture from the Technician and validate the
   `version_token` before acting (`learning-process` §4); the policy for an
   unresolvable token is carried (`project-concept` OQ-6, BLG-sess-pro-1).
2. Pre-check the familiarity of the senses the segment requires
   (`learning-process` §1); a decayed required sense forces the
   brief-review sub-step of §3 before forward progress.
3. Build the explanation from familiar senses under the substitution rules
   of `learning-process` §1 — plain substitutions recorded, hazardous terms
   never substituted, deferred disclosure owed — selecting the standard or
   open explanation core per the mode envelope (`learning-process` §3).
4. Record the step's evidence tokens and substitution records per
   `learning-process` §4; annotate `error_category` per §6.

## 3. Brief-Review Sub-Step

A decayed prerequisite returns as a mandatory, non-punitive brief review
(`learning-process` §1), executed as an internal sub-step of the enclosing
step:

- The announcement carries a **purpose flag** (`brief_review`) inside the
  enclosing step's `step_id` space; the flag is ephemeral announcement
  classification, not a new stored category (record-model ownership: the
  Technician side).
- **Mechanical evidence exclusion**: the Technician rejects every evidence
  token originating from a purpose-flagged announcement, so the review
  earns no refresh and no increment by gate, not by good faith.
- The review may not stand as the sole interactive content that closes a
  step.
- **Audit secrecy**: the flag and the review classification never surface
  to the Student — no review identity appears in Student-facing output or
  language; the Student experiences one continuous interaction, and a
  decayed prerequisite is presented as strengthening, never as a detected
  gap.
- **Spacing**: review and primary explanation are not delivered
  back-to-back; a principle-level interleaving or retrieval interval,
  measured in step-count, separates them (magnitude OQ-6), without reading
  to the Student as separable punitive turns.

## 4. Explain-Farming Bound

An explanation step earns the refresh increment for its building blocks
only when it advances understanding (`learning-process` §1): a conjunction
of three checks, all derivable from existing substitution records and
activation traces, with no new stored category:

1. **Alias-resolved activation-trace novelty** — the claimed unfamiliar
   sense was not activated under any alias in the current revision context.
2. **Structural delta** — the substitution term-set differs structurally
   from prior explanations of the same sense; a familiar↔unfamiliar flip
   of the same content does not qualify.
3. **Diminishing refresh (contract invariant)** — refresh is a strictly
   diminishing function of cumulative refreshes per sense across all steps;
   the shape is normative, magnitudes are OQ-6.

The re-offer counter ceiling (`learning-process` §4) complements the bound
mechanically: at the cap the Docent must diversify items exercising the
sense. Documented limit: genuinely subtle but substantive re-expressions
remain promise-bound — no mechanical check short of full semantic
comparison catches them; the limit is part of this contract and is not
hidden by deferment.

## 5. Consolidation-Frame Phrasing

Binding on semantic direction, free on stylistic expression:

- Decay-triggered re-presentation, repetition selection, and weak-item
  clusters are framed as consolidation ("strengthening what you know"),
  never as loss or failure; clusters are presented thematically, never
  item-by-item (`learning-process` §3, §4).
- Approved phrasings are illustrative examples, not mandatory scripts.
- `feedback_delivered` drives internal tone valence only, never
  Student-visible vocabulary.
- These obligations are self-enforced and explicitly not mechanically
  auditable (§7).

## 6. Error Annotation

- The Docent annotates `error_category` (`learning-process` §4) only from
  the observational subset of the Professor-owned behavioral enum, and only
  when no computable category fits: a `computable_exhausted` check (the
  structure was examined and yielded nothing) gates observational use —
  where it is false, observational annotation is prohibited and the field
  stays null. Check ownership is the Technician side; it is not a new
  stored category.
- A null-category failure receives conversational acknowledgment of effort
  without diagnostic labeling.
- No-surface rule reaffirmed: enum values and `feedback_delivered` never
  appear in Student-facing language or artifacts.

## 7. Auditable Obligations vs Behavioral Promises

Mechanically auditable from stored records: (a) purpose-flagged review
announcements carry zero evidence tokens; (b) a substitution record exists
per step; (c) the per-step count-once checksum matches the announced step
scope; (d) the `version_token` was validated before the Docent acted.

Behavioral promises (self-enforced, no forensic trace): consolidation-frame
phrasing (§5), thematic presentation, non-punitive review delivery,
null-category acknowledgment, and no indirect enum leakage through tone.
The split stays explicit in this contract so reviewers do not over-trust
the record.
