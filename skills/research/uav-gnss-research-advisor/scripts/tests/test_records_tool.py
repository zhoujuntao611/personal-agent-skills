from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace


SCRIPTS = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


records_tool = load_module("records_tool_under_test", SCRIPTS / "records_tool.py")
metadata_tool = load_module("scholarly_metadata_under_test", SCRIPTS / "scholarly_metadata.py")


class MetadataNormalizationTests(unittest.TestCase):
    def test_normalize_doi(self):
        self.assertEqual(
            metadata_tool.normalize_doi("https://doi.org/10.1109/TEST.2024.12345."),
            "10.1109/test.2024.12345",
        )
        self.assertIsNone(metadata_tool.normalize_doi("not-a-doi"))

    def test_crossref_journal_filter_is_exact(self):
        payload = {
            "message": {
                "items": [
                    {
                        "title": ["Relevant"],
                        "container-title": ["IEEE Transactions on Aerospace and Electronic Systems"],
                        "DOI": "10.1/relevant",
                        "issued": {"date-parts": [[2025]]},
                    },
                    {
                        "title": ["False positive"],
                        "container-title": ["Aerospace Systems"],
                        "DOI": "10.1/false",
                        "issued": {"date-parts": [[2025]]},
                    },
                ]
            }
        }
        original = metadata_tool.http_json
        metadata_tool.http_json = lambda *args, **kwargs: (payload, "https://api.crossref.org/works")
        try:
            args = SimpleNamespace(
                query="GNSS spoofing",
                limit_per_source=10,
                from_year=2022,
                to_year=2026,
                journal="IEEE Transactions on Aerospace and Electronic Systems",
                timeout=1,
                retries=0,
            )
            records, _ = metadata_tool.crossref_search(args)
        finally:
            metadata_tool.http_json = original
        self.assertEqual([record["title"] for record in records], ["Relevant"])


class DeduplicationTests(unittest.TestCase):
    def test_exact_doi_merges_sources(self):
        records = [
            {
                "source": "crossref",
                "record_id": "10.1/x",
                "doi": "10.1/x",
                "title": "GNSS Spoofing Detection for UAVs",
                "year": 2024,
                "venue": "Example Journal",
            },
            {
                "source": "openalex",
                "record_id": "W1",
                "doi": "https://doi.org/10.1/X",
                "title": "GNSS spoofing detection for UAVs",
                "year": 2024,
                "venue": "Example Journal",
            },
        ]
        result = records_tool.dedupe_records(records)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["_merge"]["source_count"], 2)

    def test_near_title_merges_when_one_doi_missing(self):
        records = [
            {
                "source": "crossref",
                "doi": "10.1/x",
                "title": "A Robust GNSS INS Spoofing Detector",
                "year": 2025,
            },
            {
                "source": "semantic-scholar",
                "doi": None,
                "title": "A robust GNSS/INS spoofing detector",
                "year": 2025,
            },
        ]
        result = records_tool.dedupe_records(records, threshold=0.95)
        self.assertEqual(len(result), 1)

    def test_conflicting_dois_do_not_merge(self):
        records = [
            {"source": "crossref", "doi": "10.1/a", "title": "Same title", "year": 2024},
            {"source": "openalex", "doi": "10.1/b", "title": "Same title", "year": 2024},
        ]
        result = records_tool.dedupe_records(records, threshold=0.8)
        self.assertEqual(len(result), 2)

    def test_metadata_conflict_is_preserved(self):
        records = [
            {"source": "crossref", "doi": "10.1/a", "title": "Title", "year": 2024},
            {"source": "openalex", "doi": "10.1/a", "title": "Title", "year": 2025},
        ]
        result = records_tool.dedupe_records(records)
        self.assertIn("year", result[0]["_merge"]["conflicts"])


if __name__ == "__main__":
    unittest.main()
