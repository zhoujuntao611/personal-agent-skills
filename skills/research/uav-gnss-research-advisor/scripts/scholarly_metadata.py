#!/usr/bin/env python3
"""Search and cross-check scholarly metadata without third-party packages.

This helper queries Crossref, OpenAlex, and Semantic Scholar. It is a discovery
and metadata-normalization tool, not proof that a paper's full text or journal
requirements were inspected. Network/API failures are preserved in the output.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, unquote
from urllib.request import Request, urlopen


VERSION = "1.0.0"
DEFAULT_TIMEOUT = 30.0
DEFAULT_RETRIES = 3
PROVIDERS = ("crossref", "openalex", "semantic-scholar")


class ApiError(RuntimeError):
    """Raised when an API request cannot be completed."""


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def normalize_doi(value: str | None) -> str | None:
    if not value:
        return None
    doi = unquote(str(value)).strip()
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", doi, flags=re.I)
    doi = doi.strip().rstrip(".,;)").lower()
    return doi if doi.startswith("10.") and "/" in doi else None


def first(value: Any, default: Any = None) -> Any:
    if isinstance(value, list):
        return value[0] if value else default
    return value if value is not None else default


def strip_markup(value: str | None) -> str | None:
    if not value:
        return None
    text = re.sub(r"<[^>]+>", " ", str(value))
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    return text or None


def year_from_date_parts(value: Any) -> int | None:
    try:
        parts = value.get("date-parts", [])
        year = int(parts[0][0])
        return year if 1000 <= year <= 9999 else None
    except (AttributeError, IndexError, TypeError, ValueError):
        return None


def user_agent() -> str:
    mailto = os.getenv("CROSSREF_MAILTO", "").strip()
    contact = f"; mailto:{mailto}" if mailto else ""
    return f"uav-gnss-research-advisor/{VERSION} (scholarly metadata helper{contact})"


def http_json(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
) -> tuple[Any, str]:
    request_headers = {
        "Accept": "application/json",
        "User-Agent": user_agent(),
    }
    if headers:
        request_headers.update(headers)

    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            request = Request(url, headers=request_headers)
            with urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                payload = json.loads(response.read().decode(charset, errors="replace"))
                return payload, response.geturl()
        except HTTPError as exc:
            body = exc.read(500).decode("utf-8", errors="replace") if exc.fp else ""
            last_error = ApiError(f"HTTP {exc.code} for {url}: {body.strip()}")
            retryable = exc.code == 429 or 500 <= exc.code <= 599
            if not retryable or attempt >= retries:
                break
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = min(float(retry_after), 30.0) if retry_after else min(2**attempt, 8)
            except ValueError:
                delay = min(2**attempt, 8)
            time.sleep(delay)
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = ApiError(f"Request failed for {url}: {exc}")
            if attempt >= retries:
                break
            time.sleep(min(2**attempt, 8))

    raise last_error or ApiError(f"Request failed for {url}")


def reconstruct_abstract(inverted_index: Any) -> str | None:
    if not isinstance(inverted_index, dict) or not inverted_index:
        return None
    positions: list[tuple[int, str]] = []
    for word, indexes in inverted_index.items():
        if not isinstance(indexes, list):
            continue
        for index in indexes:
            if isinstance(index, int):
                positions.append((index, str(word)))
    if not positions:
        return None
    positions.sort()
    return " ".join(word for _, word in positions)


def normalize_crossref(item: dict[str, Any]) -> dict[str, Any]:
    authors: list[str] = []
    for author in item.get("author") or []:
        name = " ".join(filter(None, [author.get("given"), author.get("family")])).strip()
        if not name:
            name = author.get("name") or ""
        if name:
            authors.append(name)
    year = None
    for field in ("issued", "published-print", "published-online", "published"):
        year = year_from_date_parts(item.get(field))
        if year:
            break
    doi = normalize_doi(item.get("DOI"))
    url = item.get("URL") or (f"https://doi.org/{doi}" if doi else None)
    return {
        "source": "crossref",
        "record_id": doi or item.get("URL"),
        "title": strip_markup(first(item.get("title"))),
        "authors": authors,
        "year": year,
        "venue": strip_markup(first(item.get("container-title"))),
        "volume": item.get("volume"),
        "issue": item.get("issue"),
        "pages": item.get("page"),
        "article_number": item.get("article-number"),
        "doi": doi,
        "official_url": url,
        "publisher": item.get("publisher"),
        "issn": item.get("ISSN") or [],
        "abstract": strip_markup(item.get("abstract")),
        "cited_by_count": item.get("is-referenced-by-count"),
        "open_access_url": first(item.get("link") or [], {}).get("URL")
        if isinstance(first(item.get("link") or [], {}), dict)
        else None,
        "publication_type": item.get("type"),
        "retrieved_at": utc_now(),
        "evidence_role": "registry-metadata",
    }


def normalize_openalex(item: dict[str, Any]) -> dict[str, Any]:
    authors = [
        entry.get("author", {}).get("display_name")
        for entry in item.get("authorships") or []
        if entry.get("author", {}).get("display_name")
    ]
    primary = item.get("primary_location") or {}
    source = primary.get("source") or {}
    biblio = item.get("biblio") or {}
    ids = item.get("ids") or {}
    doi = normalize_doi(item.get("doi") or ids.get("doi"))
    best_oa = item.get("best_oa_location") or {}
    landing = primary.get("landing_page_url")
    return {
        "source": "openalex",
        "record_id": str(item.get("id") or "").rsplit("/", 1)[-1] or None,
        "title": strip_markup(item.get("display_name") or item.get("title")),
        "authors": authors,
        "year": item.get("publication_year"),
        "venue": source.get("display_name"),
        "volume": biblio.get("volume"),
        "issue": biblio.get("issue"),
        "pages": (
            f"{biblio.get('first_page')}-{biblio.get('last_page')}"
            if biblio.get("first_page") and biblio.get("last_page")
            else biblio.get("first_page")
        ),
        "article_number": biblio.get("article_number"),
        "doi": doi,
        "official_url": f"https://doi.org/{doi}" if doi else landing or item.get("id"),
        "publisher": (source.get("host_organization_name") or None),
        "issn": source.get("issn") or [],
        "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
        "cited_by_count": item.get("cited_by_count"),
        "open_access_url": best_oa.get("pdf_url") or best_oa.get("landing_page_url"),
        "publication_type": item.get("type"),
        "retrieved_at": utc_now(),
        "evidence_role": "aggregated-index-metadata",
    }


def normalize_semantic_scholar(item: dict[str, Any]) -> dict[str, Any]:
    external = item.get("externalIds") or {}
    doi = normalize_doi(external.get("DOI"))
    journal = item.get("journal") or {}
    open_pdf = item.get("openAccessPdf") or {}
    publication_date = item.get("publicationDate") or ""
    year = item.get("year")
    if not year and re.match(r"^\d{4}", publication_date):
        year = int(publication_date[:4])
    return {
        "source": "semantic-scholar",
        "record_id": item.get("paperId"),
        "title": strip_markup(item.get("title")),
        "authors": [a.get("name") for a in item.get("authors") or [] if a.get("name")],
        "year": year,
        "venue": item.get("venue") or journal.get("name"),
        "volume": journal.get("volume"),
        "issue": None,
        "pages": journal.get("pages"),
        "article_number": None,
        "doi": doi,
        "official_url": f"https://doi.org/{doi}" if doi else item.get("url"),
        "publisher": None,
        "issn": [],
        "abstract": strip_markup(item.get("abstract")),
        "cited_by_count": item.get("citationCount"),
        "open_access_url": open_pdf.get("url"),
        "publication_type": item.get("publicationTypes"),
        "retrieved_at": utc_now(),
        "evidence_role": "aggregated-index-metadata",
    }


def crossref_headers() -> dict[str, str]:
    token = os.getenv("CROSSREF_PLUS_API_TOKEN", "").strip()
    return {"Crossref-Plus-API-Token": f"Bearer {token}"} if token else {}


def openalex_params() -> dict[str, str]:
    params: dict[str, str] = {}
    key = os.getenv("OPENALEX_API_KEY", "").strip()
    if key:
        params["api_key"] = key
    return params


def semantic_headers() -> dict[str, str]:
    key = os.getenv("S2_API_KEY", "").strip()
    return {"x-api-key": key} if key else {}


def crossref_search(args: argparse.Namespace) -> tuple[list[dict[str, Any]], list[str]]:
    fetch_rows = min(max(args.limit_per_source * 5, 20), 100) if args.journal else args.limit_per_source
    params: dict[str, str | int] = {
        "query.bibliographic": args.query,
        "rows": fetch_rows,
    }
    filters = ["type:journal-article"]
    if args.from_year:
        filters.append(f"from-pub-date:{args.from_year}-01-01")
    if args.to_year:
        filters.append(f"until-pub-date:{args.to_year}-12-31")
    params["filter"] = ",".join(filters)
    if args.journal:
        params["query.container-title"] = args.journal
    mailto = os.getenv("CROSSREF_MAILTO", "").strip()
    if mailto:
        params["mailto"] = mailto
    url = "https://api.crossref.org/works?" + urlencode(params)
    payload, _ = http_json(url, headers=crossref_headers(), timeout=args.timeout, retries=args.retries)
    items = payload.get("message", {}).get("items", [])
    records = [normalize_crossref(item) for item in items]
    warnings: list[str] = []
    if args.journal:
        requested = comparable(args.journal)
        records = [record for record in records if comparable(record.get("venue")) == requested]
        if len(records) < args.limit_per_source:
            warnings.append(
                f"Crossref returned only {len(records)} exact canonical-title matches for journal "
                f"'{args.journal}' after filtering {len(items)} relevance candidates."
            )
    return records[: args.limit_per_source], warnings


def resolve_openalex_source(
    journal: str, *, timeout: float, retries: int
) -> tuple[str | None, str | None]:
    params = {"search": journal, "per_page": 10, **openalex_params()}
    url = "https://api.openalex.org/sources?" + urlencode(params)
    payload, _ = http_json(url, timeout=timeout, retries=retries)
    candidates = payload.get("results") or []
    wanted = re.sub(r"\W+", "", journal, flags=re.UNICODE).casefold()
    for candidate in candidates:
        name = re.sub(r"\W+", "", candidate.get("display_name") or "", flags=re.UNICODE).casefold()
        if name == wanted:
            return str(candidate.get("id") or "").rsplit("/", 1)[-1], candidate.get("display_name")
    if candidates:
        candidate = candidates[0]
        return (
            str(candidate.get("id") or "").rsplit("/", 1)[-1],
            candidate.get("display_name"),
        )
    return None, None


def openalex_search(args: argparse.Namespace) -> tuple[list[dict[str, Any]], list[str]]:
    warnings: list[str] = []
    filters = ["type:article"]
    if args.from_year:
        filters.append(f"from_publication_date:{args.from_year}-01-01")
    if args.to_year:
        filters.append(f"to_publication_date:{args.to_year}-12-31")
    if args.journal:
        try:
            source_id, matched_name = resolve_openalex_source(
                args.journal, timeout=args.timeout, retries=args.retries
            )
            if source_id:
                filters.append(f"primary_location.source.id:{source_id}")
                if (matched_name or "").casefold() != args.journal.casefold():
                    warnings.append(
                        f"OpenAlex journal filter resolved '{args.journal}' to '{matched_name}'. Verify this mapping."
                    )
            else:
                warnings.append(
                    f"OpenAlex could not resolve journal '{args.journal}'; search ran without a venue filter."
                )
        except ApiError as exc:
            warnings.append(f"OpenAlex journal resolution failed: {exc}; search ran without a venue filter.")

    params: dict[str, str | int] = {
        "search": args.query,
        "filter": ",".join(filters),
        "per_page": args.limit_per_source,
        "sort": "relevance_score:desc",
        **openalex_params(),
    }
    url = "https://api.openalex.org/works?" + urlencode(params)
    payload, _ = http_json(url, timeout=args.timeout, retries=args.retries)
    return [normalize_openalex(item) for item in payload.get("results") or []], warnings


S2_FIELDS = (
    "title,authors,year,venue,journal,publicationDate,externalIds,url,abstract,"
    "citationCount,openAccessPdf,publicationTypes"
)


def semantic_search(args: argparse.Namespace) -> tuple[list[dict[str, Any]], list[str]]:
    params: dict[str, str | int] = {
        "query": args.query.replace("-", " "),
        "limit": min(args.limit_per_source, 100),
        "fields": S2_FIELDS,
    }
    if args.from_year or args.to_year:
        start = args.from_year or 1000
        end = args.to_year or dt.datetime.now().year
        params["year"] = f"{start}-{end}"
    if args.journal:
        params["venue"] = args.journal
    url = "https://api.semanticscholar.org/graph/v1/paper/search?" + urlencode(params)
    payload, _ = http_json(
        url, headers=semantic_headers(), timeout=args.timeout, retries=args.retries
    )
    return [normalize_semantic_scholar(item) for item in payload.get("data") or []], []


def crossref_doi(doi: str, args: argparse.Namespace) -> dict[str, Any]:
    url = f"https://api.crossref.org/works/{quote(doi, safe='')}"
    payload, _ = http_json(url, headers=crossref_headers(), timeout=args.timeout, retries=args.retries)
    return normalize_crossref(payload.get("message") or {})


def openalex_doi(doi: str, args: argparse.Namespace) -> dict[str, Any]:
    identifier = quote(f"doi:{doi}", safe=":")
    params = openalex_params()
    url = f"https://api.openalex.org/works/{identifier}"
    if params:
        url += "?" + urlencode(params)
    payload, _ = http_json(url, timeout=args.timeout, retries=args.retries)
    return normalize_openalex(payload)


def semantic_doi(doi: str, args: argparse.Namespace) -> dict[str, Any]:
    identifier = quote(f"DOI:{doi}", safe=":")
    url = (
        f"https://api.semanticscholar.org/graph/v1/paper/{identifier}?"
        + urlencode({"fields": S2_FIELDS})
    )
    payload, _ = http_json(
        url, headers=semantic_headers(), timeout=args.timeout, retries=args.retries
    )
    return normalize_semantic_scholar(payload)


def resolve_doi(doi: str, *, timeout: float) -> dict[str, Any]:
    url = f"https://doi.org/{quote(doi, safe='/')}"
    headers = {"Accept": "text/html", "User-Agent": user_agent()}
    try:
        request = Request(url, headers=headers, method="HEAD")
        with urlopen(request, timeout=timeout) as response:
            return {
                "doi_url": url,
                "resolved": True,
                "status": response.status,
                "landing_url": response.geturl(),
            }
    except HTTPError as exc:
        return {
            "doi_url": url,
            "resolved": False,
            "status": exc.code,
            "landing_url": exc.geturl(),
            "error": str(exc),
        }
    except (URLError, TimeoutError) as exc:
        return {"doi_url": url, "resolved": False, "error": str(exc)}


def comparable(value: Any) -> str | None:
    if value is None or value == "" or value == []:
        return None
    if isinstance(value, list):
        value = "|".join(str(v) for v in value)
    return re.sub(r"\W+", "", str(value), flags=re.UNICODE).casefold() or None


def field_consensus(records: list[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for field in ("doi", "title", "authors", "year", "venue", "volume", "issue", "pages"):
        by_source: dict[str, Any] = {}
        normalized_values: set[str] = set()
        for record in records:
            value = record.get(field)
            if value is None or value == "" or value == []:
                continue
            by_source[record["source"]] = value
            normalized = comparable(value)
            if normalized:
                normalized_values.add(normalized)
        result[field] = {
            "values": by_source,
            "consistent": len(normalized_values) <= 1 if by_source else None,
        }
    return result


SEARCHERS: dict[str, Callable[[argparse.Namespace], tuple[list[dict[str, Any]], list[str]]]] = {
    "crossref": crossref_search,
    "openalex": openalex_search,
    "semantic-scholar": semantic_search,
}

DOI_FETCHERS: dict[str, Callable[[str, argparse.Namespace], dict[str, Any]]] = {
    "crossref": crossref_doi,
    "openalex": openalex_doi,
    "semantic-scholar": semantic_doi,
}


def write_json(payload: Any, output: str | None) -> None:
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote {path.resolve()}", file=sys.stderr)
    else:
        print(rendered)


def command_search(args: argparse.Namespace) -> int:
    results: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    warnings: list[str] = []
    counts: dict[str, int] = defaultdict(int)

    for source in args.sources:
        try:
            records, provider_warnings = SEARCHERS[source](args)
            results.extend(records)
            counts[source] = len(records)
            warnings.extend(provider_warnings)
        except Exception as exc:  # Preserve provider failure and continue.
            errors.append({"source": source, "error": str(exc)})

    payload = {
        "schema_version": 1,
        "tool": f"scholarly_metadata.py/{VERSION}",
        "generated_at": utc_now(),
        "operation": "search",
        "request": {
            "query": args.query,
            "from_year": args.from_year,
            "to_year": args.to_year,
            "journal": args.journal,
            "sources": args.sources,
            "limit_per_source": args.limit_per_source,
        },
        "source_counts": dict(counts),
        "results": results,
        "warnings": warnings,
        "errors": errors,
        "notice": (
            "Discovery/index metadata only. Verify recommended papers against a publisher or official journal page "
            "and inspect full text before reporting methods or experimental results."
        ),
    }
    write_json(payload, args.output)
    return 2 if errors and not results else 0


def command_verify_doi(args: argparse.Namespace) -> int:
    doi = normalize_doi(args.doi)
    if not doi:
        print(f"Invalid DOI: {args.doi}", file=sys.stderr)
        return 2

    records: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    for source in args.sources:
        try:
            records.append(DOI_FETCHERS[source](doi, args))
        except Exception as exc:
            errors.append({"source": source, "error": str(exc)})

    resolver = resolve_doi(doi, timeout=args.timeout)
    source_count = len(records)
    if source_count >= 2 and resolver.get("resolved"):
        hint = "Verified-B-candidate"
    elif source_count >= 1:
        hint = "Partial"
    else:
        hint = "Unverified"

    payload = {
        "schema_version": 1,
        "tool": f"scholarly_metadata.py/{VERSION}",
        "generated_at": utc_now(),
        "operation": "verify-doi",
        "doi": doi,
        "doi_resolver": resolver,
        "source_records": records,
        "source_count": source_count,
        "field_consensus": field_consensus(records),
        "verification_hint": hint,
        "errors": errors,
        "notice": (
            "This hint is not Verified-A: inspect the publisher/official journal page or version-of-record PDF "
            "before assigning final verification status."
        ),
    }
    write_json(payload, args.output)
    return 2 if not records else 0


def add_network_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--sources", nargs="+", choices=PROVIDERS, default=list(PROVIDERS))
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument("--retries", type=int, default=DEFAULT_RETRIES)
    parser.add_argument("--output", help="Write UTF-8 JSON to this path; otherwise print to stdout.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search and cross-check scholarly metadata from public scholarly APIs."
    )
    parser.add_argument("--version", action="version", version=VERSION)
    subparsers = parser.add_subparsers(dest="command", required=True)

    search = subparsers.add_parser("search", help="Search one or more scholarly metadata sources.")
    search.add_argument("--query", required=True)
    search.add_argument("--from-year", type=int)
    search.add_argument("--to-year", type=int)
    search.add_argument("--journal", help="Canonical journal title; provider filtering can vary.")
    search.add_argument("--limit-per-source", type=int, default=20, choices=range(1, 101), metavar="1..100")
    add_network_options(search)
    search.set_defaults(func=command_search)

    verify = subparsers.add_parser("verify-doi", help="Fetch one DOI from multiple metadata sources.")
    verify.add_argument("--doi", required=True)
    add_network_options(verify)
    verify.set_defaults(func=command_verify_doi)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if getattr(args, "from_year", None) and getattr(args, "to_year", None):
        if args.from_year > args.to_year:
            print("--from-year must be <= --to-year", file=sys.stderr)
            return 2
    if args.timeout <= 0 or args.retries < 0:
        print("--timeout must be positive and --retries non-negative", file=sys.stderr)
        return 2
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
