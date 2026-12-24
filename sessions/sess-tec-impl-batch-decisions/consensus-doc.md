# Consensus Document — sess-tec-impl-batch-decisions

Session: implementation decision block for the material batch-commit
primitive (WIP "Material batch-commit primitive" item 2).
Mode: operational/v4.0.0, fallback engine (`.council/fallback/index.md`).
Roles: Architect · Reliability & Security Specialist · Human-Centric
Designer (Core locked) · Operations Engineer (Extended,
analyzer-recommended `moderate`, operator-accepted 2026-12-24).
Rounds: 1 discussion round (+ Architect adjudication addendum). Final
stances: all four support → **Resolved**. Operator approve + rulings
landed 2026-12-24: SUBJ-001 transport pick = option (c) (unanimous
recommendation); auth-code 2:2 tie broken toward dedicated
`mat.round.checkpoint_unauthenticated`.

## Decisions

### SUBJ-001 — Batch transport: option (c) in-process API (unanimous; operator ruling bound)

All four roles independently recommend **(c) in-process API**; the
operator ruling is recorded as the pick of (c) upon approval of this
decision block (Instant operator approval — this approve IS the ruling).

- Option (a) pointer-object — **eliminated** (Security CRITICAL, endorsed
  all): the Assistant must write the staging artifact before the envelope
  carries the pointer — an Assistant submission path to storage bytes
  without Technician-presented authority (§2 violation); TOCTOU poisoning
  window. If the Technician alone writes it, (a) collapses into (c) with
  extra ceremony.
- Option (b) envelope-with-arrays — **eliminated** twice over: (i) arrays
  are structurally illegal in `tec.in.v1` (`envelope.py` validator), so it
  forces a schema cycle + `FORMAT_VERSION` bump (ladder cost); (ii)
  independent **pipe-buffer veto**: 64–128 KB stdin pipe capacity is below
  realistic mode-B batch size regardless of schema (Ops F2, Security
  round-3 confirmation).
- Option (c): `submit_batch(store/authoring_region, ..., batch_content)`
  and `evaluate_checkpoint(..., professor_authenticated)` are library
  functions inside the Technician package; bytes travel as call arguments,
  authority and structural validation run inside the process before any
  write. Phase 6b precedent (`vocabulary.load_vocabulary` posture).
  **No CLI `data["operation"]` enum member** — purely in-process (Ops R3,
  Architect rec 5, HCD one-sentence narrative; Phase 6b precedent).
- Consequences (Architect rec 1): `cli.py` — no transport change;
  `envelope.py` — no change (arrays stay illegal, `FORMAT_VERSION`
  untouched — bound condition NOT triggered); `material.py` — unchanged,
  its `parse_material`/`validate_files` are called as validators by the
  new surface.
- Surface auth parameters (Architect rec 5, uncontested): `submit_batch`
  takes NO `professor_authenticated` parameter (Assistant-generated
  content; Assistant→Assistant row); `evaluate_checkpoint` requires
  `professor_authenticated is True` (Professor-explicit trigger, §5).

### SUBJ-002 — CRJ carrier, defer lift, ordering, auth code

