# extension-spec v0.1.0-alpha.1

> **Framework y CLI de Especificación Viva para Extensiones Web Manifest V3 asistidas por Agentes de IA (Spec-Driven Web Extensions)**

`extension-spec` (alias `espec`) es un framework y CLI gobernado por especificaciones diseñado específicamente para el desarrollo de **extensiones web basadas en Manifest V3 (MV3)** con **arquitectura multi-contexto aislada** (**7 frameworks/bundlers WebExtension**: `wxt`, `vite-crxjs`, `plasmo`, `extension-js`, `webpack-webext`, `esbuild-webext`, `vanilla-mv3`; **6 toolkits UI**: `react`, `vue`, `svelte`, `solid`, `preact`, `vanilla`; y targets `chromium` / `firefox`).

---

## Instalación Rápida

Requiere **Python >= 3.9** (sin dependencias externas en tiempo de ejecución):

```bash
# Con uv (recomendado)
uv tool install .

# Con pipx
pipx install .
```

Verifica la instalación con:

```bash
extension-spec --version
espec --version
```

---

## Subcomandos del CLI (7)

| Comando | Descripción |
| :--- | :--- |
| `espec init` | Inicializa `.spec/`, `docs/`, adaptadores de IDE/CLI, hooks `PreToolUse`/`Stop` y hook `pre-commit`. |
| `espec update` | Actualiza blueprints y reglas gestionadas (`--refresh-stack`, `--dry-run`). |
| `espec bootstrap` | Escanea una extensión existente (Brownfield), genera `.spec/bootstrap-report.md`, sincroniza `manifest.json`/`TECH_STACK` y crea `docs/backlog/audit-proposals.md`. |
| `espec req:new` | Crea un requerimiento `REQ-EXT-*` (`--impact MAJOR|MINOR|PATCH`, `--scope`, `--with-change-spec` o `--from-audit AUDIT-EXT-*`). |
| `espec sync` | Sincroniza `docs/backlog/index.md`, `docs/functional/index.md`, `docs/design/index.md` y exporta tokens con `--export-tokens`. |
| `espec check` | Valida esquemas Draft-07, Mermaid, enlaces, Rolling Window, `Detalle de Cambio`, `manifest.json` MV3, fronteras de contexto (`--staged`, `--strict-tokens`, `--check-boundaries`, `--check-manifest`, `--security`) y compuerta `PreToolUse` (`--guard-path`). |
| `espec resolve` | Emite checklist `Pre-Resolve` (funcional y técnico), cierra un `REQ-EXT-*` hacia `changelog.md` y con `--bump` actualiza SemVer en `package.json`, `manifest.json` y `.spec/config.yaml`. |

---

## Modelo de 3 Capas y Flujo de Dos Velocidades

```mermaid
flowchart LR
    Living["Documentos Vivos (functional, design, technical)"] <-->|"Enriquecimiento y Pre-Resolve"| Backlog["Backlog (pending.md, items, changelog)"]
    Backlog <-->|"--with-change-spec (obligatorio en MAJOR/MINOR)"| ChangeSpec["Detalle de Cambio (changes/REQ-EXT-*.md)"]
    ChangeSpec -.->|"Delta tactico y /diagnose"| Living
```

```mermaid
flowchart TD
    Req["Solicitud"] --> Gate{"Impacto"}
    Gate -->|"MAJOR / MINOR"| Full["Enriquecer o crear UF-*/UC-* -> req:new --with-change-spec"]
    Full --> CheckFull["espec check -> implementar en fronteras -> Pre-Resolve"]
    CheckFull --> Close(["espec resolve --bump"])
    Gate -->|"PATCH"| Patch["/diagnose -> req:new --impact PATCH"]
    Patch --> CheckPatch["Fix minimo -> espec check --staged -> Pre-Resolve"]
    CheckPatch --> Close
```

---

## Pilares Especializados para Extensiones Web

