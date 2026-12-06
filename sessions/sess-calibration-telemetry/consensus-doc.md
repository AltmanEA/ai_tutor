# Consensus Document — Механизм калибровочной телеметрии
session-id: sess-calibration-telemetry
date: 2026-12-05
engine: v2.0.0 (fallback, 5 roles)
verdict: Resolved
brief_version: 2 (CA-3 amendment merged)
prev-consensus-boundary: technician-retention-dynamics 0.1.0 §7–§9

## Провенанс
- worktree-path: /home/pn/projects/ai_tutor
- mode: operational · engine v2.0.0 · arbiter: n/a (концептуальная сессия)
- роли: Architect, RelSec, Human-Centric Designer, Data Stewardship,
  Learning Scientist (Pedagogy)
- роунды: Phase 2 (индивидуальное) + 1 раунд дискуссии; CA-3 clarification
  pass выполнен (5 сигналов, 5 вопросов, 4 ответа оператора merged)

## Норматив разрешения «число vs не-число» (операторская власть)
Директивы оператора 1–2 убирают регламенты, завязанные на **количество
студентов / курсов / прогонов** (k-анонимность, мин-размер когорты, n≥N
до первой калибровки, триггеры по числу курсов). Операторский ruling
Conflict A дополнительно убирает **структурные pre-publication гейты**
(«минимум X паттернов/единиц перед публикацией»): их в контракте нет.
Допустимы только **не-гейт предикаты структуры над доказательствами одного
студента**, используемые как операторская эвристика/определение, а не как
автоматический блок (например, construct-validity cross-item «более одного
item_id» в SUBJ-004). Окончательное решение о сдвиге базового значения —
всегда человек-оператор.

---

## Task Findings (решения по subject)

### SUBJ-001 — набор индивидуальных сигналов
- **failure-run-length** — ВЫЖИВАЕТ. Выводится из хранимых токенов
  (`outcome`, `item_id`), с cross-item guardом (серия по разным item_id).
- **decay-crossing-rate** — ВЫЖИВАЕТ как кандидат. Измеримая величина;
  релевантность преимущественно для spacing, слабая для N (Architect/LS).
  Оговорка зафиксирована.
- **time-to-familiarity** — УСЛОВНО выживает. Требует `timestamp-of-
  first-inclusion` из knowledge model как read-path-читаемого источника
  метаданных. **Условие выживания:** если knowledge model не предоставляет такого
  интерфейса чтения, сигнал ОТБРАКОВЫВАЕТСЯ (скрытый шов запрещён §8;
  implicit-допущение запрещено). → выносится как AI (проверка KM-интерфейса).
- **frequency-base-sense-review («частота обзора базовых смыслов»)** —
  ПОЛНОСТЬЮ ОТБРАКОВАН (операторский ruling Conflict B): не считается, нигде
  не показывается, даже observational-only запрещён (риск косвенной
  демаскировки). Основания (консенсус 5/5): конфаунд состава программы,
  соседство с профилированием, farming-вектор, усилитель раскачки.

### SUBJ-002 — замыкание контура адаптации
- **Режим сбора = on-demand recomputation** (контрактный уровень): сигналы —
  pure view, пересчёт на запрос поверх stored tokens + journal events +
  wall-clock; **ноль writes на read-path**. Background-агрегация — деталь
  реализации конвейера вне canonical store, вне поверхности контракта.
- **Два рычага** (spacing, practice-switch N), только они; монотонно, в
  пределах полов §7, читаются из конфигурации. Technician считает, Docent
  решает, Professor конфигурирует.
- **Provenance параметров** — через diff'ы конфигурационного файла + pinning
  на `t_ref` (существующий артефакт; НЕ новая хранимая категория). Смена
  значения параметра — auditable через config-diffs; **политика скорости
  смены — promise-bound.**
- **Квантифицированный потолок изменения за сессию + explainability** —
  ВНЕ области (директива 3 → отдельная сессия). Целочисленность spacing
  (progressive ≤1 шаг) трактуется как *формат целочисленного рычага*, а не
  как потолок скорости; отдельный потолок — в вынесенной сессии.
- **Анти-раскачка** — комбинации монотонности + полов §7 + самодемпфирования
  от diminishing-refresh **достаточно**; дополнительных численных гейтов нет.

### SUBJ-003 — агрегатный слой и firewall
- **Firewall = единственная read-path-операция** query-time деривации, из тех
  же view, что доступны Professor. Никаких cache/async-write на read-path.
  Дисциплина firewall при background-writes — promise-bound.
- **Claim «агрегаты — не персональные данные» (абсолютный) СНЯТ.** Заменён:
  (a) нейтральное курс-жизненное утверждение — агрегаты живут и умирают
  вместе с course purge (директива 2, без independent retention basis);
  (b) **условный non-personal clause:** агрегат сохраняет non-PD-статус пока
  гранулярность бинирования не допускает элиминационной реконструкции
  идентифицируемой подгруппы при известном составе курса И оператор не
  скрещивает срез с внешними логами; при нарушении — деградация статуса до
  `restricted-data` с тем же курс-lifecycle и более грубой видимостью среза.
