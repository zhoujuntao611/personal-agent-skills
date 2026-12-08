"""Isolated rollback and crash-recovery tests; real installations are untouched."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent))
import restore_bootstrap as restore
from bootstrap_local import junction


class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="skill-restore-test-")
        self.base = Path(self.temporary.name)
        self.root, self.codex, self.user = (self.base / name for name in ("repo", "codex", "user"))
        self.patches = [patch.object(restore, "ROOT", self.root), patch.object(restore, "CODEX", self.codex), patch.object(restore, "USER", self.user)]
        for item in self.patches:
            item.start()
        self.backup = self.root / "backups" / "bootstrap-test"
        self.backup.mkdir(parents=True)
        (self.root / "state").mkdir()
        (self.codex / "skills").mkdir(parents=True)
        self.config = self.codex / "config.toml"
        self.config.write_bytes(b"after migration\n")
        self.saved_config = self.backup / "config.toml"
        self.saved_config.write_bytes(b"before migration\n")
        self.rows = []
        for name, category, compat in [("write-demo", "global", True), ("jupyter-notebook", "research", False), ("archive-demo", "archive", False)]:
            canonical = self.root / "skills" / category / name
            canonical.mkdir(parents=True)
            (canonical / "SKILL.md").write_text(f"---\nname: {name}\ndescription: An isolated test.\n---\nPreserved content.\n", encoding="utf8")
            (canonical / "scripts").mkdir()
            (canonical / "scripts" / "helper.py").write_text("Never execute this test payload.\n", encoding="utf8")
            saved = self.backup / "originals" / name
            shutil.copytree(canonical, saved)
            original = self.codex / "skills" / name
            if compat:
                junction(original, canonical)
            row = {"original_path": str(original), "backup_path": str(saved), "canonical_path": str(canonical),
                   "tree_sha256": restore.tree_hash(canonical), "phase": "migrated", "compatibility_link": compat}
            self.rows.append(row)
        notebook = self.codex / "skills" / "jupyter-notebook"
        notebook.mkdir()
        scripts = self.root / "skills/research/jupyter-notebook/scripts"
        junction(notebook / "scripts", scripts)
        self.project = self.base / "project/.agents/skills/jupyter-notebook"
        self.project.parent.mkdir(parents=True)
        junction(self.project, scripts.parent)
        self.transaction = {"schema_version": 1, "kind": "bootstrap", "backup_root": str(self.backup), "status": "complete",
            "config": {"path": str(self.config), "backup": str(self.saved_config),
                       "sha256_before": restore.digest(self.saved_config), "sha256_after": restore.digest(self.config)},
            "skills": self.rows, "incomplete_archives": [],
            "project_links": [{"path": str(self.project), "target": str(scripts.parent), "tree_sha256": self.rows[1]["tree_sha256"]}],
            "compatibility_shims": [{"path": str(notebook), "child": "scripts", "target": str(scripts)}]}
        self.manifest = self.root / "state/bootstrap-test.json"
        self.manifest.write_text(json.dumps(self.transaction), encoding="utf8")
        self.restore_state = self.root / "state/restored-bootstrap-test"

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temporary.cleanup()

    def run_restore(self, apply=False):
        output = io.StringIO()
        arguments = ["--manifest", str(self.manifest)] + (["--apply"] if apply else [])
        with contextlib.redirect_stdout(output):
            restore.main(arguments)
        return output.getvalue()

    def interrupt_after(self, kind):
        original_execute = restore.execute
        triggered = False
        def interrupted(context, step):
            nonlocal triggered
            original_execute(context, step)
            if step["kind"] == kind and not triggered:
                triggered = True
                raise OSError("Simulated interruption after filesystem action, before done journal update")
        with patch.object(restore, "execute", side_effect=interrupted):
            with self.assertRaisesRegex(OSError, "Simulated interruption"):
                self.run_restore(True)
        self.assertTrue(triggered)

    def assert_restored(self):
        self.assertEqual(self.config.read_bytes(), self.saved_config.read_bytes())
        for row in self.rows:
            self.assertEqual(restore.tree_hash(Path(row["original_path"])), row["tree_sha256"])
            self.assertEqual(restore.tree_hash(Path(row["canonical_path"])), row["tree_sha256"])
        journal = json.loads((self.restore_state / "restore-journal.json").read_text("utf8"))
        self.assertEqual(journal["status"], "complete")
        self.assertTrue(all(step["status"] == "done" for step in journal["steps"]))
        self.assertTrue(restore.is_link(self.restore_state / "jupyter-helper-shim-0/scripts"))
        self.assertFalse(restore.exists(self.project))

    def test_preview_has_no_filesystem_side_effects(self):
        before = self.manifest.read_bytes(), self.config.read_bytes()
        self.run_restore()
        self.assertEqual(before, (self.manifest.read_bytes(), self.config.read_bytes()))
        self.assertFalse(self.restore_state.exists())
        self.assertTrue(restore.is_link(self.project))

    def test_complete_restore_retains_canonical_and_is_repeatable(self):
        self.run_restore(True)
        self.assert_restored()
        self.run_restore(True)
        self.assert_restored()

    def test_resume_after_junction_removed_before_done_flush(self):
        self.interrupt_after("link")
        self.assertFalse(restore.exists(self.project))
        self.run_restore(True)
        self.assert_restored()

    def test_resume_after_original_moved_and_backup_disappeared(self):
        self.interrupt_after("original")
        self.assertFalse(Path(self.rows[0]["backup_path"]).exists())
        self.assertTrue(Path(self.rows[0]["original_path"]).is_dir())
        self.run_restore(True)
        self.assert_restored()

    def test_resume_after_helper_shim_preserved(self):
        self.interrupt_after("shim")
        self.assertTrue(restore.is_link(self.restore_state / "jupyter-helper-shim-0/scripts"))
        self.run_restore(True)
        self.assert_restored()

    def test_resume_after_config_restored_before_done_flush(self):
        self.interrupt_after("config")
        self.assertEqual(self.config.read_bytes(), self.saved_config.read_bytes())
        self.run_restore(True)
        self.assert_restored()

    def test_resume_after_manifest_marked_restored(self):
        self.interrupt_after("finish")
        self.run_restore(True)
        self.assert_restored()

    def test_unknown_existing_restore_directory_is_refused(self):
        self.restore_state.mkdir()
        (self.restore_state / "own.txt").write_text("Do not overwrite", encoding="utf8")
        with self.assertRaisesRegex(RuntimeError, "valid journal"):
            self.run_restore(True)
        self.assertEqual((self.restore_state / "own.txt").read_text("utf8"), "Do not overwrite")
        self.assertTrue(restore.is_link(self.project))

    def test_new_project_content_after_interruption_is_not_overwritten(self):
        self.interrupt_after("link")
        self.project.mkdir()
        sentinel = self.project / "own.txt"
        sentinel.write_text("New custom content", encoding="utf8")
        with self.assertRaisesRegex(RuntimeError, "New content"):
            self.run_restore(True)
        self.assertEqual(sentinel.read_text("utf8"), "New custom content")
        self.assertTrue(Path(self.rows[0]["backup_path"]).exists())

    def test_partial_cross_volume_copy_is_refused_and_both_sides_retained(self):
        self.interrupt_after("shim")
        journal_path = self.restore_state / "restore-journal.json"
        journal = json.loads(journal_path.read_text("utf8"))
        next(step for step in journal["steps"] if step["id"] == "restore-0")["status"] = "running"
        journal_path.write_text(json.dumps(journal), encoding="utf8")
        partial = Path(self.rows[0]["original_path"])
        partial.mkdir()
        (partial / "partial.txt").write_text("Partial copy", encoding="utf8")
        with self.assertRaisesRegex(RuntimeError, "incomplete copy"):
            self.run_restore(True)
        self.assertEqual((partial / "partial.txt").read_text("utf8"), "Partial copy")
        self.assertEqual(restore.tree_hash(Path(self.rows[0]["backup_path"])), self.rows[0]["tree_sha256"])

    def test_unknown_config_edit_is_rejected_before_writes(self):
        self.config.write_bytes(b"My new configuration\n")
        with self.assertRaises(RuntimeError):
            self.run_restore(True)
        self.assertEqual(self.config.read_bytes(), b"My new configuration\n")
        self.assertFalse(self.restore_state.exists())
        self.assertTrue(restore.is_link(self.project))


if __name__ == "__main__":
    unittest.main(verbosity=2)
