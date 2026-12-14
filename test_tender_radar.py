"""Checks against an archived response from the official TED Search API."""

import json
import unittest
from datetime import date
from pathlib import Path

from tender_radar import notice_url, rank_notices, report


ROOT = Path(__file__).resolve().parent
SNAPSHOT = json.loads((ROOT / "reports/2026-12-14-ai-notices.json").read_text(encoding="utf-8"))
CAPABILITIES = "artificial intelligence machine learning AI automation data integration analytics software engineering"


class TenderRadarTests(unittest.TestCase):
    def test_archived_results_link_to_ted(self):
        self.assertEqual(SNAPSHOT["source"], "https://api.ted.europa.eu/v3/notices/search")
        self.assertTrue(SNAPSHOT["notices"])
        for notice in SNAPSHOT["notices"]:
            self.assertEqual(notice["url"], notice_url(notice["id"]))

    def test_relevant_ai_services_rank_above_legal_services(self):
        ranked = rank_notices(SNAPSHOT["notices"], CAPABILITIES, date(2026, 12, 14))
        positions = {notice["id"]: i for i, notice in enumerate(ranked)}
        self.assertLess(positions["847873-2026"], positions["842968-2026"])

    def test_open_report_keeps_source_and_deadline(self):
        markdown = report(SNAPSHOT, CAPABILITIES, top=5, min_score=2)
        self.assertIn("https://ted.europa.eu/en/notice/847873-2026/html", markdown)
        self.assertIn("2031-10-05", markdown)
        self.assertNotIn("Framework agreement for legal services", markdown)

    def test_rejects_invalid_publication_number(self):
        with self.assertRaises(ValueError):
            notice_url("https://example.com")


if __name__ == "__main__":
    unittest.main()
