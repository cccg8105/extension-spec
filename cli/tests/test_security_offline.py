import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.security.secret_scanner import scan_secrets


class TestSecurityOffline(unittest.TestCase):
    def test_detects_real_secrets_and_ignores_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "config.ts").write_text(
                'export const k = "AIzaSyA12345678901234567890123456789012";\n'
                'export const p = "example_placeholder_key_value";\n'
                'export const ok = "sk-live-1234567890123456789012"; // extension-spec: ignore-secret\n',
                encoding="utf-8",
            )
            findings = scan_secrets(root)
            self.assertEqual(len(findings), 1)
            self.assertIn("Google API key", findings[0])


if __name__ == "__main__":
    unittest.main()
