# Registro de Cambios (Changelog)

Todos los cambios notables en `extension-spec` se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto se adhiere a [Semantic Versioning 2.0.0](https://semver.org/lang/es/).

---

## Guía de Versionamiento Semántico (SemVer)

- **MAJOR (x.0.0):** Cambios que rompen la compatibilidad hacia atrás en estructura (`.spec/`, `docs/`), campos obligatorios de `schemas/` o contratos públicos del CLI (`extension-spec` / `espec`).
- **MINOR (0.x.0):** Nuevas capacidades compatibles hacia atrás (nuevos perfiles de extensión, nuevos blueprints, comandos o validaciones opcionales).
- **PATCH (0.0.x):** Correcciones y mejoras internas compatibles hacia atrás.

---

## [Unreleased]

### Added
- Fundación del repositorio (Fase 0 / Wave 0): definición de arquitectura MV3 multi-contexto, 7 frameworks WebExtension y 6 toolkits UI junto con la frontera estricta `UF-*` vs. `UC-*` en `ARCHITECTURE.md`; plan incremental y mapa de oleadas paralelas en `ROADMAP.md`; portada ejecutiva en `README.md`; gobernanza Git/SemVer en `.agents/rules/repo-workflow.md` y `CONTRIBUTING.md`; empaquetado Hatchling en `pyproject.toml`; `.gitignore`, `.gitattributes`, validador/actualizador atómico SemVer en `scripts/bump_version.py` y paquete base `cli/extension_spec/`.
