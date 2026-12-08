# Consensus Document — Docent Spec Readiness

- **Session:** sess-docent-spec-readiness
- **Date:** 2026-12-08
- **Engine:** v2.0.0 (fallback), Moderate classification, 1 discussion round
- **Roster:** Architect · Reliability & Security Specialist · Human-Centric
  Designer · Learning Scientist (Extended, operator-pre-approved)
- **Verdict:** Resolved (all roles agree, stance support; R&S support with
  recorded conditions, satisfied in Decision §4/§5)
- **Brief:** v2 (CA-3: 5 operator answers D1–D5 merged)

## Decision

### 1. Readiness verdict (SUBJ-001, SUBJ-006)

The Docent spec (skill / prompt-contract spec of the Docent, examiner/
assistant precedent shape) opens after **exactly two prerequisite sessions**:

1. **Control-skill pedagogy session** (CA-3 D1, binding): operator-guided
   session fixing the control skill's pedagogical content — step-type
   selection priorities ("failure → practice before re-explanation"),
   material-selection principles under the mastery picture (what counts as
   a valid dependency path / building block), and the guided-practice
   switch rationale (N-failure threshold per `technician-retention-dynamics`
   §7). Granularity (LS, HCD): **criterion-level bindings only** — the
   session fixes WHEN/why step types switch, not HOW execution proceeds;
   principles, not enumeration of every step type (pilot adaptation stays
   open). The Docent spec cites the output as given.
2. **D-1 chain-closure session** (CA-3 D3, binding): closes the Docent
   render → Student defense-invariant segment (see §3 deliverable list)
   and carries the `assistant-contract` threat-model xref update (minor
   bump). WIP "Docent spec track" D-1 re-shaped from reminder to
   prerequisite task.

Everything else the audit examined is **absorbed-in-spec** (mandatory
chapters of the Docent spec, no further prerequisite sessions).

### 2. Composition vs white space (SUBJ-001, Architect)

Composition over landed specs: mode envelope + registry (`learning-process`
§3), explanation skill (`docent-explain` §2–§7), material-selection criteria
(§2), `version_token`/count-once (§4, `technician-read-path`), write gates
(`technician-write-gates`). Genuine white spaces the spec (or its
prerequisites) must fill: control-skill step-type selection (prereq 1),
formative-check authoring invariants (in-spec), below-submission defense
invariants (prereq 2).

### 3. D-1 prerequisite session — mandatory deliverables (SUBJ-003, R&S C-1)

The session must produce a consensus document carrying **seven invariant
groups**:
1. valid-content boundary — what may enter the render segment;
2. re-expression prevention — the Docent prompt contract must not
   re-render sanitized content into instruction-shaped output;
3. `version_token` applicability map — which render→Student sub-contexts
   enforce it (closes R&S M-1; cached/staged-replay failure mode);
4. Student-visible surface constraints;
5. render-integrity check (no half-formed explanations reach the Student);
6. tone-consistency boundaries (no register switching across sources);
7. abort/recovery phrasing for a render that cannot proceed (§3 modes
   precedent).
Plus: the `assistant-contract` threat-model xref update (minor bump) naming
the continuation boundary, and the D5 pass-through residual declaration
(origin of content not disclosed to the Student; trust calibration absent)
— **mandatory**, per operator CA-3 D5. Acceptance fallback (R&S OQ-2
resolved in-round): where LLM-rendering opacity prevents a clean invariant,
the session produces a residual-risk chapter analogous to
`material-authoring-modes` §2.6 (enumerated permissible outputs, per-vector
no-mitigation rationale).

### 4. Formative-check absorption — BLG-sess-ret-1 (SUBJ-002, CA-3 D2)

Absorbed into the Docent spec as a mandatory chapter; backlog entry closes
at the spec's landing. Obligations (all roles, R&S C-2→H-2' after LS
refinement):
- **Atom-anchored answer keys** (LS, adopted by R&S): every formative
  item's correct answer is verifiable by cross-reference against knowledge-
  model atom identities — never free-text derived from model inference;
- **Verifier-schema declaration in the spec** (R&S, LS OQ-2 resolved):
  schema type stays in the Technician-side record model
  (`learning-process` §4 / `technician-write-gates`); the Docent spec binds
  how it is applied and must declare the format, not assume it;
- **Quality-diversity bound** (R&S H-2, LS structural form): successive
  items exercising a sense must traverse distinct atom-dependency paths —
  auditable from substitution records; closes trivial-item cycling past the
  re-offer counter;
- **Magnitude-free success condition** (Architect): count-once +
  generation-source bound + diversity floor; no dependence on OQ-6/OQ-11
  deferred magnitudes;
- **Bank provenance rejected for formative space** (LS OQ-1 compromise):
  `exam` §3 blind-authoring stays summative-only; formative self-authorship
  remains legitimate, protected by the clauses above; importing Professor
  approval per formative item would collapse the Teacher↔Professor
  distinction;
- **Pre-pilot audit item**: formative evidence tokens correlate with
  retained knowledge structure, reproducible from evidence alone.
