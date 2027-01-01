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
from extension_spec.commands.check_cmd import run_check
from extension_spec.commands.new_req_cmd import run_new_req
from extension_spec.commands.resolve_cmd import run_resolve
from extension_spec.commands.sync_index_cmd import run_sync


class TestPerFileAndPendingSync(unittest.TestCase):
    def test_per_file_and_multi_file_alias_with_auto_sync(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)

            rc1 = main(
                [
                    "req:new",
                    "--dir",
                    str(root),
                    "--title",
                    "Popup per-file item",
                    "--impact",
                    "MINOR",
                    "--target-version",
                    "v0.2.0",
                    "--per-file",
                ]
            )
            self.assertEqual(rc1, 0)

            rc2 = main(
                [
                    "req:new",
                    "--dir",
                    str(root),
                    "--title",
                    "Background alias item",
                    "--impact",
                    "PATCH",
                    "--target-version",
                    "v0.2.0",
                    "--multi-file",
                ]
            )
            self.assertEqual(rc2, 0)

            item1 = root / "docs" / "backlog" / "items" / "REQ-EXT-CORE-001.md"
            item2 = root / "docs" / "backlog" / "items" / "REQ-EXT-CORE-002.md"
            self.assertTrue(item1.is_file())
            self.assertTrue(item2.is_file())

            pending = (root / "docs" / "backlog" / "pending.md").read_text(encoding="utf-8")
            self.assertIn("<!-- SYNC:ITEMS:START -->", pending)
            self.assertIn("<!-- SYNC:ITEMS:END -->", pending)
            self.assertIn("[REQ-EXT-CORE-001](items/REQ-EXT-CORE-001.md)", pending)
            self.assertIn("[REQ-EXT-CORE-002](items/REQ-EXT-CORE-002.md)", pending)

    def test_backlog_mode_multi_file_fallback_when_per_file_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)
            cfg_path = root / ".spec" / "config.yaml"
            cfg_raw = cfg_path.read_text(encoding="utf-8")
            cfg_path.write_text(cfg_raw + "\nbacklog:\n  mode: multi-file\n", encoding="utf-8")

            self.assertEqual(run_new_req(root, title="Config fallback item", target_version="v0.2.0"), 0)
            self.assertTrue((root / "docs" / "backlog" / "items" / "REQ-EXT-CORE-001.md").is_file())

    def test_sync_items_milestone_grouping_semver_order_and_max_impact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)

            # Crear en orden inverso de SemVer y mezclar inline + per-file
            self.assertEqual(
                run_new_req(
                    root,
                    title="Major v0.10.0 feature",
                    impact="MAJOR",
                    target_version="v0.10.0",
                    per_file=True,
                ),
                0,
            )
            self.assertEqual(
                run_new_req(
                    root,
                    title="Patch v0.2.0 fix",
                    impact="PATCH",
                    target_version="v0.2.0",
                    per_file=False,
                ),
                0,
            )
            self.assertEqual(
                run_new_req(
                    root,
                    title="Minor v0.2.0 feature",
                    impact="MINOR",
                    target_version="v0.2.0",
                    per_file=True,
                ),
                0,
            )

            pending = (root / "docs" / "backlog" / "pending.md").read_text(encoding="utf-8")
            start_idx = pending.index("<!-- SYNC:ITEMS:START -->")
            end_idx = pending.index("<!-- SYNC:ITEMS:END -->")
            sync_block = pending[start_idx:end_idx]

            # SemVer ascending: v0.2.0 debe aparecer antes de v0.10.0
            pos_020 = sync_block.index("## Milestone v0.2.0")
            pos_0100 = sync_block.index("## Milestone v0.10.0")
            self.assertLess(pos_020, pos_0100)

            # Impacto maximo agregado por Milestone
            v020_section = sync_block[pos_020:pos_0100]
            v0100_section = sync_block[pos_0100:]
            self.assertIn("**Impacto Máximo Agregado (SemVer):** `MINOR`", v020_section)
            self.assertIn("**Impacto Máximo Agregado (SemVer):** `MAJOR`", v0100_section)

            # Preservar bloque inline fuera de SYNC:ITEMS
            outside_block = pending[end_idx:]
            self.assertIn("### REQ-EXT-CORE-002: Patch v0.2.0 fix", outside_block)

    def test_resolve_updates_pending_sync_items(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)
            self.assertEqual(
                run_new_req(root, title="Per-file one", impact="MINOR", target_version="v0.2.0", per_file=True),
                0,
            )
            self.assertEqual(
                run_new_req(root, title="Per-file two", impact="PATCH", target_version="v0.2.0", per_file=True),
                0,
            )

            self.assertEqual(run_resolve(root, "REQ-EXT-CORE-001"), 0)

            self.assertFalse((root / "docs" / "backlog" / "items" / "REQ-EXT-CORE-001.md").exists())
            pending = (root / "docs" / "backlog" / "pending.md").read_text(encoding="utf-8")
            self.assertNotIn("REQ-EXT-CORE-001", pending)
            self.assertIn("[REQ-EXT-CORE-002](items/REQ-EXT-CORE-002.md)", pending)

    def test_check_detects_out_of_sync_items(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(main(["init", "--dir", str(root)]), 0)

            # Crear archivo en items/ manualmente sin ejecutar sync
            item_path = root / "docs" / "backlog" / "items" / "REQ-EXT-CORE-099.md"
            item_path.parent.mkdir(parents=True, exist_ok=True)
            item_path.write_text(
                "## Milestone v0.2.0\n\n"
                "### REQ-EXT-CORE-099: Unsynced item\n"
                "- **Prioridad:** P2 | **Impacto:** PATCH | **Alcance:** ui-surface\n"
                "- **Versión Objetivo:** v0.2.0\n"
                "- **Contextos Afectados:** popup\n"
                "- **Referencias Funcionales:** `UC`: N/A | `UF`: N/A\n"
                "- **Referencias Técnicas:** `docs/technical/extension-architecture.md`\n\n"
                "- [ ] Verificado\n",
                encoding="utf-8",
            )

            buf_warn = io.StringIO()
            with redirect_stdout(buf_warn):
                rc_warn = run_check(root, strict_backlog=False)
            self.assertEqual(rc_warn, 0)
            self.assertIn("[WARN]", buf_warn.getvalue())
            self.assertIn("REQ-EXT-CORE-099", buf_warn.getvalue())

            buf_err = io.StringIO()
            with redirect_stdout(buf_err):
                rc_err = run_check(root, strict_backlog=True)
            self.assertEqual(rc_err, 1)
            self.assertIn("[ERROR]", buf_err.getvalue())
            self.assertIn("REQ-EXT-CORE-099", buf_err.getvalue())

            # Tras sync, check --strict-backlog pasa en verde
            self.assertEqual(run_sync(root), 0)
            self.assertEqual(run_check(root, strict_backlog=True), 0)


if __name__ == "__main__":
    unittest.main()
