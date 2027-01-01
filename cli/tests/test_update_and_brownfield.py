import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main


class TestUpdateAndBrownfield(unittest.TestCase):
    def test_bootstrap_detects_broad_host_permissions_and_generates_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(
                json.dumps(
                    {
                        "manifest_version": 3,
                        "name": "Legacy Ext",
                        "version": "1.0.0",
                        "permissions": ["storage", "tabs"],
                        "host_permissions": ["<all_urls>"],
                        "action": {"default_popup": "popup.html"},
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(main(["init", "--dir", str(root), "--ecosystem", "vanilla-mv3"]), 0)
            self.assertEqual(main(["bootstrap", "--dir", str(root)]), 0)
            report = (root / ".spec" / "bootstrap-report.md").read_text(encoding="utf-8")
            audit = (root / "docs" / "backlog" / "audit-proposals.md").read_text(encoding="utf-8")
            self.assertIn("vanilla-mv3", report)
            self.assertIn("AUDIT-EXT-001", audit)

    def test_update_preserves_custom_rules_and_supports_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root), "--harness", "antigravity"]), 0)
            rule_file = root / ".agents" / "rules" / "extension-spec.md"
            custom = rule_file.read_text(encoding="utf-8") + "\n# Regla Propia del Usuario\n"
            rule_file.write_text(custom, encoding="utf-8")

            self.assertEqual(main(["update", "--dir", str(root), "--dry-run"]), 0)
            self.assertEqual(main(["update", "--dir", str(root), "--refresh-stack"]), 0)
            self.assertIn("# Regla Propia del Usuario", rule_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
