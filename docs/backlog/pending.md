# Backlog Activo (`REQ-EXT-*`) — extension-spec

> Requerimientos activos del propio framework `extension-spec` agrupados por `## Milestone vX.Y.Z`.

<!-- SYNC:ITEMS:START -->
## Milestone v1.4.0

> **Impacto Máximo Agregado (SemVer):** `MINOR` (1 ítem(s))

| ID | Título | Prioridad | Impacto | Alcance | Origen |
| :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-EXT-CORE-001 | Unificación de backlog --per-file y bloque SYNC:ITEMS en pending.md | P1 | MINOR | full-feature | `pending.md` (inline) |

<!-- SYNC:ITEMS:END -->

## Milestone v1.4.0

### REQ-EXT-CORE-001: Unificación de backlog --per-file y bloque SYNC:ITEMS en pending.md
- **Prioridad:** P1 | **Impacto:** MINOR | **Alcance:** full-feature
- **Versión Objetivo:** v1.4.0
- **Contextos Afectados:** core
- **Referencias Funcionales:** `UC`: N/A | `UF`: N/A
- **Referencias Técnicas:** `ARCHITECTURE.md`, `ROADMAP.md`

- [x] Soporte `--per-file` (alias `--multi-file`) en `espec req:new` con auto-sync
- [x] Bloque `<!-- SYNC:ITEMS:START/END -->` agrupado por Milestone con Impacto Máximo Agregado
- [x] Verificación en `espec check` para ítems en `docs/backlog/items/` fuera de sincronía
