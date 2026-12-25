# Consensus Document — sess-tec-material-publish-v2

Session: material publish/promotion gap (WIP "Material publish/promotion
gap", opened 2026-12-25). Mode: operational/v4.0.0, fallback engine
(`.council/fallback/index.md`). Roles: Architect · Reliability & Security
Specialist · Human-Centric Designer (Core locked) · Operations Engineer
(Extended, carried from the superseded run, operator-accepted).
Rounds: 1 discussion round (Phase 3). Final stances: all four support →
**Resolved**. Operator rulings 2026-12-25 (`1А 2А 3А 4А 5подтверждаю`)
bind the decisions below.

Provenance note: the first run of this session
(`sessions/sess-tec-material-publish/`) was voided by the operator — its
brief pre-cut the option space and left operator directives uncovered;
that run is history, not decision. This run derived the posture from the
operator requirements R1–R7 stated as brief inputs.

## Decisions

### D1 — Single-location canonical home (SUBJ Q1; unanimous after Phase 3)

Committed material bytes land **directly in the bundle's git-tracked
`materials/`**, addressed by pedagogical structure (one topic per file,
flat pedagogical file names per `material-format`); batch identifiers and
all other service identifiers never enter material paths or content
(operator R4). `mat_committed/` retires from the layout contract; the
authoring region keeps staging, discarded, CRJ and per-batch `meta.json`
+ batch manifest, wholly gitignored (operator R2). `meta.json` never
enters git (unanimous).

- The certification/consumption identity is the binding invariant: the
  checkpoint predicate's input IS the consumed artifact (Security CRITICAL,
  reformed and satisfied). Accordingly `evaluate_checkpoint` **rebinds to
  `materials/`** — a named contract consequence, landed in the same
  changeset (`material-authoring-contract` §5), or the design fails its
  own checkpoint contract.
- Region loss after rebinding is an audit/correspondence loss (CRJ,
  staging), not a substrate loss: material bytes survive in the working
  tree and in git history. Declared honest residual (no CRJ git backup —
  same honest-loss class as `technician-contract` §8).
- Rejected with provenance: track-in-place carve-out (superseded run;
  commits service-region paths — violates R2, puts UUID dirs where students
  read); copy/projection with a second byte-landing surface (reopens the
  certification/consumption divergence that killed `sess-tec-impl-batch-decisions`
  SUBJ-001 option (a)); `.publish-manifest.json` in git (third
  correspondence carrier, UUIDs in the Professor's materials folder).

### D2 — Landing mechanics: per-file atomic replace (operator ruling 1А)

Landing is an **act of the Technician inside the commit flow** (operator
ruling 5): for each gate-validated file, one atomic `tmp → fsync →
rename/replace` into `materials/<topic-name>.md`, same filesystem as the
region. A crash mid-sequence leaves a set of whole, gate-validated files
(never a torn file); **idempotent re-invocation completes the landing**;
no git commit fires over an unfinished landing. Whole-batch accept/reject
(the all-or-nothing promise) binds **at the gate**, not at landing
mechanics — declared, not hidden. Batch incoherence during the unfinished
window is a declared transient residual closed by re-run.
Rejected: staged-dir-inside-`materials/` + sweep (HCD alternative; more
machinery, UUID-named dot-dir in the student-visible tree, ordering
obligation — not safer), per-file hardlinks (shared-inode tamper path,
link fragility), transient batch dir + flatten (torn mixed layout).
Correspondence batch↔files: region-side batch manifest + the git commit
message (names `batch_id` + changed paths — history metadata, allowed by
R4). CRJ five-kind closure untouched; **no sixth kind, no new journal
surface**; git history is the fixation record (location-is-the-record
extended to the VCS plane).

### D3 — Collision policy: refuse at submit, explicit supersession (operator ruling 2А)

Two batches addressing the same topic file collide at the pre-commit
gate: **refusal** (validation error class, `material-format` error set),
never silent overwrite. Replacing a published file happens only through a
Professor-approved batch carrying an explicit supersession mode (cause
recorded); every supersession is one revertable git commit — git history
is the supersession record. Rejected: silent forward-fix overwrite
(opaque clobber of approved content).

### D4 — Fixation executor and git-failure posture (operator ruling 3А)

**Landing ≠ fixation.** Landing is the Technician's durable act (never
rolls back). The git act (`git add materials/… && git commit`, one commit
per batch) is the duty of the **external flow executor** — the pilot
runner in automated runs, the operator personally in the pilot (ruling
2026-12-25; agents of this repository keep `~/projects/pilot-course/`
read-only). The Technician never invokes git (R6; `technician-contract`
§5/§8 — no external process, no new runtime surface); the contract carries
this as a **provenance annotation of an external actor**, not a modeled
workflow (boundary litmus).
Git-act failure is a **legal transient with mandatory re-presentation**:
the state «зафиксировано · не закоммичено» must be re-surfaced on every
later authoring-region-touching invocation («N файлов ожидает git-коммита»,
piggyback-sweep precedent) and full success must never be reported over an
open window; an idempotent disk-derived reconcile (working tree vs git)
closes it on re-run. Rejected: hard stop of the authoring loop on git
failure. Refuse on unexpected dirty state outside `materials/` (git
hygiene).

