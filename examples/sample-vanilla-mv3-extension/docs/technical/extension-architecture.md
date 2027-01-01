---
artifact_type: extension-architecture
execution_contexts:
  - context: "background"
    entrypoint: "src/entrypoints/background.ts"
    world: "service-worker"
    dom_access: false
    persistence_access: true
  - context: "popup"
    entrypoint: "src/surfaces/popup/main.ts"
    world: "extension-page"
    dom_access: true
    persistence_access: false
message_bus:
  - message_type: "START_TIMER"
    source: "popup"
    target: "background"
    transport: "runtime.sendMessage"
    payload_contract: "StartTimerRequest"
    response_contract: "StartTimerResponse"
boundary_rules:
  pure_domain_dir: "src/domain"
  adapters_dir: "src/adapters"
  no_chrome_in_domain: true
  no_dom_in_worker: true
---
# Arquitectura Multi-Contexto — sample-vanilla-mv3-extension

## Topología de Contextos y Fronteras

- `src/domain`: lógica de negocio pura sin referencias a `chrome.*`, `browser.*` ni `window`/`document`.
- `src/adapters`: envoltorios finos sobre `chrome.storage`, `runtime.sendMessage` y `tabs`.
- `src/surfaces`: superficies UI (`popup`, `sidepanel`, `options`, UI inyectada Shadow DOM).

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.1.0 | Arquitectura inicial de contextos MV3 y Bus de Mensajes Tipado. |
