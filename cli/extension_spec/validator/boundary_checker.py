import re
from pathlib import Path
from typing import List, Set, Tuple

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
