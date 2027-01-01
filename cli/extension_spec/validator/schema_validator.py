import fnmatch
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def locate_framework_asset(subdir: str) -> Optional[Path]:
    """Localiza templates/, harnesses/ o schemas/ en repo editable o paquete instalado."""
    validator_dir = Path(__file__).resolve().parent
    pkg_dir = validator_dir.parent
    repo_root = pkg_dir.parent.parent
    for cand in (repo_root / subdir, pkg_dir / subdir):
        if cand.exists():
            return cand
    return None


def load_json_schema(schema_rel_path: str) -> Optional[Dict[str, Any]]:
    """Carga un esquema JSON desde schemas/ relativo a su raiz."""
    schemas_dir = locate_framework_asset("schemas")
    if not schemas_dir:
        return None
    target = schemas_dir / schema_rel_path
    if not target.exists():
        return None
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except Exception:
        return None


def _strip_inline_comment(raw: str) -> str:
    val = raw.strip()
    if not val:
        return ""
    if val[0] in ('"', "'"):
        quote = val[0]
        idx = 1
        while idx < len(val):
            if val[idx] == quote and val[idx - 1] != "\\":
                return val[: idx + 1]
            idx += 1
        return val
    return re.split(r"\s+#", val, maxsplit=1)[0].strip()


def _parse_scalar(raw: str) -> Any:
    val = _strip_inline_comment(raw)
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    low = val.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "none", "~"):
        return None
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in inner.split(",") if item.strip()]
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    return val


def parse_yaml_frontmatter(md_text: str) -> Tuple[Dict[str, Any], str, bool]:
    """Parsea cabecera YAML Frontmatter (escalares, listas, dicts y bloques literales)."""
    clean_text = md_text.lstrip("\ufeff")
    match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)(.*)", clean_text, re.DOTALL)
    if not match:
        return {}, clean_text, False

    raw_yaml = match.group(1)
    body = match.group(2)
    data: Dict[str, Any] = {}
    lines = raw_yaml.splitlines()
    idx = 0

    while idx < len(lines):
        line = lines[idx]
        if not line.strip() or line.lstrip().startswith("#"):
            idx += 1
            continue

        kv_match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not kv_match:
            idx += 1
            continue

        key = kv_match.group(1)
        val_part = _strip_inline_comment(kv_match.group(2))

        if val_part in ("|", ">"):
            block_lines: List[str] = []
            idx += 1
            while idx < len(lines):
                nxt = lines[idx]
                if nxt.strip() == "":
                    block_lines.append("")
                    idx += 1
                    continue
                if nxt[0] in (" ", "\t"):
                    block_lines.append(nxt.lstrip())
                    idx += 1
                else:
                    break
            data[key] = "\n".join(block_lines).strip()
            continue

        if val_part != "":
            data[key] = _parse_scalar(val_part)
            idx += 1
            continue

        # Nested list or dict
        idx += 1
        nested_items: List[Any] = []
        nested_dict: Dict[str, Any] = {}
        mode: Optional[str] = None
        current_item_dict: Optional[Dict[str, Any]] = None

        while idx < len(lines):
            nxt = lines[idx]
            if not nxt.strip() or nxt.lstrip().startswith("#"):
                idx += 1
                continue
            if nxt[0] not in (" ", "\t"):
                break
            stripped = nxt.strip()
            indent = len(nxt) - len(nxt.lstrip(" "))

            if stripped.startswith("- "):
                if mode is None:
                    mode = "list"
                item_raw = stripped[2:].strip()
                item_kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", item_raw)
                if item_kv:
                    current_item_dict = {item_kv.group(1): _parse_scalar(item_kv.group(2))}
                    nested_items.append(current_item_dict)
                else:
                    current_item_dict = None
                    nested_items.append(_parse_scalar(item_raw))
                idx += 1
                continue

            sub_kv = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", stripped)
            if sub_kv:
                if mode == "list" and current_item_dict is not None and indent >= 4:
                    s_key = sub_kv.group(1)
                    s_val = _strip_inline_comment(sub_kv.group(2))
                    if s_val == "":
                        # nested list inside list item dict
                        sub_list: List[Any] = []
                        idx += 1
                        while idx < len(lines):
                            sub_nxt = lines[idx]
                            if not sub_nxt.strip():
                                idx += 1
                                continue
                            sub_indent = len(sub_nxt) - len(sub_nxt.lstrip(" "))
                            if sub_indent > indent and sub_nxt.strip().startswith("- "):
                                sub_list.append(_parse_scalar(sub_nxt.strip()[2:]))
                                idx += 1
                            else:
                                break
                        current_item_dict[s_key] = sub_list
                        continue
                    current_item_dict[s_key] = _parse_scalar(s_val)
                    idx += 1
                    continue

                if mode is None:
                    mode = "dict"
                if mode == "dict":
                    d_key = sub_kv.group(1)
                    d_val = _strip_inline_comment(sub_kv.group(2))
                    if d_val == "":
                        sub_list_d: List[Any] = []
                        idx += 1
                        while idx < len(lines):
                            sub_nxt = lines[idx]
                            if not sub_nxt.strip():
                                idx += 1
                                continue
                            sub_indent = len(sub_nxt) - len(sub_nxt.lstrip(" "))
                            if sub_indent > indent and sub_nxt.strip().startswith("- "):
                                sub_list_d.append(_parse_scalar(sub_nxt.strip()[2:]))
                                idx += 1
                            else:
                                break
                        nested_dict[d_key] = sub_list_d
                        continue
                    nested_dict[d_key] = _parse_scalar(d_val)
                    idx += 1
                    continue
            idx += 1

        if mode == "list":
            data[key] = nested_items
        elif mode == "dict":
            data[key] = nested_dict
        else:
            data[key] = []

    return data, body, True


