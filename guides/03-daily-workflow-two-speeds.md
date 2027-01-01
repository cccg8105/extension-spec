# Guía 03: Flujo Diario de Dos Velocidades — extension-spec

## Modelo de 3 Capas y Regla "Enriquecer antes de crear"

```mermaid
flowchart LR
    L1["Capa 1: Documentos Vivos (docs/functional, design, technical)"] -->|"Enriquecimiento y Pre-Resolve"| L2["Capa 2: Backlog (pending.md / items/*.md)"]
    L2 -->|"--with-change-spec"| L3["Capa 3: Detalle de Cambio (docs/backlog/changes/REQ-EXT-*.md)"]
    L3 -.->|"Delta tactico y /diagnose"| L1
```

## Flujo Autónomo de 12 Pasos

```mermaid
flowchart TD
    S["1. Evaluar Impacto"] --> Q{"MAJOR / MINOR?"}
    Q -->|"Si (Carril Completo)"| F1["2-3. Consultar index.md -> Enriquecer o crear UF-*/UC-*"]
    F1 --> F2["4-6. espec req:new --with-change-spec -> sync -> check"]
    Q -->|"No (PATCH Fast-Track)"| P1["2-4. /diagnose -> espec req:new --impact PATCH"]
    P1 --> F2
    F2 --> EXEC["7-9. Implementar en fronteras MV3 -> Tests -> /code-review"]
    EXEC --> PRE["10-11. Compuerta Pre-Resolve + graphify update (si aplica)"]
    PRE --> CLOSE(["12. espec check --strict-tokens --check-boundaries --check-manifest -> espec resolve --bump"])
```

## Defensa en Profundidad (`PreToolUse` -> `Stop` -> `pre-commit` -> CI)

1. **`PreToolUse` (`spec_backlog_guard.py`):** invoca `espec check --guard-path` antes de editar código fuente y bloquea (`deny` o `ask` en `.spec/config.yaml`) si falta un `REQ-EXT-*` activo con `Versión Objetivo` SemVer válida.
2. **`Stop` (`spec_stop_check.py`):** al cerrar cada turno valida `espec check --dir <root>` con guardia anti-bucle (máximo 1 auto-continuación).
3. **`pre-commit` (`espec check --staged`) y CI:** última línea de verificación en commits y Pull Requests.
