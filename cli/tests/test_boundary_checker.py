import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.validator.boundary_checker import (
    check_functional_boundaries,
    check_source_boundaries,
    check_strict_tokens,
)


class TestBoundaryChecker(unittest.TestCase):
    def test_detects_domain_chrome_api_and_worker_dom_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src" / "domain").mkdir(parents=True)
            (root / "src" / "entrypoints").mkdir(parents=True)
            (root / "src" / "domain" / "rules.ts").write_text(
                "export const x = () => chrome.storage.local.get('k');",
                encoding="utf-8",
            )
            (root / "src" / "entrypoints" / "background.ts").write_text(
                "document.querySelector('#app');",
                encoding="utf-8",
            )
            errs, _ = check_source_boundaries(root, domain_dir="src/domain")
            self.assertEqual(len(errs), 2)

    def test_detects_uf_uc_cross_contamination_and_strict_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "functional" / "user-flows").mkdir(parents=True)
            (root / "docs" / "functional" / "use-cases").mkdir(parents=True)
            (root / "docs" / "functional" / "user-flows" / "UF-UI-001.md").write_text(
                "---\nid: UF-UI-001\nsurface_target: injected-shadow-ui\nshadow_dom_isolated: false\n---\nUsa chrome.storage",
                encoding="utf-8",
            )
            (root / "docs" / "functional" / "use-cases" / "UC-DOM-001.md").write_text(
                "---\nid: UC-DOM-001\n---\nLlama document.querySelector",
                encoding="utf-8",
            )
            errs = check_functional_boundaries(root)
            self.assertEqual(len(errs), 3)

            (root / "src").mkdir()
            (root / "src" / "popup.css").write_text("body { color: #123456; }", encoding="utf-8")
            tok_errs = check_strict_tokens(root)
            self.assertEqual(len(tok_errs), 1)


if __name__ == "__main__":
    unittest.main()
