# Consensus Document — sess-modeb-negotiation

## Session Provenance
- **worktree-path:** /home/pn/projects/ai_tutor
- **MODE:** operational/v4.0.0
- **engine:** v2.0.0@fallback (`.council/fallback/index.md`)
- **arbiter:** n/a (contract design session, no gate)
- **brief_version:** 2 (CA-3 answers merged: stage-0 BINDING; proposal transient machine-checkable; free-text fields + threat-model extension; Reviewer = second mode of the same Assistant; §2.5 section independent review point, re-negotiation rounds separate acts of will)
- **backlog_id:** — (driven by WIP task «Pilot probe remediation», findings F2/F3 of pilot-001)
- Roles: Architect, Reliability & Security (R&S), Human-Centric Designer (HCD), Operations Engineer (Ops) — Core/base + Learning Scientist / Pedagogy Advisor (Ped, Extended, по анализатору).

## Verdict
**Resolved** (Разрешено): 1 раунд дискуссии; финальные статусы — agree ×4 (Architect, HCD, Ped, Ops-после закрытия точек), concerns ×1 (R&S — две оговорки связаны в текст решений D8/D9); блокировок и оппозиции нет; stance support у всех пяти. Расхождений по subject-ам в финальном раунде не осталось (позиции сошлись на joint-формах).

## Decision

**D1 (SUBJ-02, размещение stage-0 в потоке).** Stage-0 «terminology & structure negotiation» вводится **первым элементом списка стадий внутри `material-authoring-modes` §2.1** (поток = «stage-0 + three named stages»); нумерация §§2.2–2.7 **не сдвигается** (внешние цитаты `weak-spot-typology`, `docent-contract`, `assistant-contract` по номерам остаются валидны; синхронизируется только формулировка названия потока). Stage-0 — стадия рабочего процесса, **никогда не третьи ворота**: двое ворот `material-authoring` §2 остаются единственной семантикой приёмки. Состояние системы: **stateless-with-journal-only-trace** (премисса Mode B «the system carries no step state» сохраняется; журнал — единственный след, см. D4).

**D2 (SUBJ-01, схема предложения).** Закрытый набор полей proposal (structured submission Assistant→Professor до черновика): таблица новых терминов (термин, тип атома, метка происхождения, proposed `requires`), скелет сегментов, инвентарь атомов с маркировкой изобретённых, спорные пункты (contested items). Предложение — **machine-checkable по форме** документ с определённой схемой и **транзиентным жизненным циклом**: живёт ровно время жизни staging-стадии батча, уничтожается автоматически при любом терминальном состоянии батча (`committed` | `discarded`); проверка верности плану consumes proposal BEFORE deletion — часть pre-merge последовательности `material-authoring-modes` §2.3. **Четвёртый постоянный владелец-спецификация ОТКЛОНЁН** (Maximum simplicity; CA-3 Q2). Метка происхождения `origin: source-derived | reorganized | invented` + булев признак «источниковый фрагмент» заменяют carried-in столбец source-frequency; частота — не поле контракта, максимум drilldown-подпись уровня 3. Слот `reorganized` обязан быть видим на stage-0 (заявка авторства переупаковки не прячется в прозу сводки — класс пилотного F3).

**D3 (SUBJ-01/02, binding-план, линия дрейфа, ре-утверждение).** Одобренный план **обязывающий** (CA-3 Q1). Линия применяется механически к диффу множеств идентификаторов (не к чтению прозы):
- **Дрифт** = добавление/удаление/переименование атома, смена типа атома, состав и порядок сегментов, **добавление/удаление ребра `requires`** (явно в обе стороны) относительно утверждённого инвентаря → обязательный раунд ре-утверждения;
- **Разрешённая правка** = формулировки внутри уже утверждённых слотов (тела, обоснования) → обычная корректировка, ноль актов воли;
- **Дельта-канал**: законно открытая при черновике находка (ребро, мост-атом в рамках слота) идёт дешёвым **дельта-запросом** (форма delta-only: только изменённые строки с прежними номерами; полный скелет не рендерится никогда), а не молча и не полным пересмотром;
- **Пакетирование**: после первого дельта-раунда каждый последующий акт несёт все накопленные с прошлого акта дельты одним пакетом; структурный предикат (новое имя вне плана в committed payload) пакетируется постфактум как единый акт с вердиктом Reviewer «DIFF → категория»;
- **Счётчики**: раунды ре-утверждения **не расходуют** бюджет корректирующих раундов батча (иное событие журнала), фиксируются отдельным integer-счётчиком;
- **Потолок**: `renegotiation_rounds_cap` — именованный операционный параметр (per-discipline, курсовой дефолт допустим, прецедент `insufficient_bridge_depth`), `{value: null, required_before_pilot: true}`; владелец правила — `material-authoring-modes` §2.1, значение — операционная конфигурация. Исчерпание → обычный discarded-lifecycle с причиной `renegotiation_cap_reached` + escalation notice (`assistant-contract` §7).
- Аргумент Pedagogy «пост-фактум типология покрывает топологию» сохранён только как объяснение невозможности полной фиксации рёбер на stage-0 (ложная точность), **не** как основание пост-фактум-обхода отклонений от плана.

