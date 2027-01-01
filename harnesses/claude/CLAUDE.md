<!-- EXTENSION-SPEC:START -->
# Reglas del Proyecto — extension-spec (v{{FRAMEWORK_VERSION}})

- Sigue el flujo de 12 pasos en `.spec/` y `docs/` antes de editar código fuente de `{{PROJECT_NAME}}` (`{{ECOSYSTEM_NAME}}` / `{{UI_TOOLKIT}}`).
- Usa `AskUserQuestion` (2 a 4 decisiones por ronda, opción `(Recommended)` primero) al ejecutar `/ext-grill`.
- Exige separación estricta `UF-*` (UI / Shadow DOM) -> `UC-*` (dominio puro, Service Worker, `chrome.storage`, Bus de Mensajes Tipado).
- Antes de cerrar cualquier `REQ-EXT-*`, ejecuta compuerta `Pre-Resolve`, `graphify update` (si existe `graphify-out/`), `espec check --strict-tokens --check-boundaries --check-manifest` y `espec resolve`.
<!-- EXTENSION-SPEC:END -->
