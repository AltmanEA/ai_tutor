# Consensus Document — sess-progress-storage-v2

## Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **mode:** operational
- **engine:** v2.0.0 (fallback)
- **arbiter:** n/a (conceptual design session, no gate)
- **session:** sess-progress-storage-v2 (re-run of sess-progress-storage under
  the clarified primary purpose; supersedes v1)
- **verdict:** Resolved (conditionally — reservations recorded)
- **date:** 2026-12-04

## Primary Purpose (binding frame for this decision set)
The stored learning-process results exist FIRST to give the **Docent the
mastery picture**: selecting repetition questions, detecting problem areas
revealed by tests, and the analogous formative decisions. Audit and grade
reproducibility are **secondary** (still binding, but they do not drive the
inventory). Minimization is judged against the Docent purpose.

## Decisions and Rationale

### D-1 (SUBJ-001) — Canonical store; operational views are derived
Canonical state (the system of record):
1. **per-sense retention level** — one current stored value per sense per
   student (the sole numeric store; `learning-process` §1, D-1 of
   sess-retention-level). Stored level carries an **evidence-version
   checksum**; every Technician query recomputes the expected checksum and,
   on mismatch, fully recomputes from evidence and repairs (drift caught,
   no second truth, no periodic full-state snapshots) (LS R2, Stewardship
   verified-checkpoint condition accepted).
2. **step evidence records** (D-2 schema).
3. **substitution records** (existing `learning-process` §1 rule; carry the
   sense-activation set for refresh computation, LS).

**Operational views — repetition queue, staleness ranking, weak-item
clusters — are NOT stored**: pure functions `f(retention_levels, evidence,
knowledge_model)` computed per query (Architect critical, unanimous).
Optional volatile cache keyed to hash-of-inputs; invalidation is atomic with
each evidence append AND with knowledge-model structural edits
(Architect + Reliability).

### D-2 (SUBJ-002) — Step evidence record schema
Mandatory core per attempt:
`{step_id, sense_id, item_id, outcome_type ∈ {pass, fail},
feedback_delivered: bool}` + provenance (deterministic verifier identity).
- `feedback_delivered` is **mandatory**, not enrichment: without it the D-3
  contingent-failure rule silently over-penalizes (LS critical; accepted
  5/5). No `resolved_in_step` field (redundant: resolved ≡ feedback ∧ pass;
  ≥2-failure clustering evaluates at the next step boundary via evidence
  scan — LS, uncontested).
- `error_category`: **mandatory-nullable field** (field always exists; null
  when deferred) drawn from a **Professor-owned finite enum (≤6 values,
  behavioral descriptors only)**; no free-text anywhere in the store; labels
  inferring internal cognitive state are prohibited (Stewardship HIGH,
  HCD aligned, Reliability tiering folded into the behavioral line).
- Provenance hybrid (LS R2 + Architect + Stewardship): the **Technician
  auto-derives** structure-visible categories (e.g. `prerequisite_deficit`
  from `requires`-link activation mismatch), marked `computable=true`;
  the **Docent annotates** observation-based values
  (`conceptual_gap`, `miscue`, `retrieval_fallible`) restricted to the same
  Professor enum. Auto-detection is never Docent-written (anti-profiling).
- `outcome_type`, `feedback_delivered`, `error_category` are three
  orthogonal fields (Architect).
- **No verbatim formative response text is stored** (unanimous 5/5): zero
  operational role in repetition selection or weakness diagnosis; the
  metacognitive framing need belongs to material design and the Docent's
  conversational skill, not storage (HCD R2). Student text is transient and
  passes a sanitization gate before any agent consumption
  (`project-concept` §3 binding invariant).

### D-3 (SUBJ-003) — item_id as identity anchor
Each attempt stores `item_id` = the **immutable atom identity anchor**,
never the human-readable name; `atom_id` is immune to rename/retire (OQ-4),
the Technician resolves id↔current-name and maintains a historical namespace
map. The evidence record owes nothing further on name lifecycle
(Stewardship R2: informational). Sense→offerable-items resolution is
KM-derived on read (LS: one fixed-width id per attempt, no fan-out storage;
Architect critical). Known upstream dependency: knowledge-model integrity
gates repetition targeting (Reliability LOW, documented, no storage-side
mitigation).

### D-4 (SUBJ-004) — Retention keyed to the primary purpose
- Formative evidence and substitution records: retained until **course end
  OR sense/concept retirement, whichever first** — a sense may be due for
  repetition at any point until retirement (Architect high, Reliability,
  Stewardship).
