"""Isolated behavior tests; never write to real skill installations."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("skill_management", Path(__file__).with_name("manage.py"))
manage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(manage)


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="personal-skills-manager-test-")
        self.root = Path(self.temporary.name)
        self.fake_home = self.root / "fake-home"
        self.fake_home.mkdir()
        self.home_patch = patch.object(Path, "home", return_value=self.fake_home)
        self.home_patch.start()
        self.environment_patch = patch.dict(os.environ, {"USERPROFILE": str(self.fake_home)})
        self.environment_patch.start()
        self.codex_home = os.environ.pop("CODEX_HOME", None)
        self.repo = self.root / "repo"
        self.target = self.root / "isolated-user-skills"
        self.project = self.root / "project"
        self.project.mkdir()
        (self.repo / "registry").mkdir(parents=True)
        self.source = self.repo / "skills" / "global" / "example-skill"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text('---\nname: example-skill\ndescription: Example audit test skill.\n---\nPreserve this.\n', encoding="utf-8")
        (self.source / "helper.py").write_text("raise RuntimeError('This third-party script must never run')\n", encoding="utf-8")
        self.entry = {"id": "example", "name": "example-skill", "category": "global",
                      "relative_path": "skills/global/example-skill", "original_path": str(self.root / "original"),
                      "sha256": manage.file_hash(self.source / "SKILL.md"), "tree_sha256": manage.tree_hash(self.source),
                      "redistribution": "personal-only"}
        self.write_registry()

    def tearDown(self):
        self.home_patch.stop()
        self.environment_patch.stop()
        self.temporary.cleanup()

    def write_registry(self):
        (self.repo / "registry" / "managed-skills.json").write_text(json.dumps({"schema_version": 1, "skills": [self.entry]}), encoding="utf-8")

    def run_manager(self, command, *arguments, success=True):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = manage.main([command, "--repo", str(self.repo), *map(str, arguments)])
        self.assertEqual(code, 0 if success else 1, stderr.getvalue())
        return json.loads(stdout.getvalue() if success else stderr.getvalue())

    def deploy(self):
        return self.run_manager("deploy", "--skills-root", self.target, "--apply")

    def test_first_deploy_preserves_full_package_without_execution(self):
        result = self.deploy()
        self.assertEqual(manage.tree_hash(self.target / "example-skill"), self.entry["tree_sha256"])
        self.assertTrue(Path(result["manifest"]).is_file())

    def test_plan_and_deploy_default_are_read_only(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = manage.main(["--repo", str(self.repo), "--skills-root", str(self.target)])
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertTrue(json.loads(stdout.getvalue())["dry_run"])
        self.run_manager("plan", "--skills-root", self.target, "--apply")
        self.run_manager("deploy", "--skills-root", self.target)
        self.assertFalse(self.target.exists())
        self.assertFalse((self.repo / "state").exists())

    def test_repeat_deploy_skips_identical_package(self):
        self.deploy()
        result = self.deploy()
        self.assertEqual(result["skills"][0]["status"], "skip-identical")
        self.assertEqual(json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))["entries"], [])

    def test_existing_conflict_is_never_overwritten(self):
        destination = self.target / "example-skill"
        destination.mkdir(parents=True)
        sentinel = destination / "own.txt"
        sentinel.write_text("Keep custom work", encoding="utf-8")
        self.run_manager("deploy", "--skills-root", self.target, "--apply", success=False)
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "Keep custom work")
        self.assertFalse((destination / "SKILL.md").exists())

    def test_research_requires_project_and_cannot_use_user_home(self):
        self.run_manager("deploy", "--profile", "research", "--apply", success=False)
        self.run_manager("deploy", "--profile", "research", "--project", Path.home(), "--apply", success=False)
        self.run_manager("deploy", "--profile", "research", "--project", self.project, "--skills-root", self.target, "--apply", success=False)

    def test_source_escape_is_rejected(self):
        self.entry["relative_path"] = "../../outside"
        self.write_registry()
        self.run_manager("deploy", "--skills-root", self.target, "--apply", success=False)
        self.assertFalse(self.target.exists())

    def test_restore_moves_content_to_state_and_retains_bytes(self):
        manifest = self.deploy()["manifest"]
        dry_run = self.run_manager("restore", "--manifest", manifest)
        self.assertTrue((self.target / "example-skill").exists())
        self.assertTrue(dry_run["dry_run"])
        result = self.run_manager("restore", "--manifest", manifest, "--apply")
        restored = Path(result["moves"][0]["destination"])
        self.assertFalse((self.target / "example-skill").exists())
        self.assertEqual(manage.tree_hash(restored), self.entry["tree_sha256"])

    def test_modified_package_cannot_be_restored(self):
        manifest = self.deploy()["manifest"]
        sentinel = self.target / "example-skill" / "own.txt"
        sentinel.write_text("New custom work", encoding="utf-8")
        self.run_manager("restore", "--manifest", manifest, "--apply", success=False)
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "New custom work")

    def test_target_overlapping_repository_is_rejected(self):
        self.run_manager("deploy", "--skills-root", self.repo / "installed", "--apply", success=False)
        self.run_manager("deploy", "--skills-root", self.root, "--apply", success=False)

    def test_reference_script_change_is_detected(self):
        (self.source / "helper.py").write_text("changed", encoding="utf-8")
        self.run_manager("verify", success=False)

    def test_duplicate_name_is_rejected(self):
        data = {"schema_version": 1, "skills": [self.entry, dict(self.entry, id="different-id")]}
        (self.repo / "registry" / "managed-skills.json").write_text(json.dumps(data), encoding="utf-8")
        self.run_manager("verify", success=False)

    def test_nested_symlink_escape_is_rejected_when_supported(self):
        link = self.source / "escape"
        try:
            link.symlink_to(self.project, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                self.skipTest("Symlink creation privilege unavailable")
            manage.make_junction(self.project, link)
        try:
            self.run_manager("verify", success=False)
        finally:
            if os.name == "nt" and not link.is_symlink():
                os.rmdir(link)
            else:
                link.unlink()

    @unittest.skipUnless(os.name == "nt", "Windows junction mode")
    def test_junction_deploy_repeat_and_restore_preserve_source(self):
        result = self.run_manager("deploy", "--skills-root", self.target, "--mode", "junction", "--apply")
        destination = self.target / "example-skill"
        self.assertTrue(manage.linked(destination))
        repeated = self.run_manager("deploy", "--skills-root", self.target, "--mode", "junction", "--apply")
        self.assertEqual(repeated["skills"][0]["status"], "skip-identical")
        restored = self.run_manager("restore", "--manifest", result["manifest"], "--apply")
        restored_link = Path(restored["moves"][0]["destination"])
        self.assertTrue(self.source.exists())
        self.assertEqual(manage.tree_hash(self.source), self.entry["tree_sha256"])
        self.assertTrue(manage.linked(restored_link))
        os.rmdir(restored_link)

    def test_research_deploys_only_to_project_directory(self):
        research_source = self.repo / "skills" / "research" / self.entry["name"]
        research_source.parent.mkdir()
        self.source.rename(research_source)
        self.source = research_source
        self.entry["category"] = "research"
        self.entry["relative_path"] = "skills/research/example-skill"
        self.write_registry()
        result = self.run_manager("deploy", "--profile", "research", "--project", self.project, "--apply")
        self.assertEqual(Path(result["skills"][0]["target"]), self.project / ".agents" / "skills" / self.entry["name"])
        self.assertFalse(self.target.exists())

    def test_casefold_name_conflict_is_rejected(self):
        destination = self.target / "EXAMPLE-SKILL"
        destination.mkdir(parents=True)
        (destination / "own.txt").write_text("Keep custom case variant", encoding="utf-8")
        self.run_manager("deploy", "--skills-root", self.target, "--apply", success=False)
        self.assertTrue((destination / "own.txt").exists())

    def test_global_deployment_refuses_duplicate_across_user_roots(self):
        other_root = self.fake_home / ".codex" / "skills"
        other_root.mkdir(parents=True)
        import shutil
        shutil.copytree(self.source, other_root / self.entry["name"])
        result = self.run_manager("deploy", "--apply", success=False)
        self.assertIn("--skills-root", result["error"])
        self.assertFalse((self.fake_home / ".agents" / "skills").exists())
        reused = self.run_manager("deploy", "--skills-root", other_root, "--apply")
        self.assertEqual(reused["skills"][0]["status"], "skip-identical")

    def test_global_deployment_checks_custom_codex_home_root(self):
        other_root = self.root / "custom-codex-home" / "skills"
        (other_root / self.entry["name"]).mkdir(parents=True)
        with patch.dict(os.environ, {"CODEX_HOME": str(other_root.parent)}):
            self.run_manager("deploy", "--skills-root", self.target, "--apply", success=False)
        self.assertFalse(self.target.exists())

    def test_portable_link_reuses_source_and_can_be_restored(self):
        result = self.run_manager("deploy", "--skills-root", self.target, "--mode", "link", "--apply")
        destination = self.target / self.entry["name"]
        self.assertTrue(manage.linked(destination))
        self.assertEqual(destination.resolve(), self.source.resolve())
        repeated = self.run_manager("deploy", "--skills-root", self.target, "--mode", "link", "--apply")
        self.assertEqual(repeated["skills"][0]["status"], "skip-identical")
        restored = self.run_manager("restore", "--manifest", result["manifest"], "--apply")
        retained = Path(restored["moves"][0]["destination"])
        self.assertTrue(self.source.exists())
        self.assertEqual(retained.resolve(), self.source.resolve())
        if os.name == "nt":
            os.rmdir(retained)
        else:
            retained.unlink()

    def test_portable_link_refuses_an_existing_custom_skill(self):
        destination = self.target / self.entry["name"]
        destination.mkdir(parents=True)
        marker = destination / "custom.txt"
        marker.write_text("Keep my skill", encoding="utf8")
        self.run_manager("deploy", "--skills-root", self.target, "--mode", "link", "--apply", success=False)
        self.assertEqual(marker.read_text("utf8"), "Keep my skill")


if __name__ == "__main__":
    unittest.main(verbosity=2)
