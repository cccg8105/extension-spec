import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main
from extension_spec.commands.bootstrap_cmd import run_bootstrap
from extension_spec.commands.init_cmd import run_init
from extension_spec.commands.new_req_cmd import run_new_req
from extension_spec.commands.resolve_cmd import run_resolve
from extension_spec.commands.sync_index_cmd import run_sync
from extension_spec.commands.update_cmd import run_update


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

    def test_init_force_and_mode_brownfield(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(run_init(root, ecosystem="wxt", mode="greenfield"), 0)
            tech_stack = root / "docs" / "technical" / "tech-stack.md"
            tech_stack.write_text("# Custom Marker\n", encoding="utf-8")

            # Without force, existing docs are preserved
            self.assertEqual(run_init(root, ecosystem="wxt", force=False, mode="brownfield"), 0)
            self.assertEqual(tech_stack.read_text(encoding="utf-8"), "# Custom Marker\n")

            # With force=True, docs and config are overwritten and mode is recorded
            self.assertEqual(run_init(root, ecosystem="wxt", force=True, mode="brownfield"), 0)
            self.assertNotEqual(tech_stack.read_text(encoding="utf-8"), "# Custom Marker\n")
            cfg = (root / ".spec" / "config.yaml").read_text(encoding="utf-8")
            self.assertIn('project_mode: "brownfield"', cfg)

    def test_update_ci_github_respects_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(run_init(root, harness="antigravity"), 0)
            wf_path = root / ".github" / "workflows" / "extension-spec-check.yml"
            self.assertFalse(wf_path.exists())

            self.assertEqual(run_update(root, dry_run=True, ci="github"), 0)
            self.assertFalse(wf_path.exists())

            self.assertEqual(run_update(root, dry_run=False, ci="github"), 0)
            self.assertTrue(wf_path.is_file())

    def test_bootstrap_progressive_reset_listeners_and_doc_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Listener Ext", "version": "0.1.0"}),
                encoding="utf-8",
            )
            bg = root / "src" / "entrypoints" / "background.ts"
            bg.parent.mkdir(parents=True, exist_ok=True)
            bg.write_text(
                "chrome.runtime.onInstalled.addListener(() => {});\n"
                "chrome.runtime.onMessage.addListener(() => true);\n"
                "chrome.alarms.create('sync', { periodInMinutes: 5 });\n",
                encoding="utf-8",
            )
            self.assertEqual(run_init(root, ecosystem="vanilla-mv3"), 0)

            # Introduce doc drift in tech-stack.md
            tech_stack = root / "docs" / "technical" / "tech-stack.md"
            ts_raw = tech_stack.read_text(encoding="utf-8")
            tech_stack.write_text(ts_raw.replace("`vanilla-mv3`", "`plasmo`", 1), encoding="utf-8")

            report_path = root / ".spec" / "bootstrap-report.md"
            report_path.write_text("STALE_REPORT_CONTENT\n", encoding="utf-8")

            self.assertEqual(run_bootstrap(root, mode="progressive", reset=True), 0)
            report = report_path.read_text(encoding="utf-8")
            self.assertNotIn("STALE_REPORT_CONTENT", report)
            self.assertIn("`progressive`", report)
            self.assertIn("src/entrypoints/background.ts", report)
            self.assertIn("onMessage", report)
            self.assertIn("onInstalled", report)
            self.assertIn("alarms", report)
            self.assertIn("Doc drift", report)

    def test_resolve_auto_syncs_index_and_updates_milestone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"name": "ext-test", "version": "0.1.0"}),
                encoding="utf-8",
            )
            self.assertEqual(run_init(root, ecosystem="wxt"), 0)
            self.assertEqual(run_new_req(root, title="First feature", target_version="v0.1.0"), 0)
            self.assertEqual(run_new_req(root, title="Second feature", target_version="v0.1.0"), 0)
            self.assertEqual(run_sync(root), 0)

            self.assertEqual(run_resolve(root, "REQ-EXT-CORE-001", bump="0.2.0"), 0)

            changelog = (root / "docs" / "backlog" / "changelog.md").read_text(encoding="utf-8")
            pending = (root / "docs" / "backlog" / "pending.md").read_text(encoding="utf-8")
            index_md = (root / "docs" / "backlog" / "index.md").read_text(encoding="utf-8")

            self.assertIn("REQ-EXT-CORE-001", changelog)
            self.assertNotIn("REQ-EXT-CORE-001", pending)
            self.assertNotIn("REQ-EXT-CORE-001", index_md)
            self.assertIn("REQ-EXT-CORE-002", pending)
            self.assertIn("REQ-EXT-CORE-002", index_md)
            self.assertIn("## Milestone v0.2.0", pending)
            self.assertNotIn("## Milestone v0.1.0", pending)


if __name__ == "__main__":
    unittest.main()
