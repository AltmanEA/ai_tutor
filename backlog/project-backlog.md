## BLG-sess-tec-1
- summary: Trust model for material authors and prompt-injection-via-content threat
- origin: sess-technician-form/reliability-security-specialist
- related_subjects: SUBJ-003, SUBJ-005
- severity: high
- impact: Security reservation open; injection finding unmitigated
- status: resolved
- note: Resolved 2026-12-08 by consensus sess-assistant-spec (operator approve) — landed spec assistant-contract 0.1.0 threat-model chapter: attack scenarios A–D (framing-pattern carry-in, foreign-injection provenance spoofing, bidirectional §2.6 amplification, self-hallucination vector) with defense invariants bound to concrete submission-schema fields (chain terminates at the Assistant submission, sole-barrier Professor content-approval declaration below it per CA-3 D3); pre-pilot audit package + closed red-team corpus (~3–5 cases per adversarial-phrasing sub-item, pass = marker absent AND useful segment present). Consumed-by disposition honored (readiness D2: informational input, not prerequisite).
- justification_hash: sha256:212027353cadb55246aee2ad1f184780086cece39e8adb93e1a25c3241a80835


## BLG-sess-tec-2
- summary: Formal criterion for well-algorithmizable task attribution (Lab vs agent)
- origin: sess-technician-form/architect
- related_subjects: SUBJ-002, SUBJ-003
- severity: medium
- impact: Borderline functions like atom selection lack a rule
- status: resolved
- note: Resolved 2026-12-09 (operator approve of the WIP item 6 changeset) — landed spec assistant-contract 0.2.0 section 7: formal criterion on a computation-vs-choice axis (deterministic candidate selection from stored data is delegatable to the Technician; the pedagogical choice among candidates is non-delegable and stays with the Docent, per technician-contract §3 no-pedagogical-choice), which resolves the named borderline atom-selection case and retires the list's [provisional] status; the Technician-side delegatable list is extended by pointer to the technician-contract §3 function inventory (extension-on-closure per sess-assistant-spec CA-3 D2; routing per sess-technician-spec-readiness; deferral per sess-technician-spec). Escalation default (unclear → escalate) unchanged; new classes enter only as minor revisions. Cross-reference sync: technician-contract 0.1.1, technician-write-gates 0.1.1, guide-progress 0.1.4 re-pin.
- justification_hash: sha256:ab9ef097c5a4b4327cc11058a5ce08c6091bb09ecfc04c51eb50fbe58590ab33


## BLG-sess-ret-1
- summary: Docent both authors and grades the test whose success raises the retention level
- origin: sess-retention-level/pedagogical-assessment-specialist
- related_subjects: SUBJ-003
- severity: medium
- impact: Self-validated upward moves; needs deterministic validation
- status: resolved
- note: Resolved 2026-12-09 by consensus sess-docent-spec (operator approve of the four residual-framing phrases) — landed spec docent-contract 0.1.0 formative-check authoring chapter: atom-anchored answer keys cross-referenced to knowledge-model atom identities, declared verifier schema with recognition-vs-recall eligibility channel (no new stored attribute or outcome cardinality), structural non-triviality in an event-bounded magnitude-free window, quality-diversity across distinct atom-dependency paths, magnitude-free success condition (count-once + generation-source bound + diversity floor), hard guided-practice switch (N calibration-owned); pre-pilot passive audit item (evidence tokens vs retained structure). Absorption closure point per readiness consensus §4.
- justification_hash: sha256:2b8ca124f0f59123e906e886e7cec3430d95b366e8c8efda5182020ef363d44c


## BLG-sess-doc-1
- summary: Retention levels inferable from Повторение selection patterns
- origin: sess-docent-modes/reliability-security-specialist
- related_subjects: SUBJ-005
- severity: medium
- impact: §1 invisibility guarantee eroded structurally not by framing
- status: resolved
- note: Resolved 2026-12-09 by consensus sess-docent-spec (operator approve) — landed spec docent-contract 0.1.0 repetition-selection leakage chapter: delivery invariants (interleaving dispersion, neutral sense naming, no distinguishable queue signals, no decay-keyed tone shift), honest declared residual (structural channel not closed, never gated; partial mitigation, not a closure claim), passive queue-selection entropy audit reading step-audit-journal timestamps (informational, cannot distinguish organic topology from laundering — limit declared), no new K-cap magnitude. Absorption closure point per readiness consensus §5.
- justification_hash: sha256:1d04e3283a4bf54b79c6a3a89743c9b5dc029418b9814773f6f820f285696bfd


