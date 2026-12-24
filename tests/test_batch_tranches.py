"""Regression checks for distinct, reproducible production tranches."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_batch import load_content
from lib.record_builder import build_record


class TestBatchTranches(unittest.TestCase):
    def test_legacy_t01_still_matches_reviewed_dialogues(self):
        content = load_content("b01", "t01")
        stored = [json.loads(line) for line in
                  (ROOT / "data/reviewed/batch_01/b01_t01.jsonl").read_text().splitlines()]
        for category, items in content.items():
            expected = [r["messages"] for r in stored if r["metadata"]["category"] == category]
            self.assertEqual(expected, [build_record(category, "test", n, item)["messages"]
                                        for n, item in enumerate(items, 1)])

    def test_t02_does_not_reuse_t01_openers_or_groups(self):
        first = [item for items in load_content("b01", "t01").values() for item in items]
        second = [item for items in load_content("b01", "t02").values() for item in items]
        self.assertEqual(len(second), 100)
        self.assertFalse({i["turns"][0][1] for i in first} & {i["turns"][0][1] for i in second})
        self.assertFalse({i["group"] for i in first} & {i["group"] for i in second})
        self.assertEqual(len({i["group"] for i in second}), 100)

    def test_unknown_tranche_cannot_fall_back_to_t01(self):
        with self.assertRaisesRegex(SystemExit, "no content package"):
            load_content("b01", "t99")

    def test_check_only_passes_without_mutating_seeds(self):
        content = load_content("b01", "t02")
        before = copy.deepcopy(content)
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/build_batch.py"),
             "--batch", "b01", "--tranche", "t02", "--check-only"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("all quotas satisfied", result.stdout)
        self.assertEqual(before, load_content("b01", "t02"))

    def test_t02_reviewed_export_reproducible(self):
        content = load_content("b01", "t02")
        path = ROOT / "data/reviewed/batch_01/b01_t02.jsonl"
        stored = [json.loads(line) for line in path.read_text().splitlines()]
        abbreviations = {"identity": "idn", "personality": "pers", "general": "gen", "bilingual": "bi"}
        rebuilt = []
        for cat in abbreviations:
            for n, seed in enumerate(content[cat], 1):
                item = dict(seed, id=f"kc-b01-t02-{abbreviations[cat]}-{n:04d}", status="reviewed")
                rebuilt.append(build_record(cat, abbreviations[cat], n, item, batch="b01",
                                            generator="scripts/batch01_content/t02"))
        self.assertEqual(stored, rebuilt)
        self.assertEqual(len({r["metadata"]["id"] for r in stored}), 100)
        self.assertTrue(all(r["metadata"]["quality_status"] == "reviewed" for r in stored))


if __name__ == "__main__":
    unittest.main()
