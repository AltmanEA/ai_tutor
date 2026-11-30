# Consensus Document — sess-retention-level

## Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **mode:** operational
- **engine:** v2.0.0 (fallback)
- **arbiter:** n/a (conceptual design session, no gate)
- **session:** sess-retention-level
- **verdict:** Resolved (conditionally — reservations recorded)
- **date:** 2026-11-30

## Decisions and Rationale

### D-1 (SUBJ-001) — Tracked element: the SENSE
The retention level is a per-sense, per-student quantity. Carrier is the
**sense**, not the atom and not the concept/term.
- Rationale (unanimous): memory consolidates meanings, not delivery vehicles
  (Learning Scientist); an atom is a delivery package for one sense and the
  same sense can recur in several atoms via `extends` (double-counting risk);
  a concept aggregates several senses and one aggregate number would obscure
  their independent retention.
- Consistent with the existing model: `learning-process` §1 progress is
  already fixed "per sense".

### D-2 (SUBJ-004) — ONE quantity; naming resolved
There is **one stored continuous per-sense quantity**: the existing *progress*
(`glossary` §4, `learning-process` §1). Its value is **formally named
"retention level" (уровень запоминания)** — the requested concept is a
*refinement* of progress, not a new entity (Moderator answer to the
Architect's information-gap escalation; Architect `null → support`).
- **Familiarity** is a *derived binary predicate* on the retention level
  ("a sense is familiar when its retention level exceeds the OQ-11
  threshold"), never an independently stored quantity.
- **Maximum-simplicity rule:** update *channels* are distinguished in prose
  (evidence-derived vs decay/reactivation), update *variables* are not.
- Storage-strength vs retrieval-strength duality is preserved as *rationale
  prose*, not as a second stored value (Learning Scientist's condition,
  accepted by Assessment and HCD).
- "Mastery level" phrasing in `learning-process` §1 is replaced by
  "retention level"; "mastery" is not introduced as a third term.

### D-3 (SUBJ-003) — Influencing factors (idea-level; magnitudes deferred)
Channels acting on the retention level of a sense:
1. **(+) Docent explanation of the sense** — primary acquisition increment;
   passive exposure gives a smaller increment than verified application
   (learning-science consensus: retrieval strengthens more than exposure).
2. **(+) Successful test answer / solved assignment** involving the sense —
   dominant strengthener. Success must be verified deterministically from
   recorded evidence (existing §1 invariant). One generation-source validates
   at most one success per sense per window (anti-retry-farming,
   Assessment+Reliability).
3. **(+) Refresh of senses used in an explanation** — secondary maintenance,
   small and capped (diminishing returns; amount deferred to OQ-6);
   direction (+) is decided at idea level.
4. **(−) Failed tests/assignments** — *contingent*: a single failure is
   neutral-to-slightly-negative, especially with corrective feedback
   (testing effect); decrement only on repeated failure without remediation
   (≥2 failures on distinct steps; clustering/recency deferred to OQ-6).
5. **(−) Passive decay over time** (forgetting curve), continuous and
   independent of activity; naive uniform-exponential decay rejected as the
   conceptual default (power/log-time behaviour noted as the expected shape;
   time base and curve are OQ-6).
All parameters, thresholds, and curves remain **deferred** (OQ-6, OQ-11).

### D-4 (SUBJ-002) — Identifying "senses used in an explanation"
Via **Docent substitution records + directly referenced atoms** (the
activation trace), NOT via static link-taxonomy traversal: links express
authored curriculum structure, substitution records capture what was actually
activated (Architect, accepted by all). Link taxonomy stays relevant for
candidate pre-computation by the Technician.

### D-5 (SUBJ-005) — Guards (procedural, no new entities)
1. **Prerequisite pre-check:** before building an explanation, familiarity of
   required senses is verified; a decayed prerequisite is inserted as a
   mandatory brief review (non-punitive, not counted as student
   step-evidence) — prevents silent cascade lockout (Reliability HIGH →
   agreed guard; LS scheduling-priority framing accepted).
2. **Explain-farming bound:** an explanation step counts for refresh only if
   it advances understanding (includes at least one unfamiliar sense or a
   previously-uncovered aspect) — blocks A-explains-A loops (Reliability
   HIGH; qualitative, auditable from substitution records).
3. **De-familiarization is legitimate between steps** (known at step N,
   unknown at N+1) — stated explicitly so it is not mistaken for data loss.

### D-6 (SUBJ-004, HCD) — Visibility and framing
- Retention-level values: **Student-invisible**; Professor-visible; Docent
  reads them as operational input. UI surfaces only the Docent's next action.
- Decay-triggered re-presentation uses a **consolidation frame**
  ("strengthening what you know"), never a loss frame ("you forgot").
  Approved phrasing patterns → Docent skill contract (deferred, AI-1).

## Task Findings (accepted)
- Convergence: sense-carrier (5/5), contingent failure (5/5), substitution-
  record identification (5/5), single-quantity model (5/5), Student-invisibility (5/5).
- Reliability NEW finding — refresh amplification of constantly-referenced
  base senses ("variable", "function" perpetual-motion): accepted as
  directional (+refresh capped), magnitude deferred to OQ-6.

## Project-Wide Findings
- [ ] BLG-cand-1 · [medium] · OQ-10 self-referential validation: Docent both
  authors and grades the test whose success moves the level · why: upward
  moves should rest on Professor-verifiable/Technician-deterministic
  validation · approve/dismiss/defer?

## Reservations (tied to subjects)
- Architect: support conditional on the entity remaining *progress* with
  "retention level" as its value's name (no parallel entity).
- Learning Scientist: storage-vs-retrieval rationale must survive in prose;
  failure-neutral-with-feedback nuance; tiers are internal ordinal bands only.
- Reliability: status `concerns` — refresh-amplification bound and the
  sufficiency of the "≥1 unfamiliar sense" guard are re-evaluated when the
  OQ-6 parameters and the docent-explain skill are specified.
- HCD: auto-recovery micro-explanation must NOT count toward the student's
  step-evidence budget; simplified self-assessment display stays open.
- Assessment: diminishing-returns curve shape, window definition (wall-clock
  vs study-time vs steps) deferred to OQ-6.

## Open Questions
- OQ-6 (extended): decay curve shape, time base, windows for refresh caps,
  failure clustering, retry caps, refresh amplification bound.
- OQ-11: the familiarity threshold value read off the retention level.
- OQ-10: separation of test authoring from grading (see BLG-cand-1).
- Whether a non-decaying self-assessment display could ever be safe (HCD,
  parked behind a metacognition-instruction strategy).

## Action Items
- AI-1 `scope: task` — Draft documentation changeset (via Documentation
  Worker, after operator approval): `learning-process` §1 refinement
  (retention level named, factor set, familiarity predicate, guards D-5,
  visibility D-6); `glossary` — retention level defined on *progress*;
  `project-concept` §6 — annotate OQ-6/OQ-11 as scoped by D-2/D-3/D-5.
- AI-2 `scope: task` — Defer to the Docent skill contract (docent-explain):
  approved consolidation-frame phrasing patterns; prerequisite pre-check
  procedure; farming-bound check.
- AI-3 `scope: task` — Defer to Technician contracts (OQ-6): deterministic
  computation of retention level from step evidence; caps and windows.
- AI-4 - `scope: project · origin: sess-retention-level/pedagogical-assessment-specialist · review: review-assessment · subjects: SUBJ-003 · severity: medium · summary: Docent both authors and grades the test whose success raises the retention level · impact: Self-validated upward moves; needs deterministic validation · hash: sha256:2b8ca124f0f59123e906e886e7cec3430d95b366e8c8efda5182020ef363d44c`

## Downgraded Critical Findings (transparency)
- None (all critical/critical-labelled findings carried valid justification).

## Cross-Session Backlog Footer
- BLG-sess-ret-1 · open (added this session) · BLG-sess-tec-1 open ·
  BLG-sess-tec-2 open.
