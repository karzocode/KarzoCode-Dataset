# Batch 02 — programming core

## Scope and authorisation

The user's latest request authorises **200 further records** and asks for a much
stronger programming/software focus. These start Batch 02, not t04/t05 of Batch 01:
Batch 01's foundations allocation is deliberately unchanged. The pre-existing
Batch 02 allocation is 90% programming / 10% software engineering, so the two new
100-record tranches deliver **180 programming + 20 software-engineering records**.
No quotas or validation/deduplication thresholds were relaxed. Batches 03–05 have
not been started. No model training was run.

## Measured delivery

| Dimension | b02/t01 | b02/t02 | Combined |
|---|---:|---:|---:|
| Records | 100 | 100 | 200 |
| Programming / software engineering | 90 / 10 | 90 / 10 | 180 / 20 |
| English / Arabic | 60 / 40 | 60 / 40 | 120 / 80 |
| Beginner / intermediate / advanced | 23 / 47 / 30 | 20 / 47 / 33 | 43 / 94 / 63 |
| Arabic: Egyptian / MSA / mixed | 22 / 12 / 6 | 22 / 12 / 6 | 44 / 24 / 12 |
| Multi-turn | 20 | 20 | 40 |
| Code-bearing records, all with smoke fixtures | 64 | 63 | 127 |
| Python / JavaScript / SQLite fixtures | 39 / 13 / 12 | 38 / 13 / 12 | 77 / 26 / 24 |
| Conceptual records without execution | 36 | 37 | 73 |
| Strict validation errors / warnings | 0 / 0 | 0 / 0 | 0 / 0 |

Language distribution is also 60/40 within each category. Difficulty counts meet
the existing quota tolerances; they are not claimed to match the target exactly.
There are 40 distinct subcategories across the two tranches, 200 distinct initial
user messages, and 200 distinct group IDs. Earlier raw/reviewed JSONL files were
hash-checked unchanged. The current dataset has 603 records: 103 pilot + 300 Batch
01 + 200 Batch 02. These are not 603 newly authored records.

## What the examples teach

- Explicit function contracts: mutation versus copies, missing versus null, mutable
  defaults, sentinels, aliasing, iteration consumption, and type-validation edges.
- Tested algorithms: lower bounds, BFS, topological sorting with cycle detection,
  interval merging, sliding maxima, nonnegative shortest paths, union-find, and
  substring windows. Complexity statements include important assumptions.
- Realistic debugging: request races, stale closures/state, N+1 queries, join fanout,
  flaky timing and test-order dependencies, source-map/release matching, and retention.
- Database correctness: null semantics, joins, deterministic ties, transaction
  savepoints, foreign-key enforcement, optimistic version checks, and constraints.
- Software judgement: outbox delivery, idempotency, expand/contract migrations,
  overload policy, rollback/data recovery, authorization, and observability.
- Follow-ups test whether a recommendation survives a changed requirement or an
  incorrect suggestion; they are not extra paraphrases counted as separate records.

## Verification and limits

`validate.py` checks schema, metadata, code syntax, identity, security and text
similarity. Its Python checks do **not** execute untrusted input. The separate
`check_batch02_examples.py` runner requires explicit `--trusted-authored` consent
and imports only the fixed repository packages listed in its CLI. It runs Python
and Node assertions in temporary working directories and checks SQLite result
rows against independently specified expected rows. Missing Node is a failure,
not a passing skip. This runner is **not a sandbox**; never use it for uploads or
arbitrary dataset code. Python isolation flags, a timeout and a temporary working
directory do not prevent malicious code from accessing the host.

All 127 registered smoke fixtures pass. The unit suite contains 53 tests,
including fixture/source fingerprint checks, complete JSONL reconstruction,
raw/reviewed parity, uniqueness checks and independent algorithm comparisons:

| Reference comparison | Enumerated valid cases |
|---|---:|
| Lower bound vs linear search | 605 |
| Sliding maxima vs brute force | 1,641 |
| Closed-interval union and idempotence | 259 |
| Unique substring length vs enumeration | 127 |
| Dijkstra vs repeated relaxation on three-node graphs | 729 |

These 3,361 small cases plus explicit invalid cases are additional regression
coverage, not a mathematical proof. Tests also cover equal-priority vertices
whose IDs have incomparable Python types, and rejection of negative edge weights.
The 73 conceptual/framework/engineering records do not have integration execution
coverage. C/C++/Java concepts were reviewed as explanations, not compiled programs.
Actual web frameworks, database servers other than SQLite, browsers, production
concurrency and deployment environments were not exercised. These are current
coverage gaps, not implied successes.

The exhaustive duplicate check over all 603 reviewed examples finds no exact,
normalized, near (0.90), or semantic (0.82) pairs and no clusters. It is a heuristic,
not proof of concept-level novelty. No local protected-term list was loaded.
`reviewed` means automated gates plus author self-review. External human approval
is pending; no records are marked `approved` or assigned to final data splits.

## Files and reproduction

Seeds: `scripts/batch02_content/{t01,t02}/{programming,software_engineering}.py`.
The helper in `scripts/batch02_content/__init__.py` assembles metadata and code
fences only; it does not generate scenario variations. `_smoke` author fixtures
remain in source and are not extra fields in the exported dataset schema.

Data: `data/raw/batch_02/b02_{t01,t02}.jsonl` (draft originals) and
`data/reviewed/batch_02/b02_{t01,t02}.jsonl` (same content, reviewed status).
Reports: `reports/batch02_*`, including per-tranche build, strict validation,
execution and statistics; combined statistics/duplicates; a test summary; and
`reports/batch02_report.md` generated by `scripts/report_batch02.py`.

Non-writing quota checks, verification and report generation:

```bash
python3 scripts/build_batch.py --batch b02 --tranche t01 --check-only
python3 scripts/build_batch.py --batch b02 --tranche t02 --check-only
python3 scripts/check_batch02_examples.py --tranche t01 --trusted-authored \
    --report reports/batch02_t01_execution.json
python3 scripts/check_batch02_examples.py --tranche t02 --trusted-authored \
    --report reports/batch02_t02_execution.json
python3 scripts/validate.py --input data/reviewed/batch_02/b02_t01.jsonl \
    --stage batch --strict --report reports/batch02_t01_validation.json
python3 scripts/validate.py --input data/reviewed/batch_02/b02_t02.jsonl \
    --stage batch --strict --report reports/batch02_t02_validation.json
python3 scripts/deduplicate.py --input data/reviewed --exhaustive --fail-on-dup \
    --report reports/batch02_combined_duplicates.json
python3 -m unittest discover -s tests -v
python3 scripts/report_batch02.py
```

Raw originals should not be overwritten. To check a rebuild, use a temporary
workspace-relative `--out` path and compare with the originals. The tests already
reconstruct full records without rewriting the stored datasets. The legacy unit
suite writes a shared validation report; that historical report was preserved
around the test run in this session. `report_batch02.py` consumes the saved JSON
gate artifacts and test summary; rerun those checks before refreshing a report
after changes.

## Next step

External review of the two tranches; then continue b02/t03 only if authorised.
Batch 02 is 200 / 10,000; 9,800 records remain. Batch 01 remains 300 / 10,000.
Evaluate actual model improvement after training on a versioned, leakage-safe
split and independent held-out programming and engineering tasks. More examples
alone do not demonstrate higher accuracy or safe production behaviour.
