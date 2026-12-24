#!/usr/bin/env python3
"""Read-only publication preview. No credentials, uploads or history downloads."""
import hashlib
import json
import re
import sys
import urllib.request

HF = "https://huggingface.co"
REPO = "CroviaResearch/causari-survival"
INFO = f"{HF}/api/datasets/{REPO}"
RESOLVE = f"{HF}/datasets/{REPO}/resolve"
SITE = "https://causari.dev/reports/survival"
SCHEMA = "causari.survival_dataset.v1"
LIMIT = 8 * 1024 * 1024
ID = re.compile(r"[0-9]{4}/[0-9]{2,}")
AUDIT = re.compile(r"repos/[A-Za-z0-9_.-]+[.]json")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def get(url):
    # All URLs are constructed from fixed public origins and checked IDs.
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read(LIMIT + 1)
    require(len(data) <= LIMIT, "response exceeds preview size limit")
    return data

def ident(data, item):
    if item.get("lfs"):
        return (len(data) == item["lfs"]["size"] and
                hashlib.sha256(data).hexdigest() == item["lfs"]["sha256"])
    return (len(data) == item["size"] and
            hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest() == item["blobId"])

def key(report_id):
    require(isinstance(report_id,str) and ID.fullmatch(report_id), "invalid report ID")
    return tuple(map(int, report_id.split("/")))

def audit_refs(report):
    rows = (report.get("repositories") or []) + (report.get("not_aggregated") or [])
    refs = []
    for row in rows:
        path = row.get("audit_file")
        require(isinstance(path,str) and AUDIT.fullmatch(path), "invalid audit reference")
        refs.append(path)
    require(len(refs) == len(set(refs)), "duplicate audit reference")
    return refs

def run(fetch=get):
    parent = json.loads(fetch(INFO))["sha"]
    require(isinstance(parent,str) and re.fullmatch(r"[a-f0-9]{40}", parent), "invalid parent")
    tree = json.loads(fetch(f"{INFO}/revision/{parent}?blobs=true"))
    require(tree["sha"] == parent, "parent changed")
    files = {}
    for item in tree["siblings"]:
        p = item["rfilename"]
        require(p not in files and item.get("size") is not None and
                item.get("blobId"), "incomplete inventory")
        files[p] = item
    def pinned(path):
        require(path in files, f"missing {path}")
        data = fetch(f"{RESOLVE}/{parent}/{path}")
        require(ident(data, files[path]), f"digest mismatch: {path}")
        return data

    manifest = json.loads(pinned("manifest.json"))
    require(manifest["schema"] == SCHEMA, "unsupported manifest schema")
    reports = manifest["reports"]
    require(isinstance(reports,list) and reports and
            [key(r) for r in reports] == sorted(set(key(r) for r in reports)),
            "invalid manifest report order")
    old_id = reports[-1]
    require(manifest["latest"] == old_id, "manifest latest mismatch")
    require(manifest["rows"]["reports"] == len(reports), "report count mismatch")
    require(all(f"raw/{r}/report.json" in files for r in reports),
            "historic report missing")
    for path in ("data/reports.jsonl", "data/repositories.jsonl", "data/agents.jsonl"):
        require(path in files, f"missing derived table: {path}")
    old_path = f"raw/{old_id}/report.json"
    old = pinned(old_path)
    old_report = json.loads(old)
    require(old_report["id"] == old_id, "mirrored report identity mismatch")
    require(all(f"raw/{old_id}/{r}" in files for r in audit_refs(old_report)),
            "latest mirrored audit absent")
    old_site = fetch(f"{SITE}/{old_id}/report.json")
    require(old_site == old, "mirrored report differs from dated public source")
    latest = fetch(f"{SITE}/latest.json")
    report = json.loads(latest)
    new_id = report["id"]
    require(key(new_id) >= key(old_id), "public source regressed")
    refs = audit_refs(report)
    if new_id == old_id:
        require(latest == old, "latest source changed for historical report")
    else:
        require(latest == fetch(f"{SITE}/{new_id}/report.json"),
                "latest source differs from dated report")
    require(json.loads(fetch(INFO))["sha"] == parent, "HF HEAD changed; rerun")
    require(fetch(f"{SITE}/latest.json") == latest, "source changed during preview; rerun")
    return {
        "status": "in_sync" if new_id == old_id else "new_report_needs_review",
        "hf_parent": parent, "hf_latest": old_id, "source_latest": new_id,
        "source_sha256": hashlib.sha256(latest).hexdigest(),
        "manifest_reports": len(reports), "historic_raw_paths":
            sum(p.startswith("raw/") for p in files),
        "latest_source_audit_references": len(refs),
        "historical_raw_bytes_rechecked": False,
        "published": False,
    }

def main():
    try:
        result = run()
    except Exception as error:
        print(f"Preview failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    if result["status"] != "in_sync":
        print("Review required: create a separately authorized append-only candidate.", file=sys.stderr)
        return 2
    return 0
if __name__ == "__main__":
    sys.exit(main())
