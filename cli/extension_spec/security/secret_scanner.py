import re
import subprocess
from pathlib import Path
from typing import List, Pattern, Set, Tuple

MAX_FILE_SIZE_BYTES = 512 * 1024
IGNORE_MARKER = "extension-spec: ignore-secret"

EXCLUDED_DIRS: Set[str] = {
    ".git",
    "node_modules",
    ".wxt",
    ".output",
    ".plasmo",
    "dist",
    "build",
    "web-ext-artifacts",
    ".venv",
    "__pycache__",
    ".spec",
}

PLACEHOLDER_SUBSTRINGS: Tuple[str, ...] = (
    "changeme",
    "example",
    "placeholder",
    "your_",
    "xxxx",
    "test-only",
    "dummy",
)

SECRET_PATTERNS: Tuple[Tuple[str, Pattern[str]], ...] = (
    ("PEM private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("AWS Access Key", re.compile(r"(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("Secret API key", re.compile(r"\bsk-(?:live|test|proj-)?[A-Za-z0-9_-]{20,}\b")),
)

SUSPICIOUS_ASSIGNMENT_RE: Pattern[str] = re.compile(
    r"""(?i)\b(password|passwd|secret|api_key|apikey|access_token|private_key|client_secret)\b\s*[:=]\s*(["'])([^\r\n]{10,}?)\2"""
)


def _is_placeholder(value: str) -> bool:
    low = value.strip().lower()
    return any(tok in low for tok in PLACEHOLDER_SUBSTRINGS) or ("<" in value and ">" in value)


def _collect_staged_files(project_root: Path) -> List[Path]:
    """Obtiene los archivos staged existentes usando git diff --cached --name-only."""
    try:
        proc = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []

    if proc.returncode != 0:
        return []

    staged_paths: List[Path] = []
    for raw_line in proc.stdout.splitlines():
        rel_line = raw_line.strip()
        if not rel_line:
            continue
        candidate = project_root / rel_line
        if candidate.is_file():
            staged_paths.append(candidate)
    return sorted(staged_paths)


def scan_secrets(project_root: Path, staged_only: bool = False) -> List[str]:
    """Escanea secretos hardcodeados en el arbol del proyecto o solo en archivos staged."""
    findings: List[str] = []
    candidates = _collect_staged_files(project_root) if staged_only else sorted(project_root.rglob("*"))
    for path in candidates:
        if not path.is_file():
            continue
        try:
            rel_path = path.relative_to(project_root)
        except ValueError:
            continue
        rel = rel_path.as_posix()
        if any(part in EXCLUDED_DIRS for part in rel_path.parts[:-1]):
            continue
        if rel == "docs/backlog/changelog.md":
            continue
        try:
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        for line_no, line in enumerate(text.splitlines(), start=1):
            if IGNORE_MARKER in line:
                continue
            for label, pat in SECRET_PATTERNS:
                m = pat.search(line)
                if m and not _is_placeholder(m.group(0)):
                    findings.append(f"{rel}:{line_no}: posible secreto expuesto ({label})")
            m_assign = SUSPICIOUS_ASSIGNMENT_RE.search(line)
            if m_assign and not _is_placeholder(m_assign.group(3)):
                findings.append(f"{rel}:{line_no}: posible asignacion de credencial '{m_assign.group(1)}'")
    return findings
