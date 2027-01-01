# Comando 03: Crear Requerimiento (`REQ-EXT-*`)

Ejecuta `espec req:new --title "..." --impact MAJOR|MINOR|PATCH --scope ... --target-version vX.Y.Z` (añade `--with-change-spec` en `MAJOR`/`MINOR`).

- **Modo `single-file` vs `--per-file` (alias `--multi-file`):** por defecto escribe en `docs/backlog/pending.md`; usa `--per-file` (o `backlog.mode: multi-file` en `.spec/config.yaml`) cuando haya trabajo paralelo o múltiples requerimientos concurrentes para aislar cada ítem en `docs/backlog/items/REQ-EXT-*.md`.
- **Sincronización y SemVer:** `espec req:new` ejecuta `espec sync` automáticamente, actualizando `<!-- SYNC:ITEMS:START/END -->` en `pending.md` con agrupación por `## Milestone vX.Y.Z` e Impacto Máximo Agregado (`MAJOR` > `MINOR` > `PATCH`) para calcular el siguiente bump SemVer. Verifica trazabilidad completa hacia `UF-*`, `UC-*` y `docs/technical/*`.
