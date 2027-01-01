import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from extension_spec.common import read_config_settings
from extension_spec.commands.sync_index_cmd import collect_backlog_items
from extension_spec.security.local_audit import run_security_audit
from extension_spec.validator.boundary_checker import (
    check_functional_boundaries,
    check_message_bus_contracts,
    check_permissions_cross_reference,
    check_source_boundaries,
    check_strict_tokens,
    check_xss_sinks,
)
from extension_spec.validator.schema_validator import (
    check_revision_history_rolling_window,
    extract_requirement_data,
    load_json_schema,
    parse_yaml_frontmatter,
    validate_against_schema,
    validate_bundle_budgets,
    validate_manifest_mv3,
    validate_markdown_links,
    validate_mermaid_blocks,
    validate_requirements_against_schema,
)

NON_SOURCE_PREFIXES: Tuple[str, ...] = (
    "docs/",
    ".spec/",
    ".agents/",
    ".claude/",
    ".cursor/",
    ".grok/",
    ".windsurf/",
    ".githooks/",
    ".github/",
    "tests/",
    "__tests__/",
)

EXTENSION_SOURCE_EXTENSIONS: Set[str] = {".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte", ".css", ".html"}
SEMVER_TARGET_RE = re.compile(r"^v?\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?$")


def _is_source_code_path(rel_posix: str) -> bool:
    norm = rel_posix.replace("\\", "/").lstrip("./")
    for prefix in NON_SOURCE_PREFIXES:
        if norm.startswith(prefix):
            return False
    suffix = Path(norm).suffix.lower()
    return suffix in EXTENSION_SOURCE_EXTENSIONS


def _infer_context_from_path(rel_posix: str) -> Optional[str]:
    low = rel_posix.lower()
    if low == "manifest.json" or low.endswith("/manifest.json"):
        return "manifest"
    if "/domain/" in f"/{low}" or low.startswith("domain/"):
        return "domain"
    for ctx in ("background", "content", "popup", "sidepanel", "options", "offscreen", "devtools"):
        if ctx in low:
            return ctx
    return None


def _collect_parsed_requirements(project_root: Path) -> List[Dict[str, object]]:
    reqs: List[Dict[str, object]] = []
    pending = project_root / "docs" / "backlog" / "pending.md"
    if pending.is_file():
        reqs.extend(extract_requirement_data(pending.read_text(encoding="utf-8", errors="ignore")))
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        for item_file in sorted(items_dir.glob("REQ-EXT-*.md")):
            reqs.extend(extract_requirement_data(item_file.read_text(encoding="utf-8", errors="ignore")))
    return reqs


def evaluate_guard_path(
    project_root: Path,
    target_path: str,
    hook_mode_override: Optional[str] = None,
) -> Dict[str, str]:
    """Evalua la compuerta PreToolUse antes de editar un archivo fuente."""
    settings = read_config_settings(project_root)
    mode = (hook_mode_override or settings["hooks"]["pre_tool_use_mode"]).strip().lower()
    if mode == "off":
        return {"decision": "allow"}

    try:
        cand = Path(target_path)
        if cand.is_absolute():
            rel_posix = cand.resolve().relative_to(project_root.resolve()).as_posix()
        else:
            rel_posix = target_path.replace("\\", "/").lstrip("./")
    except Exception:
        rel_posix = target_path.replace("\\", "/").lstrip("./")

    if not _is_source_code_path(rel_posix):
        return {"decision": "allow"}

    active_items = collect_backlog_items(project_root)
    if not active_items:
        return {
            "decision": "ask" if mode == "ask" else "deny",
            "reason": (
                f"Edicion bloqueada en '{rel_posix}': no hay ningun REQ-EXT-* activo en "
                "docs/backlog/pending.md (o items/). Crea uno con 'espec req:new' antes de editar codigo."
            ),
        }

    valid_version = any(SEMVER_TARGET_RE.match(it.get("version", "")) for it in active_items)
    if not valid_version:
        return {
            "decision": "ask" if mode == "ask" else "deny",
            "reason": (
                f"Edicion bloqueada en '{rel_posix}': los REQ-EXT-* activos carecen de "
                "Versión Objetivo SemVer valida (ej. v0.2.0)."
            ),
        }

    inferred_ctx = _infer_context_from_path(rel_posix)
    if inferred_ctx:
        parsed_reqs = _collect_parsed_requirements(project_root)
        declared_contexts: Set[str] = set()
        declared_artifacts: Set[str] = set()
        for req in parsed_reqs:
            boundaries = req.get("boundaries")
            if isinstance(boundaries, dict):
                for ctx in boundaries.get("affected_contexts") or []:
                    declared_contexts.add(str(ctx).strip().lower())
                for art in boundaries.get("artifacts") or []:
                    if isinstance(art, dict) and art.get("path"):
                        declared_artifacts.add(str(art["path"]).replace("\\", "/").lstrip("./"))

        if declared_contexts and "core" not in declared_contexts:
            if inferred_ctx not in declared_contexts and rel_posix not in declared_artifacts:
                return {
                    "decision": "ask" if mode == "ask" else "deny",
                    "reason": (
                        f"Edicion bloqueada en '{rel_posix}': contexto '{inferred_ctx}' no esta "
                        f"autorizado en Contextos Afectados ({', '.join(sorted(declared_contexts))})."
                    ),
                }

    return {"decision": "allow"}


