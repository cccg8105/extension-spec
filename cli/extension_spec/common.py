import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from extension_spec import __version__

HARNESS_NAMES: Tuple[str, ...] = ("antigravity", "cursor", "claude", "windsurf", "grok")

UI_TOOLKITS: Tuple[str, ...] = ("react", "vue", "svelte", "solid", "preact", "vanilla")

SCHEME_LABELS: Dict[str, str] = {
    "semver": "SemVer 2.0.0",
    "calver": "CalVer (YYYY.MM.MICRO)",
    "sequential": "Sequential Versioning",
}

HARNESS_QUESTION_STRATEGIES: Dict[str, str] = {
    "antigravity": (
        "Pregunta de 2 a 4 decisiones por ronda en el chat colocando primero "
        "la opcion recomendada con trade-offs claros"
    ),
    "claude": (
        "Utiliza `AskUserQuestion` (2 a 4 decisiones por ronda, opcion "
        "`(Recommended)` primero y trade-offs concisos)"
    ),
    "cursor": (
        "Utiliza `AskQuestion` por tarjeta interactiva (2 a 4 decisiones por ronda, "
        "opcion `(Recommended)` primero)"
    ),
    "windsurf": (
        "Presenta de 2 a 4 decisiones con formato `A) (Recomendado) / B) / C)` "
        "y detente en pausa estructurada esperando respuesta"
    ),
    "grok": (
        "Formula de 2 a 4 decisiones ordenadas con opcion recomendada primero"
    ),
}


def slugify(text: str) -> str:
    """Convierte un titulo libre en un slug ASCII compacto para rutas y archivos."""
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.strip().lower()).strip("-")
    return slug[:40] if slug else "feature"


def render_placeholders(text: str, context: Dict[str, str]) -> str:
    """Sustituye placeholders {{KEY}} dentro de una plantilla sin requerir dependencias."""
    rendered = text
    for key, val in context.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", str(val))
    return rendered


def build_doc_context(
    project_name: str,
    profile: Dict[str, Any],
    current_version: str,
    milestone_version: str,
    versioning: str,
    today_iso: str,
    harness: str = "all",
    framework_version: Optional[str] = None,
    ui_toolkit: Optional[str] = None,
) -> Dict[str, str]:
    """Construye el diccionario completo de placeholders de extension-spec."""
    if harness == "antigravity":
        interview_trigger = "/grill-me"
    elif harness in ("claude", "cursor", "windsurf"):
        interview_trigger = "/ext-grill"
    else:
        interview_trigger = "/grill-me / /ext-grill"

    question_strategy = HARNESS_QUESTION_STRATEGIES.get(
        harness,
        "Formula de 2 a 4 decisiones ordenadas con opcion recomendada primero",
    )

    ecosystem_name = str(profile.get("ecosystem_name") or profile.get("ecosystem") or "wxt")
    manifest_file = str(
        profile.get("manifest_file")
        or profile.get("version_file")
        or profile.get("manifest")
        or "package.json"
    )
    resolved_ui = str(ui_toolkit or profile.get("ui_toolkit") or "react")

    return {
        "PROJECT_NAME": project_name,
        "ECOSYSTEM_NAME": ecosystem_name,
        "UI_TOOLKIT": resolved_ui,
        "LANGUAGE_NAME": str(profile.get("language", "TypeScript")),
        "UNIT_TEST_RUNNER": str(profile.get("unit_test_runner", "Vitest")),
        "E2E_TEST_RUNNER": str(profile.get("e2e_test_runner", "Playwright (--load-extension)")),
        "MANIFEST_FILE": manifest_file,
        "VERSION_FILE": str(profile.get("version_file", manifest_file)),
        "SRC_DIR": str(profile.get("src_dir", "src")),
        "DOMAIN_DIR": str(profile.get("domain_dir", "src/domain")),
        "SURFACES_DIR": str(profile.get("surfaces_dir", "src/entrypoints")),
        "TEST_PATTERN": str(profile.get("test_pattern", "tests/{slug}.test.ts")),
        "VERSIONING_SCHEME": versioning,
        "VERSIONING_SCHEME_LABEL": SCHEME_LABELS.get(versioning, versioning),
        "CURRENT_VERSION": current_version.lstrip("vV"),
        "MILESTONE_VERSION": milestone_version,
        "TODAY": today_iso,
        "RUNTIME_LABEL": str(profile.get("runtime_label", "WXT (Vite WebExtension MV3)")),
        "HARNESS_INTERVIEW_TRIGGER": interview_trigger,
        "HARNESS_QUESTION_STRATEGY": question_strategy,
        "FRAMEWORK_VERSION": str(framework_version or __version__),
    }


def _clean_yaml_scalar(raw: str) -> str:
    """Limpia comillas y comentarios YAML en linea fuera de comillas."""
    val = raw.strip()
    if not val:
        return ""
    if val[0] in ('"', "'"):
        quote = val[0]
        end_idx = 1
        while end_idx < len(val):
            if val[end_idx] == quote and val[end_idx - 1] != "\\":
                return val[1:end_idx]
            end_idx += 1
        return val[1:].strip()
    return re.split(r"\s+#", val, maxsplit=1)[0].strip()


