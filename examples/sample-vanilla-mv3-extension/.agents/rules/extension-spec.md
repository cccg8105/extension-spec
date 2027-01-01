<!-- EXTENSION-SPEC:START -->
# Reglas Always-On — extension-spec (v0.1.0-alpha.1)

1. **Modelo de 3 Capas y Frontera `UF-*` / `UC-*`:** Antes de editar código en `sample-vanilla-mv3-extension`, verifica un `REQ-EXT-*` activo en `docs/backlog/pending.md` (o `items/`) con `Versión Objetivo` SemVer válida y `Detalle de Cambio` (`--with-change-spec` en `MAJOR`/`MINOR`).
2. **Aislamiento MV3:** Respeta estrictamente `src/domain` sin `chrome.*`/`browser.*`, Service Worker sin `window`/`document`, UI inyectada bajo Shadow DOM y cero código remoto o `eval()`.
3. **Flujo Autónomo de 12 Pasos:** Clasifica impacto -> consulta `docs/functional/index.md` -> enriquece/crea `UF-*`/`UC-*` -> `espec req:new` -> `espec sync` -> `espec check` -> implementa -> prueba (dominio + E2E) -> `/code-review` -> compuerta `Pre-Resolve` -> `graphify update` (si existe `graphify-out/`) -> `espec check --strict-tokens --check-boundaries --check-manifest` -> `espec resolve`.
<!-- EXTENSION-SPEC:END -->
