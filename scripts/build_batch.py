"""Build one production batch tranche from hand-authored content.

A batch (b01..b05) is 10,000 records; a tranche is a fixed slice of it (100 by
default) that is authored, validated and reviewed on its own. Content lives in
scripts/batch01_content/ etc.; this script assigns IDs, computes flags, checks the
tranche against the batch quotas and writes JSONL. It refuses to write if any
quota is missed, so a tranche can never be "close enough".

Usage
  python3 scripts/build_batch.py --batch b01 --tranche t01            # -> data/raw/batch_01/b01_t01.jsonl
  python3 scripts/build_batch.py --batch b01 --tranche t01 --status reviewed
  python3 scripts/build_batch.py --batch b01 --tranche t01 --check-only
"""
from __future__ import annotations

import argparse
import importlib
import importlib.util
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import REPO_ROOT, load_config, write_jsonl, write_json  # noqa: E402
from lib.record_builder import build_record, slug  # noqa: E402,F401

CATEGORY_MODULE = {
    "identity": "identity",
    "personality": "personality",
    "general": "general",
    "bilingual": "bilingual",
    "programming": "programming",
    "software_engineering": "software_engineering",
    "agent_tools": "agent_tools",
    "reasoning": "reasoning",
    "research": "research",
    "security": "security",
}