- **Структурная pre-publication проверка** — **УДАЛЕНА** (операторский
  ruling Conflict A: позиция Architect). Никаких инвариантов вида
  «минимум X паттернов/единиц перед публикацией» в контракте нет.
  Обезличенность поддерживается только условным non-personal clause выше
  (человеческое суждение оператора), без структурных гейтов.
- **Audit-запись акта агрегации** — разрешена ТОЛЬКО внутри существующего
  step audit journal (append-only, audit-only класс), без новой категории, и
  только если реализуется **background**конвейер (акт со writes). При чистом
  on-demand-режиме акта агрегации со writes нет → записи не требуется.
  Содержание: `{ts, bin_count, payload_hash}`; запрещены per-student
  идентификаторы, маппинг членства в бины, значения статистик.

### SUBJ-004 — наблюдаемый срез оператора для валидации базовых значений
- **Решает человек-оператор**, не автоматический decision rule (директива 1).
- Наблюдаемый срез — распределения/квантили трёх выживших сигналов по прогону;
  оператор сужает по ним базовые значения в пределах §7.
- **Construct-validity фильтр (без численности):** clustering неудач на одних и
  тех же `item_id` → атрибуция curriculum defect (отбраковать); неудачи по
  разным `item_id` (≥2 = «более одного наблюдения») → genuine паттерн
  студента. Это предикат структуры, не гейт численности.
- **n≥15 отклонён** (Architect, обосновано) как скрытый количественный гейт.
- Кредитибилити-аудит D-6 (неразличимость Professor-default фрейминга):
  здесь только измерительные hooks; решение — WIP item 2.

### SUBJ-005 — split auditable-vs-promise (паттерн annex §9)
- **Auditable (механически):** детерминизм output content (replay),
  provenance параметров через config-diffs.
- **Promise-bound (самообязательство, форензики нет):** дисциплина уничтожения
  сырых per-student записей (disk-zero), честность тайминга конвейера,
  целостность ритма (no observable step-change / decay-never-observable),
  дисциплина firewall при background-writes.
- **Honest-loss** формулировки там, где форензика недостижима (parallels
  write-gates zero-token / read-path consistency-not-authentication).

---

## Project-Wide Findings
(операторский ruling 2026-12-05: `DISMISS: 1 · DISMISS: 2` — обе находки
отклонены, в backlog не promoted)
- [dismissed] BLG-new-1 · high · зависимость time-to-familiarity от KM-интерфейса
  — остаётся task-уровнем (AI-1), не project-wide.
- [dismissed] BLG-new-2 · medium · принцип «инвариант vs регламент численности»
  — разрешён ad hoc операторским ruling Conflict A, не канонизируется.

## Reservations — разрешены оператором (2026-12-05)
- **Conflict A (SUBJ-003):** **ЗАКРЫТ. Рuling: правило удалено совсем**
  (позиция Architect). Никаких структурных pre-publication гейтов
  («минимум X паттернов/единиц») в контракте; обезличенность — только
  условный non-personal clause + человеческое суждение оператора.
- **Conflict B (SUBJ-001):** **ЗАКРЫТ. Ruling: полная отбраковка**
  (позиция Data Stewardship). Сигнал «частота обзора базовых смыслов»
  не считается и не показывается; observational-only запрещён.
- **Residual (SUBJ-003, приватность):** re-identification при снятии k
  mitigated лишь условным clause + человеческим суждением оператора.
  Остаточный риск **принят оператором** (он же судья прогонов).

## Open Questions
- KM предоставляет ли timestamp-of-first-inclusion (решает SUBJ-001.3).
- Граница «агрегат деградировал в ПД» — ситуационно определяет оператор;
  автоматический триггер запрещён директивой 1.

## Action Items
- AI-1 (task): проверить интерфейс knowledge model на timestamp-of-first-
  inclusion; по результату — time-to-familiarity выживает или отбракован.
- AI-2 (project): отдельная сессия «gradualness ceiling + explainability»
  (директива 3) — spacing/N потолок скорости смены, право Professor'а видеть
  причину сдвига.
- AI-3 (project): кредитибилити-аудит D-6 (WIP item 2) — измерительные hooks
  заложены, решение там же.
- AI-4 (task): при amendment `technician-retention-dynamics` §8 — зафиксировать
  операторские директивы 1–2 (снятие k-регламентов, агрегаты живут с курсом).

## Visibility loop
No cross-session findings resolved since previous session (первичный capture).

## Downgraded critical findings (прозрачность)
- RelSec Phase-2 critical «re-identification» переклассифицирован в high после
  снятия k директивой оператора (защита удалена легитимно; residual принят).
- DS Phase-2 critical→high: claim-размывание после условной переформулировки.
