import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.validator.boundary_checker import (
    check_functional_boundaries,
    check_message_bus_contracts,
    check_permissions_cross_reference,
    check_source_boundaries,
    check_strict_tokens,
    check_xss_sinks,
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

    def test_permissions_cross_reference_positive_and_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "public").mkdir()
            (root / "src").mkdir()
            (root / "docs" / "technical").mkdir(parents=True)

            (root / "public" / "manifest.json").write_text(
                '{"manifest_version": 3, "permissions": ["tabs"], "host_permissions": ["https://api.example.com/*"]}',
                encoding="utf-8",
            )
            (root / "docs" / "technical" / "permissions-and-security.md").write_text(
                "---\nid: PERM-001\npermissions:\n  - tabs\nhost_permissions:\n  - https://api.example.com/*\n---\n",
                encoding="utf-8",
            )
            (root / "src" / "bg.ts").write_text(
                "chrome.tabs.query({ active: true });",
                encoding="utf-8",
            )
            self.assertEqual(check_permissions_cross_reference(root), [])

            (root / "public" / "manifest.json").write_text(
                '{"manifest_version": 3, "permissions": ["tabs", "storage"], "host_permissions": ["https://api.example.com/*", "https://cdn.example.com/*"]}',
                encoding="utf-8",
            )
            (root / "src" / "worker.ts").write_text(
                "chrome.scripting.executeScript({});\nchrome.alarms.create('a', {});",
                encoding="utf-8",
            )
            errs = check_permissions_cross_reference(root)
            self.assertEqual(len(errs), 4)

    def test_xss_sinks_positive_and_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "node_modules" / "pkg").mkdir(parents=True)

            (root / "src" / "safe.tsx").write_text(
                "const a = el.textContent;\nel.innerHTML = safeHtml; // extension-spec: ignore-xss\n",
                encoding="utf-8",
            )
            (root / "node_modules" / "pkg" / "lib.js").write_text(
                "el.innerHTML = x;\n",
                encoding="utf-8",
            )
            self.assertEqual(check_xss_sinks(root), [])

            (root / "src" / "unsafe.tsx").write_text(
                "\n".join(
                    [
                        "el.innerHTML = x;",
                        "el.outerHTML = x;",
                        "el.insertAdjacentHTML('beforeend', x);",
                        "document.write(x);",
                        "const c = <div dangerouslySetInnerHTML={{ __html: x }} />;",
                    ]
                ),
                encoding="utf-8",
            )
            errs = check_xss_sinks(root)
            self.assertEqual(len(errs), 5)

    def test_message_bus_contracts_positive_and_negative(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "docs" / "technical").mkdir(parents=True)

            (root / "docs" / "technical" / "extension-architecture.md").write_text(
                "---\nid: ARCH-001\nmessage_bus:\n  - message_type: PING\n    from: popup\n  - message_type: SYNC_DATA\n    from: content\n---\n",
                encoding="utf-8",
            )
            (root / "src" / "client.ts").write_text(
                "chrome.runtime.sendMessage({ type: 'PING' });\nif (message?.type === \"SYNC_DATA\") {}\n",
                encoding="utf-8",
            )
            self.assertEqual(check_message_bus_contracts(root), [])

            (root / "src" / "other.ts").write_text(
                "chrome.runtime.sendMessage({ payload: { id: 1 }, type: 'UNDECLARED_A' });\nif (message.type === 'UNDECLARED_B') {}\n",
                encoding="utf-8",
            )
            errs = check_message_bus_contracts(root)
            self.assertEqual(len(errs), 2)


if __name__ == "__main__":
    unittest.main()
