# Final Dataset Report

**Status: the 50,000-example dataset does not exist yet. 203 examples exist** (103 pilot + 100 batch-01 tranche t01).

This file is deliberately not a completion certificate. It records what is
actually present in the repository, verified by counting files, and what remains.

## Verified current state (2026-12-24)

| Split / set | Records | File |
|---|---|---|
| Pilot, raw draft | 103 | `data/raw/pilot/pilot.jsonl` |
| Pilot, reviewed (automated gate + author self-review) | 103 | `data/reviewed/pilot/pilot.jsonl` |
| Batch 01, tranche t01 (4 foundations categories) | 100 | `data/reviewed/batch_01/b01_t01.jsonl` |
| Training / validation / testing (final dataset) | **0 / 0 / 0** | `data/training/`, `data/validation/`, `data/testing/` (empty, placeholders only) |
| Production batches b01–b05 | **0** | `batches/batch_0*/README.md` state NOT STARTED |

Counted with:

```bash
wc -l data/raw/pilot/pilot.jsonl data/reviewed/pilot/pilot.jsonl
ls -la data/training data/validation data/testing
```

## Acceptance criteria from the brief

| Criterion | Status | Evidence |
|---|---|---|
| 50,000 valid examples | **not met** — 203 (103 pilot + 100 tranche) | file counts above |
| Category distribution documented | met for the pilot; production not started | `reports/category_statistics.json` |
| Language distribution documented | met for the pilot; production not started | `reports/language_statistics.json` |
| Every example has valid metadata | met for the 100 pilot records | `reports/validation_report.json` (0 errors) |
| Duplicate checks completed | met for the pilot | `reports/duplicate_report.json` (0 duplicates) |
| Quality checks completed | met for the pilot | `reports/quality_report.json` → PASS |
| Train/validation/test split documented | mechanism proven on the pilot (dry run, `--allow-unapproved`); final split not produced | `reports/split_manifest.json` |
| Original raw data preserved | met — `data/raw/` is never edited in place; the reviewed file is a separate artifact | build script writes `--status` variants separately |
| Dataset provenance documented | met per record (`metadata.provenance`) | pilot records |
| Training configuration prepared | met (config + routine + evaluation plan); **not executed** | `training/` |
| Evaluation benchmarks prepared | plan prepared; suites to be authored with batch 01 | `training/evaluation_plan.md` |
| No real secrets or unauthorised private data | met — 0 credential-shaped matches beyond one local CI placeholder | validation report |

## Why nothing beyond the pilot exists

The brief requires explicit approval after the pilot. Full production has not
started, so any claim of 10,000 or 50,000 examples would be false. The five batch
directories currently contain only a NOT STARTED note.

## What happens after approval

1. Batch 01 (10,000: identity, personality, general, bilingual) — the voice layer,
   generated first because everything else must match it.
2. Batches 02–05 per `config/categories.json → batch_plan`.
3. Each batch: generate → validate → deduplicate → balance → review sample →
   `reports/quality_report.json` per batch → merge into `data/reviewed/`.
4. Final: `split_dataset.py` (grouped, stratified, 90/5/5) → `export_dataset.py`
   → baseline evaluation → training → post-training evaluation report.

## Honest caveats

- The pilot's 103 records and the batch-01 tranche's 100 records were validated automatically and self-reviewed; they have
  **not** had independent human or native-speaker review, which is why no record is
  marked `approved`.
- The pilot covers 82 of 142 declared subcategory names. Coverage at scale is a
  production requirement, not something the pilot demonstrates.
- Token counts in every report are estimates from character ratios. Measure with the
  real base tokenizer before choosing a sequence length.
- The assistant's model is Karzo 1.0; no base checkpoint, parameter count or serving
  detail appears in this repository or in any record. That detail lives in a local,
  gitignored `.env.local` (see `training/README.md` §0).
- No fine-tuned model exists. No evaluation numbers exist beyond the automated
  dataset checks.
