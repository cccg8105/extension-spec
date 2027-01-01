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

### Fase 3 — Motor CLI Determinista en Python Stdlib (`v0.4.0-alpha.1`) *(Parte 1 completada en Wave 2; Parte 2 en Wave 3)*
- **Objetivo:** Implementar el paquete `cli/extension_spec/` (`extension-spec` / `espec`) 100% en biblioteca estándar de Python `>=3.9` y su suite `unittest`.
- **Entregables:**
  - *(Wave 2 - Parte B)* `common.py`, `detector/ecosystem_detector.py` (7 frameworks + 6 toolkits UI + `empty`/`scaffold`/`brownfield`), `detector/version_extractor.py` (sincronización `package.json` + `manifest.json` + `wxt.config.*` + `.spec/config.yaml`), `validator/schema_validator.py` (Draft-07 + validación estática de `manifest.json` MV3 + W3C DTCG), `validator/boundary_checker.py`, `security/secret_scanner.py` y `security/local_audit.py`.
  - *(Wave 3)* `__main__.py`, wrappers `espec` / `espec.ps1` y los 7 subcomandos (`init`, `update`, `bootstrap`, `req:new`, `sync`, `check`, `resolve`) con soporte `--staged`, `--strict-tokens`, `--check-boundaries`, `--check-manifest`, `--security`, `--guard-path`, `--strict-backlog`, `--warn-only` y `--with-change-spec`, más pruebas de integración E2E.
- **Criterio de Salida:** `python -m unittest discover -s cli/tests -v` al 100% en Windows y Linux.

### Fase 4 — Proyectos Piloto, Guías Hub & Spoke y CI/Release (`v1.0.0`) *(Wave 4)*
- **Objetivo:** Validar el ciclo completo sobre dos extensiones reales de referencia, publicar las 4 guías operativas y automatizar CI/Release.
- **Entregables:**
  - Piloto 1: `examples/sample-wxt-extension/` (WXT + TypeScript + React: Side Panel + Content Script Shadow DOM + Service Worker + `chrome.storage.local` + tests).
  - Piloto 2: `examples/sample-vanilla-mv3-extension/` (Vanilla MV3 + Vite/esbuild sin meta-framework: Popup + Options + Background + separación `domain/` vs `adapters/` vs `surfaces/`).
  - 4 guías en `guides/` (`01-new-projects-greenfield.md`, `02-existing-projects-brownfield.md`, `03-daily-workflow-two-speeds.md`, `04-cli-harnesses-and-contracts.md`).
  - Workflows `.github/workflows/ci.yml` y `.github/workflows/release.yml` validando build Hatchling (`wheel`/`sdist`), pilotos y pruebas anti-*doc drift*.
- **Criterio de Salida:** Ambos pilotos pasan `espec check --strict-tokens --check-boundaries --check-manifest` sin advertencias y suite completa en verde.

### Fase 5 — Extensión Posterior (`v1.1.0+`)
- **Objetivo:** Incorporar soporte para **Safari Web Extensions** (`safari-web-extension-converter` / wrapper Xcode), contratos de **Native Messaging** y esquemas MV3 avanzados (`declarativeNetRequest`, `userScripts`).

---

## 2. Mapa de Oleadas Paralelas (`/teamwork`)

1. **Ciclo Git por Oleada (`.agents/rules/repo-workflow.md`):** Cada oleada arranca sincronizando `main` y creando una rama `feat/wave-N-...`. Al cerrar el gate en verde, se actualizan `ROADMAP.md` y `CHANGELOG.md` y se hace commit local en la rama (sin `git push` automático).
2. **Propiedad Disjunta:** Ningún par de workers escribe en el mismo archivo o directorio durante una misma oleada.

| Oleada | Rama Sugerida | Carriles Paralelos | Propiedad Exclusiva de Rutas | Gate de Cierre |
| :--- | :--- | :--- | :--- | :--- |
| **Wave 0** *(Fase 0)* | `feat/wave-0-foundation` | Ejecución directa | Raíz, `.agents/rules/`, `scripts/bump_version.py`, `cli/extension_spec/__init__.py` | `bump_version.py --check` en verde |
| **Wave 1** *(Fase 1)* | `feat/wave-1-contracts` | `W1-A`, `W1-B`, `W1-Audit` | **W1-A:** `schemas/{use-case,user-flow}.schema.json`, `schemas/design/*`, guías normativas<br>**W1-B:** `schemas/requirement.schema.json`, `schemas/technical/*`, `templates/.spec/config.yaml` | 9/9 schemas Draft-07 válidos + `[audit-ok]` |
| **Wave 2** *(Fase 2 + Fase 3a)* | `feat/wave-2-assets-and-core-cli` | `W2-A`, `W2-B`, `W2-C`, `W2-D`, `W2-E`, `W2-Audit` | **W2-A:** `templates/.spec/docs/{functional,design}/` + blueprints func/design/tests<br>**W2-B:** `templates/.spec/docs/{technical,backlog}/` + blueprints tech/backlog<br>**W2-C:** `agent-prompts/`, `harnesses/`, `templates/.spec/skills/`, hooks y CI consumidor<br>**W2-D:** `cli/extension_spec/detector/` + tests<br>**W2-E:** `cli/extension_spec/{validator,security,common.py}` + tests | Placeholders consistentes + unit tests core CLI en verde |
| **Wave 3** *(Fase 3b)* | `feat/wave-3-cli-commands` | `W3-A`, `W3-B`, `W3-Audit` | **W3-A:** `commands/{init,update,bootstrap,sync_index}_cmd.py` + tests<br>**W3-B:** `__main__.py`, `commands/{new_req,check,resolve}_cmd.py`, `espec*` + tests | 7 subcomandos + hooks E2E en verde |
| **Wave 4** *(Fase 4)* | `feat/wave-4-pilots-guides-ci` | `W4-A`, `W4-B`, `W4-C`, `W4-Audit` | **W4-A:** `examples/sample-wxt-extension/`<br>**W4-B:** `examples/sample-vanilla-mv3-extension/`<br>**W4-C:** `guides/`, `.github/workflows/`, `cli/tests/test_packaging_and_e2e.py` | 2/2 pilotos sin warnings + `bump_version.py --check` + CI build |