def _matches_single_type(val: Any, expected_type: str) -> bool:
    if expected_type == "object":
        return isinstance(val, dict)
    if expected_type == "array":
        return isinstance(val, list)
    if expected_type == "string":
        return isinstance(val, str)
    if expected_type == "boolean":
        return isinstance(val, bool)
    if expected_type == "integer":
        return isinstance(val, int) and not isinstance(val, bool)
    if expected_type == "number":
        return isinstance(val, (int, float)) and not isinstance(val, bool)
    if expected_type == "null":
        return val is None
    return True


def _check_json_type(val: Any, expected_type: Any) -> bool:
    allowed = expected_type if isinstance(expected_type, list) else [expected_type]
    return any(_matches_single_type(val, t) for t in allowed)


def _schema_allows_null(schema: Dict[str, Any]) -> bool:
    expected = schema.get("type")
    if expected == "null":
        return True
    if isinstance(expected, list):
        return "null" in expected
    return False


def validate_against_schema(data: Any, schema: Dict[str, Any], path: str = "$") -> List[str]:
    """Validador JSON Schema Draft-07 en stdlib sin dependencias."""
    errors: List[str] = []

    expected_type = schema.get("type")
    if expected_type and not _check_json_type(data, expected_type):
        errors.append(f"{path}: se esperaba tipo '{expected_type}', se obtuvo '{type(data).__name__}'")
        return errors

    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: valor '{data}' no permitido; valores validos: {schema['enum']}")

    if isinstance(data, str):
        min_len = schema.get("minLength")
        if min_len is not None and len(data.strip()) < min_len:
            errors.append(
                f"{path}: longitud minima requerida {min_len} caracteres (actual: {len(data.strip())})"
            )
        pat = schema.get("pattern")
        if pat and not re.search(pat, data):
            errors.append(f"{path}: '{data}' no cumple patron '{pat}'")

    if isinstance(data, dict):
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            allows_null = _schema_allows_null(props.get(req_key, {}))
            if (
                req_key not in data
                or (data[req_key] is None and not allows_null)
                or data[req_key] == ""
            ):
                errors.append(f"{path}.{req_key}: campo obligatorio ausente o vacio")

        for k, subschema in props.items():
            if k in data and data[k] is not None:
                errors.extend(validate_against_schema(data[k], subschema, f"{path}.{k}"))

    if isinstance(data, list) and "items" in schema:
        item_schema = schema["items"]
        for idx, item in enumerate(data):
            errors.extend(validate_against_schema(item, item_schema, f"{path}[{idx}]"))

    return errors


