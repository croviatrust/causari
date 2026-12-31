# Read-only recovery inventory

The frozen expected payloads for reports 2026/15 and 2026/16 originate from
main commit 57ce27ac5676d230fe6a6f3692893c2018bffd0d. The manifest contains
66 and 67 payload entries respectively, excluding the generated MANIFEST.json.
The report and payload SHA-256 digests are retained; Zenodo file inventory MD5
and byte lengths are transport indicators only, not independent verification.

The workflow is manual-only on the repository's main branch. It requests
contents: read, checks out only this directory, does not persist credentials,
and supplies the existing ZENODO_TOKEN only to the inventory step. It performs
bounded HTTPS GET requests to the documented deposition list endpoint, with
redirects disabled. It looks only for concept 22863965, and requires known
public record 25221048 as a positive control for the query. A failed query,
unknown schema, repeated record, multiple drafts, or incomplete inventory
requires human review. No raw API data, identifiers of private drafts, filenames,
headers, metadata or tokens are printed or stored as artifacts. The result is a
limited aggregate, never authorization to modify anything.

No deposit is created, deleted, published, updated or downloaded. No HF sync,
release or existing workflow change. An empty result without a positive control
is inconclusive. Even a confirmed no-draft response is not a guarantee against
a delayed or unindexed deposit. Separately verify manifest and actual content
SHA-256 before considering any subsequent recovery. Never retry a mutation
automatically after an ambiguous response.

Local offline checks: cd scripts/zenodo_inventory && python3 -m unittest -v
API reference: https://developers.zenodo.org/#list
