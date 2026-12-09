#!/usr/bin/env python3
"""Explicit GitHub sync: status by default; clean fast-forward pulls; verified pushes.

No automatic commits, force pushes, dependency installation, or skill execution.
Use manage.py --mode link once on each device so a verified pull updates its links.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import manage


class SyncError(Exception):
    pass


def git(repo, *arguments, check=True):
    environment = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    result = subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True,
                            text=True, encoding="utf8", errors="replace", env=environment)
    if check and result.returncode:
        # Git URLs are validated before any network operation; never emit credentials.
        raise SyncError(result.stderr.strip() or result.stdout.strip() or f"git exited {result.returncode}")
    return result


def policy_for(repo):
    policy = json.loads((repo / "registry/sync-policy.json").read_text("utf-8-sig"))
    slug = policy.get("repository", "")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", slug):
        raise SyncError("Invalid GitHub repository policy")
    if policy.get("visibility") not in {"private", "public"} or policy.get("remote") != "origin" or policy.get("branch") != "main":
        raise SyncError("This tool expects the registered origin/main with public or private visibility")
    top = Path(git(repo, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if top != repo:
        raise SyncError("Use the repository root")
    remotes = git(repo, "remote", "get-url", "--all", "origin").stdout.splitlines()
    pushes = git(repo, "remote", "get-url", "--push", "--all", "origin").stdout.splitlines()
    allowed = {f"https://github.com/{slug}", f"https://github.com/{slug}.git",
               f"git@github.com:{slug}", f"git@github.com:{slug}.git"}
    if len(remotes) != 1 or len(pushes) != 1 or remotes[0] not in allowed or pushes[0] not in allowed:
        raise SyncError("Origin does not match the registered credential-free GitHub URL")
    return policy


def clean_main(repo):
    branch = git(repo, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if branch != "main":
        raise SyncError("Switch to main before syncing")
    if git(repo, "status", "--porcelain", "--untracked-files=all").stdout:
        raise SyncError("Working tree has changes. Review and commit them first; sync does not stash or overwrite work.")


def verify_packages(repo):
    packages = manage.load_registry(repo)
    for package in packages:
        manage.validate_package(package)
    return len(packages)


SECRET_PATTERNS = {
    "github-token": re.compile(rb"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|github_pat_[A-Za-z0-9_]{50,}"),
    "openai-key": re.compile(rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
    "private-key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}


def verify_outbound(repo):
    names = git(repo, "ls-files", "-z").stdout.split("\0")
    for name in filter(None, names):
        parts = Path(name).parts
        if parts[0] in {"backups", "evidence", "state"} or Path(name).name in {"auth.json", "config.toml", ".env"}:
            raise SyncError(f"Local-only file is tracked: {name}")
        payload = (repo / name).read_bytes()
        if b"\0" in payload:
            continue
        for kind, pattern in SECRET_PATTERNS.items():
            if pattern.search(payload):
                raise SyncError(f"Possible {kind} in {name}; contents were not printed")


def status(repo, policy):
    branch = git(repo, "branch", "--show-current").stdout.strip()
    changes = git(repo, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    count = git(repo, "rev-list", "--left-right", "--count", "HEAD...refs/remotes/origin/main", check=False)
    ahead, behind = map(int, count.stdout.split()) if count.returncode == 0 else (None, None)
    return {"repository": policy["repository"], "branch": branch, "changed_paths": len(changes),
            "ahead": ahead, "behind": behind, "remote_status": "local tracking ref; pull fetches fresh state"}


def run(command, repo):
    policy = policy_for(repo)
    if command == "status":
        return status(repo, policy)
    clean_main(repo)
    verified = verify_packages(repo)
    if command == "pull":
        git(repo, "fetch", "--no-tags", "origin", "main")
        upstream = git(repo, "rev-parse", "refs/remotes/origin/main").stdout.strip()
        head = git(repo, "rev-parse", "HEAD").stdout.strip()
        if head != upstream and git(repo, "merge-base", "--is-ancestor", head, upstream, check=False).returncode:
            raise SyncError("Local main has unpublished or diverging commits; nothing was merged. Review before pushing or merging manually.")
        git(repo, "merge", "--ff-only", "refs/remotes/origin/main")
        verified = verify_packages(repo)
    elif command == "push":
        verify_outbound(repo)
        # Git itself rejects a non-fast-forward push; no force or automatic merge.
        git(repo, "push", "origin", "HEAD:refs/heads/main")
    else:
        raise SyncError("Unknown sync command")
    return {"action": command, "verified_packages": verified,
            "head": git(repo, "rev-parse", "HEAD").stdout.strip(), **status(repo, policy)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="status", choices=("status", "pull", "push"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    try:
        result = run(args.command, args.repo.resolve(strict=True))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (SyncError, manage.ManagementError, OSError, ValueError, KeyError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf8")
    raise SystemExit(main())
