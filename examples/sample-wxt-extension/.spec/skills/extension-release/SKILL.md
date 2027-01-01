---
name: extension-release
description: Empaquetado multi-browser, auditoria Store Compliance y corte de version SemVer.
---
# Skill: extension-release

Checklist de cierre y publicación:
1. Sincronizar versión entre `package.json`, `manifest.json` y `.spec/config.yaml` vía `espec resolve --bump`.
2. Verificar build limpio para `chromium` y `firefox` excluyendo sourcemaps y archivos de desarrollo.
3. Auditar `permissions-and-security.md` y `packaging-and-store-release.md` (justificación de permisos, cero código remoto, notas para revisores de Chrome Web Store / AMO).
4. Generar `.zip` reproducible y verificar que `espec check --security` pase sin secretos ni vulnerabilidades críticas.
