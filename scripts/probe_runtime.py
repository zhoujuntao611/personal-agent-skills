"""Read-only Codex app-server skills discovery probe (no model turn or skill execution)."""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import queue
import shutil
import subprocess
import sys
import threading
import time


DEFAULT_CWDS = [
    "D:/02_个人生活/个人档案/求职材料",
    "D:/01_学习科研/科研项目/GNSS实验与论文/ion投稿",
    "D:/01_学习科研/科研项目/报告",
]


def probe(cwds, timeout=60):
    executable = shutil.which("codex")
    if not executable:
        raise RuntimeError("codex executable is unavailable")
    events = queue.Queue()
    stderr = []
    process = subprocess.Popen(
        [executable, "app-server", "--stdio"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
        cwd=cwds[0],
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    def collect_stdout():
        for line in process.stdout:
            try:
                events.put(json.loads(line))
            except json.JSONDecodeError:
                events.put({"unparsed_stdout": line.rstrip()})
    def collect_stderr():
        for line in process.stderr:
            stderr.append(line.rstrip())
    threading.Thread(target=collect_stdout, daemon=True).start()
    threading.Thread(target=collect_stderr, daemon=True).start()
    transcript = []
    def send(message):
        process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        process.stdin.flush()
    def response(identifier):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                event = events.get(timeout=min(1, max(.01, end-time.monotonic())))
            except queue.Empty:
                if process.poll() is not None:
                    raise RuntimeError(f"app-server exited: {process.returncode}; stderr={stderr[-10:]}")
                continue
            transcript.append(event)
            if event.get("id") == identifier and ("result" in event or "error" in event):
                return event
            if "id" in event and "method" in event:
                # This probe never grants approvals or starts interactive workflows.
                send({"id": event["id"], "error": {"code": -32601, "message": "Read-only skills probe does not handle server requests"}})
        raise TimeoutError(f"Timed out waiting for response {identifier}; stderr={stderr[-10:]}")
    try:
        send({"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "personal-skills-readonly-audit", "title": "Personal Skills Read-only Audit", "version": "1.0.0"},
            "capabilities": {"experimentalApi": True, "requestAttestation": False, "explicitGatewayOauth": True}
        }})
        initialized = response(1)
        if "error" in initialized:
            raise RuntimeError(f"Initialize failed: {initialized['error']}")
        send({"method": "initialized", "params": {}})
        send({"id": 2, "method": "skills/list", "params": {"cwds": cwds, "forceReload": True}})
        skills = response(2)
        return {"probe": "skills/list", "cwds": cwds, "codex": executable,
                "initialize": initialized, "skills_response": skills, "transcript": transcript, "stderr": stderr}
    finally:
        if process.stdin:
            process.stdin.close()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=5)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cwd", action="append", dest="cwds")
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()
    result = probe(args.cwds or DEFAULT_CWDS, args.timeout)
    output = pathlib.Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    response_data = result["skills_response"]
    if "error" in response_data:
        print(json.dumps(response_data, ensure_ascii=False))
        return 1
    for item in response_data.get("result", {}).get("data", []):
        summary = {"cwd": item["cwd"], "skills": len(item["skills"]),
                   "enabled": sum(s["enabled"] for s in item["skills"]),
                   "disabled": sum(not s["enabled"] for s in item["skills"]),
                   "errors": item["errors"]}
        print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
