---
name: extension-release
description: Empaquetado multi-browser, auditoria Store Compliance y corte de version SemVer.
---
# Skill: extension-release

## Modelo de Promoción por Ramas y Tags

| Evento / Rama | Propósito | Artefacto / Acción |
| :--- | :--- | :--- |
| `PR` hacia `main` | Validación continua | Ejecuta `espec check --strict-tokens --check-boundaries --check-manifest --security` y suite de pruebas en CI. |
| `push` a `main` | Integración / Pre-release | Genera artefactos de verificación (`RC` / pre-release) sin publicar a tiendas. |
| `tag vX.Y.Z` | Corte oficial de versión | Empaqueta ZIPs reproducibles para Chrome Web Store / AMO / Safari y publica GitHub Release (`gh release create`). |

## Auditoría Pre-Release de Variables y Secretos (`gh`)

Antes de crear el tag oficial, auditar la configuración del repositorio en GitHub para verificar que no falten variables de build ni existan credenciales obsoletas:

```bash
gh variable list
gh secret list
```

Además, verificar que `espec check --security` pase sin secretos incrustados ni vulnerabilidades críticas.

## Checklist de Cierre y Publicación (5 Pasos)

1. **Sincronizar versión y cerrar hito:** ejecutar `espec resolve <REQ-ID> --bump <X.Y.Z>` (sincroniza `package.json`, `manifest.json`, `Info.plist` si aplica y `.spec/config.yaml`, y emite `[RELEASE-HINT]` cuando el hito queda listo).
2. **Verificar build limpio multi-browser:** compilar para `chromium` y `firefox` (y `safari` si aplica) excluyendo sourcemaps, mocks y archivos de desarrollo.
3. **Auditar cumplimiento de tiendas:** revisar `docs/technical/permissions-and-security.md` y `docs/technical/packaging-and-store-release.md` (justificación de permisos, cero código remoto o `eval()`, notas para revisores de Chrome Web Store / AMO) y confirmar `gh variable list` / `gh secret list`.
4. **Etiquetar y publicar en GitHub (solo tras merge a `main` y confirmación explícita del usuario):**
   ```bash
   git tag -a vX.Y.Z -m "Release vX.Y.Z"
   git push origin main --follow-tags
   ```
5. **Generar GitHub Release y adjuntar ZIPs reproducibles:**
   ```bash
   gh release create vX.Y.Z --generate-notes
   ```
   (adjuntando los `.zip` verificados de cada navegador cuando el workflow de release no los suba automáticamente).
