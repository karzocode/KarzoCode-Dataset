"""Leakage-safe train/validation/test split.

Rules enforced here:
  * Only `approved` records may be split (override with --allow-unapproved, and
    the manifest records that it was an override).
  * Splitting is done on GROUPS, not rows. A group is metadata.group_id when
    present; otherwise groups are derived from the duplicate/similarity graph so
    paraphrases of one scenario cannot land in train while its twin lands in test.
  * Strata are (category, language), so every split keeps the dataset shape.
  * Deterministic: same input + same seed -> same split.

Usage
  python3 scripts/split_dataset.py --input data/reviewed --outdir data
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import (  # noqa: E402
    REPO_ROOT, load_config, load_jsonl, now_iso, rel, write_json, write_jsonl,
)
import deduplicate  # noqa: E402


def derive_groups(records: list[dict]) -> dict[str, str]:
    """id -> group_id, using metadata.group_id when present and similarity otherwise."""
    explicit = {r["metadata"]["id"]: r["metadata"]["group_id"]
                for r in records if r.get("metadata", {}).get("group_id")}
    missing = [r for r in records if not r.get("metadata", {}).get("group_id")]
    if missing:
        result = deduplicate.find_duplicates(missing, exhaustive=len(missing) <= deduplicate.EXHAUSTIVE_LIMIT)
        for rid, gid in result["group_map"].items():
            explicit.setdefault(rid, gid)
    for rec in records:
        explicit.setdefault(rec["metadata"]["id"], f"g-solo{rec['metadata']['id'][-8:]}")
    return explicit


def largest_remainder(total: int, weights: dict) -> dict:
    """Allocate `total` units across keys proportionally to weights (Hamilton method)."""
    weight_sum = sum(weights.values())
    if total <= 0 or weight_sum <= 0:
        return {k: 0 for k in weights}
    exact = {k: total * w / weight_sum for k, w in weights.items()}
    alloc = {k: int(v) for k, v in exact.items()}
    remainder = total - sum(alloc.values())
    for key, _ in sorted(exact.items(), key=lambda kv: -(kv[1] - int(kv[1])))[:remainder]:
        alloc[key] += 1
    return alloc


def stratified_group_split(records: list[dict], groups: dict[str, str], ratios: dict, seed: int) -> dict[str, list[dict]]:
    """Split by group, stratified by (category, language), with proportional quotas.

    Whole groups move together, so paraphrases cannot straddle splits. Quotas are
    allocated per stratum with the largest-remainder method, so small strata do not
    each force one test record (which would push the test set far above its target).
    """
    rng = random.Random(seed)
    by_group: dict[str, list[dict]] = defaultdict(list)
    for rec in records:
        by_group[groups[rec["metadata"]["id"]]].append(rec)

    strata: dict[tuple, list[tuple[str, list[dict]]]] = defaultdict(list)
    for gid, recs in by_group.items():
        meta = recs[0]["metadata"]
        strata[(meta.get("category"), meta.get("language"))].append((gid, recs))

    stratum_sizes = {key: sum(len(recs) for _, recs in group_list) for key, group_list in strata.items()}
    total_records = sum(stratum_sizes.values())
    test_quota = largest_remainder(round(total_records * ratios["test"]), stratum_sizes)
    val_quota = largest_remainder(round(total_records * ratios["validation"]), stratum_sizes)

    splits: dict[str, list[dict]] = {"train": [], "validation": [], "test": []}
    for stratum in sorted(strata, key=str):
        group_list = list(strata[stratum])
        rng.shuffle(group_list)
        group_list.sort(key=lambda item: -len(item[1]))        # pack big groups first
        want = {"test": test_quota.get(stratum, 0), "validation": val_quota.get(stratum, 0)}
        got = {"test": 0, "validation": 0}

        for _, recs in group_list:
            if want["test"] and got["test"] < want["test"]:
                split = "test"
            elif want["validation"] and got["validation"] < want["validation"]:
                split = "validation"
            else:
                split = "train"
            splits[split].extend(recs)
            if split in got:
                got[split] += len(recs)

    for split, recs in splits.items():
        for rec in recs:
            rec["metadata"]["split"] = split
    return splits


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Split reviewed records into train/validation/test.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--outdir", default=str(REPO_ROOT / "data"))
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--allow-unapproved", action="store_true")
    ap.add_argument("--manifest", default=None)
    args = ap.parse_args(argv)

    quality = load_config("quality_rules")["split"]
    seed = args.seed if args.seed is not None else int(quality["seed"])
    ratios = {"train": 0.9, "validation": 0.05, "test": 0.05}
    ratios.update(quality["ratios"])

    path = Path(args.input)
    files = sorted(path.rglob("*.jsonl")) if path.is_dir() else [path]
    records = []
    for f in files:
        records.extend(load_jsonl(f))
    if not records:
        print("no records", file=sys.stderr)
        return 2

    not_approved = [r["metadata"]["id"] for r in records
                    if r.get("metadata", {}).get("quality_status") != "approved"]
    if not_approved and not args.allow_unapproved:
        print(f"refusing to split: {len(not_approved)} records are not approved "
              f"(e.g. {not_approved[:3]}). Run review first, or pass --allow-unapproved.",
              file=sys.stderr)
        return 1

    groups = derive_groups(records)
    splits = stratified_group_split(records, groups, ratios, seed)

    outdir = Path(args.outdir)
    targets = {"train": outdir / "training" / "train.jsonl",
               "validation": outdir / "validation" / "validation.jsonl",
               "test": outdir / "testing" / "test.jsonl"}
    manifest = {
        "generated_at": now_iso(),
        "input": rel(path),
        "seed": seed,
        "ratios": ratios,
        "records": len(records),
        "groups": len(set(groups.values())),
        "unapproved_allowed": bool(args.allow_unapproved),
        "splits": {},
    }
    for split, recs in splits.items():
        out = targets[split]
        count = write_jsonl(out, recs)
        manifest["splits"][split] = {
            "path": rel(out),
            "records": count,
            "groups": len({groups[r["metadata"]["id"]] for r in recs}),
            "sha256": sha256_file(out),
            "categories": dict(sorted(__import__("collections").Counter(
                r["metadata"]["category"] for r in recs).items())),
            "language": dict(sorted(__import__("collections").Counter(
                r["metadata"]["language"] for r in recs).items())),
        }
        if split == "test":
            manifest["splits"][split]["ids"] = sorted(r["metadata"]["id"] for r in recs)
    manifest["leakage_check"] = {
        "group_overlap": {
            "train_test": len({groups[r["metadata"]["id"]] for r in splits["train"]} &
                              {groups[r["metadata"]["id"]] for r in splits["test"]}),
            "train_validation": len({groups[r["metadata"]["id"]] for r in splits["train"]} &
                                    {groups[r["metadata"]["id"]] for r in splits["validation"]}),
            "validation_test": len({groups[r["metadata"]["id"]] for r in splits["validation"]} &
                                   {groups[r["metadata"]["id"]] for r in splits["test"]}),
        },
        "id_overlap": len({r["metadata"]["id"] for r in splits["train"]} &
                          {r["metadata"]["id"] for r in splits["test"]}),
    }
    manifest_path = Path(args.manifest) if args.manifest else Path(REPO_ROOT / "reports" / "split_manifest.json")
    write_json(manifest_path, manifest)

    print(f"records {len(records)} in {len(set(groups.values()))} groups (seed {seed})")
    for split in ("train", "validation", "test"):
        info = manifest["splits"][split]
        print(f"  {split:<11} {info['records']:>6} records  {100 * info['records'] / len(records):>5.2f}%  "
              f"{info['groups']} groups  -> {info['path']}")
    overlap = manifest["leakage_check"]["group_overlap"]
    print(f"group overlap (train/test, train/val, val/test): "
          f"{overlap['train_test']}, {overlap['train_validation']}, {overlap['validation_test']}")
    print(f"manifest: {rel(manifest_path)}")
    if overlap["train_test"] or overlap["train_validation"] or overlap["validation_test"]:
        print("ERROR: group leakage detected", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
