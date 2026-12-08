#!/usr/bin/env python3
"""Deploy registered, existing personal skills without overwriting installations.

No skill code, network downloads, package installers, or model calls are run.
All write commands require --apply. Registry paths are relative to the repository.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import uuid


SCHEMA = "personal-agent-skills-deployment/v1"
CATEGORIES = {"global", "research", "product", "archive"}
FORBIDDEN = {".system", "plugins", "skills-cursor"}
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}\Z")


class ManagementError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ManagementError(message)


def inside(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & 0x400
    )


def no_link_ancestors(path, stop=None):
    """Reject existing symlinks/reparse points in a destination path."""
    current = path
    while True:
        if current.exists() or current.is_symlink():
            require(not linked(current), f"Linked path is not a writable root: {current}")
        if current == stop or current == current.parent:
            return
        current = current.parent


def regular_files(root, allow_root_link=False):
    require(root.is_dir(), f"Skill directory is missing: {root}")
    require(allow_root_link or not linked(root), f"Linked skill source is refused: {root}")
    files = []
    def visit(directory):
        for entry in directory.iterdir():
            if entry.name in {".git", "__pycache__"} or entry.name.endswith(".pyc"):
                continue
            require(not linked(entry), f"Nested links/reparse points are refused: {entry}")
            if entry.is_dir():
                visit(entry)
            else:
                require(stat.S_ISREG(entry.stat().st_mode), f"Not a regular file: {entry}")
                files.append(entry)
    visit(root)
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hash(root, allow_root_link=False):
    """SHA256 of sorted UTF-8 'relative/POSIX/path\\0file_sha256\\n' records."""
    digest = hashlib.sha256()
    for path in regular_files(root, allow_root_link):
        digest.update((path.relative_to(root).as_posix() + "\0" + file_hash(path) + "\n").encode("utf-8"))
    return digest.hexdigest()


def required_frontmatter(path):
    """Validate required simple YAML string fields; leave optional metadata untouched."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    require(lines and lines[0].strip() == "---", f"Missing YAML frontmatter: {path}")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    require(end is not None, f"Unclosed YAML frontmatter: {path}")
    values = {}
    for i in range(1, end):
        match = re.match(r"^(name|description):\s*(.*)$", lines[i])
        if not match:
            continue
        key, value = match.groups()
        require(key not in values, f"Duplicate YAML {key}: {path}")
        if value in {">", ">-", ">+", "|", "|-", "|+"}:
            continuation = []
            for line in lines[i + 1:end]:
                if line and not line[0].isspace():
                    break
                continuation.append(line.strip())
            value = " ".join(continuation).strip()
        elif value.startswith('"'):
            try:
                value = json.loads(value)
            except (ValueError, TypeError) as error:
                raise ManagementError(f"Unsupported quoted YAML {key}: {path}: {error}")
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        require(isinstance(value, str) and value and value.lower() not in {"null", "~", "true", "false"},
                f"Missing/non-string YAML {key}: {path}")
        values[key] = value
    require(set(values) == {"name", "description"}, f"YAML name and description are required: {path}")
    return values


