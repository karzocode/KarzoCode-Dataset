"""Regression tests for the third 100-record production tranche."""
from collections import Counter
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_batch import load_content
from lib.common import code_blocks, load_jsonl
from lib.record_builder import build_record


class TestTrancheT03(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviewed = load_jsonl(ROOT / "data/reviewed/batch_01/b01_t03.jsonl")

    def test_exact_quotas_and_unique_scenarios(self):
        metas = [r["metadata"] for r in self.reviewed]
        self.assertEqual(len(metas), 100)
        self.assertEqual(Counter(m["category"] for m in metas),
                         {"identity": 25, "personality": 35, "general": 25, "bilingual": 15})
        for category, size in (("identity", 25), ("personality", 35), ("general", 25), ("bilingual", 15)):
            self.assertEqual(Counter(m["language"] for m in metas if m["category"] == category),
                             {"en": size * 3 // 5, "ar": size * 2 // 5})
        self.assertEqual(Counter(m["difficulty"] for m in metas),
                         {"beginner": 25, "intermediate": 45, "advanced": 30})
        self.assertEqual(Counter(m["dialect"] for m in metas if m["language"] == "ar"),
                         {"egyptian": 22, "msa": 12, "mixed": 6})
        self.assertEqual(sum(m["multi_turn"] for m in metas), 22)
        self.assertEqual(len({m["group_id"] for m in metas}), 100)
        self.assertEqual(len({m["id"] for m in metas}), 100)
        self.assertEqual(len({r["messages"][0]["content"] for r in self.reviewed}), 100)
        for tranche in ("t01", "t02"):
            old = load_jsonl(ROOT / f"data/reviewed/batch_01/b01_{tranche}.jsonl")
            self.assertFalse({m["group_id"] for m in metas} & {r["metadata"]["group_id"] for r in old})
            self.assertFalse({r["messages"][0]["content"] for r in self.reviewed}
                             & {r["messages"][0]["content"] for r in old})

    def test_raw_parity_without_premature_approval(self):
        raw = load_jsonl(ROOT / "data/raw/batch_01/b01_t03.jsonl")
        self.assertEqual(len(raw), 100)
        for original, reviewed in zip(raw, self.reviewed):
            self.assertEqual(original["metadata"]["quality_status"], "draft")
            self.assertEqual(reviewed["metadata"]["quality_status"], "reviewed")
            promoted = copy.deepcopy(original)
            promoted["metadata"]["quality_status"] = "reviewed"
            self.assertEqual(promoted, reviewed)

    def test_build_reproduces_complete_reviewed_records(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "rebuilt.jsonl"
            # Construct records in memory using the same public builder contract;
            # no report or existing dataset file is overwritten by this test.
            rebuilt = []
            content = load_content("b01", "t03")
            for category, abbreviation in (("identity", "idn"), ("personality", "pers"),
                                           ("general", "gen"), ("bilingual", "bi")):
                for number, seed in enumerate(content[category], 1):
                    item = dict(seed, id=f"kc-b01-t03-{abbreviation}-{number:04d}", status="reviewed")
                    rebuilt.append(build_record(category, abbreviation, number, item, batch="b01",
                                                generator="scripts/batch01_content/t03"))
            output.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rebuilt) + "\n")
            self.assertEqual(load_jsonl(output), self.reviewed)

    def test_check_only_writes_nothing(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "must-not-exist.jsonl"
            report = ROOT / "reports/batch_build_report.json"
            before = report.read_bytes()
            result = subprocess.run(
                [sys.executable, "scripts/build_batch.py", "--batch", "b01", "--tranche", "t03",
                 "--check-only", "--out", str(output)],
                cwd=ROOT, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("all quotas satisfied", result.stdout)
            self.assertFalse(output.exists())
            self.assertEqual(before, report.read_bytes())

    def test_python_teaching_example_outputs_three(self):
        snippets = [code for record in self.reviewed for message in record["messages"]
                    if message["role"] == "assistant"
                    for language, code in code_blocks(message["content"]) if language == "python"]
        self.assertEqual(len(snippets), 1)
        result = subprocess.run([sys.executable, "-I", "-c", snippets[0]],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "3\n")


if __name__ == "__main__":
    unittest.main()