1. **Arquitectura Multi-Contexto Aislada:** Separa explícitamente Service Worker (ciclo efímero sin DOM), Content Scripts (*isolated world* y Shadow DOM), superficies UI (Popup, Side Panel, Options, DevTools) y Offscreen Documents conectados mediante un Bus de Mensajes Tipado.
2. **Manifest V3 y Mínimo Privilegio:** Prohibición de código remoto y `eval()`, CSP estricta, justificación obligatoria de `permissions` y `host_permissions` (evitando `<all_urls>` innecesarios) y `web_accessible_resources` acotados.
3. **Doble Eje Funcional Sin Redundancia (`UF-*` vs. `UC-*`):** `UF-*` gobierna las superficies visuales y UI inyectada con Shadow DOM; `UC-*` gobierna la lógica de dominio pura, persistencia en `chrome.storage` / `IndexedDB` y mensajería del Service Worker.
4. **Store Compliance y Seguridad en Cliente:** Auditoría preventiva anti-XSS en content scripts, detección de secretos embebidos y checklist automatizable para Chrome Web Store y Firefox AMO.
5. **Defensa en Profundidad (`PreToolUse` -> `Stop` -> `pre-commit` -> CI):** Cobertura multi-harness (`antigravity`, `claude`, `cursor`, `grok`, `windsurf`) con `spec_backlog_guard.py` y `spec_stop_check.py`.

---

## Guías Operativas y Proyectos Piloto

| Recurso | Propósito |
| :--- | :--- |
| [Guía 01: Proyectos Nuevos (Greenfield)](guides/01-new-projects-greenfield.md) | Arranque con scaffold (`wxt`, `vite-crxjs`, `plasmo`, etc.) o repositorio vacío. |
| [Guía 02: Proyectos Existentes (Brownfield)](guides/02-existing-projects-brownfield.md) | Flujo `init` -> `bootstrap` -> `--warn-only` -> `audit-proposals.md`. |
| [Guía 03: Flujo Diario de Dos Velocidades](guides/03-daily-workflow-two-speeds.md) | Modelo de 3 capas, flujo de 12 pasos y defensa `PreToolUse` -> `Stop` -> `pre-commit` -> CI. |
| [Guía 04: CLI, Harnesses y Contratos](guides/04-cli-harnesses-and-contracts.md) | Los 7 subcomandos, 7 ecosistemas + 6 UI toolkits, 9 JSON Schemas Draft-07 y 5 harnesses. |
| [Piloto WXT + React](examples/sample-wxt-extension/) | Extensión MV3 con Side Panel, Shadow DOM Content Script y Service Worker validada con `espec check`. |
| [Piloto Vanilla MV3](examples/sample-vanilla-mv3-extension/) | Extensión MV3 ligera con `manifest.json` explícito validada con `espec check`. |

---

## Documentación de Diseño y Gobernanza

| Documento | Propósito |
| :--- | :--- |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Componentes principales, ecosistemas soportados, frontera `UF-*` / `UC-*` y límites de alcance. |
| [ROADMAP.md](ROADMAP.md) | Plan incremental por fases y mapa de oleadas paralelas (`/teamwork`). |
| [CHANGELOG.md](CHANGELOG.md) | Historial SemVer 2.0.0 del framework. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Flujo de ramas, changelog y uso de `scripts/bump_version.py`. |

---

## Mapa del Repositorio

```text
extension-spec/
├── README.md                    # Portada ejecutiva del framework
├── ARCHITECTURE.md              # Arquitectura MV3, frontera UF-* / UC-* y componentes
├── ROADMAP.md                   # Plan incremental por fases y oleadas
├── CHANGELOG.md                 # Historial SemVer 2.0.0
├── CONTRIBUTING.md              # Gobernanza de ramas y versionamiento
├── pyproject.toml               # Empaquetado Hatchling (Python >=3.9, stdlib)
├── .agents/rules/               # Reglas operativas del repositorio
├── scripts/bump_version.py      # Validador y actualizador atomico SemVer
├── schemas/                     # JSON Schemas Draft-07 sin dependencias
├── templates/                   # Blueprints, skills, hooks y docs base para consumidores
├── harnesses/                   # Adaptadores Antigravity, Claude, Cursor, Grok y Windsurf
├── agent-prompts/               # Protocolo agnostico AGENTS.md y comandos 01..04
├── guides/                      # Guias operativas Greenfield, Brownfield, Dos Velocidades y CLI
├── examples/                    # Proyectos piloto WXT y Vanilla MV3
└── cli/                         # Motor CLI determinista (extension_spec) y suite unittest
```
