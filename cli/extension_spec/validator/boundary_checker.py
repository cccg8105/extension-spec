import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from .schema_validator import parse_yaml_frontmatter

SOURCE_EXTENSIONS: Set[str] = {".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte"}
IGNORED_DIRS: Set[str] = {
    "node_modules",
    ".wxt",
    ".output",
    ".plasmo",
    "dist",
    "build",
    ".git",
    ".spec",
    "tests",
    "__tests__",
}

UF_FORBIDDEN_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("chrome.storage", re.compile(r"\bchrome\.storage\b")),
    ("browser.storage", re.compile(r"\bbrowser\.storage\b")),
    ("indexedDB.open", re.compile(r"\bindexedDB\.open\b")),
    ("Regla [BR-XX]", re.compile(r"\[BR-\d+\]")),
)

UC_FORBIDDEN_PATTERNS: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("document.querySelector", re.compile(r"\bdocument\.querySelector")),
    ("attachShadow", re.compile(r"\battachShadow\b")),
    ("innerHTML", re.compile(r"\binnerHTML\b")),
    ("Shadow DOM", re.compile(r"\bShadow\s+DOM\b", re.IGNORECASE)),
)

CHROME_API_RE = re.compile(r"\b(?:chrome|browser)\.(?:storage|runtime|tabs|scripting|alarms|identity|sidePanel|action)\b")
DOM_API_RE = re.compile(r"\b(?:window|document)\.(?:getElementById|querySelector|createElement|body|location)|localStorage\b")
HEX_COLOR_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")
REMOTE_EVAL_RE = re.compile(r"\b(?:eval|new\s+Function)\s*\(")
XSS_SINK_RE = re.compile(
    r"\b(?:innerHTML|outerHTML|insertAdjacentHTML|document\.write|dangerouslySetInnerHTML)\b"
)
API_PERMISSION_MAP: Tuple[Tuple[str, re.Pattern[str]], ...] = (
    ("tabs", re.compile(r"\bchrome\.tabs\b")),
    ("scripting", re.compile(r"\bchrome\.scripting\b")),
    ("alarms", re.compile(r"\bchrome\.alarms\b")),
    ("identity", re.compile(r"\bchrome\.identity\b")),
    ("sidePanel", re.compile(r"\bchrome\.sidePanel\b")),
)
SEND_MESSAGE_TYPE_RE = re.compile(
    r"\bsendMessage\s*\(\s*\{(?:[^{}]|\{[^{}]*\})*?\btype\s*:\s*(['\"])([^'\"]+)\1",
    re.DOTALL,
)
MESSAGE_TYPE_CMP_RE = re.compile(
    r"\bmessage\??\.type\s*===?\s*(['\"])([^'\"]+)\1"
)


def check_functional_boundaries(project_root: Path) -> List[str]:
    """Verifica frontera estricta entre UF-*.md (UI/Shadow DOM) y UC-*.md (dominio/worker)."""
    errors: List[str] = []
    uf_dir = project_root / "docs" / "functional" / "user-flows"
    uc_dir = project_root / "docs" / "functional" / "use-cases"

    if uf_dir.is_dir():
        for uf_file in sorted(uf_dir.glob("UF-*.md")):
            raw = uf_file.read_text(encoding="utf-8", errors="ignore")
            fm, body, ok = parse_yaml_frontmatter(raw)
            rel = uf_file.relative_to(project_root).as_posix()
            if ok and fm.get("surface_target") == "injected-shadow-ui" and fm.get("shadow_dom_isolated") is not True:
                errors.append(f"{rel}: surface_target=injected-shadow-ui requiere shadow_dom_isolated: true")
            for label, pat in UF_FORBIDDEN_PATTERNS:
                if pat.search(body):
                    errors.append(f"{rel}: contaminacion de dominio en UF-* ('{label}')")

    if uc_dir.is_dir():
        for uc_file in sorted(uc_dir.glob("UC-*.md")):
            raw = uc_file.read_text(encoding="utf-8", errors="ignore")
            _, body, _ = parse_yaml_frontmatter(raw)
            rel = uc_file.relative_to(project_root).as_posix()
            for label, pat in UC_FORBIDDEN_PATTERNS:
                if pat.search(body):
                    errors.append(f"{rel}: contaminacion de UI/DOM en UC-* ('{label}')")

    return errors


