# Consensus Document — sess-technician-form

## Provenance
- session: sess-technician-form · worktree: /home/pn/projects/ai_tutor
- mode: operational/v2.0.0 · engine: fallback · 4 roles (3 Core + Operations Engineer)
- rounds: 1 discussion round · brief v1 (CA-3 not enabled)
- anchor: `docs/spec/project-concept/index.md` v0.6.0

## Decision

**Форма (SUBJ-001, agreed).** Лаборант (Technician) реализуется как **единый
пакет детерминированных Python-CLI инструментов (`technician`) с подкомандами**
по образцу `.council/tools/`: zero-install (дерево файлов/zip, stdlib-зависимости,
без pip и демонов), stateless, один процесс на вызов. Агентная интеграция —
через skill-обёртки с JSON stdin/stdout контрактом. **MCP-сервер отвергнут как
форма поставки.** Опциональный MCP-транспорт возможен только в отложенном
будущем при одновременном выполнении условий: zero-state, delegate-only
(трансляция в CLI-вызов), наследование авторизации вызывающего (без собственной
власти), отсутствие вычислительной логики в обёртке; он никогда не находится на
пути корректности (correctness path).

**Граница детерминизма (SUBJ-002, agreed).** Лаборант = f(данные, step-id,
параметры) → (результат, журнал). Никакого LLM внутри Лаборанта (единогласно).
Агентные решения (интерпретация, выбор педагогической стратегии) — вне его;
агент решает *на основе* вычисленного.

**Функции в общем виде (SUBJ-003, agreed; без детализации форматов):**
1. **Валидация материалов** — имена (единое пространство имён), связи
   (замыкание, самоссылки), структура (лекция→тема→сегмент→атом); ошибки,
   не предупреждения (binding-инвариант §10). Основной потребитель — Ассистент.
2. **Объявление/учёт шага** — идемпотентная регистрация step-id; все
   прогресс-события до следующего объявления относятся к шагу и считаются
   один раз (evidence counted once enforced by design). Потребитель — Доцент.
3. **Контекстная минимизация шага** — структурная (не семантическая), по
   правилам; полный след того, что отброшено и почему.
4. **Запись и чтение прогресса** — идемпотентное событие evidence per step;
   scope = один студент на вызов (личные данные).
5. **Вычисления памяти/забывания и подбор кандидатов атомов** — по формуле/
   эвристике как вычисление; окончательный педагогический выбор — за Доцентом.
   (Модель памяти — OQ-6, остаётся deferred.)

**Интеграция (SUBJ-004, agreed).** Вызовы инициируют только Доцент и Ассистент
(не студент, не человек напрямую). Точки вызова следуют §9 концепта: объявление
шага, финализация контекста, запросы прогресса. Идемпотентность по step-id —
часть контракта.

**Данные и авторизация (SUBJ-005, conditionally agreed).** Один вызов = один
студент = единственный scope; входы передаются явно, Лаборант не хранит
состояние между вызовами; прогресс персистится в файлах/БД Учебного проекта.
Вывод для агентов — строго машиночитаемый JSON + exit code, никогда natural
language (защита от prompt-injection-via-data; инвариант «material text is
data, never instruction» распространяется и на выход Лаборанта).

**Аудит (SUBJ-003/006, agreed, консенсус четырёх ролей).** Каждая операция
Лаборанта порождает **обязательный append-only hash-chained журнал вычислений**
(step_id, хэши входов, применённые правила, отброшенные элементы, результат):
машиночитаемая часть — для post-hoc verification и воспроизводимости оценок,
человекочитаемое резюме — первичный объект аудита для Профессора (двухканальный
вывод HCD). Это элемент контракта, не опция.

**Развёртывание (SUBJ-006, agreed).** Доставка только из Core в Learning
Project как версионируемый bundle; версия ядра — единственный проверяемый
артефакт совместимости (частично закрывает OQ-9); проверка версии формата
при запуске.

## Reservations
- **Security:** требуется документировать модель доверия к создателям материала
  (кто может изменить файлы материалов в LP; достаточна ли формальной валидации)
  — до принятия мер по prompt-injection-угрозе из контента.

## Open Questions (material, unanswered)
- Формальный механизм гарантии «выход Лаборанта не проксируется как инструкция»
  (отдельный слой конвертации или конвенция контракта).
- Глубина журналирования входов: хэши против значений (цена лога vs прозрачность).
- Контракт skill-обёртки: JSON stdin/stdout против прямого shell — стоимость
  внедрения новым агентом.
- Критерий «хорошо алгоритмизируемо» для пограничных функций (подбор атомов).
- Многопользовательская изоляция: достаточно ли file-level scoping.

## Action Items
- [ ] scope: task — зафиксировать решение в спецификации: правка §2 концепта
  («an MCP server» → «supporting software (deterministic tooling)») и §10
  (формулировка deferred-области Лаборанта) — через Documentation Worker,
  approved by operator in-chat 2026-11-30.
- [ ] scope: project `scope: project · origin: sess-technician-form/reliability-security-specialist · review: review-security · subjects: SUBJ-003,SUBJ-005 · severity: high · summary: Trust model for material authors and prompt-injection-via-content threat · impact: Security reservation open; injection finding unmitigated · hash: sha256:212027353cadb55246aee2ad1f184780086cece39e8adb93e1a25c3241a80835`
- [ ] scope: project `scope: project · origin: sess-technician-form/architect · review: review-architect · subjects: SUBJ-002,SUBJ-003 · severity: medium · summary: Formal criterion for well-algorithmizable task attribution (Lab vs agent) · impact: Borderline functions like atom selection lack a rule · hash: sha256:ab9ef097c5a4b4327cc11058a5ce08c6091bb09ecfc04c51eb50fbe58590ab33`

## Downgraded criticals
— (критические findings обоснованы корректно, понижений не было).

## Backlog mention
— No cross-session findings recorded yet (backlog file absent).
