import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main


class TestPreToolUseHook(unittest.TestCase):
    def _run_guard_hook(self, root: Path, fmt: str, target: str) -> subprocess.CompletedProcess:
        hook_script = root / ".spec" / "hooks" / "spec_backlog_guard.py"
        payload = json.dumps(
            {
                "cwd": str(root),
                "toolCall": {"args": {"TargetFile": target}},
            }
        )
        env = os.environ.copy()
        env["PYTHONPATH"] = str(CLI_DIR)
        return subprocess.run(
            [sys.executable, str(hook_script), "--format", fmt],
            input=payload,
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_pre_tool_use_formats_and_backlog_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root), "--harness", "all"]), 0)

            # Sin REQ-EXT-* debe bloquear en codigo fuente
            p_agy = self._run_guard_hook(root, "antigravity", "src/background.ts")
            self.assertEqual(p_agy.returncode, 0)
            self.assertEqual(json.loads(p_agy.stdout)["decision"], "deny")

            p_claude = self._run_guard_hook(root, "claude", "src/background.ts")
            self.assertEqual(json.loads(p_claude.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")

            p_cursor = self._run_guard_hook(root, "cursor", "src/background.ts")
            self.assertEqual(json.loads(p_cursor.stdout)["permission"], "deny")

            p_grok = self._run_guard_hook(root, "grok", "src/background.ts")
            self.assertEqual(p_grok.returncode, 2)

            # Docs siempre permitidos
            p_docs = self._run_guard_hook(root, "antigravity", "docs/technical/tech-stack.md")
            self.assertEqual(json.loads(p_docs.stdout)["decision"], "allow")

            # Con REQ-EXT-* activo permite edicion
            self.assertEqual(
                main(["req:new", "--dir", str(root), "--title", "Permitir edicion", "--target-version", "v0.2.0"]),
                0,
            )
            p_ok = self._run_guard_hook(root, "antigravity", "src/background.ts")
            self.assertEqual(json.loads(p_ok.stdout)["decision"], "allow")

    def test_pre_tool_use_context_boundary_enforcement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root), "--harness", "antigravity"]), 0)
            self.assertEqual(
                main(
                    [
                        "req:new",
                        "--dir",
                        str(root),
                        "--title",
                        "Solo popup UI",
                        "--scope",
                        "ui-surface",
                        "--target-version",
                        "v0.2.0",
                    ]
                ),
                0,
            )
            p_denied = self._run_guard_hook(root, "antigravity", "src/entrypoints/background.ts")
            self.assertEqual(json.loads(p_denied.stdout)["decision"], "deny")

            p_allowed = self._run_guard_hook(root, "antigravity", "src/entrypoints/popup.tsx")
            self.assertEqual(json.loads(p_allowed.stdout)["decision"], "allow")


if __name__ == "__main__":
    unittest.main()
