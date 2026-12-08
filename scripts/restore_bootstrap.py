"""Resume-safe rollback of a local bootstrap; preview unless --apply is given.

Only verified junction entries are removed. Original directories are moved home;
canonical payloads, preserved helper shims and retired links are retained.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, shutil, stat, sys, uuid
from bootstrap_local import tree_hash, digest, ROOT, CODEX, USER

SCHEMA = "personal-agent-skills-bootstrap-restore/v1"

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def exists(path):
    return os.path.lexists(path)

def is_link(path):
    if not exists(path):
        return False
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)

def ordinary_parents(path, stop=None):
    while True:
        require(not is_link(path), f"Unsafe linked parent: {path}")
        if path == stop or path == path.parent:
            return
        path = path.parent

def checked_tree(path, expected):
    require(path.is_dir() and not is_link(path), f"Expected ordinary directory: {path}")
    require(all(not is_link(p) for p in path.rglob("*")), f"Nested link in payload: {path}")
    require(tree_hash(path) == expected, f"Changed content or incomplete copy: {path}")

def atomic_json(path, value):
    temporary = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    os.replace(temporary, path)

def fingerprint(tx):
    stable = {k: v for k, v in tx.items() if k != "restored"}
    return hashlib.sha256(json.dumps(stable, sort_keys=True, ensure_ascii=False).encode("utf8")).hexdigest()

def valid_shim(path, step):
    child = path / "scripts"
    return (path.is_dir() and not is_link(path) and {p.name for p in path.iterdir()} == {"scripts"}
            and is_link(child) and child.resolve() == pathlib.Path(step["target"]).resolve())

def prepare(manifest):
    manifest = manifest.absolute()
    require(manifest.resolve().is_relative_to((ROOT / "state").resolve()), "Manifest must be under repository/state")
    ordinary_parents(manifest, ROOT)
    tx = json.loads(manifest.read_text("utf8"))
    backup = pathlib.Path(tx["backup_root"]).absolute()
    require(tx.get("kind") == "bootstrap" and backup.resolve().is_relative_to((ROOT / "backups").resolve()), "Invalid bootstrap backup")
    ordinary_parents(backup, ROOT)
    config, saved_config = pathlib.Path(tx["config"]["path"]).absolute(), pathlib.Path(tx["config"]["backup"]).absolute()
    require(config == (CODEX / "config.toml").absolute() and saved_config.resolve().is_relative_to(backup.resolve()), "Invalid config path")
    ordinary_parents(config)
    ordinary_parents(saved_config, ROOT)
    require(digest(saved_config) == tx["config"]["sha256_before"], "Backup config changed")
    state = ROOT / "state" / ("restored-" + manifest.stem)
    ordinary_parents(state, ROOT)
    steps = [{"id": "save-config", "kind": "snapshot", "source": str(config), "destination": str(state / "config.after.toml")}]
    originals = {}
    for i, entry in enumerate(tx.get("skills", []) + tx.get("incomplete_archives", [])):
        original, saved, canonical = (pathlib.Path(entry[k]).absolute() for k in ("original_path", "backup_path", "canonical_path"))
        require(original.parent in ((CODEX / "skills").absolute(), (USER / ".agents/skills").absolute()), "Unsafe original path")
        require(saved.resolve().is_relative_to(backup.resolve()) and canonical.resolve().is_relative_to((ROOT / "skills").resolve()), "Unsafe backup/canonical path")
        require(str(original) not in originals, "Duplicate original path")
        ordinary_parents(original.parent)
        ordinary_parents(saved.parent, ROOT)
        ordinary_parents(canonical, ROOT)
        checked_tree(canonical, entry["tree_sha256"])
        originals[str(original)] = {"id": f"restore-{i}", "kind": "original", "source": str(saved), "destination": str(original),
            "canonical": str(canonical), "tree_sha256": entry["tree_sha256"], "phase": entry.get("phase"), "compat": bool(entry.get("compatibility_link"))}
    for i, entry in enumerate(tx.get("project_links", [])):
        path, target = pathlib.Path(entry["path"]).absolute(), pathlib.Path(entry["target"]).absolute()
        require(path.parent.name == "skills" and path.parent.parent.name == ".agents" and target.resolve().is_relative_to((ROOT / "skills/research").resolve()), "Unsafe project link")
        ordinary_parents(path.parent)
        ordinary_parents(target, ROOT)
        checked_tree(target, entry["tree_sha256"])
        steps.append({"id": f"project-{i}", "kind": "link", "path": str(path), "target": str(target), "tree_sha256": entry["tree_sha256"]})
    for i, step in enumerate(originals.values()):
        if step["compat"]:
            steps.append({"id": f"compat-{i}", "kind": "link", "path": step["destination"], "target": step["canonical"],
                          "tree_sha256": step["tree_sha256"], "restore_id": step["id"]})
    for i, entry in enumerate(tx.get("compatibility_shims", [])):
        path, target = pathlib.Path(entry["path"]).absolute(), pathlib.Path(entry["target"]).absolute()
        require(path == (CODEX / "skills/jupyter-notebook").absolute() and entry["child"] == "scripts"
                and target.resolve() == (ROOT / "skills/research/jupyter-notebook/scripts").resolve() and str(path) in originals, "Unsafe shim")
        steps.append({"id": f"shim-{i}", "kind": "shim", "source": str(path), "destination": str(state / f"jupyter-helper-shim-{i}"),
                      "target": str(target), "restore_id": originals[str(path)]["id"]})
    steps.extend(originals.values())
    steps += [{"id": "config", "kind": "config", "source": str(saved_config), "destination": str(config)},
              {"id": "finish", "kind": "finish"}]
    journal_path, journal = state / "restore-journal.json", None
    if exists(state):
        require(state.is_dir() and journal_path.is_file() and not is_link(journal_path), "Existing restore directory has no valid journal")
        journal = json.loads(journal_path.read_text("utf8"))
        require(journal.get("schema") == SCHEMA and journal.get("manifest") == str(manifest.resolve())
                and journal.get("fingerprint") == fingerprint(tx) and journal.get("status") in {"in-progress", "complete"}, "Journal belongs to another/changed transaction")
        records = journal.get("steps", [])
        require(len(records) == len(steps), "Journal plan changed")
        for expected, recorded in zip(steps, records):
            require({k: v for k, v in recorded.items() if k != "status"} == expected
                    and recorded.get("status") in {"pending", "running", "done"}, "Journal step changed")
    else:
        require(not tx.get("restored"), "Already restored without a matching journal")
    return {"manifest": manifest, "tx": tx, "state": state, "journal_path": journal_path, "journal": journal,
            "steps": steps, "by_id": {s["id"]: s for s in steps}, "before": tx["config"]["sha256_before"],
            "after": tx["config"].get("sha256_after", tx["config"]["sha256_before"])}

def progress(context, identifier):
    if context["journal"]:
        return next(s["status"] for s in context["journal"]["steps"] if s["id"] == identifier)
    return "pending"

def original_done(context, identifier):
    if progress(context, identifier) not in {"running", "done"}:
        return False
    step = context["by_id"][identifier]
    path = pathlib.Path(step["destination"])
    if not path.is_dir() or is_link(path):
        return False
    checked_tree(path, step["tree_sha256"])
    return True

def inspect(context, step):
    state, kind = progress(context, step["id"]), step["kind"]
    if kind == "snapshot":
        destination = pathlib.Path(step["destination"])
        if exists(destination):
            require(destination.is_file() and not is_link(destination) and digest(destination) == context["after"], "Saved post-migration config changed")
            return "done"
        require(state != "done" and digest(pathlib.Path(step["source"])) == context["after"], "Post-migration config snapshot missing")
    elif kind == "link":
        path, target = pathlib.Path(step["path"]), pathlib.Path(step["target"])
        if is_link(path):
            require(state != "done" and path.resolve() == target.resolve(), f"Junction changed: {path}")
            checked_tree(target, step["tree_sha256"])
        elif not exists(path):
            require(state in {"running", "done"}, f"Link missing without this journal recording removal: {path}")
            return "done"
        else:
            require(step.get("restore_id") and original_done(context, step["restore_id"]), f"New content occupies link path: {path}")
            return "done"
    elif kind == "shim":
        source, destination = pathlib.Path(step["source"]), pathlib.Path(step["destination"])
        if exists(destination):
            require(state in {"running", "done"} and valid_shim(destination, step), "Preserved helper shim changed")
            require(not exists(source) or original_done(context, step["restore_id"]), "Both shim paths occupied")
            return "done"
        require(state != "done" and valid_shim(source, step), "Helper shim changed/lost")
    elif kind == "original":
        saved, destination = pathlib.Path(step["source"]), pathlib.Path(step["destination"])
        checked_tree(pathlib.Path(step["canonical"]), step["tree_sha256"])
        if exists(saved):
            checked_tree(saved, step["tree_sha256"])
        if exists(destination):
            if is_link(destination):
                require(step["compat"] and destination.resolve() == pathlib.Path(step["canonical"]).resolve(), f"Different link occupies original: {destination}")
            elif any(s["kind"] == "shim" and s["source"] == str(destination) and valid_shim(destination, s) for s in context["steps"]):
                pass
            else:
                checked_tree(destination, step["tree_sha256"])
                require(state in {"running", "done"} or (step["phase"] == "copied" and not exists(saved)), f"Original occupied without matching restore step: {destination}")
                return "done"
        require(exists(saved) and state != "done", f"Original backup missing: {saved}")
    elif kind == "config":
        checksum = digest(pathlib.Path(step["destination"]))
        if checksum == context["before"]:
            require(context["before"] == context["after"] or state in {"running", "done"}, "Config restored outside this journal")
            return "done"
        require(checksum == context["after"] and state != "done", "Config edited after migration/rollback; refusing overwrite")
    elif kind == "finish":
        if context["tx"].get("restored"):
            require(state in {"running", "done"}, "Restored flag changed outside this journal")
            return "done"
        require(state != "done", "Finished journal disagrees with transaction")
    return "run"

def execute(context, step):
    kind = step["kind"]
    if kind == "snapshot":
        shutil.copy2(step["source"], step["destination"])
    elif kind == "link":
        path = pathlib.Path(step["path"])
        require(is_link(path) and path.resolve() == pathlib.Path(step["target"]).resolve(), "Junction changed during rollback")
        if path.is_symlink():
            path.unlink()
        else:
            os.rmdir(path)  # Removes the junction entry itself, never its target.
    elif kind == "shim":
        require(not exists(step["destination"]), "Shim destination appeared")
        os.rename(step["source"], step["destination"])
    elif kind == "original":
        destination = pathlib.Path(step["destination"])
        require(not exists(destination), f"Original target appeared: {destination}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(step["source"], step["destination"])
        checked_tree(destination, step["tree_sha256"])
    elif kind == "config":
        destination = pathlib.Path(step["destination"])
        temporary = destination.with_name(destination.name + ".restore-" + uuid.uuid4().hex)
        shutil.copy2(step["source"], temporary)
        require(digest(destination) == context["after"], "Config changed during rollback")
        os.replace(temporary, destination)
    elif kind == "finish":
        context["tx"]["restored"] = True
        atomic_json(context["manifest"], context["tx"])

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    context = prepare(pathlib.Path(args.manifest))
    decisions = {s["id"]: inspect(context, s) for s in context["steps"]}  # Full preflight before writes.
    print(json.dumps({"preview": not args.apply, "resuming": context["journal"] is not None,
                      "journal": str(context["journal_path"]), "steps_remaining": sum(v == "run" for v in decisions.values())}, ensure_ascii=False))
    if not args.apply:
        return
    if context["journal"] is None:
        context["state"].mkdir(exist_ok=False)
        context["journal"] = {"schema": SCHEMA, "manifest": str(context["manifest"].resolve()), "fingerprint": fingerprint(context["tx"]),
                              "status": "in-progress", "steps": [dict(s, status="pending") for s in context["steps"]]}
        atomic_json(context["journal_path"], context["journal"])
    for step, record in zip(context["steps"], context["journal"]["steps"]):
        if inspect(context, step) == "run":
            record["status"] = "running"
            atomic_json(context["journal_path"], context["journal"])
            execute(context, step)
            require(inspect(context, step) == "done", f"Step verification failed: {step['id']}")
        record["status"] = "done"
        atomic_json(context["journal_path"], context["journal"])
    context["journal"]["status"] = "complete"
    atomic_json(context["journal_path"], context["journal"])
    print("Original directories/config restored; canonical copies, helper shims and retired links retained.")

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf8")
    try:
        main()
    except (RuntimeError, OSError, ValueError, KeyError) as error:
        print(f"Restore refused/stopped; existing payloads retained: {error}", file=sys.stderr)
        raise SystemExit(1)
