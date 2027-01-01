# Guía de Contratos UI y Máquina de Estados (`UF-*`) — extension-spec

Todo flujo `UF-*` en superficies de extensión (`popup`, `sidepanel`, `options`, `devtools`, `injected-shadow-ui`) debe contemplar los modos de fallo propios del navegador.

## Invariantes Obligatorios

1. **`PreserveDraftOnPopupClose`:** El popup de una extensión se destruye por completo al perder el foco. Todo formulario con entrada de usuario debe persistir borradores en `storage.session` o `storage.local` de forma incremental.
2. **`ShadowDomIsolation`:** Toda UI inyectada sobre una página host debe encapsularse en un Shadow Root (`mode: 'open'` o `'closed'`) con reset de estilos y prefijo CSS aislado para evitar colisiones con el sitio anfitrión.
3. **`NoMainWorldLeak`:** Los content scripts corren en *isolated world*; no exponer funciones privilegiadas ni tokens al `window` de la página host.
4. **`ContextInvalidationRecovery`:** Cuando la extensión se actualiza o recarga, el content script en pestañas abiertas recibe `Extension context invalidated`. La UI debe capturar este error limpiamente y ofrecer estado recuperable o degradación segura sin romper la página host.

## Estados UI Mínimos
- `Idle / Ready`
- `Loading`
- `Empty`
- `Error` (incluyendo desconexión de puerto / Service Worker inactivo)
- `ContextInvalidated` (obligatorio en `injected-shadow-ui`)
