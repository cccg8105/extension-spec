import re
import shutil
from datetime import date
from pathlib import Path
from typing import Optional

from extension_spec import __version__
from extension_spec.common import HARNESS_NAMES, build_doc_context, read_config_settings, render_placeholders
from extension_spec.commands.init_cmd import install_harnesses
from extension_spec.detector.ecosystem_detector import detect_project_ecosystem, get_profile_by_name
from extension_spec.validator.schema_validator import locate_framework_asset


def run_update(
    project_root: Path,
    harness: Optional[str] = None,
    refresh_stack: bool = False,
    dry_run: bool = False,
    ci: Optional[str] = None,
) -> int:
    """Actualiza blueprints, skills, hooks y reglas de harness sin destruir docs del proyecto."""
    if not (project_root / ".spec" / "config.yaml").is_file():
        print("[ERROR] No se encontro .spec/config.yaml. Ejecuta 'espec init' primero.")
        return 1

    templates_dir = locate_framework_asset("templates")
    harnesses_dir = locate_framework_asset("harnesses")
    if not templates_dir or not harnesses_dir:
        print("[ERROR] No se localizaron templates/ o harnesses/ del framework.")
        return 1

    settings = read_config_settings(project_root)
    if refresh_stack:
        profile = detect_project_ecosystem(project_root)
    else:
        profile = get_profile_by_name(settings["ecosystem"])
        profile["ui_toolkit"] = settings["ui_toolkit"]
        profile["ecosystem_name"] = settings["ecosystem"]
        profile["manifest_file"] = settings["manifest_file"]

    if harness == "all":
        selected = list(HARNESS_NAMES)
    elif harness:
        selected = [h.strip().lower() for h in harness.split(",") if h.strip().lower() in HARNESS_NAMES]
    else:
        selected = list(settings.get("harnesses") or ["antigravity"])

    context = build_doc_context(
        project_name=settings["project_name"],
        profile=profile,
        current_version=settings["current_version"],
        milestone_version=settings["current_milestone"],
        versioning=settings["versioning_scheme"],
        today_iso=date.today().isoformat(),
        harness=selected[0] if len(selected) == 1 else "all",
        framework_version=__version__,
        ui_toolkit=profile["ui_toolkit"],
    )

    for rel_sub in (".spec/templates", ".spec/skills", ".spec/hooks", ".agents/hooks"):
        src_sub = templates_dir / rel_sub
        if src_sub.is_dir():
            if dry_run:
                print(f"[DRY-RUN] Sincronizaria {rel_sub}/")
            else:
                shutil.copytree(src_sub, project_root / rel_sub, dirs_exist_ok=True)

    install_harnesses(project_root, selected, context, templates_dir, harnesses_dir, dry_run=dry_run)

    if refresh_stack:
        tech_stack = project_root / "docs" / "technical" / "tech-stack.md"
        if tech_stack.is_file():
            raw = tech_stack.read_text(encoding="utf-8", errors="ignore")
            sync_block = (
                "<!-- SYNC:TECH_STACK:START -->\n"
                f"- **Framework WebExtension:** `{profile['ecosystem']}` (`{profile['runtime_label']}`)\n"
                f"- **UI Toolkit:** `{profile['ui_toolkit']}`\n"
                f"- **Lenguaje:** `{profile['language']}`\n"
                f"- **Testing Unitario / E2E:** `{profile['unit_test_runner']}` / `{profile['e2e_test_runner']}`\n"
                "<!-- SYNC:TECH_STACK:END -->"
            )
            updated = re.sub(
                r"<!-- SYNC:TECH_STACK:START -->.*?<!-- SYNC:TECH_STACK:END -->",
                sync_block,
                raw,
                flags=re.DOTALL,
            )
            if not dry_run and updated != raw:
                tech_stack.write_text(updated, encoding="utf-8")

    if ci == "github":
        ci_src = templates_dir / ".github" / "workflows" / "extension-spec-check.yml"
        if ci_src.is_file():
            if dry_run:
                print("[DRY-RUN] Instalaria/actualizaria .github/workflows/extension-spec-check.yml")
            else:
                ci_dst = project_root / ".github" / "workflows" / "extension-spec-check.yml"
                ci_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ci_src, ci_dst)

    prefix = "[DRY-RUN] " if dry_run else "[OK] "
    print(f"{prefix}extension-spec actualizado a v{__version__} (harnesses={','.join(selected)}).")
    return 0
