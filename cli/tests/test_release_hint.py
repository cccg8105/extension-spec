import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

CLI_DIR = Path(__file__).resolve().parents[1]
if str(CLI_DIR) not in sys.path:
    sys.path.insert(0, str(CLI_DIR))

from extension_spec.__main__ import main
from extension_spec.commands.new_req_cmd import run_new_req
from extension_spec.commands.resolve_cmd import run_resolve


class TestReleaseHint(unittest.TestCase):
    def test_intermediate_item_in_milestone_prints_remaining_without_release_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)
            self.assertEqual(
                run_new_req(root, title="Primer item del hito", impact="MINOR", target_version="v0.2.0"),
                0,
            )
            self.assertEqual(
                run_new_req(root, title="Segundo item del hito", impact="PATCH", target_version="v0.2.0"),
                0,
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_resolve(root, "REQ-EXT-CORE-001")
            out = buf.getvalue()

            self.assertEqual(rc, 0)
            self.assertNotIn("[RELEASE-HINT]", out)
            self.assertIn(
                "[INFO] Quedan 1 requerimiento(s) activo(s) en v0.2.0 antes del corte de release.",
                out,
            )

    def test_final_item_in_milestone_without_bump_prints_release_hint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)
            self.assertEqual(
                run_new_req(root, title="Unico item del hito", impact="MINOR", target_version="v0.3.0"),
                0,
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_resolve(root, "REQ-EXT-CORE-001")
            out = buf.getvalue()

            self.assertEqual(rc, 0)
            self.assertIn("[RELEASE-HINT] Hito v0.3.0 listo para corte de release.", out)
            self.assertIn('1. git tag -a v0.3.0 -m "Release v0.3.0"', out)
            self.assertIn("2. git push origin main --follow-tags", out)
            self.assertIn("3. gh release create v0.3.0 --generate-notes", out)

    def test_resolve_with_bump_prints_release_hint_with_bumped_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)
            self.assertEqual(
                run_new_req(root, title="Item con bump explicito", impact="MINOR", target_version="v0.4.0"),
                0,
            )
            self.assertEqual(
                run_new_req(root, title="Item pendiente siguiente", impact="PATCH", target_version="v0.4.0"),
                0,
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = run_resolve(root, "REQ-EXT-CORE-001", bump="0.5.0")
            out = buf.getvalue()

            self.assertEqual(rc, 0)
            self.assertIn("[RELEASE-HINT] Hito v0.5.0 listo para corte de release.", out)
            self.assertIn('1. git tag -a v0.5.0 -m "Release v0.5.0"', out)
            self.assertIn("2. git push origin main --follow-tags", out)
            self.assertIn("3. gh release create v0.5.0 --generate-notes", out)


if __name__ == "__main__":
    unittest.main()
