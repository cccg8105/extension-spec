---
id: UC-CLIP-001
title: "Validar y persistir clip en almacenamiento local"
module: "clip"
actor: "sidepanel | content | background"
status: "Activo"
ocl_applied: true
trigger: "Mensaje SAVE_CLIP recibido por Service Worker"
preconditions:
  - "Permiso storage disponible en chrome.storage.local"
process_diagram_mermaid: |
  flowchart TD
    Start["Mensaje SAVE_CLIP"] --> Validate["validateClipInput(title, url)"]
    Validate --> Append["appendClip(existing, next, 50)"]
    Append --> Persist["Guardar clips_v1 en storage.local"]
    Persist --> End["Responder ok: true"]
message_contracts:
  - message_type: "SAVE_CLIP"
    source_context: "sidepanel"
    target_context: "background"
    transport: "runtime.sendMessage"
inputs:
  - name: "title"
    type: "string"
    required: true
    validation: "Longitud minima 2 caracteres"
  - name: "url"
    type: "string"
    required: true
    validation: "Esquema https://"
outputs:
  - name: "ok"
    type: "boolean"
    description: "Confirmacion de persistencia"
business_rules:
  - id: "BR-01"
    name: "Validacion y deduplicacion de clips"
    description: "Solo URLs https:// con titulo >= 2 caracteres, deduplicadas por URL hasta 50 elementos."
    ocl_contract: "context UC_CLIP_001 inv: clips->size() <= 50"
side_effects:
  storage_local:
    - "clips_v1"
---
# UC-CLIP-001 — Validar y persistir clip en almacenamiento local

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.2.0 | Creación inicial del caso de uso. |
