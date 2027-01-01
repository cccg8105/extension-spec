import re
from datetime import date
from pathlib import Path
from typing import List, Optional

from extension_spec.commands.sync_index_cmd import run_sync
from extension_spec.common import read_config_settings, render_placeholders, slugify
from extension_spec.validator.schema_validator import locate_framework_asset


def _next_req_number(project_root: Path, ctx_upper: str) -> int:
    pattern = re.compile(rf"\bREQ-EXT-{re.escape(ctx_upper)}-(\d{{3,}})\b")
    max_num = 0
    for md_path in (
        project_root / "docs" / "backlog" / "pending.md",
        project_root / "docs" / "backlog" / "changelog.md",
    ):
        if md_path.is_file():
            for m in pattern.finditer(md_path.read_text(encoding="utf-8", errors="ignore")):
                max_num = max(max_num, int(m.group(1)))
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        for item_file in items_dir.glob("REQ-EXT-*.md"):
            for m in pattern.finditer(item_file.read_text(encoding="utf-8", errors="ignore")):
                max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def _insert_under_milestone(pending_path: Path, milestone: str, entry_block: str) -> None:
    pending_path.parent.mkdir(parents=True, exist_ok=True)
    if not pending_path.is_file():
        pending_path.write_text(f"# Backlog Activo (`REQ-EXT-*`)\n\n## Milestone {milestone}\n\n{entry_block}\n", encoding="utf-8")
        return

    raw = pending_path.read_text(encoding="utf-8", errors="ignore")
    raw = raw.replace("_Sin requerimientos pendientes aún._\n", "").replace("_Sin requerimientos pendientes aún._", "")

    sync_placeholder = "__EXTENSION_SPEC_SYNC_ITEMS_PLACEHOLDER__"
    sync_block: Optional[str] = None
    sync_match = re.search(
        r"<!--\s*SYNC:ITEMS:START\s*-->.*?<!--\s*SYNC:ITEMS:END\s*-->",
        raw,
        flags=re.DOTALL,
    )
    if sync_match:
        sync_block = sync_match.group(0)
        raw_work = raw[: sync_match.start()] + sync_placeholder + raw[sync_match.end() :]
    else:
        raw_work = raw

    header = f"## Milestone {milestone}"
    if header in raw_work:
        idx = raw_work.index(header) + len(header)
        updated = raw_work[:idx] + "\n\n" + entry_block + "\n" + raw_work[idx:].lstrip("\n")
    else:
        updated = raw_work.rstrip() + f"\n\n{header}\n\n{entry_block}\n"

    if sync_block is not None:
        updated = updated.replace(sync_placeholder, sync_block, 1)
    pending_path.write_text(updated, encoding="utf-8")


