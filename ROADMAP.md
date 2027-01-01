# Roadmap de Construcción y Plan `/teamwork` — extension-spec

Este plan organiza la construcción incremental de `extension-spec` desde `v0.1.0-alpha.1` hasta `v1.0.0` (y extensión `v1.1+`), dividiendo cada fase en **oleadas ejecutables en paralelo** sobre ramas dedicadas (`feat/wave-N-...`) con propiedad de rutas estrictamente disjunta.

---

## 1. Plan Estructurado por Fases

### Fase 0 — Fundación del Repositorio (`v0.1.0-alpha.1`) *(Completada en Wave 0)*
- **Objetivo:** Establecer la estructura raíz, gobernanza Git/SemVer, arquitectura base MV3, taxonomía de 7 frameworks + 6 toolkits UI y frontera `UF-*` / `UC-*`.
- **Entregables:** `README.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `pyproject.toml`, `.gitignore`, `.gitattributes`, `.agents/rules/repo-workflow.md`, `scripts/bump_version.py`, esqueleto `cli/extension_spec/` y directorios base.
- **Criterio de Salida:** `python scripts/bump_version.py --check` en verde y árbol base sin ambigüedades arquitectónicas.

### Fase 1 — Contratos Formales JSON Schema y Normativa (`v0.2.0-alpha.1`) *(Completada en Wave 1)*
- **Objetivo:** Congelar los 9 esquemas JSON Schema Draft-07 sin dependencias, la configuración base `.spec/config.yaml` y las guías normativas antes de construir templates o código CLI.
- **Entregables:**
  - `schemas/requirement.schema.json` (`REQ-EXT-*`, `scope`, `boundaries.affected_contexts`, `references.change_spec`).
  - `schemas/use-case.schema.json` (`UC-*`, contratos de mensajes, reglas `[BR-*]` con OCL, efectos en storage).
  - `schemas/user-flow.schema.json` (`UF-*`, `surface_target`, `invokes_use_case`, invariantes `ShadowDomIsolation`, `NoMainWorldLeak`, `PreserveDraftOnPopupClose`, `ContextInvalidationRecovery`).
  - `schemas/design/tokens-and-themes.schema.json` (modos `light`/`dark`/`system`/`high-contrast`, tokens `:host` Shadow DOM y W3C DTCG).
  - 5 esquemas técnicos en `schemas/technical/`: `tech-stack.schema.json`, `extension-architecture.schema.json`, `permissions-and-security.schema.json`, `storage-and-sync.schema.json`, `packaging-and-store-release.schema.json`.
  - `templates/.spec/config.yaml` y guías normativas en `templates/.spec/templates/`.
- **Criterio de Salida:** 9/9 esquemas validados en Draft-07 puro y auditados sin contradicciones por `W1-Audit`.

### Fase 2 — Activos del Agente: Blueprints, Prompts, Skills, Hooks y Harnesses (`v0.3.0-alpha.1`) *(Completada en Wave 2)*
- **Objetivo:** Completar todos los documentos base, blueprints, prompts, skills, hooks multi-formato y adaptadores de IDE/CLI.
- **Entregables:**
  - Documentos base en `templates/.spec/docs/` y blueprints en `templates/.spec/templates/` (incluyendo `_template_change_spec.md`, `_template_e2e_extension_test.md`, `_template_arch_test.md`).
  - Protocolo agnóstico `agent-prompts/AGENTS.md` y comandos `01`..`04` con flujo de 12 pasos, regla **"Enriquecer antes de crear"** y compuerta `Pre-Resolve`.
  - 5 skills en `templates/.spec/skills/`: `extension-spec`, `extension-spec-bootstrap`, `ext-grill`, `extension-testing`, `extension-release`.
  - Adaptadores en `harnesses/` (`antigravity`, `claude`, `cursor`, `grok`, `windsurf`), hooks `spec_backlog_guard.py` + `spec_stop_check.py`, hook `pre-commit` y workflow CI consumidor `extension-spec-check.yml`.
- **Criterio de Salida:** Consistencia total de placeholders, cero emojis, scripts de hooks con LF y paridad entre `AGENTS.md`, skills y harnesses.

### Fase 3 — Motor CLI Determinista en Python Stdlib (`v0.4.0-alpha.1`) *(Completada en Waves 2 y 3)*
- **Objetivo:** Implementar el paquete `cli/extension_spec/` (`extension-spec` / `espec`) 100% en biblioteca estándar de Python `>=3.9` y su suite `unittest`.
- **Entregables:**
  - *(Wave 2 - Parte B)* `common.py`, `detector/ecosystem_detector.py` (7 frameworks + 6 toolkits UI + `empty`/`scaffold`/`brownfield`), `detector/version_extractor.py` (sincronización `package.json` + `manifest.json` + `wxt.config.*` + `.spec/config.yaml`), `validator/schema_validator.py` (Draft-07 + validación estática de `manifest.json` MV3 + W3C DTCG), `validator/boundary_checker.py`, `security/secret_scanner.py` y `security/local_audit.py`.
  - *(Wave 3)* `__main__.py`, wrappers `espec` / `espec.ps1` y los 7 subcomandos (`init`, `update`, `bootstrap`, `req:new`, `sync`, `check`, `resolve`) con soporte `--staged`, `--strict-tokens`, `--check-boundaries`, `--check-manifest`, `--security`, `--guard-path`, `--strict-backlog`, `--warn-only` y `--with-change-spec`, más pruebas de integración E2E.
- **Criterio de Salida:** `python -m unittest discover -s cli/tests -v` al 100% en Windows y Linux.

### Fase 4 — Proyectos Piloto, Guías Hub & Spoke y CI/Release (`v1.0.0`) *(Completada en Wave 4)*
- **Objetivo:** Validar el ciclo completo sobre dos extensiones reales de referencia, publicar las 4 guías operativas y automatizar CI/Release.
- **Entregables:**
  - Piloto 1: `examples/sample-wxt-extension/` (WXT + TypeScript + React: Side Panel + Content Script Shadow DOM + Service Worker + `chrome.storage.local` + tests).
  - Piloto 2: `examples/sample-vanilla-mv3-extension/` (Vanilla MV3 + Vite/esbuild sin meta-framework: Popup + Options + Background + separación `domain/` vs `adapters/` vs `surfaces/`).
  - 4 guías en `guides/` (`01-new-projects-greenfield.md`, `02-existing-projects-brownfield.md`, `03-daily-workflow-two-speeds.md`, `04-cli-harnesses-and-contracts.md`).
  - Workflows `.github/workflows/ci.yml` y `.github/workflows/release.yml` validando build Hatchling (`wheel`/`sdist`), pilotos y pruebas anti-*doc drift*.
- **Criterio de Salida:** Ambos pilotos pasan `espec check --strict-tokens --check-boundaries --check-manifest` sin advertencias y suite completa en verde.

### Fase 5 — Paridad de Guardrails, Seguridad y Ergonomía CLI (`v1.1.0`) *(Completada en Wave 5)*
- **Objetivo:** Cerrar brechas de paridad frente a `desktop-spec` y `frontend-spec` en validadores, seguridad offline/CI y ergonomía del CLI.
- **Requerimientos del Backlog:**
  - `REQ-FW-001` *(P1 / MINOR / `v1.1.0`)*: Validación de `docs/backlog/pending.md` e `items/*.md` contra `schemas/requirement.schema.json`, enlaces Markdown internos y `Detalle de Cambio` en `check_cmd.py`.
  - `REQ-FW-002` *(P1 / MINOR / `v1.1.0`)*: Validación de sintaxis Mermaid (`VALID_MERMAID_TYPES`) y secciones técnicas clave en `UF-*`, `UC-*` y `docs/technical/*.md`.
  - `REQ-FW-003` *(P1 / MINOR / `v1.1.0`)*: Ampliación de `local_audit.py` y `secret_scanner.py` con soporte `pnpm audit`, `yarn audit`, alertas Dependabot vía `gh` y escaneo acotado `--staged --security`.
  - `REQ-FW-004` *(P2 / MINOR / `v1.1.0`)*: Flags de ergonomía en CLI (`init -i/-f/--mode`, `update --ci`, `bootstrap --mode/--reset` + inventario *As-Is* y detección de *doc drift*, auto-sync y actualización de `## Milestone` en `resolve_cmd.py`).
  - `REQ-FW-005` *(P2 / MINOR / `v1.1.0`)*: Compuerta granular `PreToolUse` (`evaluate_guard_path`) validando `boundaries.affected_contexts` y `boundaries.artifacts`.
- **Criterio de Salida:** Pruebas positivas/negativas por cada guardrail nuevo y suite `unittest` al 100% en verde.

### Fase 6 — Inteligencia MV3, Permisos Cruzados y Pilotos Ejecutables (`v1.2.0`) *(Completada en Wave 6)*
- **Objetivo:** Incorporar validaciones estáticas avanzadas específicas de extensiones web Manifest V3 y dotar a ambos pilotos de suites ejecutables.
- **Requerimientos del Backlog:**
  - `REQ-FW-006` *(P1 / MINOR / `v1.2.0`)*: Cruce determinista de permisos `manifest.json` <-> `docs/technical/permissions-and-security.md` <-> llamadas `chrome.*` / `browser.*` en código fuente.
  - `REQ-FW-007` *(P1 / MINOR / `v1.2.0`)*: Detección estática de riesgos XSS (`innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`) en Content Scripts y superficies UI en `boundary_checker.py`.
  - `REQ-FW-008` *(P2 / MINOR / `v1.2.0`)*: Verificación del Bus de Mensajes Tipado cruzando `runtime.sendMessage` / `onMessage` contra `message_bus` en `docs/technical/extension-architecture.md`.
  - `REQ-FW-009` *(P2 / MINOR / `v1.2.0`)*: Auditoría post-build de `performance_budgets` (`service_worker_bundle_kb`, `content_script_bundle_kb`, `popup_bundle_kb`) y ausencia de sourcemaps `.map` en `dist/` / `.output/`, más validación de manifiestos generados por WXT/Plasmo.
  - `REQ-FW-010` *(P2 / MINOR / `v1.2.0`)*: Suites ejecutables de referencia (unitarias `Vitest` + E2E `Playwright --load-extension`) en `examples/sample-wxt-extension/` y `examples/sample-vanilla-mv3-extension/`.
- **Criterio de Salida:** Ambos pilotos pasan `espec check` con cruce de permisos, XSS y presupuestos de bundle en verde.

### Fase 7 — Extensión Safari, Native Messaging y APIs MV3 Avanzadas (`v1.3.0`) *(Completada en Wave 7)*
- **Objetivo:** Ampliar cobertura cross-browser a Safari y contratos MV3 especializados sin romper compatibilidad `v1.0.0`.
- **Requerimientos del Backlog:**
  - `REQ-FW-011` *(P2 / MINOR / `v1.3.0`)*: Soporte de **Safari Web Extensions** (`safari-web-extension-converter` / wrapper Xcode) en `packaging-and-store-release.schema.json`, `ecosystem_detector.py` y `version_extractor.py`.
  - `REQ-FW-012` *(P3 / MINOR / `v1.3.0`)*: Contratos para **Native Messaging** (`nativeMessaging` host contracts) y esquemas MV3 avanzados (`declarativeNetRequest` rule-sets, `userScripts`).
- **Criterio de Salida:** Detección y validación Safari + esquemas `declarativeNetRequest` / `nativeMessaging` verificados en `unittest`.

---

## 2. Mapa de Oleadas Paralelas (`/teamwork`)

1. **Ciclo Git por Oleada (`.agents/rules/repo-workflow.md`):** Cada oleada arranca sincronizando `main` y creando una rama `feat/wave-N-...`. Al cerrar el gate en verde, se actualizan `ROADMAP.md` y `CHANGELOG.md` y se hace commit local en la rama (sin `git push` automático).
2. **Propiedad Disjunta:** Ningún par de workers escribe en el mismo archivo o directorio durante una misma oleada.

| Oleada | Versión Objetivo | Rama Sugerida | Carriles Paralelos | Propiedad Exclusiva de Rutas | Gate de Cierre |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Wave 0** *(Fase 0 — Completada)* | `v0.1.0-alpha.1` | `feat/wave-0-foundation` | Ejecución directa | Raíz, `.agents/rules/`, `scripts/bump_version.py`, `cli/extension_spec/__init__.py` | `bump_version.py --check` en verde |
| **Wave 1** *(Fase 1 — Completada)* | `v0.2.0-alpha.1` | `feat/wave-1-contracts` | `W1-A`, `W1-B`, `W1-Audit` | **W1-A:** `schemas/{use-case,user-flow}.schema.json`, `schemas/design/*`, guías normativas<br>**W1-B:** `schemas/requirement.schema.json`, `schemas/technical/*`, `templates/.spec/config.yaml` | 9/9 schemas Draft-07 válidos + `[audit-ok]` |
| **Wave 2** *(Fase 2 + Fase 3a — Completada)* | `v0.3.0-alpha.1` | `feat/wave-2-assets-and-core-cli` | `W2-A`, `W2-B`, `W2-C`, `W2-D`, `W2-E`, `W2-Audit` | **W2-A:** `templates/.spec/docs/{functional,design}/` + blueprints func/design/tests<br>**W2-B:** `templates/.spec/docs/{technical,backlog}/` + blueprints tech/backlog<br>**W2-C:** `agent-prompts/`, `harnesses/`, `templates/.spec/skills/`, hooks y CI consumidor<br>**W2-D:** `cli/extension_spec/detector/` + tests<br>**W2-E:** `cli/extension_spec/{validator,security,common.py}` + tests | Placeholders consistentes + unit tests core CLI en verde |
| **Wave 3** *(Fase 3b — Completada)* | `v0.4.0-alpha.1` | `feat/wave-3-cli-commands` | `W3-A`, `W3-B`, `W3-Audit` | **W3-A:** `commands/{init,update,bootstrap,sync_index}_cmd.py` + tests<br>**W3-B:** `__main__.py`, `commands/{new_req,check,resolve}_cmd.py`, `espec*` + tests | 7 subcomandos + hooks E2E en verde |
| **Wave 4** *(Fase 4 — Completada)* | `v1.0.0` | `feat/wave-4-pilots-guides-ci` | `W4-A`, `W4-B`, `W4-C`, `W4-Audit` | **W4-A:** `examples/sample-wxt-extension/`<br>**W4-B:** `examples/sample-vanilla-mv3-extension/`<br>**W4-C:** `guides/`, `.github/workflows/`, `cli/tests/test_packaging_and_e2e.py` | 2/2 pilotos sin warnings + `bump_version.py --check` + CI build |
| **Wave 5** *(Fase 5 — Completada)* | `v1.1.0` | `feat/wave-5-guardrails-parity` | `W5-A` (Validadores), `W5-B` (Seguridad), `W5-C` (Ergonomía CLI), `W5-Audit` | **W5-A:** `validator/schema_validator.py`, `commands/check_cmd.py`<br>**W5-B:** `security/{local_audit,secret_scanner}.py`<br>**W5-C:** `commands/{init,update,bootstrap,resolve}_cmd.py` + `cli/tests/` | Pruebas de regresión y paridad pasando al 100% |
| **Wave 6** *(Fase 6 — Completada)* | `v1.2.0` | `feat/wave-6-mv3-intelligence` | `W6-A` (Permisos/Bus/XSS), `W6-B` (Bundle/Manifest WXT), `W6-C` (Tests en Pilotos), `W6-Audit` | **W6-A:** `validator/boundary_checker.py`, `commands/check_cmd.py`<br>**W6-B:** `validator/schema_validator.py`, `detector/`<br>**W6-C:** `examples/sample-*/tests/` | Pilotos con pruebas unit/E2E y cruce MV3 en verde |
| **Wave 7** *(Fase 7 — Completada)* | `v1.3.0` | `feat/wave-7-safari-and-advanced-mv3` | `W7-A` (Safari), `W7-B` (Native Messaging / DNR), `W7-Audit` | **W7-A:** `detector/`, `schemas/technical/packaging-and-store-release.schema.json`<br>**W7-B:** `schemas/technical/`, `templates/` | Tests Safari y esquemas MV3 avanzados en verde |
