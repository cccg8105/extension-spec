# Comando 04: Ejecutar Requerimiento (12 Pasos y Pre-Resolve)

1. Lee `REQ-EXT-*` y su `Detalle de Cambio` (si aplica).
2. Verifica `espec check` antes de editar código fuente.
3. Implementa respetando contextos aislados, Shadow DOM y mínimo privilegio MV3.
4. Ejecuta pruebas unitarias, de frontera y E2E (`--load-extension`).
5. Ejecuta `/code-review`, completa la compuerta **Pre-Resolve** sobre Documentos Vivos, actualiza `graphify` si aplica y cierra con `espec resolve REQ-EXT-... --bump`. Si `resolve` emite `[RELEASE-HINT]`, propón al usuario crear el tag `vX.Y.Z` y la GitHub Release una vez integrado en `main` (nunca crees ni empujes tags de forma silenciosa).