**D4 (SUBJ-01/05, журнал: идентичность плана).** `material-authoring-contract` §4, событие `submission`, два новых integer-поля: `plan_version_seq` (неубывающий в пределах батча номер версии утверждённого плана) и `renegotiation_rounds` (число актов ре-утверждения). Оба — числа constant-size, лимитам журнала (payload только счётчиками, запрет semantic deltas) соответствуют. Механизмы **комплементарны и оба обязательны**: counter доказывает КАКАЯ версия плана утверждена (идентичность после crash/replay), set-comparison доказывает ЧТО коммит соответствует этой версии (fidelity); counter без сверки — запись об акте без проверки, сверка без counter — сравнение с неверной базовой линией после replay.

**D5 (SUBJ-03, второй тип запроса в `assistant-contract` §3).** `pre-draft negotiation` вводится как второй именованный тип запроса протокола рядом со structured mid-batch clarification. **Жёсткое правило маршрутизации (RelSec)**: канал pre-draft negotiation существует строго до первого draft-прохода батча; после начала черновика терминологические/структурные вопросы идут только через mid-batch clarification (тот же metadata-frame, metadata-not-deltas сохранён); отклонение от binding-плана, вскрытое из уточнения, — не свободный запрос в stage-0, а дельта-раунд ре-утверждения, запускаемый структурным предикатом Reviewer-а (D6), а не свободным текстом канала. Свободный вход renegotiation после начала черновика ОТКЛОНЁН (обход-metadata-вектор).

**D6 (SUBJ-04/07, Reviewer — второй режим того же Assistant).** Reviewer = **второй prompt-контракт того же актора**; новый именованный актёр в глоссарий НЕ вводится (CA-3 Q4). Владеет: (a) **plan-fidelity verification** — set-comparison идентификаторов и рёбер committed batch против утверждённого proposal, вердикт PASS/DIFF + расхождения по категориям в integrity summary; (b) **pre-review обоснований изобретённых атомов** до показа Профессору; (c) **stage-2 logic-review / weak-spot annotation duty** переносится с drafter-а на Reviewer (`material-authoring-modes` §2.1, текст стадии: «Assistant Reviewer logic-review») — автор не проверяет свою работу. Граница режимов: Reviewer читает committed batch и approved proposal как **внешние артефакты**, не память сессии (иначе plan-fidelity вырождается в самопроверку). Маркеры Reviewer-а — **только процесс-атрибуция** («стадия-2 логика проверена режимом Reviewer, не автором черновика»), вердикты `complete/incomplete`; слово «approved» и любые quality-прилагательные в Reviewer-маркерах запрещены. Журнальная наблюдаемость Reviewer-а: счётчики категорий «обоснование present / absent / rejected» (текст обоснований живёт только в staging). Класс гарантий — D10; коррелированные слепые пятна (scenario C) переносом duty **не понижаются**.

**D7 (SUBJ-04, изобретённые атомы как объекты одобрения, `assistant-contract` §2).** Изобретённый атом — именованный **approval object** в split-table: третий визуальный класс поверхности, с отдельным encoding, отличным от advisory self-hallucination сигналов (§7 Labels); advisory-статус сигналов §2 не меняется. Обоснование — **закрытая трёхслотовая форма** (не эссе): учебная цель одной фразой в форме наблюдаемого умения студента; причина отсутствия в источнике (enum: пробел источника / перенос pitfall-а в тренировку / требование моста); тип влияния на граф (enum: `invented-isolated` | `invented-requires`). Рендер: уровень 2 — строка из трёх слотов через разделитель, уровень 3 — те же слоты без свободной прозы. Label (≤20 слов, approval-object, не threat-signal): «Этот атом **предложен** Ассистентом, а не взят из источника — проверьте учебную цель». Invention ≠ injection (scenario A не задействован); pre-review изобретённого контента — обязательное предварительное условие показа Профессору (закрытие пилотного F3).

