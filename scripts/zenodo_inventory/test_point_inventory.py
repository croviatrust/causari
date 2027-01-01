"""Offline checks for authenticated point reads; no network or credentials."""
import contextlib
import copy
import io
import json
import os
import unittest
from unittest.mock import Mock, patch
from inventory import (BASE, CONCEPT, diagnose, get_detail, get_files, main)
from test_inventory import PUBLIC, E, draft


def point(row, files=None, modified="2026-12-31T12:00:00Z"):
    result = dict(row, modified=modified)
    if files is not None:
        result["files"] = files
    return result


class PointInventoryTests(unittest.TestCase):
    def run_diag(self, series, before, direct, after=None):
        detail = Mock(side_effect=[before, before if after is None else after])
        files = Mock(return_value=direct)
        result = diagnose(E, lambda page: [PUBLIC, series], detail, files)
        self.assertEqual(detail.call_count, 2)
        detail.assert_called_with(series["id"])
        files.assert_called_once_with(series["id"])
        self.assertFalse(result["write_allowed"])
        return result

    def test_explicit_empty_is_not_identity(self):
        row = draft(keys=[])
        r = self.run_diag(row, point(row), [])
        self.assertEqual(r["state"], "direct_inventory_empty_identity_unknown")
        self.assertEqual(r["series_list_files"], 0)
        self.assertEqual(r["record_files_before"], 0)
        self.assertEqual(r["record_files_after"], 0)
        self.assertEqual(r["direct_files"], 0)
        self.assertFalse(r["direct_report_json_present"])
        self.assertNotIn("report", r)

    def test_empty_collection_view_can_hide_point_files(self):
        series = draft(keys=[])
        current = draft(keys=["report.json"])
        r = self.run_diag(series, point(current), current["files"])
        self.assertEqual(r["state"], "partial_transport_match")
        self.assertEqual(r["report"], "2026/16")
        self.assertEqual(r["matched_files"], 1)
        self.assertEqual(r["missing_files"], 66)
        self.assertEqual(r["series_list_files"], 0)
        self.assertEqual(r["direct_files"], 1)
        self.assertTrue(r["series_list_differs"])

    def test_complete_report_15_with_no_list_files(self):
        series = draft("2026/15", keys=[])
        current = draft("2026/15")
        r = self.run_diag(series, point(current), current["files"])
        self.assertEqual(r["report"], "2026/15")
        self.assertEqual(r["matched_files"], 66)
        self.assertEqual(r["missing_files"], 0)
        self.assertTrue(r["state"].startswith("content_transport_complete"))

    def test_point_detail_missing_embedded_list_is_unknown_not_zero(self):
        series = draft(keys=[])
        current = draft(keys=["report.json"])
        detail = point(current)
        del detail["files"]
        r = self.run_diag(series, detail, current["files"])
        self.assertIsNone(r["record_files_before"])
        self.assertIsNone(r["record_files_after"])
        self.assertEqual(r["direct_files"], 1)
        self.assertEqual(r["report"], "2026/16")

    def test_conflicting_detail_and_direct_inventory_stops(self):
        series = draft(keys=[])
        current = draft(keys=["report.json"])
        r = self.run_diag(series, point(series), current["files"])
        self.assertEqual(r["state"], "point_inventory_views_disagree")
        self.assertEqual(r["record_files_before"], 0)
        self.assertEqual(r["direct_files"], 1)
        self.assertNotIn("report", r)

    def test_same_size_but_changed_checksum_detected(self):
        current = draft(keys=["report.json"])
        direct = copy.deepcopy(current["files"])
        direct[0]["checksum"] = "md5:" + "00"*16
        r = self.run_diag(current, point(current), direct)
        self.assertEqual(r["state"], "point_inventory_views_disagree")
        self.assertNotIn("report", r)

    def test_detail_change_between_point_reads_stops(self):
        d = draft(keys=["report.json"])
        r = self.run_diag(d, point(d), d["files"], point(d, modified="changed"))
        self.assertEqual(r["state"], "draft_changed_during_read")
        self.assertNotIn("report", r)

    def test_detail_id_mismatch_never_requests_files(self):
        row = draft(keys=[])
        files = Mock()
        with self.assertRaises(ValueError):
            diagnose(E, lambda page: [PUBLIC, row], lambda ident: point(dict(row, id=999)), files)
        files.assert_not_called()

    def test_detail_concept_mismatch_never_requests_files(self):
        row = draft(keys=[])
        files = Mock()
        with self.assertRaises(ValueError):
            diagnose(E, lambda page: [PUBLIC, row], lambda ident: point(dict(row, conceptrecid=3)), files)
        files.assert_not_called()

    def test_detail_published_or_missing_modified_never_requests_files(self):
        row = draft(keys=[])
        for bad in (point(dict(row, submitted=True)), row):
            files = Mock()
            with self.assertRaises(ValueError):
                diagnose(E, lambda page: [PUBLIC, row], lambda ident: bad, files)
            files.assert_not_called()

    def test_detail_submitted_during_read_is_rejected(self):
        d = draft(keys=[])
        detail = Mock(side_effect=[point(d), point(dict(d, submitted=True))])
        with self.assertRaises(ValueError):
            diagnose(E, lambda page: [PUBLIC, d], detail, lambda ident: [])

    def test_no_point_calls_on_unconfirmed_multiple_or_no_draft(self):
        cases = [([draft()], "query_unconfirmed"),
                 ([PUBLIC, draft(), draft(ident=889)], "multiple_drafts_stop"),
                 ([PUBLIC], "no_draft_returned")]
        for rows, state in cases:
            detail, files = Mock(), Mock()
            r = diagnose(E, lambda page: rows, detail, files)
            self.assertEqual(r["state"], state)
            detail.assert_not_called()
            files.assert_not_called()

    def test_invalid_point_file_schema_rejected(self):
        d = draft(keys=[])
        for invalid in ({}, [{"filename":"x","filesize":3,"checksum":"bogus"}],
                        [{"filename":"x","filesize":-1,"checksum":"00"*16}]):
            with self.assertRaises(ValueError):
                diagnose(E, lambda page: [PUBLIC, d], lambda ident: point(d), lambda ident: invalid)

    def test_no_title_or_private_fields_in_output(self):
        d = draft(keys=[])
        row = dict(d, metadata={"title":"PRIVATE_TITLE"}, links={"bucket":"PRIVATE_URL"})
        r = self.run_diag(d, point(row), [])
        out = json.dumps(r)
        self.assertNotIn("PRIVATE_", out)
        self.assertNotIn('"id"', out)
        self.assertNotIn(str(d["id"]), out)

    def test_only_exact_get_point_routes(self):
        captured = []
        opener = Mock()
        def opened(req, timeout):
            captured.append(req.full_url)
            self.assertEqual(req.get_method(), "GET")
            self.assertIsNone(req.data)
            self.assertEqual(req.get_header("Authorization"), "Bearer TEST_ONLY")
            self.assertNotIn("TEST_ONLY", req.full_url)
            response = Mock(status=200)
            response.geturl.return_value = req.full_url
            response.read.return_value = b"[]" if req.full_url.endswith("/files") else b"{}"
            manager = Mock()
            manager.__enter__ = Mock(return_value=response)
            manager.__exit__ = Mock(return_value=False)
            return manager
        opener.open.side_effect = opened
        self.assertEqual(get_detail("TEST_ONLY", 123, opener), {})
        self.assertEqual(get_files("TEST_ONLY", 123, opener), [])
        self.assertEqual(captured, [BASE+"/123", BASE+"/123/files"])
        for bad in ("https://example.invalid", "123", True, -1, 0):
            with self.assertRaises(ValueError):
                get_detail("TEST_ONLY", bad, opener)
            with self.assertRaises(ValueError):
                get_files("TEST_ONLY", bad, opener)
        self.assertEqual(len(captured), 2)

    def test_point_response_url_mismatch_rejected(self):
        opener = Mock()
        response = Mock(status=200)
        response.geturl.return_value = "https://example.invalid/"
        manager = Mock()
        manager.__enter__ = Mock(return_value=response)
        manager.__exit__ = Mock(return_value=False)
        opener.open.return_value = manager
        with self.assertRaises(ValueError):
            get_files("TEST_ONLY", 123, opener)

    def test_main_sanitizes_point_errors_without_reporting_secret(self):
        d = draft(keys=[])
        output = io.StringIO()
        with patch.dict(os.environ, {"ZENODO_TOKEN":"TEST_ONLY"}), patch(
            "inventory.get_page", return_value=[PUBLIC,d]
        ), patch("inventory.get_detail", side_effect=ValueError("PRIVATE_ID TEST_ONLY")), contextlib.redirect_stdout(output):
            self.assertEqual(main(), 1)
        self.assertEqual(json.loads(output.getvalue())["state"],"inventory_unavailable_or_unconfirmed")
        self.assertNotIn("TEST_ONLY", output.getvalue())
        self.assertNotIn("PRIVATE_ID", output.getvalue())

    def test_main_direct_empty_exit_nonzero(self):
        d = draft(keys=[])
        output = io.StringIO()
        with patch.dict(os.environ, {"ZENODO_TOKEN":"TEST_ONLY"}), patch(
            "inventory.get_page", return_value=[PUBLIC,d]
        ), patch("inventory.get_detail", return_value=point(d)), patch(
            "inventory.get_files", return_value=[]
        ), contextlib.redirect_stdout(output):
            self.assertEqual(main(), 1)
        self.assertEqual(json.loads(output.getvalue())["state"],"direct_inventory_empty_identity_unknown")


if __name__ == "__main__":
    unittest.main()
