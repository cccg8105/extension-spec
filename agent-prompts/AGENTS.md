# Protocolo Operativo de Agentes — extension-spec (v{{FRAMEWORK_VERSION}})

Este proyecto (`{{PROJECT_NAME}}`) utiliza **extension-spec** para gobernar extensiones web Manifest V3 (`{{ECOSYSTEM_NAME}}` / `{{UI_TOOLKIT}}`).

## 1. Modelo de 3 Capas y Regla "Enriquecer antes de crear"

1. **Capa 1 — Documentos Vivos:** `docs/functional/user-flows/UF-*.md`, `docs/functional/use-cases/UC-*.md`, `docs/design/tokens-and-themes.md`, `docs/technical/*.md`.
2. **Capa 2 — Backlog:** `docs/backlog/pending.md` (modo `single-file` por defecto, o vista consolidada con `<!-- SYNC:ITEMS:START/END -->`), `docs/backlog/items/REQ-EXT-*.md` (modo `--per-file` / `backlog.mode: multi-file`) y `docs/backlog/changelog.md`.
3. **Capa 3 — Detalle de Cambio:** `docs/backlog/changes/REQ-EXT-*.md` (`--with-change-spec`).

Usa `--per-file` (alias `--multi-file`) cuando varios agentes o ramas trabajen requerimientos en paralelo para evitar conflictos de merge en `pending.md`, y `single-file` para cambios rápidos o secuenciales. El bloque gestionado `<!-- SYNC:ITEMS:START/END -->` dentro de `docs/backlog/pending.md` agrupa los ítems por `## Milestone vX.Y.Z` y calcula el **Impacto Máximo Agregado** (`MAJOR` > `MINOR` > `PATCH`) por Milestone para determinar el próximo bump SemVer.

Antes de crear un nuevo `UF-*` o `UC-*`, consulta `docs/functional/index.md` y enriquece los documentos existentes si el cambio amplía un flujo o regla ya documentada (manteniendo `## Historial de Revisiones` `<= 3` filas).

## 2. Flujo Autónomo de 12 Pasos (Gatekeeper de Dos Velocidades)

1. Evaluar impacto (`MAJOR` / `MINOR` -> Carril Completo; `PATCH` -> Fast-Track con `/diagnose`).
2. Consultar `docs/functional/index.md` para decidir si enriquecer un `UF-*`/`UC-*` existente o crear uno nuevo.
3. Crear o enriquecer especificaciones (`UF-*` para superficies UI / Shadow DOM; `UC-*` para dominio puro, Service Worker, `chrome.storage` y Bus de Mensajes Tipado).
4. Crear requerimiento en backlog (`espec req:new --with-change-spec` en `MAJOR`/`MINOR`).
5. Ejecutar `espec sync` si hubo altas/cambios en índices o tokens (`--export-tokens`).
6. Validar contratos antes de codificar (`espec check`).
7. Implementar cambios respetando fronteras MV3 (`domain/` puro sin `chrome.*`, Service Worker sin `window`/`document`, Shadow DOM aislado en UI inyectada, cero código remoto o `eval()`).
8. Ejecutar pruebas (unitarias de dominio, mocks `chrome.*`, E2E `--load-extension`).
9. Ejecutar revisión `/code-review` sobre los cambios.
10. Ejecutar compuerta **Pre-Resolve**: revisar y actualizar Documentos Vivos (`UF-*`, `UC-*`, `docs/design/*`, `docs/technical/*`) si hubo cambios de contrato o arquitectura.
11. Si existe `graphify-out/`, ejecutar `graphify update` sobre los archivos modificados.
12. Ejecutar `espec check --strict-tokens --check-boundaries --check-manifest` y cerrar el ítem con `espec resolve REQ-EXT-...` (con `--bump` si aplica). Si `resolve` emite `[RELEASE-HINT]`, proponer explícitamente al usuario crear el tag `vX.Y.Z` (`git tag -a`) y la GitHub Release (`gh release create`) tras integrar los cambios en `main`; nunca crear ni hacer push de tags silenciosamente.

## 3. Reglas Anti-Patrón MV3 Obligatorias

- Prohibido guardar estado mutable en memoria global del Service Worker (se suspende por inactividad); persistir en `chrome.storage` o `IndexedDB`.
- Prohibido `innerHTML`, `eval()`, `new Function` o carga de scripts/estilos remotos.
- Prohibido pedir `<all_urls>` o permisos amplios sin justificación documentada en `docs/technical/permissions-and-security.md`.
- Prohibido usar credenciales o API keys privadas incrustadas en el código cliente.
