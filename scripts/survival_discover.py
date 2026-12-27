#!/usr/bin/env python3
"""Find the public repositories where AI writes code, for the Survival Report.

The report measures the repositories listed in ``.github/survival-repos.txt``.
This script fills that list from the GitHub commit search API: it looks for
public commits that carry the same trailers and author identities that
``re audit`` classifies as VERIFIED (``src/audit.rs``, method page §1),
counts the matching commits per repository, and keeps the repositories with
the most of them. The selection rule is stated here, written into
``.github/survival-discovery.json`` next to the counts it was made from, and
disclosed on the method page. It selects the sample; it never appears on a
report page, where rows stay alphabetical.

Selection rule
    1. Sample. For every signal below, fetch the most recent matching
       public, non-merge commits (``GET /search/commits``,
       ``sort=author-date``, up to ``--pages`` × ``--per-page`` results; the
       API stops at 1,000). Aggregate by ``repository.full_name``
       (case-insensitive), counting distinct commit SHAs.
    2. Stars first. A repository seen at least ``--candidate-min`` times
       is a candidate (at most ``--verify-max`` of them, most sampled
       first). ``GET /repos`` reads stars, archived and whether the
       repository is still there. Forks, archived repositories, opt-outs,
       repositories that are gone, and repositories under ``--min-stars``
       cannot enter the list, so they are not search-counted. On
       2026-09-27 that was 383 of 400 candidates, and counting them anyway
       is what made the 2026-10-11 run hit its two hour limit and write
       nothing.
    3. Count. For each repository that can still enter, and each signal it
       was seen with, ask ``GET /search/commits?q=repo:<owner/repo> <signal>``
       for its ``total_count``. A repository's count is the sum over its
       signals (a commit carrying two signals counts twice). Keep those
       with at least ``--floor`` matching commits (the sample floor, 5).
    4. Order by ``stargazers_count``, then matching commits, then name;
       keep the hand-picked seeds already in the list; fill up to
       ``--limit`` repositories.
    5. Retain. The sample is a moving window, so a repository discovered
       in an earlier week can miss it without anything having changed
       there. Every previously discovered repository the sample missed is
       counted again repository-wide (step 3, after the same star gate,
       with the signals it was found with) and kept while it passes the
       floors. It leaves the list through
       the floors, an opt-out or disappearance from GitHub, never through
       the luck of the sample; ``left_list`` in the JSON names the ones
       that left and ``retained`` the ones kept this way.

Outputs
    .github/survival-repos.txt        header and seeds kept verbatim, then a
                                      ``# discovered <date> …`` line and the
                                      discovered repositories, alphabetical
    .github/survival-discovery.json   per repository: commits found per
                                      signal, sampled commits, stars,
                                      discovered_at, and what was dropped

Usage::

    GITHUB_TOKEN=… python3 scripts/survival_discover.py [--limit 100] [--floor 5] [--min-stars 100] [--pages 10] [--dry-run]

Standard library only. Search endpoints allow 30 requests per minute with a
token (10 without); the script paces itself and sleeps on 403/429 as the
``Retry-After`` / ``X-RateLimit-Reset`` headers say. Counting only the
repositories that can still enter the list keeps a run well inside the
job limit. ``--deadline-minutes`` (default 90) stops a run that is still
going and leaves the list unchanged, recording ``last_attempt`` instead.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from survival_report import read_optout  # noqa: E402  same opt-out semantics as the report

API = "https://api.github.com"
SCHEMA = "causari.survival_discovery.v1"
USER_AGENT = "causari-survival-discover/1.0 (+https://causari.dev/method)"
MARKER = "# discovered "
FLOOR = 5
MIN_STARS = 100
LIMIT = 100
PAGES = 10
PER_PAGE = 100
CANDIDATE_MIN = 2
VERIFY_MAX = 400
SEARCH_PACE_S = 2.1  # 30 requests per minute, with a margin
MAX_WAIT_S = 300  # cap on fallback backoff only, never on a server-specified delay
MAX_SEARCH_PACE_S = 60.0

# The signals `re audit` classifies as VERIFIED (src/audit.rs: detect_ai,
# coauthor_agent, coauthor_is_vendor_identity; site/method.html §1), as
# commit-search queries. Free text matches the commit message; `author-*`
# qualifiers match the author identity. A search hit is a candidate, not a
# measurement: the audit re-reads every commit of the clone.
SIGNALS: dict[str, str] = {
    # Co-Authored-By naming a known agent identity
    "co-authored-by:claude": '"Co-Authored-By: Claude"',
    "co-authored-by:copilot": '"Co-Authored-By: Copilot"',
    "co-authored-by:aider": '"Co-Authored-By: aider"',
    "co-authored-by:codex": '"Co-Authored-By: Codex"',
    "co-authored-by:chatgpt": '"Co-Authored-By: ChatGPT"',
    "co-authored-by:openhands": '"Co-Authored-By: openhands"',
    "co-authored-by:cursor-agent": '"Co-Authored-By: Cursor Agent"',
    "co-authored-by:devin-ai-integration": '"Co-Authored-By: devin-ai-integration[bot]"',
    "co-authored-by:google-labs-jules": '"Co-Authored-By: google-labs-jules[bot]"',
    "co-authored-by:gemini-code-assist": '"Co-Authored-By: gemini-code-assist[bot]"',
    # Structured provenance trailers
    "trailer:drafted-with": '"Drafted-With:"',
    "trailer:executed-by": '"Executed-By:"',
    "trailer:ai-model": '"AI-Model:"',
    "trailer:ai-agent": '"AI-Agent:"',
    "trailer:ai-tool": '"AI-Tool:"',
    "trailer:ai-assisted": '"AI-Assisted: yes"',
    "trailer:assisted-by": '"Assisted-by:"',
    # Author identity of a known agent
    "author:noreply@anthropic.com": "author-email:noreply@anthropic.com",
    "author:aider": "author-name:aider",
    "author:copilot-swe-agent": 'author-name:"copilot-swe-agent[bot]"',
    "author:devin-ai-integration": 'author-name:"devin-ai-integration[bot]"',
    "author:openhands": "author-email:openhands@all-hands.dev",
    "author:cursoragent": "author-email:cursoragent@cursor.com",
    "author:google-labs-jules": 'author-name:"google-labs-jules[bot]"',
}
QUALIFIERS = "is:public merge:false"

Fetch = Callable[[str], tuple[int, dict[str, str], bytes]]


# ----------------------------------------------------------------------------- http

def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def token_from_env() -> str | None:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None


def urllib_fetch(url: str, token: str | None = None) -> tuple[int, dict[str, str], bytes]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT, "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read() if e.fp else b""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, {"error": str(e)}, b""


def sample_url(query: str, page: int, per_page: int, until: str) -> str:
    # `author-date:<=today` keeps commits with a clock set in the future from
    # sitting at the top of a newest-first list forever.
    q = urllib.parse.urlencode({"q": f"{query} {QUALIFIERS} author-date:<={until}", "sort": "author-date", "order": "desc",
                                "per_page": per_page, "page": page})
    return f"{API}/search/commits?{q}"


def count_url(full_name: str, query: str) -> str:
    q = urllib.parse.urlencode({"q": f"repo:{full_name} {query} {QUALIFIERS}", "per_page": 1})
    return f"{API}/search/commits?{q}"


def repo_url(full_name: str) -> str:
    return f"{API}/repos/{full_name}"


class Client:
    """GET JSON from the API with pacing, rate-limit sleeps and retries.
    `fetch` and `sleep` are injectable so the tests run without network."""

    def __init__(self, fetch: Fetch, sleep: Callable[[float], None] | None = None, pace_s: float = SEARCH_PACE_S,
                 log: Callable[[str], None] | None = None) -> None:
        self.fetch = fetch
        self.sleep = sleep or (lambda s: time.sleep(s))
        self.pace_s = pace_s
        self.log = log or (lambda s: print(s, file=sys.stderr))
        self.requests = 0
        self.search_requests = 0
        self.waited_s = 0.0
        self.deadline_at: float | None = None
        self.stopped_stage: str | None = None
        self.stop_reason: str | None = None
        self.rate_limit_events = 0
        self.reset_at: dict[bool, float] = {}

    def stop(self, stage: str, reason: str) -> None:
        if self.stopped_stage is None:
            self.stopped_stage = stage
            self.stop_reason = reason
            self.log(f"survival_discover: stopping at {stage} ({reason}); the list will not be replaced")

    def out_of_time(self, stage: str) -> bool:
        """True once `deadline_at` (monotonic) has passed. The first call
        records the stage. A run that stops here must not replace the list."""
        if self.stopped_stage is not None:
            return True
        if self.deadline_at is None or time.monotonic() < self.deadline_at:
            return False
        self.stop(stage, "deadline")
        return True

    def bounded_sleep(self, seconds: float, stage: str) -> bool:
        """Sleep `seconds`, but not past the deadline. True means the run
        has stopped and the caller must not start another request."""
        if self.deadline_at is not None:
            remaining = self.deadline_at - time.monotonic()
            if remaining <= 0 or seconds > remaining:
                if remaining > 0:
                    self.sleep(remaining)
                    self.waited_s += remaining
                self.stop(stage, "deadline")
                return True
        self.sleep(seconds)
        return False

    def wait_for(self, status: int, headers: dict[str, str], attempt: int = 0) -> float | None:
        """Respect server delays in full; back off exponentially without them."""
        if status not in (403, 429):
            return None
        remaining = headers.get("x-ratelimit-remaining")
        retry_after = headers.get("retry-after", "").strip()
        reset = headers.get("x-ratelimit-reset", "").strip()
        delays = []
        if retry_after.isdigit():
            delays.append(max(1.0, float(retry_after)))
        if reset.isdigit() and remaining == "0":
            delays.append(max(1.0, float(reset) - time.time() + 1))
        if delays:
            return max(delays)
        return min(MAX_WAIT_S, 60.0 * 2 ** attempt)

    def get_json(self, url: str, pace: bool = False, attempts: int = 4) -> tuple[int, Any]:
        for attempt in range(attempts):
            if self.out_of_time("request"):
                return 0, None
            cooldown = max(0.0, self.reset_at.pop(pace, 0.0) - time.time())
            delay = max(cooldown, self.pace_s if pace and self.search_requests else 0.0)
            if delay and self.bounded_sleep(delay, "request"):
                return 0, None
            if self.out_of_time("request"):
                return 0, None
            if pace:
                self.search_requests += 1
            self.requests += 1
            status, headers, body = self.fetch(url)
            if self.out_of_time("request"):
                return 0, None
            wait = self.wait_for(status, headers, attempt)
            if wait is not None:
                self.rate_limit_events += 1
                # A repeated burst after a successful retry is still too fast.
                # Slow subsequent search requests for the rest of this run.
                if pace:
                    self.pace_s = max(self.pace_s, min(MAX_SEARCH_PACE_S, max(7.0, self.pace_s + 3.0)))
                self.log(f"survival_discover: rate limited (HTTP {status}); retry delay {wait:.0f} s, search pace {self.pace_s:.1f} s")
                if attempt + 1 == attempts:
                    self.stop("request", "rate_limit")
                    return 0, None
                if self.bounded_sleep(wait, "request"):
                    return 0, None
                self.waited_s += wait
                continue
            if status >= 500 or status == 0:
                self.log(f"survival_discover: HTTP {status} for {url.split('?')[0]}; retry {attempt + 1}/{attempts}")
                if attempt + 1 == attempts:
                    self.stop("request", "request_failed")
                    return 0, None
                if self.bounded_sleep(min(60.0, 5.0 * (attempt + 1)), "request"):
                    return 0, None
                continue
            reset = headers.get("x-ratelimit-reset", "").strip()
            if headers.get("x-ratelimit-remaining") == "0" and reset.isdigit():
                self.reset_at[pace] = float(reset) + 1
            try:
                return status, json.loads(body.decode("utf-8")) if body else None
            except ValueError:
                return status, None
        self.stop("request", "request_failed")
        return 0, None


# ----------------------------------------------------------------------------- stage 1: sample

def search_signal(client: Client, name: str, query: str, pages: int, per_page: int, until: str) -> tuple[list[dict[str, Any]], bool]:
    """All commit items for one signal, newest first, and whether GitHub
    flagged the result as incomplete or the paging stopped early."""
    items: list[dict[str, Any]] = []
    incomplete = False
    for page in range(1, pages + 1):
        if client.out_of_time(f"sample:{name}"):
            incomplete = True
            break
        status, data = client.get_json(sample_url(query, page, per_page, until), pace=True)
        if status != 200 or not isinstance(data, dict):
            # Only the documented 1,000-result cap is a normal end.
            if status != 422 or (page - 1) * per_page < 1000:
                client.stop(f"sample:{name}", "sample_failed")
                client.log(f"survival_discover: {name}: page {page} returned HTTP {status}; stopping this signal")
                incomplete = True
            break
        batch = data.get("items") or []
        incomplete = incomplete or bool(data.get("incomplete_results"))
        items.extend(i for i in batch if isinstance(i, dict))
        if len(batch) < per_page:
            break
    return items, incomplete


def aggregate(found: dict[str, list[dict[str, Any]]]) -> dict[str, dict[str, Any]]:
    """Per repository (lower-cased key): distinct sampled commits, sampled
    commits per signal, the name as GitHub writes it, the fork flag and
    whatever star count or archived flag the search result carried."""
    repos: dict[str, dict[str, Any]] = {}
    for signal, items in found.items():
        for item in items:
            repo = item.get("repository") or {}
            full = repo.get("full_name")
            sha = item.get("sha")
            if not isinstance(full, str) or "/" not in full or not isinstance(sha, str):
                continue
            key = full.lower()
            r = repos.setdefault(key, {"repo": full, "shas": set(), "sampled_by_signal": {}, "fork": bool(repo.get("fork")),
                                       "stars": repo.get("stargazers_count"), "archived": repo.get("archived")})
            if sha in r["shas"]:
                continue
            r["shas"].add(sha)
            r["sampled_by_signal"][signal] = r["sampled_by_signal"].get(signal, 0) + 1
            if r["stars"] is None and repo.get("stargazers_count") is not None:
                r["stars"] = repo.get("stargazers_count")
            if r["archived"] is None and repo.get("archived") is not None:
                r["archived"] = repo.get("archived")
    for r in repos.values():
        r["sampled"] = len(r["shas"])
        r["sampled_by_signal"] = dict(sorted(r["sampled_by_signal"].items()))
        # Without stage 2 the sampled counts are the counts.
        r["commits"] = r["sampled"]
        r["by_signal"] = dict(r["sampled_by_signal"])
        del r["shas"]
    return repos


# ----------------------------------------------------------------------------- stage 2: count

def candidates(repos: dict[str, dict[str, Any]], candidate_min: int, verify_max: int) -> list[dict[str, Any]]:
    cands = [r for r in repos.values() if r["sampled"] >= candidate_min and not r.get("fork")]
    cands.sort(key=lambda r: (-r["sampled"], r["repo"].lower()))
    return cands[:verify_max]


def verify_counts(client: Client, cands: list[dict[str, Any]], signals: dict[str, str]) -> list[str]:
    """Replace each candidate's sampled counts by the repository-wide
    `total_count` of every signal it was sampled with. Returns the
    repositories whose counts could not be verified (kept with sampled
    counts, flagged)."""
    unverified: list[str] = []
    for r in cands:
        if client.out_of_time("count"):
            break
        by_signal: dict[str, int] = {}
        ok = True
        for name in r["sampled_by_signal"]:
            if client.out_of_time("count"):
                break
            status, data = client.get_json(count_url(r["repo"], signals[name]), pace=True)
            if client.stopped_stage:
                break
            if status != 200 or not isinstance(data, dict) or not isinstance(data.get("total_count"), int):
                ok = False
                break
            by_signal[name] = data["total_count"]
            if data.get("incomplete_results"):
                r["incomplete"] = True
        if client.stopped_stage:
            break
        if ok:
            r["by_signal"] = by_signal
            r["commits"] = sum(by_signal.values())
            r["verified"] = True
        else:
            r["verified"] = False
            unverified.append(r["repo"])
    return unverified


# ----------------------------------------------------------------------------- details and selection

def complete_details(client: Client, rows: list[dict[str, Any]]) -> list[str]:
    """Search results carry `fork` but not `stargazers_count` or `archived`;
    GET /repos/<full_name> fills them in (core limit, 5,000/h). Returns the
    repositories that no longer resolve (renamed away, deleted, private):
    they are dropped."""
    unavailable: list[str] = []
    for r in rows:
        if client.out_of_time("details"):
            break
        if r["stars"] is not None and r["archived"] is not None:
            continue
        status, data = client.get_json(repo_url(r["repo"]))
        if status in (404, 451):
            unavailable.append(r["repo"])
            continue
        if status != 200 or not isinstance(data, dict):
            # keep the candidate with what the search said; stars 0 means unknown here
            r["stars"] = r["stars"] if r["stars"] is not None else 0
            r["archived"] = bool(r["archived"])
            r["details"] = f"HTTP {status}"
            continue
        r["stars"] = int(data.get("stargazers_count") or 0)
        r["archived"] = bool(data.get("archived"))
        r["fork"] = bool(data.get("fork")) or r["fork"]
        if data.get("private"):
            unavailable.append(r["repo"])
            continue
        full = data.get("full_name")
        if isinstance(full, str) and full.lower() != r["repo"].lower():
            r["renamed_from"] = r["repo"]
            r["repo"] = full
    return unavailable


def resolve_seeds(client: Client, seeds: list[str]) -> dict[str, str]:
    """The hand-picked seeds through the same GET /repos: a seed listed under
    a name GitHub now redirects (All-Hands-AI/OpenHands → OpenHands/OpenHands)
    must not be discovered a second time under its new name. Returns
    {seed as listed: canonical full_name} for the seeds whose name changed;
    seeds that do not resolve are left as listed (the clone still follows
    the redirect, or the audit fails and the report says so)."""
    renamed: dict[str, str] = {}
    for s in seeds:
        status, data = client.get_json(repo_url(s))
        if status != 200 or not isinstance(data, dict):
            continue
        full = data.get("full_name")
        if isinstance(full, str) and full.lower() != s.lower():
            renamed[s] = full
    return renamed


def retain_previous(previous_json: dict[str, Any], previous: list[str], cands: list[dict[str, Any]],
                    signals: dict[str, str]) -> list[dict[str, Any]]:
    """Rows for the previously discovered repositories the week's sample
    missed, ready for `verify_counts`: sampled 0, to be counted with the
    signals they were found with last time (all signals when the record
    has none). A repository the sample did find is a candidate already and
    is not repeated. Seeds are not in `previous` (they live above the
    marker)."""
    cand_keys = {r["repo"].lower() for r in cands}
    prev_rows = {r["repo"].lower(): r for r in (previous_json.get("repositories") or [])
                 if isinstance(r, dict) and isinstance(r.get("repo"), str) and not r.get("seed")}
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for name in previous:
        k = name.lower()
        if k in cand_keys or k in seen:
            continue
        seen.add(k)
        prev = prev_rows.get(k) or {}
        found_with = [s for s in (prev.get("by_signal") or {}) if s in signals] or list(signals)
        out.append({"repo": prev.get("repo") or name, "sampled": 0, "sampled_by_signal": {s: 0 for s in found_with},
                    "commits": 0, "by_signal": {}, "fork": False, "stars": None, "archived": None, "retained": True})
    return out


def rank_key(r: dict[str, Any]) -> tuple[int, int, str]:
    return (-int(r.get("stars") or 0), -int(r["commits"]), r["repo"].lower())


def select(rows: list[dict[str, Any]], seeds: list[str], optout: set[str], floor: int, limit: int,
           unavailable: list[str], min_stars: int = MIN_STARS,
           seed_names: dict[str, str] | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Apply floor, exclusions and the limit. Returns the discovered
    repositories in selection order (seeds excluded) and an account of what
    was dropped. `seed_names` maps a seed to its canonical name when GitHub
    renamed it; both spellings count as the seed."""
    seed_keys = {s.lower() for s in seeds} | {c.lower() for c in (seed_names or {}).values()}
    gone = {u.lower() for u in unavailable}
    dropped: dict[str, Any] = {"below_floor": 0, "below_stars": [], "fork": [], "archived": [], "opted_out": [],
                               "unavailable": sorted(unavailable, key=str.lower), "over_limit": [], "seed_duplicates": []}
    eligible: list[dict[str, Any]] = []
    for r in rows:
        if r["commits"] < floor:
            dropped["below_floor"] += 1
            continue
        if r["repo"].lower() in gone or (r.get("renamed_from") or "").lower() in gone:
            continue
        if int(r.get("stars") or 0) < min_stars:
            dropped["below_stars"].append(r["repo"])
            continue
        if r.get("fork"):
            dropped["fork"].append(r["repo"])
            continue
        if r.get("archived"):
            dropped["archived"].append(r["repo"])
            continue
        if r["repo"].lower() in optout:
            dropped["opted_out"].append(r["repo"])
            continue
        eligible.append(r)
    # Case-insensitive dedupe, also after renames resolved through GET /repos.
    seen: dict[str, dict[str, Any]] = {}
    for r in sorted(eligible, key=rank_key):
        k = r["repo"].lower()
        if k in seen:
            seen[k]["commits"] += r["commits"]
            for s, n in r["by_signal"].items():
                seen[k]["by_signal"][s] = seen[k]["by_signal"].get(s, 0) + n
        else:
            seen[k] = r
    ranked = sorted(seen.values(), key=rank_key)
    room = max(0, limit - len(seeds))
    discovered = [r for r in ranked if r["repo"].lower() not in seed_keys]
    dropped["seed_duplicates"] = [r["repo"] for r in ranked if r["repo"].lower() in seed_keys
                                  and r["repo"].lower() not in {s.lower() for s in seeds}]
    dropped["over_limit"] = [r["repo"] for r in discovered[room:]]
    for k in ("below_stars", "fork", "archived", "opted_out", "seed_duplicates"):
        dropped[k].sort(key=str.lower)
    return discovered[:room], dropped