def run_new_req(
    project_root: Path,
    title: str,
    impact: str = "MINOR",
    priority: str = "P2",
    scope: str = "full-feature",
    context: str = "CORE",
    target_version: Optional[str] = None,
    uc_csv: str = "",
    uf_csv: str = "",
    with_change_spec: bool = False,
    scaffold_specs: bool = False,
    from_audit: Optional[str] = None,
    per_file: Optional[bool] = None,
    multi_file: Optional[bool] = None,
) -> int:
    """Crea un nuevo REQ-EXT-* en pending.md o items/*.md con soporte --per-file, --with-change-spec y --scaffold-specs."""
    settings = read_config_settings(project_root)
    ctx_upper = re.sub(r"[^A-Z0-9]", "", context.upper()) or "CORE"
    next_num = _next_req_number(project_root, ctx_upper)
    req_id = f"REQ-EXT-{ctx_upper}-{next_num:03d}"

    ver_target = target_version or settings["current_milestone"] or "v0.2.0"
    if not ver_target.startswith("v"):
        ver_target = f"v{ver_target}"

    ucs: List[str] = [x.strip() for x in uc_csv.split(",") if x.strip()]
    ufs: List[str] = [x.strip() for x in uf_csv.split(",") if x.strip()]

    if scaffold_specs:
        tpl_dir = locate_framework_asset("templates")
        today_iso = date.today().isoformat()
        if not ucs and scope in ("background-domain", "full-feature"):
            uc_id = f"UC-{ctx_upper}-{next_num:03d}"
            ucs.append(uc_id)
            uc_path = project_root / "docs" / "functional" / "use-cases" / f"{uc_id}-{slugify(title)}.md"
            if tpl_dir and not uc_path.exists():
                tpl = (tpl_dir / ".spec" / "templates" / "_template_use_case.md").read_text(encoding="utf-8")
                uc_path.parent.mkdir(parents=True, exist_ok=True)
                uc_path.write_text(
                    render_placeholders(
                        tpl,
                        {
                            "ID": uc_id,
                            "TITLE": title,
                            "MODULE": ctx_upper.lower(),
                            "MODULE_UPPER": ctx_upper,
                            "TODAY": today_iso,
                            "CURRENT_VERSION": ver_target.lstrip("v"),
                        },
                    ),
                    encoding="utf-8",
                )
        if not ufs and scope in ("ui-surface", "content-script", "full-feature"):
            uf_id = f"UF-{ctx_upper}-{next_num:03d}"
            ufs.append(uf_id)
            uf_path = project_root / "docs" / "functional" / "user-flows" / f"{uf_id}-{slugify(title)}.md"
            if tpl_dir and not uf_path.exists():
                tpl = (tpl_dir / ".spec" / "templates" / "_template_user_flow.md").read_text(encoding="utf-8")
                uf_path.parent.mkdir(parents=True, exist_ok=True)
                uf_path.write_text(
                    render_placeholders(
                        tpl,
                        {
                            "ID": uf_id,
                            "TITLE": title,
                            "MODULE": ctx_upper.lower(),
                            "MODULE_UPPER": ctx_upper,
                            "TODAY": today_iso,
                            "CURRENT_VERSION": ver_target.lstrip("v"),
                        },
                    ),
                    encoding="utf-8",
                )

    change_spec_rel = ""
    if with_change_spec:
        change_spec_rel = f"docs/backlog/changes/{req_id}.md"
        cs_path = project_root / change_spec_rel
        cs_path.parent.mkdir(parents=True, exist_ok=True)
        tpl_dir = locate_framework_asset("templates")
        if tpl_dir:
            tpl_cs = (tpl_dir / ".spec" / "templates" / "_template_change_spec.md").read_text(encoding="utf-8")
            cs_content = render_placeholders(
                tpl_cs,
                {
                    "REQ_ID": req_id,
                    "TITLE": title,
                    "IMPACT_TYPE": impact,
                    "TARGET_VERSION": ver_target,
                    "SCOPE": scope,
                },
            )
        else:
            cs_content = f"# Detalle de Cambio: {req_id} — {title}\n"
        cs_path.write_text(cs_content, encoding="utf-8")

    uc_str = ", ".join(ucs) if ucs else "N/A"
    uf_str = ", ".join(ufs) if ufs else "N/A"
    audit_line = f"\n- **Origen Auditoria:** `{from_audit}`" if from_audit else ""
    cs_line = f"\n- **Detalle de Cambio:** [{req_id}.md](changes/{req_id}.md)" if change_spec_rel else ""

    _scope_contexts = {
        "ui-surface": "popup",
        "content-script": "content",
        "background-domain": "background, domain",
        "full-feature": "background, popup, domain",
        "permissions-release": "manifest",
    }
    affected_ctx_str = _scope_contexts.get(scope, "background, domain")

    entry_lines = [
        f"### {req_id}: {title}",
        f"- **Prioridad:** {priority} | **Impacto:** {impact} | **Alcance:** {scope}",
        f"- **Versión Objetivo:** {ver_target}",
        f"- **Contextos Afectados:** {affected_ctx_str}",
        f"- **Referencias Funcionales:** `UC`: {uc_str} | `UF`: {uf_str}",
        "- **Referencias Técnicas:** `docs/technical/extension-architecture.md`, `docs/technical/permissions-and-security.md`",
    ]
    entry_block = "\n".join(entry_lines) + cs_line + audit_line + "\n\n- [ ] Criterio de aceptacion inicial verificado\n"

    resolved_per_file = per_file if per_file is not None else multi_file
    use_multi = (
        resolved_per_file
        if resolved_per_file is not None
        else settings.get("backlog_mode") == "multi-file"
    )
    if use_multi:
        item_path = project_root / "docs" / "backlog" / "items" / f"{req_id}.md"
        item_path.parent.mkdir(parents=True, exist_ok=True)
        item_path.write_text(f"## Milestone {ver_target}\n\n{entry_block}", encoding="utf-8")
        print(f"[OK] Requerimiento creado en {item_path.relative_to(project_root).as_posix()}")
    else:
        pending_path = project_root / "docs" / "backlog" / "pending.md"
        _insert_under_milestone(pending_path, ver_target, entry_block)
        print(f"[OK] Requerimiento {req_id} agregado a docs/backlog/pending.md ({ver_target})")

    run_sync(project_root)
    return 0