def load_registry(repo):
    registry = repo / "registry" / "managed-skills.json"
    require(registry.is_file(), f"Registry is missing: {registry}")
    data = json.loads(registry.read_text(encoding="utf-8-sig"))
    require(data.get("schema_version") == 1 and isinstance(data.get("skills"), list), "Unsupported registry schema")
    names, identifiers = set(), set()
    packages = []
    for entry in data["skills"]:
        for key in ("id", "name", "category", "relative_path", "original_path", "sha256", "tree_sha256", "redistribution"):
            require(isinstance(entry.get(key), str) and entry[key], f"Registry entry requires string {key}")
        require(SAFE_NAME.fullmatch(entry["name"]), f"Unsafe skill name: {entry['name']}")
        require(entry["name"].casefold() not in names, f"Duplicate registered name: {entry['name']}")
        require(entry["id"] not in identifiers, f"Duplicate registered id: {entry['id']}")
        names.add(entry["name"].casefold())
        identifiers.add(entry["id"])
        require(entry["category"] in CATEGORIES, f"Unknown category: {entry['category']}")
        require(entry["redistribution"] in {"personal-only", "license-required", "permitted"}, "Unknown redistribution status")
        relative = PurePosixPath(entry["relative_path"])
        require(not relative.is_absolute() and ".." not in relative.parts and "\\" not in entry["relative_path"] and ":" not in entry["relative_path"],
                f"Source path escapes repository: {entry['relative_path']}")
        require(relative.parts and relative.parts[:2] == ("skills", entry["category"]), f"Source category/path mismatch: {relative}")
        source = repo.joinpath(*relative.parts)
        require(inside(source.resolve(), repo) and source.resolve() != repo, f"Source path escapes repository: {source}")
        no_link_ancestors(source, repo)
        require(not (set(p.casefold() for p in source.parts) & FORBIDDEN), f"System/plugin source is refused: {source}")
        package = dict(entry)
        package["source"] = source
        packages.append(package)
    return packages


def validate_package(package):
    source = package["source"]
    metadata = required_frontmatter(source / "SKILL.md")
    require(metadata["name"] == package["name"], f"Registry/SKILL.md name mismatch: {source}")
    require(file_hash(source / "SKILL.md") == package["sha256"], f"SKILL.md hash mismatch: {source}")
    require(tree_hash(source) == package["tree_sha256"], f"Full tree hash mismatch: {source}")


def target_root(args, repo):
    home = Path.home().absolute()
    if args.profile == "global":
        require(args.project is None, "Global deployment does not accept --project")
        root = Path(args.skills_root).absolute() if args.skills_root else home / ".agents" / "skills"
    else:
        require(args.project, "Research/product deployment requires --project")
        project = Path(args.project).absolute()
        require(project.is_dir(), f"Project directory is missing: {project}")
        require(project.resolve() != home.resolve(), "Research/product skills cannot be deployed to the user home")
        root = project / ".agents" / "skills"
        require(not args.skills_root or Path(args.skills_root).absolute() == root,
                "Research/product --skills-root must equal PROJECT/.agents/skills")
        global_roots = [home / ".agents" / "skills", home / ".codex" / "skills"]
        if os.environ.get("CODEX_HOME"):
            global_roots.append(Path(os.environ["CODEX_HOME"]) / "skills")
        require(all(root.resolve() != p.resolve() for p in global_roots), "Research/product scope cannot use a global skills root")
    require(not (set(p.casefold() for p in root.parts) & FORBIDDEN), f"System/plugin target is refused: {root}")
    resolved = root.resolve()
    require(not inside(resolved, repo) and not inside(repo, resolved), "Source repository and deployment root overlap")
    no_link_ancestors(root)
    return root


def refuse_other_global_entry(name, root):
    """Do not create a second discoverable global entry in another user root."""
    homes = [Path.home().absolute()]
    if os.environ.get("USERPROFILE"):
        homes.append(Path(os.environ["USERPROFILE"]).absolute())
    roots = [home / suffix / "skills" for home in homes for suffix in (".agents", ".codex")]
    if os.environ.get("CODEX_HOME"):
        roots.append(Path(os.environ["CODEX_HOME"]).absolute() / "skills")
    visited = set()
    for other in roots:
        canonical = other.resolve()
        if canonical == root.resolve() or canonical in visited:
            continue
        visited.add(canonical)
        if other.is_dir():
            for entry in other.iterdir():
                if entry.name.casefold() == name.casefold():
                    raise ManagementError(
                        f"Global skill {name} already has an entry at {entry}; refusing a duplicate global entry. "
                        f"Use --skills-root {other} to inspect/reuse its original root."
                    )


