# Batch 02 — programming and software-engineering delivery

Generated: 2026-12-24T10:32:11Z. Values below come from the saved JSON reports, not estimates
of model ability. Batch 01 remains at 300 records; this delivery starts Batch 02
under its existing 90/10 allocation rather than changing the foundations batch.

## Delivered data

| File | Records |
|---|---:|
| `data/reviewed/batch_02/b02_t01.jsonl` | 100 |
| `data/reviewed/batch_02/b02_t02.jsonl` | 100 |
| Total | 200 |

- Categories: 180 programming,
  20 software engineering.
- Languages: 120 English / 80 Arabic.
- Difficulty: 43 beginner / 94 intermediate /
  63 advanced. Both tranches satisfy unchanged quota tolerances.
- Multi-turn conversations: 40.
- Distinct subcategories: 40.
- Assistant characters: median 284,
  p90 576, maximum 1017.
- Status: `reviewed` means automated gates plus author self-review, not external
  human approval. No records are approved or assigned to final training splits.

## Verification

- Strict validation: 0 errors,
  0 warnings.
- Executable author-owned examples: 127, failures: 0.
  Breakdown: 77 Python, 26 JavaScript/Node,
  24 SQLite examples with expected result rows.
- Conceptual/design records without executable fixtures: 73.
- All code-bearing records have a matching smoke fixture. Source fingerprints and
  results are stored in `batch02_t01_execution.json` and `batch02_t02_execution.json`.
- Combined duplicate gate over 603 reviewed examples:
  0 exact, 0 normalized,
  0 near pairs, 0 semantic pairs;
  0 clusters at the configured thresholds.
- Unit suite: 53 tests, 0 failures,
  0 errors, 0 skipped.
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