def load_content(batch: str, tranche: str) -> dict[str, list[dict]]:
    """Load a tranche package; legacy category modules belong to t01 only."""
    pkg_name = f"batch{batch[1:]}_content"
    pkg_dir = Path(__file__).resolve().parent / pkg_name
    if not pkg_dir.is_dir():
        raise SystemExit(f"no content package {pkg_dir.relative_to(REPO_ROOT)} — author it before building")
    sys.path.insert(0, str(pkg_dir.parent))
    if (pkg_dir / tranche / "__init__.py").is_file():
        pkg_name = f"{pkg_name}.{tranche}"
    elif tranche != "t01":
        raise SystemExit(f"no content package for {batch}/{tranche}")
    out: dict[str, list[dict]] = {}
    for cat in CATEGORY_MODULE:
        module_name = f"{pkg_name}.{CATEGORY_MODULE[cat]}"
        if importlib.util.find_spec(module_name) is None:
            continue
        mod = importlib.import_module(module_name)
        examples = getattr(mod, "EXAMPLES", None)
        if examples:
            out[cat] = examples
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build one batch tranche.")
    ap.add_argument("--batch", required=True, choices=["b01", "b02", "b03", "b04", "b05"])
    ap.add_argument("--tranche", required=True)
    ap.add_argument("--status", default="draft", choices=["draft", "reviewed", "approved"])
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    cats = load_config("categories")
    quotas = load_config("batch_quotas")
    batch_plan = cats["batch_plan"][args.batch]
    bq = quotas["batches"].get(args.batch)
    if not bq:
        raise SystemExit(f"no tranche config for {args.batch} in config/batch_quotas.json")
    authored = bq.get("authored_tranches") or []
    if args.tranche not in authored:
        raise SystemExit(
            f"tranche {args.tranche} is not authored for {args.batch} "
            f"(authored: {', '.join(authored) or 'none'}). Write the content first, then add the "
            "tranche to config/batch_quotas.json -> batches.<batch>.authored_tranches."
        )
    size = bq["tranche_size"]
    target = batch_plan["target"]
    frac = size / target

    # ---- expected slice of the batch
    expected: dict[str, int] = {}
    for cat, n in batch_plan["allocation"].items():
        want = n * frac
        if abs(want - round(want)) > 1e-9:
            raise SystemExit(f"{args.batch}: tranche_size {size} does not divide allocation {cat}={n}")
        expected[cat] = int(round(want))

    content = load_content(args.batch, args.tranche)
    missing = [c for c in expected if c not in content]
    if missing:
        raise SystemExit(f"missing content modules for: {', '.join(missing)}")

    records: list[dict] = []
    per_cat: Counter = Counter()
    per_lang: dict[str, Counter] = defaultdict(Counter)
    problems: list[str] = []

    for cat, want in expected.items():
        abbr = cats["categories"][cat]["abbr"]
        valid_subs = set(cats["categories"][cat]["subcategories"])
        items = content[cat]
        if len(items) != want:
            problems.append(f"{cat}: authored {len(items)} records, tranche needs {want}")
        for seq, item in enumerate(items, start=1):
            if item["sub"] not in valid_subs:
                raise SystemExit(f"{cat}/{item['sub']}: subcategory not declared in config/categories.json")
            item = dict(item)
            item["id"] = f"kc-{args.batch}-{args.tranche}-{abbr}-{seq:04d}"
            item["status"] = args.status
            if args.status != "draft" and not item.get("note"):
                raise SystemExit(f"{cat}/{item['sub']}: promoting requires a review note")
            records.append(build_record(
                cat, abbr, seq, item, batch=args.batch,
                source="hand_authored",
                generator=(f"scripts/batch{args.batch[1:]}_content/{args.tranche}"
                           if (REPO_ROOT / "scripts" / f"batch{args.batch[1:]}_content"
                               / args.tranche / "__init__.py").is_file()
                           else f"scripts/{args.batch}_content"),
            ))
            per_cat[cat] += 1
            per_lang[cat][item["lang"]] += 1

    total = len(records)
    tol = quotas["tolerance_pct_points"]

    # ---- language quota
    lang_counts = Counter(r["metadata"]["language"] for r in records)
    for lang, pct in quotas["language_target_pct"].items():
        got = 100 * lang_counts[lang] / total if total else 0
        if abs(got - pct) > tol:
            problems.append(f"language {lang}: {got:.1f}% vs target {pct}% (tol ±{tol})")

    # ---- difficulty quota
    diff_counts = Counter(r["metadata"]["difficulty"] for r in records)
    for diff, pct in quotas["difficulty_target_pct"].items():
        got = 100 * diff_counts[diff] / total if total else 0
        if abs(got - pct) > tol + 4:
            problems.append(f"difficulty {diff}: {got:.1f}% vs target {pct}%")

    # ---- dialect quota (of Arabic only)
    ar = [r for r in records if r["metadata"]["language"] == "ar"]
    if ar:
        dia = Counter(r["metadata"].get("dialect") for r in ar)
        for d, pct in quotas["dialect_target_pct_of_arabic"].items():
            got = 100 * dia[d] / len(ar)
            if abs(got - pct) > tol + 4:
                problems.append(f"dialect {d}: {got:.1f}% of Arabic vs target {pct}%")

    # ---- shape quota
    multi = sum(1 for r in records if r["metadata"]["multi_turn"])
    if total and 100 * multi / total < quotas["min_multi_turn_pct"]:
        problems.append(f"multi_turn: {multi}/{total} below {quotas['min_multi_turn_pct']}%")
    sens = sum(1 for r in records if r["metadata"]["sensitive"])
    if total and 100 * sens / total > quotas["max_sensitive_pct"]:
        problems.append(f"sensitive: {sens}/{total} above {quotas['max_sensitive_pct']}%")

    ids = [r["metadata"]["id"] for r in records]
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids generated")

    print(f"{args.batch}/{args.tranche}: {total} records (target slice {size})")
    print(f"{'category':<22}{'built':>7}{'need':>6}{'en':>5}{'ar':>5}")
    for cat, want in expected.items():
        print(f"{cat:<22}{per_cat[cat]:>7}{want:>6}{per_lang[cat]['en']:>5}{per_lang[cat]['ar']:>5}")
    print(f"language: {dict(lang_counts)}")
    print(f"difficulty: {dict(diff_counts)}")
    if ar:
        print(f"dialect (of {len(ar)} Arabic): {dict(Counter(r['metadata'].get('dialect') for r in ar))}")
    print(f"multi_turn: {multi} | code: {sum(1 for r in records if r['metadata']['contains_code'])}"
          f" | tools: {sum(1 for r in records if r['metadata']['requires_tool'])}"
          f" | distinct subcategories: {len({r['metadata']['subcategory'] for r in records})}")

    if problems:
        print("\nQUOTA FAILURES:")
        for p in problems:
            print(f"  - {p}")
    else:
        print("\nall quotas satisfied for this tranche")

    if args.check_only:
        return 0 if not problems else 1

    if problems:
        print("\nrefusing to write — fix the content, do not relax the quota")
        return 1

    out = Path(args.out) if args.out else (
        REPO_ROOT / "data" / ("raw" if args.status == "draft" else "reviewed")
        / f"batch_{args.batch[1:]}" / f"{args.batch}_{args.tranche}.jsonl"
    )
    count = write_jsonl(out, records)
    write_json(REPO_ROOT / "reports" / "batch_build_report.json", {
        "batch": args.batch, "tranche": args.tranche, "records": count,
        "status": args.status, "output": str(out.relative_to(REPO_ROOT)),
        "expected": expected,
        "language": dict(lang_counts), "difficulty": dict(diff_counts),
        "dialect": dict(Counter(r["metadata"].get("dialect") for r in ar)),
        "multi_turn": multi,
        "with_code": sum(1 for r in records if r["metadata"]["contains_code"]),
        "distinct_subcategories": len({r["metadata"]["subcategory"] for r in records}),
        "quotas": {"language": quotas["language_target_pct"],
                   "difficulty": quotas["difficulty_target_pct"],
                   "dialect_of_arabic": quotas["dialect_target_pct_of_arabic"],
                   "tolerance_pt": tol},
    })
    print(f"\nwrote {count} records to {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
