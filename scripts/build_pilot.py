"""Build the 100-example pilot dataset from hand-authored seed content.

Content lives in scripts/pilot_content/*.py as plain Python data so that
reviewers can read the examples without JSON escaping noise. This script is the
only place that assigns IDs, computes flags and writes JSONL, so IDs and
metadata cannot drift from the content.

Usage
  python3 scripts/build_pilot.py                          # -> data/raw/pilot/pilot.jsonl (draft)
  python3 scripts/build_pilot.py --status reviewed        # -> data/reviewed/pilot/pilot.jsonl
  python3 scripts/build_pilot.py --check-only             # verify counts, write nothing
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import REPO_ROOT, load_config, write_jsonl, write_json  # noqa: E402
from lib.record_builder import build_record, build_messages, slug  # noqa: E402,F401

sys.path.insert(0, str(Path(__file__).resolve().parent / "pilot_content"))

import content_programming  # noqa: E402
import content_general  # noqa: E402
import content_software_engineering  # noqa: E402
import content_agent_tools  # noqa: E402
import content_reasoning  # noqa: E402
import content_personality  # noqa: E402
import content_research  # noqa: E402
import content_identity  # noqa: E402
import content_bilingual  # noqa: E402
import content_security  # noqa: E402

MODULES = [
    ("programming", content_programming.EXAMPLES),
    ("general", content_general.EXAMPLES),
    ("software_engineering", content_software_engineering.EXAMPLES),
    ("agent_tools", content_agent_tools.EXAMPLES),
    ("reasoning", content_reasoning.EXAMPLES),
    ("personality", content_personality.EXAMPLES),
    ("research", content_research.EXAMPLES),
    ("identity", content_identity.EXAMPLES),
    ("bilingual", content_bilingual.EXAMPLES),
    ("security", content_security.EXAMPLES),
]

VERSION = "1.0"
BATCH = "pilot"


def batch_prefix(batch: str) -> str:
    return "pilot" if batch == "pilot" else batch


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the pilot dataset.")
    ap.add_argument("--status", default="draft", choices=["draft", "reviewed", "approved"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--report", default=str(REPO_ROOT / "reports" / "pilot_build_report.json"))
    args = ap.parse_args(argv)

    cats = load_config("categories")
    plan = cats["pilot_plan"]

    records: list[dict] = []
    per_cat: Counter = Counter()
    per_lang: dict[str, Counter] = defaultdict(Counter)
    missing_subcats: dict[str, set] = {}

    for cat, items in MODULES:
        abbr = cats["categories"][cat]["abbr"]
        valid_subs = set(cats["categories"][cat]["subcategories"])
        seen_subs = set()
        for seq, item in enumerate(items, start=1):
            if item["sub"] not in valid_subs:
                raise SystemExit(f"{cat}/{item['sub']}: subcategory not declared in config/categories.json")
            effective_status = args.status if args.status != "draft" else "draft"
            item = dict(item)
            item["status"] = effective_status
            if args.status != "draft" and not item.get("note"):
                raise SystemExit(f"{cat}/{item['sub']}: promoting requires a review note")
            records.append(build_record(cat, abbr, seq, item))
            per_cat[cat] += 1
            per_lang[cat][item["lang"]] += 1
            seen_subs.add(item["sub"])
        missing_subcats[cat] = sorted(valid_subs - seen_subs)

    # ---- checks against the pilot plan
    problems = []
    for cat, target in plan["allocation"].items():
        if per_cat[cat] != target:
            problems.append(f"category {cat}: built {per_cat[cat]}, plan {target}")
        want = plan["language_by_category"].get(cat, {})
        got = per_lang[cat]
        for lang, n in want.items():
            if got[lang] != n:
                problems.append(f"{cat}/{lang}: built {got[lang]}, plan {n}")

    total = len(records)
    lang_totals = Counter(r["metadata"]["language"] for r in records)
    print(f"built {total} records")
    print(f"{'category':<22}{'count':>6}{'en':>5}{'ar':>5}")
    for cat, _ in MODULES:
        print(f"{cat:<22}{per_cat[cat]:>6}{per_lang[cat]['en']:>5}{per_lang[cat]['ar']:>5}")
    print(f"{'TOTAL':<22}{total:>6}{lang_totals['en']:>5}{lang_totals['ar']:>5}")
    print(f"difficulty: {dict(Counter(r['metadata']['difficulty'] for r in records))}")
    print(f"dialects:   {dict(Counter(r['metadata'].get('dialect') for r in records if r['metadata'].get('dialect')))}")
    print(f"multi_turn: {sum(1 for r in records if r['metadata']['multi_turn'])}"
          f" | code: {sum(1 for r in records if r['metadata']['contains_code'])}"
          f" | tools: {sum(1 for r in records if r['metadata']['requires_tool'])}")

    ids = [r["metadata"]["id"] for r in records]
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids generated")

    if problems:
        print("\nPLAN MISMATCH:")
        for p in problems:
            print(f"  - {p}")
    else:
        print("\nevery category and language count matches config/categories.json")

    if args.check_only:
        return 0 if not problems else 1

    out = Path(args.out) if args.out else (
        REPO_ROOT / "data" / ("raw" if args.status == "draft" else "reviewed") / "pilot" / "pilot.jsonl"
    )
    count = write_jsonl(out, records)
    write_json(args.report, {
        "records": count,
        "status": args.status,
        "output": str(out.relative_to(REPO_ROOT)),
        "per_category": dict(per_cat),
        "per_language": {k: dict(v) for k, v in per_lang.items()},
        "difficulty": dict(Counter(r["metadata"]["difficulty"] for r in records)),
        "dialect": dict(Counter(r["metadata"].get("dialect") for r in records if r["metadata"].get("dialect"))),
        "multi_turn": sum(1 for r in records if r["metadata"]["multi_turn"]),
        "contains_code": sum(1 for r in records if r["metadata"]["contains_code"]),
        "requires_tool": sum(1 for r in records if r["metadata"]["requires_tool"]),
        "uncovered_subcategories": {k: v for k, v in missing_subcats.items() if v},
        "plan_mismatches": problems,
    })
    print(f"\nwrote {count} records to {out.relative_to(REPO_ROOT)}")
    print(f"report: {Path(args.report).relative_to(REPO_ROOT)}")
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
