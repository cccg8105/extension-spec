import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec import __version__
from extension_spec.__main__ import main
from extension_spec.detector.ecosystem_detector import ECOSYSTEM_PROFILES


class TestPackagingAndE2E(unittest.TestCase):
    def test_pilot_projects_pass_all_checks(self) -> None:
        for pilot_name in ("sample-wxt-extension", "sample-vanilla-mv3-extension"):
            pilot_dir = REPO_ROOT / "examples" / pilot_name
            self.assertTrue(pilot_dir.is_dir(), f"Missing pilot: {pilot_name}")
            rc = main(
                [
                    "check",
                    "--dir",
                    str(pilot_dir),
                    "--strict-tokens",
                    "--check-boundaries",
                    "--check-manifest",
                    "--check-bundles",
                    "--strict-backlog",
                    "--security",
                ]
            )
            self.assertEqual(rc, 0, f"Pilot {pilot_name} failed espec check")
            self.assertTrue((pilot_dir / "tests" / "e2e.spec.ts").is_file())

    def test_guides_and_readme_no_doc_drift(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(__version__, readme)

        guide04 = (REPO_ROOT / "guides" / "04-cli-harnesses-and-contracts.md").read_text(encoding="utf-8")
        for profile in ECOSYSTEM_PROFILES:
            self.assertIn(profile["ecosystem"], guide04)

        for subcmd in ("init", "update", "bootstrap", "req:new", "sync", "check", "resolve"):
            self.assertIn(f"espec {subcmd}", guide04)

        for guide_name in (
            "01-new-projects-greenfield.md",
            "02-existing-projects-brownfield.md",
            "03-daily-workflow-two-speeds.md",
            "04-cli-harnesses-and-contracts.md",
        ):
            self.assertTrue((REPO_ROOT / "guides" / guide_name).is_file())


if __name__ == "__main__":
    unittest.main()
