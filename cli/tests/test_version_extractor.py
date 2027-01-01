import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.detector.version_extractor import (
    extract_version_from_file,
    sync_extension_manifest_versions,
    to_mv3_manifest_version,
)


class TestVersionExtractor(unittest.TestCase):
    def test_to_mv3_manifest_version_handles_prerelease(self) -> None:
        self.assertEqual(to_mv3_manifest_version("1.2.0"), ("1.2.0", None))
        self.assertEqual(to_mv3_manifest_version("0.4.0-alpha.1"), ("0.4.0", "0.4.0-alpha.1"))

    def test_sync_package_and_manifest_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(json.dumps({"name": "ext", "version": "0.1.0"}), encoding="utf-8")
            (root / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Ext", "version": "0.1.0"}),
                encoding="utf-8",
            )

            updated = sync_extension_manifest_versions(root, "0.2.0-beta.1")
            self.assertEqual(updated, ["package.json", "manifest.json"])

            pkg = json.loads((root / "package.json").read_text(encoding="utf-8"))
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(pkg["version"], "0.2.0-beta.1")
            self.assertEqual(manifest["version"], "0.2.0")
            self.assertEqual(manifest["version_name"], "0.2.0-beta.1")
            self.assertEqual(extract_version_from_file(root / "manifest.json"), "0.2.0-beta.1")

    def test_sync_safari_info_plist_and_ignore_excluded_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(json.dumps({"name": "ext", "version": "0.1.0"}), encoding="utf-8")

            safari_plist = root / "macos" / "Extension" / "Info.plist"
            safari_plist.parent.mkdir(parents=True)
            plist_template = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                "<plist version=\"1.0\">\n"
                "<dict>\n"
                "\t<key>CFBundleShortVersionString</key>\n"
                "\t<string>0.1.0</string>\n"
                "</dict>\n"
                "</plist>\n"
            )
            safari_plist.write_text(plist_template, encoding="utf-8")

            ignored_nm = root / "node_modules" / "pkg" / "Info.plist"
            ignored_nm.parent.mkdir(parents=True)
            ignored_nm.write_text(plist_template, encoding="utf-8")

            ignored_git = root / ".git" / "Info.plist"
            ignored_git.parent.mkdir(parents=True)
            ignored_git.write_text(plist_template, encoding="utf-8")

            updated = sync_extension_manifest_versions(root, "0.2.0-beta.1")
            self.assertEqual(updated, ["package.json", "macos/Extension/Info.plist"])

            self.assertIn("<string>0.2.0</string>", safari_plist.read_text(encoding="utf-8"))
            self.assertIn("<string>0.1.0</string>", ignored_nm.read_text(encoding="utf-8"))
            self.assertIn("<string>0.1.0</string>", ignored_git.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
