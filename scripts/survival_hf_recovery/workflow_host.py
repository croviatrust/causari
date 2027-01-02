#!/usr/bin/env python3
"""Explicit manual workflow entry point; no implicit authentication or retry."""
import json
import os
from pathlib import Path
import hf_publisher as h
import prepare as p


def allow_publish(env):
    return (
        env.get("GITHUB_ACTIONS") == "true"
        and env.get("GITHUB_REPOSITORY") == "croviatrust/causari"
        and env.get("GITHUB_REF") == "refs/heads/main"
        and env.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and env.get("GITHUB_RUN_ATTEMPT") == "1"
        and env.get("RECOVERY_PUBLISH") == "true"
        and env.get("RECOVERY_APPROVED_PLAN_SHA") == h.REVIEW_PLAN_SHA
    )


def publish(env, api_factory=None, add_factory=None):
    if not allow_publish(env):
        raise SystemExit("Publication refused: explicit first-attempt main dispatch and exact reviewed digest required.")
    token = env.get("HF_TOKEN")
    if not token:
        raise SystemExit("Publication refused: authorized HF_TOKEN is not configured.")
    candidate = h.load_reviewed()
    receipt = p.ROOT / "candidate/attempt.json"
    if receipt.exists():
        raise SystemExit("Publication refused: prior attempt receipt; reconcile only.")
    # No credential use until all local and public preconditions pass.
    h.preflight(candidate, h.public_get)
    if api_factory is None or add_factory is None:
        from huggingface_hub import HfApi, CommitOperationAdd
        api_factory, add_factory = HfApi, CommitOperationAdd
    try:
        api = api_factory(endpoint="https://huggingface.co", token=token)
        adapter = h.HubCommitAdapter(api, add_factory)
        result = h.submit_once(candidate, h.public_get, adapter, receipt, approved_plan_sha=env["RECOVERY_APPROVED_PLAN_SHA"])
    except Exception:
        # Never log authenticated API exceptions, headers, tokens or response bodies.
        raise SystemExit("Publication not verified. Do not retry; reconcile public state and attempt receipt.") from None
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    publish(os.environ)