def plan_deployment(args, repo):
    root = target_root(args, repo)
    packages = [p for p in load_registry(repo) if p["category"] == args.profile]
    require(packages, f"No registered skills for profile {args.profile}")
    planned = []
    for package in packages:
        validate_package(package)
        target = root / package["name"]
        if root.is_dir():
            require(not any(p.name.casefold() == package["name"].casefold() and p.name != package["name"] for p in root.iterdir()),
                    f"Existing differently cased skill name conflicts: {target}")
        status = "create"
        if target.exists() or target.is_symlink():
            if linked(target):
                require(target.resolve() == package["source"].resolve(), f"Existing target links elsewhere: {target}")
            require(target.is_dir() and tree_hash(target, allow_root_link=True) == package["tree_sha256"],
                    f"Existing skill differs; refusing to overwrite: {target}")
            status = "skip-identical"
        elif args.profile == "global":
            refuse_other_global_entry(package["name"], root)
        planned.append({"name": package["name"], "id": package["id"], "category": package["category"],
                        "source": str(package["source"]), "target": str(target), "status": status,
                        "tree_sha256": package["tree_sha256"], "mode": args.mode,
                        "redistribution": package["redistribution"]})
    return root, planned


def make_junction(source, target):
    require(os.name == "nt", "Junction mode requires Windows; use --mode copy")
    executable = shutil.which("powershell") or shutil.which("pwsh")
    require(executable, "PowerShell is required for junction mode")
    script = "$ErrorActionPreference='Stop'; New-Item -ItemType Junction -Path $env:PERSONAL_SKILLS_TARGET -Value $env:PERSONAL_SKILLS_SOURCE | Out-Null"
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    environment = dict(os.environ, PERSONAL_SKILLS_TARGET=str(target), PERSONAL_SKILLS_SOURCE=str(source))
    subprocess.run([executable, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded], env=environment,
                   check=True, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def make_link(source, target):
    """Use a Windows junction or a POSIX directory symlink to the local clone."""
    if os.name == "nt":
        make_junction(source, target)
    else:
        target.symlink_to(source, target_is_directory=True)


def write_json(path, data):
    temporary = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def deploy(args, repo):
    root, planned = plan_deployment(args, repo)
    if args.command == "plan" or not args.apply:
        return {"dry_run": True, "profile": args.profile, "skills_root": str(root), "skills": planned}
    no_link_ancestors(repo / "state", repo)
    state = repo / "state"
    state.mkdir(exist_ok=True)
    identifier = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:10]
    manifest_path = state / (identifier + ".json")
    manifest = {"schema": SCHEMA, "id": identifier, "profile": args.profile, "skills_root": str(root),
                "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "status": "in-progress", "entries": []}
    write_json(manifest_path, manifest)
    try:
        root.mkdir(parents=True, exist_ok=True)
        for entry in planned:
            if entry["status"] == "skip-identical":
                continue
            source, target = Path(entry["source"]), Path(entry["target"])
            no_link_ancestors(root)
            require(not target.exists() and not target.is_symlink(), f"Target appeared during deployment: {target}")
            if args.profile == "global":
                refuse_other_global_entry(entry["name"], root)
            require(tree_hash(source) == entry["tree_sha256"], f"Source changed during deployment: {source}")
            journal_entry = dict(entry, status="creating")
            manifest["entries"].append(journal_entry)
            write_json(manifest_path, manifest)
            if args.mode == "junction":
                make_junction(source, target)
            elif args.mode == "link":
                make_link(source, target)
            else:
                shutil.copytree(source, target, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
            require(tree_hash(target, allow_root_link=True) == entry["tree_sha256"], f"Deployed tree hash mismatch: {target}")
            journal_entry["status"] = "deployed"
            write_json(manifest_path, manifest)
        manifest["status"] = "complete"
        write_json(manifest_path, manifest)
    except Exception as error:
        manifest["status"] = "incomplete"
        manifest["error"] = str(error)
        write_json(manifest_path, manifest)
        raise ManagementError(f"Deployment stopped; existing content retained. Manifest: {manifest_path}; {error}") from error
    return {"dry_run": False, "manifest": str(manifest_path), "skills": planned}


def restore(args, repo):
    require(args.manifest, "restore requires --manifest")
    manifest_path = Path(args.manifest).absolute()
    require(inside(manifest_path.resolve(), (repo / "state").resolve()), "Restore manifest must be under repository/state")
    no_link_ancestors(manifest_path, repo)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(manifest.get("schema") == SCHEMA, "Not a deployment manifest")
    require(SAFE_NAME.fullmatch(manifest.get("id", "")), "Unsafe manifest id")
    root = Path(manifest["skills_root"]).absolute()
    require(not (set(p.casefold() for p in root.parts) & FORBIDDEN), "System/plugin restore target is refused")
    require(not inside(root.resolve(), repo) and not inside(repo, root.resolve()), "Restore target overlaps repository")
    no_link_ancestors(root)
    destination_root = repo / "state" / "restored" / manifest["id"]
    no_link_ancestors(destination_root, repo)
    planned, seen = [], set()
    for entry in manifest["entries"]:
        if entry.get("status") == "restored":
            continue
        name = entry["name"]
        require(SAFE_NAME.fullmatch(name) and name.casefold() not in seen, "Invalid/duplicate restore skill name")
        seen.add(name.casefold())
        target = Path(entry["target"]).absolute()
        require(target == root / name, f"Restore target is outside the recorded skills root: {target}")
        require(target.exists(), f"Deployed target is missing: {target}")
        if linked(target):
            require(entry["mode"] in {"junction", "link"} and target.resolve() == Path(entry["source"]).resolve(),
                    f"Deployed target link changed: {target}")
        require(tree_hash(target, allow_root_link=True) == entry["tree_sha256"], f"Skill was modified; restore refused: {target}")
        destination = destination_root / name
        require(not destination.exists() and not destination.is_symlink(), f"Restore destination already exists: {destination}")
        planned.append({"target": str(target), "destination": str(destination), "entry": entry})
    if args.apply:
        destination_root.mkdir(parents=True, exist_ok=True)
        for item in planned:
            target, destination = Path(item["target"]), Path(item["destination"])
            no_link_ancestors(root)
            no_link_ancestors(destination.parent, repo)
            require(tree_hash(target, allow_root_link=True) == item["entry"]["tree_sha256"], f"Target changed during restore: {target}")
            # os.rename preserves junctions without following them. Across volumes it
            # fails safely. Regular trees can be moved with verified contents intact.
            if linked(target):
                os.rename(target, destination)
            else:
                shutil.move(str(target), str(destination))
            require(tree_hash(destination, allow_root_link=True) == item["entry"]["tree_sha256"], f"Restored hash mismatch: {destination}")
            item["entry"]["status"] = "restored"
            item["entry"]["restored_to"] = str(destination)
            write_json(manifest_path, manifest)
        manifest["status"] = "restored"
        write_json(manifest_path, manifest)
    return {"dry_run": not args.apply, "manifest": str(manifest_path),
            "moves": [{k: v for k, v in p.items() if k != "entry"} for p in planned]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="plan", choices=("plan", "deploy", "verify", "restore"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--profile", choices=("global", "research", "product"), default="global")
    parser.add_argument("--project")
    parser.add_argument("--skills-root")
    parser.add_argument("--mode", choices=("copy", "junction", "link"), default="copy")
    parser.add_argument("--manifest")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        repo = args.repo.resolve(strict=True)
        if args.command == "verify":
            packages = load_registry(repo)
            for package in packages:
                validate_package(package)
            result = {"verified": len(packages), "checks": ["required-frontmatter", "entrypoint-sha256", "full-tree-sha256", "no-source-links"],
                      "limitation": "Static package verification does not prove business/tool invocation."}
        elif args.command == "restore":
            result = restore(args, repo)
        else:
            result = deploy(args, repo)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ManagementError, OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
