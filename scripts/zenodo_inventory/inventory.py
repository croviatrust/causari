"""Read-only inventory of one Causari Zenodo concept. Never print raw API data."""
import hashlib
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from reconcile import assess, normalize_files

BASE = "https://zenodo.org/api/deposit/depositions"
CONCEPT = 22863965
LAST_PUBLIC = 25221048
LIMIT = 100
MAX_BYTES = 10 * 1024 * 1024
EXPECTED_HASH = "c701cfadfe7f5c5f74a1bb3fe9986edadebb3aa846a76349498d1c2e47fc45a9"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _get_json(token, suffix, opener=None):
    """Internal, fixed-origin GET for the validated list or point-read route."""
    request = urllib.request.Request(
        BASE + suffix,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/json",
                 "User-Agent": "Causari-Zenodo-Inventory/2.0 (+https://causari.dev; info@croviatrust.com)"},
        method="GET",
    )
    opener = opener or urllib.request.build_opener(NoRedirect())
    with opener.open(request, timeout=30) as response:
        if response.status != 200 or response.geturl() != request.full_url:
            raise ValueError("unexpected response")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("response too large")
    return json.loads(raw)


def get_page(token, page, opener=None):
    query = urllib.parse.urlencode({
        "q": f"conceptrecid:{CONCEPT}", "all_versions": "true",
        "page": page, "size": LIMIT,
    })
    result = _get_json(token, "?" + query, opener)
    if not isinstance(result, list) or len(result) > LIMIT:
        raise ValueError("unexpected collection")
    return result


def _draft_suffix(ident):
    # Never accept arbitrary URLs, links, slugs or externally supplied paths.
    if type(ident) is not int or ident <= 0:
        raise ValueError("invalid record")
    return f"/{ident}"


def get_detail(token, ident, opener=None):
    result = _get_json(token, _draft_suffix(ident), opener)
    if not isinstance(result, dict):
        raise ValueError("unexpected detail")
    return result


def get_files(token, ident, opener=None):
    result = _get_json(token, _draft_suffix(ident) + "/files", opener)
    if not isinstance(result, list):
        raise ValueError("unexpected file collection")
    return result


def select_candidate(fetch):
    # A missing known public record makes the query unconfirmed, not proof of no draft.
    seen = set()
    public = False
    drafts = []
    for page in range(1, 4):
        rows = fetch(page)
        if not isinstance(rows, list) or len(rows) > LIMIT:
            raise ValueError("unexpected collection")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("unexpected record")
            if str(row.get("conceptrecid")) != str(CONCEPT):
                raise ValueError("concept filter not confirmed")
            ident = row.get("id")
            if type(ident) is not int or ident <= 0 or ident in seen:
                raise ValueError("invalid or duplicate record")
            seen.add(ident)
            submitted = row.get("submitted")
            if submitted is True:
                public |= ident == LAST_PUBLIC
            elif submitted is False:
                drafts.append(row)
            else:
                raise ValueError("unknown submission state")
        if len(rows) < LIMIT:
            break
    else:
        raise ValueError("incomplete pagination")
    if not public:
        return None, {"state": "query_unconfirmed", "write_allowed": False}
    if not drafts:
        return None, {"state": "no_draft_returned", "write_allowed": False}
    if len(drafts) != 1:
        return None, {"state": "multiple_drafts_stop", "write_allowed": False}
    return drafts[0], None


def summarize(expected, fetch):
    """Original list-only assessment retained for offline regression checks."""
    draft, stop = select_candidate(fetch)
    return stop if stop is not None else assess(expected, draft)


def _require_same_unsubmitted(row, ident):
    if (not isinstance(row, dict) or type(row.get("id")) is not int or
            row["id"] != ident or str(row.get("conceptrecid")) != str(CONCEPT) or
            row.get("submitted") is not False):
        raise ValueError("point read not confirmed in target concept")
    stamp = row.get("modified")
    if not isinstance(stamp, str) or not stamp:
        raise ValueError("missing draft modification marker")
    return stamp


def diagnose(expected, fetch_page, fetch_detail, fetch_files):
    # Point-read exactly one candidate, only after the positive control and
    # concept-scoped enumeration establish it. Never follow URLs returned by API.
    draft, stop = select_candidate(fetch_page)
    if stop is not None:
        return stop
    ident = draft["id"]
    before = fetch_detail(ident)
    stamp_before = _require_same_unsubmitted(before, ident)
    direct = fetch_files(ident)
    after = fetch_detail(ident)
    stamp_after = _require_same_unsubmitted(after, ident)

    observed = normalize_files(direct)
    # A missing embedded view is unknown, not an empty file list. Validate any
    # view that is actually supplied and compare transport keys, not raw links.
    view_list = normalize_files(draft["files"]) if "files" in draft else None
    view_before = normalize_files(before["files"]) if "files" in before else None
    view_after = normalize_files(after["files"]) if "files" in after else None
    counts = {
        "series_list_files": len(view_list) if view_list is not None else None,
        "record_files_before": len(view_before) if view_before is not None else None,
        "record_files_after": len(view_after) if view_after is not None else None,
        "direct_files": len(observed),
        "direct_report_json_present": "report.json" in observed,
        "series_list_differs": view_list is not None and view_list != observed,
    }
    if stamp_before != stamp_after:
        return {"state": "draft_changed_during_read", **counts, "write_allowed": False}
    if any(v is not None and v != observed for v in (view_before, view_after)):
        return {"state": "point_inventory_views_disagree", **counts, "write_allowed": False}
    result = assess(expected, {"conceptrecid": CONCEPT, "submitted": False, "files": direct})
    if not observed:
        # The endpoint returned an empty list. This does not establish identity
        # or prove the absence of delayed/unindexed storage objects.
        result["state"] = "direct_inventory_empty_identity_unknown"
    return {**result, **counts}


def load_expected():
    raw = Path(__file__).with_name("expected.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_HASH:
        raise ValueError("unexpected frozen fixture")
    expected = json.loads(raw)
    if expected["concept_id"] != CONCEPT or expected["last_registered_record"] != LAST_PUBLIC:
        raise ValueError("unexpected concept")
    return expected


def main():
    try:
        # The manual workflow supplies the existing token only to this step.
        token = os.environ.get("ZENODO_TOKEN")
        if not token:
            print('{"state":"missing_token","write_allowed":false}')
            return 1
        result = diagnose(load_expected(), lambda page: get_page(token, page),
                          lambda ident: get_detail(token, ident),
                          lambda ident: get_files(token, ident))
        print(json.dumps(result, sort_keys=True))
        return 0 if result["state"] in {
            "no_draft_returned", "partial_transport_match",
            "content_transport_complete_verify_manifest_and_sha256",
        } else 1
    except Exception:
        # Do not log errors containing URLs, headers, response bodies, or IDs.
        print('{"state":"inventory_unavailable_or_unconfirmed","write_allowed":false}')
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
