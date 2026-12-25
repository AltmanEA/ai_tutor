# WIP

## Technician (Лаборант) spec track (opened 2026-12-09)

1. [x] Readiness consilium `sess-technician-spec-readiness` (Moderate) —
      done 2026-12-09: resolved (operator rulings recorded); composition
      shell + two-tier enforcement ruling; journal-model consilium confirmed
      as sole
      pre-drafting gate (item 2 below), step-context narrowed to pre-landing
      (item 3 below), task-attribution dropped to post-landing BLG (item 6
      below); consensus
      `sessions/sess-technician-spec-readiness/consensus-doc.md`
2. [x] Prerequisite consilium `sess-technician-journal-model` — done
      2026-12-09: resolved; CJ/SAJ/CRJ substrate map + non-overlap and
      double-enumeration, three-way input-depth rule with per-dropped
      `{id, rule-id}`, four registered namespaces, scope/atomicity/chain and
      bundle-upgrade postures, persistent per-scope CJ chain with anchor
      rotation, no annex change, step-context absorbed; consensus
      `sessions/sess-technician-journal-model/consensus-doc.md`
3. [x] `sess-technician-step-context` — absorbed into the landing per
      consensus `sess-technician-journal-model` §6; discard-trace shape fixed
      there (per-dropped `{dropped-id, applying-rule-id}`, identifiers only,
      magnitudes deferred); no separate consilium
4. [x] Landing consilium `sess-technician-spec`: compose
      `technician-contract` 0.1.0 — scope, pointer discipline over the three
      annexes (+ `calibration-telemetry`, `professor-vocabulary`), component
      shell/function inventory, invocation contract, no-own-authority,
      two-tier enforcement ruling (runtime gates + residuals by pointer),
      journal model/lifecycle (consensus `sess-technician-journal-model`),
      discard-trace shape absorbed from item 3, two-channel audit output
      (in-process closed-enum), version-check failure posture, boundary
      litmus;
      calibration adaptation by pointer
      only (AI-2 gradualness item untouched); land via Documentation Worker
      after operator approve —
      done 2026-12-09: 8-chapter composition shell `technician-contract`
      0.1.0 landed (Status draft); operator decisions: named §8 residual for
      refusal-journal completeness (3-vs-1), rejection-side-durable torn
      refusals, §2 landed-owners-only table (consensuses = inline provenance,
      not norm carriers); verbatim anti-slippage trio landed; no annex
      edited; consensus `sessions/sess-technician-spec/consensus-doc.md`
5. [x] Post-landing sync: `learning-process` §4 pointer to
      `technician-contract` (minor bump), `docs/guide/progress` /
      `docs/guide/material-authoring` pin check, manifest regen by the
      Documentation Worker; one atomic commit per logical update —
      done 2026-12-09: sixth composition-shell pointer added to
      `learning-process` §4 (0.13.0); guides re-pinned (progress 0.1.3,
      material-authoring 0.1.1, exam 0.4.4, principles 0.7.7 — addendum
      covers exam/principles pins the bump made stale, operator-approved);
      all four guide-stale advisories closed (baseline low findings
      7 -> 5)
6. [x] Post-landing BLG-sess-tec-2 disposition: minor extension of the
      `[provisional]` delegatable list in `assistant-contract` §7 and the
      xref bump (not a prerequisite consilium;
      `sess-technician-task-attribution` dropped) —
      done 2026-12-09: `assistant-contract` 0.2.0 §7 formal criterion
      (computation vs choice; atom selection delegatable as deterministic
      selection, pedagogical choice stays Docent per `technician-contract`
      §3), `[provisional]` retired, Technician-side list extended by
      pointer to the `technician-contract` §3 inventory; xref sync
      (technician-contract 0.1.1, technician-write-gates 0.1.1,
      guide-progress 0.1.4 re-pin); backlog entry resolved

## Technician implementation track (opened 2026-12-09, post-spec)

depends-on: technician-contract 0.1.1 landed (spec-complete), sess-technician-journal-model consensus (CJ/SAJ/CRJ architecture), sess-technician-spec-readiness (composition shell)

Plan: canonical session prefix `sess-tec-impl-*`. All decisions below are system components (storage, hash, formula, identity); they MUST pass Council decision before any code is written, per the boundary litmus in Session conventions.

1. [x] Decision consilium `sess-technician-impl-decisions` (Medium) — prerequisite decision block that MUST land before any implementation code:
      - Storage backend ADR (JSON file-per-student / SQLite / other) with rationale and migration path
      - Hash function canonisation for CJ chain, input-hash, evidence-version checksum (operator ratify: SHA-256 default)
      - Decay formula placeholder canonisation (config-driven formula string; operator chooses power-law default parameters or defers exact formula to post-pilot, but a placeholder MUST be chosen to unblock Phase 4)
      - Technician JSON stdin/stdout schema formalisation (operator ratify: required/optional fields, envelope shape)
      - `student_id` format (UUID v4 / ULID / course-scoped string; max length; validation regex)
      - Resolution on per-course vs per-Learning-Project bundle shipping (landing obligation from `technician-contract` §8, open question from readiness D2)
      - No spec text changes expected; deliverable is ADR doc + JSON schema files as implementation artifacts (outside Documenter scope, per `AGENTS.md` §1.6); operator approve unlocks Phase 0 —
      done 2026-12-09: Resolved (4 roles, 1 discussion round; all support; HCD conditions bound);
      six decisions landed: SQLite(WAL, synchronous=FULL)/JSON-fallback with env probe + entry-format
      parity + replay-walk gate; SHA-256 + RFC-8785-style canon + domain-separation tags + canon_version
      in format-version pair; declarative closed-enum decay placeholder (zero literals, digest-addressed
      config); two-envelope JSON schema (tec.in.v1/tec.out.v1, additionalProperties:false, disjoint
      exit table 0-6, professor channel in-process, idempotent replay = own CJ entry with replay-of);
      UUID v4 student_id (no-composition rule, ULID rejected, triage operator-owned out-of-bundle);
      per-Learning-Project bundle from pinned per-course artifacts + build manifest with ladder-depth
      assertion; OQs resolved: local disk / one course (purge = truncate) / anchor-following via tooling;
      deliverables generated under `technician-impl-decisions/` (ADR.md + 3 schema files + decay
      placeholder config); operator approve given; Phase 0 unlocked; consensus
      `sessions/sess-technician-impl-decisions/consensus-doc.md`
2. [x] Phase 0 — Infrastructure: `pyproject.toml` / setup, CLI entry point (JSON stdin/stdout + exit code), config loader (all magnitudes externalised), abstract storage interface + JSON-filestore adapter (placeholder), format-version check —
      done 2026-12-09: Implementation Worker cycle (1 iteration, 115/115 tests green in both
      worktree and main tree); package `technician/` landed (canon.py RFC-8785-style canon +
      domain tags + chain_hash; envelope.py hand-rolled tec.in.v1/tec.out.v1 validators;
      config.py loader with ConfigError; storage.py StorageBackend ABC + JsonFilestoreBackend
      temp→fsync→replace + flock, SqliteBackend stub, probe_environment 3-check; cli.py
      EXIT_CODE_TABLE 0–6 with stubs 1/3/4/5→6, stateless stdin/stdout echo path, zero
      tracebacks; version.py FORMAT_VERSION pair + FormatVersionError observed-vs-required);
      golden vectors in canon-v1.json filled with real SHA-256 digests (AC #14, conformance
      test now active); pyproject.toml metadata-only; cycle artifacts archived under
      sessions/sess-technician-impl-phase0/impl-run-2026-12-09T15-00-01/
3. [x] Phase 1 — Material validator: parser/validator per `material-format` §1–§6, two-level error detection, CJ entry on invocation, parser tests —
      done 2026-12-10: Implementation Worker cycle (1 iteration, 180/180 tests green in both
      worktree and main tree); `technician/material.py` landed (940 lines: hand-rolled YAML
      frontmatter parser, atom decomposition with definition/example/assignment types, fenced
      code inertness + inline masking, scoped-bold term extraction, flat brace-link grammar with
      Unicode targets, per-file syntax diagnostics + cross-file semantic validation with
      full-course name index, morphological-base resolution via casefold, self-link and
      refines/extends cardinality checks, content_digest via INPUT_HASH_TAG over structural
      fields only); `tests/test_tec_material.py` landed (724 lines, 65 tests, 13 classes);
      orchestrator fixed 8 test-fixture defects (helper kwarg, double topic, line number,
      nested→flat tuple, 3× bold terms, ghost relocation); cycle artifacts archived under
      sessions/sess-technician-impl-phase1/impl-run-2026-12-09T23-07-01/
4. [x] Phase 2 — Write-gates + SAJ: step announcement handler, five-predicate gate chain, CJ append-only writer (hash chain), SAJ entries per `technician-write-gates` §8, gate fixture tests —
       done 2026-12-22: Implementation Worker cycle (1 iteration, 242/242 tests green in both
       worktree and main tree; operator approved Variant A library-only, no CLI wiring — exit-code
       dispatch codes 1/4/5 ride with Phase 6); `technician/journal.py` landed (274 lines:
       ScopeStore per-scope artifact store over JsonFilestoreBackend — cj/saj/store/announcements
       JSONL + scope.json marker, CjChain verify-before-append fail-closed with chain_hash under
       CJ_ENTRY_TAG, ChainIntegrityError internal signal, closed CJ_KINDS/SAJ_KINDS);
       `technician/gates.py` landed (540 lines: announce_step with purpose-flag closed enum +
       never-reused step_ids + SAJ announced-scope/flagged-announcement, append_token P1–P5
       chain (open-step, strict monotonic latest-announcement, purpose exclusion, shared
       _check_retention default-deny, count-once/duplicate/over-capacity/retired-item backed
       by accepted CJ entries — orphans never countable), whole-or-none accept path store-then-CJ
       resolving torn cases toward rejection, idempotent replay with replay_of pointer,
       scope-mismatch refused-invocation CJ exit-class 4, EXIT_CLASS 0/1/4/5);
       `tests/test_tec_gates.py` landed (1268 lines, 62 tests, 13 classes); orchestrator fixed
       7 test-fixture defects + 1 implementation defect at diff review (duplicated duplicate-check
       block; capacity guard now counts distinct identities — replay must not consume a slot,
       regression test added); leak-probe confirmed AC#7 hash-vs-value scan non-vacuous;
       cycle artifacts under sessions/sess-technician-impl-phase2/impl-run-2026-12-22T20-45-37-0/
