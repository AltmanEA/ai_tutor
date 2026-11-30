# WIP

## Split project-concept (line-count §7.3)

После sess-docent-explanation-grounding (commit 8adc592) спека содержит 229
content-строк при лимите 200; на HEAD-до-сессии файл стоял ровно на границе.
Оператор решил (decision A): land консенсуса отдельно, split — отдельным
changeset.

1. [ ] Выбрать точку split (кандидаты: `knowledge-model` = §4–§7 ~90 строк;
     `learning-process` = §8–§9 ~50 строк; конденсация §10 без split)
2. [ ] Провести split через Documentation Worker (правки cross-refs, bump'ы,
     регенерация манифеста — один атомарный коммит)
3. [ ] Пересобрать `guide-material-format` spec_refs (pin'ы устарели: 0.6.0/
     0.3.0; advisory guide-stale) — совместить с коммитом split
