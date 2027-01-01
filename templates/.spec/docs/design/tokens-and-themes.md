---
artifact_type: design-tokens
theme_modes:
  - light
  - dark
  - system
shadow_dom_isolation:
  css_prefix: "ext-spec"
  root_selector: ":host"
  reset_strategy: "all: initial; font-family: var(--ext-spec-font-ui);"
semantic_colors:
  - token: "surface-primary"
    light_hex: "#FFFFFF"
    dark_hex: "#121417"
    role: "Fondo principal de popup y side panel"
  - token: "text-primary"
    light_hex: "#111827"
    dark_hex: "#F3F4F6"
    role: "Texto principal de interfaz"
  - token: "accent-primary"
    light_hex: "#2563EB"
    dark_hex: "#60A5FA"
    role: "Accion primaria y foco activo"
typography:
  display_font: "system-ui, -apple-system, sans-serif"
  ui_font: "system-ui, -apple-system, sans-serif"
  mono_font: "ui-monospace, SFMono-Regular, monospace"
surface_constraints:
  popup_max_width_px: 420
  popup_max_height_px: 580
  reduced_motion_respect: true
---
# Tokens y Temas — {{PROJECT_NAME}}

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| {{TODAY}} | {{CURRENT_VERSION}} | Inicialización de tokens base con soporte Shadow DOM. |