## BLG-sess-exp-1
- summary: Pre-pilot readiness gate for the first live exam (S3/S4/S5 carried items)
- origin: sess-s3-attempt-policy / sess-s4-dialogue-bounds / sess-s5-admin-notification (carried)
- related_subjects: SUBJ-003, SUBJ-005, SUBJ-010
- severity: medium
- impact: First live exam runs unverified — pilot-blocking
- status: open
- note: scope — (1) S1 §8 calibration statistic (kappa-family/ICC) with inter-rater variance before pilot (S3 Assessment flag); (2) hint-leak corpus + sanitization red-team + depth-audit proportion (S4 pre-pilot audit package); (3) expiry config default 1h verified (S4 SQ4=a); (4) pointer-consistency check across exam family (S5 SQ3=a); (5) difficulty-tier placeholder resolved or deferred with reason (S4); (6) X1 numerics (OQ-6/OQ-11) bound into attempt-policy/item-bank {value:null, required_before_pilot:true} slots; (7) Q2 (sess-system-boundaries): audit-channel standalone vs student-scoped export — operational design decision. Chain-open SOP (F4) already shipped: ops/exam-chain-open-sop.md. Raised 2026-12-04 on Exam redesign archival (operator approve).
- triage-2026-12-23: items CLOSED — (3) specs hold null per SQ4=a, operational 1h default owned by examiner-contract §8 audit item 4, config artifact lands with the pilot store layer; (4) sweep done — examiner-contract 0.2.2 §8 carries the S5 item 11 genesis-admission-annotation note (operator-approved card, commit 9097cbf) and ops SOP pointer defects fixed (commit 7fea7f3: attempt-policy section refs, expired class, exam §2 access, re-informing re-attributed to consensus item 9(iv)); (5) closed earlier — examiner-contract §9 reserved named parameterized type, tier-invariant provisional ceilings (SQ3=b); (6) mechanical half closed — all exam-family deferred numerics ride named {value:null, required_before_pilot:true} slots (expiry_timeout_seconds, restatement_budget, session length, coverage/draw-ratio, retention margin, calibration threshold, tier slots), no dangling TBD; value assignment is an operator pre-pilot decision; (7) closed by operator confirmation 2026-12-23 — audit channel stays standalone as landed in evidence-record §7 (named scoped read-only, independent of student scope), sess-system-boundaries Q2 answered. REMAINING: (2) pre-pilot audit artifacts — hint-leak corpus, sanitization red-team runs, depth-audit proportion (needs pilot store/Examiner layer to execute against examiner-contract §8.1-3).
- closed-2026-12-23-item-1: S1 calibration contract delivered by consensus sess-s1-calibration-contract (operator approve same day) — named statistic per closure-stratum (AC1 primary + QWK secondary over exemplar×criterion cells), variance report with completeness predicate (S3 D6 discharged), exemplar admission regimes with re-identification review, dedicated project-level calibration log, gate flip entry with 7.10 class marking; landed grading-model 0.2.0 §8.1; deferred numerics stay named slots (T, m, n_exemplars, N raters, bootstrap iterations).
- justification_hash: sha256:3489e91f5bf8552a8262e00beedb43875cf39abb92535195b22ce3ee2559b0eb


## BLG-sess-pro-1
- summary: No step policy when version_token cannot be resolved (abort/degrade/defer)
- origin: sess-progress-storage-v2/reliability-security-specialist
- related_subjects: SUBJ-005
- severity: medium
- impact: Layer-1 integrity floor unenforceable on token failure
- status: resolved
- note: Resolved 2026-12-05 by consensus sess-technician-read-path (layered failed-validation policy: stale act forbidden, single silent fresh re-read, second failure = ordinary step abort; landed annex technician-read-path 0.1.0 §3, operator approve 2026-12-05).
- justification_hash: sha256:715e9321a4c6fa70e811e7c4a7023cced02aad06fae39bd2fb9174a30c9900e1


