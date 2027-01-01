---
artifact_type: tech-stack
ecosystem: "vanilla-mv3"
ui_toolkit: "vanilla"
browsers:
  - chromium
core:
  language: "TypeScript / JavaScript"
  manifest_version: 3
  webextension_polyfill: "webextension-polyfill"
  unit_test_framework: "Vitest / node:test"
  e2e_test_framework: "Playwright (--load-extension)"
performance_budgets:
  service_worker_bundle_kb: 250
  content_script_bundle_kb: 150
  popup_bundle_kb: 300
  cold_init_ms: 120
---
# Stack Tecnológico MV3 — sample-vanilla-mv3-extension

<!-- SYNC:TECH_STACK:START -->
- **Framework WebExtension:** `vanilla-mv3` (`Vanilla TypeScript/JS (MV3)`)
- **UI Toolkit:** `vanilla`
- **Lenguaje:** `TypeScript / JavaScript`
- **Testing Unitario / E2E:** `Vitest / node:test` / `Playwright (--load-extension)`
<!-- SYNC:TECH_STACK:END -->

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.1.0 | Definición inicial del stack MV3 y presupuestos de bundle. |
