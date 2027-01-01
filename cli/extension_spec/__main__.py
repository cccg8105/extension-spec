"""CLI principal de extension-spec (alias espec)."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from extension_spec import __version__
from extension_spec.commands.bootstrap_cmd import run_bootstrap
from extension_spec.commands.check_cmd import run_check
from extension_spec.commands.init_cmd import run_init
from extension_spec.commands.new_req_cmd import run_new_req
from extension_spec.commands.resolve_cmd import run_resolve
from extension_spec.commands.sync_index_cmd import run_sync
from extension_spec.commands.update_cmd import run_update


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="espec",
        description="CLI de Spec-Driven Development para extensiones web MV3 (extension-spec).",
    )
    parser.add_argument("--version", action="version", version=f"extension-spec {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Inicializa .spec/, docs/, harnesses y hooks en un proyecto.")
    p_init.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_init.add_argument("--ecosystem", default=None, help="wxt|vite-crxjs|plasmo|extension-js|webpack-webext|esbuild-webext|vanilla-mv3")
    p_init.add_argument("--ui-toolkit", default=None, help="react|vue|svelte|solid|preact|vanilla")
    p_init.add_argument("--harness", default="antigravity", help="antigravity|claude|cursor|windsurf|grok|all")
    p_init.add_argument("--versioning", default="semver", choices=("semver", "calver", "sequential"))
    p_init.add_argument("--ci", default=None, choices=("github",), help="Instala workflow CI consumidor")
    p_init.add_argument("-i", "--interactive", action="store_true", help="Modo interactivo")
    p_init.add_argument("-f", "--force", action="store_true", help="Sobrescribir configuracion y docs existentes")
    p_init.add_argument("--mode", default="auto", choices=("auto", "greenfield", "brownfield"), help="Modo del proyecto")

    p_upd = sub.add_parser("update", help="Actualiza templates, skills, hooks y reglas gestionadas.")
    p_upd.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_upd.add_argument("--harness", default=None, help="Harness especifico a actualizar o all")
    p_upd.add_argument("--refresh-stack", action="store_true", help="Redetecta framework, toolkit UI y contextos")
    p_upd.add_argument("--dry-run", action="store_true", help="Simula cambios sin escribir en disco")
    p_upd.add_argument("--ci", default=None, choices=("none", "github"), help="Instala o omite workflow CI")

    p_boot = sub.add_parser("bootstrap", help="Escanea un proyecto existente (Brownfield) y genera bootstrap-report.md.")
    p_boot.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_boot.add_argument("--mode", default="auto", choices=("auto", "full", "progressive"), help="Alcance del levantamiento")
    p_boot.add_argument("--reset", action="store_true", help="Regenera .spec/bootstrap-report.md desde cero")

    p_req = sub.add_parser("req:new", help="Crea un requerimiento REQ-EXT-* en el backlog.")
    p_req.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_req.add_argument("--title", required=True, help="Titulo corto del requerimiento")
    p_req.add_argument("--impact", default="MINOR", choices=("MAJOR", "MINOR", "PATCH"))
    p_req.add_argument("--priority", default="P2", choices=("P1", "P2", "P3"))
    p_req.add_argument("--scope", default="full-feature", choices=("ui-surface", "content-script", "background-domain", "full-feature", "permissions-release"))
    p_req.add_argument("--context", default="CORE", help="Contexto/modulo corto para el ID (ej. POPUP, SYNC)")
    p_req.add_argument("--target-version", default=None, help="Version objetivo SemVer (ej. v0.2.0)")
    p_req.add_argument("--uc", default="", help="Lista separada por comas de UC-* vinculados")
    p_req.add_argument("--uf", default="", help="Lista separada por comas de UF-* vinculados")
    p_req.add_argument("--with-change-spec", action="store_true", help="Genera docs/backlog/changes/REQ-EXT-*.md")
    p_req.add_argument("--scaffold-specs", action="store_true", help="Crea borradores UC/UF si no existen")
    p_req.add_argument("--from-audit", default=None, help="Promueve un hallazgo AUDIT-EXT-*")
    p_req.add_argument(
        "--per-file",
        "--multi-file",
        dest="per_file",
        action="store_true",
        default=None,
        help="Escribe en docs/backlog/items/REQ-EXT-*.md",
    )

    p_sync = sub.add_parser("sync", help="Sincroniza indices de backlog, funcional, diseno y exporta tokens.")
    p_sync.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_sync.add_argument("--export-tokens", action="store_true", help="Exporta docs/design/tokens.json (W3C DTCG)")

    p_chk = sub.add_parser("check", help="Valida esquemas, manifest MV3, fronteras, tokens y compuerta PreToolUse.")
    p_chk.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_chk.add_argument("--staged", action="store_true", help="Valida archivos en git stage")
    p_chk.add_argument("--strict-tokens", action="store_true", help="Bloquea colores hex literales en UI")
    p_chk.add_argument("--check-boundaries", action="store_true", help="Verifica aislamiento domain/, XSS, Bus de Mensajes y Service Worker")
    p_chk.add_argument("--check-manifest", action="store_true", help="Valida manifest.json MV3 y cruce de permisos")
    p_chk.add_argument("--check-bundles", action="store_true", help="Verifica presupuestos de tamano y ausencia de sourcemaps en dist/.output")
    p_chk.add_argument("--security", action="store_true", help="Escanea secretos locales y auditoria npm")
    p_chk.add_argument("--strict-backlog", action="store_true", help="Falla ante UF/UC huerfanos sin REQ-EXT-*")
    p_chk.add_argument("--warn-only", action="store_true", help="Convierte errores en advertencias (transicion Brownfield)")
    p_chk.add_argument("--guard-path", default=None, help="Modo PreToolUse: evalua si una ruta puede editarse")
    p_chk.add_argument("--hook-mode", default=None, choices=("deny", "ask", "off"), help="Sobrescribe hooks.pre_tool_use_mode")

    p_res = sub.add_parser("resolve", help="Emite Checklist Pre-Resolve y cierra un REQ-EXT-* hacia changelog.md.")
    p_res.add_argument("req_id", help="ID del requerimiento a resolver (ej. REQ-EXT-CORE-001)")
    p_res.add_argument("--dir", default=".", help="Directorio del proyecto consumidor")
    p_res.add_argument("--bump", default=None, help="Nueva version SemVer a aplicar en package.json, manifest.json y config.yaml")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    project_root = Path(args.dir).resolve()

    if args.command == "init":
        return run_init(
            project_root=project_root,
            ecosystem=args.ecosystem,
            ui_toolkit=args.ui_toolkit,
            harness=args.harness,
            versioning=args.versioning,
            ci=args.ci,
            interactive=args.interactive,
            force=args.force,
            mode=args.mode,
        )
    if args.command == "update":
        return run_update(
            project_root=project_root,
            harness=args.harness,
            refresh_stack=args.refresh_stack,
            dry_run=args.dry_run,
            ci=args.ci,
        )
    if args.command == "bootstrap":
        return run_bootstrap(project_root=project_root, mode=args.mode, reset=args.reset)
    if args.command == "req:new":
        return run_new_req(
            project_root=project_root,
            title=args.title,
            impact=args.impact,
            priority=args.priority,
            scope=args.scope,
            context=args.context,
            target_version=args.target_version,
            uc_csv=args.uc,
            uf_csv=args.uf,
            with_change_spec=args.with_change_spec,
            scaffold_specs=args.scaffold_specs,
            from_audit=args.from_audit,
            per_file=args.per_file,
        )
    if args.command == "sync":
        return run_sync(project_root=project_root, export_tokens=args.export_tokens)
    if args.command == "check":
        return run_check(
            project_root=project_root,
            staged=args.staged,
            strict_tokens=args.strict_tokens,
            check_boundaries=args.check_boundaries,
            check_manifest=args.check_manifest,
            check_bundles=args.check_bundles,
            security=args.security,
            strict_backlog=args.strict_backlog,
            warn_only=args.warn_only,
            guard_path=args.guard_path,
            hook_mode=args.hook_mode,
        )
    if args.command == "resolve":
        return run_resolve(project_root=project_root, req_id=args.req_id, bump=args.bump)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
