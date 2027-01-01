import json
import re
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional

from extension_spec import __version__
from extension_spec.common import HARNESS_NAMES, build_doc_context, render_placeholders
from extension_spec.detector.ecosystem_detector import detect_project_ecosystem
from extension_spec.detector.version_extractor import extract_version_from_file
from extension_spec.validator.schema_validator import locate_framework_asset


def _merge_hook_json(target: Path, template_path: Path, harness: str, dry_run: bool = False) -> None:
    """Fusiona hooks gestionados en archivos JSON del harness sin destruir configuracion previa."""
    if not template_path.is_file():
        return
    try:
        tpl_data = json.loads(template_path.read_text(encoding="utf-8"))
    except Exception:
        return

    existing: Dict[str, Any] = {}
    if target.is_file():
        try:
            loaded = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing = loaded
        except Exception:
            print(f"[WARN] JSON invalido en {target.name}; se omite fusion de hooks.")
            return

    if harness == "cursor":
        existing.setdefault("version", tpl_data.get("version", 1))
        hooks_map = existing.setdefault("hooks", {})
        if not isinstance(hooks_map, dict):
            hooks_map = {}
            existing["hooks"] = hooks_map
        for event_name in ("preToolUse", "stop"):
            tpl_entries = tpl_data.get("hooks", {}).get(event_name, [])
            cur_entries = hooks_map.setdefault(event_name, [])
            if isinstance(cur_entries, list):
                existing_cmds = {e.get("command") for e in cur_entries if isinstance(e, dict)}
                for item in tpl_entries:
                    if isinstance(item, dict) and item.get("command") not in existing_cmds:
                        cur_entries.append(item)
    else:
        hooks_map = existing.setdefault("hooks", {})
        if not isinstance(hooks_map, dict):
            hooks_map = {}
            existing["hooks"] = hooks_map
        for event_name in ("PreToolUse", "Stop"):
            tpl_entries = tpl_data.get("hooks", {}).get(event_name, [])
            cur_entries = hooks_map.setdefault(event_name, [])
            if isinstance(cur_entries, list):
                serialized = {json.dumps(e, sort_keys=True) for e in cur_entries}
                for item in tpl_entries:
                    key = json.dumps(item, sort_keys=True)
                    if key not in serialized:
                        cur_entries.append(item)

    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _upsert_marked_block(target: Path, block_text: str, marker_prefix: str = "<!--", dry_run: bool = False) -> None:
    """Inserta o reemplaza bloque delimitado por EXTENSION-SPEC:START/END preservando reglas propias."""
    if marker_prefix == "#":
        start_tok, end_tok = "# EXTENSION-SPEC:START", "# EXTENSION-SPEC:END"
    else:
        start_tok, end_tok = "<!-- EXTENSION-SPEC:START -->", "<!-- EXTENSION-SPEC:END -->"

    if target.is_file():
        current = target.read_text(encoding="utf-8", errors="ignore")
        pattern = re.compile(rf"{re.escape(start_tok)}.*?{re.escape(end_tok)}", re.DOTALL)
        if pattern.search(current):
            updated = pattern.sub(block_text.strip(), current)
        else:
            updated = current.rstrip() + "\n\n" + block_text.strip() + "\n"
    else:
        updated = block_text.strip() + "\n"

    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(updated, encoding="utf-8")


def install_harnesses(
    project_root: Path,
    selected_harnesses: List[str],
    context: Dict[str, str],
    templates_dir: Path,
    harnesses_dir: Path,
    dry_run: bool = False,
) -> None:
    """Instala reglas, slash commands y hooks para los harnesses elegidos."""
    for h in selected_harnesses:
        if h == "antigravity":
            rule_src = harnesses_dir / "antigravity" / "rules" / "extension-spec.md"
            if rule_src.is_file():
                _upsert_marked_block(
                    project_root / ".agents" / "rules" / "extension-spec.md",
                    render_placeholders(rule_src.read_text(encoding="utf-8"), context),
                    dry_run=dry_run,
                )
            skills_src = templates_dir / ".spec" / "skills"
            if skills_src.is_dir() and not dry_run:
                shutil.copytree(skills_src, project_root / ".agents" / "skills", dirs_exist_ok=True)
            _merge_hook_json(
                project_root / ".agents" / "hooks.json",
                harnesses_dir / "antigravity" / "hooks.json",
                "antigravity",
                dry_run=dry_run,
            )

        elif h == "claude":
            src = harnesses_dir / "claude" / "CLAUDE.md"
            if src.is_file():
                _upsert_marked_block(
                    project_root / "CLAUDE.md",
                    render_placeholders(src.read_text(encoding="utf-8"), context),
                    dry_run=dry_run,
                )
            cmds_src = templates_dir / ".claude" / "commands"
            if cmds_src.is_dir() and not dry_run:
                shutil.copytree(cmds_src, project_root / ".claude" / "commands", dirs_exist_ok=True)
            _merge_hook_json(
                project_root / ".claude" / "settings.json",
                harnesses_dir / "claude" / "settings.hooks.json",
                "claude",
                dry_run=dry_run,
            )

        elif h == "cursor":
            src = harnesses_dir / "cursor" / "rules" / "extension-spec.mdc"
            if src.is_file():
                _upsert_marked_block(
                    project_root / ".cursor" / "rules" / "extension-spec.mdc",
                    render_placeholders(src.read_text(encoding="utf-8"), context),
                    dry_run=dry_run,
                )
            cmds_src = templates_dir / ".cursor" / "commands"
            if cmds_src.is_dir() and not dry_run:
                shutil.copytree(cmds_src, project_root / ".cursor" / "commands", dirs_exist_ok=True)
            _merge_hook_json(
                project_root / ".cursor" / "hooks.json",
                harnesses_dir / "cursor" / "hooks.json",
                "cursor",
                dry_run=dry_run,
            )

        elif h == "grok":
            _merge_hook_json(
                project_root / ".grok" / "hooks" / "extension-spec-backlog-guard.json",
                harnesses_dir / "grok" / "hooks.json",
                "grok",
                dry_run=dry_run,
            )

        elif h == "windsurf":
            src = harnesses_dir / "windsurf" / ".windsurfrules"
            if src.is_file():
                _upsert_marked_block(
                    project_root / ".windsurfrules",
                    render_placeholders(src.read_text(encoding="utf-8"), context),
                    marker_prefix="#",
                    dry_run=dry_run,
                )
            wf_src = templates_dir / ".windsurf" / "workflows"
            if wf_src.is_dir() and not dry_run:
                shutil.copytree(wf_src, project_root / ".windsurf" / "workflows", dirs_exist_ok=True)


