# Blueprint de Native Messaging (`docs/technical/native-messaging.md`)

Usa `schemas/technical/extension-architecture.schema.json` (`native_messaging_hosts`) y `schemas/technical/permissions-and-security.schema.json` (`permissions`: `nativeMessaging`) para documentar la integracion con hosts nativos del sistema operativo.

## 1. Manifiesto del Host Nativo

El host nativo debe registrarse mediante un archivo JSON en la ubicacion especifica de la plataforma (registro en Windows, `/etc/opt/chrome/native-messaging-hosts/` en Linux, `~/Library/Application Support/Google/Chrome/NativeMessagingHosts/` en macOS).

```json
{
  "name": "com.example.extension_host",
  "description": "Host nativo para operaciones locales autorizadas",
  "path": "/abs/path/to/native-host",
  "type": "stdio",
  "allowed_origins": [
    "chrome-extension://<EXTENSION_ID>/"
  ]
}
```

### Reglas de `allowed_origins`
- Declarar exclusivamente origenes exactos con el formato `chrome-extension://<EXTENSION_ID>/`.
- Prohibido usar comodines o compartir el mismo host con IDs de extensiones no auditadas.
- Mantener sincronizado el campo `host_name` y `allowed_origins` con `native_messaging_hosts` en `docs/technical/extension-architecture.md`.

## 2. Protocolo de Framing `stdin` / `stdout`

Chrome y el host nativo se comunican mediante mensajes JSON en UTF-8 precedidos por un encabezado de longitud de 32 bits sin signo (`uint32` en orden de bytes nativo del sistema / little-endian en x86/ARM64):

1. **Lectura (`stdin` en host, `stdout` en extension):**
   - Leer exactamente los primeros 4 bytes para obtener la longitud `N` del payload.
   - Si `EOF` ocurre al leer los 4 bytes, cerrar el canal ordenadamente.
   - Leer exactamente `N` bytes siguientes y decodificar como UTF-8 JSON.
2. **Escritura (`stdout` en host, `stdin` en extension):**
   - Serializar el objeto respuesta a JSON UTF-8 de longitud `M` bytes.
   - Escribir el prefijo de 4 bytes (`uint32` = `M`) seguido inmediatamente de los `M` bytes de payload y hacer `flush()` del buffer.
3. **Limites de tamano:**
   - Mensajes desde el host nativo hacia la extension: maximo 1 MB (`1048576` bytes).
   - Mensajes desde la extension hacia el host nativo: maximo 4 GB teorico, acotado en practica por memoria y validacion de esquema.
4. **Modo de comunicacion:**
   - `chrome.runtime.sendNativeMessage` para peticion-respuesta puntual (`bidirectional: false`).
   - `chrome.runtime.connectNative` para puerto persistente bidireccional (`bidirectional: true`).

## 3. Validacion y Controles de Seguridad

- **Validacion de esquema:** Validar todo mensaje entrante en ambos extremos contra `message_schema` antes de ejecutar cualquier accion. Rechazar campos desconocidos o tipos invalidos.
- **Sin ejecucion de shell:** El host nativo no debe interpolar argumentos provenientes de la extension en comandos de shell (`sh -c`, `cmd /c`, `eval`); usar llamadas directas con lista de argumentos y rutas canonicas.
- **Permisos de archivo del binario:** El ejecutable del host y su manifiesto deben pertenecer al usuario o administrador con permisos de escritura restringidos (sin permisos de escritura para otros usuarios).
- **Minimo privilegio:** Exponer unicamente las operaciones estrictamente necesarias y registrar errores estructurados sin filtrar secretos ni rutas sensibles hacia la pagina web.
