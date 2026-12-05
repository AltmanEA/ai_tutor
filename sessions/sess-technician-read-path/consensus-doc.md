# Consensus Document — Technician read-path (sess-technician-read-path)

Date: 2026-12-05 · Mode: operational fallback v2.0.0 · Roles: Architect,
Reliability & Security Specialist, Human-Centric Designer (Core) + Data
Stewardship Compliance Specialist (Extended, analyzer-recommended, operator-accepted)

## Verdict

**Resolved** — all four roles `agree` / `support` after one discussion round.
Round-1 disagreement (R&S abort vs HCD degrade on SUBJ-003) resolved by the
composite layered-failure policy (D-2); no residual blocks.

## Decisions

### D-1 · Three distinct derivations, explicit relations (SUBJ-002, SUBJ-004)
`version_token`, the per-sense evidence-version checksum, and the cache
input-hash are **distinct contracts**; collapsing any two breaks a boundary:
- per-sense **checksum** — stored-record integrity, recomputed per query
  (`learning-process` §4), stays at the evidence boundary;
- **input-hash** over {retention levels, evidence tokens, KM structural state
  incl. alias-resolution mapping} — cache coherence only;
- **`version_token`** derived as `{input_hash, last_step_id}` — the
  Docent↔Technician read-consistency bridge; recomputed/derived, not a new
  stored category (temporal property rides on monotonic, never-reused
  `step_id`s, write-gates §4; a separate sequence number is not required).

### D-2 · Unresolvable/failed-validation token: layered failure (SUBJ-003; resolves BLG-sess-pro-1)
Composite policy, binding at concept level: **the stale act is forbidden** —
a failed `version_token` check rejects acting on the stale mastery picture
(integrity abort at the consistency layer); **recovery is a silent fresh
authoritative re-read** (recompute from current stored evidence), and the
step proceeds invisibly on corrected data. No Student-visible artifact
(uniformity per D-7). The micro-window between fresh read and act (and the
append/read interleave glimpse) is a **documented accepted residual** under
the D-5 proportionate formative floor: exploitation requires a malicious
writer mid-step, bounded to formative context, no cross-substrate leak, no
evidence recorded on bad data (rejected-read forces re-fetch).

