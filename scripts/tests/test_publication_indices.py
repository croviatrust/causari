"""The index can report each publication surface without guessing the others."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import survival_report as sr


def fixture(number, doi=None):
    return {"id": f"2026/{number:02}", "number": number, "date": "2026-12-28", "doi": doi}


class PublicationIndices(unittest.TestCase):
    def test_december_observation_is_separate_and_dated(self):
        html = sr.publication_panel(fixture(16))
        self.assertIn("Report #16 · in this archive", html)
        self.assertIn("Pending · no DOI recorded", html)
        self.assertIn("Report #15 at last check", html)
        self.assertIn('<time datetime="2026-12-31">2026-12-31</time>', html)
        self.assertIn("not a live synchronization guarantee", html)
        self.assertIn(sr.HF_MANIFEST, html)
        self.assertIn("/reports/survival/2026/16/report.json", html)

    def test_later_report_does_not_inherit_the_mirror_snapshot(self):
        html = sr.publication_panel(fixture(17))
        self.assertIn("Report #17 · in this archive", html)
        self.assertIn("No current mirror observation", html)
        self.assertNotIn("2026/15", html)
        self.assertNotIn("2026-12-31", html)

    def test_recorded_doi_does_not_imply_mirror_sync(self):
        html = sr.publication_panel(fixture(16, "10.0000/example"))
        self.assertIn('href="https://doi.org/10.0000/example"', html)
        self.assertNotIn("Pending · no DOI recorded", html)
        self.assertIn("Report #15 at last check", html)

    def test_empty_archive_preserves_navigation_target_and_declines_status(self):
        html = sr.render_index([])
        self.assertIn('id="publication-status"', html)
        self.assertIn("No numbered report is present", html)
        self.assertNotIn("DOI recorded", html)
        self.assertNotIn("Report #15", html)

    def test_repository_index_has_named_focusable_table(self):
        html = sr.render_repo_index([])
        self.assertIn('href="/reports/survival/#publication-status"', html)
        self.assertIn('id="repo-scroll"', html)
        self.assertIn('aria-describedby="repo-scroll"', html)
        self.assertIn('role="region" tabindex="0"', html)
        self.assertIn("<caption>", html)

    def test_index_stylesheet_is_content_versioned(self):
        expected = sr.asset_url("evidence-index.css")
        for html in (sr.render_index([]), sr.render_repo_index([])):
            self.assertIn(f'href="{expected}"', html)
        head = sr.page_head("title", "desc", "https://causari.dev/", "", {})
        self.assertNotIn("evidence-index.css", head)


if __name__ == "__main__":
    unittest.main()