def check_revision_history_rolling_window(md_text: str, max_rows: int = 3) -> Optional[str]:
    """Verifica que ## Historial de Revisiones no exceda max_rows filas de datos."""
    m = re.search(r"(?m)^##\s+Historial de Revisiones\s*$", md_text)
    if not m:
        return None
    section = md_text[m.end() :]
    next_heading = re.search(r"(?m)^##\s+", section)
    if next_heading:
        section = section[: next_heading.start()]
    rows = [
        ln
        for ln in section.splitlines()
        if ln.strip().startswith("|")
        and not re.match(r"^\|\s*:?---", ln.strip())
        and "Fecha" not in ln
    ]
    if len(rows) > max_rows:
        return f"Rolling Window excedido en Historial de Revisiones: {len(rows)} > {max_rows} filas"
    return None


BROAD_HOST_PATTERNS = ("<all_urls>", "*://*/*", "http://*/*", "https://*/*")


def _check_framework_manifest_configs(project_root: Path, warnings: List[str]) -> None:
    """Inspecciona wxt.config.* y package.json (Plasmo) en busca de permisos amplios."""
    for cfg_name in ("wxt.config.ts", "wxt.config.js"):
        cfg_path = project_root / cfg_name
        if not cfg_path.is_file():
            continue
        cfg_text = cfg_path.read_text(encoding="utf-8", errors="ignore")
        found_broad: List[str] = []
        for arr_match in re.finditer(r"(?:host_)?permissions\s*:\s*\[(.*?)\]", cfg_text, re.DOTALL):
            arr_body = arr_match.group(1)
            for pat in BROAD_HOST_PATTERNS:
                if re.search(rf"""["']{re.escape(pat)}["']""", arr_body) and pat not in found_broad:
                    found_broad.append(pat)
        if found_broad:
            warnings.append(
                f"{cfg_name}: permisos amplios detectados ({found_broad}); verifica justificacion en docs/technical/permissions-and-security.md"
            )

    pkg_path = project_root / "package.json"
    if pkg_path.is_file():
        try:
            pkg_data = json.loads(pkg_path.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            pkg_data = None
        if isinstance(pkg_data, dict) and isinstance(pkg_data.get("manifest"), dict):
            manifest_cfg = pkg_data["manifest"]
            found_broad = []
            for key in ("permissions", "host_permissions"):
                perms = manifest_cfg.get(key)
                if isinstance(perms, list):
                    for pat in perms:
                        if pat in BROAD_HOST_PATTERNS and pat not in found_broad:
                            found_broad.append(pat)
            if found_broad:
                warnings.append(
                    f"package.json (manifest): permisos amplios detectados ({found_broad}); verifica justificacion en docs/technical/permissions-and-security.md"
                )


def validate_manifest_mv3(project_root: Path) -> Tuple[List[str], List[str]]:
    """Valida estaticamente manifest.json (MV3, CSP segura y permisos acotados)."""
    errors: List[str] = []
    warnings: List[str] = []

    _check_framework_manifest_configs(project_root, warnings)

    manifest_path: Optional[Path] = None
    for rel in (
        "manifest.json",
        "public/manifest.json",
        "src/manifest.json",
        ".output/chrome-mv3/manifest.json",
        "build/chrome-mv3-prod/manifest.json",
    ):
        cand = project_root / rel
        if cand.is_file():
            manifest_path = cand
            break

    if not manifest_path:
        # Frameworks como WXT o Plasmo pueden generar manifest.json en build
        return errors, warnings

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception as exc:
        errors.append(f"{manifest_path.relative_to(project_root).as_posix()}: JSON invalido ({exc})")
        return errors, warnings

    if not isinstance(manifest, dict):
        errors.append("manifest.json debe ser un objeto JSON")
        return errors, warnings

    if manifest.get("manifest_version") != 3:
        errors.append("manifest.json debe declarar 'manifest_version': 3")

    csp = manifest.get("content_security_policy")
    if isinstance(csp, dict):
        pages_csp = str(csp.get("extension_pages") or "")
        if "unsafe-eval" in pages_csp or "http://" in pages_csp or "https://" in pages_csp:
            errors.append("CSP MV3 invalida: prohibido 'unsafe-eval' o origenes remotos en extension_pages")
    elif isinstance(csp, str):
        errors.append("MV3 requiere content_security_policy como objeto { extension_pages }, no string")

    host_perms = manifest.get("host_permissions") or []
    if isinstance(host_perms, list):
        broad = [p for p in host_perms if p in BROAD_HOST_PATTERNS]
        if broad:
            warnings.append(
                f"host_permissions amplios detectados ({broad}); verifica justificacion en docs/technical/permissions-and-security.md"
            )

    war = manifest.get("web_accessible_resources") or []
    if isinstance(war, list):
        for entry in war:
            if isinstance(entry, dict) and "<all_urls>" in (entry.get("matches") or []):
                warnings.append(
                    "web_accessible_resources expone recursos a <all_urls>; acota matches para prevenir fingerprinting"
                )

    return errors, warnings


def validate_bundle_budgets(project_root: Path) -> Tuple[List[str], List[str]]:
    """Valida sourcemaps y presupuestos de tamano de bundles JS en dist/ o .output/chrome-mv3/."""
    build_dirs = [
        cand
        for cand in (project_root / "dist", project_root / ".output" / "chrome-mv3")
        if cand.is_dir()
    ]
    if not build_dirs:
        return [], []

    errors: List[str] = []
    warnings: List[str] = []

    budgets: Dict[str, Any] = {}
    tech_stack_path = project_root / "docs" / "technical" / "tech-stack.md"
    if tech_stack_path.is_file():
        ts_data, _, ts_ok = parse_yaml_frontmatter(tech_stack_path.read_text(encoding="utf-8", errors="ignore"))
        if ts_ok and isinstance(ts_data.get("performance_budgets"), dict):
            budgets = ts_data["performance_budgets"]

    strip_sourcemaps = True
    packaging_path = project_root / "docs" / "technical" / "packaging-and-store-release.md"
    if packaging_path.is_file():
        pkg_data, _, pkg_ok = parse_yaml_frontmatter(packaging_path.read_text(encoding="utf-8", errors="ignore"))
        if pkg_ok and isinstance(pkg_data.get("build_pipeline"), dict):
            val = pkg_data["build_pipeline"].get("strip_sourcemaps_in_prod")
            if isinstance(val, bool):
                strip_sourcemaps = val

    budget_rules = (
        (("background*.js", "service-worker*.js"), "service_worker_bundle_kb"),
        (("content*.js",), "content_script_bundle_kb"),
        (("popup*.js",), "popup_bundle_kb"),
    )

    for build_dir in build_dirs:
        for map_file in sorted(build_dir.rglob("*.map")):
            if not map_file.is_file():
                continue
            rel = map_file.relative_to(project_root).as_posix()
            msg = f"{rel}: sourcemap (.map) detectado en directorio de build"
            if strip_sourcemaps:
                errors.append(msg)
            else:
                warnings.append(msg)

        for js_file in sorted(build_dir.rglob("*.js")):
            if not js_file.is_file():
                continue
            name = js_file.name.lower()
            for patterns, budget_key in budget_rules:
                if any(fnmatch.fnmatch(name, pat) for pat in patterns):
                    limit_kb = budgets.get(budget_key)
                    if isinstance(limit_kb, (int, float)) and not isinstance(limit_kb, bool) and limit_kb > 0:
                        size_kb = js_file.stat().st_size / 1024.0
                        if size_kb > float(limit_kb):
                            rel = js_file.relative_to(project_root).as_posix()
                            errors.append(
                                f"{rel}: tamano {size_kb:.1f} KB excede presupuesto '{budget_key}' ({limit_kb} KB)"
                            )
                    break

    return errors, warnings


def export_w3c_dtcg_tokens(tokens_md_path: Path, out_json_path: Path) -> bool:
    """Exporta semantic_colors y typography de tokens-and-themes.md a formato W3C DTCG."""
    if not tokens_md_path.is_file():
        return False
    data, _, ok = parse_yaml_frontmatter(tokens_md_path.read_text(encoding="utf-8", errors="ignore"))
    if not ok:
        return False

    dtcg: Dict[str, Any] = {"$schema": "https://design-tokens.github.io/community-group/format/"}
    colors_group: Dict[str, Any] = {}
    for item in data.get("semantic_colors", []):
        if isinstance(item, dict) and "token" in item:
            tok = str(item["token"])
            colors_group[tok] = {
                "$type": "color",
                "$value": item.get("light_hex", "#000000"),
                "$extensions": {
                    "dark": item.get("dark_hex", "#FFFFFF"),
                },
                "$description": item.get("role", ""),
            }
    if colors_group:
        dtcg["color"] = colors_group

    typo = data.get("typography", {})
    if isinstance(typo, dict) and typo:
        dtcg["typography"] = {
            k: {"$type": "fontFamily", "$value": v}
            for k, v in typo.items()
            if isinstance(v, str)
        }

    out_json_path.parent.mkdir(parents=True, exist_ok=True)
    out_json_path.write_text(json.dumps(dtcg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


VALID_MERMAID_TYPES = (
    "flowchart",
    "sequenceDiagram",
    "classDiagram",
    "erDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "graph",
)


def _split_csv_values(raw: str) -> List[str]:
    items: List[str] = []
    for part in raw.split(","):
        cleaned = part.strip().strip("`").strip()
        if cleaned and cleaned.lower() != "n/a":
            items.append(cleaned)
    return items


def extract_requirement_data(raw_text: str) -> List[Dict[str, Any]]:
    """Extrae requerimientos REQ-EXT-* desde Markdown (pending.md o items/*.md)."""
    requirements: List[Dict[str, Any]] = []
    lines = raw_text.splitlines()
    heading_re = re.compile(r"^###\s+(REQ-EXT-[^:\s]+)\s*:\s*(.+?)\s*$")

    idx = 0
    while idx < len(lines):
        h_match = heading_re.match(lines[idx])
        if not h_match:
            idx += 1
            continue

        req: Dict[str, Any] = {
            "id": h_match.group(1).strip(),
            "title": h_match.group(2).strip(),
            "priority": "",
            "impact_type": "",
            "scope": "",
            "target_version": "",
            "references": {
                "user_flows": [],
                "use_cases": [],
                "technical": [],
            },
            "boundaries": {
                "affected_contexts": [],
                "artifacts": [],
                "restrictions": [],
            },
            "acceptance_criteria": [],
        }

        idx += 1
        while idx < len(lines):
            ln = lines[idx]
            if re.match(r"^#{2,3}\s+", ln):
                break

            ac_match = re.match(r"^\s*-\s*\[([ xX])\]\s+(.+?)\s*$", ln)
            if ac_match:
                req["acceptance_criteria"].append(
                    {
                        "description": ac_match.group(2).strip(),
                        "completed": ac_match.group(1).lower() == "x",
                    }
                )
                idx += 1
                continue

            bullet_match = re.match(r"^\s*[-*]\s+(.+)$", ln)
            if bullet_match:
                content = bullet_match.group(1).strip()

                prio_m = re.search(r"\*\*Prioridad:\*\*\s*([^|]+)", content)
                if prio_m:
                    req["priority"] = prio_m.group(1).strip().strip("`")

                imp_m = re.search(r"\*\*Impacto:\*\*\s*([^|]+)", content)
                if imp_m:
                    req["impact_type"] = imp_m.group(1).strip().strip("`")

                scope_m = re.search(r"\*\*Alcance:\*\*\s*([^|]+)", content)
                if scope_m:
                    req["scope"] = scope_m.group(1).strip().strip("`")

                ver_m = re.match(r"\*\*Versi[oó]n Objetivo:\*\*\s*(.+)$", content)
                if ver_m:
                    req["target_version"] = ver_m.group(1).strip().strip("`")

                track_m = re.match(r"\*\*Track:\*\*\s*(.+)$", content)
                if track_m:
                    req["track"] = track_m.group(1).strip().strip("`")

                ctx_m = re.match(r"\*\*Contextos Afectados:\*\*\s*(.+)$", content)
                if ctx_m:
                    req["boundaries"]["affected_contexts"] = _split_csv_values(ctx_m.group(1))

                ref_func_m = re.match(r"\*\*Referencias Funcionales:\*\*\s*(.+)$", content)
                if ref_func_m:
                    func_raw = ref_func_m.group(1)
                    uc_m = re.search(r"`?UC`?\s*:\s*([^|]+)", func_raw)
                    if uc_m:
                        req["references"]["use_cases"] = _split_csv_values(uc_m.group(1))
                    uf_m = re.search(r"`?UF`?\s*:\s*([^|]+)", func_raw)
                    if uf_m:
                        req["references"]["user_flows"] = _split_csv_values(uf_m.group(1))

                ref_tech_m = re.match(r"\*\*Referencias T[eé]cnicas:\*\*\s*(.+)$", content)
                if ref_tech_m:
                    req["references"]["technical"] = _split_csv_values(ref_tech_m.group(1))

                cs_m = re.match(r"\*\*Detalle de Cambio:\*\*\s*(.+)$", content)
                if cs_m:
                    raw_cs = cs_m.group(1).strip()
                    link_m = re.match(r"^\[[^\]]*\]\(([^)]+)\)$", raw_cs)
                    cs_val = link_m.group(1).strip() if link_m else raw_cs.strip("`").strip()
                    if cs_val and cs_val.lower() != "n/a":
                        req["references"]["change_spec"] = cs_val

            idx += 1

        requirements.append(req)

    return requirements


def validate_requirements_against_schema(project_root: Path) -> List[str]:
    """Valida requerimientos en pending.md e items/REQ-EXT-*.md contra requirement.schema.json."""
    schema = load_json_schema("requirement.schema.json")
    if schema is None:
        return ["No se pudo cargar schemas/requirement.schema.json"]

    md_paths: List[Path] = []
    pending_path = project_root / "docs" / "backlog" / "pending.md"
    if pending_path.is_file():
        md_paths.append(pending_path)
    items_dir = project_root / "docs" / "backlog" / "items"
    if items_dir.is_dir():
        md_paths.extend(sorted(items_dir.glob("REQ-EXT-*.md")))

    errors: List[str] = []
    for md_path in md_paths:
        rel = md_path.relative_to(project_root).as_posix()
        raw_text = md_path.read_text(encoding="utf-8", errors="ignore")
        for req in extract_requirement_data(raw_text):
            req_id = req.get("id") or "REQ-UNKNOWN"
            errors.extend(validate_against_schema(req, schema, path=f"{rel}#{req_id}"))

    return errors


def validate_mermaid_blocks(md_text: str, rel_path: str) -> List[str]:
    """Valida que cada bloque ```mermaid inicie con un tipo de diagrama soportado."""
    errors: List[str] = []
    pattern = re.compile(r"(?ms)^[ \t]*```mermaid[ \t]*\r?\n(.*?)^[ \t]*```[ \t]*$")
    for idx, match in enumerate(pattern.finditer(md_text), start=1):
        block_body = match.group(1)
        first_line = next((ln.strip() for ln in block_body.splitlines() if ln.strip()), "")
        if not first_line:
            errors.append(f"{rel_path}: bloque mermaid #{idx} vacio")
        elif not first_line.startswith(VALID_MERMAID_TYPES):
            errors.append(
                f"{rel_path}: bloque mermaid #{idx} tipo invalido '{first_line}' "
                f"(esperado: {', '.join(VALID_MERMAID_TYPES)})"
            )
    return errors


def validate_markdown_links(md_path: Path, project_root: Path) -> List[str]:
    """Verifica que los enlaces Markdown [label](target) apunten a archivos existentes."""
    if not md_path.is_file():
        return []

    raw_text = md_path.read_text(encoding="utf-8", errors="ignore")
    cleaned = re.sub(r"(?ms)^[ \t]*```.*?^[ \t]*```[ \t]*$", "", raw_text)
    cleaned = re.sub(r"(?ms)^[ \t]*~~~.*?^[ \t]*~~~[ \t]*$", "", cleaned)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)

    try:
        rel = md_path.relative_to(project_root).as_posix()
    except ValueError:
        rel = md_path.as_posix()

    errors: List[str] = []
    ignored_prefixes = ("http://", "https://", "mailto:", "tel:", "javascript:", "data:")

    for match in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", cleaned):
        raw_target = match.group(1).strip()
        if not raw_target:
            continue
        if raw_target.startswith("<") and ">" in raw_target:
            target = raw_target[1 : raw_target.index(">")].strip()
        else:
            target = re.split(r"\s+", raw_target, maxsplit=1)[0]

        if not target or target.startswith("#") or target.lower().startswith(ignored_prefixes):
            continue

        file_part = target.split("#", 1)[0].strip()
        if not file_part:
            continue

        if not (md_path.parent / file_part).exists():
            errors.append(f"{rel}: enlace roto '{target}' (no existe '{file_part}')")

    return errors