**D8 (SUBJ-05, approval surface, §2.5).** Секция «Terms introduced/changed in this batch» добавляется в `material-authoring-modes` §2.5 **перед** disposition-секцией; нормативный порядок остальных актов (disposition → annotation → integrity summary → approval act) сохранён. Содержание — **проверка исполнения, не повторное одобрение** (execution-framing): (a) счётчики сверки план/факт («approved invented=N / committed invented=M», integer); (b) список дельт с построчной причиной; формулировка: «исполнение соответствует утверждённому плану: 0 отклонений / список дельт». План-fidelity PASS/DIFF живёт **в integrity summary** (constant-size), одно место — один владелец строки. Independent review point (CA-3 Q5) обеспечивается запретом рендера термина без статуса сверки (иначе — echo и rubber-stamp). Отображение — render-cascade трёх уровней (1: агрегатные счётчики + contested items; 2: инвентарь с метками «[ВЫДУМАНО]» + строки обоснований; 3: полный разбор за drilldown toggle, прецедент progressive disclosure `assistant-contract` §7); **numeric cap таблицы ОТКЛОНЁН** — guard от fatigue механизмом, а не константой; dangling deferral не создается (resolved-as-not-required).

**D9 (SUBJ-01, threat model, `assistant-contract` §4/§6).** Новый **сценарий E — proposal-payload injection**: free-text поля предложения (contested items, rationale, translation clarification) не покрыты носителями A/B (те привязаны к элементам схемы сабмита; расширение A/B ОТКЛОНЕНО — ломает инвариант привязки предиката к элементу схемы). Defense-invariant переиспользует формулировку carry-in elimination сценария A, **двухэтапно**: зачистка на proposal payload (до черновика) → зачистка на final submission (как раньше), оба прогона pass/fail. Red-team corpus §5: один кейс E (закрытая перечислимость сохраняется, расширение ревизионно). Остатки §6/§2.6: **semantic drift** (коммит сохраняет утверждённые идентификаторы, меняет содержание — недетектируем при запрете контент-дельт) — названный residual; **scenario C не понижается** переносом stage-2 duty (расстояние режимов одного актора ≠ независимость); **scenario D**: pre-review Reviewer-а — процессное требование [LLM SELF-MONITORED], не внешний барьер; residual называет D явно, два слоя (advisory-сигналы §2 + pre-review).

**D10 (SUBJ-06, классы обеспеченности §7.10 + draft-exit §7.11).** Marker-rule одной строкой для всего stage-0 контура: **поставка целиком [PROSE POLICY]/[LLM SELF-MONITORED]; токен [MACHINE ENFORCED] разрешён только с суффиксом пути и только когда детерминированный предикат реально lands** — в function inventory Technician-а (будущая минорная ревизия delegatable classes `assistant-contract` §7) или как путь pre-pilot аудитного пакета `assistant-contract` §5 при реальном детерминированном потребителе. Проверка формы схемы (закрытые поля, enum, отсутствие лишних полей, наличие rationale у каждого изобретённого атома) — пункт аудитного пакета §5; полнота содержимого — [PROSE POLICY] навсегда до появления кода. Счётчики (PASS/DIFF, rationale present/absent/rejected) — **данные наблюдаемости, не контроль**: в §2.6/§6 wording «показывают расхождения по категориям», не «проверяют». Draft-exit §7.11: три существующих владельца (никаких sessions-артефактов носителями), именованные параметры с владельцами (`renegotiation_rounds_cap` — §2.1 modes + operational config), ни одного dangling deferral, guide re-pins, regen манифеста, класс-маркеры per claim.

### Отклонённые альтернативы (негативное пространство)
- Перенумерация §2.2–2.7 / новый подраздел §2.0 (мёртвые ссылки в трёх цитирующих спецификациях);
- четвёртый постоянный документ-владелец схемы (contradicts CA-3 Q2 + Maximum simplicity);
- числовой cap таблицы терминов (лишняя настройка + dangling deferral; заменён render-cascade);
- source-frequency как поле контракта (якорь «частое → важное» против реорганизации — смысла Mode B);
- расширение сценариев A/B вместо E (ломает инвариант привязки предикатов §4);
- Reviewer как новый именованный актёр (contradicts CA-3 Q4);
- общий бюджет correction-rounds для renegotiation (silence bias: Assistant побоится звать Профессора);
- свободный renegotiation после начала черновика (обход metadata-окна);
- вердикты Reviewer со словом «approved»/quality-прилагательными (самостирание границы акта воли Профессора).

## Subject outcomes
- SUBJ-01 — agreed (D2, D3, D4, D9).
- SUBJ-02 — agreed (D1, D3).
- SUBJ-03 — agreed (D5).
- SUBJ-04 — agreed (D6, D7, D9).
- SUBJ-05 — agreed (D4, D8).
- SUBJ-06 — agreed (D10).
- SUBJ-07 — agreed (D6).