- **Every write carries a `retention_class` annotation; the substrate
  rejects unannotated writes, including Technician bulk writes**
  (Stewardship HIGH; enforcement is the floor, not advisory).
- Technician executes course-end purge; Professor-readable during the active
  course.
- **Re-offer counter** per `{student, item_id, sense_id}` with a
  Professor-configurable ceiling (value deferred): at the cap the Docent
  must diversify to another item exercising the same sense (HCD HIGH) —
  keeps the consolidation frame credible.
- Diagnostic profile: bounded window with an explicit operational rationale
  (mechanism decided: bounded; value deferred — Stewardship critique of the
  borrowed exam-side "dispute-grace" metaphor accepted).

### D-5 (SUBJ-005) — Formative integrity floor (two layers, no crypto chain)
The formative read path is non-graded; proportionate guarantees (Reliability
R2, accepted all):
- **Layer 1 — read consistency:** monotonic step sequencing +
  `version_token` at the Docent↔Technician boundary; the Docent validates it
  before acting (read-after-write of all committed evidence to the current
  step).
- **Layer 2 — write integrity:** per-step unique append token (ordering) +
  **count-once checksum** per step's evidence contribution (the
  counted-once invariant mechanically verifiable; Architect medium folded
  into the step record).
- No hash chain on the learning side; the exam side keeps `evidence-record`
  semantics. Grade reproducibility (secondary, binding) is served by
  evidence + checksums + stored level verified against recomputation.
- Shared substrate with the exam side continues from v1 D-5 (typed records,
  retention-class differential), now gated by the D-4 write-boundary rule.

### D-6 (SUBJ-005) — Access channels proportional to a secondary purpose
- **Student post-hoc view: fully deferred** (HCD R2, uncontested). No
  student-facing derived data category exists until a concrete pedagogical
  need appears that Docent conversation cannot serve; any future
  Professor-requested view triggers a separate privacy review against the
  Student-invisibility regime.
- Professor reads progress/evidence during the active course as oversight
  (`learning-process` §1 regime). `error_category` and the enum are
  operational-only: they must never surface in student-facing language or
  combine into any profile visible beyond the Docent's step computation
  (HCD usage-constraint).

### D-7 (cross-cutting) — Framing contract tied to stored granularity
Richer stored signals carry matching presentation constraints: weak-item
clusters are presented **thematically** ("let's strengthen functions"),
never as item-by-item failure enumeration; `feedback_delivered` drives
internal valence (true = "already corrected, now consolidating"; false =
unrecovered → practice-mode escalation), never Student-visible vocabulary.

## Task Findings (accepted)
- Convergence 5/5: `feedback_delivered` mandatory; no verbatim formative
  text; Professor-owned finite behavioral enum, no free-text; operational
  views derived not stored; substrate-level retention_class enforcement.
- Convergence 4/5: item_id as immutable anchor (LS reaffirmed mandatory
  item_id; no dissent on anchor design).
- Movement from v1 under the corrected purpose: `error_category` + `item_id`
  admitted as purpose-justified enrichment; the Student post-hoc view
  demoted from a channel decision to fully deferred; formative integrity
  replaced by the proportionate two-layer floor.

## Project-Wide Findings
Operator gate (2026-12-04): APPROVE 1 2 3 (3 marks received, 3 retained;
cap ≤3, severity-first satisfied). Promoted to Action Items with
`scope: project` (see AI-5..AI-7 below).
- [x] BLG-cand-1 · [medium] · No policy for a step when the version_token
  cannot be resolved (abort / degraded proceed / log-and-defer) · why: the
  read-consistency layer is unenforceable without a failure branch · APPROVE
- [x] BLG-cand-2 · [medium] · Error-enum governance: extension mechanism
  beyond ≤6 values and certification that new values stay behavioral
  (Stewardship OQ1) undefined; enum validity vs real IT misconception
  patterns unvalidated (HCD) · why: an unowned or cognitively-slanted
  vocabulary reopens the profiling vector · APPROVE
- [x] BLG-cand-3 · [low] · Retired-atom resolution: how long the
  Technician's historical namespace map must keep retired atom_ids
  resolvable is unspecified · why: course-end purge and audit-time reads
  need a defined horizon · APPROVE

## Reservations (tied to subjects)
- Learning Scientist (SUBJ-002): closure/hygiene policy for permanently-null
  `error_category` deferred (operational hygiene, not validity).
