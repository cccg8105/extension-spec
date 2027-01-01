import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main


class TestCliWorkflow(unittest.TestCase):
    def test_full_greenfield_lifecycle_wxt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"name": "demo-ext", "version": "0.1.0", "devDependencies": {"wxt": "^0.19.0", "react": "^19.0.0"}}),
                encoding="utf-8",
            )
            (root / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Demo", "version": "0.1.0"}),
                encoding="utf-8",
            )

            self.assertEqual(main(["init", "--dir", str(root), "--harness", "all", "--ci", "github"]), 0)
            self.assertTrue((root / ".spec" / "config.yaml").is_file())
            self.assertTrue((root / ".github" / "workflows" / "extension-spec-check.yml").is_file())

            self.assertEqual(
                main(
                    [
                        "req:new",
                        "--dir",
                        str(root),
                        "--title",
                        "Guardar clip rapido",
                        "--impact",
                        "MINOR",
                        "--context",
                        "CLIP",
                        "--target-version",
                        "v0.2.0",
                        "--with-change-spec",
                        "--scaffold-specs",
                    ]
                ),
                0,
            )
            self.assertTrue((root / "docs" / "backlog" / "changes" / "REQ-EXT-CLIP-001.md").is_file())

            self.assertEqual(main(["sync", "--dir", str(root), "--export-tokens"]), 0)
            self.assertTrue((root / "docs" / "design" / "tokens.json").is_file())

            self.assertEqual(
                main(
                    [
                        "check",
                        "--dir",
                        str(root),
                        "--strict-tokens",
                        "--check-boundaries",
                        "--check-manifest",
                        "--strict-backlog",
                    ]
                ),
                0,
            )

            self.assertEqual(main(["resolve", "REQ-EXT-CLIP-001", "--dir", str(root), "--bump", "0.2.0"]), 0)
            pkg = json.loads((root / "package.json").read_text(encoding="utf-8"))
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["version"], "0.2.0")
            self.assertEqual(manifest["version"], "0.2.0")


if __name__ == "__main__":
    unittest.main()
