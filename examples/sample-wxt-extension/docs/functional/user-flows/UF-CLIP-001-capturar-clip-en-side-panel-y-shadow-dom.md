---
id: UF-CLIP-001
title: "Capturar clip en side panel y Shadow DOM"
module: "clip"
actor: "Usuario"
surface_target: "popup"
entry_trigger: "Clic en icono de la extension"
status: "Borrador"
invokes_use_case: "UC-CLIP-001"
shortcut: "N/A"
shadow_dom_isolated: false
fsm_required: true
flow_diagram_mermaid: |
  stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: Accion usuario
    Loading --> Ready: Respuesta OK
    Loading --> Error: Error tipado
user_inputs:
  - name: "primaryAction"
    type: "button"
    required: true
visual_outputs:
  - element: "statusBanner"
    condition: "Estado Ready o Error"
    behavior: "Muestra feedback accesible sin bloquear el foco"
ui_states:
  - state: "Loading"
    trigger: "Envio de mensaje al Service Worker"
    feedback: "Indicador visual de carga"
    recovery: "Timeout con boton de reintento"
  - state: "Empty"
    trigger: "Sin elementos almacenados"
    feedback: "Estado vacio con llamada a la accion"
  - state: "Error"
    trigger: "Error devuelto por Bus de Mensajes o ContextInvalidated"
    feedback: "Mensaje legible y recuperacion segura"
accessibility:
  focus_management: "El foco inicial entra al contenedor principal al abrir la superficie"
  aria_roles: "Uso de roles landmark, status y aria-live polite"
  keyboard_navigation: "Navegacion completa con Tab, Shift+Tab, Enter y Escape"
---
# UF-CLIP-001 — Capturar clip en side panel y Shadow DOM

## Historial de Revisiones

| Fecha | Versión | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.2.0 | Creación inicial del flujo de interacción. |
