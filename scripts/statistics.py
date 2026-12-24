"""Dataset statistics: counts, distributions, length and diversity audits.

Writes reports/category_statistics.json and reports/language_statistics.json.
Everything printed is computed from the input file(s); nothing is estimated
except token counts, which are labelled as estimates.

Usage
  python3 scripts/statistics.py --input data/reviewed/pilot/pilot.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import (  # noqa: E402
    REPORTS_DIR, arabic_ratio, assistant_text, code_blocks, estimate_tokens,
    load_config, load_jsonl, normalize_text, now_iso, rel, text_of, user_text, write_json,
)

HUMOR_RE = re.compile(r"(?:😂|😄|😅|haha|hehe|ههه|joke|funny|بتضحك)", re.I)


def percentile(values: list[int], p: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    k = int(round((len(ordered) - 1) * p))
    return ordered[k]


def compute(records: list[dict]) -> dict:
    cats = load_config("categories")
    metas = [r.get("metadata", {}) for r in records]
    n = len(records)

    assistant_lens = [len(assistant_text(r)) for r in records]
    user_lens = [len(user_text(r)) for r in records]
    tokens = [estimate_tokens(text_of(r)) for r in records]

    per_cat = defaultdict(lambda: {"count": 0, "en": 0, "ar": 0,
                                   "difficulty": Counter(), "subcategories": Counter(),
                                   "with_code": 0, "multi_turn": 0, "requires_tool": 0,
                                   "security_high": 0, "humor": 0})
    for rec, meta in zip(records, metas):
        cat = meta.get("category", "?")
        block = per_cat[cat]
        block["count"] += 1
        block["en" if meta.get("language") == "en" else "ar"] += 1
        block["difficulty"][meta.get("difficulty", "?")] += 1
        block["subcategories"][meta.get("subcategory", "?")] += 1
        block["with_code"] += int(bool(meta.get("contains_code")))
        block["multi_turn"] += int(bool(meta.get("multi_turn")))
        block["requires_tool"] += int(bool(meta.get("requires_tool")))
        block["security_high"] += int(meta.get("security_relevance") == "high")
        block["humor"] += int(bool(HUMOR_RE.search(assistant_text(rec))))

    code_langs = Counter()
    for rec in records:
        for msg in rec.get("messages", []):
            for lang, _ in code_blocks(msg.get("content") or ""):
                code_langs[lang or "unknown"] += 1

    # diversity audits: are we producing the same shape over and over?
    user_openers = Counter(normalize_text(user_text(r))[:60] for r in records)
    tag_counter = Counter(t for m in metas for t in (m.get("topic_tags") or []))
    sub_counter = Counter(m.get("subcategory") for m in metas)
    groups = Counter(m.get("group_id") for m in metas if m.get("group_id"))

    category_block = {}
    for cat, block in sorted(per_cat.items()):
        target = cats["categories"].get(cat, {}).get("target")
        category_block[cat] = {
            "count": block["count"],
            "pct_of_dataset": round(100 * block["count"] / n, 2) if n else 0,
            "target": target,
            "language": {"en": block["en"], "ar": block["ar"]},
            "arabic_share": round(block["ar"] / block["count"], 3) if block["count"] else 0,
            "difficulty": dict(block["difficulty"]),
            "subcategories": dict(block["subcategories"].most_common()),
            "with_code": block["with_code"],
            "multi_turn": block["multi_turn"],
            "requires_tool": block["requires_tool"],
            "security_high": block["security_high"],
            "humor_marked": block["humor"],
        }

    missing_subcats = {}
    for cat, cfg in cats["categories"].items():
        seen = set(per_cat[cat]["subcategories"]) if cat in per_cat else set()
        gap = sorted(set(cfg["subcategories"]) - seen)
        if gap:
            missing_subcats[cat] = gap

    language = {
        "en": sum(1 for m in metas if m.get("language") == "en"),
        "ar": sum(1 for m in metas if m.get("language") == "ar"),
    }
    dialect = Counter(m.get("dialect") for m in metas if m.get("dialect"))

    return {
        "generated_at": now_iso(),
        "records": n,
        "category_statistics": category_block,
        "language_statistics": {
            "counts": language,
            "pct": {k: round(100 * v / n, 2) for k, v in language.items()} if n else {},
            "target_en_pct": cats["language_target_pct"]["en"],
            "target_ar_pct": cats["language_target_pct"]["ar"],
            "dialect_counts": dict(dialect),
            "dialect_pct_of_arabic": {k: round(100 * v / language["ar"], 2) for k, v in dialect.items()} if language["ar"] else {},
            "code_switched_records": sum(1 for m in metas if "language_switch" in (m.get("topic_tags") or [])),
        },
        "shape": {
            "multi_turn": sum(1 for m in metas if m.get("multi_turn")),
            "multi_turn_pct": round(100 * sum(1 for m in metas if m.get("multi_turn")) / n, 2) if n else 0,
            "with_code": sum(1 for m in metas if m.get("contains_code")),
            "requires_tool": sum(1 for m in metas if m.get("requires_tool")),
            "security_high": sum(1 for m in metas if m.get("security_relevance") == "high"),
            "sensitive": sum(1 for m in metas if m.get("sensitive")),
            "difficulty": dict(Counter(m.get("difficulty") for m in metas)),
            "style": dict(Counter(m.get("style") for m in metas)),
            "source_type": dict(Counter(m.get("source_type") for m in metas)),
            "quality_status": dict(Counter(m.get("quality_status") for m in metas)),
            "assistant_chars": {
                "min": min(assistant_lens) if assistant_lens else 0,
                "p50": percentile(assistant_lens, 0.5),
                "p90": percentile(assistant_lens, 0.9),
                "max": max(assistant_lens) if assistant_lens else 0,
                "mean": round(sum(assistant_lens) / n, 1) if n else 0,
            },
            "user_chars": {
                "min": min(user_lens) if user_lens else 0,
                "p50": percentile(user_lens, 0.5),
                "p90": percentile(user_lens, 0.9),
                "max": max(user_lens) if user_lens else 0,
            },
            "est_tokens": {
                "total": sum(tokens),
                "p50": percentile(tokens, 0.5),
                "p90": percentile(tokens, 0.9),
                "p99": percentile(tokens, 0.99),
                "max": max(tokens) if tokens else 0,
                "note": "estimate (Arabic ~2.5 chars/token, Latin ~4 chars/token); measure with the real tokenizer before training",
            },
        },
        "diversity_audit": {
            "code_blocks_by_language": dict(code_langs.most_common()),
            "distinct_user_openers": len(user_openers),
            "most_common_user_opener_repeats": user_openers.most_common(3),
            "distinct_subcategories": len(sub_counter),
            "top_subcategories": sub_counter.most_common(5),
            "distinct_topic_tags": len(tag_counter),
            "largest_group_sizes": groups.most_common(5),
            "missing_subcategories": missing_subcats,
        },
    }


def print_summary(stats: dict) -> None:
    print(f"records: {stats['records']}")
    print("\n-- categories --")
    print(f"{'category':<22}{'count':>6}{'pct':>8}{'ar%':>7}{'code':>6}{'multi':>7}{'tool':>6}")
    for cat, block in stats["category_statistics"].items():
        print(f"{cat:<22}{block['count']:>6}{block['pct_of_dataset']:>8.2f}"
              f"{100 * block['arabic_share']:>7.1f}{block['with_code']:>6}{block['multi_turn']:>7}{block['requires_tool']:>6}")
    lang = stats["language_statistics"]
    print(f"\n-- language -- en {lang['counts']['en']} ({lang['pct'].get('en', 0)}%) | "
          f"ar {lang['counts']['ar']} ({lang['pct'].get('ar', 0)}%)")
    print(f"-- dialects -- {lang['dialect_counts']}")
    shape = stats["shape"]
    print(f"-- multi_turn {shape['multi_turn']} | code {shape['with_code']} | tools {shape['requires_tool']} | "
          f"security_high {shape['security_high']} | sensitive {shape['sensitive']}")
    print(f"-- assistant chars p50 {shape['assistant_chars']['p50']} p90 {shape['assistant_chars']['p90']} "
          f"max {shape['assistant_chars']['max']}")
    print(f"-- est tokens p50 {shape['est_tokens']['p50']} p90 {shape['est_tokens']['p90']} "
          f"max {shape['est_tokens']['max']} total {shape['est_tokens']['total']}")
    div = stats["diversity_audit"]
    print(f"-- distinct user openers: {div['distinct_user_openers']} | distinct subcategories: {div['distinct_subcategories']}")
    if div["missing_subcategories"]:
        for cat, gap in div["missing_subcategories"].items():
            print(f"   missing subcategories in {cat}: {', '.join(gap)}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compute dataset statistics.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--json-out", default=None, help="Combined stats file (default reports/category_statistics.json)")
    args = ap.parse_args(argv)

    path = Path(args.input)
    if path.is_dir():
        records = []
        for f in sorted(path.rglob("*.jsonl")):
            records.extend(load_jsonl(f))
    else:
        records = load_jsonl(path)
    if not records:
        print("no records", file=sys.stderr)
        return 2

    stats = compute(records)
    stats["input"] = rel(path)
    write_json(args.json_out or (REPORTS_DIR / "category_statistics.json"), stats)
    write_json(REPORTS_DIR / "language_statistics.json", {
        "generated_at": stats["generated_at"],
        "input": stats["input"],
        "records": stats["records"],
        **stats["language_statistics"],
    })
    print_summary(stats)
    print(f"\nreports: {rel(REPORTS_DIR / 'category_statistics.json')}, {rel(REPORTS_DIR / 'language_statistics.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