5. [x] Phase 3 — Read-path: mastery picture pure functions (in-memory compute), version_token derivation + validation (SHA-256 placeholder), cache (memory-only placeholder), fresh re-read recovery (state machine: validated → stale → re-read → abort), read-path tests —
       done 2026-12-22: Implementation Worker cycle (1 iteration, 285/285 tests green in both
       worktree and main tree; operator approved Variant A library-only, no CLI wiring — tec.read.*
       dispatch rides with Phase 6; operator approved journal.py whitelist limited to the SAJ_KINDS
       extension + test_tec_gates.py frozen-pin line); `technician/readpath.py` landed (755 lines:
       derive_version_token pure derivation — three derivations never collapsed, EVIDENCE_CHECKSUM_TAG
       per-sense checksum / INPUT_HASH_TAG picture input-hash over {levels, backed token identities,
       km structural projection src/dst/rel-only + alias map} / version_token {input_hash, latest
       accepted-append step_id}, orphan rows never countable; read_picture state machine —
       verify-before-serving fail-closed exit 5, validated/one-silent-fresh-re-read (BOTH SAJ
       token-stale+fresh-reread entries per operator ruling 2026-12-05)/ordinary step abort exit 1
       zero evidence growth, pair-strict stale-vs-fabricated discriminator; PictureCache memory-only
       keyed by input-hash never outranking re-derivation; SAJ version-token-resolution entries on
       the existing closed field set, context/reason_code distinguished only, tec.read.* codes +
       EXIT_CLASS 0/1/5, journaling best-effort fail-closed); `technician/journal.py` SAJ_KINDS
       extended by "version-token-resolution" (approved one-line); `tests/test_tec_readpath.py`
       landed (43 tests, 12 classes: surface, enum extension, derivations, purity/name-only-edit/
       alias no-retro-edit, neutrality, state machine, cache hit/miss/poison, chain fail-closed,
       hash-vs-value scan, zero-write growth, walks); orchestrator fixed 2 test-fixture defects
       (truncate tamper left a verifying prefix — Phase-2 fixture precedent; canon-escaped Cyrillic
       containment — parsed-value walk precedent) + 1 mechanical pin (test_tec_gates SAJ_KINDS);
       leak-probe confirmed AC#8 scan non-vacuous on SAJ vtr bodies; cycle artifacts under
       sessions/sess-technician-impl-phase3/impl-run-2026-12-22T22-15-00-0/
6. [x] Phase 4 — Retention engine: config-driven fold computation (placeholder formula from ADR), verified-success reset with cross-item independence guard, retirement lifecycle and purge trigger (Professor-authenticated flag), namespace map 4-phase lookup placeholder, fold determinism tests —
       done 2026-12-23: Implementation Worker cycle (1 iteration, 344/344 tests green in both
       worktree and main tree; operator approved Variant A library-only, no CLI wiring — lifecycle
       dispatch rides with Phase 6; operator approved reuse of registered tec.write.*/tec.read.*
       namespaces, no new allocation; operator approved journal.py whitelist limited to the
       SAJ_KINDS "purge-event" extension + mechanical frozen-pin lines in test_tec_gates.py AND
       test_tec_readpath.py — second pin discovered mid-cycle, same mechanical-consequence class);
       `technician/retention.py` landed (822 lines: FORMULAS closed enum power_law_v1 no-eval
       template, RETENTION_TRIGGERS course-end/lesson-boundary; config_checksum digest addressing
       via canon domain tag; validate_config default-deny enforcing the three §7 contract bounds
       — failure-cluster ≥2, practice-switch ≥2, spacing ≥1 — as the only permitted integer
       constants, all calibration magnitudes config-only per ADR D3 zero-literals, digit-safe
       constant ladder builds structural non-calibration magnitudes, source-scan test pins the
       posture; compute_levels pure deterministic fold — backedness via INPUT_HASH_TAG row
       identities + accepted CJ computation entries, orphan rows never countable, count-once
       collapse, capped diminishing refresh under first-fold ceiling, §3 verified-success reset
       with cross-item guard derived purely from stored item_id history, §4 failure-cluster
       decrement at scan, lazy power-law decay at read only with t_ref=None auditor pinning and
       monotone decay, fail-closed chain exit 5; refresh_counters observable projection of the
       reset rule; schedule_sense_retirement/execute_purge — Professor-authenticated-only,
       refusals with zero fs growth, course-end once-per-scope whole-substrate destruction,
       lesson-boundary destroys scheduled senses only and RECURS (orchestrator-fixed spec
       deviation: Code Author blocked all post-any-purge acts; §5 lifecycle requires recurring
       boundary purges — once-only attaches to course-end only, behavior-probed), exactly one
       five-field purge-event SAJ entry retention_class course, purged count in result state
       never journal; retirement_status derived from retention-owned retirement.jsonl only;
       NamespaceMap 4-phase lookup with self-contained registration-only is_live gate decision
       per §6 phase 4, purged-zero shape indistinguishability); `technician/journal.py` SAJ_KINDS
       extended by "purge-event" (approved one-line); `tests/test_tec_retention.py` landed (1327
       lines, 59 tests, 13 classes incl. determinism/purity, zero-literals source scan, reset+
       guard, failure cluster, lazy decay, lifecycle, purge journaling, 4-phase map,
       indistinguishability, gated-flow integration); orchestrator fixed 2 test-fixture defects
       (LazyDecayTest called the no-arg _base_config with kwargs instead of the oracle's own
       make_config seam) + 1 implementation defect (purge guard over-block, above) + 2 mechanical
       pin lines; oracle sha256 sealed before Code Author and verified unchanged at diff review;
       leak-probe confirmed AC#10 non-vacuous (injected 6th field + leaked value fails both the
       field-set and parsed-value-scan assertions); cycle artifacts under
       sessions/sess-technician-impl-phase4/impl-run-2026-12-23T07-15-05-0/
