#!/usr/bin/env python3
"""Conservatively deduplicate, audit, and tabulate scholarly metadata JSON."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import re
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


VERSION = "1.0.0"
SOURCE_PRIORITY = {"crossref": 0, "openalex": 1, "semantic-scholar": 2}
IDENTITY_FIELDS = ("doi", "title", "authors", "year", "venue", "volume", "issue", "pages", "article_number")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def normalize_doi(value: Any) -> str | None:
    if not value:
        return None
    doi = str(value).strip().lower()
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi, flags=re.I)
    doi = doi.rstrip(".,;)")
    return doi if doi.startswith("10.") and "/" in doi else None


def normalize_text(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return re.sub(r"[^\w]+", "", text, flags=re.UNICODE)


def normalize_value(value: Any) -> str:
    if isinstance(value, list):
        return "|".join(normalize_text(v) for v in value)
    return normalize_text(value)


def title_similarity(left: Any, right: Any) -> float:
    a, b = normalize_text(left), normalize_text(right)
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def years_compatible(left: Any, right: Any) -> bool:
    if not left or not right:
        return True
    try:
        return abs(int(left) - int(right)) <= 1
    except (TypeError, ValueError):
        return str(left) == str(right)


def extract_records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [record for record in payload if isinstance(record, dict)]
    if not isinstance(payload, dict):
        return []
    for field in ("results", "records", "source_records"):
        value = payload.get(field)
        if isinstance(value, list):
            return [record for record in value if isinstance(record, dict)]
    if payload.get("title") or payload.get("doi"):
        return [payload]
    return []


def load_records(paths: list[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for name in paths:
        path = Path(name)
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        extracted = extract_records(payload)
        for record in extracted:
            cloned = dict(record)
            cloned.setdefault("_input_file", str(path.resolve()))
            records.append(cloned)
    return records


def same_work(candidate: dict[str, Any], merged: dict[str, Any], threshold: float) -> bool:
    current = merged["canonical"]
    candidate_doi = normalize_doi(candidate.get("doi"))
    current_doi = normalize_doi(current.get("doi"))
    if candidate_doi and current_doi:
        return candidate_doi == current_doi
    if not years_compatible(candidate.get("year"), current.get("year")):
        return False
    return title_similarity(candidate.get("title"), current.get("title")) >= threshold


def empty(value: Any) -> bool:
    return value is None or value == "" or value == [] or value == {}


def add_conflict(
    conflicts: dict[str, dict[str, Any]], field: str, source: str, value: Any
) -> None:
    if empty(value):
        return
    conflicts.setdefault(field, {})[source] = value


def merge_record(group: dict[str, Any], record: dict[str, Any]) -> None:
    source = str(record.get("source") or "unknown")
    canonical = group["canonical"]
    canonical_source = str(canonical.get("source") or "unknown")
    group["source_records"].append(record)
    group["sources"].add(source)
    if record.get("record_id"):
        group["record_ids"].add(f"{source}:{record['record_id']}")

    all_fields = set(canonical) | set(record)
    ignored = {"source", "record_id", "retrieved_at", "evidence_role", "_input_file", "_merge", "source_records"}
    for field in all_fields - ignored:
        incoming = record.get(field)
        existing = canonical.get(field)
        if empty(existing) and not empty(incoming):
            canonical[field] = incoming
            continue
        if empty(incoming) or normalize_value(existing) == normalize_value(incoming):
            continue
        add_conflict(group["conflicts"], field, canonical_source, existing)
        add_conflict(group["conflicts"], field, source, incoming)
        if SOURCE_PRIORITY.get(source, 99) < SOURCE_PRIORITY.get(canonical_source, 99):
            canonical[field] = incoming
            canonical_source = source


def new_group(record: dict[str, Any]) -> dict[str, Any]:
    source = str(record.get("source") or "unknown")
    record_id = f"{source}:{record.get('record_id')}" if record.get("record_id") else None
    return {
        "canonical": dict(record),
        "source_records": [record],
        "sources": {source},
        "record_ids": {record_id} if record_id else set(),
        "conflicts": {},
    }


def dedupe_records(records: list[dict[str, Any]], threshold: float = 0.97) -> list[dict[str, Any]]:
    ordered = sorted(records, key=lambda r: SOURCE_PRIORITY.get(str(r.get("source")), 99))
    groups: list[dict[str, Any]] = []
    for record in ordered:
        match = next((group for group in groups if same_work(record, group, threshold)), None)
        if match is None:
            groups.append(new_group(record))
        else:
            merge_record(match, record)

    output: list[dict[str, Any]] = []
    for group in groups:
        canonical = dict(group["canonical"])
        canonical.pop("_input_file", None)
        canonical["doi"] = normalize_doi(canonical.get("doi"))
        canonical["_merge"] = {
            "source_count": len(group["sources"]),
            "sources": sorted(group["sources"]),
            "record_ids": sorted(group["record_ids"]),
            "conflicts": group["conflicts"],
            "rule": "exact DOI, otherwise normalized-title similarity with compatible year",
        }
        canonical["source_records"] = group["source_records"]
        output.append(canonical)
    return output


def write_json(payload: Any, output: str | None) -> None:
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote {path.resolve()}", file=sys.stderr)
    else:
        print(rendered)


def command_dedupe(args: argparse.Namespace) -> int:
    records = load_records(args.inputs)
    deduped = dedupe_records(records, args.title_threshold)
    payload = {
        "schema_version": 1,
        "tool": f"records_tool.py/{VERSION}",
        "generated_at": utc_now(),
        "operation": "dedupe",
        "inputs": [str(Path(p).resolve()) for p in args.inputs],
        "input_record_count": len(records),
        "deduped_record_count": len(deduped),
        "title_threshold": args.title_threshold,
        "records": deduped,
        "notice": "Merges are conservative metadata heuristics, not final bibliographic verification.",
    }
    write_json(payload, args.output)
    return 0


def audit_record(record: dict[str, Any]) -> dict[str, Any]:
    merge = record.get("_merge") or {}
    critical_missing = [
        field for field in ("title", "authors", "year", "venue", "doi", "official_url") if empty(record.get(field))
    ]
    publication_missing: list[str] = []
    if empty(record.get("volume")):
        publication_missing.append("volume")
    if empty(record.get("issue")):
        publication_missing.append("issue")
    if empty(record.get("pages")) and empty(record.get("article_number")):
        publication_missing.append("pages_or_article_number")
    source_count = int(merge.get("source_count") or (1 if record.get("source") else 0))
    conflicts = merge.get("conflicts") or {}
    if record.get("doi") and source_count >= 2 and not conflicts.get("doi"):
        verification_hint = "metadata-crosschecked; official-page inspection still required"
    elif source_count >= 1:
        verification_hint = "partial metadata evidence"
    else:
        verification_hint = "unverified"
    return {
        "title": record.get("title"),
        "doi": record.get("doi"),
        "sources": merge.get("sources") or [record.get("source")],
        "source_count": source_count,
        "critical_missing": critical_missing,
        "publication_missing": publication_missing,
        "conflicts": conflicts,
        "verification_hint": verification_hint,
    }


def command_audit(args: argparse.Namespace) -> int:
    records = load_records(args.inputs)
    findings = [audit_record(record) for record in records]
    payload = {
        "schema_version": 1,
        "tool": f"records_tool.py/{VERSION}",
        "generated_at": utc_now(),
        "operation": "audit",
        "record_count": len(findings),
        "summary": {
            "with_critical_missing": sum(bool(item["critical_missing"]) for item in findings),
            "with_publication_missing": sum(bool(item["publication_missing"]) for item in findings),
            "with_conflicts": sum(bool(item["conflicts"]) for item in findings),
            "with_two_or_more_sources": sum(item["source_count"] >= 2 for item in findings),
        },
        "findings": findings,
    }
    write_json(payload, args.output)
    return 1 if any(item["critical_missing"] or item["conflicts"] for item in findings) else 0


MATRIX_FIELDS = [
    "paper",
    "authors",
    "online_year",
    "issue_year",
    "journal",
    "doi",
    "official_url",
    "verification",
    "access_level",
    "attack",
    "attack_onset",
    "uav_involvement",
    "detection_level",
    "inputs",
    "features",
    "method",
    "supervision",
    "dataset",
    "attack_generation",
    "real_experiment",
    "hardware",
    "data_split",
    "baselines",
    "metrics",
    "main_result",
    "result_location",
    "detection_delay",
    "realtime",
    "mitigation_recovery",
    "code_data",
    "claimed_contribution",
    "actual_contribution",
    "limitations",
    "relevance",
    "evidence_notes",
]


def matrix_row(record: dict[str, Any]) -> dict[str, Any]:
    merge = record.get("_merge") or {}
    source_count = int(merge.get("source_count") or (1 if record.get("source") else 0))
    if record.get("doi") and source_count >= 2:
        verification = "metadata-crosschecked; official page pending"
    else:
        verification = "partial/unverified"
    conflicts = merge.get("conflicts") or {}
    notes = []
    if conflicts:
        notes.append("metadata conflicts: " + ", ".join(sorted(conflicts)))
    notes.append("sources: " + ", ".join(merge.get("sources") or [str(record.get("source") or "unknown")]))
    return {
        "paper": record.get("title") or "",
        "authors": "; ".join(record.get("authors") or []),
        "online_year": "",
        "issue_year": record.get("year") or "",
        "journal": record.get("venue") or "",
        "doi": record.get("doi") or "",
        "official_url": record.get("official_url") or "",
        "verification": verification,
        "access_level": "UV",
        "evidence_notes": "; ".join(notes),
    }


def command_matrix(args: argparse.Namespace) -> int:
    records = load_records(args.inputs)
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=MATRIX_FIELDS, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        row = {field: "" for field in MATRIX_FIELDS}
        row.update(matrix_row(record))
        writer.writerow(row)
    rendered = buffer.getvalue()
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8-sig", newline="")
        print(f"Wrote {path.resolve()}", file=sys.stderr)
    else:
        sys.stdout.write(rendered)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Deduplicate, audit, and tabulate scholarly metadata JSON.")
    parser.add_argument("--version", action="version", version=VERSION)
    subparsers = parser.add_subparsers(dest="command", required=True)

    dedupe = subparsers.add_parser("dedupe", help="Merge exact-DOI and conservative title/year duplicates.")
    dedupe.add_argument("inputs", nargs="+")
    dedupe.add_argument("--title-threshold", type=float, default=0.97)
    dedupe.add_argument("--output")
    dedupe.set_defaults(func=command_dedupe)

    audit = subparsers.add_parser("audit", help="Report missing fields, conflicts, and source counts.")
    audit.add_argument("inputs", nargs="+")
    audit.add_argument("--output")
    audit.set_defaults(func=command_audit)

    matrix = subparsers.add_parser("matrix", help="Create a UTF-8 CSV literature-matrix scaffold.")
    matrix.add_argument("inputs", nargs="+")
    matrix.add_argument("--output")
    matrix.set_defaults(func=command_matrix)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if hasattr(args, "title_threshold") and not 0.8 <= args.title_threshold <= 1.0:
        print("--title-threshold must be between 0.8 and 1.0", file=sys.stderr)
        return 2
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())

