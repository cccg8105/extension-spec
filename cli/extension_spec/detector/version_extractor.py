"""Extractor y sincronizador de versiones para package.json, manifest.json y .spec/config.yaml."""

import json
import re
from pathlib import Path
from typing import List, Optional, Tuple

SEMVER_SPLIT_RE = re.compile(r"^(\d+\.\d+\.\d+)(?:-(.+))?$")
PLIST_SHORT_VERSION_RE = re.compile(
    r"(<key>\s*CFBundleShortVersionString\s*</key>\s*<string>)([^<]*)(</string>)"
)
IGNORED_PLIST_DIRS = {".git", "node_modules", ".wxt", ".output", ".plasmo", "dist", "build"}


def to_mv3_manifest_version(semver: str) -> Tuple[str, Optional[str]]:
    """Convierte SemVer (ej. 1.2.0-alpha.1) a version MV3 numerica y version_name opcional."""
    clean = semver.strip().lstrip("vV")
    m = SEMVER_SPLIT_RE.match(clean)
    if not m:
        return clean, None
    numeric = m.group(1)
    prerelease = m.group(2)
    if prerelease:
        return numeric, clean
    return numeric, None


def extract_version_from_file(path: Path, fmt: str = "json", field: str = "version") -> Optional[str]:
    """Extrae version desde package.json, manifest.json o archivo regex."""
    if not path.is_file():
        return None
    raw = path.read_text(encoding="utf-8", errors="ignore")
    if fmt == "json":
        try:
            data = json.loads(raw)
        except Exception:
            return None
        if not isinstance(data, dict):
            return None
        vname = data.get("version_name")
        if isinstance(vname, str) and vname.strip():
            return vname.strip()
        val = data.get(field)
        return val.strip() if isinstance(val, str) and val.strip() else None

    m = re.search(rf'(?m){re.escape(field)}\s*[:=]\s*["\']([^"\']+)["\']', raw)
    return m.group(1).strip() if m else None


def update_version_in_file(
    path: Path, new_version: str, fmt: str = "json", field: str = "version", is_mv3_manifest: bool = False
) -> bool:
    """Actualiza la version en package.json o manifest.json preservando formato MV3."""
    if not path.is_file():
        return False
    clean = new_version.strip().lstrip("vV")
    raw = path.read_text(encoding="utf-8", errors="ignore")

    if fmt == "json":
        try:
            data = json.loads(raw)
        except Exception:
            return False
        if not isinstance(data, dict):
            return False
        if is_mv3_manifest:
            numeric, vname = to_mv3_manifest_version(clean)
            data[field] = numeric
            if vname:
                data["version_name"] = vname
            elif "version_name" in data:
                del data["version_name"]
        else:
            data[field] = clean
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return True

    updated, count = re.subn(
        rf'({re.escape(field)}\s*[:=]\s*["\'])([^"\']+)(["\'])',
        rf"\g<1>{clean}\g<3>",
        raw,
        count=1,
    )
    if count > 0 and updated != raw:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def update_info_plist_version(path: Path, new_version: str) -> bool:
    """Actualiza CFBundleShortVersionString en un archivo Info.plist XML de Safari."""
    if not path.is_file():
        return False
    clean = new_version.strip().lstrip("vV")
    numeric, _ = to_mv3_manifest_version(clean)
    raw = path.read_text(encoding="utf-8", errors="ignore")
    updated, count = PLIST_SHORT_VERSION_RE.subn(rf"\g<1>{numeric}\g<3>", raw, count=1)
    if count > 0 and updated != raw:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def sync_extension_manifest_versions(project_root: Path, new_version: str) -> List[str]:
    """Sincroniza package.json, manifest.json MV3 e Info.plist de Safari en el proyecto."""
    updated: List[str] = []
    pkg_path = project_root / "package.json"
    if pkg_path.is_file() and update_version_in_file(pkg_path, new_version, fmt="json", is_mv3_manifest=False):
        updated.append("package.json")

    for rel in ("manifest.json", "public/manifest.json", "src/manifest.json"):
        m_path = project_root / rel
        if m_path.is_file() and update_version_in_file(m_path, new_version, fmt="json", is_mv3_manifest=True):
            updated.append(rel)

    for plist_path in sorted(project_root.rglob("Info.plist")):
        if not plist_path.is_file():
            continue
        rel_parts = set(plist_path.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_PLIST_DIRS:
            continue
        if update_info_plist_version(plist_path, new_version):
            updated.append(plist_path.relative_to(project_root).as_posix())

    return updated
