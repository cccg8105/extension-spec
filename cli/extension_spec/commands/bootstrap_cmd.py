import json
import re
from datetime import date
from pathlib import Path
from typing import List, Optional, Tuple

from extension_spec.detector.ecosystem_detector import detect_manifest_path, detect_project_ecosystem

_IGNORED_SCAN_DIRS = {"node_modules", "dist", ".git", ".output", ".wxt"}
_CODE_EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".mts"}
_MV3_LISTENER_PATTERNS: Tuple[Tuple[str, re.Pattern], ...] = (
    ("onMessage", re.compile(r"\bonMessage\b")),
    ("onInstalled", re.compile(r"\bonInstalled\b")),
    ("alarms", re.compile(r"\balarms\b")),
)


def _scan_mv3_listeners(project_root: Path) -> List[Tuple[str, List[str]]]:
    """Escanea src/ y entrypoints/ buscando listeners MV3 (onMessage, onInstalled, alarms)."""
    results: List[Tuple[str, List[str]]] = []
    seen: set = set()
    for base_name in ("src", "entrypoints"):
        base_dir = project_root / base_name
        if not base_dir.is_dir():
            continue
        for file_path in sorted(base_dir.rglob("*")):
            if not file_path.is_file() or file_path.suffix.lower() not in _CODE_EXTENSIONS:
                continue
            rel_parts = set(file_path.relative_to(project_root).parts[:-1])
            if rel_parts & _IGNORED_SCAN_DIRS:
                continue
            rel_posix = file_path.relative_to(project_root).as_posix()
            if rel_posix in seen:
                continue
            seen.add(rel_posix)
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            matched = [label for label, pat in _MV3_LISTENER_PATTERNS if pat.search(text)]
            if matched:
                results.append((rel_posix, matched))
    return results


