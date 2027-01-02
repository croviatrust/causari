#!/usr/bin/env python3
"""Reconstruct the exact reviewed recovery inputs with public GET requests only."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
PARENT = "cf3380641a3fce67fe8ab6a361edc7794d911dc0"
HF = "https://huggingface.co/api/datasets/CroviaResearch/causari-survival"
RESOLVE = "https://huggingface.co/datasets/CroviaResearch/causari-survival/resolve/" + PARENT + "/"
GH = "https://raw.githubusercontent.com/croviatrust/causari/"
G16 = "97f5eda4701eb8f37e50a7026be552ff547a691e"
G15 = "d28d93d111e7a03e6e57ae7f142501042131d629"
ORIG = "4fccbf3e7b5b5ab047cd7f5a79e60562242b34c2"
TREE = "f5d90bbff60ea0844d7584d828ccadc3ba0bb55085055a77509331b98abf0014"
SIB = "585f94761974d8894dbb858ae6d382ca580465e6bfdd2c6673e49bb970df6c9d"
BUILDER = "bb82c10f94c029c00e4c2ef06ba632c6b3d2f050f57e9cb5a6a4d3946c636136"
MANIFEST = "8ddddc77fb83681062edadaa5aabc375fda82ce593d1ec74cba6d3fa6f105f76"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def get(url, limit=64 * 1024 * 1024):
    require(url.startswith((HF + "/", RESOLVE, GH)), "unexpected public source")
    with urllib.request.urlopen(urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as response:
        data = response.read(limit + 1)
    require(len(data) <= limit, "download exceeded bound")
    return data


def write(path, data):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.exists() and not path.is_symlink(), "restore requires clean workspace")
    with path.open("xb") as f:
        f.write(data)


def pinned(path, url, expected, fetch=get):
    data = fetch(url)
    require(sha(data) == expected, "source digest differs: " + path)
    write(path, data)


def restore(fetch=get):
    require(sha((ROOT / "input/zenodo16/MANIFEST.json").read_bytes()) == MANIFEST, "archive manifest drift")
    tree = json.loads(fetch(HF + "/tree/" + PARENT + "?recursive=true&expand=false"))
    revision = json.loads(fetch(HF + "/revision/" + PARENT))
    require(revision["sha"] == PARENT, "parent revision differs")
    tree_bytes = encode(tree)
    # The reviewed siblings capture had no trailing newline.
    siblings_bytes = encode(revision["siblings"])[:-1]
    require(sha(tree_bytes) == TREE and sha(siblings_bytes) == SIB, "frozen inventory capture differs")
    write("baseline/hf-tree.json", tree_bytes)
    write("baseline/hf-siblings.json", siblings_bytes)
    pinned("source/base/scripts/survival_dataset.py", GH + G16 + "/scripts/survival_dataset.py", BUILDER, fetch)
    import prepare as p
    entries = p.inventory(tree, revision["siblings"])
    paths = sorted(p.META | {f"raw/2026/{i:02}/report.json" for i in range(1, 16)})
    def baseline(path):
        item = entries[path]
        data = fetch(RESOLVE + path, item["size"])
        require(len(data) == item["size"] and (sha(data) == item["lfs"]["oid"] if "lfs" in item else p.gitblob(data) == item["oid"]), "baseline identity differs: " + path)
        write("baseline/" + path, data)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(baseline, paths))
    old15 = (ROOT / "baseline/raw/2026/15/report.json").read_bytes()
    require(sha(old15) == p.REPORT_HASHES["report15-original"], "historical report differs")
    write("input/report15-zenodo.json", old15)
    for path, ref, number, key in [
        ("input/report15-canonical.json", G15, 15, "report15-canonical"),
        ("input/report16-canonical.json", G16, 16, "report16-canonical"),
        ("input/zenodo16/report.json", ORIG, 16, "report16-original"),
    ]:
        pinned(path, GH + ref + f"/site/reports/survival/2026/{number}/report.json", p.REPORT_HASHES[key], fetch)
    print("Frozen inventory, builder, 21 baseline files and DOI reports restored; GET only.")


if __name__ == "__main__":
    restore()
