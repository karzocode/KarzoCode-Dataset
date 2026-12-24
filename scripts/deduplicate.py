"""Duplicate detection for the KarzoCode dataset.

Four layers, cheapest first:
  1. exact        - sha256 of the canonical record
  2. normalized   - sha256 of normalized conversation text (case/diacritic/punctuation folded)
  3. near-duplicate - character 5-gram Jaccard over normalized text
  4. semantic       - TF-IDF cosine over word tokens

Layers 3-4 are pairwise O(n^2) in their naive form, which is unusable at 50k
records in pure Python. Candidate pairs are therefore generated with a MinHash
LSH banding scheme; below `EXHAUSTIVE_LIMIT` records the tool compares every
pair so pilot-scale audits are exact. `--exhaustive` forces that behaviour.

Output: reports/duplicate_report.json (clusters, not just pairs, so a reviewer
sees a whole family at once) and optionally a group map used by
split_dataset.py to prevent train/test leakage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import (  # noqa: E402
    REPORTS_DIR, Report, load_config, load_jsonl, normalize_text, now_iso,
    rel, write_json,
)

EXHAUSTIVE_LIMIT = 3000
NUM_HASHES = 16
BANDS = 8          # 8 bands x 2 rows -> tuned for high recall on small corpora
ROWS = NUM_HASHES // BANDS


# ------------------------------------------------------------------ primitives
def canonical_hash(rec: dict) -> str:
    payload = json.dumps(rec.get("messages", []), ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def normalized_text(rec: dict) -> str:
    parts = [normalize_text(m.get("content", "")) for m in rec.get("messages", [])]
    return " \n ".join(p for p in parts if p)


def normalized_hash(rec: dict) -> str:
    return hashlib.sha256(normalized_text(rec).encode("utf-8")).hexdigest()


def shingles(text: str, size: int = 5) -> set[str]:
    compact = text.replace(" ", "")
    if len(compact) <= size:
        return {compact} if compact else set()
    return {compact[i:i + size] for i in range(len(compact) - size + 1)}


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return inter / (len(a) + len(b) - inter)


def _h64(token: str, salt: int) -> int:
    digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8, salt=str(salt).encode()[:16]).digest()
    return int.from_bytes(digest, "big")


def minhash_signature(tokens: set[str], num_hashes: int = NUM_HASHES) -> tuple[int, ...]:
    if not tokens:
        return tuple([0] * num_hashes)
    sig = []
    for salt in range(num_hashes):
        sig.append(min(_h64(tok, salt) for tok in tokens))
    return tuple(sig)


def lsh_candidates(signatures: list[tuple[int, ...]]) -> set[tuple[int, int]]:
    pairs: set[tuple[int, int]] = set()
    for band in range(BANDS):
        buckets: dict[tuple, list[int]] = defaultdict(list)
        for idx, sig in enumerate(signatures):
            key = (band, sig[band * ROWS:(band + 1) * ROWS])
            buckets[key].append(idx)
        for members in buckets.values():
            if len(members) < 2:
                continue
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    pairs.add((members[i], members[j]))
    return pairs


def word_tokens(text: str) -> list[str]:
    return [w for w in text.split() if len(w) > 1]


def tfidf_cosine_pairs(texts: list[str], candidates: set[tuple[int, int]]) -> dict[tuple[int, int], float]:
    """Cosine similarity restricted to candidate pairs."""
    tokenised = [word_tokens(t) for t in texts]
    df: dict[str, int] = defaultdict(int)
    for toks in tokenised:
        for tok in set(toks):
            df[tok] += 1
    n = len(texts)
    idf = {tok: math.log((n + 1) / (count + 1)) + 1.0 for tok, count in df.items()}

    vectors: list[dict[str, float]] = []
    for toks in tokenised:
        tf: dict[str, float] = defaultdict(float)
        for tok in toks:
            tf[tok] += 1.0
        vec = {tok: (1.0 + math.log(c)) * idf[tok] for tok, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        vectors.append({tok: v / norm for tok, v in vec.items()})

    out: dict[tuple[int, int], float] = {}
    for i, j in candidates:
        vi, vj = vectors[i], vectors[j]
        if len(vi) > len(vj):
            vi, vj = vj, vi
        score = sum(v * vj.get(tok, 0.0) for tok, v in vi.items())
        out[(i, j)] = score
    return out


class UnionFind:
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


# ------------------------------------------------------------------- analysis
def find_duplicates(records: list[dict], rules: dict | None = None, exhaustive: bool | None = None) -> dict:
    rules = rules or load_config("quality_rules")["dedup"]
    near_threshold = float(rules.get("near_dup_threshold", 0.90))
    semantic_threshold = float(rules.get("semantic_threshold", 0.82))
    shingle_size = int(rules.get("shingle_size", 5))

    ids = [rec.get("metadata", {}).get("id") or f"line{i}" for i, rec in enumerate(records)]
    canon = [canonical_hash(r) for r in records]
    norm_texts = [normalized_text(r) for r in records]
    norm_hash = [hashlib.sha256(t.encode()).hexdigest() for t in norm_texts]

    exact_groups: dict[str, list[int]] = defaultdict(list)
    for i, h in enumerate(canon):
        exact_groups[h].append(i)
    normalized_groups: dict[str, list[int]] = defaultdict(list)
    for i, h in enumerate(norm_hash):
        normalized_groups[h].append(i)

    if exhaustive is None:
        exhaustive = len(records) <= EXHAUSTIVE_LIMIT

    if exhaustive:
        candidates = {(i, j) for i in range(len(records)) for j in range(i + 1, len(records))}
    else:
        signatures = [minhash_signature(shingles(t, shingle_size)) for t in norm_texts]
        candidates = lsh_candidates(signatures)

    shingle_sets = {i: shingles(norm_texts[i], shingle_size) for i in range(len(records))}
    near_pairs = []
    for i, j in candidates:
        score = jaccard(shingle_sets[i], shingle_sets[j])
        if score >= near_threshold:
            near_pairs.append((i, j, round(score, 4)))
    near_pairs.sort(key=lambda p: -p[2])

    semantic_scores = tfidf_cosine_pairs(norm_texts, candidates)
    semantic_pairs = [
        (i, j, round(s, 4)) for (i, j), s in semantic_scores.items() if s >= semantic_threshold
    ]
    semantic_pairs.sort(key=lambda p: -p[2])

    uf = UnionFind(len(records))
    for group in list(exact_groups.values()) + list(normalized_groups.values()):
        for idx in group[1:]:
            uf.union(group[0], idx)
    for i, j, _ in near_pairs:
        uf.union(i, j)
    for i, j, _ in semantic_pairs:
        uf.union(i, j)

    clusters: dict[int, list[int]] = defaultdict(list)
    for i in range(len(records)):
        clusters[uf.find(i)].append(i)

    dup_clusters = [
        {"ids": [ids[i] for i in members], "size": len(members),
         "categories": sorted({records[i].get("metadata", {}).get("category", "?") for i in members})}
        for members in clusters.values() if len(members) > 1
    ]
    dup_clusters.sort(key=lambda c: -c["size"])

    by_category: dict[str, dict[str, int]] = defaultdict(lambda: {"records": 0, "in_cluster": 0})
    multi_index = {i for members in clusters.values() if len(members) > 1 for i in members}
    for i, rec in enumerate(records):
        cat = rec.get("metadata", {}).get("category", "?")
        by_category[cat]["records"] += 1
        if i in multi_index:
            by_category[cat]["in_cluster"] += 1

    exact_dup_count = sum(len(g) - 1 for g in exact_groups.values() if len(g) > 1)
    normalized_dup_count = sum(len(g) - 1 for g in normalized_groups.values() if len(g) > 1)

    group_map = {}
    for members in clusters.values():
        group_id = f"g-{ids[min(members)].lower().replace('kc-', '')[:32]}"
        for i in members:
            group_map[ids[i]] = group_id

    return {
        "total_records": len(records),
        "mode": "exhaustive" if exhaustive else f"lsh({BANDS}x{ROWS})",
        "thresholds": {"near_dup": near_threshold, "semantic": semantic_threshold, "shingle_size": shingle_size},
        "exact_duplicate_records": exact_dup_count,
        "normalized_duplicate_records": normalized_dup_count,
        "exact_groups": [sorted(ids[i] for i in g) for g in exact_groups.values() if len(g) > 1],
        "normalized_groups": [sorted(ids[i] for i in g) for g in normalized_groups.values() if len(g) > 1],
        "near_duplicate_pairs": [{"a": ids[i], "b": ids[j], "similarity": s} for i, j, s in near_pairs],
        "semantic_pairs": [{"a": ids[i], "b": ids[j], "similarity": s} for i, j, s in semantic_pairs],
        "clusters": dup_clusters,
        "cluster_count": len(dup_clusters),
        "records_in_clusters": len(multi_index),
        "by_category": dict(sorted(by_category.items())),
        "duplicate_rate": round(len(multi_index) / len(records), 4) if records else 0.0,
        "group_map": group_map,
    }


def duplicates_are_blocking(result: dict) -> bool:
    """Exact/normalized duplicates and near-dups above threshold block promotion."""
    return bool(
        result["exact_duplicate_records"]
        or result["normalized_duplicate_records"]
        or result["near_duplicate_pairs"]
    )


# ----------------------------------------------------------------------- cli
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Detect duplicate and near-duplicate training examples.")
    ap.add_argument("--input", required=True, help="JSONL file or directory of JSONL files")
    ap.add_argument("--report", default=str(REPORTS_DIR / "duplicate_report.json"))
    ap.add_argument("--groups", default=None, help="Write id->group_id map for leakage-safe splitting")
    ap.add_argument("--max-list", type=int, default=50, help="Cap listed pairs/groups in the report")
    ap.add_argument("--exhaustive", action="store_true", help="Force O(n^2) comparison (small sets)")
    ap.add_argument("--fail-on-dup", action="store_true", help="Exit 1 if blocking duplicates exist")
    args = ap.parse_args(argv)

    records = collect_records(args.input)
    if not records:
        print(f"no records found in {args.input}", file=sys.stderr)
        return 2

    result = find_duplicates(records, exhaustive=True if args.exhaustive else None)
    full = result
    capped = dict(result)
    capped["near_duplicate_pairs"] = result["near_duplicate_pairs"][: args.max_list]
    capped["semantic_pairs"] = result["semantic_pairs"][: args.max_list]
    capped["clusters"] = result["clusters"][: args.max_list]
    capped["report_meta"] = {
        "generated_at": now_iso(),
        "input": rel(args.input),
        "truncated_lists_at": args.max_list,
    }
    write_json(args.report, capped)

    if args.groups:
        write_json(args.groups, full["group_map"])

    print(f"records: {result['total_records']}  mode: {result['mode']}")
    print(f"exact duplicates:      {result['exact_duplicate_records']}")
    print(f"normalized duplicates: {result['normalized_duplicate_records']}")
    print(f"near-duplicate pairs:  {len(result['near_duplicate_pairs'])} (>= {result['thresholds']['near_dup']})")
    print(f"semantic pairs:        {len(result['semantic_pairs'])} (>= {result['thresholds']['semantic']})")
    print(f"clusters:              {result['cluster_count']}  records in clusters: {result['records_in_clusters']}")
    print(f"report: {rel(args.report)}")

    if args.fail_on_dup and duplicates_are_blocking(result):
        print("FAIL: blocking duplicates present", file=sys.stderr)
        return 1
    return 0


def collect_records(path_str: str) -> list[dict]:
    path = Path(path_str)
    if path.is_dir():
        records: list[dict] = []
        for f in sorted(path.rglob("*.jsonl")):
            records.extend(load_jsonl(f))
        return records
    return load_jsonl(path)


if __name__ == "__main__":
    raise SystemExit(main())
