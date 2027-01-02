import os
import unittest
from unittest.mock import patch, Mock
import workflow_host as w
import hf_publisher as h


class WorkflowGuard(unittest.TestCase):
    def setUp(self):
        self.env = {
            "GITHUB_ACTIONS": "true",
            "GITHUB_REPOSITORY": "croviatrust/causari",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_RUN_ATTEMPT": "1",
            "RECOVERY_PUBLISH": "true",
            "RECOVERY_APPROVED_PLAN_SHA": h.REVIEW_PLAN_SHA,
            "HF_TOKEN": "synthetic-not-a-credential",
        }

    def test_explicit_scope(self):
        self.assertTrue(w.allow_publish(self.env))
        for key in self.env:
            if key == "HF_TOKEN":
                continue
            with self.subTest(key=key):
                altered = dict(self.env, **{key: "wrong"})
                with patch.object(h, "load_reviewed") as load:
                    with self.assertRaises(SystemExit):
                        w.publish(altered, Mock(), Mock())
                    load.assert_not_called()

    def test_missing_secret(self):
        with patch.object(h, "load_reviewed") as load:
            with self.assertRaises(SystemExit):
                w.publish(dict(self.env, HF_TOKEN=""), Mock(), Mock())
            load.assert_not_called()

    def test_stale_preflight_no_auth(self):
        api = Mock()
        with patch.object(h, "load_reviewed"), patch.object(h, "preflight", side_effect=h.Refused("stale")):
            with self.assertRaises(h.Refused):
                w.publish(self.env, api, Mock())
        api.assert_not_called()

    def test_valid_explicit_dispatch_calls_once(self):
        api = Mock()
        adapter = Mock()
        with patch.object(h, "load_reviewed") as load, patch.object(h, "preflight") as preflight, patch.object(h, "HubCommitAdapter", return_value=adapter), patch.object(h, "submit_once", return_value={"state": "verified"}) as submit:
            self.assertEqual(w.publish(self.env, api, Mock()), {"state": "verified"})
            preflight.assert_called_once_with(load.return_value, h.public_get)
            api.assert_called_once_with(endpoint="https://huggingface.co", token=self.env["HF_TOKEN"])
            submit.assert_called_once()
            self.assertEqual(submit.call_args.kwargs["approved_plan_sha"], h.REVIEW_PLAN_SHA)

    def test_ambiguous_never_retries(self):
        with patch.object(h, "load_reviewed"), patch.object(h, "preflight"), patch.object(h, "HubCommitAdapter"), patch.object(h, "submit_once", side_effect=RuntimeError("secret details")) as submit:
            with self.assertRaisesRegex(SystemExit, "Do not retry") as result:
                w.publish(self.env, Mock(), Mock())
            self.assertNotIn("secret details", str(result.exception))
            submit.assert_called_once()
