# Guía 04: CLI, Harnesses y Contratos — extension-spec

## 1. Subcomandos del CLI (`extension-spec` / `espec`)

| Subcomando | Flags Principales | Función |
| :--- | :--- | :--- |
| `espec init` | `--dir`, `--ecosystem`, `--ui-toolkit`, `--harness`, `--versioning`, `--ci github` | Inicializa `.spec/`, `docs/`, harnesses, hooks y CI. |
| `espec update` | `--dir`, `--harness`, `--refresh-stack`, `--dry-run` | Actualiza blueprints, skills, hooks y reglas sin borrar personalizaciones. |
| `espec bootstrap` | `--dir` | Escanea proyecto existente MV2/MV3 y genera `.spec/bootstrap-report.md`. |
| `espec req:new` | `--title`, `--impact`, `--scope`, `--context`, `--target-version`, `--with-change-spec`, `--scaffold-specs`, `--from-audit`, `--per-file` (`--multi-file`) | Registra un nuevo `REQ-EXT-*` bajo `## Milestone vX.Y.Z` o `items/REQ-EXT-*.md` y ejecuta `espec sync`. |
| `espec sync` | `--dir`, `--export-tokens` | Sincroniza índices (`backlog`, `functional`, `design`), bloque `SYNC:ITEMS` en `pending.md` y exporta `tokens.json` W3C DTCG. |
| `espec check` | `--staged`, `--strict-tokens`, `--check-boundaries`, `--check-manifest`, `--check-bundles`, `--security`, `--strict-backlog`, `--warn-only`, `--guard-path`, `--hook-mode` | Ejecuta validaciones deterministas Draft-07, MV3, fronteras, bundles y compuerta `PreToolUse`. |
| `espec resolve` | `REQ_ID`, `--dir`, `--bump X.Y.Z` | Emite Checklist `Pre-Resolve`, cierra hacia `changelog.md` y sincroniza `package.json`, `manifest.json` y `.spec/config.yaml`. |

## 2. Ecosistemas WebExtension y Toolkits UI Soportados

- **Frameworks (`ecosystem`):** `wxt`, `vite-crxjs`, `plasmo`, `extension-js`, `webpack-webext`, `esbuild-webext`, `vanilla-mv3`.
- **UI Toolkits (`ui_toolkit`):** `react`, `vue`, `svelte`, `solid`, `preact`, `vanilla`.
- **Navegadores (`browsers`):** `chromium`, `firefox` (y `safari` planificado en `v1.1+`).

## 3. Catálogo de los 9 JSON Schemas Draft-07 (`schemas/`)

1. `schemas/requirement.schema.json`
2. `schemas/use-case.schema.json`
3. `schemas/user-flow.schema.json`
4. `schemas/design/tokens-and-themes.schema.json`
5. `schemas/technical/tech-stack.schema.json`
6. `schemas/technical/extension-architecture.schema.json`
7. `schemas/technical/permissions-and-security.schema.json`
8. `schemas/technical/storage-and-sync.schema.json`
9. `schemas/technical/packaging-and-store-release.schema.json`

## 4. Matriz de los 5 Harnesses Soportados

| Harness | Reglas / Comandos | `PreToolUse` y `Stop` (`--format`) |
| :--- | :--- | :--- |
| **Antigravity** | `.agents/rules/extension-spec.md`, `.agents/skills/` | `.agents/hooks.json` (`antigravity`) |
| **Claude Code** | `CLAUDE.md`, `.claude/commands/ext-*.md` | `.claude/settings.json` (`claude`, merge seguro) |
| **Cursor** | `.cursor/rules/extension-spec.mdc`, `.cursor/commands/ext-*.md` | `.cursor/hooks.json` (`cursor`, merge seguro) |
| **Grok Build** | Hooks dedicados (ejecutar `/hooks-trust`) | `.grok/hooks/extension-spec-backlog-guard.json` (`grok`, `stderr` + exit `2`) |
| **Windsurf** | `.windsurfrules`, `.windsurf/workflows/ext-*.md` | N/A (reglas + workflows + `pre-commit`) |

## 5. Modos de Backlog (`single-file` vs `--per-file`) y SemVer

- Usa `single-file` (por defecto en `docs/backlog/pending.md`) para cambios secuenciales y `--per-file` (alias `--multi-file`, o `backlog.mode: multi-file` en `.spec/config.yaml`) para aislar cada `REQ-EXT-*` en `docs/backlog/items/REQ-EXT-*.md` sin conflictos de merge.
- El bloque gestionado `<!-- SYNC:ITEMS:START/END -->` en `docs/backlog/pending.md` consolida ambos orígenes por `## Milestone vX.Y.Z` y reporta el **Impacto Máximo Agregado** (`MAJOR` > `MINOR` > `PATCH`), definiendo el próximo bump SemVer.
