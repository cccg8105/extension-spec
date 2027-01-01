---
artifact_type: tech-stack
ecosystem: "{{ECOSYSTEM_NAME}}"
ui_toolkit: "{{UI_TOOLKIT}}"
browsers:
  - chromium
core:
  language: "{{LANGUAGE_NAME}}"
  manifest_version: 3
  webextension_polyfill: "webextension-polyfill"
  unit_test_framework: "{{UNIT_TEST_RUNNER}}"
  e2e_test_framework: "{{E2E_TEST_RUNNER}}"
performance_budgets:
  service_worker_bundle_kb: 250
  content_script_bundle_kb: 150
  popup_bundle_kb: 300
  cold_init_ms: 120
---
# Stack Tecnológico MV3 — {{PROJECT_NAME}}

<!-- SYNC:TECH_STACK:START -->
- **Framework WebExtension:** `{{ECOSYSTEM_NAME}}` (`{{RUNTIME_LABEL}}`)
- **UI Toolkit:** `{{UI_TOOLKIT}}`
- **Lenguaje:** `{{LANGUAGE_NAME}}`
- **Testing Unitario / E2E:** `{{UNIT_TEST_RUNNER}}` / `{{E2E_TEST_RUNNER}}`
<!-- SYNC:TECH_STACK:END -->

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| {{TODAY}} | {{CURRENT_VERSION}} | Definición inicial del stack MV3 y presupuestos de bundle. |