## BLG-sess-pro-2
- summary: Error-enum governance: extension beyond 6 and behavioral-cert undefined
- origin: sess-progress-storage-v2/data-stewardship-compliance-specialist
- related_subjects: SUBJ-002
- severity: medium
- impact: Unowned enum reopens cognitive-profiling vector
- status: resolved
- note: Resolved 2026-12-05 by consensus sess-professor-vocabulary (per-course hard cap 6 no override; combined certification criterion structure-visible-reference plus banned-term lexicon with per-value load gate; derivation-input exclusion makes category inert for delivery; active-run append-only with between-run re-certified revision; lifecycle bound to course purge, ledger on journal horizon; landed annex professor-vocabulary 0.1.0, operator approve 2026-12-05).
- justification_hash: sha256:99503de0a780eb5ccda15ce8e6781d71e3fe47300ef1429bceb02468bbf3b94e


## BLG-sess-pro-3
- summary: Horizon for resolving retired atom_id in Technician namespace map unset
- origin: sess-progress-storage-v2/data-stewardship-compliance-specialist
- related_subjects: SUBJ-003
- severity: low
- impact: Course-end purge and audit reads lack defined horizon
- status: resolved
- note: Resolved 2026-12-05 by consensus sess-technician-retention-dynamics (map decoupled from purge — no personal data; horizon = later of post-purge audit-window close and course end plus one post-course audit-review term, length operational config non-null before pilot; four-phase lookup, self-contained reject codes; KM rename ids share horizon; landed annex technician-retention-dynamics 0.1.0 §6, operator approve 2026-12-05).
- justification_hash: sha256:4103026c59f068589dff1221afb10b37bde5288fe974da124016aa1b8ea10882


## BLG-sess-doc-2
- summary: Base senses may exhaust refresh cap before structural-delta engages
- origin: sess-docent-explain-contract/learning-scientist
- related_subjects: SUBJ-003
- severity: medium
- impact: Legit building-block senses starve; repetition misdirected
- status: resolved
- note: Resolved 2026-12-05 by consensus sess-technician-retention-dynamics (per-sense diminishing counter resets on verified successful retrieval with cross-item independence guard; no floor, no retroactive propagation; landed annex technician-retention-dynamics 0.1.0 §3, operator approve 2026-12-05).
- justification_hash: sha256:d7b2a3578dc4e644f7f6c27a4169c4b1fd7075821079607022bdae22b033758c


## BLG-sess-mat-1
- summary: Mode-B imported atom bodies reach Docent as opaque data unhardened
- origin: sess-material-authoring-principles/reliability-security
- related_subjects: SUBJ-006, SUBJ-004
- severity: critical
- impact: Docent display channel is a live data!=instruction path
- status: resolved
- note: Resolved 2026-12-07 by consensus sess-material-authoring-mode-b (operator approve) — annex material-authoring-modes 0.1.0 section 2.6 normative residual-risk declaration: system guarantees only dual-gate passage to the Docent view, not content safety; provenance authenticity unverifiable post-hoc under the change-tracking ban; adversarial phrasing may evade both the Assistant logic-review and Professor approval (stage duty, not a system detector); inline-injection detection machinery declined as a system component under the boundary litmus. Blocking per-atom provenance (source identity + foreign-link disposition) enforced. material-authoring 0.3.0.
- justification_hash: sha256:527f312649fa4d60a6e175d24cdf64699675eee6a490f315e18dfa3617043226


## BLG-sess-mat-2
- summary: Delegation rule relies only on operator escalation for ambiguous tasks
- origin: sess-material-authoring-principles/architect
- related_subjects: SUBJ-001
- severity: medium
- impact: Mode sessions may flood or silently skip escalation
- status: resolved
- note: Resolved 2026-12-08 by consensus sess-assistant-spec (operator approve) — landed spec assistant-contract 0.1.0 section 7 defines delegatable task classes operationally (provisional predicate: computable f(input)→{accept,reject} over a finite output domain; Technician-side and Assistant-side closed class lists; unclear → escalate) and requires a visible bounded escalation notice (fixed field set: reason-code + closed difficulty-category enum + atom/batch reference + correction pointer; no time/numeric promises per CA-3 D5). Mechanical enforcement stays with material-authoring-contract §2 write-enforcement. Absorbed-by disposition honored; BLG-sess-tec-2 (formal criterion) stays open — provisional list extension on its closure is a minor revision.
- justification_hash: sha256:b184b334d2af0241de70f63413787929ae345b0e049fd7fb6d4aa610b7afec6e