7. [x] Phase 5 — Professor vocabulary load-gate: per-course enum loader (cap 6), load-time certification gate (structure-visible + banned-term), `out_of_enum` reject code, acceptance/rejection tests —
       done 2026-12-23: Implementation Worker cycle (1 iteration, 393/393 tests green in both
       worktree and main tree; operator approved whitelist 2 new files + the three standing
       decisions: Variant A library-only with dispatch deferring to Phase 6, out_of_enum rides
       tec.write.out-of-enum, lexicon/feature-list config-supplied zero-literals posture, ledger
       returned in state + persisted to vocab-owned vocab_ledger.jsonl with SAJ integration
       deferring to Phase 6); `technician/vocabulary.py` landed (677 lines: VOCAB_CODES closed
       eleven-code enum + EXIT_CLASS total over it, _ENUM_CAP = 6 the single contract-normative
       constant per §2 with the AC#12 digit-scan posture {0,1,2}; load_vocabulary per-value §3
       gate — banned-term check FIRST then structure-feature reference, identical criterion for
       both producer domains, per-value warning records, whole-enum refusal only on structural
       emptiness, all-decisions-before-writes atomicity so every refusal leaves zero filesystem
       growth; closed four-field certification ledger {enum_value, criterion_ref, timestamp,
       revision_ref} provenance for load-time/append/revise accepts; append_vocab_value in-run
       append-only per §5 — free slot certifies and journals, already-present no-op accept with
       zero ledger growth, cap overflow self-contained tec.write.out-of-enum, uncertified
       refuse tec.write.vocab-not-certified; revise_vocab_enum between-run reactivation ONLY
       post course-end purge with full re-certification, no grandfathering, wholesale
       replacement, provenance re-emission into the surviving ledger; is_in_enum self-contained
       membership over the stored live enum only — decided with no ledger lookup per §5,
       out-of-enum reject observable on pure query; enum dies lazily with the course-end purge
       (§6, purge-event timestamp vs generation stamp) while the ledger survives byte-intact
       with the journal horizon; validate_glossary default-deny + check_inertness pure §4
       structural audit; per-course isolation per §2 — course-stamped enum rows, foreign-course
       generations preserved verbatim through each course's rewrite); `tests/test_tec_vocab.py`
       landed (1217 lines, 49 tests, 11 classes incl. cap, per-value certification order,
       emptiness, provenance/ledger closed schema, authentication incl. truthy non-True,
       append/membership, evolution lifecycle, inertness, shape validity, determinism/
       statelessness, zero-literals source scan, token-match semantics substring non-match +
       Cyrillic); orchestrator fixed 3 test-fixture defects at author sites (separator-hit
       definitions carried a different token than the banned term; Cyrillic clean definition
       unsatisfiable against the English feature list; no-grandfathering probe word not a whole
       token; + AC#10 store.jsonl snapshot bracketing — the test's own execute_purge makes
       retention rewrite store.jsonl, frozen Phase-4 behavior) and 2 implementation defects
       (course_id ignored — global enum leaked across courses, §2; post-purge load_vocabulary
       created a fresh enum bypassing the revision channel, §5 — both behavior-probed after
       fix); oracle sha256 sealed before Code Author (re-sealed after each adjudicated test
       correction, final 85cd5c08…); leak-probe confirmed ledger closed-schema pin non-vacuous
       (injected 6th ledger field fails the pin); cycle artifacts under
       sessions/sess-technician-impl-phase5/impl-run-2026-12-23T08-14-49-0/
8. [x] Phase 6 — Journals (consolidation): CJ persistent chain (per student-scope, file-based per ADR), SAJ full implementation, CRJ for correction rounds (if material-authoring active), chain verification (anchor rotation, verify-before-append), journal integrity tests —
       6a done 2026-12-23: Implementation Worker cycle split per operator directive into two
       file-scoped Code Author parts (journal.py, then vocabulary.py) after the single-pass
       author hit context compaction; 427/427 tests green in both trees; operator pre-approved
       two sequential cycles (6a/6b), CRJ deferral (no correction-round producer in material
       layer), whitelist as proposed; `technician/journal.py` landed rotation substrate
       (596 lines: sealed segments cj-segment-<n>.jsonl verbatim temp->fsync->replace never
       rewritten, rotation writes chain-verification genesis + rotation-anchor chained entry
       carrying the sealed head in prev_segment_head, fail-closed rotate over broken chain
       returns False with every file byte-unchanged, cross-rotation head-based continuity with
       ordinal-gap/missing-predecessor/empty-predecessor fail-closed, plain chains verify
       standalone exactly as before, should_rotate pure query — None ceiling no signal, bool
       rejected, equality does not trip, rotate_chain seam returns bool never raises via
       restore-in-finally clock hook, zero compiled-in magnitudes AC-R5 scan green, frozen
       public surface additions only); `technician/vocabulary.py` gained CJ dispositions
       (804 lines: every accepted load/append/revise incl. already-present no-op appends exactly
       one computation entry on the gates-identical ten-field closed body, step_id unresolved,
       identifiers ride only inside the INPUT_HASH_TAG pre-image — hash-vs-value scan walks
       parsed values, every refusal exactly one refused-invocation entry with its own namespaced
       code, best-effort never-raises gates posture, zero filesystem growth invariant preserved
       on vocab-owned artifacts, SAJ byte-unchanged AC-V5, no new SAJ kind — Phase 5 deferral
       closed via D-6a-1: contract §6 substrate table closes SAJ classes, vocabulary ledger
       consumer-direction already satisfied by Phase 5 purge-survival); `tests/
       test_tec_journal_integrity.py` landed (34 tests, 10 classes: anchor shape, continuous
       verification with non-vacuous tamper/delete/gap fail-closed, closed special-entry body
       sets with ADR D2 recomputation, should_rotate posture, per-act exactly-one dispositions,
       disposition pairing, hash-vs-value, SAJ absence, frozen-surface regressions, zero-literals
       scans); orchestrator adjudicated 6 oracle fixture defects (two linkage-key whole-dict
       equality contradictions, three cold-created-cj.jsonl listing pins incl. one found by
       probe in AuthenticationTest, one import-ordering class-identity ERROR resolved by dynamic
       class resolution — pins preserved, zero real implementation defects this cycle) and ran
       8 behavior probes beyond the oracle (pure-query zero-growth, no-op disposition, empty
       rotate, segment delete/gap fail-closed at walk level, gates-append/replay/second-rotation
       after rotation, should_rotate posture) plus a leak probe (real enum value injected into
       accept body fails 4 AC-V3/V1 pins, restored green); oracle re-sealed after each
       adjudicated correction (final integrity 17e12b4b…, vocab afd26024…); cycle artifacts under
       sessions/sess-technician-impl-phase6a/impl-run-2026-12-23T12-00-00-6a/.
       6b done 2026-12-23: Implementation Worker cycle `sess-technician-impl-phase6b/
       impl-run-2026-12-23T10-58-15-6b`, 1 iteration, operator-approved scope ruling BEFORE
       the cycle — stdin CLI covers step-lifecycle only (echo live + announce/append/read-path
       picture/version_token over one student-scope, contract §4 contour f(data, step_id,
       parameters)); purge/vocabulary/retention-fold/config stay in-process API per operator
       ruling (tec-in-v1 data admits strings/pointer objects only — arrays/bools/nested
       content unrepresentable; contract §5 no purge authority on the agent path; contract
       §7 professor channel in-process off the agent-output path; routing them would need an
       envelope-schema change = a contract edit outside an implementation cycle); data_dir via
       --data-dir argv flag operator-ruled (main(argv=None) defaults sys.argv[1:], malformed
       argv fail-closes to None); `technician/cli.py` (+221/-42: EXIT_CODE_TABLE un-stubbed to
       the ADR D4 identity table k->k frozen shape preserved, generic class codes on 1/3/4/5
       while precise per-call codes ride the library result; _dispatch on data["operation"]
       closed enum — unknown op or store-op without --data-dir fails closed exit 6 with NO
       ScopeStore constructed and zero writes anywhere; trusted-boundary typed parsing
       declared_token_count digit-string->int / feedback_delivered "true"->bool per D-6b-2
       since the envelope schema admits no numbers/bools; process exit forwarded verbatim
       from the library exit_class, derive_version_token accept dict resolved via
       readpath.EXIT_CLASS; journal_ref.entry_hash = library CJ hash when 64-hex else
       identifier-only INPUT_HASH_TAG digest — hash-vs-value preserved; echo path byte-
       compatible, still constructs no store and writes nothing, all Phase-0 CLI tests green
       without edits); oracle `tests/test_tec_cli_dispatch.py` landed (16 tests, 7 classes:
       announce/append dispatch with on-disk CJ pins, gate reject exit 1 not 6 with
       store byte-unchanged, read-path picture/version_token exit 0, tampered chain exit 5
       chain-verify-failed, table identity, unknown-op, missing-data-dir zero-write sweep,
       no-traceback across all five outcome families; sealed 151c931d…), `tests/test_tec_cli.py`
       pre-declared mechanical update (CliStubbedExitCodesTest stub assertion -> AC-C4 identity,
       docstring corrected, sealed ead3aa4f…); Code Author suspect-claim adjudicated by the
       orchestrator as a REAL latent defect outside the whitelist — envelope.py
       NAMESPACED_CODE_RE admits [a-z0-9_.] without hyphen yet every landed-library rejection
       code carries hyphens (validate_output rejects tec.read.chain-verify-failed,
       tec.write.checksum-over-capacity, …), and the sealed tec-out-v1.schema.json carries the
       IDENTICAL regex, so the defect predates the libraries and was never observed in Phase 0
       because only tec.write.accepted ever traversed the output validator; Code Author's
       bypass (forward precise library code verbatim, inline structural checks: status enum,
       non-empty str code, 64-hex regex, collapse-to-6 otherwise) accepted — no sealed test
       demands hyphen rejection and the oracle demands verbatim forwarding; **operator
       escalation: envelope.py + schemas hyphen fix belongs to a future cycle**; Test Runner
       verbatim 27/27 target + 427/427 regression exit 0; Analyst Level 0 pass; orchestrator
       behavior probes 13/13 beyond the oracle (echo result stable; FOREIGN SCOPE -> EXIT 4 —
       the oracle gap closed by probe; cold-store reads no-crash; non-digit count typed None
       then library gate reject then fresh announce accepts; strict feedback bool parse;
       unknown flag ignored, --data-dir without value fail-closed 6, path-with-space; reject
       64-hex identity hash; single compact JSON line; accepted append carries the library CJ
       head hash — two initial probe failures were probe bugs, zero implementation defects);
       path gate PASS 3 paths, Tier-2 clean, all ten other technician/*.py byte-identical
       (frozen surfaces untouched), merged byte-identity verified, main-tree 427/427; CRJ
       deferral stands (no correction-round producer in material layer)
9. [ ] Phase 7 — Telemetry (post-pilot): on-demand signal derivation (`failure-run-length`, `decay-crossing-rate`), aggregate layer (cross-student, course-bound), firewall (on-demand recomputation, zero write on read path). BLOCKER: requires first pilot course runs producing real step evidence tokens; re-evaluate at post-pilot stage per "Post-pilot calibration validation" block
10. [x] Operator-escalated defect (from Phase 6b diff review): `envelope.py` `NAMESPACED_CODE_RE` admits `[a-z0-9_.]` without hyphen while every landed-library rejection code carries hyphens, and the sealed `tec-out-v1.schema.json` carries the identical regex — validate_output rejects precise library codes (CLI bypass accepted in 6b: verbatim forwarding + inline structural checks). Fix belongs to a future cycle: hyphen admitted in both the envelope regex and the sealed schema, regression test that every library rejection code traverses `validate_output` — unblocks retiring the CLI bypass —
        done 2026-12-23: Implementation Worker cycle `sess-technician-impl-envelope-hyphen/impl-run-2026-12-23T15-30-1` (1 iteration, 470/470 tests green in both trees; operator approved sealed-schema edit in chat before cycle); `envelope.py` tail class `[a-z0-9_.-]` (prefix alternation + anchors untouched); BOTH sealed schemas carry the identical hyphen-admitting pattern (`tec-out-v1` both occurrences, `tec-in-v1` `$defs.namespace_code_regex`), JSON-valid; `cli.py::_forward` bypass RETIRED — assembled envelope now traverses `validate_output`, errors collapse to exit 6 catch-all shape (forwarding rules AC-C1..C3 preserved verbatim, dead `import re` dropped); `tests/test_tec_envelope_hyphen.py` oracle landed (22 tests: all 43 dynamically-collected library codes traverse validate_output clean, non-vacuity + landmark-code pins, AC-4 accept/reject matrix, sealed-schema pattern-agreement pins, CLI no-bypass sweep + `_forward` seam contract); orchestrator adjudicated 1 oracle fixture defect (CliNoBypassPinTest sample 1 expected exit 6 for a valid hyphen code — contradicted AC-6 verbatim forwarding and sibling tests; corrected to exit 5, sweep assertion retained); baseline 10 FAILED pre-fix (anti-reversed-TDD); path-gate PASS 5 paths, sealed Phase-0..6b test files byte-untouched; cycle artifacts under sessions/sess-technician-impl-envelope-hyphen/impl-run-2026-12-23T15-30-1/

## Pilot course creation (Mode B, English source; opened 2026-12-23)

depends-on: Technician Phases 0-6b + envelope-hyphen fix (landed 2026-12-23)

Operator rulings this session: (a) pilot runs WITHOUT exam — BLG-sess-exp-1
pre-pilot gate (hint-leak corpus, sanitization red-team, depth-audit, exam
`required_before_pilot` numeric slots) not applicable to this pilot, stays
open for the future exam-bearing pilot; (b) operator-only actions (vocabulary
load/append/revise, purge, retention-fold/config) run via in-process API per
Phase 6b ruling; CLI wiring for them DEFERRED — contract edit required
(tec.in.v1 array support + Professor-auth expression) and actions are
rare (per-course), per Maximum simplicity.

1. [x] Pre-pilot config artifacts (operator): pilot store directory layout,
       decay placeholder config values (ADR D3 declarative closed-enum),
       calibration starting values (familiarity 0.7 / N 3 / spacing 2 per
       `technician-retention-dynamics` §7), retention audit-window horizon
       config (non-null before pilot, per BLG note) —
       done 2026-12-23 (operator decision: pilot = standalone git repo as
       Learning-Project bundle per ADR D6, `~/projects/pilot-course/`,
       skeleton commit f6f8274): materials/ + config/pilot.json (baseline
       0.7/3/2 landed; decay_rate 0.1 / refresh 3 / clamp false / audit
       window 30d PROPOSED, operator ratify at pilot start) +
       vocabulary/course-input.json (empty by design) + source/ + README
       (student + operator runbook); store/ gitignored; student registry
       operator-owned (gitignored, ADR D5); sample-topic files pass
       course-wide Technician validation. Operator ratified PROPOSED config
       values at defaults 2026-12-23; vocabulary enum drafted (6 values from
       the pitfall inventory, commit 481cb27) and certified through the real
       load_vocabulary gate (all accepted, zero warnings; negative probes
       non-vacuous). REMAINING: Professor attestation at load; start Mode B
       authoring batches.
2. [ ] Professor vocabulary load for the course (per-course enum, cap 6,
       load-time certification gate) via in-process API —
       input artifact drafted and gate-certified 2026-12-23
       (`vocabulary/course-input.json`, all 6 values accepted by
       `load_vocabulary` on a scratch store, zero warnings); REMAINING: the
       authenticated load into the real pilot store at course start
       (Professor channel, one act per run; re-load refuses — append-only)
3. [ ] Run the pilot: Mode B authoring (Assistant derives atoms from EN
       source through ordinary structured input spec; Technician validated
       write path, three-stage verification flow per
       `material-authoring-modes` §2.1), course-wide check set, Course
       Completion Checkpoint
4. [ ] Post-pilot: feed real step evidence tokens to "Post-pilot calibration
       validation" items 1-4; re-evaluate Phase 7 telemetry; verify
       course-boundary reset behavior (carried Q1c)
5. [ ] Deferred improvement: CLI wiring for vocabulary/purge/retention-fold
       (needs contract cycle: tec.in.v1 array support + auth channel on
       operator path only, contract §5 preserved)

## Pilot probe remediation (from pilot-001 Mode B trial, opened 2026-12-24)

depends-on: pilot-course trial batch `batch-01` reviewed (session
`ses_d5c724f0`, `~/projects/pilot-course`); Professor rulings 2026-12-24 —
translation-to-Russian is a SEPARATE task outside ai_tutor scope, not
tracked here.

Findings driving this task: (F1) core defect — `_extract_links` scans
marker atoms (`Example/Assignment`) without masking fenced code, violating
`material-format` §3 fenced-inertness; the Assistant worked around it by
gluing `(){` in example code, silently degrading approved material.
(F2) protocol gap — `assistant-contract` §3 knows only mid-batch
clarification; `material-authoring-modes` §2.5 surface is fully post-hoc,
so term selection, atom set (incl. pedagogically invented atoms),
requires-topology and segment structure were all Assistant decisions
before the single interaction point. (F3) the invented-term proposals are
buried in summary prose, not a named approval-surface section.

1. [x] Core fix (implementation cycle, no spec change — code diverges from
       `material-format` §3): `_extract_links` masks fenced blocks in the
       marker-atom path; strengthen `test_fenced_block_contents_are_inert`
       into a negative probe (`function X() {` inside a marker-atom fence →
       no `mat.link.malformed`); re-run batch-01 draft with the `(){`
       glue removed — 0 diagnostics
2. [x] Council session `sess-modeb-negotiation` (spec): stage-0
       "terminology & structure negotiation" in Mode B — before drafting
       atom bodies the Assistant submits a structured proposal (new-term
       table: term → atom type → source frequency → proposed requires;
       segment skeleton; atom inventory with invented atoms marked;
       contested items listed for Professor decision); Professor approves
       the term/structure skeleton, then drafting proceeds. Landings:
       `material-authoring-modes` §2 (stage-0), `assistant-contract` §3
       (pre-draft negotiation as second protocol request type) + §2
       (invented atoms are approval objects), and approval-surface section
       "Terms introduced/changed in this batch" placed before the
       disposition section (normative order of §2.5 preserved); land via
       Documentation Worker after operator approve, one atomic commit,
       guides re-pinned, manifest regen
3. [x] `pilot-course/AGENTS.md` (course repo, coordinated act per its rule
       4): add to the Mode B contour — format/parser workarounds that
       change approvable content (code style, line breaks, dropped atoms)
       and weak-spot resolutions are escalated to the Professor BEFORE
       applying, never patched silently; add the stage-0 step once item 2
       lands (interim wording optional per operator)
4. [ ] Superseded 2026-12-24 (operator deleted batch-01; RU translation
       produced in pilot-course `translations/ru/` + `glossary/` — the
       separate translation task, per Professor ruling). First batch is
       now built FORWARD through the new contour: Mode B per
       `pilot-course/AGENTS.md` 0.2.0 from `translations/ru/` (RU is the
       authoring source; EN snapshot stays provenance), starting with
       stage-0 proposal → Professor approval → drafting → validation →
       Reviewer logic-review → batch approval → submission path.
       Prerequisite: operator settles the translation/glossary work
       (uncommitted `glossary/source-en-ru.json`, untracked
       `translations/`, `glossary/PROMPT-glossary-session.md`).
       BLOCKER: the submission path does not exist — see task
       "Material batch-commit primitive" below; re-evaluate here when that
       task lands.

## Material batch-commit primitive (gap surfaced by pilot-001, opened 2026-12-24)

depends-on: operator Approve of the spec-audit finding (item 1, landed);
envelope transport ruling (item 2, landed 2026-12-24: option (c))

Finding (pilot agent report 2026-12-24, confirmed): the material write path
implements only Phase 1 checks (`parse_material`, `validate_files`); the
batch-commit primitive of `material-authoring-contract` §3 has no code.
Root cause is a planning gap, not an implementation defect: the
`technician-contract` §3 component-shell inventory has no row for material
batch commit, and the implementation-track phases were each labeled on an
inventory row or owning-annex behavior — the primitive was labeled nowhere.
The Phase 6 CRJ deferral masked the gap (circular: no CRJ producer because
no batch; no batch because deferred CRJ obviates). §4 (CRJ) and §5
(checkpoint trigger) are likewise unimplemented and blocked behind the
primitive. Gates P1–P5 (`gates.py`) are reusable only semantically
("additive over write-gates" per contract §2), not as the batch surface.

Plan: canonical session prefix `sess-tec-impl-batch-*`. Component decisions
pass Council before code, per the boundary litmus.

1. [x] Spec-audit (Council, short): confirm `technician-contract` §3 is the
       exhaustive inventory and is missing the material batch-commit row
       (proposed: "Material batch commit | Assistant → Assistant |
       `material-authoring-contract` §2–§3") and the §5 checkpoint-evaluation
       call point (Professor-invoked); if confirmed, minor bump of the
       inventory via Documentation Worker after operator Approve (one table
       edit + changelog + re-pin guides); Phase 6 "CRJ deferral stands"
       re-opened as an explicit deferred obligation, not a closure —
       done 2026-12-24: session `sess-tec-impl-batch-spec-audit` Resolved
       (3 Core roles, 1 round, all agree; consensus
       `sessions/sess-tec-impl-batch-spec-audit/consensus-doc.md`); gap
       confirmed as pointer-without-label spec defect; SUBJ-002 resolved by
       option (b) — checkpoint folded into the single row's label, Professor
       invocation rides the in-process authenticated channel (Phase 6b
       precedent; Security's option-(a) gate-bypass finding retracted);
       ladder question closed: FORMAT_VERSION is the envelope/data pair, not
       the spec version — spec bump adds no ladder rung; operator Approve
       given; `technician-contract` 0.1.1 → 0.2.0 landed via Documentation
       Worker: §3 row added (compound label §2 reuse / §3 primitive / §5
       checkpoint Professor-triggered), §2 pointer extended to
       `material-authoring-contract` §2–§6 (+ intro clause line), caller
       clause gained the in-process Professor-channel parenthetical; no
       guide pins technician-contract (re-pin n/a); CRJ defer re-opened as
       the obligation in item 3 below
2. [x] Decision consilium `sess-tec-impl-batch-decisions` (Medium) —
       decisions must land before code (precedent
       `sess-technician-impl-decisions`):
       - Batch transport: `tec.in.v1` admits strings/pointer objects only —
         an atom/file array is unrepresentable (same wall as Phase 6b
         vocabulary). Operator ruling among: (a) pointer-object to a
         staging artifact (check against the `material-authoring-contract` §2
         sole-write-boundary invariant); (b) envelope contract cycle
         (schema + arrays); (c) in-process API for material write (precedent:
         vocabulary/purge Phase 6b ruling)
       - CRJ carrier + lift of the Phase 6 defer (journal-model substrate
         already described, never landed); CRJ event inventory per
         `material-authoring-contract` §4 (submission / rejection /
         correction_round / batch_discarded / checkpoint_evaluation;
         payload counts-only, hash-vs-value scan applies)
       - Staging region layout and batch_id format; state machine
         `submitted`/`in-rounds`/`committed`/`discarded` with torn-partial
         commit structurally excluded (§3 state construction)
       - Auto-discard abandonment causes as config magnitudes (round cap,
         operational timeout, supersession, course abandoned; mode-B
         `renegotiation_cap_reached`)
       - Mode-B blocking provenance check at commit (core §4: source identity
         + foreign-link disposition per atom, refuse write when missing)
       - Checkpoint evaluation §5: deterministic idempotent predicate over
         committed state, recomputed per invocation, two-valued contract
         state, Professor-explicit trigger only
       — done 2026-12-24: session Resolved (4 roles support, 1 round +
       Architect adjudication; consensus
       `sessions/sess-tec-impl-batch-decisions/consensus-doc.md`; operator
       approve + rulings same day). Bindings for item 3: transport =
       in-process API option (c), pure library surface (`submit_batch`,
       `evaluate_checkpoint`), no CLI operation, no envelope/FORMAT_VERSION
       change; CRJ = per-course chain in a per-course authoring region
       (CjChain pattern, five closed `mat.*` kinds, counts-only enforced
       at append, no sixth `batch_committed` kind); rename-first ordering
       (directory rename = commit = system of record, CRJ append after,
       missing entry = audit gap never rollback — Ops CRJ-first minority
       overridden on the §6 non-overlap rule); layout
       `mat_staging/<batch_id>/` → atomic rename → `mat_committed/` /
       `mat_discarded/` (location = terminal state; in-flight `meta.json`
       only; batch_id UUID v4; supersession scope-keyed, ≤1 staged batch
       per course, no hash comparison; rename onto existing target refuses
       fail-closed; committed bytes per-batch dirs, never `store.jsonl`);
       auto-discard = lazy fail-soft sweep on every authoring-region-
       opening invocation incl. read-path, config keys
       `mat.batch.correction_round_cap` / `mat.batch.operational_timeout_seconds`
       / `mat.batch.renegotiation_cap` with `"pilot_placeholder"` sentinel
       (positive int or sentinel, batch.py-side validation), Assistant-
       triggered discard surfaces cause in the operation response; mode-B
       provenance blocking check at the pre-commit validation gate, whole-
       batch refusal, `mat.round.*` codes; checkpoint predicate recomputed
       per invocation from `mat_committed/*` structural facts via
       `material.py`, no cache/no independent storage, two-valued return,
       `batch_id` in `submit_batch` result; auth-failure code = dedicated
       `mat.round.checkpoint_unauthenticated` (operator tie-break of the
       2:2 split); course-end teardown reach to CRJ + `mat_*` trees is an
       implementation obligation (current `execute_purge` touches
       `store.jsonl` only — Ops F3); Professor-facing vocabulary appendix
       (rejected vs discarded + causes + committed-without-journal-entry
       concrete observable) bound into the ADR artifact
3. [x] Implementation Worker cycle(s) "material batch commit": new
       `technician/batch.py` (staging lifecycle + all-or-nothing commit over
       reused gate semantics); `journal.py` CRJ substrate (defer lifted per
       item 2 ruling — CRJ substrate + event inventory land SIMULTANEOUSLY
       with the primitive, per spec-audit consensus, capping the
       crash-and-replay ambiguity window); oracle tests per prior-phase
       precedent — torn-batch unreachable, auto-discard with
       cause-carrying `batch_discarded`, zero FS growth on refusal, CRJ
       payload counts-only (injected-text leak probe), replay-after-crash
       posture per §6 residual risk. Bound condition (spec-audit
       consensus): if the transport decision selects CLI envelope with
       arrays (a `tec.in.v1` schema change), a `FORMAT_VERSION` bump is
       mandatory in the same atomic changeset — done 2026-12-24: cycle
       `impl-run-2026-12-24T19-43-53-1` (roles qwen4-35b-a3b) GREEN
       iteration 1; decision block `sess-tec-impl-batch-decisions`
       realized verbatim — pure in-process API
       (`submit_batch`/`commit_batch`/`discard_batch`/
       `record_correction_round`/`sweep_abandoned`/`evaluate_checkpoint`),
       no CLI/envelope/FORMAT_VERSION change (bound condition not
       triggered); directory-location state with atomic rename +
       refuse-on-target-exists; CRJ per-course chain in `journal.py`
       (CrjChain over CjChain machinery, counts-only refuse-before-grow,
       closed five kinds, no commit event); dedicated
       `mat.round.checkpoint_unauthenticated` (operator tie-break);
       sentinel config `pilot_placeholder` (cap 3 / 604800s / reneg 2);
       fail-soft sweep; 52 new tests green, full suite 522 green.
       Recorded deviation: checkpoint CRJ records written plain (no hash
       linkage) to keep counts-only string leaves — tampered linkage still
       verifies False (fail-closed preserved).
 3a. [x] Follow-up wiring (outside cycle whitelist): piggyback
       `sweep_abandoned` onto ordinary Technician invocations touching the
       course authoring region (cli.py dispatch / gates entry points),
       fail-soft per SUBJ-004; authoring-region course-end teardown reach
       (CRJ chain + mat_* trees) per decision-block retention item —
       done 2026-12-24: cycle `impl-run-2026-12-24T22-14-15-1` GREEN
       iteration 1 (18 new tests, full suite 540 green). cli.py: optional
       `--authoring-dir` flag (sibling of `--data-dir` parse posture);
       store-class ops sweep fail-soft before the primary operation,
       no-flag path bit-identical. batch.py:
       `purge_authoring_region` (Professor-authenticated one-shot wholesale
       region destruction — course_abandoned event per staged batch before
       removal; codes `mat.round.purge-unauthenticated` /
       `mat.round.region-already-purged`; execute_purge one-shot precedent
       for the second call). Deviations recorded: Code Author corrected
       two of its OWN appended red-only/unsatisfiable test markers
       (role-boundary breach, operator-reviewable — original 52 tests
       byte-identical, diff additive-only); cosmetic: teardown generic
       except reuses the already-purged code for collateral faults.
 3b. [x] argv-flag coexistence: `--data-dir` and `--authoring-dir` are
       mutually exclusive by the mirrored parser posture (each returns
       None when the other flag is present) — the pilot's combined
       append+sweep call needs both; relaxation touches the pinned
       `_parse_data_dir` behavior (test-pinned), needs a decided posture
       (extend both parsers to skip-foreign tokens) via a small cycle —
       done 2026-12-25: cycle `impl-run-2026-12-25T00-05-00-1` GREEN
       iteration 1 (10 new tests, full suite 550 green). Decided posture
       (target-task binding): one shared strict scanner
       (`_scan_argv_flags`, closed recognized set) replaces the two
       positional mirrors — flags coexist in free order, each at most
       once immediately before its value; any unknown `--…` token,
       duplicate flag, missing/flag-in-value slot, or stray positional
       makes the WHOLE argv malformed -> BOTH parsers None (symmetric
       fail-closed contamination). Deliberate tightening vs the old
       `--data-dir` path: a positional stray after the value now
       poisons the argv (was silently tolerated); pinned red-first by
       the new tests, no existing caller depended on it. End-to-end
       combined-flag subprocess tests (primary + sweep in one call)
       green both orders.
4. [ ] Return to pilot: run the forward-built first batch through the real
       submission path (unblocks "Pilot probe remediation" item 4 and
       "Pilot course creation" item 3 submission step); remove the pilot
       agent's workaround need
       OPERATOR-RULE (2026-12-25, binding): the pilot run happens IN
        `~/projects/pilot-course/`. Agents of this repository treat that
        repo as READ-ONLY — never write into it, never run the
        batch/pilot there; at most read it for diagnostics and prepare
        runnable snippets for the operator to execute. AMENDMENT
        2026-12-25: the batch git-act (commit + reconcile after
        commit_batch) belongs to the PILOT agent (pilot AGENTS rule 7,
        see "Material publish/promotion gap" item 5); other git acts
        operator-owned. ai_tutor agents write into pilot-course only on
        an explicitly commissioned act (docs act 2026-12-25).

## Material publish/promotion gap (surfaced by pilot-001, opened 2026-12-25)

 depends-on: none (gap confirmed by operator report + code inspection
 2026-12-25); blocked behind this track: "Material batch-commit primitive"
 item 4 (the published-by path is the missing half of "return to pilot")

 Finding (pilot-001 2026-12-25, confirmed): after `commit_batch` the only
 copy of the batch lives in the authoring region
 (`pilot-course/.technician/mat_committed/<batch_id>/`), which the pilot
 bundle deliberately gitignores (ADR D6, приватное состояние Technician).
 `materials/` — the git-tracked course-materials folder of the
 Learning-Project bundle — is produced by NOTHING: the
 `technician-contract` §3 inventory has no publish/promotion row, and no
 annex norm makes committed bytes a Learning-Project artifact. The pilot
 Technician correctly reported "no function to publish to the materials
 folder" — the gap is a spec-level planning omission of the same class as
 the batch-commit gap (pointer-without-label / unmodeled behavior), not an
 implementation defect. Evidence: `mat_committed/d58c8732-…` present,
 `materials/` empty; checkpoint predicate reads `mat_committed/*` only.

 Plan: canonical session prefix `sess-tec-material-publish-*`. Component
 decisions pass Council before code, per the boundary litmus. No workaround
 (operator ruling 2026-12-25: обход не нужен).

 RESOLVED 2026-12-25: Council `sess-tec-material-publish-v2` Resolved
 (4 roles support; first run voided by operator — brief pre-cut options;
 v2 derived from operator requirements R1–R7). Consensus
 `sessions/sess-tec-material-publish-v2/consensus-doc.md`; operator
 rulings 1А–5: single-location canonical `materials/` (per-file atomic
 landing by the Technician inside the commit flow; `mat_committed/`
 retires; predicate rebinds to `materials/`), collision = refuse at
 submit + explicit supersession, git act = external flow executor with
 legal-transient + re-presented reconcile, slug rule = implementation
 (collision refusal contract-normative), «публикация» retired
 (зафиксировано vs закоммичено в git).

 1. [x] Council session (see RESOLVED note above) — done 2026-12-25
 2. [ ] Spec delta landing via Documentation Worker after operator Approve
        (Approve given in consensus session; one atomic commit):
        `material-authoring-contract` §3+§5, `material-format` collision
        norm, `technician-contract` provenance annotation (NO new
        inventory row), ADR D6 narrowing, guide re-pin + manifest
        regeneration — per consensus Landing obligations 1
 3. [x] Implementation Worker cycle: batch.py per-file landing + slug +
        collision/supersession gate, evaluate_checkpoint rebind to
        materials/, reconcile/re-presentation; oracle tests per batch.py
        precedent (no torn file, idempotent re-run, zero service bytes
        in git, collision refusal, re-presentation line) —
        done 2026-12-25: cycle `sess-tec-impl-batch-publish/
        impl-run-2026-12-25T13-49-41-1` GREEN iteration 1 (63 oracle tests
        new + full suite 613 green in both worktree and main tree; operator
        pre-cycle rulings: whitelist as proposed, git-less reconcile posture
        — manifest {slug: digest} + `reconcile_fixation` disk-close called
        by the flow executor after git commit, Technician never invokes git
        (R6); committed-batch home `mat_batches/<id>/` meta+manifest,
        `mat_committed/` retired — never created or read); `technician/
        batch.py` (per-file atomic landing temp-inside-materials + fsync +
        os.replace, keyword > sibling-of-region materials_dir derivation,
        within-batch duplicate-slug refuse, digest-based cross-batch
        collision gate `mat.round.collision` (identical bytes = not a
        collision), supersession closed enum refuse/replace in meta+manifest,
        commit sequence rename staging->mat_batches->landing->manifest->
        strip-bytes->fixation pending, idempotent completion re-run on
        pending, honest pending + crash-tail re-land in
        `reconcile_fixation`, whole-tree checkpoint rebind to materials/ +
        mode-B provenance over mat_batches, `pending_git_commit`
        re-presentation on every dict-shaped accepted result (refusals
        never carry it; sweep keeps list shape), purge NOT extended per D1
        residual); `technician/material.py` gained public `topic_filename`
        (NFKC -> strip -> casefold -> non-[word|-] runs -> '-' -> strip
        dashes -> '.md', Unicode-preserving, degenerate -> None — slug rule
        is implementation per material-format 0.3.0 §6, collision norm
        enforced at the gate); `tests/test_tec_batch_publish.py` oracle
        landed (63 tests, 11 classes; sealed before Code Author, final
        78bea1eb…); orchestrator mechanical rework of sealed
        test_tec_batch.py (mat_committed pins -> mat_batches+materials
        retarget, commit-on-fixed posture change accepted idempotent no-op,
        checkpoint fixture reads materials/, VALID_DOC_2 gained own topic —
        otherwise within-batch slug collision; 64 sealed tests stayed green
        byte-identical, 16 re-targeted); Code Author adjudicated 5 oracle
        fixture defects (3x sorted-order literal vs sorted() helper —
        codepoint в<т; 1x CRJ >=3 floor unreachable under the sealed no-commit-
        event posture -> >=2; 1x pending==1 asserted after a CLEAN reconcile
        that correctly closes -> checked on the open window + closed 0; all
        test-side, zero real implementation defects); orchestrator probes
        10/10 beyond the oracle (slug-collision across distinct topic
        strings A/B vs A B, crash-mid-landing whole-files + re-run
        completion + reconcile close, supersession end-to-end + manifest
        mode, re-presentation across all dict surfaces + refusal key
        absence, mat_committed decoy ignored + tamper/provenance flips,
        hostile-region reconcile never raises + no id leak, purge leaves
        materials/ intact per residual, identical-bytes re-land, sibling
        derivation, full-file CRJ leak scan + hex-only digests); path-gate
        PASS 4 paths, Tier-2 clean, git-execution scan clean (docstring
        provenance mentions only); cycle artifacts under
        sessions/sess-tec-impl-batch-publish/impl-run-2026-12-25T13-49-41-1/
 4. [x] Operator-owned pilot-repo follow (agent executes nothing in
        pilot-course; prepares snippets only): runbook lines, AGENTS.md
        rule re materials/, retirement line —
        done 2026-12-25: insertable snippets landed
        `sessions/sess-tec-material-publish-v2/pilot-followup-snippets.md`
        (README step-6 fixation block + D6 vocabulary; README «Что где
        лежит» materials/ + .technician/ rows; AGENTS.md rule 1 rewrite +
        rule 2b subtree list + API line gained reconcile_fixation;
        operator runbook — per-batch git commit then reconcile_fixation,
        pending_git_commit window check, retirement line per D1 residual;
        pilot-001 legacy mat_committed note). APPLIED 2026-12-25 BY
        OPERATOR REQUEST (pilot docs act commit 01048c6 in pilot-course:
        AGENTS.md 0.4.0 — rule 1 landing rewrite, rule 2b mat_batches/
        mat_committed-retired, NEW rule 7 batch git-act, API line
        reconcile_fixation; README step 6 + D6 vocabulary + inventory
        rows; .gitignore .technician/; plus 6983f18 skeleton samples
        removed, 5cd63ef glossary PROMPT tracked)
 5. [x] Return to pilot: ACCEPTED 2026-12-25 — pilot agent executed the
        batch git-act per pilot AGENTS rule 7 (pilot commit 803586a
        "materials: batch 8f8da68c-... — компоненты.md,
        импорт-и-экспорт-компонентов.md", 2 files +129); operator-side
        verification: fixation "fixed" in meta, reconcile_fixation honest
        no-op (fixed 0 / still_pending 0 / pending_git_commit 0),
        evaluate_checkpoint checkpoint-passed with pending 0, git
        ls-files leak-scan clean (no mat_*/crj in git), .technician/
        fully ignored (git status --ignored shows whole region),
        materials/ non-empty in git with pedagogical Unicode slug names;
        working tree clean. First symptom from pilot-001 (empty
        materials/, "no publish function") closed end-to-end.
        Original plan line follows: forward-built first batch through
        the real path;
        acceptance = `materials/` non-empty in git with pedagogical file
        names, `.technician/` fully ignored. OPERATOR RULING 2026-12-25
        (amendment to 3А, recorded in pilot AGENTS rule 7): the batch
        git-act is executed by the PILOT AGENT (strict manifest paths,
        dirty-state stop, no amend/push/rebase, reconcile self-check);
        other git acts stay operator-owned. ai_tutor agents keep
        pilot-course read-only EXCEPT acts the operator explicitly
        commissions (docs act 2026-12-25 was such an act). Ready state
        2026-12-25: batch 8f8da68c landed (materials/ two pedagogical
        files, digests match manifest), awaiting the agent's git-act +
        reconcile per pilot AGENTS rule 7; prompt for the pilot agent at
        sessions/sess-tec-material-publish-v2/pilot-item5-agent-prompt.md

