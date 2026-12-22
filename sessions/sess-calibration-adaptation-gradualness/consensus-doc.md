# Consensus Document — sess-calibration-adaptation-gradualness

## Session Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **MODE:** operational/v4.0.0
- **engine:** v4.0.1@1d4f54b
- **arbiter:** n/a (концептуальная проектная сессия, без гейта)
- **brief_version:** 1
- Roles: Architect, Reliability & Security, Human-Centric Designer, Operations Engineer (Core/base) + Learning Scientist, Data Stewardship Compliance (Extended, оператор принял рекомендацию анализатора).

## Decision
Отложенный контракт (`calibration-telemetry` §4, `technician-retention-dynamics` §8) закрывается так: **gradualness ceiling — конфигурируемая величина с контрактной обязательностью наличия** (не чистое обещание, не хардкод в тексте), с default-значениями из §7-семейства |Δspacing| ≤ 1 шаг и |ΔN| ≤ 1 за акт адаптации; **Professor-facing explainability — структурный потолок раскрытия**: набор `{knob_id, old→new, timestamp, diff-ref}` с равенством полей как контрактом и fail-closed отказом на всём запросе шире, без сигнал-причин, без класса сигнала, без направления; канал — ephemeral-render поверх существующего Professor-view, новых хранимых категорий нет.

## Rationale
- Convergent (Architect+R&S+LS): монотонные шаги внутри полов §7 накапливаются («кипение по thousands of cuts») —_series_ легитимных правок ломает режим; защита обязана быть ex ante, поскольку вред быстрого сдвига неотличим от нормальной адаптации (ритм-целостность §9 делает скачок ненаблюдаемым). Чистое «gradually» unpinned-единицей неаудируемо (Architect, high).
- Convergent (все шесть): форма потолка как config-величины с обязательным наличием — delta-check детерминирован из существующих config diffs + CJ, без нового состояния, без фоновых процессов (boundary litmus), и не является гейтом численности (директива 1 соблюдена).
- Convergent (Architect+R&S+DS+HCD→conceded): раскрытие — два слоя: ephemeral-канал + структурный потолок объёма; сигнал-причина = запрещённый proxy-лейбл (`retention-dynamics` §8), поток decay-crossing-раскрытий реконструировал бы наблюдаемый спад (decay-never-observable).
- Ops+DS+Arch converge: значения конфигурации живут в VCS поверх purge (право конфигурации); калибровочно-атрибуционные раскрытия — производные от человека курсовые записи, умирают на course-end purge (аналогия директивы 2, §5); пост-purge gradualness-аудит — документированная честная потеря.
- HCD: доверие Professor держится видимых границ (объявленный потолок, половины §7, монотонность), а не каузальной детализации; чтение причин рискованнее для decay-never-observable, чем полезно.

## Subjects with Outcomes
| Subject | Status | Notes |
|---|---|---|
| SUBJ-001 форма потолка | Agreed | config-величина с контрактной обязательностью наличия; default |Δspacing|≤1, \|ΔN\|≤1 за акт адаптации; величина — не хардкод, пересмотр конфигурацией внутри §7-полов |
| SUBJ-002 совместимость | Agreed | анти-осцилляция прежняя (монотонность+половины+sамозатухание); потолок ≠ скрытый numeric gate (величина рычага, не гейт численности); единица = одна config-запись на рычаг, привязка через CJ-атомарность; «одна запись = одна адаптация» — promise-bound |
| SUBJ-003 explainability | Conditionally Agreed | набор `{knob_id, old→new, timestamp, diff-ref}`, field-set equality + whole-request rejection, fail-closed; класс/направление — post-pilot demand-driven extension; «disclose ≠ act» — явная клауза; остатки в Open Questions |
| SUBJ-004 auditable-vs-promise | Agreed | механически: величина сдвига между diffs, наличие declared cap, монотонность, половины §7; promise-bound (названы явно): атрибуция калибровка-vs-ручная правка, семантика «одна запись = одна адаптация», скорость; честный предел формулируется в контракте |
| SUBJ-005 carrier | Agreed | расширение `calibration-telemetry` §4 (minor bump) — обе отложенные ссылки живут там; `technician-retention-dynamics` §8 deferred-ссылка закрывается pointer-обновлением; гайды ре-пин |

## Conflicts & Disagreements
- SUBJ-002: R&S предлагал live-reset потолка на курсовой границе; Architect возразил (конфиг — проектный артефакт, история в VCS) — разрешено в пользу Architect: величина потолка переживает границу, обнуления нет; судьба откалиброванных значений рычагов — см. Open Questions Q1.
- SUBJ-001: LS предлагал base-senses оговорку; Architect против (нет механического триггера), LS снял сам (куррикулярная, §3 + rejected signal `calibration-telemetry` §2) — конфликт снят в раунде 1.
- SUBJ-003: HCD «класс сигнала» vs DS/Operations запрет — разрешено в пользу запрета (proxy-лейбл); HCD уступил, направление избыточно при монотонности.