def run_bootstrap(
    project_root: Path,
    mode: str = "auto",
    reset: bool = False,
) -> int:
    """Escanea un proyecto existente (Brownfield), genera .spec/bootstrap-report.md y audita MV3."""
    profile = detect_project_ecosystem(project_root)
    manifest_path = detect_manifest_path(project_root)

    norm_mode = (mode or "auto").strip().lower()
    if norm_mode in ("full", "progressive"):
        resolved_mode = norm_mode
    else:
        resolved_mode = "progressive" if profile.get("project_state") == "brownfield" else "full"

    permissions: List[str] = []
    host_permissions: List[str] = []
    findings: List[str] = []
    doc_drift_msg: Optional[str] = None

    if manifest_path:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(manifest, dict):
                if manifest.get("manifest_version") != 3:
                    findings.append("Manifiesto no es Manifest V3 (requiere migracion a MV3).")
                permissions = [str(p) for p in (manifest.get("permissions") or [])]
                host_permissions = [str(h) for h in (manifest.get("host_permissions") or [])]
                if any(h in ("<all_urls>", "*://*/*") for h in host_permissions):
                    findings.append("host_permissions amplios (<all_urls> o *://*/*); acotar o documentar.")
        except Exception as exc:
            findings.append(f"Error parseando manifest.json: {exc}")

    # Detectar doc drift y actualizar SYNC:TECH_STACK si existe
    tech_stack = project_root / "docs" / "technical" / "tech-stack.md"
    if tech_stack.is_file():
        raw = tech_stack.read_text(encoding="utf-8", errors="ignore")
        m_eco = re.search(r"\*\*Framework WebExtension:\*\*\s*`([^`]+)`", raw)
        if m_eco:
            doc_eco = m_eco.group(1).strip()
            if doc_eco and "{{" not in doc_eco and doc_eco != profile["ecosystem"]:
                doc_drift_msg = (
                    f"Doc drift en docs/technical/tech-stack.md: "
                    f"documentado '{doc_eco}' vs detectado '{profile['ecosystem']}'."
                )
                findings.append(doc_drift_msg)
        sync_block = (
            "<!-- SYNC:TECH_STACK:START -->\n"
            f"- **Framework WebExtension:** `{profile['ecosystem']}` (`{profile['runtime_label']}`)\n"
            f"- **UI Toolkit:** `{profile['ui_toolkit']}`\n"
            f"- **Lenguaje:** `{profile['language']}`\n"
            f"- **Contextos detectados:** `{', '.join(profile['contexts'])}`\n"
            "<!-- SYNC:TECH_STACK:END -->"
        )
        updated = re.sub(
            r"<!-- SYNC:TECH_STACK:START -->.*?<!-- SYNC:TECH_STACK:END -->",
            sync_block,
            raw,
            flags=re.DOTALL,
        )
        if updated != raw:
            tech_stack.write_text(updated, encoding="utf-8")

    entrypoints_as_is = _scan_mv3_listeners(project_root)

    # Generar .spec/bootstrap-report.md
    report_path = project_root / ".spec" / "bootstrap-report.md"
    if reset and report_path.is_file():
        report_path.unlink()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        f"# Reporte Bootstrap Brownfield — {project_root.name}",
        "",
        f"- **Fecha:** {date.today().isoformat()}",
        f"- **Modo bootstrap:** `{resolved_mode}` (reset=`{str(reset).lower()}`)",
        f"- **Estado detectado:** `{profile['project_state']}`",
        f"- **Ecosistema:** `{profile['ecosystem']}` / UI: `{profile['ui_toolkit']}`",
        f"- **Contextos MV3:** `{', '.join(profile['contexts'])}`",
        f"- **Permisos:** `{', '.join(permissions) or 'Ninguno'}`",
        f"- **Host permissions:** `{', '.join(host_permissions) or 'Ninguno'}`",
        "",
        "## Entrypoints y Listeners MV3 (*As-Is*)",
        "",
    ]
    if entrypoints_as_is:
        for rel_path, listeners in entrypoints_as_is:
            report_lines.append(f"- `{rel_path}`: `{'`, `'.join(listeners)}`")
    else:
        report_lines.append("- _Ningun listener MV3 (`onMessage`, `onInstalled`, `alarms`) detectado en `src/` o `entrypoints/`._")

    report_lines.extend(
        [
            "",
            "## Checklist de Adopcion en 4 Fases",
            "",
            "- [x] Fase 1: Inventario automatico de manifiesto, contextos y permisos.",
            "- [ ] Fase 2: Justificar permisos en `docs/technical/permissions-and-security.md`.",
            "- [ ] Fase 3: Documentar Bus de Mensajes en `docs/technical/extension-architecture.md`.",
            "- [ ] Fase 4: Documentar flujos criticos *As-Is* en `docs/functional/`.",
            "",
        ]
    )
    if doc_drift_msg:
        report_lines.extend(["## Doc Drift Detectado", "", f"- {doc_drift_msg}", ""])
    if findings:
        report_lines.append("## Hallazgos Iniciales")
        report_lines.append("")
        for item in findings:
            report_lines.append(f"- {item}")

    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    # Registrar en audit-proposals.md si hay hallazgos
    audit_path = project_root / "docs" / "backlog" / "audit-proposals.md"
    if findings and audit_path.is_file():
        audit_raw = audit_path.read_text(encoding="utf-8", errors="ignore")
        if "| _Ninguno_ |" in audit_raw:
            rows = []
            for idx, item in enumerate(findings, start=1):
                rows.append(f"| AUDIT-EXT-{idx:03d} | Alta | manifest.json | {item} | Acotar y justificar | Pendiente |")
            audit_raw = audit_raw.replace("| _Ninguno_ | - | - | - | - | - |", "\n".join(rows))
            audit_path.write_text(audit_raw, encoding="utf-8")

    print(
        f"[OK] Bootstrap completado: .spec/bootstrap-report.md generado "
        f"(contextos={','.join(profile['contexts'])}, hallazgos={len(findings)})."
    )
    return 0