# ----------------------------------------------------------------------------- the list file

def split_list(text: str) -> tuple[list[str], list[str], list[str]]:
    """(head lines kept verbatim, seed repositories, previously discovered
    repositories). Everything before the `# discovered` marker is the hand-
    picked part of the list; everything after it was written by this script."""
    lines = text.splitlines()
    idx = next((i for i, l in enumerate(lines) if l.startswith(MARKER)), len(lines))
    head = lines[:idx]
    seeds = [l.strip() for l in head if l.strip() and not l.strip().startswith("#")]
    previous = [l.strip() for l in lines[idx:] if l.strip() and not l.strip().startswith("#")]
    while head and not head[-1].strip():
        head.pop()
    return head, seeds, previous


def render_list(head: list[str], discovered: list[str], date: str, floor: int, min_stars: int = MIN_STARS) -> str:
    names = sorted(discovered, key=str.lower)
    out = list(head)
    out.append(f"{MARKER}{date} by scripts/survival_discover.py: {len(names)} repositories, the most-starred public "
               f"repositories with ≥{floor} AI-attributed commits found via GitHub commit search and ≥{min_stars} stars")
    out.append("# Alphabetical. Counts per signal and the selection rule: .github/survival-discovery.json")
    out.extend(names)
    return "\n".join(out) + "\n"