### D-3 · Read-audit carrier inside the existing journal (SUBJ-006)
`version_token` resolution events (validated; validation-failed → fresh read
taken) enumerate into the **step audit journal** — the sole audit
enumeration surface (write-gates §8): no parallel log, no new category, no
new field (event distinguished by context, not schema). The entry binds to
the token's referenced `step_id` and **inherits that step's retention class**
(precedent: write-gates §8 entries for immediately-rejected appends exist
regardless of the failed write). This gives `docent-explain` §7d ("validated
before acting") a real stored carrier.
**Bounded honesty (joint R&S + Data Stewardship wording):** validation
mechanically certifies that *the consistency check occurred against stored
inputs before the step acted*; it does **not** certify token provenance —
consistency, not authentication, within the no-crypto-floor premise (D-5).
The bound ships in this annex; `docent-explain` §7d text itself is not
modified here (S-A/§7a precedent).

### D-4 · Cache invalidation semantics (SUBJ-004)
Invalidation events: (a) evidence append; (b) KM **structural** edit —
link-topology changes (requires/refines/extends); name-only operations do not
invalidate; (c) alias mappings are **inside the hash inputs** (alias-resolution
mapping hashed, not just raw identity lists), so alias-affecting edits
deterministically invalidate. Cache is disposable derived state — serving it
never outranks D-2 (any act on a mismatched picture is rejected regardless of
cache contents); atomicity means no observable act on a pre-append view after
the append is committed, not transactional locking.

### D-5 · Read output neutrality — Technician computes, Docent decides (SUBJ-005, SUBJ-006)
The Technician's read surface delivers **structurally-framed data**: weak-item
senses as thematic groupings (KM-topology clusters), stable canonical neutral
sense identifiers (unchanged across alias edits and invalidations), zero
classification or queue-position semantics in ordering. Selection,
presentation order, consolidation phrasing remain Docent pedagogy
(`docent-explain` §5). View contracts (repetition queue, staleness,
weak-item clusters) are pure functions of (levels, evidence, KM) —
deterministic recomputation reproduces the picture (audit/grade
reproducibility anchor); a KM structural edit is an invalidating input.

### D-6 · Ephemeral derived computations; mechanical/observational boundary (SUBJ-005)
`computable_exhausted`, alias-resolved activation-trace novelty, the
step-count spacing measure and the fresh re-read are **ephemeral per-query
derivations — no surviving artifact** (derived-over-stored, write-gates §7
precedent). Mechanically-derivable error kinds are those mapped **purely to
stored structure** (activation-trace, token fields, journal sequence);
anything inferring cognitive state violates the `learning-process` §1 ban and
falls to the Docent's observational annotation. `computable_exhausted`'s
check itself retains nothing. The enum values themselves: Professor-owned,
WIP item 7 / BLG-sess-pro-2 — untouched here (boundary fixed only).

### D-7 · Read-side uniformity as binding promise-bound obligation (SUBJ-003, SUBJ-006)
Parallel to write-gates §8: every read-path resolution path (fresh re-read
after rejection, valid-token path, drift-recompute repair) produces **zero
Student-visible differentiation** from ordinary continuation — same turn
structure, acknowledgment cadence, tone. Promise-bound (self-enforced, no
forensic trace); violating it breaches the contract text, not UX preference.
Dev-mode/diagnostic exposure stays an implementation configuration guard
(S-A disposition reaffirmed).

### D-8 · Boundary litmus (per brief)
Cache technology, token serialization, transport, retry backoff mechanics:
implementation, out of concept scope (provenance annotations only). BLG-sess-pro-3
(retired `atom_id` horizon) and KM rename historical-id horizon: S-C, carried.

## Subjects — outcomes
- SUBJ-001 mastery picture pure function — agreed (D-5)
- SUBJ-002 version_token issuance/validation — agreed (D-1)
- SUBJ-003 unresolvable-token policy — agreed (D-2) — **BLG-sess-pro-1 resolved**
- SUBJ-004 cache invalidation — agreed (D-4)
- SUBJ-005 docent-consumed queries + error-kind boundary — agreed (D-5, D-6)
- SUBJ-006 read-path auditability + secrecy — agreed (D-3, D-7)

## Role reservations (non-blocking)
- Architect: alias-edit propagation to historical substitution records
  (recompute of historical trace data) to be settled at annex drafting (D-4 hash
  inputs cover detection; retro-recompute cost is implementation).
- R&S: bounded-honesty wording must be near-verbatim in the annex (§7d bound);
  single silent re-read preferred, retry ceiling see OQ-A.
- HCD: silence guarantee carries the dev-mode caveat as an explicit note.
- Data Stewardship: failed-validation journal entries carry token *references*
  only; no raw picture content in journal payloads (minimization).

## Open questions — operator disposition (2026-12-05)
- OQ-A (retry budget): **single silent re-read** — a second failed validation is
  an ordinary step abort (`learning-process` §3 precedent: no evidence, abort
  logged); no retry loop at concept level (operator ruling); annex §3 binds.
- OQ-B (journal entries): **both entries** — failed-attempt and
  successful-recovery enumerate under the step's `step_id`; auditors read the
  recovery sequence (operator ruling); annex §7 binds.
- OQ-C (alias retro-propagation): **fixed in contract** — stored substitution
  records are never retro-edited; views recompute from the current alias graph
  per query; no second truth (operator ruling); annex §5 binds.

## Action items
- AI-1 (`scope: task`): draft annex spec `technician-read-path` 0.1.0
  (Abstraction: format; precedents technician-write-gates / docent-explain)
  from D-1..D-7; pointer from `learning-process` §4 (0.8.0 → 0.9.0).
  Anti-stub check at approve (≥~40 content lines).
- AI-2 (`scope: project`): `docent-explain` §7d will cite a carrier ("validated
  before acting" mechanically auditable) that only this annex creates; §7a/§7d
  wording also needs the consistency-not-authentication bound eventually in
  docent-explain itself. `scope: project · origin:
  sess-technician-read-path/reliability-security-specialist · review: R2 ·
  subjects: SUBJ-002,SUBJ-006 · severity: medium · summary: docent-explain §7d
  auditable claim lacks carrier + auth bound · impact: audits may over-trust
  token checks as authentication · hash: sha256:pending` — disposition at
  promotion gate (annex ships the bound either way; backlog entry governs a
  future docent-explain amendment).
- AI-3 (`scope: task`): carry to S-C — BLG-sess-pro-3 (retired `atom_id`
  horizon; interacts with D-5 identifier stability and journal horizon); KM
  rename historical-id horizon (HCD Q2).

## Project-Wide Findings
- [x] BLG-new-1 · [medium] · docent-explain §7d declares token-validation
  auditable before this session created the carrier, and without the
  consistency-not-authentication bound · why: audits may over-trust a
  consistency check as authentication · **DISMISS (operator, 2026-12-05)** —
  resolved in-session: the carrier (journal event) and the bounded-honesty
  wording ship in this annex (§7); `docent-explain` text untouched, mirroring
  the S-A BLG-new-1 disposition; no backlog entry (AI-2 closed by landing).

## Backlog visibility
BLG-sess-pro-1 **resolved** (D-2) · BLG-sess-pro-3 open (S-C, carried AI-3) ·
BLG-sess-pro-2 open (WIP item 7, boundary touched D-6) · BLG-sess-tec-1/tec-2
deferred (unchanged) · BLG-sess-doc-1 · BLG-sess-doc-2 (S-C) ·
BLG-sess-ret-1 · BLG-sess-exp-1 — unchanged this session.
