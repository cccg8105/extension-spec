import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.security.local_audit import run_security_audit
from extension_spec.security.secret_scanner import MAX_FILE_SIZE_BYTES, scan_secrets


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

    def test_scan_secrets_staged_only_respects_exclusions_and_size(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "src" / "staged.ts").write_text(
                'export const k = "AIzaSyA12345678901234567890123456789012";\n',
                encoding="utf-8",
            )
            (root / "src" / "unstaged.ts").write_text(
                'export const u = "AIzaSyB12345678901234567890123456789012";\n',
                encoding="utf-8",
            )
            (root / "node_modules" / "pkg" / "index.js").write_text(
                'export const nm = "AIzaSyC12345678901234567890123456789012";\n',
                encoding="utf-8",
            )
            (root / "src" / "huge.ts").write_text(
                'export const h = "AIzaSyD12345678901234567890123456789012";\n'
                + ("a" * (MAX_FILE_SIZE_BYTES + 10)),
                encoding="utf-8",
            )

            mock_proc = subprocess.CompletedProcess(
                args=["git", "diff", "--cached", "--name-only"],
                returncode=0,
                stdout="src/staged.ts\nnode_modules/pkg/index.js\nsrc/huge.ts\nsrc/deleted.ts\n",
                stderr="",
            )
            with patch(
                "extension_spec.security.secret_scanner.subprocess.run",
                return_value=mock_proc,
            ) as mock_run:
                findings = scan_secrets(root, staged_only=True)

            mock_run.assert_called_once()
            self.assertEqual(mock_run.call_args[0][0], ["git", "diff", "--cached", "--name-only"])
            self.assertEqual(len(findings), 1)
            self.assertIn("src/staged.ts", findings[0])

    def test_run_security_audit_pnpm_and_yarn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pnpm-lock.yaml").write_text("lockfileVersion: 9.0\n", encoding="utf-8")
            (root / "yarn.lock").write_text("# yarn lockfile v1\n", encoding="utf-8")

            def fake_which(name: str):
                return name if name in {"pnpm", "yarn"} else None

            def fake_run(cmd, **kwargs):
                if cmd[0] == "pnpm":
                    return subprocess.CompletedProcess(cmd, 1, "", "high vuln")
                if cmd[0] == "yarn":
                    return subprocess.CompletedProcess(cmd, 0, "", "")
                if cmd[:2] == ["git", "remote"]:
                    return subprocess.CompletedProcess(cmd, 1, "", "")
                raise AssertionError(f"Unexpected cmd: {cmd}")

            with (
                patch("extension_spec.security.local_audit.shutil.which", side_effect=fake_which),
                patch("extension_spec.security.local_audit.subprocess.run", side_effect=fake_run),
            ):
                result = run_security_audit(root, staged_only=False)

            self.assertTrue(any("pnpm audit" in w for w in result["warnings"]))
            self.assertTrue(any("yarn audit" in i for i in result["info"]))

    def test_run_security_audit_dependabot_missing_and_unauthenticated_gh(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote_proc = subprocess.CompletedProcess(
                ["git", "remote", "get-url", "origin"],
                0,
                "git@github.com:acme/my-ext.git\n",
                "",
            )

            with (
                patch("extension_spec.security.local_audit.shutil.which", return_value=None),
                patch("extension_spec.security.local_audit.subprocess.run", return_value=remote_proc),
            ):
                res_missing = run_security_audit(root)

            self.assertTrue(any("gh CLI no encontrado" in w for w in res_missing["warnings"]))

            def fake_run_unauth(cmd, **kwargs):
                if cmd[:2] == ["git", "remote"]:
                    return remote_proc
                if cmd[:2] == ["gh", "api"]:
                    return subprocess.CompletedProcess(cmd, 1, "", "HTTP 401: Unauthorized")
                raise AssertionError(f"Unexpected cmd: {cmd}")

            with (
                patch(
                    "extension_spec.security.local_audit.shutil.which",
                    side_effect=lambda name: "gh" if name == "gh" else None,
                ),
                patch("extension_spec.security.local_audit.subprocess.run", side_effect=fake_run_unauth),
            ):
                res_unauth = run_security_audit(root)

            self.assertTrue(any("Dependabot" in w for w in res_unauth["warnings"]))

    def test_run_security_audit_dependabot_open_alerts_and_clean(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote_proc = subprocess.CompletedProcess(
                ["git", "remote", "get-url", "origin"],
                0,
                "https://github.com/acme/my-ext.git\n",
                "",
            )
            alerts_payload = json.dumps(
                [
                    {"security_advisory": {"severity": "high"}},
                    {"security_advisory": {"severity": "low"}},
                    {"security_vulnerability": {"severity": "critical"}},
                ]
            )

            def fake_run_alerts(cmd, **kwargs):
                if cmd[:2] == ["git", "remote"]:
                    return remote_proc
                if cmd[:2] == ["gh", "api"]:
                    self.assertIn("repos/acme/my-ext/dependabot/alerts?state=open", cmd[2])
                    return subprocess.CompletedProcess(cmd, 0, alerts_payload, "")
                raise AssertionError(f"Unexpected cmd: {cmd}")

            with (
                patch(
                    "extension_spec.security.local_audit.shutil.which",
                    side_effect=lambda name: "gh" if name == "gh" else None,
                ),
                patch("extension_spec.security.local_audit.subprocess.run", side_effect=fake_run_alerts),
            ):
                res_alerts = run_security_audit(root)

            self.assertTrue(
                any("2 alerta(s) abierta(s) high/critical" in w for w in res_alerts["warnings"])
            )

            def fake_run_clean(cmd, **kwargs):
                if cmd[:2] == ["git", "remote"]:
                    return remote_proc
                if cmd[:2] == ["gh", "api"]:
                    return subprocess.CompletedProcess(cmd, 0, "[]", "")
                raise AssertionError(f"Unexpected cmd: {cmd}")

            with (
                patch(
                    "extension_spec.security.local_audit.shutil.which",
                    side_effect=lambda name: "gh" if name == "gh" else None,
                ),
                patch("extension_spec.security.local_audit.subprocess.run", side_effect=fake_run_clean),
            ):
                res_clean = run_security_audit(root)

            self.assertTrue(
                any("Dependabot sin alertas abiertas high/critical" in i for i in res_clean["info"])
            )


if __name__ == "__main__":
    unittest.main()
