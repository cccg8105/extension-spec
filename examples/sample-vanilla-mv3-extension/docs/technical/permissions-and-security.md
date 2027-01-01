---
artifact_type: permissions-and-security
permissions:
  - name: "storage"
    mode: "required"
    justification: "Persistir preferencias y estado de sesion ante suspension del Service Worker"
  - name: "alarms"
    mode: "required"
    justification: "Programar expiracion del temporizador de enfoque sin mantener el Service Worker activo"
host_permissions: []
csp_policy:
  extension_pages: "script-src 'self'; object-src 'self';"
  remote_code_forbidden: true
web_accessible_resources: []
security_controls:
  dom_sanitization: "Prohibido innerHTML con datos externos; usar textContent o nodos DOM explicitos"
  token_storage: "Tokens efimeros en storage.session; autenticacion OAuth via chrome.identity"
  secret_policy: "Cero API keys privadas o client secrets incrustados en el bundle cliente"
---
# Permisos y Seguridad MV3 — sample-vanilla-mv3-extension

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.1.0 | Política inicial de mínimo privilegio MV3 y CSP. |
