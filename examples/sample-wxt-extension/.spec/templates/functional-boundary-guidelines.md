# Guía de Frontera Funcional (`UF-*` vs. `UC-*`) — extension-spec

En una extensión web Manifest V3, mantener separados los flujos de superficie UI (`UF-*.md`) de los casos de uso de dominio y Service Worker (`UC-*.md`) evita mezclar manipulación del DOM con lógica de almacenamiento, red y mensajería.

## Regla de Oro

- **`UF-*` (`docs/functional/user-flows/`):** describe cómo interactúa el usuario en Popup, Side Panel, Options, DevTools o UI inyectada con Shadow DOM, y delega mutaciones o consultas de negocio mediante `invokes_use_case: UC-DOM-XXX`.
- **`UC-*` (`docs/functional/use-cases/`):** describe reglas de negocio, invariantes OCL, contratos del Bus de Mensajes Tipado y efectos en `chrome.storage` / `IndexedDB` sin mencionar selectores DOM, clases CSS ni componentes visuales.

## Prohibiciones Cruzadas

| Prohibido en `UF-*` | Prohibido en `UC-*` |
| :--- | :--- |
| Llamar directamente a `chrome.storage` o `IndexedDB` desde la especificación UI. | Mencionar botones, modales, selectores DOM, Shadow DOM, colores o componentes React/Vue/Svelte. |
| Redactar reglas de negocio `[BR-*]`, cuotas de almacenamiento o reintentos del Service Worker. | Devolver mensajes visuales ("mostrar toast rojo"); debe devolver códigos de error tipados en el Bus de Mensajes. |
