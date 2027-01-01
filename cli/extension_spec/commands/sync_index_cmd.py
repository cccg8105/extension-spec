import re
from pathlib import Path
from typing import Dict, List

from extension_spec.validator.schema_validator import export_w3c_dtcg_tokens, parse_yaml_frontmatter


def _collect_functional_rows(directory: Path, prefix: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    if not directory.is_dir():
        return rows
    for md_file in sorted(directory.glob(f"{prefix}-*.md")):
        fm, _, ok = parse_yaml_frontmatter(md_file.read_text(encoding="utf-8", errors="ignore"))
        if not ok:
            continue
        rows.append(
            {
                "id": str(fm.get("id") or md_file.stem),
                "title": str(fm.get("title") or md_file.stem),
                "module": str(fm.get("module") or "core"),
                "surface": str(fm.get("surface_target") or "-"),
                "invokes": str(fm.get("invokes_use_case") or "-"),
                "trigger": str(fm.get("trigger") or "-"),
                "status": str(fm.get("status") or "Borrador"),
                "file": md_file.name,
            }
        )
    return rows


def collect_backlog_items(project_root: Path) -> List[Dict[str, str]]:
    """Extrae items REQ-EXT-* desde pending.md e items/*.md."""
    sources: List[Path] = []
    pending = project_root / "docs" / "backlog" / "pending.md"
    if pending.is_file():
        sources.append(pending)
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        sources.extend(sorted(items_dir.glob("REQ-EXT-*.md")))

    items: List[Dict[str, str]] = []
    req_hdr_re = re.compile(r"^###\s+(REQ-EXT-[A-Z0-9]+-\d{3,})\s*:\s*(.+)$")
    for src in sources:
        raw = src.read_text(encoding="utf-8", errors="ignore")
        current: Dict[str, str] = {}
        for line in raw.splitlines():
            m = req_hdr_re.match(line.strip())
            if m:
                if current:
                    items.append(current)
                current = {
                    "id": m.group(1),
                    "title": m.group(2).strip(),
                    "priority": "P2",
                    "impact": "MINOR",
                    "scope": "full-feature",
                    "version": "-",
                    "status": "Pendiente",
                }
                continue
            if not current:
                continue
            if "**Prioridad:**" in line:
                mp = re.search(r"\*\*Prioridad:\*\*\s*([A-Z0-9]+)", line)
                mi = re.search(r"\*\*Impacto:\*\*\s*([A-Z]+)", line)
                ms = re.search(r"\*\*Alcance:\*\*\s*([a-z-]+)", line)
                if mp:
                    current["priority"] = mp.group(1)
                if mi:
                    current["impact"] = mi.group(1)
                if ms:
                    current["scope"] = ms.group(1)
            elif "**Versión Objetivo:**" in line:
                mv = re.search(r"\*\*Versión Objetivo:\*\*\s*(\S+)", line)
                if mv:
                    current["version"] = mv.group(1)
        if current:
            items.append(current)
    return items


def run_sync(project_root: Path, export_tokens: bool = False) -> int:
    """Sincroniza indices de backlog, funcional, diseno y exporta tokens W3C DTCG."""
    # 1. Backlog index
    backlog_items = collect_backlog_items(project_root)
    backlog_lines = [
        "# Índice del Backlog",
        "",
        "> Generado automáticamente por `espec sync`.",
        "",
        "| ID | Título | Prioridad | Impacto | Versión | Alcance | Estado |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if backlog_items:
        for it in backlog_items:
            backlog_lines.append(
                f"| {it['id']} | {it['title']} | {it['priority']} | {it['impact']} | {it['version']} | {it['scope']} | {it['status']} |"
            )
    else:
        backlog_lines.append("| _Sin requerimientos activos_ | - | - | - | - | - | - |")
    backlog_idx = project_root / "docs" / "backlog" / "index.md"
    backlog_idx.parent.mkdir(parents=True, exist_ok=True)
    backlog_idx.write_text("\n".join(backlog_lines) + "\n", encoding="utf-8")

    # 2. Functional index
    ufs = _collect_functional_rows(project_root / "docs" / "functional" / "user-flows", "UF")
    ucs = _collect_functional_rows(project_root / "docs" / "functional" / "use-cases", "UC")
    func_lines = [
        "# Índice Funcional (`UC-*` y `UF-*`)",
        "",
        "> Sincronizado automáticamente por `espec sync`.",
        "",
        "## Flujos de Interacción (`UF-*`)",
        "",
        "| ID | Título | Superficie | Caso de Uso Invocado | Estado |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    if ufs:
        for row in ufs:
            func_lines.append(
                f"| [{row['id']}](user-flows/{row['file']}) | {row['title']} | {row['surface']} | {row['invokes']} | {row['status']} |"
            )
    else:
        func_lines.append("| _Ninguno_ | - | - | - | - |")

    func_lines.extend(
        [
            "",
            "## Casos de Uso de Dominio (`UC-*`)",
            "",
            "| ID | Título | Módulo | Disparador | Estado |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    if ucs:
        for row in ucs:
            func_lines.append(
                f"| [{row['id']}](use-cases/{row['file']}) | {row['title']} | {row['module']} | {row['trigger']} | {row['status']} |"
            )
    else:
        func_lines.append("| _Ninguno_ | - | - | - | - |")

    func_idx = project_root / "docs" / "functional" / "index.md"
    func_idx.parent.mkdir(parents=True, exist_ok=True)
    func_idx.write_text("\n".join(func_lines) + "\n", encoding="utf-8")

    # 3. Design index & optional W3C DTCG export
    tokens_md = project_root / "docs" / "design" / "tokens-and-themes.md"
    tokens_json = project_root / "docs" / "design" / "tokens.json"
    exported = False
    if export_tokens and tokens_md.is_file():
        exported = export_w3c_dtcg_tokens(tokens_md, tokens_json)

    design_lines = [
        "# Índice de Diseño",
        "",
        "> Sincronizado automáticamente por `espec sync`.",
        "",
        "- [Tokens y Temas (`tokens-and-themes.md`)](tokens-and-themes.md)",
    ]
    if tokens_json.is_file():
        design_lines.append("- [Tokens W3C DTCG (`tokens.json`)](tokens.json)")
    design_idx = project_root / "docs" / "design" / "index.md"
    design_idx.parent.mkdir(parents=True, exist_ok=True)
    design_idx.write_text("\n".join(design_lines) + "\n", encoding="utf-8")

    extra = " + docs/design/tokens.json exportado" if exported else ""
    print(
        f"[OK] Indices sincronizados (backlog={len(backlog_items)}, UF={len(ufs)}, UC={len(ucs)}){extra}."
    )
    return 0