def profile_block(r: dict[str, Any], min_stars: int, optout: set[str], gone: set[str]) -> str | None:
    """Why this repository cannot enter the list, or None when it still can.
    `unavailable` is reported through `gone`, not as a block, so the dropped
    list stays the one `select` already publishes."""
    key = r["repo"].lower()
    renamed = (r.get("renamed_from") or "").lower()
    if key in gone or (renamed and renamed in gone):
        return "unavailable"
    if r.get("fork"):
        return "fork"
    if r.get("archived"):
        return "archived"
    if key in optout or (renamed and renamed in optout):
        return "opted_out"
    if int(r.get("stars") or 0) < min_stars:
        return "below_stars"
    return None


def gate_before_count(client: Client, rows: list[dict[str, Any]], min_stars: int,
                      optout: set[str]) -> tuple[list[dict[str, Any]], list[tuple[str, str]], list[str]]:
    """Read stars before spending search quota. Returns the rows still worth
    a repository-wide count, the (reason, name) pairs that are not, and the
    names GitHub no longer serves."""
    if not rows or min_stars <= 0:
        return rows, [], []
    unavailable = complete_details(client, rows)
    if client.stopped_stage:
        return [], [], unavailable
    gone = {u.lower() for u in unavailable}
    keep: list[dict[str, Any]] = []
    blocked: list[tuple[str, str]] = []
    for r in rows:
        reason = profile_block(r, min_stars, optout, gone)
        if reason is None:
            keep.append(r)
        elif reason != "unavailable":
            blocked.append((reason, r["repo"]))
    return keep, blocked, unavailable