- **Guided-practice switch as hard behavioral invariant** (LS): after N
  consecutive retrieval failures the step type changes — mandatory, not
  advisory; N stays calibration-owned.

### 5. Repetition-selection leakage — BLG-sess-doc-1 (SUBJ-002, CA-3 D4)

Absorbed: in-spec delivery-behavior invariants (interleaving dispersion,
neutral sense naming, no distinguishable queue signals, no tone shift keyed
to decay beyond the consolidation frame — promise-bound). Residual declared
honestly: structural channel not closed, never gating. Mandatory pre-pilot
audit item (R&S H-1, adopted): queue-selection entropy monitoring, passive
detection, informational. Entry closes at the spec's landing as partial
mitigation + declared residual.

### 6. Sole-barrier opacity and residual-framing lexicon (SUBJ-003/005, CA-3 D5)

Operator ruling binding: the Professor content-approval gate stays opaque
to the Student; the gate is a pass-through in the render segment; the
residual is explicitly declared (prereq 2, §3 above). HCD critical adopted
with compromise: a **residual-framing lexicon** — 3–5 approved phrases
(≤ ~20 words each, assistant-label convention) the Docent may use when a
Student presses on content provenance, without naming the barrier or
implying hidden layers. Placement resolved by operator at approval
(2026-12-08): the lexicon is authored AND bound in the Docent spec — a
Docent communication-behavior chapter, parallel to `docent-explain` §5;
the D-1 session's residual declaration stands on its own without the
phrase set.

### 7. Enforceability shape (SUBJ-004)

Examiner/assistant precedent transfers: prompt contract + pre-pilot audit
package, no runtime gates. The spec carries the dual-layer split explicitly
(`docent-explain` §7 precedent): mechanically auditable claims (version_
token validated, substitution records, count-once checksums, purpose-
flagged reviews carry zero tokens) vs behavioral promises (framing, tone,
non-punitive delivery), marked distinctly. Audit-output design inherits
`assistant-contract` §7 progressive disclosure (category counters default,
sub-items behind drilldown toggle).

### 8. OQ constraints (SUBJ-005)

OQ-8 partial answer (Professor mode policy) suffices to reference an
authority envelope without full closure. OQ-6/OQ-11 magnitudes stay
deferred; the spec binds behavior to thresholds without fixing values. No
project-concept §6 OQ blocks the Docent spec.

## Subjects with outcomes
- SUBJ-001 agreed · SUBJ-002 agreed · SUBJ-003 agreed · SUBJ-004 agreed ·
  SUBJ-005 agreed · SUBJ-006 agreed

## Reservations
- R-1 (R&S, recorded conditions satisfied): support conditional on this doc
  recording (i) the seven D-1 deliverables (§3), (ii) KM-grounded formative
  obligation + verifier-schema declaration (§4), (iii) entropy-monitoring
  audit item (§5). All recorded.
- R-2 (HCD): the lexicon is "maximal permitted under D5", not "adequate";
  opacity itself carries a trust cost — carried as declared residual.

## Open questions
- OQ-A (operator ruling requested): residual-framing lexicon placement —
  HCD: authored AND bound in the Docent spec (communication layer, Docent
  behavior); R&S: authored in the D-1 consensus output, Docent spec binds
  by pointer. Draft landed: authored in D-1 session, binding in-spec
  chapter references it.
- OQ-B (carried to prereq 1): final granularity of the pedagogy session
  confirmed at its own opening (criterion-level default per §1).
- OQ-C (carried to prereq 2): whether the version_token applicability map
  adds any new read-path enforcement or documents existing coverage only.

## Action items
- [ ] WIP: re-shape "Docent spec track" D-1 into prerequisite task; add
      prerequisite task "control-skill pedagogy session"; open the Docent
      spec task behind both. — implementation file, `scope: task`
- [ ] Prereq session 1 brief (control-skill pedagogy decisions;
      criterion-level granularity per Decision §1). — `scope: task`
- [ ] Prereq session 2 brief (D-1 chain closure; seven deliverables of
      Decision §3 + xref minor bump). — `scope: task`
- [ ] Future Docent spec brief: absorb Decisions §2/§4/§§5/§6/§7 as binding
      working frame; close BLG-sess-ret-1 and BLG-sess-doc-1 at landing. —
      `scope: task`
- [ ] BLG-sess-doc-1 and BLG-sess-ret-1 stay open in the backlog until the
      Docent spec lands (absorption closure point recorded in notes). —
      via extraction tool at landing

## Project-Wide Findings
- None raised this session (no new BLG marks at capture).

## Backlog line
- BLG-sess-ret-1 · open (closure point: Docent spec landing) ·
  BLG-sess-doc-1 · open (closure point: Docent spec landing) ·
  BLG-sess-tec-2 · open (adjacent, unchanged).

## Downgraded criticals (transparency)
- R&S C-2 downgraded critical → high (H-2') in Discussion Round 1 after
  LS atom-anchored-answer-key refinement — a substantive convergence, not
  a justification failure; no invalid-justification downgrade applied.
