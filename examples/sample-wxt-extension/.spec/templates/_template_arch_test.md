# Blueprint de Pruebas de Fronteras de Contexto

Valida estáticamente (y mediante `espec check --check-boundaries`) que:
1. Ningún archivo bajo `domain/` importe o invoque `chrome.*` o `browser.*`.
2. Ningún entrypoint de Service Worker (`background`) acceda a `window` o `document`.
3. Todo mensaje entre contextos corresponda a un contrato en `extension-architecture.md`.
