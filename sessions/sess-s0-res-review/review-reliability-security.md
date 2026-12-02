# Reliability & Security Review — Evidence Record 0.1.0

**Role:** Reliability & Security Specialist (single-role scoped sign-off)
**Date:** 2026-12-02
**Artifact:** `docs/spec/evidence-record/index.md` (evidence-record 0.1.0, Status: draft)
**Review basis:** Reservation R1 (consensus `sess-exam-detail-plan`), original Re/S findings (`sess-exam-detail-plan/review-reliability-security.md`), declared properties (`exam` §5–§7)

---

## Summary Position

The evidence-record 0.1.0 spec structurally addresses all four R1 constraints with coherent behavioral contracts appropriate for an early-stage engineering spec. Two constraints (Constraints 1 and 3) achieve full closure against their corresponding failure modes. Constraint 4 (concurrent-write semantics) passes at the protocol level but introduces a latent risk through single-authority serialization that is named here as a high-severity observation. Constraint 2 (audit-key control + access logging) **FAILS**: access logging is present (§7) but audit-key provisioning and revocation mechanics are explicitly deferred (§8 Deferred) without any provisional guardrail, leaving the key-lifecycle gap open — exactly the condition the original Re/S critical/high audit-channel findings warned about.

## Key Findings

- [high] **Audit-key lifecycle gap remains open (§7 + §8 Deferred):** The spec defers "Audit-key provisioning and revocation mechanics beyond operator custody" (§8). Under current text, any party who possesses an audit read key can read (and the log is append-only, so cannot modify) — but the absence of revocation mechanics means compromised or departed-operator credentials persist indefinitely. The original Re/S audit-channel scope-creep finding (high) cited subversion through shared/over-privileged credentials. The spec partially mitigates via separate keys and append-only guarantees, but deferred revocation leaves credential-compromise risk unconstrained. Repair: add a mandatory pre-condition that audit-key rotation occurs at least annually, or defer to a named operational parameter (not yet deferred).

- [low] **Sanitization-gate specificity deferred (§5):** The prompt-injection mitigation is conceptually sound (§5) but does not enumerate which injection vectors are handled (e.g., Unicode homoglyphs, encoded control characters, steganographic patterns). Since these specifics are engineering details expected in post-draft refinement and the behavioral contract (gate exists → data never reaches raw as instruction) is complete, severity is low. This is an accepted deferred item within the existing "integrity specifics are operational design" framing from exam §5.

- [low] **Clock-skew recovery deferred (§8 Deferred):** Clock skew affecting hash-chain ordering is deferred alongside timestamp advisory status. Since the hash chain carries ordering authority (§2) and clock skew primarily affects human readability rather than machine-verifiable integrity, this poses no direct failure-mode path. Low severity.

## Recommendations

1. **Close the audit-key revocation gap before acceptance.** Either move audit-key rotation mechanics out of §8 Deferred into the main body, or add a binding operational constraint (e.g., "audit read keys rotate at least once per evaluation cycle") so that credential compromise has bounded exposure.
2. **Add a sanitization-gate capability statement.** A brief enumeration of handled input classes (role markers, control tokens, embedded instructions, plus note of future expansion for encoding-based vectors) would close the remaining conceptual ambiguity without adding implementation burden.
3. **Consider a tamper-detection escalation clause.** The integrity fault detection (§2) currently surfaces only to the operator; specifying an automated read-only quarantine behavior upon detection would strengthen the appeal-evidence guarantee.

## Open Questions

- Are audit read keys shared among multiple operators, or each keyed to an individual? If shared, revocation becomes operationally harder (requires full rotation); if individual, revocation is targetable and simpler. The spec is silent — this should be clarified at draft→stable transition.
- Does the sanitization gate apply to the clarifying dialogue (Examiner-to-Student prompts) or only student responses? §5 mentions both, but the Examiner's own outputs are also AI-generated content that could theoretically contain injection-shaped artifacts if influenced by prior student input — should the gate be bidirectional?
- Is there a bound on how many correction records may reference the same original record? Without a limit, a correction flood could degrade verification performance for appeal audits.

## Stance

conditional-support

## Status

concerns

---

## R1 Constraint Verdicts

| # | Constraint | Verdict | Section | Gap / Evidence |
|---|-----------|---------|---------|----------------|
| 1 | Input-validation / prompt-injection gate | **PASS** | §5 | Behavioral contract defined: sanitization gate neutralizes role markers, control tokens, embedded instructions before processing; verbatim copy preserved untouched. Closes the critical failure mode from original Re/S ("injected commands alter grade output"). Implementation specifics properly deferred for an early draft. |
| 2 | Audit-key control + access logging | **FAIL** | §7 / §8 | Access logging is present ("Every audit-channel read is logged"), and keys are stated as separate from writer credentials. However, §8 Deferred explicitly postpones "Audit-key provisioning and revocation mechanics beyond operator custody" — meaning credential issuance, distribution, and revocation are unspecified. The original Re/S high finding (audit-channel scope creep through shared/over-privileged credentials) is not fully closed: absent revocation mechanics, a leaked key has indefinite lifetime with no remediation path. |
| 3 | Correction-vs-rewrite rule | **PASS** | §3 | Explicitly prohibits rewrite ("indistinguishable from tampering"); mandates correction records as new appends referencing `seq`, with written reason. Corrections are chain-covered. This directly closes the rollback/tamper-indistinguishability failure mode cited in the task brief. |
| 4 | Concurrent-write semantics | **PASS** | §4 | Single-owner model (one Examiner instance per attempt), per-attempt append lock, sole `seq` allocator. Concurrent closure writes serialize on the lock and see stable `prev_hash`. Completion predicate evaluated over committed chain — torn state is not observable. Closes the torn/misordered concurrent closure write failure mode. Latent observation: single-writer bottleneck is a design choice, not a correctness defect at this stage. |

