"""Detector de ecosistemas WebExtension MV3, toolkits UI y estado de proyecto."""

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

ECOSYSTEM_PROFILES: List[Dict[str, str]] = [
    {
        "ecosystem": "wxt",
        "runtime_label": "WXT (Vite WebExtension MV3)",
        "ui_toolkit": "react",
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "wxt.config.ts",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/entrypoints",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "vite-crxjs",
        "runtime_label": "Vite + @crxjs/vite-plugin (MV3)",
        "ui_toolkit": "react",
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "manifest.json",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/surfaces",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "plasmo",
        "runtime_label": "Plasmo Framework (MV3)",
        "ui_toolkit": "react",
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "package.json",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".tsx",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "extension-js",
        "runtime_label": "Extension.js (Zero-Config MV3)",
        "ui_toolkit": "react",
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "manifest.json",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "webpack-webext",
        "runtime_label": "Webpack 5 WebExtension (MV3)",
        "ui_toolkit": "react",
        "language": "TypeScript",
        "unit_test_runner": "Jest / Vitest",
        "e2e_test_runner": "Playwright / Puppeteer",
        "manifest": "manifest.json",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/surfaces",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "esbuild-webext",
        "runtime_label": "esbuild WebExtension (MV3)",
        "ui_toolkit": "vanilla",
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "manifest.json",
        "version_file": "package.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/surfaces",
        "test_pattern": "tests/{slug}.test.ts",
    },
    {
        "ecosystem": "vanilla-mv3",
        "runtime_label": "Vanilla TypeScript/JS (MV3)",
        "ui_toolkit": "vanilla",
        "language": "TypeScript / JavaScript",
        "unit_test_runner": "Vitest / node:test",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest": "manifest.json",
        "version_file": "manifest.json",
        "format": "json",
        "field": "version",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/surfaces",
        "test_pattern": "tests/{slug}.test.ts",
    },
]

SOURCE_CODE_EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte", ".css"}
IGNORED_SCAN_DIRS = {
    ".git",
    ".spec",
    ".agents",
    ".claude",
    ".cursor",
    ".grok",
    "node_modules",
    ".wxt",
    ".output",
    ".plasmo",
    "dist",
    "build",
    "web-ext-artifacts",
}


def get_profile_by_name(name: str) -> Dict[str, str]:
    """Retorna un perfil WebExtension por nombre o wxt por defecto."""
    target = (name or "").strip().lower()
    for profile in ECOSYSTEM_PROFILES:
        if profile["ecosystem"] == target:
            return dict(profile)
    return dict(ECOSYSTEM_PROFILES[0])


