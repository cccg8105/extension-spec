import re
from datetime import date
from pathlib import Path
from typing import Optional

from extension_spec.common import read_config_settings
from extension_spec.detector.version_extractor import sync_extension_manifest_versions


def _extract_req_block(text: str, req_id: str) -> Optional[str]:
    pattern = re.compile(
        rf"(^###\s+{re.escape(req_id)}\b.*?)(?=^###\s+REQ-EXT-|^##\s+Milestone|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    m = pattern.search(text)
    return m.group(1) if m else None


def run_resolve(project_root: Path, req_id: str, bump: Optional[str] = None) -> int:
    """Emite Checklist Pre-Resolve, mueve REQ-EXT-* a changelog.md y opcionalmente actualiza SemVer."""
    req_block: Optional[str] = None
    source_path: Optional[Path] = None
    is_multi_file = False

    item_file = project_root / "docs" / "backlog" / "items" / f"{req_id}.md"
    pending_path = project_root / "docs" / "backlog" / "pending.md"

    if item_file.is_file():
        raw = item_file.read_text(encoding="utf-8", errors="ignore")
        req_block = _extract_req_block(raw, req_id)
        source_path = item_file
        is_multi_file = True
    elif pending_path.is_file():
        raw = pending_path.read_text(encoding="utf-8", errors="ignore")
        req_block = _extract_req_block(raw, req_id)
        source_path = pending_path

    if not req_block or not source_path:
        print(f"[ERROR] No se encontro '{req_id}' en el backlog activo.")
        return 1

    # Checklist Pre-Resolve (funcional + tecnico)
    func_refs = re.findall(r"\b(?:UC|UF)-[A-Z0-9]+-\d{3,}\b", req_block)
    tech_refs = re.findall(r"docs/technical/[a-z0-9-]+\.md", req_block)
    print("Checklist Pre-Resolve:")
    print(f"  - Referencias Funcionales: {', '.join(func_refs) if func_refs else 'Ninguna'}")
    print(f"  - Referencias Tecnicas: {', '.join(tech_refs) if tech_refs else 'Ninguna'}")
    print("  - Verificar que Documentos Vivos y Rolling Window (<= 3 filas) esten actualizados.")

    title_m = re.match(rf"^###\s+{re.escape(req_id)}\s*:\s*(.+)$", req_block.splitlines()[0].strip())
    title = title_m.group(1).strip() if title_m else req_id

    # Remover del origen
    if is_multi_file:
        source_path.unlink()
    else:
        raw = source_path.read_text(encoding="utf-8", errors="ignore")
        updated_pending = raw.replace(req_block, "").strip() + "\n"
        source_path.write_text(updated_pending, encoding="utf-8")

    # Agregar a changelog.md
    changelog_path = project_root / "docs" / "backlog" / "changelog.md"
    changelog_path.parent.mkdir(parents=True, exist_ok=True)
    today_iso = date.today().isoformat()
    entry_line = f"- **{today_iso}** `{req_id}`: {title}"
    if changelog_path.is_file():
        ch_raw = changelog_path.read_text(encoding="utf-8", errors="ignore").rstrip()
        changelog_path.write_text(ch_raw + "\n" + entry_line + "\n", encoding="utf-8")
    else:
        changelog_path.write_text(f"# Changelog\n\n{entry_line}\n", encoding="utf-8")

    # Bump multi-manifiesto opcional
    if bump:
        clean_ver = bump.strip().lstrip("vV")
        synced = sync_extension_manifest_versions(project_root, clean_ver)
        cfg_path = project_root / ".spec" / "config.yaml"
        if cfg_path.is_file():
            cfg_raw = cfg_path.read_text(encoding="utf-8", errors="ignore")
            cfg_raw = re.sub(
                r'(?m)^(current_version:\s*)"[^"]*"',
                rf'\g<1>"{clean_ver}"',
                cfg_raw,
            )
            cfg_raw = re.sub(
                r'(?m)^(current_milestone:\s*)"[^"]*"',
                rf'\g<1>"v{clean_ver}"',
                cfg_raw,
            )
            cfg_path.write_text(cfg_raw, encoding="utf-8")
        print(f"[OK] {req_id} resuelto y version actualizada a {clean_ver} (archivos: {', '.join(synced) or 'config.yaml'}).")
    else:
        print(f"[OK] {req_id} resuelto y registrado en docs/backlog/changelog.md.")
    return 0