### D5 — Naming rule (operator ruling 4А)

The **collision refusal is contract-normative** (gate behavior,
`material-format`); the slug/topic-name derivation algorithm is
implementation, not spec text.

### D6 — Vocabulary (operator ruling 5)

«Публикация» retires as an operation name. Bound Professor-facing
vocabulary (concrete-observable style, batch-decisions precedent), to be
carried by the guide re-pin and the pilot runbook:
«Материалы курса живут в папке `materials/` под git. Лаборант кладёт файл
туда при коммите батча; git-коммит делает ведущий сессии сразу после —
это резервная копия и основание для отката, отдельного действия
"публикация" нет.» The two report facts stay distinct: **зафиксировано**
(bytes landed, Technician) vs **закоммичено в git** (versioned, flow
executor).

## Declared residuals (never gated)

- git = tamper-evidence, not tamper-prevention; well-formed tampered bytes
  pass until the next predicate evaluation; declared with the
  state-at-evaluation pointer.
- Region loss = CRJ/staging/audit loss (no git backup of CRJ); material
  bytes recoverable from git + working tree.
- Batch incoherence window under interrupted landing (closed by idempotent
  re-run).
- Landed-not-committed window (closed by re-presented reconcile).
- Git history retention outlives `purge_authoring_region`: published bytes
  are bundle content; removal owner is bundle retirement, out-of-band
  (operational-controls precedent). `purge_authoring_region` is NOT
  extended. Scoped: material bytes carry no personal data (hash-vs-value
  discipline); if a future material class did, the posture re-opens.

## Subject outcomes

- Q1 canonical home — agreed: single-location `materials/`, predicate
  rebound (D1).
- Q2 fixation executor — agreed: external flow executor, paired duty,
  legal transient + reconcile (D4).
- Q3 layout & supersession — agreed: pedagogical flat names, per-file
  landing, refuse-then-supersede (D2, D3, D5).
- Q4 journaling — agreed: no CRJ change; manifest + commit message;
  location-is-the-record on the VCS plane (D2).
- Q5 landing obligations — agreed per Landing Obligations below.

## Reservations (recorded)

- HCD: staged-dir posture preferred over per-file; outvoted, its
  crash-honesty requirement met by re-presentation + «пустая или
  правдивая» holding (no false placeholder in `materials/`).
- Security: agree conditional on D2's gate-level whole-or-none wording and
  landing-inside-Technician (operator ruling 5 satisfied both).

## Landing obligations (post-approve; operator Approve given 2026-12-25)

1. Documentation Worker, ONE atomic commit (spec deltas):
   `material-authoring-contract` §3 (commit destination = `materials/`,
   per-file atomic landing clause, supersession mode) + §5 (predicate
   rebinding); `material-format` (collision refusal norm);
   `technician-contract` — no inventory primitive row; provenance
   annotation of the external fixation actor near the batch-commit row;
   ADR D6 narrowing (materials are bundle content in `materials/`;
   `.technician/` fully private). Guide `material-authoring` re-pin
   carrying the D6 sentence + manifest regeneration.
2. Implementation Worker cycle: per-file landing in `technician/batch.py`
   (+ `material.py` slug), collision/supersession gate, `evaluate_checkpoint`
   rebinding, reconcile/re-presentation helper; oracle tests per batch.py
   precedent (no torn file, idempotent re-run, zero service bytes in git,
   refusal on collision, re-presentation line).
3. Operator-owned (pilot repo, read-only for agents; operator executes):
   pilot runbook lines (fixation report, reconcile, retirement
   `git rm -r materials/` at bundle retirement), pilot `AGENTS.md` rule
   adjustment re `materials/`.
4. Return to pilot: run the forward-built first batch through the real
   path; the original symptom (empty `materials/`, "no publish function")
   is the acceptance criterion.

## Backlog footer

— No cross-session findings.

Cost baseline: 5 role-reviews (Phase 2) + 4 (Phase 3), 1 discussion round,
0 escalations, 0 clarification rounds; sessions reused from prior cycle
(n/a — fresh).