## Role reservations (связанные в решение)
- **R&S:** (а) счётчики наблюдаемости никогда не описываются как контроль — wording D6/D10 обязателен в ленде (связано с D6/D9/D10); (б) вопрос «кто выполняет carry-in elimination на payload» остаётся привязанным к определению staging-носителя предложения; пока carrier не назван в ленде, строки counters не должны создаваться (не рисовать проверку, которой нет в конвейере) (связано с D2/D9).
- **Ops:** оба critical (доказуемая идентичность утверждённого плана; недвусмысленный жизненный цикл предложения) требуют явного контрактного текста при лендинге, а не только согласия обсуждения: формулировки D2 (порядок «fidelity-check before deletion») и D4 (два integer-поля `submission`) — обязательные строки changeset-а.

## Open Questions
- Q1 (R&S): один Reviewer prompt-contract или два независимых чек-листа (plan-fidelity против stage-2) для снижения mutual-miss внутри самого Reviewer-а — решается при написании prompt-контрактов (audit-пакет §5 задаёт пункты); на контрактный текст не влияет.
- Q2 (HCD): план-fidelity verdict — на том же экране, где сверка терминов, или только журнальный integer-count — вопрос калибровки доверия, решается при лендинге §2.5 в пределах D8 (оба варианта совместимы с D8).
- Q3 (Ops/HCD): механизм носления значений операционных параметров (`defaults/`) — механика поставки, вне предмета контракта.

## Action Items
1. Landing изменений через Documentation Worker после operator approve, ОДИН атомарный коммит: `material-authoring-modes` §2.1 (stage-0 + drift line + lifecycle + Reviewer stage-2 формулировка) и §2.5 (секция + render-cascade), `assistant-contract` §2 (approval objects, Reviewer split-table), §3 (второй тип запроса + routing), §4 (scenario E), §5 (аудит-пункт схемы + кейс корпуса), §6 (residuals D/C/semantic-drift), §7 (класс-маркеры, label); `material-authoring-modes` §2.6 (два residual-слоя); `material-authoring-contract` §3–§4 (lifecycle-строка + два integer-поля `submission`); guide re-pins + `gen_manifest.py --root . --write`; draft-exit §7.11; контроль длины строк (203/197 — net-neutral правки, при переполнении — обоснованный сплит). (scope: task)
2. После лендинга — WIP item 3: `pilot-course/AGENTS.md` (contour stage-0 + запрет тихих format-workarounds, coordinated act по его правилу 4). (scope: task)
3. WIP item 4: retro-apply batch-01 через stage-0 (термины + инвентарь с двумя изобретёнными заданиями + JSX-мост), первый живой прогон нового контура. (scope: task)
4. Реестр отложенных слотов: `renegotiation_rounds_cap` (+per-discipline значения). (scope: task)

## Task Findings
- [critical→settled] Двойная точка суждения о терминах (stage-0 + §2.5) без сверки план/факт = легализованный rubber-stamp → execution-framing + запрет рендера без статуса (HCD).
- [critical→settled] Журнал presence+counts не доказывает, КАКОЙ план одобрен; хэш запрещён ban-ом → integer `plan_version_seq` (Ops).
- [critical→settled] Жизненный цикл транзиентного предложения undefined на границе batch → staging-lifetime + fidelity-check before deletion (Ops, Architect).
- [critical→settled] Binding-план без предиката сверки = декорация → set-comparison идентификаторов как единственная честная машинная форма; semantic drift — названный residual (R&S).
- [high] Свободный renegotiation после начала черновика — обход metadata-окна → жёсткий routing (R&S, HCD conceded).
- [high] Перенос stage-2 duty не понижает scenario C; pre-review того же актора не закрывает scenario D → честные residuals (R&S, Ped).
- [high] source-frequency якорит копирование источника против смысла Mode B → origin-метка (Ped, Architect+HCD conceded).
- [medium] Quality-прилагательные Reviewer-а читаются как «vetted» → process-attribution, banned lexicon (Ped, HCD).
- [medium] Reviewer без журнального следа ненаблюдаем → счётчики категорий (Ops, R&S оговорка wording).
- [medium] Класс [MACHINE ENFORCED] без пути вызова — дефект класса BLG-sess-sel-1 → marker-rule D10 (RelSec/Ops, Ped conceded).

## Project-Wide Findings
— None — (ролевые ревью не несли marks `Project-Wide:`)

## Post-Council Clarifications
— None — (CA-3 пройден до Phase 1; остаточных material-вопросов финальные ревью не заявили)

## Escalation References
— None —

## Downgraded Critical Findings
— None — (все critical несли обоснование: конкретный сценарий отказа + subjects)

## Footer
— No cross-session findings. — Cost baseline: duration=31min · touchpoints=1 (CA-3 delivery) · replays=0 [no anomaly detected by operator during observation; provenance: orchestrator-observed, wal.jsonl timestamps]
