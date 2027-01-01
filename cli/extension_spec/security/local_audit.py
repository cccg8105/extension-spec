import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .secret_scanner import scan_secrets

_LOCKFILE_AUDITS: Tuple[Tuple[str, str, List[str]], ...] = (
    ("npm", "package-lock.json", ["npm", "audit", "--audit-level=high"]),
    ("pnpm", "pnpm-lock.yaml", ["pnpm", "audit", "--audit-level=high"]),
    ("yarn", "yarn.lock", ["yarn", "audit", "--level", "high"]),
)

_GITHUB_REMOTE_RE = re.compile(
    r"github\.com[:/](?P<owner>[^/\s]+)/(?P<repo>[^/\s]+?)(?:\.git)?/?$"
)


def _parse_github_owner_repo(remote_url: str) -> Optional[Tuple[str, str]]:
    match = _GITHUB_REMOTE_RE.search(remote_url.strip())
    if not match:
        return None
    return match.group("owner"), match.group("repo")


def _check_dependabot_alerts(
    project_root: Path, warnings: List[str], info: List[str]
) -> None:
    """Consulta alertas abiertas de Dependabot via gh CLI si el remoto es de GitHub."""
    try:
        remote_proc = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return

    if remote_proc.returncode != 0 or not remote_proc.stdout.strip():
        return

    parsed = _parse_github_owner_repo(remote_proc.stdout)
    if not parsed:
        return
    owner, repo = parsed

    if not shutil.which("gh"):
        warnings.append(
            "[WARN] gh CLI no encontrado; no se pudieron consultar alertas de Dependabot."
        )
        return

    try:
        gh_proc = subprocess.run(
            ["gh", "api", f"repos/{owner}/{repo}/dependabot/alerts?state=open"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except Exception as exc:
        warnings.append(f"[WARN] No se pudo ejecutar gh api para Dependabot: {exc}")
        return

    if gh_proc.returncode != 0:
        warnings.append(
            "[WARN] No se pudieron consultar alertas de Dependabot via gh (no autenticado o sin acceso)."
        )
        return

    try:
        alerts = json.loads(gh_proc.stdout or "[]")
    except json.JSONDecodeError as exc:
        warnings.append(f"[WARN] Respuesta invalida de gh api para Dependabot: {exc}")
        return

    if not isinstance(alerts, list):
        warnings.append("[WARN] Formato inesperado de alertas de Dependabot.")
        return

    high_critical = 0
    for alert in alerts:
        if not isinstance(alert, dict):
            continue
        advisory = alert.get("security_advisory") or {}
        vuln = alert.get("security_vulnerability") or {}
        severity = str(advisory.get("severity") or vuln.get("severity") or "").lower()
        if severity in {"high", "critical"}:
            high_critical += 1

    if high_critical > 0:
        warnings.append(
            f"[WARN] Dependabot reporta {high_critical} alerta(s) abierta(s) high/critical en {owner}/{repo}."
        )
    else:
        info.append(
            f"[OK] Dependabot sin alertas abiertas high/critical en {owner}/{repo}."
        )


def run_security_audit(
    project_root: Path, staged_only: bool = False
) -> Dict[str, List[str]]:
    """Ejecuta escaneo local de secretos, auditoria JS y verificacion opcional de Dependabot."""
    errors = scan_secrets(project_root, staged_only=staged_only)
    warnings: List[str] = []
    info: List[str] = []

    for tool, lockfile, cmd in _LOCKFILE_AUDITS:
        if (project_root / lockfile).is_file() and shutil.which(tool):
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(project_root),
                    capture_output=True,
                    text=True,
                    timeout=20,
                    check=False,
                )
                if proc.returncode != 0:
                    warnings.append(
                        f"[WARN] {tool} audit reporto vulnerabilidades high/critical."
                    )
                else:
                    info.append(
                        f"[OK] {tool} audit sin vulnerabilidades high/critical."
                    )
            except Exception as exc:
                warnings.append(f"[WARN] No se pudo ejecutar {tool} audit: {exc}")

    _check_dependabot_alerts(project_root, warnings, info)

    return {"errors": errors, "warnings": warnings, "info": info}
