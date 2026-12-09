# Technician Write-Gates
id: technician-write-gates
Version: 0.1.1
Status: draft
Abstraction: format
changelog-path: CHANGELOGS/technician-write-gates.changes.md

Contract-level specification of the Technician's write-boundary
(`learning-process` §4): the gate chain a learning-process record passes at
append time, the count-once step checksum and its anchor, monotonic step
ordering, the purpose-flag rejection gate with its zero-token audit
signature, `retention_class` enforcement, and the re-offer counter as a
derived read. Decided by consensus `sess-technician-write-gates` (2026-12-05).
The stored inventory and token schema stay normative in `learning-process`
§4; this document binds acceptance behavior only and introduces no new
stored category. The read path (`version_token` issuance and validation, the
unresolvable-token policy BLG-sess-pro-1) is owned by the S-B contract;
retention-level computation, decay magnitudes and purge execution are owned
by the S-C contract.

## 1. Scope

- In scope: the append-boundary gate chain, the reject taxonomy, the
  count-once checksum anchor, monotonic ordering ownership, purpose-flag
  immutability and the zero-token signature, `retention_class` default
  posture and exam-class separation, the derived re-offer counter, and the
  auditable-vs-promise split of these obligations.
- Out of scope: `version_token` and any read-path concern (S-B); retention
  computation, decay, caps and windows, purge execution (S-C); storage
  formats, APIs and schemas; exam-side specs (`evidence-record`,
  `examiner-contract`); material-content trust (deferred BLG-sess-tec-1) and
  algorithmizability attribution (BLG-sess-tec-2 closed, 2026-12-09) —
  provenance annotations only.

## 2. Gate chain and reject taxonomy

- Every append attempt passes one uniform gate chain of five predicates,
  evaluated **per token** (operator ruling, 2026-12-05): open-step, sequence,
  purpose exclusion, `retention_class`, re-offer ceiling.
- The only outcomes are **accept** and **reject**; there is no quarantine
  state (a second-truth and Student-visible-leak surface — rejected by
  consensus). A rejected append is rejected whole, never partially. The
  reject carries a reason code identifying the failed gate.
- Silent passes are prohibited: every append attempt resolves to accept or
  reject, and rejects enumerate into the step audit journal (§7). A rejected
  append never reaches the Student's view (§8).

## 3. Count-once step checksum

- The announced step scope is the **step-open announcement event** logged in
  the step audit journal (`learning-process` §3 precedent), not any
  read-path token. Auditor reconciliation: the scope declared at announce →
  count the evidence tokens carrying that `step_id` → equality check.
- The checksum's catch-set is duplicate, misfiled or over-capacity tokens;
  its blind-spot-set is a Docent withholding earned tokens or declaring a
  false scope. Both sets are stated here explicitly; the blind-spot-set is a
  **documented residual risk** under the two-layer formative floor
  (`sess-progress-storage-v2` D-5): bounded to the formative context, with no
  cross-substrate leak.
- A checksum mismatch at append is a reject with reason code; a mismatch
  discovered after the fact is repaired by recompute from evidence, never by
  editing the stored inventory (`learning-process` §4, never a second truth).

## 4. Monotonic step ordering

- The boundary enforces a mechanical sequence check against the last-seen
  `step_id`; out-of-order and duplicate appends are rejected. The logical
  ordering envelope is **owned by the Technician**, not reassembled by
  readers; gaps in stored `step_id`s are tolerated and recorded.
- `step_id`s are **never reused** (operator ruling, 2026-12-05): an aborted
  step leaves its announced scope with zero tokens permanently.
- Post-hoc insertion and token replay are undetectable without a hash chain
  and are **accepted residual risks** of the proportionate formative floor
  (D-5); no cryptographic guarantee is promised at this layer.

## 5. Purpose-flag gate and zero-token signature

- A purpose flag (`brief_review`, `docent-explain` §3) is committed with the
  opening announcement and is **irrevocable and immutable** thereafter: no
  retraction, relabeling or transition record exists, so review laundering
  has nothing to mutate.
- The gate rejects every evidence token originating from a flagged
  announcement. The zero-token audit signature is a **negative audit bounded
  by positive proof**: flagged announcements are enumerable from the step
  audit journal, and the stored fact is that no token carries a flagged
  announcement's `step_id`. This wording bounds `docent-explain` §7a:
  absence is provable, completeness of suppression beyond the journal's
  enumeration is not claimed.

## 6. Retention-class enforcement

- Unclassified writes **fail closed** (default-deny), consistent with the
  substrate rejecting unannotated writes (`sess-progress-storage-v2` D-4).
- The exam-retention class is assigned **only by Professor-authenticated
  exam-side workflows**; the formative append path is structurally incapable
  of carrying the exam tag — the gate rejects exam-class values outside the
  exam write flow. Formative records therefore cannot inherit exam retention
  by construction, not by policy advice.
- Class correctness is audit-replayable: the recorded class is checked
  against the write-path provenance already present on the token. No new
  field.

## 7. Re-offer counter as a derived read

- There is **no stored counter state**. The `{student, item, sense}` re-offer
  count is recomputed from the stored step-evidence tokens plus the
  Professor-set ceiling configuration; it therefore dies with the evidence it
  counts automatically (minimization: no purge residue, no closure marker).
- Reading the ceiling obligates the **Docent** to diversify items exercising
  the sense (§8, promise); the boundary's mechanical role is rejecting
  appends that reference a retired `item_id` absent from the Technician
  namespace map (horizon interaction carried as BLG-sess-pro-3, S-C).

## 8. Audit journal, secrecy, and the promise boundary

- The **step audit journal** (`learning-process` §3) is the sole audit
  enumeration surface for flagged announcements, announced scopes and
  rejected appends — no parallel log, no new category. Journal entries
  inherit the retention class of the originating step (execution of the
  purge is S-C); entries for immediately rejected appends exist regardless
  of the failed write.
- Audit secrecy binds the **Student-facing surface**: rejects, quarantine-free
  recovery, flagged announcements and evidence-free steps produce zero
  Student-visible differentiation from ordinary interaction (turn structure,
  acknowledgment patterns, tone); recovery reads as ordinary continuation.
  This uniformity, and the diversification obligation's targeting of
  semantic-contextual novelty rather than surface renaming, are
  **behavioral promises** (self-enforced, no forensic trace), following the
  `docent-explain` §7 split — mechanical checks cover structure only, and
  the honesty limit on subtle re-expression applies verbatim.