def _collect_referenced_ids(project_root: Path) -> Set[str]:
    referenced: Set[str] = set()
    for rel in ("docs/backlog/pending.md", "docs/backlog/changelog.md"):
        p = project_root / rel
        if p.is_file():
            referenced.update(re.findall(r"\b(?:UC|UF)-[A-Z0-9]+-\d{3,}\b", p.read_text(encoding="utf-8", errors="ignore")))
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        for item in items_dir.glob("REQ-EXT-*.md"):
            referenced.update(re.findall(r"\b(?:UC|UF)-[A-Z0-9]+-\d{3,}\b", item.read_text(encoding="utf-8", errors="ignore")))
    return referenced


def _get_staged_files(project_root: Path) -> List[str]:
    git_bin = shutil.which("git")
    if not git_bin:
        return []
    proc = subprocess.run(
        [git_bin, "diff", "--cached", "--name-only"],
        cwd=str(project_root),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def run_check(
    project_root: Path,
    staged: bool = False,
    strict_tokens: bool = False,
    check_boundaries: bool = False,
    check_manifest: bool = False,
    check_bundles: bool = False,
    security: bool = False,
    strict_backlog: bool = False,
    warn_only: bool = False,
    guard_path: Optional[str] = None,
    hook_mode: Optional[str] = None,
) -> int:
    """Ejecuta validaciones deterministas de extension-spec."""
    if guard_path is not None:
        decision = evaluate_guard_path(project_root, guard_path, hook_mode_override=hook_mode)
        print(json.dumps(decision, ensure_ascii=False))
        return 0

    settings = read_config_settings(project_root)
    errors: List[str] = []
    warnings: List[str] = []

    if staged:
        staged_files = _get_staged_files(project_root)
        staged_sources = [f for f in staged_files if _is_source_code_path(f)]
        if staged_sources and not collect_backlog_items(project_root):
            errors.append(
                f"Cambios en codigo fuente en stage ({staged_sources[0]}) sin REQ-EXT-* activo en backlog."
            )

    # 1. Validar UC-* y UF-* contra Draft-07 + Rolling Window + trazabilidad inversa
    uc_schema = load_json_schema("use-case.schema.json")
    uf_schema = load_json_schema("user-flow.schema.json")
    uc_ids_present: Set[str] = set()
    ref_ids = _collect_referenced_ids(project_root)

    uc_dir = project_root / "docs" / "functional" / "use-cases"
    if uc_dir.is_dir():
        for uc_file in sorted(uc_dir.glob("UC-*.md")):
            raw = uc_file.read_text(encoding="utf-8", errors="ignore")
            rel = uc_file.relative_to(project_root).as_posix()
            fm, _, ok = parse_yaml_frontmatter(raw)
            if not ok:
                errors.append(f"{rel}: falta cabecera YAML Frontmatter")
                continue
            uc_id = str(fm.get("id") or "")
            if uc_id:
                uc_ids_present.add(uc_id)
            if uc_schema:
                errors.extend(f"{rel} -> {e}" for e in validate_against_schema(fm, uc_schema))
            errors.extend(validate_mermaid_blocks(raw, rel))
            errors.extend(validate_markdown_links(uc_file, project_root))
            rw = check_revision_history_rolling_window(raw)
            if rw:
                errors.append(f"{rel}: {rw}")
            if fm.get("status") != "As-Is (Brownfield)" and uc_id and uc_id not in ref_ids:
                msg = f"{rel}: {uc_id} huerfano sin REQ-EXT-* en backlog"
                (errors if strict_backlog else warnings).append(msg)

    uf_dir = project_root / "docs" / "functional" / "user-flows"
    if uf_dir.is_dir():
        for uf_file in sorted(uf_dir.glob("UF-*.md")):
            raw = uf_file.read_text(encoding="utf-8", errors="ignore")
            rel = uf_file.relative_to(project_root).as_posix()
            fm, _, ok = parse_yaml_frontmatter(raw)
            if not ok:
                errors.append(f"{rel}: falta cabecera YAML Frontmatter")
                continue
            uf_id = str(fm.get("id") or "")
            if uf_schema:
                errors.extend(f"{rel} -> {e}" for e in validate_against_schema(fm, uf_schema))
            errors.extend(validate_mermaid_blocks(raw, rel))
            errors.extend(validate_markdown_links(uf_file, project_root))
            inv = str(fm.get("invokes_use_case") or "")
            if inv and inv != "N/A" and uc_ids_present and inv not in uc_ids_present:
                errors.append(f"{rel}: invokes_use_case='{inv}' no existe en docs/functional/use-cases/")
            rw = check_revision_history_rolling_window(raw)
            if rw:
                errors.append(f"{rel}: {rw}")
            if fm.get("status") != "As-Is (Brownfield)" and uf_id and uf_id not in ref_ids:
                msg = f"{rel}: {uf_id} huerfano sin REQ-EXT-* en backlog"
                (errors if strict_backlog else warnings).append(msg)

    # 2. Validar tokens-and-themes.md y 5 documentos tecnicos
    doc_schema_pairs = [
        ("docs/design/tokens-and-themes.md", "design/tokens-and-themes.schema.json"),
        ("docs/technical/tech-stack.md", "technical/tech-stack.schema.json"),
        ("docs/technical/extension-architecture.md", "technical/extension-architecture.schema.json"),
        ("docs/technical/permissions-and-security.md", "technical/permissions-and-security.schema.json"),
        ("docs/technical/storage-and-sync.md", "technical/storage-and-sync.schema.json"),
        ("docs/technical/packaging-and-store-release.md", "technical/packaging-and-store-release.schema.json"),
    ]
    for doc_rel, schema_rel in doc_schema_pairs:
        doc_path = project_root / doc_rel
        if not doc_path.is_file():
            warnings.append(f"Documento tecnico/diseno ausente: {doc_rel}")
            continue
        raw = doc_path.read_text(encoding="utf-8", errors="ignore")
        if "{{" in raw and "}}" in raw:
            errors.append(f"{doc_rel}: contiene placeholders sin renderizar")
            continue
        fm, _, ok = parse_yaml_frontmatter(raw)
        if not ok:
            errors.append(f"{doc_rel}: falta YAML Frontmatter")
            continue
        schema = load_json_schema(schema_rel)
        if schema:
            errors.extend(f"{doc_rel} -> {e}" for e in validate_against_schema(fm, schema))
        rw = check_revision_history_rolling_window(raw)
        if rw:
            errors.append(f"{doc_rel}: {rw}")

    # 3. Validar requerimientos contra requirement.schema.json, enlaces y Detalle de Cambio
    errors.extend(validate_requirements_against_schema(project_root))
    pending_file = project_root / "docs" / "backlog" / "pending.md"
    if pending_file.is_file():
        errors.extend(validate_markdown_links(pending_file, project_root))
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        item_files = sorted(items_dir.glob("REQ-EXT-*.md"))
        for item_file in item_files:
            errors.extend(validate_markdown_links(item_file, project_root))

        if item_files:
            sync_block = ""
            if pending_file.is_file():
                pending_raw = pending_file.read_text(encoding="utf-8", errors="ignore")
                sync_m = re.search(
                    r"<!--\s*SYNC:ITEMS:START\s*-->(.*?)<!--\s*SYNC:ITEMS:END\s*-->",
                    pending_raw,
                    flags=re.DOTALL,
                )
                if sync_m:
                    sync_block = sync_m.group(1)

            for item_file in item_files:
                item_id = item_file.stem
                if not re.search(rf"\b{re.escape(item_id)}\b", sync_block):
                    msg = (
                        f"docs/backlog/pending.md: {item_id} (en docs/backlog/items/) no esta "
                        "sincronizado en el bloque SYNC:ITEMS. Ejecuta 'espec sync'."
                    )
                    (errors if strict_backlog else warnings).append(msg)

    for item in collect_backlog_items(project_root):
        if item["impact"] in ("MAJOR", "MINOR") and item["scope"] != "permissions-release":
            cs_file = project_root / "docs" / "backlog" / "changes" / f"{item['id']}.md"
            if not cs_file.is_file():
                errors.append(
                    f"{item['id']} ({item['impact']}): falta Detalle de Cambio en docs/backlog/changes/{item['id']}.md"
                )
            else:
                errors.extend(validate_markdown_links(cs_file, project_root))

    # 4. Flags especializados MV3
    if check_manifest:
        m_errs, m_warns = validate_manifest_mv3(project_root)
        errors.extend(m_errs)
        warnings.extend(m_warns)
        errors.extend(check_permissions_cross_reference(project_root))

    if check_boundaries:
        errors.extend(check_functional_boundaries(project_root))
        b_errs, b_warns = check_source_boundaries(project_root, domain_dir=settings["domain_dir"])
        errors.extend(b_errs)
        warnings.extend(b_warns)
        errors.extend(check_xss_sinks(project_root))
        errors.extend(check_message_bus_contracts(project_root))

    if check_bundles:
        bun_errs, bun_warns = validate_bundle_budgets(project_root)
        errors.extend(bun_errs)
        warnings.extend(bun_warns)

    if strict_tokens:
        errors.extend(check_strict_tokens(project_root))

    if security:
        sec_res = run_security_audit(project_root, staged_only=staged)
        errors.extend(sec_res["errors"])
        warnings.extend(sec_res["warnings"])

    for w in warnings:
        print(f"[WARN] {w}")

    if errors:
        if warn_only:
            for e in errors:
                print(f"[WARN-ONLY] {e}")
            print(f"[OK] check finalizado en modo --warn-only ({len(errors)} hallazgo(s)).")
            return 0
        for e in errors:
            print(f"[ERROR] {e}")
        return 1

    print("[OK] Todas las validaciones de extension-spec pasaron sin errores.")
    return 0
