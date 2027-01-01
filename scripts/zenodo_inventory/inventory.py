"""Read-only inventory of one Causari Zenodo concept. Never print raw API data."""
import hashlib
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from reconcile import assess

BASE = "https://zenodo.org/api/deposit/depositions"
CONCEPT = 22863965
LAST_PUBLIC = 25221048
LIMIT = 100
MAX_BYTES = 10 * 1024 * 1024
EXPECTED_HASH = "c701cfadfe7f5c5f74a1bb3fe9986edadebb3aa846a76349498d1c2e47fc45a9"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_page(token, page, opener=None):
    query = urllib.parse.urlencode({
        "q": f"conceptrecid:{CONCEPT}", "all_versions": "true",
        "page": page, "size": LIMIT,
    })
    request = urllib.request.Request(
        BASE + "?" + query,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/json",
                 "User-Agent": "Causari-Zenodo-Inventory/1.0 (+https://causari.dev; info@croviatrust.com)"},
        method="GET",
    )
    opener = opener or urllib.request.build_opener(NoRedirect())
    with opener.open(request, timeout=30) as response:
        if response.status != 200 or response.geturl() != request.full_url:
            raise ValueError("unexpected response")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("response too large")
    result = json.loads(raw)
    if not isinstance(result, list) or len(result) > LIMIT:
        raise ValueError("unexpected collection")
    return result


def summarize(expected, fetch):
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
        return {"state": "query_unconfirmed", "write_allowed": False}
    if not drafts:
        return {"state": "no_draft_returned", "write_allowed": False}
    if len(drafts) != 1:
        return {"state": "multiple_drafts_stop", "write_allowed": False}
    return assess(expected, drafts[0])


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
        result = summarize(load_expected(), lambda page: get_page(token, page))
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