## Post-pilot calibration validation (follow-on: sess-calibration-telemetry, opened 2026-12-06)

depends-on: calibration telemetry contract (closed 2026-12-06 — annex
`calibration-telemetry` 0.1.1 + `technician-retention-dynamics` 0.2.0 landed,
commits 049e0a7 / 126719b)

BLOCKER: items 2-4 require first pilot telemetry runs; Technician library
phases 0-6b landed (2026-12-23) but the telemetry derivation (Phase 7) does
not exist yet, so no pilot has produced real step evidence tokens —
re-evaluate at the next session

1. [ ] Prerequisite (implementation work, outside documentation scope):
      Technician read-path recomputation of the surviving signals
      (`failure-run-length`, `decay-crossing-rate`) + telemetry slices per
      `calibration-telemetry` annex §6; first pilot course run(s) producing
      real step evidence tokens
2. [ ] Operator-observed baseline-validation slice: judge the consensus
      initial values (`technician-retention-dynamics` §7: familiarity
      threshold 0.7, practice-switch N 3, spacing interval 2) against
      telemetry slices from pilot runs — human-operator judgement only,
      no numeric gates (operator directive 1, 2026-12-05)
3. [ ] D-6 credibility audit: Professor-default framing indistinguishability
      over the telemetry slices actually exposed; aggregates remain under the
      conditional non-personal clause of `calibration-telemetry` §5 — verify
      no per-student linkage is observable in the slices
