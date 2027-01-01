# Registro de Cambios (Changelog)

Todos los cambios notables en `extension-spec` se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto se adhiere a [Semantic Versioning 2.0.0](https://semver.org/lang/es/).

---

## Guía de Versionamiento Semántico (SemVer)

- **MAJOR (x.0.0):** Cambios que rompen la compatibilidad hacia atrás en estructura (`.spec/`, `docs/`), campos obligatorios de `schemas/` o contratos públicos del CLI (`extension-spec` / `espec`).
- **MINOR (0.x.0):** Nuevas capacidades compatibles hacia atrás (nuevos perfiles de extensión, nuevos blueprints, comandos o validaciones opcionales).
- **PATCH (0.0.x):** Correcciones y mejoras internas compatibles hacia atrás.

---

## [Unreleased]

### Added
- Soporte `--per-file` (alias `--multi-file`, `dest="per_file"`, `default=None`) en `espec req:new` con fallback a `backlog.mode: multi-file` en `.spec/config.yaml` y ejecución automática de `espec sync`.
- Bloque gestionado `<!-- SYNC:ITEMS:START --> ... <!-- SYNC:ITEMS:END -->` en `docs/backlog/pending.md` generado por `espec sync`, agrupado por `## Milestone vX.Y.Z` en orden SemVer ascendente, con enlaces relativos `[REQ-EXT-...](items/REQ-EXT-....md)` e Impacto Máximo Agregado (`MAJOR` > `MINOR` > `PATCH`) por Milestone.
- Verificación en `espec check` para detectar ítems en `docs/backlog/items/REQ-EXT-*.md` ausentes de `<!-- SYNC:ITEMS:START/END -->` en `pending.md` (`[WARN]` por defecto, `[ERROR]` con `--strict-backlog`).
- Backlog propio del framework en `docs/backlog/pending.md`, `docs/backlog/index.md` y `docs/backlog/changelog.md` para `v1.4.0`.
- Suite `cli/tests/test_per_file_and_pending_sync.py` cubriendo `--per-file`, agrupación SemVer e impacto máximo, `resolve` y detección de desincronización en `check`.
- Sugerencia automática `[RELEASE-HINT]` en `espec resolve` (`cli/extension_spec/commands/resolve_cmd.py`) cuando se cierra el último requerimiento de un Milestone o se ejecuta con `--bump`, proponiendo `git tag -a`, `git push origin main --follow-tags` y `gh release create`, e `[INFO]` de ítems restantes cuando aún quedan requerimientos activos en el hito.
- Suite `cli/tests/test_release_hint.py` cubriendo ítem intermedio en Milestone, ítem final sin `--bump` y resolución con `--bump`.

### Changed
- Actualización de `templates/.spec/docs/backlog/pending.md`, `agent-prompts/AGENTS.md`, `agent-prompts/commands/03_create_requirement.md`, `templates/.spec/skills/extension-spec/SKILL.md`, `guides/03-daily-workflow-two-speeds.md` y `guides/04-cli-harnesses-and-contracts.md` documentando `single-file` vs `--per-file` y el cálculo del próximo bump SemVer desde `SYNC:ITEMS`.
- Actualización de `templates/.spec/skills/extension-release/SKILL.md` con el modelo de promoción por ramas y tags (`PR -> CI`, `main -> pre-release/RC`, `tag vX.Y.Z -> Store ZIPs + gh release create`), auditoría `gh variable list` / `gh secret list` y checklist de cierre de 5 pasos.
- Actualización de `agent-prompts/AGENTS.md`, `agent-prompts/commands/04_execute_requirement.md` y `guides/03-daily-workflow-two-speeds.md` indicando que ante `[RELEASE-HINT]` el agente debe proponer al usuario la creación del tag y GitHub Release tras integrar en `main` (sin crear ni hacer push de tags silenciosamente).

---

## [1.3.0] - 2027-01-01

### Fixed
- Ajuste de `.github/workflows/ci.yml`: matriz de Python actualizada a `["3.11", "3.13"]`, `fail-fast: false`, filtros `feat/**` en `push` y `main` en `pull_request`, y corrección del paso `Build Hatchling package` eliminando la condición `runner.os == 'ubuntu-latest'` para ejecutar `python -m build` en toda la matriz.

### Added
- Regla en `.agents/rules/repo-workflow.md` exigiendo la actualización atómica del campo `version` en `pyproject.toml` mediante `python scripts/bump_version.py <X.Y.Z>` antes de integrar cambios hacia `main`.
- **Wave 7 (`REQ-FW-011` a `REQ-FW-012`):** detección de navegadores (`chromium`, `firefox`, `safari`) en `ecosystem_detector.py`, sincronización de `CFBundleShortVersionString` en `Info.plist` dentro de `version_extractor.py`, soporte `safari-app-store` en `packaging-and-store-release.schema.json`, contratos `native_messaging_hosts` y `declarative_net_request` / `user_scripts_enabled` en esquemas técnicos y blueprint `_template_native_messaging.md`.
- **Wave 6 (`REQ-FW-006` a `REQ-FW-010`):** cruce determinista de permisos `manifest.json` <-> `permissions-and-security.md` <-> APIs `chrome.*`, detección estática de sinks XSS (`innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `dangerouslySetInnerHTML`) y validación del Bus de Mensajes Tipado en `boundary_checker.py`; soporte de manifiestos WXT/Plasmo y auditoría `--check-bundles` en `schema_validator.py` y `check_cmd.py`; y suites de pruebas unitarias/E2E de referencia en `examples/sample-wxt-extension/tests/` y `examples/sample-vanilla-mv3-extension/tests/`.
- **Wave 5 (`REQ-FW-001` a `REQ-FW-005`):** validación de `pending.md`/`items/*.md` contra `schemas/requirement.schema.json`, validación de bloques Mermaid y enlaces Markdown en `check_cmd.py`; escaneo `--staged` en `secret_scanner.py` y soporte `pnpm`/`yarn`/Dependabot (`gh`) en `local_audit.py`; flags de ergonomía en `init` (`-i/-f/--mode`), `update` (`--ci`), `bootstrap` (`--mode/--reset`, inventario MV3 y *doc drift*), auto-sync y limpieza de milestones en `resolve_cmd.py`; y compuerta granular por `Contextos Afectados` en `evaluate_guard_path` (`34/34` pruebas en verde).
- Planificación en `ROADMAP.md` de las oleadas **Wave 5** (`v1.1.0`, `REQ-FW-001..005`), **Wave 6** (`v1.2.0`, `REQ-FW-006..010`) y **Wave 7** (`v1.3.0`, `REQ-FW-011..012`) cubriendo paridad de guardrails/CLI, inteligencia MV3 (cruce de permisos, XSS, Bus de Mensajes, presupuestos de bundle, tests en pilotos) y soporte Safari/Native Messaging.
- Proyectos piloto, guías y automatización CI/Release (Fase 4 / Wave 4): proyectos de referencia `examples/sample-wxt-extension/` (WXT + TypeScript + React) y `examples/sample-vanilla-mv3-extension/` (Vanilla MV3) validados con `espec check --strict-tokens --check-boundaries --check-manifest --strict-backlog --security`; 4 guías modulares en `guides/01..04`; workflows `.github/workflows/ci.yml` y `.github/workflows/release.yml`; y suite `cli/tests/test_packaging_and_e2e.py`.
- Subcomandos completos del CLI (Fase 3b / Wave 3): `cli/main.py`, `cli/extension_spec/__main__.py`, wrappers `espec` / `espec.ps1` y los 7 subcomandos (`init`, `update`, `bootstrap`, `req:new`, `sync`, `check`, `resolve`) con soporte `--with-change-spec`, `--scaffold-specs`, `--check-manifest`, `--check-boundaries`, `--strict-tokens`, `--security`, `--strict-backlog`, `--warn-only`, `--guard-path`, compuerta `PreToolUse`/`Stop` multi-harness y 19 pruebas unitarias e integración en verde.
- Activos del agente y núcleo CLI (Fase 2 + Fase 3a / Wave 2): documentos base en `templates/.spec/docs/`, 13 blueprints ejecutables en `templates/.spec/templates/`, protocolo agnóstico de 12 pasos en `agent-prompts/`, 5 skills (`extension-spec`, `extension-spec-bootstrap`, `ext-grill`, `extension-testing`, `extension-release`), 5 adaptadores `harnesses/` (`antigravity`, `claude`, `cursor`, `grok`, `windsurf`) con hooks agnósticos `spec_backlog_guard.py` y `spec_stop_check.py`, hook `pre-commit` y workflow CI consumidor; más núcleo `cli/extension_spec/` (`common.py`, `detector/`, `validator/` con validación estática MV3 + fronteras `domain/`/Service Worker + W3C DTCG, `security/` offline) con 12 pruebas unitarias en verde.
- Contratos formales y normativa base (Fase 1 / Wave 1): 9 esquemas JSON Schema Draft-07 sin dependencias (`requirement`, `use-case`, `user-flow`, `design/tokens-and-themes`, `technical/{tech-stack,extension-architecture,permissions-and-security,storage-and-sync,packaging-and-store-release}`), plantilla `templates/.spec/config.yaml` con 7 ecosistemas WebExtension + 6 toolkits UI, y 5 guías normativas (`functional-boundary-guidelines.md`, `ocl-guidelines.md`, `ui-contracts-guidelines.md`, `design-guidelines.md`, `mv3-security-guidelines.md`).
- Fundación del repositorio (Fase 0 / Wave 0): definición de arquitectura MV3 multi-contexto, 7 frameworks WebExtension y 6 toolkits UI junto con la frontera estricta `UF-*` vs. `UC-*` en `ARCHITECTURE.md`; plan incremental y mapa de oleadas paralelas en `ROADMAP.md`; portada ejecutiva en `README.md`; gobernanza Git/SemVer en `.agents/rules/repo-workflow.md` y `CONTRIBUTING.md`; empaquetado Hatchling en `pyproject.toml`; `.gitignore`, `.gitattributes`, validador/actualizador atómico SemVer en `scripts/bump_version.py` y paquete base `cli/extension_spec/`.
