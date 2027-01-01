import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.validator.schema_validator import (
    VALID_MERMAID_TYPES,
    check_revision_history_rolling_window,
    export_w3c_dtcg_tokens,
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


class TestValidatorAndNegative(unittest.TestCase):
    def test_load_all_nine_schemas(self) -> None:
        rels = [
            "requirement.schema.json",
            "use-case.schema.json",
            "user-flow.schema.json",
            "design/tokens-and-themes.schema.json",
            "technical/tech-stack.schema.json",
            "technical/extension-architecture.schema.json",
            "technical/permissions-and-security.schema.json",
            "technical/storage-and-sync.schema.json",
            "technical/packaging-and-store-release.schema.json",
        ]
        for rel in rels:
            schema = load_json_schema(rel)
            self.assertIsNotNone(schema, f"Missing schema: {rel}")

    def test_valid_and_invalid_use_case_frontmatter(self) -> None:
        schema = load_json_schema("use-case.schema.json")
        assert schema is not None
        valid_md = """---
id: UC-CORE-001
title: Guardar preferencia de usuario
module: core
actor: popup
status: Activo
trigger: MESSAGE_SAVE_PREF
process_diagram_mermaid: |
  flowchart TD
    A --> B
inputs:
  - name: theme
    type: string
    required: true
outputs:
  - name: saved
    type: boolean
business_rules:
  - id: BR-01
    description: Tema valido
---
# Body
"""
        data, _, ok = parse_yaml_frontmatter(valid_md)
        self.assertTrue(ok)
        self.assertEqual(validate_against_schema(data, schema), [])

        invalid_data = dict(data)
        invalid_data["id"] = "BAD-ID"
        errs = validate_against_schema(invalid_data, schema)
        self.assertTrue(any("UC-" in e for e in errs))

    def test_manifest_mv3_negative_and_positive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(
                json.dumps(
                    {
                        "manifest_version": 2,
                        "name": "Bad",
                        "version": "1.0.0",
                        "content_security_policy": "script-src 'self' 'unsafe-eval'",
                    }
                ),
                encoding="utf-8",
            )
            errs, _ = validate_manifest_mv3(root)
            self.assertGreaterEqual(len(errs), 2)

            (root / "manifest.json").write_text(
                json.dumps(
                    {
                        "manifest_version": 3,
                        "name": "Good",
                        "version": "1.0.0",
                        "host_permissions": ["https://example.com/*"],
                    }
                ),
                encoding="utf-8",
            )
            errs_ok, warns_ok = validate_manifest_mv3(root)
            self.assertEqual(errs_ok, [])
            self.assertEqual(warns_ok, [])

    def test_rolling_window_and_dtcg_export(self) -> None:
        md = """## Historial de Revisiones
| Fecha | Version | Cambio |
| :--- | :--- | :--- |
| 2027-01-01 | 0.1.0 | 1 |
| 2027-01-02 | 0.1.1 | 2 |
| 2027-01-03 | 0.1.2 | 3 |
| 2027-01-04 | 0.1.3 | 4 |
"""
        self.assertIsNotNone(check_revision_history_rolling_window(md))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tok_md = root / "tokens.md"
            tok_md.write_text(
                """---
artifact_type: design-tokens
semantic_colors:
  - token: "accent"
    light_hex: "#112233"
    dark_hex: "#AABBCC"
    role: "Accent"
typography:
  ui_font: "sans-serif"
---
""",
                encoding="utf-8",
            )
            out = root / "tokens.json"
            self.assertTrue(export_w3c_dtcg_tokens(tok_md, out))
            exported = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(exported["color"]["accent"]["$value"], "#112233")

    def test_extract_and_validate_requirements_positive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            backlog_dir = root / "docs" / "backlog"
            items_dir = backlog_dir / "items"
            items_dir.mkdir(parents=True, exist_ok=True)

            pending_md = """# Backlog Activo

## Milestone v0.2.0

### REQ-EXT-POPUP-001: Mostrar estado de sincronizacion
- **Prioridad:** P1 | **Impacto:** MINOR | **Alcance:** ui-surface
- **Versión Objetivo:** v0.2.0
- **Contextos Afectados:** popup, background
- **Referencias Funcionales:** `UC`: UC-POPUP-001 | `UF`: UF-POPUP-001
- **Referencias Técnicas:** `docs/technical/extension-architecture.md`
- **Detalle de Cambio:** [REQ-EXT-POPUP-001.md](changes/REQ-EXT-POPUP-001.md)

- [x] Badge actualizado en popup
- [ ] Prueba unitaria de estado
"""
            (backlog_dir / "pending.md").write_text(pending_md, encoding="utf-8")

            item_md = """## Milestone v0.3.0

### REQ-EXT-SYNC-002: Persistir cola offline
- **Prioridad:** P2 | **Impacto:** PATCH | **Alcance:** background-domain
- **Versión Objetivo:** v0.3.0
- **Contextos Afectados:** background, domain
- **Referencias Funcionales:** `UC`: N/A | `UF`: N/A
- **Referencias Técnicas:** `docs/technical/storage-and-sync.md`

- [ ] Cola persistida en storage.local
"""
            (items_dir / "REQ-EXT-SYNC-002.md").write_text(item_md, encoding="utf-8")

            extracted = extract_requirement_data(pending_md)
            self.assertEqual(len(extracted), 1)
            self.assertEqual(extracted[0]["id"], "REQ-EXT-POPUP-001")
            self.assertEqual(extracted[0]["references"]["change_spec"], "changes/REQ-EXT-POPUP-001.md")
            self.assertEqual(len(extracted[0]["acceptance_criteria"]), 2)
            self.assertTrue(extracted[0]["acceptance_criteria"][0]["completed"])
            self.assertFalse(extracted[0]["acceptance_criteria"][1]["completed"])

            self.assertEqual(validate_requirements_against_schema(root), [])

    def test_validate_requirements_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            backlog_dir = root / "docs" / "backlog"
            backlog_dir.mkdir(parents=True, exist_ok=True)
            bad_pending = """## Milestone v0.2.0

### REQ-EXT-BAD: Titulo corto
- **Prioridad:** P9 | **Impacto:** HUGE | **Alcance:** unknown-scope
- **Contextos Afectados:** invalid_context
- **Referencias Funcionales:** `UC`: UC-001 | `UF`: N/A
- **Referencias Técnicas:** `docs/technical/extension-architecture.md`
"""
            (backlog_dir / "pending.md").write_text(bad_pending, encoding="utf-8")
            errs = validate_requirements_against_schema(root)
            self.assertTrue(any("REQ-EXT-BAD" in e for e in errs))
            self.assertTrue(any("priority" in e for e in errs))
            self.assertTrue(any("impact_type" in e for e in errs))
            self.assertTrue(any("scope" in e for e in errs))
            self.assertTrue(any("target_version" in e for e in errs))
            self.assertTrue(any("affected_contexts" in e for e in errs))

    def test_validate_mermaid_blocks_positive_and_negative(self) -> None:
        valid_md = "\n".join(
            f"```mermaid\n{mtype}\n  A --> B\n```" for mtype in VALID_MERMAID_TYPES
        )
        self.assertEqual(validate_mermaid_blocks(valid_md, "docs/sample.md"), [])

        bad_md = """# Diagramas
```mermaid
pie title Distribucion
  "A" : 50
```

```mermaid
```
"""
        errs = validate_mermaid_blocks(bad_md, "docs/bad.md")
        self.assertEqual(len(errs), 2)
        self.assertIn("docs/bad.md", errs[0])
        self.assertIn("pie title", errs[0])
        self.assertIn("vacio", errs[1])

    def test_validate_markdown_links_positive_and_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs_dir = root / "docs"
            docs_dir.mkdir(parents=True, exist_ok=True)
            (docs_dir / "target.md").write_text("# Target\n", encoding="utf-8")

            index_md = docs_dir / "index.md"
            index_md.write_text(
                """# Index
- [Target](target.md#section-1)
- [External](https://example.com)
- [Mail](mailto:test@example.com)
- [Local Anchor](#index)
- `[Ignored inline](missing-inline.md)`

```markdown
[Ignored fenced](missing-fenced.md)
```
""",
                encoding="utf-8",
            )
            self.assertEqual(validate_markdown_links(index_md, root), [])

            broken_md = docs_dir / "broken.md"
            broken_md.write_text("- [Broken](does-not-exist.md#top)\n", encoding="utf-8")
            errs = validate_markdown_links(broken_md, root)
            self.assertEqual(len(errs), 1)
            self.assertIn("docs/broken.md", errs[0])
            self.assertIn("does-not-exist.md#top", errs[0])

    def test_manifest_mv3_wxt_and_plasmo_configs_and_outputs(self) -> None:
        # WXT build output fallback + wxt.config.ts permissions warning
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wxt_out = root / ".output" / "chrome-mv3"
            wxt_out.mkdir(parents=True, exist_ok=True)
            (wxt_out / "manifest.json").write_text(
                json.dumps({"manifest_version": 2, "name": "WXT", "version": "1.0.0"}),
                encoding="utf-8",
            )
            (root / "wxt.config.ts").write_text(
                "export default defineConfig({ manifest: { permissions: ['storage', '<all_urls>'] } });\n",
                encoding="utf-8",
            )
            errs, warns = validate_manifest_mv3(root)
            self.assertTrue(any("manifest_version" in e for e in errs))
            self.assertTrue(any("wxt.config.ts" in w and "<all_urls>" in w for w in warns))

        # Plasmo build output fallback + package.json manifest warning
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plasmo_out = root / "build" / "chrome-mv3-prod"
            plasmo_out.mkdir(parents=True, exist_ok=True)
            (plasmo_out / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Plasmo", "version": "1.0.0"}),
                encoding="utf-8",
            )
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "name": "plasmo-ext",
                        "manifest": {"host_permissions": ["*://*/*"]},
                    }
                ),
                encoding="utf-8",
            )
            errs, warns = validate_manifest_mv3(root)
            self.assertEqual(errs, [])
            self.assertTrue(any("package.json" in w and "*://*/*" in w for w in warns))

        # wxt.config.js without build output still emits warning
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "wxt.config.js").write_text(
                'module.exports = { manifest: { host_permissions: ["*://*/*"] } };\n',
                encoding="utf-8",
            )
            errs, warns = validate_manifest_mv3(root)
            self.assertEqual(errs, [])
            self.assertTrue(any("wxt.config.js" in w and "*://*/*" in w for w in warns))

    def test_validate_bundle_budgets_clean_and_violations(self) -> None:
        # Clean when no dist/ or .output/chrome-mv3/ exists
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(validate_bundle_budgets(root), ([], []))

        # Violations: .map sourcemap + exceeded budgets in .output/chrome-mv3/
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tech_dir = root / "docs" / "technical"
            tech_dir.mkdir(parents=True, exist_ok=True)
            (tech_dir / "tech-stack.md").write_text(
                """---
artifact_type: tech-stack
performance_budgets:
  service_worker_bundle_kb: 1
  content_script_bundle_kb: 1
  popup_bundle_kb: 1
  cold_init_ms: 50
---
""",
                encoding="utf-8",
            )
            (tech_dir / "packaging-and-store-release.md").write_text(
                """---
artifact_type: packaging-and-store-release
build_pipeline:
  ci_provider: github-actions
  strip_sourcemaps_in_prod: true
  reproducible_zip: true
---
""",
                encoding="utf-8",
            )
            out_dir = root / ".output" / "chrome-mv3"
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "background.js").write_bytes(b"a" * 2048)
            (out_dir / "content-scripts").mkdir(parents=True, exist_ok=True)
            (out_dir / "content-scripts" / "content.js").write_bytes(b"b" * 2048)
            (out_dir / "popup.js").write_bytes(b"c" * 2048)
            (out_dir / "background.js.map").write_text("{}", encoding="utf-8")

            errs, warns = validate_bundle_budgets(root)
            self.assertEqual(warns, [])
            self.assertEqual(len(errs), 4)
            self.assertTrue(any("sourcemap" in e for e in errs))
            self.assertTrue(any("service_worker_bundle_kb" in e for e in errs))
            self.assertTrue(any("content_script_bundle_kb" in e for e in errs))
            self.assertTrue(any("popup_bundle_kb" in e for e in errs))

        # Within budget + strip_sourcemaps_in_prod: false -> warning only for .map
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tech_dir = root / "docs" / "technical"
            tech_dir.mkdir(parents=True, exist_ok=True)
            (tech_dir / "tech-stack.md").write_text(
                """---
artifact_type: tech-stack
performance_budgets:
  service_worker_bundle_kb: 10
  content_script_bundle_kb: 10
  popup_bundle_kb: 10
  cold_init_ms: 50
---
""",
                encoding="utf-8",
            )
            (tech_dir / "packaging-and-store-release.md").write_text(
                """---
artifact_type: packaging-and-store-release
build_pipeline:
  ci_provider: github-actions
  strip_sourcemaps_in_prod: false
  reproducible_zip: true
---
""",
                encoding="utf-8",
            )
            dist_dir = root / "dist"
            dist_dir.mkdir(parents=True, exist_ok=True)
            (dist_dir / "service-worker.js").write_bytes(b"x" * 512)
            (dist_dir / "service-worker.js.map").write_text("{}", encoding="utf-8")

            errs, warns = validate_bundle_budgets(root)
            self.assertEqual(errs, [])
            self.assertEqual(len(warns), 1)
            self.assertIn("sourcemap", warns[0])

    def test_native_messaging_hosts_schema_positive_and_negative(self) -> None:
        schema = load_json_schema("technical/extension-architecture.schema.json")
        assert schema is not None
        base_doc = {
            "artifact_type": "extension-architecture",
            "execution_contexts": [
                {
                    "context": "background",
                    "entrypoint": "src/background.ts",
                    "dom_access": False,
                    "persistence_access": True,
                }
            ],
            "message_bus": [
                {
                    "message_type": "SYNC_STATE",
                    "source": "popup",
                    "target": "background",
                    "transport": "runtime.sendMessage",
                }
            ],
            "boundary_rules": {
                "pure_domain_dir": "src/domain",
                "adapters_dir": "src/adapters",
                "no_chrome_in_domain": True,
                "no_dom_in_worker": True,
            },
        }
        self.assertEqual(validate_against_schema(base_doc, schema), [])

        valid_doc = dict(base_doc)
        valid_doc["native_messaging_hosts"] = [
            {
                "host_name": "com.example.host",
                "allowed_origins": ["chrome-extension://abcdefghijklmnop/"],
                "message_schema": "src/contracts/native-host.schema.json",
                "bidirectional": True,
            }
        ]
        self.assertEqual(validate_against_schema(valid_doc, schema), [])

        invalid_doc = dict(base_doc)
        invalid_doc["native_messaging_hosts"] = [
            {
                "host_name": "com.example.host",
                "allowed_origins": [],
                "bidirectional": "yes",
            }
        ]
        errs = validate_against_schema(invalid_doc, schema)
        self.assertGreaterEqual(len(errs), 1)

    def test_declarative_net_request_and_user_scripts_schema(self) -> None:
        schema = load_json_schema("technical/permissions-and-security.schema.json")
        assert schema is not None
        base_doc = {
            "artifact_type": "permissions-and-security",
            "permissions": [
                {
                    "name": "declarativeNetRequest",
                    "mode": "required",
                    "justification": "Bloqueo declarativo de rastreadores",
                }
            ],
            "host_permissions": [],
            "csp_policy": {
                "extension_pages": "script-src 'self'; object-src 'self'",
                "remote_code_forbidden": True,
            },
            "security_controls": {
                "dom_sanitization": "DOMPurify strict",
                "token_storage": "chrome.storage.session",
                "secret_policy": "Sin secretos en bundle",
            },
        }
        self.assertEqual(validate_against_schema(base_doc, schema), [])

        valid_doc = dict(base_doc)
        valid_doc["declarative_net_request"] = {
            "ruleset_ids": ["ruleset_1"],
            "resource_types": ["script", "xmlhttprequest"],
            "max_static_rules": 5000,
        }
        valid_doc["user_scripts_enabled"] = False
        self.assertEqual(validate_against_schema(valid_doc, schema), [])

        invalid_doc = dict(base_doc)
        invalid_doc["declarative_net_request"] = {
            "ruleset_ids": ["ruleset_1"],
            "max_static_rules": -1,
        }
        invalid_doc["user_scripts_enabled"] = "false"
        errs = validate_against_schema(invalid_doc, schema)
        self.assertGreaterEqual(len(errs), 2)


if __name__ == "__main__":
    unittest.main()