4. [ ] Land the outcome via Documentation Worker: keep or revise
      `technician-retention-dynamics` §7 initial values (minor bump +
      changelog if revised; consensus session only if a boundary changes,
      not a value)
5. [x] AI-2 (not pilot-dependent — may be scheduled earlier): separate
      Council session on adaptation gradualness ceiling (per-session change
      cap for the spacing and practice-switch knobs) + Professor-facing
      explainability (why a knob moved); deferred by operator directive 3,
      `calibration-telemetry` annex §4 —
      done 2026-12-22: `sess-calibration-adaptation-gradualness` Resolved
      (6 roles, 1 round, all agree; consensus
      `sessions/sess-calibration-adaptation-gradualness/consensus-doc.md`):
      ceiling = contract-mandatory config-declared per-adaptation-act max
      change, §7-family defaults |Δspacing|≤1 / |ΔN|≤1 (not hard-coded);
      adaptation act = one config write per knob via CJ atomicity; named
      promise-bound remainder (attribution, rate semantics, accumulated path);
      course-boundary reset to §7 baselines (operator Q1: reset); disclosure =
      structural ceiling {knob, old→new, timestamp, diff-ref}, field-set
      equality + fail-closed, signal identity/direction banned, ephemeral over
      Professor view, entries die at course purge; "disclose ≠ act" clause.
      Landed via Documentation Worker: `calibration-telemetry` 0.2.0 (§4),
      `technician-retention-dynamics` 0.2.1 (§8 pointer), guide-progress 0.1.6
      re-pin. Carried post-pilot (Q1–Q3, operator answers 2026-12-22):
      (a) re-examine the cumulative-path bound after pilot if delta-checks
      show slow legitimate drift (operator Q2: post-pilot review);
      (b) demand-driven disclosure widening (signal class/direction) only with
      real consumers; (c) verify course-boundary reset behavior on first
      pilot course transition.

