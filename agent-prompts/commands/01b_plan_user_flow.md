# Comando 01b: Planificar Flujo de Interacción (`UF-*`)

Redacta o enriquece `docs/functional/user-flows/UF-[MODULO]-[NUM].md` usando `.spec/templates/_template_user_flow.md`.
- Define `surface_target` (`popup`, `sidepanel`, `options`, `devtools`, `injected-shadow-ui`, `newtab`), `invokes_use_case`, estados UI (`Loading`, `Empty`, `Error`, `ContextInvalidated`), Shadow DOM si es UI inyectada y requisitos ARIA.
- Prohibido redactar reglas de negocio `[BR-*]` o manipular `chrome.storage` directamente.