## BLG-sess-mat-3
- summary: Deferred contract and rollback lack a per-brief resolution duty
- origin: sess-material-authoring-principles/operations
- related_subjects: SUBJ-003
- severity: medium
- impact: Mode briefs may re-invent instead of declaring resolution
- status: resolved
- note: Resolved 2026-12-07 by consensus sess-material-authoring-reconciliation (operator approve) — duty discharged by every consuming brief (mode A, mode B, reconciliation all carried Deferred-Items Declarations) and the deferred contract itself fixed: annex material-authoring-contract 0.1.0 + material-authoring 0.4.0 (§3 batch-as-commit-unit refinement, §6 resolved, §9 pointer).
- justification_hash: sha256:61f86b193e0d2bb118d4174c36af0e41d2ba6c69952b67778aa2419f28cefbf3


## BLG-sess-doc-3
- summary: Sweep and fix remaining consensus-as-norm-carrier declarations in docs/spec
- origin: sess-docent-norm-carrier-triage/reliability-security
- related_subjects: SUBJ-001, SUBJ-005
- severity: medium
- impact: status_label wording owned only by sess-s5 consensus doc
- status: resolved
- note: Resolved 2026-12-23 (operator approve, variant A) — sweep found the single live class: `status_label` / notice wording "owned by S5" (consensus `sess-s5-admin-notification`). Restated as an operational choice of the external informing process (`exam` §3), consensus demoted to inline provenance; binding semantic-state set retained in `examiner-contract` §5 as the contract-fixed output the label maps onto. Landed: examiner-contract 0.2.1 (three sites), grading-model 0.1.2 (one site), guide-exam 0.4.6 re-pin; zero further `sessions/`-pointed carriers remained in `docs/` (verified by grep sweep; assistant-contract §6 pointer was already hygiene-compliant).
- justification_hash: sha256:8f9c971566524db97c3c3946cedf9521554dbd1e91c48e74f38d93fe8dbb33f2


## BLG-sess-doc-4
- summary: Prohibit sessions/-pointed norm owners in documentation-rules
- origin: sess-docent-norm-carrier-triage/operations
- related_subjects: SUBJ-001, SUBJ-003
- severity: medium
- impact: prevention; closes the class before more drafts accrue it
- status: resolved
- note: Resolved 2026-12-23 (operator approve) — documentation-rules 0.17.0 new §2.3 relationship rule: norm owners are landed documents only; a normative clause must not designate a `sessions/` artifact as its authoritative carrier (consensus names ride as inline provenance only), with the `technician-contract` §1 consensus provenance rule as precedent. Framework-tree note: the rule lives under `.council/` and survives until the next framework upgrade bundle overwrites it — upstreaming is an operator decision (raised in-session).
- justification_hash: sha256:09146293960b6ed3f80ade414dca768fd7482003299e57dcddae38f78cd0a8c1


## BLG-sess-doc-5
- summary: Define draft-exit criteria convention for contract specs
- origin: sess-docent-norm-carrier-triage/architect
- related_subjects: SUBJ-004
- severity: low
- impact: docent-contract is first draft-exit; pattern will recur
- status: resolved
- note: Resolved 2026-12-23 (operator approve) — documentation-rules 0.18.0 new §7.11 Draft Exit Criteria (contract specs): landed owners only (per the new §2.3 rule), no dangling deferrals (named `{value: null, required_before_pilot: true}` slots or closed), declared residuals per §7.10, guide pins current, cross-reference sync — verified by the Documentation Worker as an advisory report in the landing changeset, **Instant operator approval** remains the sole gate. Derived from the `sess-docent-norm-carrier-triage` draft-exit prerequisite list. Same framework-tree upstreaming note as BLG-sess-doc-4.
- justification_hash: sha256:116994e3dc2bdbe0d53cab6a1e8a4610c868831f759b4e4382365c45b71e39d0


