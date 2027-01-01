---
artifact_type: extension-architecture
execution_contexts:
  - context: "background"
    entrypoint: "{{SRC_DIR}}/entrypoints/background.ts"
    world: "service-worker"
    dom_access: false
    persistence_access: true
  - context: "popup"
    entrypoint: "{{SURFACES_DIR}}/popup/main.ts"
    world: "extension-page"
    dom_access: true
    persistence_access: false
message_bus:
  - message_type: "PING_STATUS"
    source: "popup"
    target: "background"
    transport: "runtime.sendMessage"
    payload_contract: "PingRequest"
    response_contract: "PingResponse"
boundary_rules:
  pure_domain_dir: "{{DOMAIN_DIR}}"
  adapters_dir: "{{SRC_DIR}}/adapters"
  no_chrome_in_domain: true
  no_dom_in_worker: true
---
# Arquitectura Multi-Contexto — {{PROJECT_NAME}}

## Topología de Contextos y Fronteras

- `{{DOMAIN_DIR}}`: lógica de negocio pura sin referencias a `chrome.*`, `browser.*` ni `window`/`document`.
- `{{SRC_DIR}}/adapters`: envoltorios finos sobre `chrome.storage`, `runtime.sendMessage` y `tabs`.
- `{{SURFACES_DIR}}`: superficies UI (`popup`, `sidepanel`, `options`, UI inyectada Shadow DOM).

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| {{TODAY}} | {{CURRENT_VERSION}} | Arquitectura inicial de contextos MV3 y Bus de Mensajes Tipado. |
