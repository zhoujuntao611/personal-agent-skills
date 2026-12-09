"""Real Git tests against a local bare repository; no GitHub or skill code runs."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import manage
import sync


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="personal-skills-sync-test-")
        self.root = Path(self.temporary.name).resolve()
        self.remote = self.root / "remote.git"
        self.repo = self.root / "device-a"
        self.peer = self.root / "device-b"
        self.environment = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                                GIT_AUTHOR_NAME="Sync test", GIT_AUTHOR_EMAIL="sync-test@localhost",
                                GIT_COMMITTER_NAME="Sync test", GIT_COMMITTER_EMAIL="sync-test@localhost")
        self.environment_patch = patch.dict(os.environ, self.environment)
        self.environment_patch.start()
        self.call(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.call(self.root, "init", "--initial-branch=main", str(self.repo))
        skill = self.repo / "skills/global/example-skill"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: example-skill\ndescription: Sync fixture.\n---\nA test fixture.\n", encoding="utf8")
        entry = {"id": "example-skill", "name": "example-skill", "category": "global",
                 "relative_path": "skills/global/example-skill", "original_path": str(self.root / "original"),
                 "sha256": manage.file_hash(skill / "SKILL.md"), "tree_sha256": manage.tree_hash(skill),
                 "redistribution": "personal-only"}
        (self.repo / "registry").mkdir()
        (self.repo / "registry/managed-skills.json").write_text(json.dumps({"schema_version": 1, "skills": [entry]}), encoding="utf8")
        (self.repo / "registry/sync-policy.json").write_text(json.dumps({"repository": "owner/personal-agent-skills", "visibility": "private", "remote": "origin", "branch": "main"}), encoding="utf8")
        (self.repo / ".gitattributes").write_text("* -text\n", encoding="utf8")
        self.call(self.repo, "add", ".")
        self.call(self.repo, "commit", "-m", "Initial fixture")
        self.call(self.repo, "remote", "add", "origin", str(self.remote))
        self.call(self.repo, "push", "-u", "origin", "main")
        self.call(self.root, "clone", str(self.remote), str(self.peer))
        self.policy_patch = patch.object(sync, "policy_for", return_value={"repository": "owner/personal-agent-skills"})
        self.policy_patch.start()

    def tearDown(self):
        self.policy_patch.stop()
        self.environment_patch.stop()
        self.temporary.cleanup()

    def call(self, repo, *arguments):
        return subprocess.run(["git", "-C", str(repo), *arguments], check=True, capture_output=True,
                              text=True, encoding="utf8", env=self.environment).stdout.strip()

    def commit_file(self, repo, name, text):
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf8")
        self.call(repo, "add", name)
        self.call(repo, "commit", "-m", "Fixture change")

    def test_status_does_not_change_repository(self):
        head = self.call(self.repo, "rev-parse", "HEAD")
        result = sync.run("status", self.repo)
        self.assertEqual(result["changed_paths"], 0)
        self.assertEqual(result["ahead"], 0)
        self.assertEqual(head, self.call(self.repo, "rev-parse", "HEAD"))

    def test_pull_fast_forwards_from_other_device(self):
        self.commit_file(self.peer, "README.md", "Change from device B")
        self.call(self.peer, "push", "origin", "main")
        result = sync.run("pull", self.repo)
        self.assertEqual((self.repo / "README.md").read_text("utf8"), "Change from device B")
        self.assertEqual(result["verified_packages"], 1)
        self.assertEqual(result["behind"], 0)

    def test_pull_refuses_local_uncommitted_work(self):
        marker = self.repo / "my-work.txt"
        marker.write_text("Keep this", encoding="utf8")
        with self.assertRaises(sync.SyncError):
            sync.run("pull", self.repo)
        self.assertEqual(marker.read_text("utf8"), "Keep this")

    def test_pull_refuses_divergence_without_moving_head(self):
        self.commit_file(self.repo, "a.txt", "Local commit")
        self.commit_file(self.peer, "b.txt", "Remote commit")
        self.call(self.peer, "push", "origin", "main")
        before = self.call(self.repo, "rev-parse", "HEAD")
        with self.assertRaises(sync.SyncError):
            sync.run("pull", self.repo)
        self.assertEqual(before, self.call(self.repo, "rev-parse", "HEAD"))
        self.assertTrue((self.repo / "a.txt").exists())
        self.assertFalse((self.repo / "b.txt").exists())

    def test_push_sends_committed_verified_tree(self):
        self.commit_file(self.repo, "README.md", "Reviewed edit")
        result = sync.run("push", self.repo)
        head = self.call(self.remote, "rev-parse", "refs/heads/main")
        self.assertEqual(result["head"], head)
        self.assertEqual(result["verified_packages"], 1)

    def test_push_refuses_unregistered_skill_changes(self):
        before = self.call(self.remote, "rev-parse", "refs/heads/main")
        self.commit_file(self.repo, "skills/global/example-skill/helper.py", "raise RuntimeError('Must never execute')")
        with self.assertRaises(manage.ManagementError):
            sync.run("push", self.repo)
        self.assertEqual(before, self.call(self.remote, "rev-parse", "refs/heads/main"))

    def test_push_refuses_local_only_files(self):
        self.commit_file(self.repo, "state/device.json", "{}")
        with self.assertRaises(sync.SyncError):
            sync.run("push", self.repo)

    def test_push_reports_secret_path_without_printing_secret(self):
        sample = "ghp_" + "a" * 36
        self.commit_file(self.repo, "accidental-key.txt", sample)
        with self.assertRaises(sync.SyncError) as error:
            sync.run("push", self.repo)
        self.assertNotIn(sample, str(error.exception))
        self.assertIn("accidental-key.txt", str(error.exception))

    def test_push_refuses_overwriting_new_remote_commits(self):
        self.commit_file(self.peer, "b.txt", "Device B")
        self.call(self.peer, "push", "origin", "main")
        self.commit_file(self.repo, "a.txt", "Device A")
        remote_head = self.call(self.remote, "rev-parse", "refs/heads/main")
        with self.assertRaises(sync.SyncError):
            sync.run("push", self.repo)
        self.assertEqual(remote_head, self.call(self.remote, "rev-parse", "refs/heads/main"))

    def test_policy_refuses_an_unexpected_remote_without_echoing_url(self):
        with self.assertRaises(sync.SyncError) as error:
            self.policy_patch.temp_original(self.repo)
        self.assertNotIn(str(self.remote), str(error.exception))

    def test_policy_accepts_public_and_private_for_expected_origin(self):
        self.call(self.repo, "remote", "set-url", "origin", "https://github.com/owner/personal-agent-skills.git")
        path = self.repo / "registry/sync-policy.json"
        policy = json.loads(path.read_text("utf8"))
        for visibility in ("public", "private"):
            policy["visibility"] = visibility
            path.write_text(json.dumps(policy), encoding="utf8")
            self.assertEqual(self.policy_patch.temp_original(self.repo)["visibility"], visibility)

    def test_policy_refuses_undeclared_visibility(self):
        path = self.repo / "registry/sync-policy.json"
        policy = json.loads(path.read_text("utf8"))
        policy["visibility"] = "internal"
        path.write_text(json.dumps(policy), encoding="utf8")
        with self.assertRaises(sync.SyncError):
            self.policy_patch.temp_original(self.repo)


if __name__ == "__main__":
    unittest.main(verbosity=2)
