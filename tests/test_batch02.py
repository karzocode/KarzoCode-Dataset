"""Trusted, fixed Batch 02 source regressions; never executes arbitrary JSONL.

The algorithm checks execute the reviewed repository-authored smoke code only.
They compare multiple small input spaces with independent reference behaviour;
this is stronger than a syntax gate, not a general proof or model evaluation.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import copy
import hashlib
import json
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_batch import load_content
from lib.common import load_jsonl
from lib.record_builder import build_record
from check_batch02_examples import sql_rows


def authored_namespace(tranche, topic):
    matches = [item for items in load_content("b02", tranche).values() for item in items
               if item["group"] == f"b02-{tranche}-{topic}"]
    if len(matches) != 1 or matches[0]["_smoke"]["language"] != "python":
        raise AssertionError("fixed trusted fixture missing or ambiguous")
    namespace = {}
    exec(compile(matches[0]["_smoke"]["code"], "<trusted-b02-fixture>", "exec"), namespace)
    return namespace


class TestBatch02Contracts(unittest.TestCase):
    def test_category_language_dialect_and_shape_quotas(self):
        for tranche in ("t01", "t02"):
            with self.subTest(tranche=tranche):
                rows = load_jsonl(ROOT / f"data/reviewed/batch_02/b02_{tranche}.jsonl")
                metas = [row["metadata"] for row in rows]
                self.assertEqual(len(rows), 100)
                self.assertEqual(Counter(m["category"] for m in metas),
                                 {"programming": 90, "software_engineering": 10})
                for category, expected in (("programming", {"en": 54, "ar": 36}),
                                           ("software_engineering", {"en": 6, "ar": 4})):
                    self.assertEqual(Counter(m["language"] for m in metas if m["category"] == category), expected)
                self.assertEqual(Counter(m["dialect"] for m in metas if m["language"] == "ar"),
                                 {"egyptian": 22, "msa": 12, "mixed": 6})
                self.assertEqual(sum(m["multi_turn"] for m in metas), 20)
                self.assertEqual(len({m["id"] for m in metas}), 100)

    def test_full_reproduction_and_raw_parity(self):
        for tranche in ("t01", "t02"):
            raw = load_jsonl(ROOT / f"data/raw/batch_02/b02_{tranche}.jsonl")
            reviewed = load_jsonl(ROOT / f"data/reviewed/batch_02/b02_{tranche}.jsonl")
            promoted = copy.deepcopy(raw)
            self.assertTrue(all(r["metadata"]["quality_status"] == "draft" for r in raw))
            for row in promoted:
                row["metadata"]["quality_status"] = "reviewed"
            self.assertEqual(promoted, reviewed)
            rebuilt = []
            for category, items in load_content("b02", tranche).items():
                abbreviation = {"programming": "prog", "software_engineering": "swe"}[category]
                for number, seed in enumerate(items, 1):
                    item = dict(seed, id=f"kc-b02-{tranche}-{abbreviation}-{number:04d}", status="reviewed")
                    rebuilt.append(build_record(category, abbreviation, number, item, batch="b02",
                                                generator=f"scripts/batch02_content/{tranche}"))
            self.assertEqual(rebuilt, reviewed)

    def test_no_reused_openers_ids_or_groups(self):
        old = [row for path in (ROOT / "data/reviewed").rglob("*.jsonl")
               if "batch_02" not in path.parts for row in load_jsonl(path)]
        new = [row for path in (ROOT / "data/reviewed/batch_02").glob("*.jsonl") for row in load_jsonl(path)]
        self.assertEqual(len(new), 200)
        for field in ("id", "group_id"):
            self.assertEqual(len({row["metadata"][field] for row in new}), 200)
            self.assertFalse({row["metadata"][field] for row in new} & {row["metadata"][field] for row in old})
        self.assertEqual(len({r["messages"][0]["content"] for r in new}), 200)
        self.assertFalse({r["messages"][0]["content"] for r in new} & {r["messages"][0]["content"] for r in old})

    def test_every_code_record_has_exact_trusted_smoke_source(self):
        for tranche in ("t01", "t02"):
            for items in load_content("b02", tranche).values():
                for item in items:
                    answer = item["turns"][1][1]
                    if "```" in answer:
                        self.assertIn("_smoke", item)
                        self.assertIn(item["_smoke"]["code"], answer)

    def test_execution_reports_are_complete_and_match_current_sources(self):
        for tranche in ("t01", "t02"):
            report = json.loads((ROOT / f"reports/batch02_{tranche}_execution.json").read_text())
            checks = {item["group"]: item for item in report["checks"]}
            fixtures = {item["group"]: item["_smoke"]
                        for items in load_content("b02", tranche).values()
                        for item in items if "_smoke" in item}
            self.assertEqual(set(checks), set(fixtures))
            self.assertEqual(report["executed"], len(fixtures))
            self.assertEqual(report["failed"], 0)
            for group, fixture in fixtures.items():
                self.assertTrue(checks[group]["passed"])
                self.assertEqual(checks[group]["source_sha256"],
                                 hashlib.sha256(fixture["code"].encode()).hexdigest())

    def test_sql_runner_handles_semicolons_in_literals(self):
        self.assertEqual(sql_rows("CREATE TABLE t(v TEXT); INSERT INTO t VALUES ('a;b'); SELECT v FROM t;"),
                         [["a;b"]])
        with self.assertRaises(sqlite3.OperationalError):
            sql_rows("SELECT nonexistent FROM no_table;")


class TestBatch02AlgorithmReferences(unittest.TestCase):
    def test_lower_bound_against_linear_search(self):
        function = authored_namespace("t01", "binary-first")["first_index"]
        for size in range(5):
            for values in product(range(-1, 2), repeat=size):
                values = sorted(values)
                for target in range(-2, 3):
                    expected = values.index(target) if target in values else -1
                    self.assertEqual(function(values, target), expected)

    def test_window_maxima_against_bruteforce(self):
        function = authored_namespace("t02", "sliding-max")["maxima"]
        for size in range(1, 6):
            for values in product(range(-1, 2), repeat=size):
                for k in range(1, size+1):
                    expected = [max(values[i:i+k]) for i in range(size-k+1)]
                    self.assertEqual(function(values, k), expected)
        for values, k in (([], 1), ([1], 0), ([1], 2)):
            with self.assertRaises(ValueError): function(values, k)

    def test_closed_interval_union_and_idempotence(self):
        function = authored_namespace("t01", "merge-intervals")["merge"]
        options = [(a, b) for a in range(3) for b in range(a, 3)]
        for size in range(4):
            for intervals in product(options, repeat=size):
                result = function(intervals)
                expected = {x for a, b in intervals for x in range(a, b+1)}
                actual = {x for a, b in result for x in range(a, b+1)}
                self.assertEqual(actual, expected)
                self.assertEqual(function(result), result)
                self.assertTrue(all(left[1] < right[0] for left, right in zip(result, result[1:])))

    def test_unique_substring_against_enumeration(self):
        function = authored_namespace("t02", "longest-unique")["longest"]
        for size in range(7):
            for letters in product("ab", repeat=size):
                text = "".join(letters)
                expected = max((j-i for i in range(len(text)+1) for j in range(i,len(text)+1)
                                if len(set(text[i:j])) == j-i), default=0)
                self.assertEqual(function(text), expected)

    def test_dijkstra_against_relaxation(self):
        function = authored_namespace("t02", "dijkstra-guard")["distances"]
        edges = [(a, b) for a in range(3) for b in range(3) if a != b]
        for choices in product((None, 0, 1), repeat=len(edges)):
            graph = {0: [], 1: [], 2: []}
            for (a, b), weight in zip(edges, choices):
                if weight is not None: graph[a].append((b, weight))
            reference = {0: 0}
            for _ in range(2):
                for a in graph:
                    if a not in reference: continue
                    for b, weight in graph[a]:
                        reference[b] = min(reference.get(b, float("inf")), reference[a] + weight)
            self.assertEqual(function(graph, 0), reference)


if __name__ == "__main__":
    unittest.main()
