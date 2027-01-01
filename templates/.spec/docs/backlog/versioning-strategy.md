# Estrategia de Versionamiento — {{PROJECT_NAME}}

- **Esquema activo:** {{VERSIONING_SCHEME_LABEL}} (`{{VERSIONING_SCHEME}}`)
- **Versión actual:** `{{CURRENT_VERSION}}`
- **Hito objetivo:** `{{MILESTONE_VERSION}}`
- **Sincronización MV3:** `package.json` y `manifest.json` (`version` numérica Chrome/Firefox + `version_name` cuando exista pre-release SemVer).

## Reglas de Impacto

| Impacto | Carril | Cuándo aplica |
| :--- | :--- | :--- |
| `MAJOR` | Completo (`--with-change-spec`) | Cambios incompatibles de permisos MV3, esquema de `chrome.storage`, contratos del Bus de Mensajes o flujos principales. |
| `MINOR` | Completo (`--with-change-spec`) | Nuevas superficies UI (`popup`, `sidepanel`, `options`), nuevos `UC-*` / `UF-*` o nuevas capacidades compatibles. |
| `PATCH` | Fast-Track (`/diagnose`) | Corrección de bugs puntuales, ajustes de selectores o parches de accesibilidad/CSS sin cambios de contrato. |
