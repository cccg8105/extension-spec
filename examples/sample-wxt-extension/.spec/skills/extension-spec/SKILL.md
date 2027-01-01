---
name: extension-spec
description: Orquestador Gatekeeper de Dos Velocidades y Modelo de 3 Capas para extensiones web MV3.
---
# Skill: extension-spec

Usa este skill para coordinar el flujo completo de 12 pasos:
1. Clasificar `MAJOR`/`MINOR` (Carril Completo con `--with-change-spec`) vs `PATCH` (Fast-Track con `/diagnose`).
2. Consultar `docs/functional/index.md` y enriquecer `UF-*` / `UC-*` existentes antes de crear nuevos.
3. Exigir frontera estricta `UF-*` (UI/Shadow DOM) -> `UC-*` (dominio/Service Worker/storage).
4. Ejecutar `espec check --strict-tokens --check-boundaries --check-manifest`, compuerta `Pre-Resolve` y `espec resolve`.
