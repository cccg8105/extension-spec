# Arquitectura Base — extension-spec

Este documento define los **componentes principales** de `extension-spec`, los ecosistemas WebExtension priorizados para `v0.1.0 -> v1.0.0`, la **frontera estricta entre `UF-*` y `UC-*`**, y los límites explícitos de alcance del framework.

---

## 1. Principios de Diseño y Alcance

1. **Manifest V3 Primero (*MV3-First*):** La línea base `v1.0.0` gobierna extensiones web sobre Manifest V3: Service Worker efímero sin acceso al DOM, prohibición estricta de ejecución de código remoto o `eval()`, y bundles autocontenidos.
2. **Aislamiento Multi-Contexto y Bus Tipado:** El mayor riesgo técnico en una extensión web es la ruptura de contratos entre contextos aislados (Service Worker suspendido, Content Script en *isolated world*, Popup/Side Panel efímeros y Offscreen Document). `extension-spec` trata los **Contextos de Ejecución**, la **Lógica de Dominio Pura** y el **Bus de Mensajes Tipado** como ciudadanos de primera clase.
3. **Mínimo Privilegio y Store Compliance (*Least Privilege*):** Toda capacidad que requiera `permissions`, `host_permissions`, `optional_permissions` o `web_accessible_resources` debe declararse y justificarse explícitamente antes de escribir código, evitando permisos amplios (`<all_urls>`) y riesgos de rechazo en Chrome Web Store o Firefox AMO.
4. **Cross-Browser Capable:** Los contratos de dominio y almacenamiento abstraen las diferencias entre `chrome.*` (Chromium) y `browser.*` (Firefox Gecko MV3) mediante adaptadores o `webextension-polyfill`, manteniendo el núcleo independiente de un único navegador.
5. **Pilares Transversales de Gobernanza:**
   - Fuente Única de Verdad en 3 capas (`Living Specs` en `docs/`, `Backlog` en `docs/backlog/` y `Detalle de Cambio` en `docs/backlog/changes/REQ-EXT-*.md`).
   - Protocolo Gatekeeper de Dos Velocidades (`MAJOR`/`MINOR` Carril Completo vs. `PATCH` Fast-Track con `/diagnose`).
   - Guardrails deterministas en Python `>=3.9` stdlib (`schemas/` Draft-07, Rolling Window `<= 3` filas, hook `pre-commit --staged`, escáner local de secretos y `check --security` con `gh`).
   - Defensa en profundidad multi-harness (`PreToolUse` -> `Stop` -> `pre-commit` -> CI) con soporte para Antigravity, Claude Code, Cursor, Grok Build y Windsurf.

---

## 2. Ecosistemas y Stacks Seleccionables (`v1.0.0`)

`extension-spec` modela el stack mediante **dos ejes ortogonales** (`ecosystem` + `ui_toolkit`) combinados con `browsers` objetivo:

### Eje 1 — Framework / Motor WebExtension (`ecosystem`)

| Perfil (`ecosystem`) | Runtime / Bundler | Manifiesto Principal | Caso de Uso Típico | Herramientas de Testing Base |
| :--- | :--- | :--- | :--- | :--- |
| `wxt` *(Recomendado)* | WXT (sobre Vite) | `wxt.config.ts` + `package.json` | Extensiones modernas multi-browser con manifest autogenerado y `createShadowRootUi`. | `vitest` + `playwright` (`--load-extension`) |
| `vite-crxjs` | Vite + `@crxjs/vite-plugin` | `manifest.json` + `vite.config.ts` | HMR rápido con `manifest.json` explícito y control directo de entradas. | `vitest` + `playwright` (`--load-extension`) |
| `plasmo` | Plasmo Framework | `package.json` (`manifest`) | Meta-framework orientado a React para CSUI y hooks de almacenamiento. | `vitest` / `jest` + `playwright` |
| `extension-js` | Extension.js | `manifest.json` + `package.json` | Desarrollo *zero-config* multi-navegador con recarga automática. | `vitest` + `playwright` |
| `webpack-webext` | Webpack 5 WebExtension | `manifest.json` + `webpack.config.*` | Pipelines personalizados o repositorios Brownfield con Webpack existente. | `jest` / `vitest` + `playwright` / `puppeteer` |
| `esbuild-webext` | esbuild multi-entrypoint | `manifest.json` + `package.json` | Builds minimalistas en milisegundos con scripts explícitos. | `vitest` + `playwright` |
| `vanilla-mv3` | TypeScript/JS puro MV3 | `manifest.json` (+ `package.json` opcional) | Extensiones ligeras, auditoría estricta y cero overhead de meta-framework. | `vitest` / `node:test` + `playwright` |

### Eje 2 — Capa de UI (`ui_toolkit`) y Navegadores (`browsers`)

