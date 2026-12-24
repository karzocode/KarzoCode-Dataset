"""Generate a concise Batch 02 delivery report from saved, machine-generated gates."""
from collections import Counter
import json
from pathlib import Path

from lib.common import REPO_ROOT, now_iso


def main():
    def load(name):
        return json.loads((REPO_ROOT / "reports" / name).read_text())

    stats = load("batch02_statistics.json")
    duplicate = load("batch02_combined_duplicates.json")
    tests = load("batch02_tests.json")
    validations = [load(f"batch02_{tranche}_validation.json") for tranche in ("t01", "t02")]
    executions = [load(f"batch02_{tranche}_execution.json") for tranche in ("t01", "t02")]
    languages = Counter()
    for execution in executions:
        languages.update(execution["by_language"])
    shape = stats["shape"]
    counts = stats["language_statistics"]["counts"]
    difficulty = shape["difficulty"]
    total_executed = sum(item["executed"] for item in executions)
    total_failed = sum(item["failed"] for item in executions)
    categories = stats["category_statistics"]
    text = f"""# Batch 02 — programming and software-engineering delivery

Generated: {now_iso()}. Values below come from the saved JSON reports, not estimates
of model ability. Batch 01 remains at 300 records; this delivery starts Batch 02
under its existing 90/10 allocation rather than changing the foundations batch.

## Delivered data

| File | Records |
|---|---:|
| `data/reviewed/batch_02/b02_t01.jsonl` | {validations[0]['meta']['records']} |
| `data/reviewed/batch_02/b02_t02.jsonl` | {validations[1]['meta']['records']} |
| Total | {stats['records']} |

- Categories: {categories['programming']['count']} programming,
  {categories['software_engineering']['count']} software engineering.
- Languages: {counts['en']} English / {counts['ar']} Arabic.
- Difficulty: {difficulty['beginner']} beginner / {difficulty['intermediate']} intermediate /
  {difficulty['advanced']} advanced. Both tranches satisfy unchanged quota tolerances.
- Multi-turn conversations: {shape['multi_turn']}.
- Distinct subcategories: {stats['diversity_audit']['distinct_subcategories']}.
- Assistant characters: median {shape['assistant_chars']['p50']},
  p90 {shape['assistant_chars']['p90']}, maximum {shape['assistant_chars']['max']}.
- Status: `reviewed` means automated gates plus author self-review, not external
  human approval. No records are approved or assigned to final training splits.

## Verification

- Strict validation: {sum(v['summary']['errors'] for v in validations)} errors,
  {sum(v['summary']['warnings'] for v in validations)} warnings.
- Executable author-owned examples: {total_executed}, failures: {total_failed}.
  Breakdown: {languages['python']} Python, {languages['javascript']} JavaScript/Node,
  {languages['sql']} SQLite examples with expected result rows.
- Conceptual/design records without executable fixtures: {stats['records'] - total_executed}.
- All code-bearing records have a matching smoke fixture. Source fingerprints and
  results are stored in `batch02_t01_execution.json` and `batch02_t02_execution.json`.
- Combined duplicate gate over {duplicate['total_records']} reviewed examples:
  {duplicate['exact_duplicate_records']} exact, {duplicate['normalized_duplicate_records']} normalized,
  {len(duplicate['near_duplicate_pairs'])} near pairs, {len(duplicate['semantic_pairs'])} semantic pairs;
  {duplicate['cluster_count']} clusters at the configured thresholds.
- Unit suite: {tests['tests_run']} tests, {tests['failures']} failures,
  {tests['errors']} errors, {tests['skipped']} skipped.
- Additional reference comparisons exercise lower-bound search, interval merging,
  sliding maxima, unique substrings, and Dijkstra on enumerated small input spaces.

## What is stronger in this delivery

Executable contracts include input preservation, aliasing, Unicode boundaries,
iteration, asynchronous ordering, transaction constraints, SQL NULL semantics,
and algorithmic edge cases. Engineering cases cover outbox delivery, overlapping
migrations, overload/backpressure, rollback versus data recovery, authorization,
cache invalidation, observability, and test design. Follow-ups challenge assumptions
instead of merely asking the assistant to repeat an answer.

## Limits

Smoke tests and small reference comparisons are not formal correctness proofs.
Framework advice, production deployment designs, and C/C++/Java concepts have not
been compiled or integrated into real applications here. The executable portion
is intentionally concentrated on standard-library Python, Node, and SQLite.
No private protected-term list was loaded by validation. Deduplication is a text
similarity heuristic, not proof of conceptual novelty. The dataset has not been
used to train or benchmark a model in this session, so no capability gain is claimed.

The fixture runner imports and executes trusted repository-authored code only.
Its timeout and temporary working directory are not a security sandbox. Do not
adapt it to execute untrusted uploaded examples without a real isolation design.

Reproduction steps and scope are in `docs/BATCH02_PLAN.md`.
"""
    path = REPO_ROOT / "reports/batch02_report.md"
    path.write_text(text)
    print(path.relative_to(REPO_ROOT))


if __name__ == "__main__":
    main()
