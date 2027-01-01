import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main


class TestStopHookAndPromptAlignment(unittest.TestCase):
    def test_hook_scripts_lf_parity_between_spec_and_agents(self) -> None:
        for fname in ("spec_backlog_guard.py", "spec_stop_check.py"):
            b1 = (REPO_ROOT / "templates" / ".spec" / "hooks" / fname).read_bytes()
            b2 = (REPO_ROOT / "templates" / ".agents" / "hooks" / fname).read_bytes()
            self.assertEqual(b1, b2)
            self.assertNotIn(b"\r\n", b1)

    def test_stop_hook_anti_loop_and_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root), "--harness", "all"]), 0)

            # Romper tech-stack.md para forzar fallo de check
            (root / "docs" / "technical" / "tech-stack.md").write_text("# Sin frontmatter\n", encoding="utf-8")
            hook_script = root / ".spec" / "hooks" / "spec_stop_check.py"
            env = os.environ.copy()
            env["PYTHONPATH"] = str(CLI_DIR)

            p_agy = subprocess.run(
                [sys.executable, str(hook_script), "--format", "antigravity"],
                input=json.dumps({"cwd": str(root)}),
                cwd=str(root),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p_agy.returncode, 0)
            self.assertEqual(json.loads(p_agy.stdout)["decision"], "continue")

            # Guardia anti-bucle debe devolver {}
            p_loop = subprocess.run(
                [sys.executable, str(hook_script), "--format", "antigravity"],
                input=json.dumps({"cwd": str(root), "continuationActive": True}),
                cwd=str(root),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(json.loads(p_loop.stdout), {})

            p_grok = subprocess.run(
                [sys.executable, str(hook_script), "--format", "grok"],
                input=json.dumps({"cwd": str(root)}),
                cwd=str(root),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p_grok.returncode, 2)

    def test_prompts_skills_and_harnesses_aligned_to_12_steps(self) -> None:
        agents_md = (REPO_ROOT / "agent-prompts" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("12 Pasos", agents_md)
        self.assertIn("graphify update", agents_md)
        self.assertIn("Pre-Resolve", agents_md)
        for rel in (
            "harnesses/antigravity/rules/extension-spec.md",
            "harnesses/claude/CLAUDE.md",
            "harnesses/cursor/rules/extension-spec.mdc",
            "harnesses/windsurf/.windsurfrules",
        ):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("Pre-Resolve", txt, rel)
            self.assertIn("graphify update", txt, rel)


if __name__ == "__main__":
    unittest.main()
