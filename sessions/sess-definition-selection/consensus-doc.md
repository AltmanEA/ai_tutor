# Consensus Document — sess-definition-selection

## Session Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **MODE:** operational/v4.0.0
- **engine:** v2.0.0@fallback (`.council/fallback/index.md`)
- **arbiter:** n/a (contract design session, no gate)
- **brief_version:** 1
- **backlog_id:** — (raised from the operator's pilot-batch report 2026-12-25)
- **Roles:** Architect, Reliability & Security Specialist, Human-Centric Designer, Learning Scientist / Pedagogy Advisor (Extended, analyzer-recommended)
- **Rounds:** 1 discussion round; no blocks, no opposing stances
- **Outcome:** Resolved (all four roles: support/agree)

## Decision

Add one **definition-selection instruction** for the Assistant as a
prompt-contract declared residual in `assistant-contract` §2, one required
closed stage-0 field `definition_gist` in `material-authoring-negotiation`
§1–§3, and a field-class rule for scenario E in `assistant-threat-model` §1.
A definition states the concept's **main sense/role** at the current reading
point before implementation mechanics; candidate formulations are
drafting-time drafts only; the Professor's methodology direction is a
transient stage-0 declaration with a direction-independent floor «essence/role
before implementation»; the Professor-approved gist binds semantically, while
the structural plan-fidelity verdict stays identifiers/edges only and must say
so. No new spec, config, stored state, parser rule, or weak-spot category.

## Rationale

- The pilot defect («функция, возвращающая JSX», JSX defined later) is
  structurally invisible: it is syntactically valid, `de-brace` removes the
  formal `requires` edge that `late_leaf_dependency` would inspect, and the
  defect is pedagogical — implementation framing instead of essence (Pedagogy,
  Security, Architect).
- Without visible chosen framing at stage-0, the Professor first meets the
  wording in the assembled batch; rejecting it costs a full rework and
  encourages rubber-stamp (HCD, Pedagogy).
- A gist cannot be called machine-binding: plan-fidelity compares identifier
  and edge sets only (Security critical; Architect, HCD, Pedagogy conceded).
  Binding is semantic [PROSE POLICY] + [LLM SELF-MONITORED], checked by the
  Reviewer body↔gist duty and Professor terminology-accuracy approval.
- Scenario E currently names free-text fields; a field-class rule gives
  two-stage carry-in elimination to `definition_gist`, methodology declaration,
  and future free-text fields automatically (Security, accepted by all).
- `knowledge-model` §1/§3 and `material-format` §6 already forbid duplicate
  definition atoms of one term; candidate variants are authoring-time only,
  genuine senses go through `refines`/`extends`. No model edit needed (all).

## Subject Outcomes

### SUBJ-001 — Instruction content and owner (agreed)
- **Owner:** `assistant-contract` §2, declared-residual prompt-contract
  instruction marked **[PROSE POLICY]** + **[LLM SELF-MONITORED]**; other docs
  cross-reference only, no duplicated rule.
- **Operative instruction:**
  1. Definition states the **main sense/role/essence** of the concept at the
     current reading point; implementation mechanics belong to
     `refines`/`extends`/example/assignment after their own prerequisites.
  2. Understandable at that point: use terms defined earlier in reading order,
     or ordinary words whose everyday sense matches the term's sense
     (hazardous-term rule, `knowledge-model` §1). A later term may be named
     only via an honest `requires` edge; if implementation-first framing needs
     a later term, choose the essence-level candidate or schedule the
     refinement/batch after that prerequisite.
  3. The definition covers the invariant of everything the course later calls
     by this term — guard against overgeneralizing an implementation feature.
  4. Follow the Professor-declared methodology direction (e.g.
     simple-to-complex, general-to-specific, mixed). Direction is an optional
     transient one-line declaration in the stage-0 proposal header
     (`methodology_direction`, free text under scenario E; no config/state); if
     absent, the essence floor applies by default.
  5. Select alone when one candidate satisfies (a) essence/role before
     implementation, (b) only prior/plain terms, (c) declared methodology or
     essence floor. Escalate to contested items only when genuine candidates
     differ in main sense/role or prerequisite basis/reading order, or tie on
     essence-vs-implementation: at most **2 candidates**, each one line of
     meaning plus «what the student must already understand at this point».
     Never ask about wording nuance.
  6. Mode A: same instruction; no stage-0 field/card; Professor sees the
     definition at content approval and existing structured mid-batch
     clarification is available (`assistant-contract` §3). Guard is honestly
     weaker than Mode B (declared residual).
- **Quality:** semantic quality of choice is a **declared residual** under
  Professor terminology accuracy (`material-authoring` §2), not a gated
  invariant or audit PASS/FAIL.

### SUBJ-002 — Variants vs concept senses (agreed)
- «Several definition variants» = authoring-time **candidate formulations** of
  the same main sense; drafts only, only one selected atom is committed.
- Existing model suffices: definition gives main sense (`knowledge-model` §1);
  definition atom name is the term and duplicates are course-wide errors
  (`knowledge-model` §3, `material-format` §6); genuine senses use `refines`
  (new term) or `extends` (unique sense name) after prerequisites.
- **No `knowledge-model` edit** (optional clarification declined).
  Pseudo-`refines` synonym «definition shopping» stays a declared residual
  under terminology accuracy; contradiction is caught by Reviewer and existing
  `contradiction/semantic`.

### SUBJ-003 — Methodology and parameters (agreed)
- Methodology belongs to Professor (`project-concept` §3, glossary §5);
  direction is echoed as one transient stage-0 proposal header line; no new
  configuration machinery, persisted step state, or renegotiation budget.
- Direction-independent floor «essence/role before implementation» follows from
  working-memory load (`knowledge-model` §1) and applies when methodology is
  not declared.
- Parameters: current reading point/course state, prerequisite basis, target
  audience/plain-language level, source fidelity/origin label; none creates a
  new stored field.
- Escalation bounded to genuine meaning/order/prerequisite tie or
  essence-vs-implementation tie, ≤2 candidates in existing contested items;
  never wording nuance; renegotiation rounds remain separate acts of will and
  do not spend correction-round budget.

### SUBJ-004 — Stage-0 visibility and binding (agreed)
- **`material-authoring-negotiation` §1:** closed field `definition_gist` in
  the new-term table — one line, main sense/role in plain/already-introduced
  language, no `{}` link syntax and no atom markers; **required for definition
  rows**, omitted for example/assignment rows. Candidate alternatives are not
  stored; they appear only in contested items when escalation fires.
- **Form check:** presence, one-line shape, closed-field membership, no extras
  are checked by existing negotiation audit point
  (`assistant-threat-model` §2) **[MACHINE ENFORCED] only on that audit-package
  path**; semantic quality is [PROSE POLICY] / [LLM SELF-MONITORED].
- **Binding:** Professor approves `definition_gist` with the proposal. Change
  of chosen main sense/role or prerequisite basis (set of concepts the student
  must already have) is **plan drift** → delta re-approval round (changed rows
  only); synonymous rewording preserving both is ordinary correction. Doubt
  about synonym equivalence leans to delta round (cheap, only changed rows,
  does not spend correction budget); raising rounds over wording taste is
  forbidden.
- **Body↔gist:** alignment is a Reviewer process duty inside existing
  pre-review/logic-review (`assistant-contract` §2), not a new machine verdict;
  divergence is a visible signal, not a structural plan-fidelity violation; no
  «approved» wording or quality adjectives in Reviewer markers.
- **Mandatory non-coverage sentence in landing:** `material-authoring-negotiation`
  §3 states plan-fidelity covers identifiers/edges only and does not verify
  body↔gist semantics; change «zero deviations» → «zero structural
  deviations». Semantic drift remains a declared residual
  (`material-authoring-modes` §2.6); **`material-authoring-modes` is not
  edited** (228 lines; terms section owned by negotiation §3).
- **Mode A parity:** no stage-0 card; same prompt instruction; existing content
  approval + structured mid-batch clarification; no second workflow.

### SUBJ-005 — Guarantee class, residual, typology, landing (agreed)
- **Declared residuals (to land in owners):**
  - Semantic quality of definition selection/methodology application:
    [PROSE POLICY] + [LLM SELF-MONITORED] under Professor terminology accuracy
    (`assistant-contract` §2, `material-authoring` §2).
  - Reviewer-invisible substitution of approved gist during drafting not
    covered by structural plan-fidelity verdict; Professor content approval is
    sole semantic authority (negotiation §2/§3, linked to semantic-drift
    residual).
  - Hidden prerequisite in prose without formal edge, and pseudo-`refines`
    synonym «definition shopping», not machine-detected; declared residuals,
    not new gates.
  - Phrasing evasion promoted into approved binding free-text field: scenario
    C not downgraded (Reviewer is process distance, not independence);
    provenance authenticity unverifiable post-hoc.
- **No new weak-spot category:** no surface-form deterministic predicate for
  essence-vs-implementation; category revision breaks journal counter
  comparability; existing `prerequisite-gap/late_leaf_dependency` and
  `contradiction/semantic` unchanged; pedagogical-misfit residual
  (`material-authoring-modes` §2.6) covers mapping.
- **No `material-format`/parser/Technician change, no new spec/config, no
  glossary change required.**
- **Landing changeset (one atomic commit after operator step-(5) approve):**
  1. `assistant-contract` 0.5.0 → 0.6.0: add one condensed definition-selection
     declared-residual instruction in §2 with markers; condense existing §2
     net-neutral to stay **≤200 lines** (currently 199; if impossible stop and
     open separate split session, never exceed silently).
  2. `material-authoring-negotiation` 0.2.0 → 0.3.0: §1 field
     `definition_gist`, optional transient `methodology_direction` header,
     candidate/escalation shape; §2 binding/drift/body↔gist duty/residual; §3
     «zero structural deviations» non-coverage sentence.
  3. `assistant-threat-model` 0.2.0 → 0.3.0: §1 scenario E field-class rule
     «any free-text field of the negotiation proposal payload» (replacing named
     enumeration); form constraint one line/no `{}`/no markers; [MACHINE
     ENFORCED] only on audit-package path per §2.
  4. Changelogs for three owners; `gen_manifest.py --root . --write`; run
     `check_all.py --root . --core-root .council` advisory pre-commit. No
     guide `spec_refs` pin these three docs; no knowledge-model/typology/
     modes/format edits.
- **Draft-exit:** docs remain `draft`; no dangling deferrals; residuals per
  §7.10; no norm-owner points at `sessions/`.

## Conflicts & Disagreements

None after Round 1. Phase-2 tensions resolved: gist binding is semantic, not
machine; essence floor replaces default escalation; scenario E class rule;
`material-authoring-modes` untouched.

## Reservations (non-blocking)

- **Reliability & Security:** evasive phrasing may enter approved binding gist;
  gist provenance unverifiable; Reviewer-invisible substitution; all declared.
- **Human-Centric:** non-coverage sentence in negotiation §3 is mandatory;
  otherwise approval surface falsely implies semantic verification.
- **Pedagogy / HCD:** Mode A has no stage-0 card; its guard is honestly weaker
  and rests on prompt instruction + Professor content approval.

## Session Terms

- **definition_gist («суть определения»)** — обязательное однострочное
  закрытое поле таблицы новых терминов stage-0: выбранный основной смысл/роль,
  видимый и утверждаемый Профессором до черчения.
- **основной смысл (main sense)** — смысл, который несёт атом-определение
  (`knowledge-model` §1); пополняется через `refines`/`extends`.
- **кандидатная формулировка (candidate formulation)** — черновой вариант
  определения того же смысла; в курс попадает только выбранный.
- **methodology_direction (направление методики)** — необязательная
  транзиентная однострочная декларация Профессора в шапке stage-0; не конфиг и
  не хранимое состояние.
- **essence floor («суть раньше реализации»)** — безусловный минимум: роль/
  сущность до механизма, понятность на текущей точке чтения.
- **definition shopping («хождение по определениям»)** — подбор синонима/
  формулировки ради обхода структурных проверок; объявленный остаток.
- **структурные отклонения (zero structural deviations)** — честная рамка
  plan-fidelity: только множества идентификаторов и рёбер, не смысл.
- **carry-in elimination** — очистка свободнотекстовых полей предложения и
  подачи от инструктоподобных фрагментов; теперь по классу поля.
- **Reviewer body↔gist duty** — процессная обязанность Reviewer сверять тело с
  утверждённой сутью; не машинный вердикт.
- **декларированный остаток (declared residual)** — гарантия, объявленная как
  не машинно-проверяемая ([PROSE POLICY] / [LLM SELF-MONITORED]).

## Open Questions

No position-changing questions. Landing detail only:
1. Exact condensed wording of `assistant-contract` §2 to stay ≤200 lines —
   Documentation Worker; if impossible, stop and open a separate split session.

## Material Questions (per role)

— None — (no operator clarification requested; all subjects resolved).

## Action Items

1. **`scope: task`** — Documentation Worker landing after operator step-(5)
   `approve`: one atomic commit with three-owner changeset (SUBJ-005),
   changelogs, manifest regen, advisory audit. Priority: high.
2. **`scope: task`** — WIP update: record completed consilium and pending
   landing under new task block «Definition selection instruction (pilot
   batch, opened 2026-12-25)». Priority: medium.
3. **`scope: task`** — Future observation: if deterministic consumer for
   essence-vs-implementation ever appears, revisit residual/audit extension in
   separate session; no typology category today. Priority: low.

## Task Findings

- [critical→settled] Pilot defect structurally invisible (de-braced JSX,
  valid format) → prompt-contract declared residual, not machine gate or new
  typology category (Pedagogy/Security/Architect).
- [critical→settled] Stage-0 proposal lacked definition framing → add
  `definition_gist` one-line field (HCD/Pedagogy).
- [critical→settled] Calling gist machine-binding would be false → semantic
  binding [PROSE POLICY] + [LLM SELF-MONITORED], structural verdict qualified
  as «zero structural deviations» with explicit non-coverage (Security; all).
- [major→settled] Scenario E named fields would miss gist/future fields →
  field-class rule (Security; all).
- [major→settled] Methodology had no carrier → transient stage-0 header
  declaration, essence floor default, bounded escalation ≤2 candidates only on
  genuine meaning/order/prerequisite tie (Pedagogy/Architect/HCD).
- [major→settled] Duplicates impossible by model; candidate variants drafts
  only, extra senses via `refines`/`extends`; no model edit (all).
- [major→settled] No new weak-spot category; hidden prose prerequisites and
  pseudo-refines synonyms remain declared residuals (all).
- [major→settled] `assistant-contract` 199/200 line budget → condense;
  `material-authoring-modes` 228 lines untouched; no guide pins affected
  (Architect/Security).

## Project-Wide Findings

— None — (no `Project-Wide:` marks in role reviews).

## Post-Council Clarifications

— None — (CA-3 not intended; one operator brief input; no material questions).

## Escalation References

— None —

## Downgraded Critical Findings

— None — (all critical findings carried concrete scenarios and subject IDs).

## Footer

— No cross-session findings. — Cost baseline: duration=12min · touchpoints=1
(operator brief message) · replays=0 [no anomaly detected by operator during
observation; provenance: orchestrator-observed, wal.jsonl timestamps]