- Reliability (SUBJ-005): version_token failure behavior open (see
  BLG-cand-1); post-course survival of formative evidence (transcripts,
  portability) unadjudicated.
- Architect (SUBJ-002): `computable_flag` trust-weight propagation to
  Professor oversight views open.
- Stewardship (SUBJ-004): diagnostic purge event definition; enum extension
  certification (BLG-cand-2).
- HCD (SUBJ-002): re-offer cap value and per-course vs per-sense
  calibration deferred; repeated same-item recognition remains a
  Docent-skill framing risk.

## Open Questions (carried)
- OQ-6 family (Technician contracts): checksum strength (count/HMAC vs
  cryptographic), counter/cap magnitudes, diagnostic window value.
- OQ-11: familiarity threshold (unchanged dependency for staleness ranking).
- Post-course purposes (transcript/portability) decide whether course-end is
  a clean cut for formative evidence.
- Cross-course scoping of evidence under OQ-5 (per-course vs aggregated).
- `error_category` nullability hygiene deadline (LS).

## Action Items
- AI-1 `scope: task` — Documentation changeset (via Documentation Worker,
  after operator approval): `learning-process` — new section "Stored
  learning-process data" (canonical store + D-1 views rule, D-2 evidence
  schema incl. error enum governance, D-4 retention classes, D-5 two-layer
  floor, D-6 deferral, D-7 framing contract); `glossary` §4 — step evidence
  token, error category, retention class; `project-concept` §6 — annotate
  OQ-4 (atom identity anchor immunity) and the OQ-6 additions (checksum
  strength, caps, diagnostic window).
- AI-2 `scope: task` — Technician contracts (extends WIP item 6):
  recomputation function contract `f(levels, evidence, km)`, drift-check on
  query, cache invalidation on KM structural edits, version_token issuance
  and validation, count-once checksums, retention_class write enforcement,
  course-end purge, re-offer counter.
- AI-3 `scope: task` — Docent skill contract (extends WIP item 5):
  `error_category` annotation rules (enum-restricted, no auto-write),
  thematic presentation of weak clusters, no-surface rule for
  enum/feedback fields, consolidation-frame valence usage.
- AI-4 `scope: task` — Professor vocabulary workflow: initial ≤6-value
  behavioral error enum per course (or course-family), extension and
  certification path (ties to BLG-cand-2).
- AI-5 - `scope: project · origin: sess-progress-storage-v2/reliability-security-specialist · review: review-reliability · subjects: SUBJ-005 · severity: medium · summary: No step policy when version_token cannot be resolved (abort/degrade/defer) · impact: Layer-1 integrity floor unenforceable on token failure · hash: sha256:715e9321a4c6fa70e811e7c4a7023cced02aad06fae39bd2fb9174a30c9900e1`
- AI-6 - `scope: project · origin: sess-progress-storage-v2/data-stewardship-compliance-specialist · review: review-stewardship · subjects: SUBJ-002 · severity: medium · summary: Error-enum governance: extension beyond 6 and behavioral-cert undefined · impact: Unowned enum reopens cognitive-profiling vector · hash: sha256:99503de0a780eb5ccda15ce8e6781d71e3fe47300ef1429bceb02468bbf3b94e`
- AI-7 - `scope: project · origin: sess-progress-storage-v2/data-stewardship-compliance-specialist · review: review-stewardship · subjects: SUBJ-003 · severity: low · summary: Horizon for resolving retired atom_id in Technician namespace map unset · impact: Course-end purge and audit reads lack defined horizon · hash: sha256:4103026c59f068589dff1221afb10b37bde5288fe974da124016aa1b8ea10882`

## Downgraded Critical Findings (transparency)
- None. (LS's error-type finding self-upgraded high→critical in R2 with
  valid justification — misdirected repetition cascade; retained as the
  mandatory-nullable field rule.)

## Cross-Session Backlog Footer
- BLG-sess-ret-1 · open · BLG-sess-tec-1 · open · BLG-sess-tec-2 · open.
- Promoted this session: BLG-sess-pro-1 (open), BLG-sess-pro-2 (open),
  BLG-sess-pro-3 (open) — operator APPROVE 1 2 3, 2026-12-04.
- v1 (superseded) project-wide candidates: BLG-cand-1 v1 (system-wide
  sanitize gate) — partially absorbed by the transient-text gate re-firmation
  in D-2; BLG-cand-2 v1 (append-lock ownership) — not raised in v2, remains
  unowned.