- **Carrier:** per-course chain in the course authoring region (see
  SUBJ-003 layout; chain file `crj.jsonl` or `crj-<course_id>.jsonl` —
  exact file name implementation's, the binding is per-course identity),
  `CjChain` append/verify-before-append pattern (`journal.py:147`), new
  `kind` values `mat.submission`, `mat.rejection`, `mat.correction_round`,
  `mat.batch_discarded`, `mat.checkpoint_evaluation` (closed five — see
  SUBJ-003 on the rejected sixth). Per-course placement is mandated by
  `technician-contract` §6 (CRJ = per course, authoring side); the
  student `data_dir` is the wrong home (Architect round-3 correction of
  Ops F4 — `data_dir` is per-student scope; a single multi-course chain
  would force chain rewrite at course purge).
- **Ordering (dispute adjudicated):** Security posture adopted —
  **material directory rename is the commit (system of record); CRJ
  append follows.** A missing CRJ entry is an audit gap, never grounds to
  roll back material. Mirrors the gates store-first/journal-second
  precedent. Ops' minority CRJ-first/intent-sweep alternative was
  rejected on the §6 non-overlap rule (batch-state fact must live on
  exactly one substrate — the directory layout; CRJ-first makes the
  journal a record of intent, migrating the commit fact into the audit
  substrate). Recorded per HCD: the ADR states the concrete observable
  ("material committed without a matching journal entry — audit trail
  incomplete for this batch; no automatic rollback is attempted"), not
  the jargon "audit gap".
- **Counts-only enforcement** at append time (Security rec 3): reject any
  CRJ body whose leaf values are not ints, closed-enum strings, or empty
  containers; mode-B `submission` carries `plan_version_seq` +
  `renegotiation_rounds` ints.
- **Auth-failure code (dispute closed by operator ruling 2026-12-24):**
  batch-semantic refusals (provenance, validation, lifecycle)
  allocate under `mat.round.*` (owner = `material-authoring-contract`) —
  uncontested. For the checkpoint auth failure the session split 2:2
  (Security + Architect for reusing `tec.write.unauthenticated` per the
  Phase 6b precedent — vocabulary/retention emit it; HCD + orchestrator
  author for a dedicated code per §6 D7 "the prefix is chosen by the
  operation refused" — checkpoint is not a write). **Operator tie-break:
  dedicated `mat.round.checkpoint_unauthenticated`** (HCD position
  adopted); the reuse position stays recorded in Reservations as
  overridden, not withdrawn.
- **Retention reach:** course-end teardown must reach the CRJ chain and
  the batch directories (§4 course audit horizon). Ops F3 finding
  stands: current `execute_purge` rewrites `store.jsonl` only. Security
  + Architect (addendum) bind **wholesale removal** — no selective
  per-file cleanup surface, no operator-reclaim. Scope of the teardown:
  the student-scope `data_dir` removal carries any student-side residue;
  the **course authoring region** (`staging/ committed/ discarded/`,
  CRJ chain) is course-keyed and shared across student scopes, so its
  course-end destruction is its own authoring-side act (Professor-
  authenticated, Phase 6b posture) — exact wiring named as an
  implementation-cycle obligation, not re-decided here.

### SUBJ-003 — Staging layout, batch_id, state representation, supersession

- **Layout (hybrid resolved; location IS terminal state):**
  `<authoring_region>/staging/<batch_id>/` → terminal transition = single
  atomic `os.rename` of the whole batch directory to
  `committed/<batch_id>/` or `discarded/<batch_id>/`. No state marker for
  terminal states — Security round-3: a marker + tree is a dual-substrate
  state that can desynchronise; the directory is either whole or absent.
  In-flight `submitted`→`in-rounds` metadata (round counts, timestamps)
  lives in a small `meta.json` inside the staging dir, written by simple
  atomic file replacement (not append-chain; staging metadata is transient,
  Ops OQ1 resolved) — it never encodes a terminal/commit boundary.
- **Authoring region is per-course**, co-located on one filesystem with
  its CRJ chain (`os.rename` atomicity is single-FS only — Ops F5).
  Exact root wiring is the implementation cycle's; the decision binds
  only: one FS per course authoring region, course-keyed, one tree for
  backup portability.
- **Naming (Architect addendum posture 1):** `mat_staging/`,
  `mat_committed/`, `mat_discarded/` — `mat_` prefix avoids collision with
  existing artifacts (`cj-segment-*`, `vocab_*`) and aligns with the
  `mat.round.*` namespace; three sibling subtrees keep backup by subtree
  trivial.
- **No sixth event kind:** the §4 five classes are the complete
  enumeration; no `batch_committed` kind is allocated — commit durability
  is evidenced by directory location (system of record), commit visibility
  in the journal stays implicit (submission, no rejection/discard). This
  also disposes of Ops R2's `batch_committed` entry naming.
- **Committed material bytes** live permanently in
  `committed/<batch_id>/` as discrete files — NOT folded into
  `store.jsonl` (wrong substrate: evidence-token inventory, Ops F2).
  Checkpoint predicate reads structural facts from committed dirs through
  `material.py` validators. Per-batch directories close the flat-filename
  replay-collision risk (Security round-3).
- **batch_id:** UUID v4 (reuses existing validation posture, Ops F3);
  unordered — temporal identification via `meta.json` `submitted_at`,
  never id ordering.
- **Supersession:** scope-keyed, no hash comparison (§6 replay
  indistinguishability respected): a course authoring region holds at
  most ONE staged batch (modes never concurrent, §3); a new submission
  when a staged batch exists atomically discards the predecessor (rename
  to `discarded/` + cause-carrying `batch_discarded`) before staging the
  new one. Committed batches are never superseded.
- **`os.rename` onto an existing target:** refuse fail-closed (Security
  OQ2 recommendation adopted) — a pre-existing target means corruption or
  an id-generation bug; never overwrite.
- **`discarded/` growth (Security OQ1):** retained until the course audit
  horizon (no reclaim surface per §3; "administrative removal is
  out-of-band, operational-controls precedent"); purged at the course-
  end teardown of SUBJ-002. Architect's grace-period question resolves
  to: retained, not deleted, per the no-reclaim + course-horizon reading.

### SUBJ-004 — Auto-discard mechanics and config magnitudes

- **Evaluation:** lazy piggyback sweep on EVERY invocation that opens the
  course authoring region (batch ops, checkpoint, and learning-path calls
  touching the course — Security round-3: every `data_dir`-opening
  invocation; daemon excluded by the one-process-per-call contract).
  **Fail-soft**: sweep faults are caught and swallowed, never abort the
  primary operation (Security rec 4). Dormant-scope bound (Ops OQ2):
  accepted — with no invocation there is no observable, and harm is
  bounded (staged-but-uncommitted never reaches consumer visibility,
  §6 fail-closed); the sweep fires at the next touch.
- **Causes** (config-named, §3 closed set): correction-round cap,
  operational timeout (vs `submitted_at`), supersession (SUBJ-003),
  course abandoned (course-end teardown), mode-B
  `renegotiation_cap_reached`. Each fires a `batch_discarded` CRJ event
  carrying the cause code.
- **Assistant visibility** (HCD rec 3, adopted): when the sweep's discard
  is triggered by an Assistant-path invocation, the discard cause is
  surfaced in that operation's response (e.g. `mat.round.batch_discarded`
  cause carried), not buried only in the CRJ. Non-Assistant touches emit
  CRJ-only (no maintainer log requirement — HCD OQ1 resolved: zero-diff
  surfaces apply to students/docents; authoring-side principals read the
  CRJ).
- **Config keys** per the existing params/params-slots registry (Ops
  F7/F4; registry is value-type agnostic, strings legal):
  `mat.batch.correction_round_cap`, `mat.batch.operational_timeout_seconds`,
  `mat.batch.renegotiation_cap`. **Honest placeholders** (HCD, adopted):
  values are the literal sentinel `"pilot_placeholder"` until post-pilot
  calibration — `batch.py` runtime validation accepts positive integers or
  the known sentinel; on sentinel hit at a bound the named bound fires
  with its documented pilot value (no silent fake-integer behavior);
  placeholder-hit refusals use regular `mat.round.*` lifecycle codes
  naming the bound (HCD OQ2 resolved in favor of visibility).

### SUBJ-005 — Mode-B blocking provenance at commit

Unanimous (Architect + Security HIGH, uncontested): the blocking set
(per-atom source identity + foreign-link disposition, core §4) executes
at the **pre-commit validation gate** — alongside `parse_material`/
`validate_files`, BEFORE any filesystem mutation. One missing disposition
= whole-batch refusal with a `mat.round.*` code; per-atom partial write
is never entered (atomicity by construction, consistent with SUBJ-003).

### SUBJ-006 — Checkpoint predicate posture

- Predicate: deterministic, idempotent, **recomputed per invocation**
  from committed state only (scan `committed/*/`, structural facts via
  `material.py`); **no independent storage** of the result, no cache
  (recompute-per-invocation contract §5). Enumeration cost acceptable at
  pilot scale; no side index (Architect OQ2 resolved — add an index only
  if measured slow, post-pilot).
- Return shape: `{"checkpoint_state": "authoring-in-progress" |
  "checkpoint-passed"}` — two-valued contract state (Architect rec 3).
  PASS certifies state-at-evaluation and is implicitly superseded by any
  later commit (recompute realizes this for free).
- Professor-facing presentations MAY show three transient labels ("not
  yet evaluated" / "authoring in progress" / "checkpoint passed"; §5
  allowance) — derived per session, never persisted (HCD, adopted).
- Auth failure: dedicated `mat.round.checkpoint_unauthenticated`
  (operator tie-break 2026-12-24, see SUBJ-002).
- `batch_id` is returned in the `submit_batch` result dict (bare
  identifier; pointer/identifier copy is contract-legal, enables
  authoring-side correlation without enumeration) (Architect addendum
  OQ2, orchestrator resolution).
- A sweep fired by a read-path invocation still emits the
  cause-carrying `batch_discarded` CRJ event (event-inventory completeness
  is §4 normative regardless of trigger path); the Assistant-visible
  response surface applies only when an Assistant-path call triggered it
  (Architect addendum OQ1, orchestrator resolution consistent with HCD
  rec 3).

## Professor-facing vocabulary appendix (HCD rec, bound into the ADR)

The decision-block ADR carries a one-line-per-term table for the
authoring-side principal: `rejected` (round-level, recoverable) vs
`discarded` (batch-level, terminal) + each auto-discard cause in plain
language + the committed-without-journal-entry concrete observable.
Maintainer tree/runbook notes (`ls`-legible staging layout, fail-soft
sweep, refuse-on-rename-collision) stay in the implementation README, not
the Professor appendix.

## Reservations (recorded, non-blocking)

- Security's round-2 auth-code reuse position initially overridden by my
  reading of §6 D7, then reversed after Architect's addendum adjudication
  flipped to reuse — final state was a genuine **2:2 split**
  (Security + Architect for reuse / HCD + orchestrator-author for
  dedicated) on a clause readable both ways (channel guard vs refused
  operation). Operator ruled 2026-12-24 for the dedicated
  `mat.round.checkpoint_unauthenticated`; the reuse position is recorded
  here as overridden, not withdrawn (both readings had left a recorded
  neutralizing artifact).
- Ops minority on ordering (SUBJ-002): CRJ-first intent-sweep preferred
  (eliminates the missing-entry residue); overridden on the §6
  non-overlap rule as recorded (Architect addendum: Ops-order leaves
  intent residue observable to the checkpoint predicate under dormant
  scopes; rename-first residue is a reporting omission only). Ops stance
  otherwise support.
- Security's round-2 substrate concern (no cross-file atomicity) is
  RESOLVED to support via the recorded audit-gap posture (rev-sec-p3).

## Action items

1. `scope: task` — record the six decisions + vocabulary appendix as the
   batch ADR implementation artifact (outside Documenter scope, AGENTS.md
   §1.6) at implementation-cycle start, per prior-phase ADR placement.
2. `scope: task` — WIP item 2 closed; item 3 (Implementation Worker
   cycle) unblocked, carrying: per-course authoring region binding,
   ordering posture, fail-soft sweep, refuse-on-rename-collision,
   sentinel config posture, purge/teardown reach, no CLI operation, no
   envelope/FORMAT_VERSION change (bound condition not triggered).
3. `scope: task` — pilot task (item 4) unchanged: forward-built batch
   runs through `submit_batch` once landed.

## Escalations

None.

## Critical findings downgraded for invalid justification

None (all CRITICAL/HIGH findings were resolved into the decision body).

## Backlog visibility

— No new cross-session findings; existing BLG items untouched.

footer-cost: touchpoints=3 (open, roster confirm, phase-3 adjudication
prompt) · phases=4 · replays=0