- **`ui_toolkit`:** `react`, `vue`, `svelte`, `solid`, `preact`, `vanilla` (Web Components / DOM nativo).
- **`browsers`:** `chromium` (Chrome, Edge, Brave, Opera) y `firefox` (Gecko MV3); `safari` queda reservado para la extensión `v1.1+`.

---

## 3. Frontera Estricta Funcional: `UF-*` vs. `UC-*`

En una extensión web MV3, separar las superficies visuales (`docs/functional/user-flows/UF-*.md`) de los casos de uso de dominio y estado (`docs/functional/use-cases/UC-*.md`) evita mezclar manipulación del DOM con lógica del Service Worker:

> **Regla de Oro de Frontera:** `UF-*` describe **cómo interactúa el usuario con Popup, Side Panel, Options, DevTools o UI inyectada (Shadow DOM)** y delega mutaciones, consultas de red/almacenamiento y reglas de negocio a un `UC-*`. `UC-*` describe **qué reglas de negocio, invariantes OCL, contratos del Bus de Mensajes y persistencia en `chrome.storage`/`IndexedDB` ejecuta la extensión** sin conocer selectores DOM, CSS ni componentes React/Vue/Svelte.

### Matriz de Responsabilidades

| Dimensión | `UF-*` (`docs/functional/user-flows/`) | `UC-*` (`docs/functional/use-cases/`) |
| :--- | :--- | :--- |
| **Contexto que gobierna** | Superficies UI (`Popup`, `SidePanel`, `Options`, `DevTools`) y capa visual inyectada en Content Scripts (`Shadow DOM`). | Dominio puro (`domain/`), Service Worker MV3 (`background`), Offscreen Workers y capa de mensajería/almacenamiento. |
| **Contenido obligatorio / propio** | - Superficie destino (`surface_target`) y punto de montaje.<br>- Disparador (clic, comando de teclado `commands`, menú contextual, mutación observada en página).<br>- Validación inmediata de formato en formularios.<br>- Matriz de estados UI (`Loading`, `Empty`, `Error`, `ContextInvalidated`).<br>- Máquina de estados (`stateDiagram-v2`) e invariantes (`NoMainWorldLeak`, `ShadowDomIsolation`, `PreserveDraftOnPopupClose`, `ContextInvalidationRecovery`).<br>- Accesibilidad web (ARIA, foco, contraste) y aislamiento CSS frente al host.<br>- **Referencia explícita de delegación:** `invokes_use_case: UC-DOM-XXX` (si aplica). | - Actor o contexto invocador (`popup`, `content`, `alarm`, `onInstalled`).<br>- Flujo de decisión y reglas de negocio `[BR-XX]` con OCL heurístico.<br>- Contrato de entrada/salida y contrato del **Bus de Mensajes Tipado** (`message_type`, payload, respuesta, códigos de error).<br>- Efectos en `chrome.storage` (`local`/`sync`/`session`), `IndexedDB`, `alarms` o APIs del navegador.<br>- Estrategia ante suspensión del Service Worker y excepciones tipadas (`[EX-XX]`). |
| **Contenido PROHIBIDO** | - **Prohibido** redactar reglas de negocio, cuotas de `chrome.storage`, lógica de reintentos del Service Worker o manipular directamente APIs de almacenamiento privilegiadas.<br>- Si una acción dispara lógica o persistencia, solo enlaza al `UC-*`. | - **Prohibido** mencionar selectores CSS, Shadow DOM, componentes React/Vue/Svelte, botones, colores o atajos visuales.<br>- Si una regla falla, devuelve un error tipado en el Bus de Mensajes, nunca un toast o clase CSS. |
| **Cuándo se omite** | En procesos puramente internos: migraciones `onInstalled`, `alarms` en background, sincronización periódica o `declarativeNetRequest` sin UI (`uc_only`). | En flujos puramente visuales o de navegación interna sin reglas de negocio ni persistencia de dominio (ej. alternar tema claro/oscuro en el popup, layout del Side Panel) (`uf_only`). |

---

## 4. Los 5 Componentes Principales de `extension-spec`

### Componente 1 — Contratos Funcionales Duales (`docs/functional/` + `schemas/`)
- **`schemas/user-flow.schema.json`:** Valida `UF-[DOMINIO]-[NUM]`, `surface_target`, `invokes_use_case`, estados UI e invariantes de extensión (`ShadowDomIsolation`, `ContextInvalidationRecovery`).
- **`schemas/use-case.schema.json`:** Valida `UC-[DOMINIO]-[NUM]`, contratos de mensajes, reglas `[BR-*]` con OCL opcional, efectos en `storage` y excepciones de dominio.
- **`docs/functional/index.md`:** Catálogo sincronizado de `UF-*`, `UC-*` y flujos legados *As-Is* (`Brownfield`).

