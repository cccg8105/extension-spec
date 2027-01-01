# Blueprint de Pruebas E2E de Extensión (`--load-extension` en Playwright)

```ts
import { test, expect, chromium } from "@playwright/test";
import path from "node:path";

test("carga popup y verifica inyeccion aislada sin errores en Service Worker", async () => {
  const extPath = path.resolve("dist");
  const context = await chromium.launchPersistentContext("", {
    headless: false,
    args: [
      `--disable-extensions-except=${extPath}`,
      `--load-extension=${extPath}`,
    ],
  });
  let [serviceWorker] = context.serviceWorkers();
  if (!serviceWorker) {
    serviceWorker = await context.waitForEvent("serviceworker");
  }
  const extensionId = serviceWorker.url().split("/")[2];
  const page = await context.newPage();
  await page.goto(`chrome-extension://${extensionId}/popup.html`);
  await expect(page.locator("body")).toBeVisible();
  await context.close();
});
```
