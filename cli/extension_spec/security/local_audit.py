import shutil
import subprocess
from pathlib import Path
from typing import Dict, List

from .secret_scanner import scan_secrets


def run_security_audit(project_root: Path) -> Dict[str, List[str]]:
    """Ejecuta escaneo local de secretos y auditoria opcional de dependencias JS."""
    errors = scan_secrets(project_root)
    warnings: List[str] = []
    info: List[str] = []

    if (project_root / "package-lock.json").is_file() and shutil.which("npm"):
        try:
            proc = subprocess.run(
                ["npm", "audit", "--audit-level=high"],
                cwd=str(project_root),
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            if proc.returncode != 0:
                warnings.append("[WARN] npm audit reporto vulnerabilidades high/critical.")
            else:
                info.append("[OK] npm audit sin vulnerabilidades high/critical.")
        except Exception as exc:
            warnings.append(f"[WARN] No se pudo ejecutar npm audit: {exc}")

    return {"errors": errors, "warnings": warnings, "info": info}
