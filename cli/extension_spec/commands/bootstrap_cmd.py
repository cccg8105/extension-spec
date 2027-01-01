import json
import re
from datetime import date
from pathlib import Path
from typing import List

from extension_spec.detector.ecosystem_detector import detect_manifest_path, detect_project_ecosystem


def run_bootstrap(project_root: Path) -> int:
    """Escanea un proyecto existente (Brownfield), genera .spec/bootstrap-report.md y audita MV3."""
    profile = detect_project_ecosystem(project_root)
    manifest_path = detect_manifest_path(project_root)

    permissions: List[str] = []
    host_permissions: List[str] = []
    findings: List[str] = []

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

    # Actualizar SYNC:TECH_STACK si existe
    tech_stack = project_root / "docs" / "technical" / "tech-stack.md"
    if tech_stack.is_file():
        raw = tech_stack.read_text(encoding="utf-8", errors="ignore")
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

    # Generar .spec/bootstrap-report.md
    report_path = project_root / ".spec" / "bootstrap-report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        f"# Reporte Bootstrap Brownfield — {project_root.name}",
        "",
        f"- **Fecha:** {date.today().isoformat()}",
        f"- **Estado detectado:** `{profile['project_state']}`",
        f"- **Ecosistema:** `{profile['ecosystem']}` / UI: `{profile['ui_toolkit']}`",
        f"- **Contextos MV3:** `{', '.join(profile['contexts'])}`",
        f"- **Permisos:** `{', '.join(permissions) or 'Ninguno'}`",
        f"- **Host permissions:** `{', '.join(host_permissions) or 'Ninguno'}`",
        "",
        "## Checklist de Adopcion en 4 Fases",
        "",
        "- [x] Fase 1: Inventario automatico de manifiesto, contextos y permisos.",
        "- [ ] Fase 2: Justificar permisos en `docs/technical/permissions-and-security.md`.",
        "- [ ] Fase 3: Documentar Bus de Mensajes en `docs/technical/extension-architecture.md`.",
        "- [ ] Fase 4: Documentar flujos criticos *As-Is* en `docs/functional/`.",
        "",
    ]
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
