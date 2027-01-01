import re
from datetime import date
from pathlib import Path
from typing import Optional

from extension_spec.commands.sync_index_cmd import collect_backlog_items, run_sync
from extension_spec.common import read_config_settings
from extension_spec.detector.version_extractor import sync_extension_manifest_versions

_SEMVER_RE = re.compile(r"^v?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def _update_pending_milestones(pending_path: Path, bump_ver: Optional[str]) -> None:
    """Limpia secciones Milestone vacias y actualiza el header ## Milestone v... cuando hay --bump."""
    if not pending_path.is_file():
        return
    raw = pending_path.read_text(encoding="utf-8", errors="ignore")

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

    matches = list(re.finditer(r"(?m)^##\s+Milestone\s+[^\r\n]+$", raw_work))
    if not matches:
        return

    preamble = raw_work[: matches[0].start()].rstrip()
    sections = []
    for idx, m in enumerate(matches):
        hdr = m.group(0).strip()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw_work)
        body = raw_work[m.end() : end].strip()
        sections.append((hdr, body))

    non_empty = [
        (hdr, body)
        for hdr, body in sections
        if re.search(r"^###\s+REQ-EXT-", body, re.MULTILINE)
    ]

    if bump_ver:
        target_hdr = f"## Milestone v{bump_ver}"
        if not non_empty:
            non_empty = [(target_hdr, "_Sin requerimientos pendientes aún._")]
        elif not any(hdr == target_hdr for hdr, _ in non_empty):
            _, first_body = non_empty[0]
            updated_body = re.sub(
                r"(?m)^(-\s*\*\*Versi[oó]n Objetivo:\*\*\s*)v?\S+",
                rf"\g<1>v{bump_ver}",
                first_body,
            )
            non_empty[0] = (target_hdr, updated_body)
    elif not non_empty:
        non_empty = [(sections[0][0], "_Sin requerimientos pendientes aún._")]

    rebuilt_parts = [preamble] if preamble else []
    for hdr, body in non_empty:
        rebuilt_parts.append(f"{hdr}\n\n{body}")
    rebuilt = "\n\n".join(rebuilt_parts).rstrip() + "\n"
    if sync_block is not None:
        rebuilt = rebuilt.replace(sync_placeholder, sync_block, 1)
    pending_path.write_text(rebuilt, encoding="utf-8")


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

    tv_match = re.search(r"\*\*Versi[oó]n Objetivo:\*\*\s*(\S+)", req_block)
    raw_target_ver = tv_match.group(1).strip() if tv_match else ""
    target_ver_clean = raw_target_ver.lstrip("vV")
    target_version = f"v{target_ver_clean}" if target_ver_clean else ""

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
    clean_ver: Optional[str] = None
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
        _update_pending_milestones(pending_path, clean_ver)
        run_sync(project_root)
        print(f"[OK] {req_id} resuelto y version actualizada a {clean_ver} (archivos: {', '.join(synced) or 'config.yaml'}).")
    else:
        _update_pending_milestones(pending_path, None)
        run_sync(project_root)
        print(f"[OK] {req_id} resuelto y registrado en docs/backlog/changelog.md.")

    release_ver = f"v{clean_ver}" if clean_ver else target_version
    remaining_items = collect_backlog_items(project_root)
    remaining_in_milestone = 0
    if target_ver_clean and _SEMVER_RE.match(target_version):
        remaining_in_milestone = sum(
            1
            for item in remaining_items
            if (item.get("version") or "").strip().lstrip("vV") == target_ver_clean
        )

    if (clean_ver is not None or remaining_in_milestone == 0) and release_ver and _SEMVER_RE.match(release_ver):
        print(f"[RELEASE-HINT] Hito {release_ver} listo para corte de release.")
        print("Si ya integraste los cambios en 'main' y deseas publicar:")
        print(f'  1. git tag -a {release_ver} -m "Release {release_ver}"')
        print("  2. git push origin main --follow-tags")
        print(f"  3. gh release create {release_ver} --generate-notes")
    elif remaining_in_milestone > 0 and clean_ver is None:
        print(
            f"[INFO] Quedan {remaining_in_milestone} requerimiento(s) activo(s) en {target_version} antes del corte de release."
        )
    return 0
