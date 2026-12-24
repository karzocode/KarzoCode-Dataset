"""Verify the supplied tool list against GitHub and write config/tool_catalog.json.

The 60-entry list in config/tool_list.json came from a social-media roundup: names,
roles and repo URLs, with no verification. This script checks each repository with
`gh api` and records what GitHub actually reports. Anything unverifiable is marked
as such instead of being filled in with plausible text.

Why this exists: the dataset must never claim a capability from an unverified list.
Records that mention a tool can only use the fields this file confirms (name,
description, language, license, activity), and nothing about how well it works.

Usage
  python3 scripts/fetch_tool_catalog.py                 # refresh all
  python3 scripts/fetch_tool_catalog.py --only design   # one team
  python3 scripts/fetch_tool_catalog.py --no-network    # re-emit from cached JSON
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import CONFIG_DIR, REPO_ROOT, load_config, write_json  # noqa: E402

OUT = CONFIG_DIR / "tool_catalog.json"
FIELDS = "full_name,description,language,license,stargazers_count,archived,pushed_at,html_url,topics"


def gh_api(repo: str) -> dict | None:
    try:
        res = subprocess.run(
            ["gh", "api", f"repos/{repo}", "--jq", "{" + ",".join(f'"{k}":.{k}' for k in FIELDS.split(",")) + "}"],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if res.returncode != 0 or not res.stdout.strip():
        return None
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError:
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Verify the supplied tool list against GitHub.")
    ap.add_argument("--only", default=None, help="team id, e.g. design")
    ap.add_argument("--no-network", action="store_true")
    args = ap.parse_args(argv)

    tools = load_config("tool_list")["tools"]
    cached = {}
    if OUT.exists():
        try:
            cached = {e["repo"]: e for e in json.loads(OUT.read_text(encoding="utf-8"))["entries"]}
        except (KeyError, json.JSONDecodeError):
            cached = {}

    entries = []
    verified = missing = skipped = 0
    for tool in tools:
        if args.only and tool["team"] != args.only:
            continue
        repo = tool["repo"]
        if args.no_network:
            if repo in cached:
                entries.append(cached[repo])
                verified += 1
            else:
                entries.append({**tool, "status": "not_fetched"})
                skipped += 1
            continue
        data = gh_api(repo)
        if not data:
            entries.append({**tool, "status": "unverifiable", "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
            missing += 1
            print(f"  UNVERIFIABLE  {repo}")
            continue
        lic = (data.get("license") or {}).get("spdx_id")
        entries.append({
            **tool,
            "status": "verified",
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "description": data.get("description"),
            "primary_language": data.get("language"),
            "license": lic,
            "stars": data.get("stargazers_count"),
            "archived": data.get("archived"),
            "last_push": data.get("pushed_at"),
            "url": data.get("html_url"),
            "topics": data.get("topics") or [],
        })
        verified += 1
        print(f"  verified      {repo}")

    payload = {
        "_note": "Verified metadata for the supplied 10-team / 60-tool list. 'status' is the honest field: verified = GitHub returned the repo at fetch time; unverifiable = the API returned nothing (deleted, renamed, private, or wrong path). Descriptions are the repositories' own one-liners, not our assessment. A star count is popularity, not quality. Do not present any field here as a claim that the tool works well.",
        "fetched_with": "gh api repos/{owner}/{repo}",
        "count": len(entries),
        "verified": verified,
        "unverifiable": missing,
        "not_fetched": skipped,
        "entries": entries,
    }
    if not args.no_network and not args.only:
        write_json(OUT, payload)
        print(f"\nwrote {OUT.relative_to(REPO_ROOT)} — {verified} verified, {missing} unverifiable, {skipped} not fetched")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
