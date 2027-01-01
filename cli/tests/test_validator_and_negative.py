import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.validator.schema_validator import (
    check_revision_history_rolling_window,
    export_w3c_dtcg_tokens,
    load_json_schema,
    parse_yaml_frontmatter,
    validate_against_schema,
    validate_manifest_mv3,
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


if __name__ == "__main__":
    unittest.main()
