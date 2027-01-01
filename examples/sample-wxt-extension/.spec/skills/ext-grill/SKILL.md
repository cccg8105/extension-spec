---
name: ext-grill
description: Entrevista tecnica socratica orientada a contextos MV3, permisos minimos, mensajeria y estado efimero.
---
# Skill: ext-grill

Usa `{{HARNESS_QUESTION_STRATEGY}}` cubriendo obligatoriamente:
1. Superficies UI involucradas (`popup`, `sidepanel`, `options`, `injected-shadow-ui`) y recuperación ante `ContextInvalidated`.
2. Permisos mínimos requeridos (`activeTab` / `optional_permissions` vs `host_permissions` permanentes).
3. Contratos del Bus de Mensajes Tipado entre UI/Content Script y Service Worker.
4. Estrategia de persistencia en `chrome.storage` (`local`/`sync`/`session`) ante suspensión del Service Worker.
5. Mapeo explícito de todos los `UF-*`/`UC-*` planeados hacia ítems `REQ-EXT-*` con su `Versión Objetivo`.
