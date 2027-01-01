---
artifact_type: storage-and-sync
storage_areas:
  - area: "storage.local"
    purpose: "Estado persistente principal de la extension"
    schema_keys:
      - "schema_version"
      - "user_settings"
    quota_budget: "5 MB"
ephemeral_worker_policy:
  no_global_mutable_state: true
  rehydration_trigger: "Leer estado desde chrome.storage al inicio de cada evento del Service Worker"
migration_policy:
  schema_version_key: "schema_version"
  trigger: "onInstalled-and-onStartup"
  idempotent: true
---
# Almacenamiento y Sincronización — {{PROJECT_NAME}}

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| {{TODAY}} | {{CURRENT_VERSION}} | Política inicial de almacenamiento y recuperación ante suspensión del worker. |