def read_config_settings(project_root: Path) -> Dict[str, Any]:
    """Lee campos clave desde .spec/config.yaml de extension-spec usando defaults seguros."""
    default_paths: Dict[str, str] = {
        "user_flows_docs": "docs/functional/user-flows",
        "use_cases_docs": "docs/functional/use-cases",
        "design_docs": "docs/design",
        "technical_docs": "docs/technical",
        "backlog": "docs/backlog",
        "templates": ".spec/templates",
    }
    settings: Dict[str, Any] = {
        "framework": "extension-spec",
        "version": __version__,
        "project_name": project_root.name or "web-extension",
        "ecosystem": "wxt",
        "ui_toolkit": "react",
        "browsers": ["chromium"],
        "language": "TypeScript",
        "unit_test_runner": "Vitest",
        "e2e_test_runner": "Playwright (--load-extension)",
        "manifest_file": "wxt.config.ts",
        "src_ext": ".ts",
        "src_dir": "src",
        "domain_dir": "src/domain",
        "surfaces_dir": "src/entrypoints",
        "test_pattern": "tests/{slug}.test.ts",
        "versioning_scheme": "semver",
        "current_version": "0.1.0",
        "current_milestone": "v0.2.0",
        "manifest_path": "package.json",
        "manifest_format": "json",
        "manifest_field": "version",
        "version_file": {
            "path": "package.json",
            "format": "json",
            "field": "version",
        },
        "contexts": ["background", "popup"],
        "harnesses": ["antigravity"],
        "backlog_mode": "single-file",
        "hooks": {
            "pre_tool_use_mode": "deny",
            "stop_check_enabled": True,
        },
        "paths": dict(default_paths),
    }

    cfg = project_root / ".spec" / "config.yaml"
    if not cfg.exists():
        return settings

    raw = cfg.read_text(encoding="utf-8", errors="ignore")
    current_section: Optional[str] = None
    current_subsection: Optional[str] = None
    parsed_lists: Dict[str, List[str]] = {}
    parsed_dicts: Dict[str, Dict[str, Any]] = {}

    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            current_subsection = None
            kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", stripped)
            if not kv:
                current_section = None
                continue
            key = kv.group(1)
            raw_val = kv.group(2).strip()
            if raw_val == "":
                current_section = key
                continue
            current_section = None
            val = _clean_yaml_scalar(raw_val)
            if val and "{{" not in val:
                if key in (
                    "framework",
                    "version",
                    "project_name",
                    "versioning_scheme",
                    "current_version",
                    "current_milestone",
                ):
                    settings[key] = val
                elif key == "ecosystem":
                    settings["ecosystem"] = val
            continue

        if current_section:
            if stripped.startswith("- "):
                item = _clean_yaml_scalar(stripped[2:])
                if item and "{{" not in item:
                    target_key = f"{current_section}.{current_subsection}" if current_subsection else current_section
                    parsed_lists.setdefault(target_key, []).append(item)
                continue
            sub_kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", stripped)
            if sub_kv:
                sub_key = sub_kv.group(1)
                raw_sub = sub_kv.group(2).strip()
                if raw_sub == "":
                    current_subsection = sub_key
                    continue
                current_subsection = None
                sub_val = _clean_yaml_scalar(raw_sub)
                if sub_val and "{{" not in sub_val:
                    parsed_dicts.setdefault(current_section, {})[sub_key] = sub_val

    eco = parsed_dicts.get("ecosystem", {})
    for k in (
        "ui_toolkit",
        "language",
        "unit_test_runner",
        "e2e_test_runner",
        "manifest_file",
        "src_dir",
        "domain_dir",
        "surfaces_dir",
        "test_pattern",
    ):
        if k in eco:
            settings[k] = eco[k]
    if "name" in eco:
        settings["ecosystem"] = eco["name"]
    if parsed_lists.get("ecosystem.browsers"):
        settings["browsers"] = parsed_lists["ecosystem.browsers"]

    vf = parsed_dicts.get("version_file", {})
    if "path" in vf:
        settings["manifest_path"] = vf["path"]
        settings["version_file"]["path"] = vf["path"]
    if "format" in vf:
        settings["manifest_format"] = vf["format"]
        settings["version_file"]["format"] = vf["format"]
    if "field" in vf:
        settings["manifest_field"] = vf["field"]
        settings["version_file"]["field"] = vf["field"]

    if parsed_lists.get("contexts"):
        settings["contexts"] = parsed_lists["contexts"]
    if parsed_lists.get("harnesses"):
        settings["harnesses"] = parsed_lists["harnesses"]

    paths_sec = parsed_dicts.get("paths", {})
    for pk, pv in paths_sec.items():
        settings["paths"][pk] = pv

    backlog_sec = parsed_dicts.get("backlog", {})
    if "mode" in backlog_sec and backlog_sec["mode"] in ("single-file", "multi-file"):
        settings["backlog_mode"] = backlog_sec["mode"]

    hooks_sec = parsed_dicts.get("hooks", {})
    if "pre_tool_use_mode" in hooks_sec:
        hook_mode_val = hooks_sec["pre_tool_use_mode"].strip().lower()
        if hook_mode_val in ("deny", "ask", "off"):
            settings["hooks"]["pre_tool_use_mode"] = hook_mode_val
    if "stop_check_enabled" in hooks_sec:
        stop_val = hooks_sec["stop_check_enabled"].strip().lower()
        if stop_val in ("false", "off", "no", "0"):
            settings["hooks"]["stop_check_enabled"] = False
        elif stop_val in ("true", "on", "yes", "1"):
            settings["hooks"]["stop_check_enabled"] = True

    return settings
