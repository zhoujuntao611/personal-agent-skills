"""Check that the Work plugin bundles the registered research skill unchanged."""
import json
import re
from pathlib import Path

import manage


def main():
    root = Path(__file__).resolve().parents[1]
    package = next(p for p in manage.load_registry(root)
                   if p["id"] == "uav-gnss-paper-supervisor")
    manage.validate_package(package)
    catalog = json.loads((root / ".agents/plugins/marketplace.json").read_text("utf8"))
    entry, = catalog["plugins"]
    assert entry["name"] == "uav-gnss-supervisor"
    assert entry["policy"]["installation"] == "AVAILABLE"
    plugin = (root / entry["source"]["path"]).resolve()
    assert plugin.is_relative_to(root)
    native = json.loads((plugin / "plugin.json").read_text("utf8"))
    compatibility = json.loads((plugin / ".codex-plugin/plugin.json").read_text("utf8"))
    assert native["name"] == compatibility["name"] == entry["name"]
    assert native["version"] == compatibility["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", native["version"])
    assert native["license"] == compatibility["license"] == "CC-BY-NC-SA-4.0"
    bundled = plugin / "skills" / package["name"]
    assert {p.name for p in (plugin / "skills").iterdir()} == {package["name"]}
    original_files = {p.relative_to(package["source"]).as_posix(): p
                      for p in manage.regular_files(package["source"])}
    bundled_files = {p.relative_to(bundled).as_posix(): p
                     for p in manage.regular_files(bundled)}
    assert set(bundled_files) == set(original_files) | {"agents/openai.yaml"}
    assert all(manage.file_hash(path) == manage.file_hash(bundled_files[name])
               for name, path in original_files.items())
    assert (bundled / "agents/openai.yaml").read_text("utf8") == (
        "policy:\n  allow_implicit_invocation: false\n")
    assert not any(plugin.rglob("*.py"))
    assert not (plugin / "mcp.json").exists() and not (plugin / ".mcp.json").exists()
    assert not (plugin / "hooks").exists()
    print(json.dumps({"plugin": entry["name"], "version": native["version"],
                      "skills": 1, "original_files_identical": len(original_files),
                      "codex_implicit_invocation": False,
                      "limitation": "Package checks do not prove installation or use in ChatGPT Work."}))


if __name__ == "__main__":
    main()
