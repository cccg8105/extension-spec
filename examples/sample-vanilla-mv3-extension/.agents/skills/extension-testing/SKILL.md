---
name: extension-testing
description: Piramide de pruebas para extensiones web MV3: dominio puro, mocks chrome.*, fronteras y E2E Playwright.
---
# Skill: extension-testing

Verifica en 4 niveles:
1. **Dominio puro (`domain/`):** pruebas unitarias rápidas en Vitest/Node sin navegador ni mocks de `chrome.*`.
2. **Adaptadores (`adapters/`):** pruebas de integración mockeando `chrome.storage` y `runtime.sendMessage` (incluyendo errores `lastError` / `Receiving end does not exist`).
3. **Fronteras y Manifiesto:** `espec check --check-boundaries --check-manifest --strict-tokens`.
4. **E2E en navegador real:** Playwright lanzando Chromium persistente con `--disable-extensions-except` y `--load-extension`, verificando ausencia de errores en Service Worker, Popup y Shadow DOM inyectado.
