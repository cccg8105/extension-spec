---
name: extension-spec-bootstrap
description: Descubrimiento Brownfield de extensiones web existentes en 4 fases.
---
# Skill: extension-spec-bootstrap

Ejecuta `espec bootstrap` para inventariar:
1. Framework (`wxt`, `vite-crxjs`, `plasmo`, `extension-js`, `webpack-webext`, `esbuild-webext`, `vanilla-mv3`) y `manifest.json`.
2. Contextos MV3 existentes (`background`, `content`, `popup`, `sidepanel`, `options`, `offscreen`).
3. Permisos declarados (`permissions`, `host_permissions`, `web_accessible_resources`) y riesgos en `.spec/bootstrap-report.md` / `docs/backlog/audit-proposals.md`.
4. Flujos legados *As-Is* para documentación *Just-In-Time*.
