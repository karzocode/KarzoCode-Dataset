"""Balance maths: what is still missing, per batch and per language.

Two jobs:
  1. plan   - print the exact counts a batch still needs to hit its allocation
  2. check  - compare an existing file against a batch/pilot/final target

This script never creates or pads data. It only reports gaps, so a short batch
stays visibly short.

Usage
  python3 scripts/balance.py plan --batch b02
  python3 scripts/balance.py check --input batches/batch_02/data.jsonl --target batch --batch b02
  python3 scripts/balance.py check --input data/reviewed --target final --coverage
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import REPORTS_DIR, load_config, load_jsonl, now_iso, rel, write_json  # noqa: E402


def target_block(target: str, batch: str | None) -> tuple[dict, dict, str]:
    cfg = load_config("categories")
    if target == "pilot":
        plan = cfg["pilot_plan"]
        return plan["allocation"], plan["language_by_category"], "pilot"
    if target == "batch":
        if not batch:
            raise SystemExit("--batch is required with --target batch")
        plan = cfg["batch_plan"][batch]
        return plan["allocation"], {}, f"batch {batch}: {plan['focus']}"
    final = {k: v["target"] for k, v in cfg["categories"].items()}
    ar_total = cfg["language_target"]["ar"]
    # proportional Arabic target per category (bilingual intentionally skewed)
    lang = {}
    for cat, count in final.items():
        share = 0.40
        if cat == "bilingual":
            share = 0.60
        lang[cat] = {"en": round(count * (1 - share)), "ar": count - round(count * (1 - share))}
    assert sum(v["ar"] for v in lang.values()) > 0
    return final, lang, "final dataset"


def cmd_plan(args: argparse.Namespace) -> int:
    cfg = load_config("categories")
    batch = args.batch
    plan = cfg["batch_plan"][batch]
    allocation, _, label = target_block("batch", batch)
    quota = {"batch": batch, "focus": plan["focus"], "target": plan["target"], "generated_at": now_iso(),
             "categories": {}}
    for cat, total in allocation.items():
        ar = round(total * 0.40) if cat != "bilingual" else round(total * 0.60)
        quota["categories"][cat] = {"total": total, "en": total - ar, "ar": ar}
    print(f"{label} — target {plan['target']} records")
    print(f"{'category':<22}{'total':>7}{'en':>7}{'ar':>7}")
    for cat, row in quota["categories"].items():
        print(f"{cat:<22}{row['total']:>7}{row['en']:>7}{row['ar']:>7}")
    out = Path(args.out) if args.out else REPORTS_DIR / f"quota_{batch}.json"
    write_json(out, quota)
    print(f"\nquota written: {rel(out)}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    path = Path(args.input)
    records = []
    files = sorted(path.rglob("*.jsonl")) if path.is_dir() else [path]
    for f in files:
        records.extend(load_jsonl(f))
    if not records:
        print("no records", file=sys.stderr)
        return 2

    allocation, lang_plan, label = target_block(args.target, args.batch)
    metas = [r.get("metadata", {}) for r in records]
    cat_counts = Counter(m.get("category") for m in metas)
    lang_by_cat = defaultdict(Counter)
    for m in metas:
        lang_by_cat[m.get("category")][m.get("language")] += 1

    print(f"checking {len(records)} records against {label}\n")
    print(f"{'category':<22}{'actual':>7}{'target':>8}{'gap':>7}{'en':>6}{'ar':>6}{'target_ar':>11}")
    total_gap = 0
    gaps = {}
    for cat, target in allocation.items():
        actual = cat_counts.get(cat, 0)
        gap = target - actual
        total_gap += gap
        target_ar = lang_plan.get(cat, {}).get("ar", "-")
        gaps[cat] = {"actual": actual, "target": target, "gap": gap}
        print(f"{cat:<22}{actual:>7}{target:>8}{gap:>7}"
              f"{lang_by_cat[cat]['en']:>6}{lang_by_cat[cat]['ar']:>6}{str(target_ar):>11}")

    tol = load_config("quality_rules")["distribution_tolerance"]["min_per_subcategory"]
    coverage = {}
    if args.coverage:
        cfg = load_config("categories")
        sub_counts = Counter(m.get("subcategory") for m in metas)
        print(f"\n-- subcategory coverage (min {tol} each) --")
        thin = []
        for cat, block in cfg["categories"].items():
            for sub in block["subcategories"]:
                coverage[f"{cat}/{sub}"] = sub_counts.get(sub, 0)
                if sub_counts.get(sub, 0) < tol:
                    thin.append((cat, sub, sub_counts.get(sub, 0)))
        print(f"subcategories below minimum: {len(thin)} of {len(coverage)}")
        for cat, sub, count in thin[:25]:
            print(f"   {cat}/{sub}: {count}")
        if len(thin) > 25:
            print(f"   ... and {len(thin) - 25} more")

    payload = {
        "generated_at": now_iso(),
        "input": rel(path),
        "target": args.target,
        "batch": args.batch,
        "records": len(records),
        "total_gap": total_gap,
        "categories": gaps,
        "language_counts": {"en": sum(1 for m in metas if m.get("language") == "en"),
                            "ar": sum(1 for m in metas if m.get("language") == "ar")},
        "coverage": coverage,
    }
    out = Path(args.out) if args.out else REPORTS_DIR / "balance_report.json"
    write_json(out, payload)
    print(f"\ntotal gap to target: {total_gap}")
    print(f"report: {rel(out)}")
    return 0 if total_gap <= 0 else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check or plan dataset balance.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_plan = sub.add_parser("plan")
    p_plan.add_argument("--batch", required=True, choices=["b01", "b02", "b03", "b04", "b05"])
    p_plan.add_argument("--out")
    p_plan.set_defaults(func=cmd_plan)

    p_check = sub.add_parser("check")
    p_check.add_argument("--input", required=True)
    p_check.add_argument("--target", choices=["pilot", "batch", "final"], default="batch")
    p_check.add_argument("--batch", choices=["b01", "b02", "b03", "b04", "b05"])
    p_check.add_argument("--coverage", action="store_true")
    p_check.add_argument("--out")
    p_check.set_defaults(func=cmd_check)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