def _read_package_json(project_root: Path) -> Dict[str, Any]:
    pkg_path = project_root / "package.json"
    if not pkg_path.is_file():
        return {}
    try:
        data = json.loads(pkg_path.read_text(encoding="utf-8", errors="ignore"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _detect_ui_toolkit(pkg: Dict[str, Any], project_root: Path) -> str:
    deps: Dict[str, Any] = {}
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        sec = pkg.get(key)
        if isinstance(sec, dict):
            deps.update(sec)

    if "react" in deps or "react-dom" in deps:
        return "react"
    if "vue" in deps:
        return "vue"
    if "svelte" in deps:
        return "svelte"
    if "solid-js" in deps:
        return "solid"
    if "preact" in deps:
        return "preact"

    for ext in ("*.vue", "*.svelte"):
        if list(project_root.glob(f"src/**/{ext}")):
            return "vue" if "vue" in ext else "svelte"
    return "vanilla"


def detect_manifest_path(project_root: Path) -> Optional[Path]:
    """Localiza manifest.json en raiz, public/ o src/."""
    for rel in ("manifest.json", "public/manifest.json", "src/manifest.json"):
        cand = project_root / rel
        if cand.is_file():
            return cand
    return None


def detect_project_state(project_root: Path) -> str:
    """Clasifica el repositorio como empty, scaffold o brownfield."""
    source_files: List[Path] = []
    for path in project_root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_SCAN_DIRS:
            continue
        if path.suffix.lower() in SOURCE_CODE_EXTENSIONS:
            source_files.append(path)

    has_manifest = detect_manifest_path(project_root) is not None or (
        project_root / "package.json"
    ).is_file()
    if not has_manifest and len(source_files) == 0:
        return "empty"
    if len(source_files) >= 6:
        return "brownfield"
    return "scaffold"


def detect_contexts(project_root: Path) -> List[str]:
    """Detecta contextos MV3 activos a partir de manifest.json o entrypoints."""
    contexts: List[str] = []
    manifest_path = detect_manifest_path(project_root)
    if manifest_path:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(manifest, dict):
                if manifest.get("background"):
                    contexts.append("background")
                if manifest.get("content_scripts"):
                    contexts.append("content")
                if manifest.get("action"):
                    contexts.append("popup")
                if manifest.get("side_panel"):
                    contexts.append("sidepanel")
                if manifest.get("options_ui") or manifest.get("options_page"):
                    contexts.append("options")
                if manifest.get("devtools_page"):
                    contexts.append("devtools")
        except Exception:
            pass

    for ctx_name, patterns in (
        ("background", ("background",)),
        ("content", ("content",)),
        ("popup", ("popup",)),
        ("sidepanel", ("sidepanel", "side_panel")),
        ("options", ("options",)),
        ("offscreen", ("offscreen",)),
    ):
        if ctx_name in contexts:
            continue
        for pat in patterns:
            if list(project_root.glob(f"src/**/*{pat}*")) or list(project_root.glob(f"entrypoints/**/*{pat}*")):
                contexts.append(ctx_name)
                break

    return contexts or ["background", "popup"]


def _has_non_ignored_path(project_root: Path, pattern: str, require_file: bool = False) -> bool:
    for path in project_root.rglob(pattern):
        if require_file and not path.is_file():
            continue
        rel_parts = set(path.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_SCAN_DIRS:
            continue
        return True
    return False


def detect_browsers(project_root: Path, pkg: Dict[str, Any]) -> List[str]:
    """Detecta navegadores objetivo (chromium, firefox, safari) del proyecto."""
    pkg = pkg or {}
    deps: Dict[str, Any] = {}
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        sec = pkg.get(key)
        if isinstance(sec, dict):
            deps.update(sec)

    scripts = pkg.get("scripts")
    script_values = [str(v) for v in scripts.values()] if isinstance(scripts, dict) else []

    manifest: Dict[str, Any] = {}
    manifest_path = detect_manifest_path(project_root)
    if manifest_path:
        try:
            parsed = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(parsed, dict):
                manifest = parsed
        except Exception:
            manifest = {}

    browsers: List[str] = []

    has_chromium_framework = any(
        k in deps for k in ("wxt", "plasmo", "@crxjs/vite-plugin", "extension")
    ) or (project_root / "wxt.config.ts").is_file() or (project_root / "wxt.config.js").is_file()
    if manifest_path is not None or has_chromium_framework:
        browsers.append("chromium")

    bss = manifest.get("browser_specific_settings")
    has_gecko = isinstance(bss, dict) and isinstance(bss.get("gecko"), dict)
    if has_gecko or "web-ext" in deps or any("web-ext" in val for val in script_values):
        browsers.append("firefox")

    has_safari_bss = isinstance(bss, dict) and isinstance(bss.get("safari"), dict)
    has_xcode = _has_non_ignored_path(project_root, "*.xcodeproj", require_file=False)
    has_plist = _has_non_ignored_path(project_root, "Info.plist", require_file=True)
    has_safari_script = any("safari-web-extension-converter" in val for val in script_values)
    if has_safari_bss or has_xcode or has_plist or has_safari_script:
        browsers.append("safari")

    return browsers or ["chromium"]


def detect_project_ecosystem(
    project_root: Path,
    override_ecosystem: Optional[str] = None,
    override_ui_toolkit: Optional[str] = None,
) -> Dict[str, Any]:
    """Detecta framework WebExtension, toolkit UI, contextos y archivo de version."""
    pkg = _read_package_json(project_root)
    deps: Dict[str, Any] = {}
    for key in ("dependencies", "devDependencies"):
        sec = pkg.get(key)
        if isinstance(sec, dict):
            deps.update(sec)

    detected_eco = "wxt"
    if override_ecosystem:
        detected_eco = override_ecosystem.strip().lower()
    elif (project_root / "wxt.config.ts").is_file() or (project_root / "wxt.config.js").is_file() or "wxt" in deps:
        detected_eco = "wxt"
    elif "plasmo" in deps or (project_root / ".plasmo").exists():
        detected_eco = "plasmo"
    elif "@crxjs/vite-plugin" in deps or (
        (project_root / "vite.config.ts").is_file()
        and re.search(r"crx", (project_root / "vite.config.ts").read_text(encoding="utf-8", errors="ignore"))
    ):
        detected_eco = "vite-crxjs"
    elif "extension" in deps:
        detected_eco = "extension-js"
    elif "webpack" in deps and detect_manifest_path(project_root):
        detected_eco = "webpack-webext"
    elif "esbuild" in deps and detect_manifest_path(project_root):
        detected_eco = "esbuild-webext"
    elif detect_manifest_path(project_root):
        detected_eco = "vanilla-mv3"

    profile = get_profile_by_name(detected_eco)
    ui_toolkit = (override_ui_toolkit or _detect_ui_toolkit(pkg, project_root)).strip().lower()
    profile["ui_toolkit"] = ui_toolkit

    if not (project_root / "package.json").is_file() and detect_manifest_path(project_root):
        profile["version_file"] = str(detect_manifest_path(project_root).relative_to(project_root).as_posix())
    elif (project_root / "package.json").is_file():
        profile["version_file"] = "package.json"

    profile["ecosystem_name"] = profile["ecosystem"]
    profile["manifest_file"] = profile["manifest"]
    profile["project_state"] = detect_project_state(project_root)
    profile["contexts"] = detect_contexts(project_root)
    profile["browsers"] = detect_browsers(project_root, pkg)
    return profile
