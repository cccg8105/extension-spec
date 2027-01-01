---
artifact_type: packaging-and-store-release
target_stores:
  - chrome-web-store
  - firefox-amo
build_pipeline:
  ci_provider: "github-actions"
  strip_sourcemaps_in_prod: true
  reproducible_zip: true
  version_sync_rule: "Sincronizar package.json, manifest.json y .spec/config.yaml"
store_compliance:
  single_purpose_statement: "Extension enfocada en un proposito unico y verificable para el usuario"
  privacy_disclosure: "Declaracion explicita de datos locales sin recoleccion oculta"
  no_remote_code_verified: true
  reviewer_notes_required: true
---
# Empaquetado y Publicación en Tiendas — {{PROJECT_NAME}}

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| {{TODAY}} | {{CURRENT_VERSION}} | Estrategia inicial de empaquetado `.zip` y compliance Chrome/Firefox. |