def check_source_boundaries(
    project_root: Path, domain_dir: str = "src/domain"
) -> Tuple[List[str], List[str]]:
    """Verifica aislamiento de dominio puro y Service Worker en codigo fuente."""
    errors: List[str] = []
    warnings: List[str] = []

    domain_path = project_root / domain_dir
    if domain_path.is_dir():
        for file_path in sorted(domain_path.rglob("*")):
            if not file_path.is_file() or file_path.suffix.lower() not in SOURCE_EXTENSIONS:
                continue
            rel = file_path.relative_to(project_root).as_posix()
            content = file_path.read_text(encoding="utf-8", errors="ignore")
            if CHROME_API_RE.search(content):
                errors.append(f"{rel}: dominio puro no debe invocar APIs chrome.*/browser.*")
            if DOM_API_RE.search(content):
                errors.append(f"{rel}: dominio puro no debe acceder a window/document/localStorage")

    for src_file in sorted(project_root.rglob("*")):
        if not src_file.is_file() or src_file.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        rel_parts = set(src_file.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_DIRS:
            continue
        rel = src_file.relative_to(project_root).as_posix()
        content = src_file.read_text(encoding="utf-8", errors="ignore")
        if REMOTE_EVAL_RE.search(content):
            errors.append(f"{rel}: uso prohibido en MV3 de eval() o new Function()")
        if "background" in src_file.stem.lower() and DOM_API_RE.search(content):
            errors.append(f"{rel}: Service Worker (background) no tiene acceso a window/document/localStorage")

    return errors, warnings


def check_strict_tokens(project_root: Path) -> List[str]:
    """Detecta colores hexadecimales literales en superficies UI fuera de definiciones de tokens."""
    violations: List[str] = []
    for src_file in sorted(project_root.rglob("*")):
        if not src_file.is_file() or src_file.suffix.lower() not in {".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte", ".css"}:
            continue
        rel_parts = set(src_file.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_DIRS:
            continue
        if "token" in src_file.name.lower() or "theme" in src_file.name.lower():
            continue
        rel = src_file.relative_to(project_root).as_posix()
        content = src_file.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if "extension-spec: ignore-token" in line:
                continue
            if HEX_COLOR_RE.search(line):
                violations.append(f"{rel}:{idx}: color hexadecimal literal detectado (--strict-tokens)")
    return violations


def _locate_manifest(project_root: Path) -> Optional[Path]:
    for cand in (
        project_root / "manifest.json",
        project_root / "public" / "manifest.json",
        project_root / "src" / "manifest.json",
    ):
        if cand.is_file():
            return cand
    return None


def _extract_doc_permission_names(raw_list: object) -> Set[str]:
    names: Set[str] = set()
    if not isinstance(raw_list, list):
        return names
    for item in raw_list:
        if isinstance(item, str) and item.strip():
            names.add(item.strip())
        elif isinstance(item, dict):
            val = item.get("name") or item.get("permission") or item.get("id")
            if isinstance(val, str) and val.strip():
                names.add(val.strip())
            elif len(item) == 1:
                k, v = next(iter(item.items()))
                if isinstance(v, str) and v.startswith("//"):
                    names.add(f"{k}:{v}".strip())
    return names


def check_permissions_cross_reference(project_root: Path) -> List[str]:
    """Verifica correspondencia entre manifest.json, permissions-and-security.md y APIs en src/."""
    manifest_path = _locate_manifest(project_root)
    if manifest_path is None:
        return []

    errors: List[str] = []
    rel_manifest = manifest_path.relative_to(project_root).as_posix()
    try:
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception as exc:
        return [f"{rel_manifest}: no se pudo parsear manifest.json ({exc})"]

    if not isinstance(manifest_data, dict):
        return [f"{rel_manifest}: manifest.json debe ser un objeto JSON"]

    manifest_perms = [
        p.strip() for p in (manifest_data.get("permissions") or []) if isinstance(p, str) and p.strip()
    ]
    manifest_host_perms = [
        p.strip() for p in (manifest_data.get("host_permissions") or []) if isinstance(p, str) and p.strip()
    ]
    manifest_perms_set = set(manifest_perms)

    perm_doc = project_root / "docs" / "technical" / "permissions-and-security.md"
    if perm_doc.is_file():
        fm, _, ok = parse_yaml_frontmatter(perm_doc.read_text(encoding="utf-8", errors="ignore"))
        if ok:
            doc_perms = _extract_doc_permission_names(fm.get("permissions"))
            doc_host_perms = _extract_doc_permission_names(fm.get("host_permissions"))
            for perm in manifest_perms:
                if perm not in doc_perms:
                    errors.append(
                        f"{rel_manifest}: permiso '{perm}' declarado en manifest.json falta en docs/technical/permissions-and-security.md"
                    )
            for hperm in manifest_host_perms:
                if hperm not in doc_host_perms:
                    errors.append(
                        f"{rel_manifest}: host_permission '{hperm}' declarado en manifest.json falta en docs/technical/permissions-and-security.md"
                    )

    src_dir = project_root / "src"
    if src_dir.is_dir():
        for src_file in sorted(src_dir.rglob("*")):
            if not src_file.is_file() or src_file.suffix.lower() not in SOURCE_EXTENSIONS:
                continue
            rel_parts = set(src_file.relative_to(project_root).parts[:-1])
            if rel_parts & IGNORED_DIRS:
                continue
            rel = src_file.relative_to(project_root).as_posix()
            content = src_file.read_text(encoding="utf-8", errors="ignore")
            for perm_name, pat in API_PERMISSION_MAP:
                if pat.search(content) and perm_name not in manifest_perms_set:
                    errors.append(
                        f"{rel}: uso de chrome.{perm_name} sin permiso '{perm_name}' en {rel_manifest}"
                    )

    return errors


def check_xss_sinks(project_root: Path) -> List[str]:
    """Detecta sinks XSS potenciales en codigo fuente, respetando 'extension-spec: ignore-xss'."""
    violations: List[str] = []
    for src_file in sorted(project_root.rglob("*")):
        if not src_file.is_file() or src_file.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        rel_parts = set(src_file.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_DIRS:
            continue
        rel = src_file.relative_to(project_root).as_posix()
        content = src_file.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if "extension-spec: ignore-xss" in line:
                continue
            match = XSS_SINK_RE.search(line)
            if match:
                violations.append(f"{rel}:{idx}: sink XSS potencial '{match.group(0)}' detectado")
    return violations


def check_message_bus_contracts(project_root: Path) -> List[str]:
    """Verifica que los tipos de mensajes usados en src/ esten declarados en extension-architecture.md."""
    arch_doc = project_root / "docs" / "technical" / "extension-architecture.md"
    if not arch_doc.is_file():
        return []

    fm, _, ok = parse_yaml_frontmatter(arch_doc.read_text(encoding="utf-8", errors="ignore"))
    if not ok:
        return []

    message_bus = fm.get("message_bus")
    if not isinstance(message_bus, list) or not message_bus:
        return []

    declared_types: Set[str] = set()
    for item in message_bus:
        if isinstance(item, dict):
            mtype = item.get("message_type")
            if isinstance(mtype, str) and mtype.strip():
                declared_types.add(mtype.strip())
        elif isinstance(item, str) and item.strip():
            declared_types.add(item.strip())

    if not declared_types:
        return []

    src_dir = project_root / "src"
    if not src_dir.is_dir():
        return []

    errors: List[str] = []
    for src_file in sorted(src_dir.rglob("*")):
        if not src_file.is_file() or src_file.suffix.lower() not in SOURCE_EXTENSIONS:
            continue
        rel_parts = set(src_file.relative_to(project_root).parts[:-1])
        if rel_parts & IGNORED_DIRS:
            continue
        rel = src_file.relative_to(project_root).as_posix()
        content = src_file.read_text(encoding="utf-8", errors="ignore")

        seen_undeclared: Dict[str, None] = {}
        for match in SEND_MESSAGE_TYPE_RE.finditer(content):
            mtype = match.group(2)
            if mtype not in declared_types:
                seen_undeclared[mtype] = None
        for match in MESSAGE_TYPE_CMP_RE.finditer(content):
            mtype = match.group(2)
            if mtype not in declared_types:
                seen_undeclared[mtype] = None

        for mtype in seen_undeclared:
            errors.append(
                f"{rel}: tipo de mensaje '{mtype}' no declarado en docs/technical/extension-architecture.md (message_bus)"
            )

    return errors
