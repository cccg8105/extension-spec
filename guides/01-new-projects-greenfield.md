# Guía 01: Proyectos Nuevos (Greenfield) — extension-spec

Esta guía cubre el arranque de una extensión web nueva tanto desde un scaffold recién generado (`wxt`, `vite-crxjs`, `plasmo`, `extension-js`, `webpack-webext`, `esbuild-webext`, `vanilla-mv3`) como desde una carpeta vacía.

## Escenario A: Repositorio Nuevo con Scaffold

1. Crea tu proyecto base (ej. `npx wxt@latest init` o `npm create vite`).
2. Inicializa `extension-spec` detectando automáticamente el framework, toolkit UI y contextos MV3:
   ```bash
   espec init --harness antigravity --ci github
   ```
   También puedes elegir explícitamente el motor y la capa UI:
   ```bash
   espec init --ecosystem wxt --ui-toolkit react --harness all
   ```
3. Ejecuta `/ext-grill` (o `/grill-me` en Antigravity) para definir superficies UI, permisos mínimos, Bus de Mensajes y almacenamiento ante suspensión del Service Worker.
4. Crea o enriquece `UF-*` / `UC-*` y registra cada flujo en `docs/backlog/pending.md` con `espec req:new --with-change-spec --scaffold-specs`.
5. Sincroniza índices y tokens W3C DTCG:
   ```bash
   espec sync --export-tokens
   ```
6. Valida contratos antes de codificar:
   ```bash
   espec check --strict-tokens --check-boundaries --check-manifest --strict-backlog
   ```

## Escenario B: Repositorio Totalmente Vacío (*Zero-File*)

1. Ejecuta `espec init --ecosystem wxt --ui-toolkit react` en el directorio vacío para diseñar `UF-*`, `UC-*`, permisos MV3 y `tokens-and-themes.md` antes de instalar paquetes Node.
2. Cuando agregues el scaffold del framework elegido, ejecuta:
   ```bash
   espec update --refresh-stack
   ```
3. Agrupa los `REQ-EXT-*` por iteración usando `--target-version v0.2.0` (`## Milestone vX.Y.Z`) para mantener trazabilidad completa (`espec check --strict-backlog`).