## Reservations
- **Reliability & Security:** накопленный путь закрыт лишь частично — контракт обязан явно назвать promise-bound остаток (семантика скорости, атрибуция), молчаливая деградация «gradually» недопустима; pre/post-purge оговорка раскрытия обязательна.
- **Learning Scientist:** два условия — (1) per-актовый cap должен оставаться числом в конфигурации (не размытым «gradually»), (2) явный абзац carrier о судьбе откалиброванных значений и cross-course истории.
- **Architect:** числа |Δ|≤1 не фиксировать текстом контракта как неизменяемые; единица адаптации обязательна к контрактовому закреплению (иначе аудит невоспроизводим).
- **Human-Centric Designer:** post-pilot расширение (класс/направление) не отменятьIde — при появлении потребителей пересмотреть.
- **Operations Engineer:** никакого детектора-сервиса; проверка потолка — часть существующего on-demand аудит-пути.
- **Data Stewardship:** fail-closed и field-set equality — дословно в контракт; атрибуционные записи умирают с курсом.

## Session Terms
- Gradualness ceiling — контрактный потолок скорости изменения рычага за единицу адаптации.
- Рычаг — один из двух разрешённых параметров адаптации: spacing-интервал или порог practice-switch N.
- Кипение по тысячелетию порезов — отказ: серия малых допустимых правок кумулятивно даёт недопустимый сдвиг режима.
- disclose-the-fact — раскрытие только факта сдвига (старое→новое), без персональной причины.
- fail-closed — при сомнении объёма раскрытия информация не выдаётся вовсе.
- config-величина потолка — cap объявлен в конфигурации как величина рычага, не гейт численности (директива 1).
- honest limit — честный предел: механические проверки покрывают структуру; скорость и мотивы — обещания.
- акт адаптации — одна запись конфигурации на один рычаг, привязанная через CJ-атомарность.

## Open Questions
- Q1 (LS/R&S): судьба **откалиброванных значений** рычагов на курсовой границе — возврат к §7-базам (reset) или перенос в новый курс (carry-over)? Cross-course история: VCS-аргумент Ops закрывает величину потолка, но не откалиброванные значения.
- Q2 (R&S): форма закрытия накопленного пути — явно названный promise-bound остаток (принято в решении) достаточен, или после пилота вернуться к кумулятивной границе как configurability-параметру?
- Q3 (HCD/DS): post-pilot расширение раскрытия (класс сигнала/направление) — demand-driven пересмотр; критерий спроса зафиксировать в post-pilot блоке WIP.

## Material Questions (per role)
- Learning Scientist: индекс 0 (Q1 брифа роли — судьба откалиброванных значений, unit ambiguity закрыта).
- Reliability & Security: индекс 1 (live-reset vs carry-over на курсовой границе).
- Остальные роли: — None —.

## Action Items
- Documentation Worker: расширить `calibration-telemetry` §4 (minor bump) — config-обязательный потолок, default-значения как §7-семейные, field-set equality + fail-closed раскрытия, «disclose ≠ act», честный предел + post-purge honest loss, pre/post-purge оговорка раскрытия; changelog + ре-пин затронутых гайдов; `retention-dynamics` §8 deferred-ссылка → pointer на закрытый текст. (приоритет: после approve оператора)
- Orchestrator: WIP — item 5 (AI-2) закрыть; в post-pilot блок добавить Q1–Q3 (судьба откалиброванных значений, накопленный путь, demand-driven расширение раскрытия) параллельно D-6.
- Operator: пилотный прогон — проверить delta-check потолка в on-demand аудит-пути (совместно с baseline-validation slice).

## Task Findings
- [high] Накопленный дрейф внутри полов ломает режим; ex ante ceiling обязателен (R&S critical→принят, Architect поддержал).
- [high] Unpinned-единица «gradually» — невоспроизводимый аудит; единица закрепляется контрактом (Architect).
- [high] Сигнал-причина в раскрытии = proxy-лейбл + реконструкция спада; запрещена fail-closed (DS, R&S).
- [medium] Config diff не различает источник правки; механика аудирует «значение изменилось на X», атрибуция — promise-bound, названо явно (Ops, R&S).
- [medium] Раскрытие без клаузы «disclose ≠ act» рождает ожидание ручного tugging рычагов (HCD).
- [low] Детектор-сервис не строится — on-demand аудит-путь, одиночный локальный пилот (Ops).

## Project-Wide Findings
— None — (ролевые ревью не несли marks `Project-Wide:`)

## Post-Council Clarifications
- [ ] Q1 (Learning Scientist, Reliability & Security): на курсовой границе откалиброванные значения рычагов возвращаются к §7-базам или переносятся в новый курс? · why: определяет текст carrier-абзаца о purge/курсовой границе · Options: [reset к 0.7/N=3/spacing 2 / carry-over с историей в VCS]
- [ ] Q2 (Reliability & Security): после пилота пересматривать ли накопленный путь как отдельный конфигурируемый параметр (cumulative cap), если delta-check покажет медленный легитимный дрейф? · why: решает, остаётся ли остаток навсегда promise-bound · Options: [да, post-pilot review / нет, остаток вечен]

## Escalation References
— None —

## Downgraded Critical Findings
— None — (критическая находка R&S обоснована корректно, сохранена без понижения)

## Footer
— Backlog: нет активных BLG, порождённых этой сессией; BLG-sess-mat-2 остаётся open-with-note (вне области сессии). — Cost baseline: duration=105min · touchpoints=1 · replays=0 [no anomaly detected by operator during observation; provenance: orchestrator-observed, wal.jsonl timestamps]