def run_init(
    project_root: Path,
    ecosystem: Optional[str] = None,
    ui_toolkit: Optional[str] = None,
    harness: str = "antigravity",
    versioning: str = "semver",
    ci: Optional[str] = None,
) -> int:
    """Inicializa .spec/, docs/, harnesses y hooks en el proyecto consumidor."""
    templates_dir = locate_framework_asset("templates")
    harnesses_dir = locate_framework_asset("harnesses")
    if not templates_dir or not harnesses_dir:
        print("[ERROR] No se localizaron templates/ o harnesses/ del framework.")
        return 1

    project_root.mkdir(parents=True, exist_ok=True)
    profile = detect_project_ecosystem(
        project_root,
        override_ecosystem=ecosystem,
        override_ui_toolkit=ui_toolkit,
    )
    ver_file = project_root / profile.get("version_file", "package.json")
    detected_ver = extract_version_from_file(ver_file) or "0.1.0"
    milestone_ver = f"v{detected_ver}" if not detected_ver.startswith("v") else detected_ver

    if harness == "all":
        selected = list(HARNESS_NAMES)
    else:
        selected = [h.strip().lower() for h in harness.split(",") if h.strip().lower() in HARNESS_NAMES]
        if not selected:
            selected = ["antigravity"]

    context = build_doc_context(
        project_name=project_root.name or "web-extension",
        profile=profile,
        current_version=detected_ver,
        milestone_version=milestone_ver,
        versioning=versioning,
        today_iso=date.today().isoformat(),
        harness=selected[0] if len(selected) == 1 else "all",
        framework_version=__version__,
        ui_toolkit=profile["ui_toolkit"],
    )

    # 1. Copiar .spec/templates, .spec/skills, .spec/hooks y .agents/hooks
    for rel_sub in (".spec/templates", ".spec/skills", ".spec/hooks", ".agents/hooks"):
        src_sub = templates_dir / rel_sub
        if src_sub.is_dir():
            shutil.copytree(src_sub, project_root / rel_sub, dirs_exist_ok=True)

    # 2. Renderizar .spec/config.yaml si no existe
    cfg_dst = project_root / ".spec" / "config.yaml"
    if not cfg_dst.is_file():
        cfg_raw = render_placeholders((templates_dir / ".spec" / "config.yaml").read_text(encoding="utf-8"), context)
        cfg_dst.parent.mkdir(parents=True, exist_ok=True)
        cfg_dst.write_text(cfg_raw, encoding="utf-8")

    # 3. Renderizar docs/ sin sobrescribir documentos existentes del usuario
    docs_src = templates_dir / ".spec" / "docs"
    for src_file in docs_src.rglob("*"):
        if not src_file.is_file():
            continue
        rel = src_file.relative_to(docs_src)
        dst_file = project_root / "docs" / rel
        if dst_file.exists():
            continue
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        if src_file.name == ".gitkeep":
            dst_file.write_text("", encoding="utf-8")
        else:
            rendered = render_placeholders(src_file.read_text(encoding="utf-8"), context)
            dst_file.write_text(rendered, encoding="utf-8")

    # 4. Instalar harnesses, hooks y pre-commit
    install_harnesses(project_root, selected, context, templates_dir, harnesses_dir)

    precommit_src = templates_dir / ".githooks" / "pre-commit"
    if precommit_src.is_file():
        hook_dst = project_root / ".githooks" / "pre-commit"
        hook_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(precommit_src, hook_dst)

    if ci == "github":
        ci_src = templates_dir / ".github" / "workflows" / "extension-spec-check.yml"
        if ci_src.is_file():
            ci_dst = project_root / ".github" / "workflows" / "extension-spec-check.yml"
            ci_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ci_src, ci_dst)

    print(
        f"[OK] extension-spec v{__version__} inicializado en '{project_root}' "
        f"(ecosystem={profile['ecosystem']}, ui_toolkit={profile['ui_toolkit']}, harnesses={','.join(selected)})."
    )
    return 0
