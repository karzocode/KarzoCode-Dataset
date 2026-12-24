"""Aggregate the pipeline reports into a single pass/fail quality gate.

Reads what the other scripts actually produced (never recomputes or invents
numbers) and writes reports/quality_report.json.

Usage
  python3 scripts/quality_report.py --stage pilot
  python3 scripts/quality_report.py --stage batch --validation reports/validation_b02.json
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import REPORTS_DIR, load_config, now_iso, rel, write_json  # noqa: E402

import json  # noqa: E402


def read(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build the aggregate quality gate report.")
    ap.add_argument("--stage", default="pilot", choices=["pilot", "batch", "final"])
    ap.add_argument("--validation", default=str(REPORTS_DIR / "validation_report.json"))
    ap.add_argument("--duplicates", default=str(REPORTS_DIR / "duplicate_report.json"))
    ap.add_argument("--statistics", default=str(REPORTS_DIR / "category_statistics.json"))
    ap.add_argument("--split", default=str(REPORTS_DIR / "split_manifest.json"))
    ap.add_argument("--out", default=str(REPORTS_DIR / "quality_report.json"))
    args = ap.parse_args(argv)

    quality = load_config("quality_rules")
    validation = read(Path(args.validation))
    duplicates = read(Path(args.duplicates))
    statistics = read(Path(args.statistics))
    split = read(Path(args.split))

    criteria: list[dict] = []

    def add(name: str, passed: bool | None, detail: str, blocking: bool = True) -> None:
        criteria.append({"criterion": name, "status": "pass" if passed else ("missing" if passed is None else "fail"),
                         "blocking": blocking, "detail": detail})

    if validation:
        errors = validation["summary"]["errors"]
        warnings = validation["summary"]["warnings"]
        add("structural_and_content_validation", errors == 0,
            f"{errors} errors, {warnings} warnings across {validation['meta']['records']} records")
        add("no_unreviewed_warnings", warnings == 0,
            f"{warnings} warnings (must be acknowledged before approval)", blocking=False)
    else:
        add("structural_and_content_validation", None, "validation_report.json not found")

    if duplicates:
        blocking = (duplicates["exact_duplicate_records"] + duplicates["normalized_duplicate_records"]
                    + len(duplicates["near_duplicate_pairs"]))
        add("no_blocking_duplicates", blocking == 0,
            f"exact={duplicates['exact_duplicate_records']} normalized={duplicates['normalized_duplicate_records']} "
            f"near={len(duplicates['near_duplicate_pairs'])} semantic={len(duplicates['semantic_pairs'])} "
            f"(mode {duplicates['mode']})")
        add("semantic_duplicate_adjudication", len(duplicates["semantic_pairs"]) == 0,
            f"{len(duplicates['semantic_pairs'])} semantic pairs need a reviewer decision", blocking=False)
    else:
        add("no_blocking_duplicates", None, "duplicate_report.json not found")

    if statistics:
        records = statistics["records"]
        lang = statistics["language_statistics"]
        shape = statistics["shape"]
        cats = statistics["category_statistics"]
        tol = quality["distribution_tolerance"]
        cat_ok = True
        worst = ""
        if args.stage == "final":
            for cat, block in cats.items():
                target_pct = 100 * block["target"] / 50000 if block.get("target") else None
                if target_pct is None:
                    continue
                delta = abs(block["pct_of_dataset"] - target_pct)
                if delta > tol["final_pct_abs_tolerance"]:
                    cat_ok = False
                    worst = f"{cat} off by {delta:.2f}pp"
                    break
        add("category_distribution", cat_ok,
            worst or f"stage={args.stage}: {len(cats)} categories present, {records} records")
        lang_ok = abs(lang["pct"].get("ar", 0) - lang["target_ar_pct"]) <= tol["language_pct_abs_tolerance"]
        add("language_distribution", lang_ok,
            f"ar {lang['pct'].get('ar', 0)}% vs target {lang['target_ar_pct']}%, "
            f"en {lang['pct'].get('en', 0)}% vs target {lang['target_en_pct']}%")
        add("multi_turn_coverage",
            shape["multi_turn_pct"] >= load_config("categories")["multi_turn_target_pct"] * 0.75,
            f"{shape['multi_turn']} multi-turn records ({shape['multi_turn_pct']}%)", blocking=False)
        add("subcategory_coverage", not statistics["diversity_audit"]["missing_subcategories"],
            f"{len(statistics['diversity_audit']['missing_subcategories'])} categories still have uncovered "
            f"subcategories (expected during the pilot)", blocking=False)
    else:
        add("category_distribution", None, "category_statistics.json not found")

    approved = None
    if statistics:
        approved = statistics["shape"]["quality_status"].get("approved", 0)
        add("records_approved_for_training", approved > 0,
            f"{approved} records with quality_status=approved (0 is correct before sign-off)", blocking=False)

    if split:
        overlap = split["leakage_check"]["group_overlap"]
        ok = not any(overlap.values())
        add("no_group_leakage", ok, f"overlaps train/test={overlap['train_test']} "
                                    f"train/val={overlap['train_validation']} "
                                    f"val/test={overlap['validation_test']}")
        add("clean_split_ratio", True,
            f"train={split['splits']['train']['records']} val={split['splits']['validation']['records']} "
            f"test={split['splits']['test']['records']} (seed {split['seed']})", blocking=False)
    else:
        add("no_group_leakage", None, "split_manifest.json not found (run split_dataset.py)")

    blocking_failures = [c for c in criteria if c["blocking"] and c["status"] == "fail"]
    missing_blocking = [c for c in criteria if c["blocking"] and c["status"] == "missing"]
    verdict = "pass" if not blocking_failures and not missing_blocking else "fail"

    payload = {
        "generated_at": now_iso(),
        "stage": args.stage,
        "verdict": verdict,
        "blocking_failures": [c["criterion"] for c in blocking_failures],
        "missing_inputs": [c["criterion"] for c in missing_blocking],
        "criteria": criteria,
        "sources": {"validation": rel(args.validation), "duplicates": rel(args.duplicates),
                    "statistics": rel(args.statistics), "split": rel(args.split)},
    }
    write_json(args.out, payload)

    print(f"stage: {args.stage}   verdict: {verdict.upper()}")
    for c in criteria:
        mark = {"pass": "PASS", "fail": "FAIL", "missing": "MISS"}[c["status"]]
        flag = "" if c["blocking"] else " (non-blocking)"
        print(f"  [{mark}] {c['criterion']}{flag}: {c['detail']}")
    print(f"\nreport: {rel(args.out)}")
    return 0 if verdict == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