def _unfinished(client: Client, now: str) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "discovered_at": now,
        "requests": client.requests,
        "search_requests": client.search_requests,
        "rate_limit_events": client.rate_limit_events,
        "search_pace_seconds": client.pace_s,
        "run": {"finished": False, "reason": client.stop_reason or "deadline", "stage": client.stopped_stage or "deadline"},
        "_replace_list": False,
        "_list_text": "",
    }


# ----------------------------------------------------------------------------- run

def discover(client: Client, root: Path, floor: int = FLOOR, limit: int = LIMIT, pages: int = PAGES, per_page: int = PER_PAGE,
             min_stars: int = MIN_STARS,
             candidate_min: int = CANDIDATE_MIN, verify_max: int = VERIFY_MAX, verify: bool = True,
             signals: dict[str, str] | None = None, now: str | None = None) -> dict[str, Any]:
    signals = signals or SIGNALS
    now = now or now_utc()
    today = now[:10]
    list_path = root / ".github" / "survival-repos.txt"
    json_path = root / ".github" / "survival-discovery.json"
    head, seeds, _previous = split_list(list_path.read_text(encoding="utf-8") if list_path.exists() else "")
    optout = read_optout(root)
    previous_json: dict[str, Any] = {}
    try:
        previous_json = json.loads(json_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    first_seen = {r["repo"].lower(): r.get("discovered_at") for r in (previous_json.get("repositories") or [])
                  if isinstance(r, dict) and r.get("repo")}

    # 1. sample
    found: dict[str, list[dict[str, Any]]] = {}
    incomplete: list[str] = []
    for name, query in signals.items():
        if client.out_of_time(f"sample:{name}"):
            return _unfinished(client, now)
        items, inc = search_signal(client, name, query, pages, per_page, today)
        found[name] = items
        if inc:
            incomplete.append(name)
        client.log(f"survival_discover: sample {name}: {len(items)} commits{' (incomplete)' if inc else ''}")
        if client.stopped_stage:
            return _unfinished(client, now)
    repos = aggregate(found)

    # 2. stars, then count. Search quota is spent only on repositories that
    # can still enter the list. min_stars 0 keeps the old order so a caller
    # who asked for no star floor still counts every candidate.
    cands = candidates(repos, candidate_min, verify_max)
    n_sampled_candidates = len(cands)
    unverified: list[str] = []
    blocked: list[tuple[str, str]] = []
    unavailable_pre: list[str] = []
    if verify and min_stars > 0:
        cands, blocked, unavailable_pre = gate_before_count(client, cands, min_stars, optout)
        if client.stopped_stage:
            return _unfinished(client, now)
        client.log(f"survival_discover: not search-counting {len(blocked)} repositories that cannot enter the list")
    if verify:
        unverified = verify_counts(client, cands, signals)
        if client.stopped_stage:
            return _unfinished(client, now)
        client.log(f"survival_discover: counted {len(cands)} candidates repository-wide ({len(unverified)} unverified)")
    # Retain. The sample is a moving window (the ~1,000 most recent
    # commits per signal), so a repository discovered in an earlier week can
    # miss it in a busy week without anything having changed there: report
    # #3 lost 18 of the 30 repositories of report #2 that way. A previously
    # discovered repository the sample missed is counted again repository-
    # wide, with the signals it was found with last time, and then faces
    # the same floors and exclusions as everything else. It leaves the list
    # through those, never through the luck of the sample.
    retained = retain_previous(previous_json, _previous, cands, signals) if verify else []
    if retained and min_stars > 0:
        retained, blocked_r, unavailable_r = gate_before_count(client, retained, min_stars, optout)
        blocked.extend(blocked_r)
        unavailable_pre.extend(unavailable_r)
        if client.stopped_stage:
            return _unfinished(client, now)
    if retained:
        unverified += verify_counts(client, retained, signals)
        if client.stopped_stage:
            return _unfinished(client, now)
        client.log(f"survival_discover: re-counted {len(retained)} previously discovered repositories the sample missed")
    rows = [r for r in cands + retained if r["commits"] >= floor]

    # 3. + 4. floor, exclusions, order, limit
    unavailable = complete_details(client, rows)
    if client.stopped_stage:
        return _unfinished(client, now)
    seen_unavailable: list[str] = []
    for name in unavailable_pre + unavailable:
        if name.lower() not in {n.lower() for n in seen_unavailable}:
            seen_unavailable.append(name)
    unavailable = seen_unavailable
    seed_names = resolve_seeds(client, seeds)
    if client.stopped_stage:
        return _unfinished(client, now)
    for old, new in seed_names.items():
        client.log(f"survival_discover: seed {old} is now {new} on GitHub; both names count as the seed. "
                   f"Update the hand-picked line to {new}.")
    discovered, dropped = select(rows, seeds, optout, floor, limit, unavailable, min_stars, seed_names)
    dropped["below_floor"] += len(cands) + len(retained) - len(rows)
    for reason, name in blocked:
        dropped.setdefault(reason, []).append(name)
    for key in ("below_stars", "fork", "archived", "opted_out", "seed_duplicates"):
        if isinstance(dropped.get(key), list):
            dropped[key] = sorted(set(dropped[key]), key=str.lower)
    dropped["not_candidates"] = len(repos) - n_sampled_candidates
    dropped["unverified"] = sorted(unverified, key=str.lower)
    # Previously discovered repositories that are not in the new list, so a
    # week-to-week change of the sample is a fact in the record, not a guess.
    kept = {r["repo"].lower() for r in discovered} | {r.get("renamed_from", "").lower() for r in discovered}
    dropped["left_list"] = sorted((p for p in _previous if p.lower() not in kept), key=str.lower)

    def row(r: dict[str, Any], seed: bool) -> dict[str, Any]:
        out = {"repo": r["repo"], "seed": seed, "commits": r["commits"], "by_signal": r["by_signal"], "sampled": r["sampled"],
               "counts": "repository-wide" if r.get("verified") else "sampled",
               "stars": r.get("stars"), "discovered_at": first_seen.get(r["repo"].lower()) or now}
        for k in ("renamed_from", "incomplete", "details", "retained"):
            if r.get(k):
                out[k] = r[k]
        return out

    rows_out = [row(r, False) for r in discovered]
    for s in seeds:
        # A renamed seed's counts were sampled under its new name.
        r = repos.get(s.lower()) or repos.get(seed_names.get(s, "").lower())
        entry = ({**row(r, True), "repo": s} if r else
                 {"repo": s, "seed": True, "commits": 0, "by_signal": {}, "sampled": 0, "counts": "not sampled", "stars": None, "discovered_at": None})
        entry.pop("renamed_from", None)
        if s in seed_names:
            entry["now_named"] = seed_names[s]
        rows_out.append(entry)
    rows_out.sort(key=lambda r: r["repo"].lower())

    result = {
        "schema": SCHEMA,
        "discovered_at": now,
        "tool": "scripts/survival_discover.py",
        "source": "GitHub REST commit search (GET /search/commits): default branch, public, non-merge commits; "
                  "at most 1,000 results per query; repository-wide counts from total_count of repo:-scoped queries",
        "selection": {
            "rule": "sample the most recent matching commits per signal; a repository sampled at least `candidate_min` times is a "
                    "candidate (at most `verify_max`); when `min_stars` is set, stars are read first and repositories that cannot "
                    "enter the list are not search-counted; its count is the sum over its signals of the repository-wide total_count "
                    "(a commit carrying two signals counts twice); keep repositories with at least `floor` commits and at least "
                    "`min_stars` stars; drop forks, archived repositories and .github/survival-optout.txt; order by stargazers_count, "
                    "then commits, then name; keep the hand-picked seeds, under the name listed and under the name GitHub now "
                    "gives them (a renamed seed is never discovered a second time); a repository discovered in an earlier week "
                    "that the sample missed is counted again repository-wide with the signals it was found with and kept while "
                    "it passes the same floors (`retained`); fill up to `limit`. Rows below are alphabetical.",
            "floor": floor, "min_stars": min_stars, "limit": limit, "pages": pages, "per_page": per_page, "candidate_min": candidate_min,
            "verify_max": verify_max, "verified": bool(verify), "sort": "author-date desc (most recent first)",
            "qualifiers": f"{QUALIFIERS} author-date:<={today}",
        },
        "signals": dict(signals),
        "sampled_commits": {name: len(items) for name, items in found.items()},
        "incomplete_signals": incomplete,
        "requests": client.requests,
        "search_requests": client.search_requests,
        "rate_limit_events": client.rate_limit_events,
        "search_pace_seconds": client.pace_s,
        "seeds": list(seeds),
        "seeds_renamed": dict(sorted(seed_names.items(), key=lambda kv: kv[0].lower())),
        "repositories": rows_out,
        "candidates": n_sampled_candidates,
        "search_counted": (len(cands) + len(retained)) if verify else 0,
        "retained": sorted((r["repo"] for r in discovered if r.get("retained")), key=str.lower),
        "previously_discovered": len(_previous),
        "repositories_sampled": len(repos),
        "dropped": dropped,
    }
    result["_list_text"] = render_list(head, [r["repo"] for r in discovered], today, floor, min_stars)
    return result


def write_outputs(result: dict[str, Any], root: Path) -> None:
    text = result.pop("_list_text")
    result.pop("_replace_list", None)
    (root / ".github" / "survival-repos.txt").write_text(text, encoding="utf-8")
    (root / ".github" / "survival-discovery.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def record_unfinished(result: dict[str, Any], root: Path) -> None:
    """Leave the list file as it is. Say, in the discovery record, that this
    run did not finish and did not replace it."""
    path = root / ".github" / "survival-discovery.json"
    try:
        prev = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = {"schema": SCHEMA}
    if not isinstance(prev, dict):
        prev = {"schema": SCHEMA}
    run = result.get("run") or {}
    prev["last_attempt"] = {
        "at": result.get("discovered_at"),
        "finished": False,
        "reason": run.get("reason"),
        "stage": run.get("stage"),
        "search_requests": result.get("search_requests"),
        "requests": result.get("requests"),
        "list_replaced": False,
        "rate_limit_events": result.get("rate_limit_events"),
        "search_pace_seconds": result.get("search_pace_seconds"),
    }
    path.write_text(json.dumps(prev, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def summary(result: dict[str, Any]) -> str:
    n_disc = sum(1 for r in result["repositories"] if not r["seed"])
    d = result["dropped"]
    return (f"survival_discover: {result['repositories_sampled']} repositories sampled, {result['candidates']} counted · "
            f"{n_disc} discovered + {len(result['seeds'])} seeds = {n_disc + len(result['seeds'])} listed "
            f"(limit {result['selection']['limit']}) · dropped: {d['below_floor']} below floor, {len(d['below_stars'])} below "
            f"{result['selection']['min_stars']} stars, {len(d['fork'])} forks, "
            f"{len(d['archived'])} archived, {len(d['opted_out'])} opted out, {len(d['unavailable'])} unavailable, "
            f"{len(d['over_limit'])} over the limit · {result['requests']} requests"
            + (f" · retained from earlier weeks: {len(result['retained'])}" if result.get("retained") else "")
            + (f" · left the list: {', '.join(d['left_list'])}" if d.get("left_list") else "")
            + (f" · incomplete: {', '.join(result['incomplete_signals'])}" if result["incomplete_signals"] else "")
            + (f" · seeds renamed: {', '.join(f'{a} → {b}' for a, b in result['seeds_renamed'].items())}" if result.get("seeds_renamed") else ""))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT), help="repository root (default: the checkout this script lives in)")
    ap.add_argument("--limit", type=int, default=LIMIT, help=f"repositories in the list, seeds included (default {LIMIT})")
    ap.add_argument("--floor", type=int, default=FLOOR, help=f"minimum matching commits per repository (default {FLOOR}, the sample floor)")
    ap.add_argument("--min-stars", type=int, default=MIN_STARS, help=f"minimum stargazers_count (default {MIN_STARS})")
    ap.add_argument("--pages", type=int, default=PAGES, help=f"sample pages per signal (default {PAGES}; the API stops at 1,000 results)")
    ap.add_argument("--per-page", type=int, default=PER_PAGE, help=f"results per page, max 100 (default {PER_PAGE})")
    ap.add_argument("--candidate-min", type=int, default=CANDIDATE_MIN, help=f"sampled commits that make a repository a candidate (default {CANDIDATE_MIN})")
    ap.add_argument("--verify-max", type=int, default=VERIFY_MAX, help=f"candidates counted repository-wide, most sampled first (default {VERIFY_MAX})")
    ap.add_argument("--no-verify", action="store_true", help="rank by sampled commits only (cheaper, noisier)")
    ap.add_argument("--pace", type=float, default=SEARCH_PACE_S, help=f"seconds between search requests (default {SEARCH_PACE_S})")
    ap.add_argument("--deadline-minutes", type=float, default=90,
                    help="stop after this many minutes without replacing the list (0 disables)")
    ap.add_argument("--dry-run", action="store_true", help="print the list and the summary; write nothing")
    args = ap.parse_args(argv)

    token = token_from_env()
    if not token:
        print("survival_discover: no GITHUB_TOKEN/GH_TOKEN; unauthenticated search allows 10 requests per minute", file=sys.stderr)
    deadline_at = time.monotonic() + args.deadline_minutes * 60 if args.deadline_minutes > 0 else None
    client = Client(lambda url: urllib_fetch(url, token), pace_s=args.pace if token else 7.0)
    client.deadline_at = deadline_at
    root = Path(args.root)
    result = discover(client, root, floor=args.floor, limit=args.limit, pages=args.pages, per_page=min(100, max(1, args.per_page)),
                      min_stars=args.min_stars,
                      candidate_min=args.candidate_min, verify_max=args.verify_max, verify=not args.no_verify)
    if result.get("_replace_list") is False:
        if not args.dry_run:
            record_unfinished(result, root)
        stage = (result.get("run") or {}).get("stage")
        print(f"survival_discover: stopped at {stage}; the list was not replaced", file=sys.stderr)
        return 2
    if args.dry_run:
        sys.stdout.write(result["_list_text"])
        print()
        print(summary(result))
        return 0
    write_outputs(result, root)
    print(summary(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