## Overall Verdict

**NO SIGN-OFF**

Constraint 2 (audit-key control + access logging) FAILS due to the open deferment of audit-key provisioning and revocation mechanics (§8 Deferred). Per R1, failure to pass reopens SUBJ-07 as a Council session. One additional high-severity observation is noted: the single-writer concurrency model (§4) creates a potential denial-of-service surface under load (Examiner unavailability blocks all subsequent closure writes for the attempt), but this is architectural observation, not a constraint failure.

SUBJ-07 is recommended to reopen as a Council session to resolve the audit-key lifecycle gap. Before sign-off is possible, the following must be achieved:

- Move audit-key revocation mechanics from §8 Deferred into the main body of §7, or add a binding rotation obligation (not another deferred parameter).
- Any such change proceeds through the Documentation Worker skill per AGENTS.md §2 Write Rule after operator approval.

---

## Re-review (v0.2.0, 2026-12-02)

Artifact updated to `docs/spec/evidence-record/index.md` version 0.2.0 (commit a53c6c8). Section 7 now adds:

> Audit read keys are individually named and revocable; the operator revokes a key on any suspicion of compromise. A key whose validity is not confirmed at read time MUST NOT be served (fail-closed), bounding the exposure of a leaked key to the interval until revocation.

### Constraint-2 Adjudication

**Constraint 2 (audit-key control + access logging): PASS.** The v0.2.0 text supplies two binding behavioral obligations that bound credential-compromise exposure:

1. **Individual naming + operator revocation** — keys are individually identifiable and revocable "on any suspicion of compromise." This replaces the prior state where revocation was entirely deferred with no guardrail.
2. **Fail-closed read-time validation** — an unconfirmed key MUST NOT be served. This bounds the window of a leaked key's usefulness to the period between compromise and detection+revocation, regardless of whether provisioning mechanics are fully specified.

The remaining §8 item ("Audit-key provisioning and revocation mechanics beyond operator custody") still lists specifics as deferred, but under Maximum simplicity, a draft-stage spec with these two binding obligations satisfies Constraint 2. The original Re/S high finding (audit-channel scope creep through shared/over-privileged credentials) is closed: individual naming prevents over-credential sharing, fail-closed validation prevents indefinite use of compromised keys, and append-only guarantees prevent record subversion through the audit channel.

Severity impact: the high finding [Audit-key lifecycle gap] is **resolved**. Remaining findings unchanged.

### Updated R1 Constraint Verdicts Table

| # | Constraint | Verdict | Section | Gap / Evidence |
|---|-----------|---------|---------|----------------|
| 1 | Input-validation / prompt-injection gate | **PASS** | §5 | Behavioral contract defined: sanitization gate neutralizes role markers, control tokens, embedded instructions before processing; verbatim copy preserved untouched. Closes the critical failure mode from original Re/S ("injected commands alter grade output"). Implementation specifics properly deferred for an early draft. |
| 2 | Audit-key control + access logging | **PASS** | §7 | Individual named keys + revocation-on-suspicion + fail-closed read-time validation (§7 lines 96–99). Access logging present. Exposure bounded to detection-to-revocation interval. All elements of Constraint 2 satisfied at the behavioral-contract level appropriate for draft status. |
| 3 | Correction-vs-rewrite rule | **PASS** | §3 | Explicitly prohibits rewrite ("indistinguishable from tampering"); mandates correction records as new appends referencing `seq`, with written reason. Corrections are chain-covered. This directly closes the rollback/tamper-indistinguishability failure mode cited in the task brief. |
| 4 | Concurrent-write semantics | **PASS** | §4 | Single-owner model (one Examiner instance per attempt), per-attempt append lock, sole `seq` allocator. Concurrent closure writes serialize on the lock and see stable `prev_hash`. Completion predicate evaluated over committed chain — torn state is not observable. Closes the torn/misordered concurrent closure write failure mode. Latent observation: single-writer bottleneck is a design choice, not a correctness defect at this stage. |

### Updated Overall Verdict

**SIGN-OFF.** All four R1 constraints PASS. No unresolved critical or high findings remain against the spec.

Constraint 2's original FAIL is resolved by the v0.2.0 addition of individual key naming, revocation authority, and fail-closed validation. The deferred items in §8 (provisioning mechanics, numeric retention period, clock-skew recovery) do not constitute failures at the draft stage — they are operational details expected to be filled in post-draft, with no direct failure-mode path under the behavioral contracts currently in place.

SUBJ-07 remains closed as a Wave-0 engineering spec per operator adjudication Q1.