## Docent contract draft-exit (norm-carrier migration) track (opened 2026-12-09)

1. [x] Triage consilium `sess-docent-norm-carrier-triage` (Medium) — disposition
      of the two rival-consensus rows in `docent-contract` §2 owners table
      (`sess-control-skill-pedagogy` §1–§10, `sess-docent-chain-closure`
      §1–§10: norms carried outside `docs/`, in conflict with the
      landed-owners-only precedent of `technician-contract` §2) and the
      matching authoritative-carrier declaration in `assistant-contract` §6;
      decide migration route per norm cluster (new `docs/spec` annex vs
      in-body absorption at draft exit vs fold into existing spec), no
      re-litigation of norm bodies; produce draft-exit prerequisite list for
      `docent-contract` —
      done 2026-12-09: Resolved (4 roles support; 1 discussion round;
      two-step commit variant withdrawn in favor of the atomic rule); route
      (a) annex-per-consensus ×2 adopted, absorption dead (docent-contract at
      the 200/200 line ceiling), fold-in ineligible (`docent-explain` §1
      disowns the control skill); §1–§10 numbering verbatim; provenance/
      supersession header mandatory; §6 `assistant-contract` rewrite =
      carrier hygiene preserving "carried authoritatively by" phrasing;
      operator ratified Status `active` + ids
      `docent-control-pedagogy`/`docent-render-closure`; draft-exit
      prerequisite list in consensus §7; no `check_all` rule extension;
      Project-Wide 3/3 approved → BLG-sess-doc-3/4/5; consensus
      `sessions/sess-docent-norm-carrier-triage/consensus-doc.md`
