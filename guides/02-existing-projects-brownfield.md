# Guía 02: Proyectos Existentes (Brownfield) — extension-spec

Adopta `extension-spec` de forma progresiva sobre extensiones existentes sin detener el desarrollo.

## Paso 1: Inicializar y Escanear (`bootstrap`)

```bash
espec init --harness antigravity
espec bootstrap
```

`espec bootstrap` inspecciona `manifest.json`, `package.json`, `wxt.config.*`, contextos MV3 activos, permisos (`permissions`, `host_permissions`) y genera:
- `.spec/bootstrap-report.md`: checklist de adopción en 4 fases.
- `SYNC:TECH_STACK` actualizado en `docs/technical/tech-stack.md`.
- Hallazgos iniciales (ej. `<all_urls>` o manifiesto MV2) en `docs/backlog/audit-proposals.md` (`AUDIT-EXT-*`).

## Paso 2: Transición Gradual (`--warn-only`)

Mientras migras módulos legados hacia la frontera `domain/` + `adapters/` + `surfaces/`, ejecuta:

```bash
espec check --warn-only --check-manifest
```

## Paso 3: Expansión *Just-In-Time*

Documenta flujos legados como `status: "As-Is (Brownfield)"` conforme toques cada funcionalidad, o promueve hallazgos de auditoría con:

```bash
espec req:new --title "Acotar host_permissions" --impact MINOR --scope permissions-release --from-audit AUDIT-EXT-001 --with-change-spec
```
