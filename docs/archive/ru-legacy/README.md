# RU Legacy Mirror Tree (retired)

This folder is the retired **1:1 EN↔RU translation mirror** (`docs/ru/`) of the
ai_tutor project documents, retired by consensus `sess-doc-redesign-spec-guide`
(2026-11-27) and archived on the host during the council-dist 0.2.0 (framework
v2.0.0) Spec+Guide migration (2026-11-30). It is **observational history, not a
manifest-tracked corpus** and not authority: the Spec + Guide model replaced it —
formal specs under `docs/spec/` (English) and human guides under `docs/guide/`
(Russian, derivative via `spec_refs`), which are **not** translations of each
other (`documentation-rules` §2.1, §3).

## Provenance

- **Origin:** the `docs/ru/` subtree, mechanically mirrored from the former
  `docs/en/` tree by the external Translation Project (`techdoc-translator`,
  ADR-014) and the Documentation Worker `create_ru` workflow.
- **Retirement:** the Translation Project engine and its lock
  (`defaults/translation.lock`) were removed from the dist channel in
  council-dist 0.2.0 (RUNBOOK §7); the engine's retired-vendor recovery is via
  the host's `.council/backup-1796013160/` and git history.
- **Content:** `glossary/index-RU.md` (v0.2.0), `project-concept/index-RU.md`
  (v0.4.0), frozen at the moment of retirement.

Do not update these files; do not treat them as translation targets. Russian
terminology flows from the parenthesized equivalents in `docs/spec/glossary/`
per `documentation-rules` §4.1.
