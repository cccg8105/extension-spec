---
artifact_type: tech-stack
ecosystem: "wxt"
ui_toolkit: "react"
browsers:
  - chromium
core:
  language: "TypeScript"
  manifest_version: 3
  webextension_polyfill: "webextension-polyfill"
  unit_test_framework: "Vitest"
  e2e_test_framework: "Playwright (--load-extension)"
performance_budgets:
  service_worker_bundle_kb: 250
  content_script_bundle_kb: 150
  popup_bundle_kb: 300
  cold_init_ms: 120
---
# Stack Tecnológico MV3 — sample-wxt-extension

<!-- SYNC:TECH_STACK:START -->
- **Framework WebExtension:** `wxt` (`WXT (Vite WebExtension MV3)`)
- **UI Toolkit:** `react`
- **Lenguaje:** `TypeScript`
- **Testing Unitario / E2E:** `Vitest` / `Playwright (--load-extension)`
<!-- SYNC:TECH_STACK:END -->

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.1.0 | Definición inicial del stack MV3 y presupuestos de bundle. |