### Componente 2 — Sistema de Diseño y Tokens Aislados (`docs/design/` + `schemas/design/`)
- **`docs/design/tokens-and-themes.md` + `schemas/design/tokens-and-themes.schema.json`:**
  - Modos obligatorios `light`, `dark`, `system` y `high-contrast`.
  - Tokens CSS con prefijo aislado y soporte explícito de `:host` para **Shadow DOM** en content scripts, evitando fugas bidireccionales de estilos con el sitio host.
  - Exportación en formato estándar **W3C DTCG** (`*.tokens.json`) y bloqueo opcional de colores literales (`--strict-tokens`).

### Componente 3 — 5 Pilares Técnicos MV3 (`docs/technical/` + `schemas/technical/`)
1. **`tech-stack.md`:** `ecosystem`, `ui_toolkit`, `browsers`, polyfill, runners unit/E2E y presupuestos (`service_worker_bundle_kb`, `content_script_bundle_kb`, `popup_bundle_kb`, `cold_init_ms`).
2. **`extension-architecture.md`:** Topología de contextos MV3, contratos del **Bus de Mensajes Tipado**, aislamiento `domain/` vs `adapters/` vs `surfaces/`, estrategia de Content Scripts (`isolated` vs `main` world) y Offscreen Documents.
3. **`permissions-and-security.md`:** Justificación por permiso (`permissions`, `host_permissions`, `optional_permissions`), política CSP MV3 (sin código remoto ni `eval`), `web_accessible_resources` acotados, sanitización DOM anti-XSS y manejo de tokens (`chrome.identity`, `storage.session`).
4. **`storage-and-sync.md`:** Modelo de datos (`erDiagram`) distribuido entre `storage.local`, `storage.sync`, `storage.session` e `IndexedDB`, gestión de cuotas, persistencia ante suspensión del Service Worker y migraciones `onInstalled`/`onStartup`.
5. **`packaging-and-store-release.md`:** Builds multi-target (`chromium`, `firefox`), validación estática de `manifest.json`, empaquetado `.zip` reproducible sin sourcemaps en producción y checklist de Store Compliance (Chrome Web Store / Firefox AMO).

### Componente 4 — Gobernanza, Prompts, Skills y Multi-Harness (`agent-prompts/`, `harnesses/`, `templates/`)
- **Prefijos propios anti-colisión:** `REQ-EXT-*`, `AUDIT-EXT-*`, comandos `/ext-*` y marcadores `<!-- EXTENSION-SPEC:START/END -->` / `# EXTENSION-SPEC:START/END`.
- **5 Skills bajo demanda en `.spec/skills/`:** `extension-spec`, `extension-spec-bootstrap`, `ext-grill`, `extension-testing`, `extension-release`.
- **5 Harnesses soportados:** `antigravity`, `claude`, `cursor`, `grok`, `windsurf` (con hooks `PreToolUse` y `Stop`).

### Componente 5 — Motor CLI Determinista (`cli/extension_spec/`)
- Paquete Python `>=3.9` sin dependencias externas (`stdlib`), con comandos `extension-spec` y `espec`.
- **7 subcomandos:** `init`, `update`, `bootstrap`, `req:new`, `sync`, `check`, `resolve`.
- Validaciones especializadas: `--check-manifest` (validación estática MV3), `--check-boundaries` (aislamiento de `domain/` y Service Worker), `--strict-tokens`, `--security` (escáner local de secretos + auditoría de dependencias) y `--guard-path` (`PreToolUse`).

---

## 5. Fronteras Explícitas de Alcance (`v1.0.0`)

| Dimensión | Incluido en `extension-spec` (`v1.0.0`) | Fuera de Alcance (Excluido por Diseño) |
| :--- | :--- | :--- |
| **Gobernanza y CLI** | Modelo de 3 capas, Dos Velocidades, Rolling Window `<= 3`, Draft-07 sin deps, `--staged`, `--check-manifest`, `--check-boundaries`, `--security`, Multi-Harness + hooks `PreToolUse`/`Stop`, Python `>=3.9` stdlib. | Dependencias externas de Python en el runtime del CLI o requerimiento de Node para ejecutar las validaciones de gobernanza. |
| **Runtime de Extensión** | Manifest V3 (`chromium` / `firefox`), Service Worker efímero, Content Scripts (`isolated` / Shadow DOM), Popup, Side Panel, Options, DevTools, Offscreen, `chrome.storage` / `IndexedDB`, Bus de Mensajes Tipado. | Backends propios (REST/gRPC/GraphQL server, Kubernetes, Dockerfiles, SQL remoto) o aplicaciones web SSR/ISR/SEO tradicionales. |
| **Empaquetado y Pruebas** | Unit tests de dominio puro, mocks `chrome.*`, E2E en navegador real con `--load-extension`, auditoría estática de `manifest.json` y Store Compliance checklist. | Instaladores nativos de escritorio (`.msi`, `.dmg`, `.AppImage`), Code Signing OS nativo o Safari Xcode wrapper (reservado para `v1.1+`). |
