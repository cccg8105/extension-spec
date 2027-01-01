import json
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.detector.ecosystem_detector import (
    ECOSYSTEM_PROFILES,
    detect_browsers,
    detect_project_ecosystem,
)


class TestEcosystemDetector(unittest.TestCase):
    def test_all_seven_profiles_registered(self) -> None:
        names = [p["ecosystem"] for p in ECOSYSTEM_PROFILES]
        self.assertEqual(
            names,
            [
                "wxt",
                "vite-crxjs",
                "plasmo",
                "extension-js",
                "webpack-webext",
                "esbuild-webext",
                "vanilla-mv3",
            ],
        )

    def test_detects_wxt_with_vue_and_contexts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "wxt.config.ts").write_text("export default {};", encoding="utf-8")
            (root / "package.json").write_text(
                json.dumps({"devDependencies": {"wxt": "^0.19.0", "vue": "^3.5.0"}}),
                encoding="utf-8",
            )
            (root / "src" / "entrypoints").mkdir(parents=True)
            (root / "src" / "entrypoints" / "background.ts").write_text("// bg", encoding="utf-8")
            (root / "src" / "entrypoints" / "sidepanel.ts").write_text("// sp", encoding="utf-8")

            profile = detect_project_ecosystem(root)
            self.assertEqual(profile["ecosystem"], "wxt")
            self.assertEqual(profile["ui_toolkit"], "vue")
            self.assertEqual(profile["project_state"], "scaffold")
            self.assertIn("background", profile["contexts"])
            self.assertIn("sidepanel", profile["contexts"])

    def test_detects_vanilla_mv3_and_empty_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_root = Path(tmp) / "empty"
            empty_root.mkdir()
            p_empty = detect_project_ecosystem(empty_root)
            self.assertEqual(p_empty["project_state"], "empty")

            vanilla_root = Path(tmp) / "vanilla"
            vanilla_root.mkdir()
            (vanilla_root / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Demo", "version": "1.0.0", "action": {}}),
                encoding="utf-8",
            )
            p_van = detect_project_ecosystem(vanilla_root)
            self.assertEqual(p_van["ecosystem"], "vanilla-mv3")
            self.assertEqual(p_van["ui_toolkit"], "vanilla")
            self.assertEqual(p_van["version_file"], "manifest.json")

    def test_detect_browsers_chromium_firefox_and_safari(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = {
                "devDependencies": {"wxt": "^0.19.0", "web-ext": "^8.0.0"},
                "scripts": {"safari": "xcrun safari-web-extension-converter dist/safari"},
            }
            (root / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
            (root / "manifest.json").write_text(
                json.dumps(
                    {
                        "manifest_version": 3,
                        "name": "Multi",
                        "version": "1.0.0",
                        "browser_specific_settings": {"gecko": {"id": "multi@example.com"}},
                    }
                ),
                encoding="utf-8",
            )

            self.assertEqual(detect_browsers(root, pkg), ["chromium", "firefox", "safari"])
            profile = detect_project_ecosystem(root)
            self.assertEqual(profile["browsers"], ["chromium", "firefox", "safari"])

    def test_detect_browsers_safari_via_info_plist_and_ignores_node_modules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(
                json.dumps({"manifest_version": 3, "name": "Demo", "version": "1.0.0"}),
                encoding="utf-8",
            )
            ignored = root / "node_modules" / "some-pkg"
            ignored.mkdir(parents=True)
            (ignored / "Info.plist").write_text("<plist><dict></dict></plist>", encoding="utf-8")

            self.assertEqual(detect_browsers(root, {}), ["chromium"])

            safari_dir = root / "safari" / "App"
            safari_dir.mkdir(parents=True)
            (safari_dir / "Info.plist").write_text("<plist><dict></dict></plist>", encoding="utf-8")

            self.assertEqual(detect_browsers(root, {}), ["chromium", "safari"])


if __name__ == "__main__":
    unittest.main()