2. [x] Execute migration via Documentation Worker (propose → operator approve
      → ONE atomic commit) —
      done 2026-12-09: `docent-control-pedagogy` 0.1.0 active +
      `docent-render-closure` 0.1.0 active landed (DS-1/DS-2 Decision bodies
      verbatim, §1–§10 preserved, provenance/supersession header first line;
      presentation-only reflow within the 200-line ceiling); `docent-contract`
      0.1.1 (landed-owners-only §2 table, 11 pointer flips, 200/200 lines);
      `assistant-contract` 0.3.0 (§6 sole-barrier carrier hygiene,
      "carried authoritatively by" phrasing preserved); `learning-process`
      0.14.0 (§4 index additions); guides re-pinned (progress 0.1.5,
      exam 0.4.5, principles 0.7.8); consensuses immutable citation-only;
      audit delta: +4 low design-accepted verbatim §2.6 cross-file anchors,
      no incidental closure of the 3 legacy lows, zero high/medium, zero
      guide-stale; retention notes may now be removed (migration landed)

## Session conventions

- Boundary litmus (every task brief, sess-system-boundaries D5): *does this
  feature require a system component (state, UI, API, storage, alerting) to
  function?* No → outside scope, do not model. Provenance annotations of
  external actors are permitted; external workflows are not.

## Archived
- 2026-12-25: Definition selection instruction (sess-definition-selection) — Resolved (4 roles, 1 round, all support/agree; consensus `sessions/sess-definition-selection/consensus-doc.md`): definition states main sense/role before implementation under essence floor; Professor methodology direction transient in stage-0; candidate formulations are drafts only; stage-0 closed field `definition_gist` required for definition rows (semantic binding, drift = sense/prerequisite change -> delta round; body↔gist Reviewer duty); structural plan-fidelity = «zero structural deviations» + non-coverage; scenario E field-class rule; declared residuals (quality [PROSE POLICY]/[LLM SELF-MONITORED], hidden prose prerequisites, definition shopping, Reviewer-invisible substitution, provenance); no knowledge-model/typology/modes/format/config edits. Landed via Documentation Worker after operator approve (same day): `assistant-contract` 0.6.0, `material-authoring-negotiation` 0.3.0, `assistant-threat-model` 0.3.0 + changelogs + manifest regen.
- 2026-12-23: S1 calibration contract (sess-s1-calibration-contract) — Resolved conditionally (5 roles, 1 round, agree×4 + concerns×1 bound; CA-3 pass run, all questions delegated to Council; consensus `sessions/sess-s1-calibration-contract/consensus-doc.md`): statistic = per-closure-stratum tuple AC1 primary + QWK secondary over exemplar×criterion cells (ICC/Fleiss/raw-percent rejected with negative-space justification); variance report discharges S3 D6 (BCa CIs, σ² components + bias terms, per-criterion distribution, prevalence; raw judgments embedded, recomputation-at-audit control; completeness predicate incl. full-crossing + m votes deferred); exemplar admission split synthetic vs redacted (re_identification_review gate); placement = dedicated project-level append-only log via evidence-record §7 (new evidence-record class rejected — chain-purity justification); flip = appended gate_flip_decision entry with reviewer identity + record hash, 7.10 class marking, declared residuals (self-certification, unobservable review act). Landed `grading-model` 0.2.0 §8.1 (operator approve 2026-12-23), guide-exam 0.4.8 re-pin; `ops/calibration-gate-review-sop.md` shipped; BLG-sess-exp-1 item 1 closed (item 2 remains). Deferred slots: T, m, n_exemplars, N raters, bootstrap iterations, synthetic retention param.
- 2026-12-23: BLG-sess-exp-1 triage (pilot-readiness gate) — items 3/4/5/6/7 closed: expiry spec-state verified (operational 1h default owned by examiner-contract §8 audit item 4), pointer-consistency landed (examiner-contract 0.2.2 §8 genesis-admission-annotation note, guide-exam 0.4.7 re-pin; SOP pointer fixes in ops/exam-chain-open-sop.md), difficulty-tier reserved (examiner-contract §9), X1 numerics all in named deferred slots, Q2 audit-channel confirmed standalone by operator (evidence-record §7 as landed). REMAINING (entry stays open): (1) S1 calibration contract — named kappa/ICC statistic + inter-rater variance (candidate Council session); (2) pre-pilot audit artifacts — hint-leak corpus, sanitization red-team, depth-audit proportion (needs pilot store/Examiner layer). Commits 9097cbf / 7fea7f3 / f9a0e66.
- 2026-12-23: Documentation hygiene — BLG-sess-doc-3/4/5 closed (operator approve): documentation-rules 0.17.0 §2.3 norm-owners-landed-documents-only + 0.18.0 §7.11 Draft Exit Criteria; norm-carrier sweep landed `examiner-contract` 0.2.1 / `grading-model` 0.1.2 / `guide-exam` 0.4.6 re-pin (status_label wording → operational choice of the external informing process, S5 consensus provenance-only). Framework-tree note: §2.3/§7.11 live under `.council/` — upstream before the next framework upgrade (operator decision). Commits 574c635 / bb0abc6 / d0660ae / 81347b6.
- 2026-12-09: Docent spec track (opened from sess-docent-spec-readiness 2026-12-08) — all three sessions done: DS-1 control-skill pedagogy (Resolved), DS-2 chain closure (Resolved), DS-3 docent spec landed `docent-contract` 0.1.0 (10 chapters; four residual-framing phrases operator-approved) and closed BLG-sess-ret-1 / BLG-sess-doc-1; `assistant-contract` §6 xref bumped 0.1.1. Commits 7613773 / afc12e5 / 9f693d4 / 5d5d3c0.

