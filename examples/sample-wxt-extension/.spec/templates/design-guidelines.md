# Guía de Diseño y Tokens Aislados — extension-spec

El sistema de diseño en `docs/design/tokens-and-themes.md` gobierna tanto las páginas propias de la extensión (Popup, Side Panel, Options) como la UI inyectada en sitios de terceros.

## Reglas Clave

1. **Modos de Tema:** Soportar explícitamente `light`, `dark`, `system` (`prefers-color-scheme`) y `high-contrast`.
2. **Aislamiento en Shadow DOM:** Definir variables CSS bajo `:host` con prefijo propio (`css_prefix`) evitando depender de `:root` o variables heredadas de la página host.
3. **Respeto a dimensiones del Popup y Movimiento:** Declarar límites máximos de ancho/alto del popup y respetar `prefers-reduced-motion`.
4. **Cero colores literales en código:** Toda UI debe consumir tokens semánticos exportables a W3C DTCG (`espec sync --export-tokens`) y verificables con `espec check --strict-tokens`.
