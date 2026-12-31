import contextlib
import io
import json
import os
import unittest
from unittest.mock import patch, Mock
import urllib.error
import urllib.parse
from inventory import (CONCEPT, LAST_PUBLIC, LIMIT, BASE, NoRedirect,
                       get_page, load_expected, summarize, main)
from test_reconcile import record

E = load_expected()
PUBLIC = {"id": LAST_PUBLIC, "conceptrecid": CONCEPT, "submitted": True}
def draft(rid="2026/16", keys=None, ident=888):
    return dict(record(rid, keys), id=ident)


class InventoryTests(unittest.TestCase):
    def test_partial(self):
        r = summarize(E, lambda page: [PUBLIC, draft(keys=["report.json"])])
        self.assertEqual(r["report"], "2026/16")
        self.assertEqual(r["state"], "partial_transport_match")
        self.assertFalse(r["write_allowed"])

    def test_none(self):
        self.assertEqual(summarize(E, lambda page: [PUBLIC])["state"], "no_draft_returned")

    def test_empty_never_no_draft(self):
        self.assertEqual(summarize(E, lambda page: [])["state"], "query_unconfirmed")

    def test_wrong_concept(self):
        with self.assertRaises(ValueError):
            summarize(E, lambda page: [PUBLIC, dict(draft(), conceptrecid=3)])

    def test_multiple(self):
        self.assertEqual(summarize(E, lambda page: [PUBLIC, draft(), draft(ident=889)])["state"],
                         "multiple_drafts_stop")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            summarize(E, lambda page: [PUBLIC, PUBLIC])

    def test_unconfirmed(self):
        self.assertEqual(summarize(E, lambda page: [draft()])["state"], "query_unconfirmed")

    def test_submission_state_required(self):
        with self.assertRaises(ValueError):
            summarize(E, lambda page: [PUBLIC, dict(draft(), submitted=None)])

    def test_pagination(self):
        rows = [PUBLIC] + [dict(PUBLIC, id=1000+i) for i in range(LIMIT-1)]
        with patch("inventory.LIMIT", LIMIT):
            result = summarize(E, lambda page: rows if page == 1 else [draft()])
        self.assertEqual(result["report"], "2026/16")

    def test_pagination_bound(self):
        with self.assertRaises(ValueError):
            summarize(E, lambda p: [dict(PUBLIC, id=p*1000+i) for i in range(LIMIT)])

    def test_only_get_fixed_origin(self):
        response = Mock(status=200)
        response.read.return_value = b"[]"
        opener = Mock()
        def opened(req, timeout):
            self.assertEqual(req.get_method(), "GET")
            self.assertEqual(req.data, None)
            self.assertEqual(req.full_url.split("?")[0], BASE)
            self.assertEqual(req.get_header("Authorization"), "Bearer TEST_ONLY")
            self.assertNotIn("TEST_ONLY", req.full_url)
            query = urllib.parse.parse_qs(urllib.parse.urlparse(req.full_url).query)
            self.assertEqual(query["q"], [f"conceptrecid:{CONCEPT}"])
            response.geturl.return_value = req.full_url
            manager = Mock()
            manager.__enter__ = Mock(return_value=response)
            manager.__exit__ = Mock(return_value=False)
            return manager
        opener.open.side_effect = opened
        self.assertEqual(get_page("TEST_ONLY", 1, opener), [])
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.invalid"))

    def test_errors_are_sanitized(self):
        output = io.StringIO()
        with patch.dict(os.environ, {"ZENODO_TOKEN":"TEST_ONLY"}), patch(
            "inventory.get_page", side_effect=ValueError("PRIVATE_ID TEST_ONLY")
        ), contextlib.redirect_stdout(output):
            self.assertEqual(main(), 1)
        self.assertEqual(json.loads(output.getvalue())["state"], "inventory_unavailable_or_unconfirmed")
        self.assertNotIn("TEST_ONLY", output.getvalue())
        self.assertNotIn("PRIVATE_ID", output.getvalue())

    def test_missing_token(self):
        with patch.dict(os.environ, {"ZENODO_TOKEN":""}), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(), 1)

    def test_output_does_not_expose_private_fields(self):
        candidate = dict(draft(), metadata={"title":"PRIVATE_TITLE"}, links={"bucket":"PRIVATE_URL"})
        result = json.dumps(summarize(E, lambda page: [PUBLIC, candidate]))
        self.assertNotIn("PRIVATE_", result)
        self.assertNotIn('"id"', result)
        self.assertNotIn('"files"', result)

if __name__ == "__main__":
    unittest.main()