- 2026-12-08: Assistant spec track (opened from sess-assistant-spec-readiness) — all 5 items done: AI-1 typology session (Resolved), AI-2 sess-assistant-spec (Resolved, 4 roles, 2 rounds, no blocks; CA-3 D1–D5) landed spec `assistant-contract` 0.1.0 (prompt contract split table, protocol shape notes, threat-model A–D bound to submission payload fields, red-team corpus, sole-barrier residual chapter, [provisional] delegatable predicate, labels + progressive disclosure), AI-3/AI-4 done earlier, AI-5 brief prepared (brief v2). BLG-sess-tec-1/mat-2 resolved, tec-2 stays adjacent. Five drafting-time open questions attach to future landing/drafting; below-submission chain segment carried to "Docent spec track" D-1. Consensus: sessions/sess-assistant-spec/consensus-doc.md.

- 2026-12-08: Assistant weak-spot typology (sess-assistant-weak-spot-typology) — Resolved (4 roles, 1 round, no blocks; HCD conditional-agree satisfied in-document). Closed mode-B stage-2 typed-annotation typology: categories prerequisite-gap (missing_requires_link / insufficient_bridge_depth / late_leaf_dependency), contradiction (semantic / referential / scope), adversarial-phrasing (framing-pattern / foreign-injection); depth ceiling 1; journal counts categories only (§4); per-category direction-phrase; normative coverage rule + two §2.6 declaration-extension notes; §2.7 structural-prerequisite-bridge stays distinct escalation; AI-2 reserved labels/threat-model/rendering/self-hallucination. Consensus: sessions/sess-assistant-weak-spot-typology/consensus-doc.md. Carried to "Assistant spec track" AI-4 (spec-text landing) / AI-5 (AI-2 brief inputs).
- 2026-12-07: Assistant spec readiness (sess-assistant-spec-readiness) — Resolved (4 roles, 1 round + targeted resolution for Learning Scientist). Readiness audit for the Assistant skill/prompt-contract spec: one hard prerequisite (mode-B weak-spot typology session — categories prerequisite-gap/contradiction/adversarial-phrasing + criteria), everything else absorbed-in-spec or adjacent; BLG cluster disposition tec-1 absorbed / mat-2 absorbed-clause / tec-2 adjacent; no project-concept §6 OQ blocks; examiner-precedent audit shape transfers with Assistant observables. Carried to "Assistant spec track" AI-1/AI-2/AI-3.
- 2026-12-07: Material authoring mode detailization (opened 2026-12-06) —
  all 4 items done: mode A (sess-material-authoring-mode-a Resolved), mode B
  (sess-material-authoring-mode-b Conditionally resolved, operator Split →
  annex `material-authoring-modes` 0.1.0), AI-4 reconciliation
  (sess-material-authoring-reconciliation Resolved → annex
  `material-authoring-contract` 0.1.0 + parent `material-authoring` 0.4.0),
  and RU guide `guide-material-authoring` 0.1.0. Commits ad92f47 / 8ff450e /
  3447154 / (this). BLG-sess-mat-1/3 resolved, BLG-sess-mat-2 open-with-note.
- 2026-12-06: Calibration telemetry (sess-calibration-telemetry) — contract
  closed: design session consensus Resolved (5 roles), landed annex
  `calibration-telemetry` 0.1.0→0.1.1 + `technician-retention-dynamics` 0.2.0
  (§8 k>=5/>=5-bins and survive-on-own-basis removed per operator directives
  1-2, pointer to annex), `learning-process` 0.12.0, `glossary` 0.16.0 (term),
  `professor-vocabulary` 0.1.1 (k-anon prose sync), guides re-pinned; AI-1
  resolved time-to-familiarity → rejected outright (KM has no time concept;
  surrogate anchor rejected on purge-truncation honesty risk); operator
  rulings Conflict A (no numeric cohort gates) + Conflict B (base-sense review
  frequency fully rejected); BLG-new-1/2 dismissed; commits 049e0a7 + 126719b.
  Post-pilot validation + AI-2 carried to "Post-pilot calibration validation".
- 2026-12-06: Retention level concept (sess-retention-level, opened 2026-11-30)
  — all 8 items done: retention-level concept landed; docent-explain 0.1.0;
  Technician trio S-A/S-B/S-C annexes 0.1.0 (write-gates, read-path,
  retention-dynamics); professor-vocabulary 0.1.0; guide pin syncs; BLG-sess-
  ret-1/doc-2/pro-1/2/3 resolved, OQ-6/OQ-11 disposed.

- 2026-12-05: Guide pin sync (WIP item 8) — routine re-pin of three guides'
  spec_refs (learning-process 0.11.0, glossary 0.15.1, project-concept
  0.16.3); patch bumps guide-exam 0.4.1, guide-material-format 0.2.11,
  principles 0.7.4; no body changes; guide-stale findings 8 -> 0

- 2026-12-05: Professor vocabulary workflow (sess-professor-vocabulary) —
  consensus Resolved (5 roles, 1 round + operator clarification round);
  landed annex `professor-vocabulary` 0.1.0 + `learning-process` 0.11.0
  pointer + `glossary` 0.15.1 clause; BLG-sess-pro-2 resolved. Operator
  rulings in clarification round: ledger shares the journal audit horizon
  (no independent clock, 90-day figure removed); active-run enum append-only
  with no mid-run retirement at all (dwell-time floor deleted, retired-value
  reject code deleted, null-vs-retired moot by construction); no external
  regulatory retention assumed. Consensus: per-course hard cap 6 uniform
  across modes, no override; combined certification criterion with per-value
  load gate and dual-empty whole-enum reject; provenance {value,
  criterion_ref, timestamp} bound by location; drift monitor advisory-only;
  templates non-normative; no project-wide findings survived adjudication

- 2026-12-05: Technician retention dynamics S-C (sess-technician-retention-
  dynamics) — consensus Resolved (5 roles, 1 round + operator clarification
  round); landed annex `technician-retention-dynamics` 0.1.0 +
  `learning-process` 0.10.0 pointer; BLG-sess-doc-2 resolved (verified-
  success diminishing-counter reset with cross-item independence guard, no
  floor, no retroactive propagation); BLG-sess-pro-3 resolved (namespace map
  decoupled from purge, horizon = later of audit-window close and course end
  + post-course audit term); level = fold with lazy decay + pinned-instant
  auditor replay; purge atomic-effective-at-horizon, Professor-authenticated
  only, journaled, level destroyed with evidence, honest loss; operator
  rulings: consensus initial values 0.7 / N=3 / spacing 2 + telemetry
  validation from first tests (mechanism -> WIP), term notion in annex /
  length config, exam self-contained, purge open-step accepted residual;
  telemetry boundaries concept-fixed (annex section 8); BLG-new-1/2 dismissed

- 2026-12-05: Technician read-path S-B (sess-technician-read-path) —
  consensus Resolved; landed annex `technician-read-path` 0.1.0 +
  `learning-process` 0.9.0 pointer; BLG-sess-pro-1 resolved (layered
  failed-validation: stale act forbidden + single silent fresh re-read,
  second failure = ordinary step abort); three derivations kept distinct
  (checksum / input-hash / version_token={hash, last step_id}); journal
  carries validation events, both attempts, consistency-not-authentication
  bound; alias edits never retro-edit stored records; promise-bound
  read-side uniformity; operator rulings: one re-read / both entries /
  fix retro-edit ban in contract; BLG-new-1 dismissed (carrier + bound ship
  in annex §7)

- 2026-12-05: Technician write-gates S-A (sess-technician-write-gates) —
  consensus Resolved; landed annex `technician-write-gates` 0.1.0 +
  `learning-process` 0.8.0 pointer; BLG-sess-tec-1/2 deferred, BLG-new-1
  dismissed; operator rulings per-token gate / step_ids never reused /
  journal-scope left to drafting; read-path given carried to S-B

- 2026-12-04: Stored learning-process data (sess-progress-storage-v2, re-run
  under clarified primary purpose = Docent mastery picture) — consensus
  Resolved; landed learning-process 0.7.0 (§4), glossary 0.14.0 (step evidence
  token, error category, retention class), project-concept 0.16.3 (OQ-4/OQ-6
  notes); operator APPROVE 1 2 3 → BLG-sess-pro-1/2/3; AI-2/3/4 (Technician
  + Docent + Professor-vocabulary contracts) carried to items 5/6. Guide pins
  now stale (guide-stale advisory) — sync pending.

- 2026-12-04: Exam redesign (operator decision 2026-12-01 withdrawal → rebuild) — principle spec `exam` 0.3.0 + guide 0.3.0; S0–S5 detailization landed (evidence-record 0.3.0, grading-model 0.1.1, item-bank 0.1.3, attempt-policy 0.1.2, examiner-contract 0.2.0; OQ-10/OQ-12 closed); S6 appeals WITHDRAWN (boundary); A3 closed ad hoc; A4 boundary conformance PASS; F4 chain-open SOP shipped (ops/exam-chain-open-sop.md); pre-pilot readiness carried to BLG-sess-exp-1
- 2026-12-01: Guide audit follow-ups — check_all.py guide-stale message defect (loop-variable leak; stale-guide report printed wrong spec version) fixed with regression test
- 2026-12-01: Exam block withdrawn (operator decision) — exam-mode, exam-dialogue specs, guide-exam-mode, Examiner role and rubric/assessor terms hard-deleted; summative grading reopened (OQ-10/OQ-12); superseded by "Exam redesign"
- 2026-12-01: Docent working modes (sess-docent-modes) — all items done
- 2026-12-01: Terminology assessor → оценщик — done (glossary 0.9.0, guides synced)
- 2026-11-30: Split project-concept (line-count §7.3) — knowledge-model + learning-process
