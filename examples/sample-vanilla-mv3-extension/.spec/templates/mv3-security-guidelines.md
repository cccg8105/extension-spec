# Guía de Seguridad MV3 y Store Compliance — extension-spec

Las extensiones web operan en un entorno hostil (sitios de terceros arbitrarios) y pasan por revisión estricta en Chrome Web Store y Firefox AMO.

## Reglas Obligatorias

1. **Cero Código Remoto y Cero `eval()`:** Prohibido `eval`, `new Function`, scripts inline o carga dinámica de JS/CSS remoto desde CDNs.
2. **Mínimo Privilegio en `manifest.json`:** Preferir `activeTab` y `optional_permissions` / `optional_host_permissions` frente a `<all_urls>` o `tabs` permanentes.
3. **Sanitización DOM en Content Scripts:** Prohibido inyectar HTML crudo (`innerHTML`, `outerHTML`, `insertAdjacentHTML`) con datos provenientes de páginas host o APIs externas; usar `textContent`, creación explícita de nodos o sanitización validada.
4. **Secretos y Credenciales:** Nunca incrustar API keys privadas ni client secrets en el bundle de la extensión (el código cliente es inspeccionable por cualquier usuario). Usar `chrome.identity` para OAuth y `storage.session` para tokens temporales en memoria de sesión.
5. **`web_accessible_resources` Acotados:** Limitar `matches` al menor conjunto posible de orígenes para evitar *fingerprinting* de la extensión por sitios externos.
