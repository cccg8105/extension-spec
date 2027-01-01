# Blueprint de Pruebas de Dominio Puro (Sin Navegador)

```ts
import { describe, it, expect } from "vitest";
// Importar unicamente desde domain/ (prohibido chrome.* o window)
describe("UC-DOMAIN-001", () => {
  it("valida invariantes de negocio sin APIs del navegador", () => {
    expect(true).toBe(true);
  });
});
```
