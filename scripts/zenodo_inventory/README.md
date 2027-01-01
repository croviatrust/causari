# Read-only recovery inventory

The frozen expected payloads for reports 2026/15 and 2026/16 originate from
main commit 57ce27ac5676d230fe6a6f3692893c2018bffd0d. The manifest contains
66 and 67 payload entries respectively, excluding the generated MANIFEST.json.
The report and payload SHA-256 digests are retained; Zenodo file inventory MD5
and byte lengths are transport indicators only, not independent verification.

The workflow is manual-only on the repository's main branch. It requests
contents: read, checks out only this directory, does not persist credentials,
and supplies the existing ZENODO_TOKEN only to the inventory step. It performs
bounded HTTPS GET requests to the documented deposition API, with redirects
disabled. It looks only for concept 22863965, and requires known public record
25221048 as a positive control for the query. A failed query, unknown schema,
repeated record, multiple drafts, or incomplete inventory requires review.

## Point-read extension

The initial list-only run (53101536330) returned one unsubmitted candidate,
zero listed files and no report.json. It stopped without identifying the draft.
An empty embedded list is not proof that the dedicated file inventory is empty.

When and only when the series returns exactly one unsubmitted draft and
the positive control is present, the diagnostic now:

1. Reads that specific deposition through GET /api/deposit/depositions/{id}.
   It verifies the returned numeric ID, concept, unsubmitted state and a
   modification marker. It does not use any URL or link provided by the API.
2. Reads the documented GET /api/deposit/depositions/{id}/files collection.
3. Reads the same deposition again. Scope, unsubmitted state and modification
   marker must still agree. Any embedded point-detail file inventory that is
   present must agree by name, size and MD5 with the dedicated collection.
4. Reports sanitized aggregate counts for the original series view, both
   point-detail views and the direct file listing. A missing embedded view is
   null, not zero; a discrepancy between the series and stable point views is
   explicitly indicated. A changing detail or disagreement between point views
   stops classification. The dedicated list is only an observation of the API.
5. Applies the existing transport comparison to the direct collection only.
   If the dedicated endpoint returns an empty inventory, the report identity
   remains unknown. A matching report.json identifies a probable transport
   payload, not proof of actual bytes, correctness, publication or any right to
   write.

No raw API data, identifiers of private drafts, filenames, headers, metadata
or tokens are printed or stored as artifacts. The result is a limited aggregate,
never authorization to modify anything. Neither presentation of a title nor
the creation/modification time is used as evidence of report identity.

No deposit is created, deleted, published, updated or downloaded. No HF sync,
release or existing workflow change. An empty result without a positive control
is inconclusive. Even a confirmed no-draft response is not a guarantee against
a delayed or unindexed deposit. Separately verify manifest and actual content
SHA-256 before considering any subsequent recovery. Never retry a mutation
automatically after an ambiguous response.

Local offline checks: cd scripts/zenodo_inventory && python3 -m unittest -v
API reference: https://developers.zenodo.org/#list
