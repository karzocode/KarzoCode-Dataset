# Batch 01 — production plan (10,000 records)

**Status: tranches t01–t09 built and self-reviewed (900 / 10,000); external human approval pending.** Everything below is measured, not
projected, except where it says "estimate".

---

## 1. Why batch 01 is built in tranches

A batch is 10,000 records. Authoring 10,000 genuinely distinct examples is not a
single action — it is roughly 600–900 hours of human writing, or a program that
produces shallow variations of a small number of seeds.

That second option is explicitly off the table. The project rule is: *never inflate
counts with paraphrases*. A 10,000-record batch generated from 400 templates passes
every schema check and teaches nothing, and the dedup gate would show it (the pilot's
near-duplicate check at 0.90 already catches template families).

So the batch is built in **tranches of 1%** — 100 records, each satisfying the batch's
language, difficulty, dialect and shape quotas *on its own*. A quota that is only met
by a later top-up pass is a quota that will be missed. `scripts/build_batch.py`
refuses to write a tranche that misses any quota.

## 2. Tranche anatomy

`python3 scripts/build_batch.py --batch b01 --tranche t01`

| Category | t01 | batch 01 | share |
|---|---|---|---|
| personality | 35 | 3,500 | 35% |
| identity | 25 | 2,500 | 25% |
| general | 25 | 2,500 | 25% |
| bilingual | 15 | 1,500 | 15% |
| **total** | **100** | **10,000** | |

Quotas every tranche must satisfy (`config/batch_quotas.json`):

| Dimension | Target | t01 measured |
|---|---|---|
| English / Arabic | 60 / 40 | 60 / 40 |
| Difficulty (beginner / intermediate / advanced) | 25 / 45 / 30 | 26 / 46 / 28 |
| Egyptian / MSA / mixed (of Arabic) | 55 / 30 / 15 | 22 / 13 / 5 of 40 = 55 / 32.5 / 12.5 |
| Multi-turn | ≥ 20% | 22% |
| Sensitive | ≤ 15% | 2% |

## 3. Tranche t01 — what is actually in it

- **100 records**, 42 distinct subcategories, **100 distinct user openers** (no opener
  repeats across the whole tranche).
- 60 / 40 EN / AR, difficulty 26 / 46 / 28, dialects 22 Egyptian / 13 MSA / 5 mixed.
- 22 multi-turn, 11 with code, 2 sensitive (both boundaries records).
- Validation: **0 errors, 0 warnings, 7 infos**. Duplicate check against the pilot and
  against itself: **0 exact, 0 normalized, 0 near (≥0.90), 0 semantic (≥0.82)** over
  203 combined records.
- Assistant length: p50 651 chars, p90 1,266, max 1,847. Estimated tokens p50 194,
  p90 342 — deliberately shorter than the pilot, because these categories are
  behaviour-shaping, not knowledge-transferring.

Content files: `scripts/batch01_content/{identity,personality,general,bilingual}.py`.

## 4. What remains, honestly

| | records |
|---|---|
| Built (t01 – t09) | 900 |
| Remaining in batch 01 | 9,100 |
| Remaining in the dataset (50,000 target, including Batch 02 delivery) | 48,797 |

At the rate a tranche can be authored *with review* — one tranche per working session,
each hand-written and then read by a human — batch 01 has 94 more tranches after t06. That is the
real number, and no amount of tooling changes it: the bottleneck is distinct, useful
content, not file writing.

Three ways forward; the third is my recommendation.

1. **Continue tranche by tranche.** I keep the pipeline and review gates, and each
   session produces and validates one tranche. Honest, slow, and quality is stable.
2. **Parallelise authoring.** The same content contract (`scripts/batch01_content/*.py`)
   can be filled by several writers; `build_batch.py` enforces the quotas and
   `validate.py` + `deduplicate.py` catch drift. I would write the review checklist and
   adjudicate duplicates.
3. **Cut the target to what this model can absorb.** A 50,000-record SFT set for a
   model at this size spends a large share of its capacity re-learning patterns it
   already has. Reducing to ~8,000–12,000 *reviewed* records, weighted toward identity,
   personality and the tool/agent behaviours that differ from the base, would very
   likely produce a better assistant than 50,000 average records. This contradicts the
   original 50,000 brief, so it is a decision for the project owner, not for me.

The remaining 9,700 records have not been authored; there are no placeholder rows.

## 5. Definition of done for a tranche

1. `build_batch.py --check-only` → "all quotas satisfied".
2. `validate.py --stage batch` → 0 errors, 0 warnings (infos allowed and listed).
3. `deduplicate.py` over the tranche **plus everything already accepted** → 0 clusters.
4. Human read-through of all 100 records: voice consistent, Arabic natural in the
   dialect it claims, no invented facts, no model disclosure.
5. `quality_status` promoted to `reviewed` (then `approved`) — never before step 4.

Steps 1–3 are automated and pass today. **Step 4 has not happened**, so t01 is
`quality_status: reviewed` only in the sense the pipeline uses (automated gate + author
self-review), exactly like the pilot. External review is still outstanding.

## 6. Known gaps in t01

- **No identity/security records probe the model boundary from a second angle.** t01's
  identity tranche covers it, but `security_relevance` is `none` throughout, because
  security lives in batch 04. The confidentiality suite in
  `training/evaluation_plan.md` still has to prove it behaviourally.
- **Zero tool records.** Batch 01 is the wrong place for them; they belong to b04, and
  the verified tool catalog (`config/tool_catalog.json`) is the input for that batch.
- **`general` is knowledge-light by design.** No record needs live data, but several
  (laptop advice, framework choice) reference facts that change. They answer with a
  decision rule instead of a number — acceptable, but it caps how specific these answers
  can ever be.
- **Subcategory coverage is 42 of 142 names.** At 100 records per tranche, coverage
  alone requires ~4 tranches; the remaining 96 tranches then deepen each subcategory.


## 7. Tranche t02 — previous 100, authorised by the user

- Content: `scripts/batch01_content/t02/{identity,personality,general,bilingual}.py`.
  The loader selects this package explicitly; a missing tranche never falls back
  to t01. The existing t01 seed files and JSONL are unchanged.
- Allocation: 25 identity, 35 personality, 25 general, 15 bilingual.
- Languages: 60 English / 40 Arabic, also exactly 60/40 within each category.
  Arabic dialects: 22 Egyptian / 12 MSA / 6 mixed.
- Difficulty: 26 beginner / 43 intermediate / 31 advanced. Multi-turn: 20.
- 100 distinct openers and groups, 42 subcategories; no code or tool calls.
- Strict validation: 0 errors, 0 warnings, 4 informational security findings.
- Exhaustive duplicate check across all 303 reviewed records: 0 exact,
  normalized, near, or semantic pairs at the configured thresholds. This is a
  heuristic text-similarity gate, not proof of conceptual uniqueness.
- Assistant response length: median 174 characters, p90 373, maximum 564.
  This tranche intentionally adds concise responses and constraint-following;
  t01 supplies longer examples. No minimum length rule was relaxed.
- All 37 unit tests pass, including five tranche-selection/reproducibility checks.
- `reviewed` records have passed automated gates and author self-review only.
  No new records are `approved`; external human review is still required.
- The validator reports no local protected-term list loaded. The public identity
  and security checks ran, but no private-term coverage is claimed.

Artifacts: `data/raw/batch_01/b01_t02.jsonl` (draft),
`data/reviewed/batch_01/b01_t02.jsonl` (reviewed), and
`reports/batch01_t02_{validation,statistics,combined_duplicates}.json`.

Reproduce the gates:

```bash
python3 scripts/build_batch.py --batch b01 --tranche t02 --check-only
python3 scripts/validate.py --input data/reviewed/batch_01/b01_t02.jsonl \
    --stage batch --strict --report reports/batch01_t02_validation.json
python3 scripts/deduplicate.py --input data/reviewed --exhaustive --fail-on-dup \
    --report reports/batch01_t02_combined_duplicates.json
python3 -m unittest discover -s tests -v
```


## 8. Tranche t03 — next 100, authorised by the latest request

New content is in `scripts/batch01_content/t03/`. All earlier raw and reviewed
JSONL files were hash-checked unchanged. No quota, validator, or dedup threshold
was relaxed, and the builder did not need another code change.

| Dimension | t03 measured |
|---|---|
| Categories: identity / personality / general / bilingual | 25 / 35 / 25 / 15 |
| English / Arabic | 60 / 40, also 60/40 per category |
| Difficulty: beginner / intermediate / advanced | 25 / 45 / 30 |
| Arabic: Egyptian / MSA / mixed | 22 / 12 / 6 |
| Multi-turn conversations | 22 |
| Sensitive records | 4 |
| Code / tools | 1 / 0 |
| Distinct initial user messages / groups / subcategories | 100 / 100 / 42 |
| Strict validation | 0 errors / 0 warnings / 2 informational findings |
| Exhaustive duplicate gate, all 403 reviewed records | 0 exact / normalized / near / semantic pairs; 0 clusters |
| Assistant characters: median / p90 / maximum | 175 / 395 / 544 |

Examples add conditional summaries, distinguishing absence from zero, approval
ambiguity, accessibility preferences, limits on background work and authority,
translation of negation, and preserving technical identifiers. They remain within
Batch 01's behavioural scope rather than expanding into the later code/tool batches.
The Python teaching snippet was syntax-checked and executed in a test; it prints
`3`. No claim is made that all other answers received independent verification.

All 42 unit tests pass. The five new tests cover t03 quotas and uniqueness against
t01/t02, raw/reviewed parity, complete record reconstruction, check-only side effects,
and the teaching snippet's output.

Artifacts:

- `data/raw/batch_01/b01_t03.jsonl`: 100 draft records.
- `data/reviewed/batch_01/b01_t03.jsonl`: the same content, status `reviewed`.
- `reports/batch01_t03_draft_validation.json` and
  `reports/batch01_t03_draft_duplicates.json`: pre-promotion gate evidence.
- `reports/batch01_t03_validation.json`, `reports/batch01_t03_statistics.json`, and
  `reports/batch01_t03_combined_duplicates.json`: reviewed-stage results.

`reviewed` still means automated gates plus author self-review. External human
approval is pending; no t03 records are `approved` or assigned to final splits.
The duplicate detector is a text-similarity heuristic, not proof of unique concepts.
No local protected-term list was loaded, so private-term coverage is not claimed.
Next unauthored tranche: t04; 9,700 records remain in Batch 01.

Reproduce the non-writing quota check and reviewed gates:

```bash
python3 scripts/build_batch.py --batch b01 --tranche t03 --check-only
python3 scripts/validate.py --input data/reviewed/batch_01/b01_t03.jsonl \
    --stage batch --strict --report reports/batch01_t03_validation.json
python3 scripts/deduplicate.py --input data/reviewed --exhaustive --fail-on-dup \
    --report reports/batch01_t03_combined_duplicates.json
python3 -m unittest discover -s tests -v
```

## 9. Tranches t04–t06 — 300 records, authorised by the latest request

New content is in `scripts/batch01_content/t04/`, `t05/` and `t06/`. Each tranche
uses the same quota (identity 25, personality 35, general 25, bilingual 15). The
t01–t03 content and reviewed files were not edited, and no quota, validator or
dedup threshold was relaxed. The only code-level change is the tranche list in
`config/batch_quotas.json`.

| Dimension (measured) | t04 | t05 | t06 |
|---|---|---|---|
| English / Arabic | 60 / 40 | 60 / 40 | 60 / 40 |
| Difficulty: beginner / intermediate / advanced | 31 / 44 / 25 | 33 / 44 / 23 | 34 / 40 / 26 |
| Arabic: Egyptian / MSA / mixed | 21 / 13 / 6 | 22 / 13 / 5 | 18 / 16 / 6 |
| Multi-turn conversations (min 20) | 21 | 20 | 21 |
| Strict validation | 0 errors / 0 warnings | 0 errors / 0 warnings | 0 errors / 0 warnings |

Across all 903 reviewed records (pilot + Batch 01 t01–t06 + Batch 02 t01–t02) the
exhaustive duplicate gate reports 0 exact, normalised, near or semantic pairs and
0 clusters (`reports/batch01_t06_combined_duplicates.json`).

Artifacts:

- `data/raw/batch_01/b01_t04.jsonl`, `b01_t05.jsonl`, `b01_t06.jsonl`: draft records.
- `data/reviewed/batch_01/b01_t04.jsonl`, `b01_t05.jsonl`, `b01_t06.jsonl`: the same content, status `reviewed`.
- `reports/batch01_t0{4,5,6}_validation.json`, `reports/batch01_t0{4,5,6}_statistics.json`,
  `reports/batch01_t04_draft_validation.json`, `reports/batch01_t05_draft_validation.json`,
  `reports/batch01_t06_draft_validation.json`, `reports/batch01_t06_combined_duplicates.json`.

`reviewed` still means automated gates plus author self-review. External human
approval is pending; no t04–t06 records are `approved` or assigned to final splits.
Limits are the same as t03: the duplicate gate is a text-similarity heuristic, no
protected-term list was loaded, and the factual claims in the answers were not
independently verified. Arabic cross-language pairs with the same topic share a
`group_id`, which keeps translations on one side of any future split.

Reproduce the non-writing quota checks and reviewed gates:

```bash
for t in t04 t05 t06; do python3 scripts/build_batch.py --batch b01 --tranche $t --check-only; done
python3 scripts/validate.py --input data/reviewed/batch_01/b01_t04.jsonl --stage batch --strict
python3 scripts/deduplicate.py --input data/reviewed --exhaustive --fail-on-dup \
    --report reports/batch01_t06_combined_duplicates.json
python3 -m unittest discover -s tests -v
```

Next unauthored tranche: t07; 9,400 records remain in Batch 01.

## 10. Tranches t07–t09 — 300 records, authorised by the latest request

New content is in `scripts/batch01_content/t07/`, `t08/` and `t09/`, using the same
allocation (identity 25, personality 35, general 25, bilingual 15). Earlier tranches
were not edited, and no quota, validator or dedup threshold was relaxed. The only
config change is the tranche list in `config/batch_quotas.json`.

| Dimension (measured) | t07 | t08 | t09 |
|---|---|---|---|
| English / Arabic | 60 / 40 | 60 / 40 | 60 / 40 |
| Difficulty: beginner / intermediate / advanced | 35 / 40 / 25 | 33 / 42 / 25 | 34 / 40 / 26 |
| Arabic: Egyptian / MSA / mixed | 19 / 14 / 7 | 19 / 15 / 6 | 21 / 12 / 7 |
| Multi-turn conversations (min 20) | 24 | 20 | 21 |
| Sensitive records (max 15%) | 7 | 7 | 3 |
| Strict validation | 0 errors / 0 warnings | 0 errors / 0 warnings | 0 errors / 0 warnings |

Tranche t08 needed one difficulty correction and t09 needed a dialect correction
before the quota check passed. Both were fixed by rewriting or re-labelling
individual records, not by changing the quota.

Validation and gate fixes during this step (content only, no thresholds changed):
short bilingual answers were lengthened to the 15-character minimum; one t08 sensitive
identity answer was reworded to name Karzo 1.0; one t09 identity answer was lengthened.

Across all 1,203 reviewed records (pilot + Batch 01 t01–t09 + Batch 02 t01–t02) the
exhaustive duplicate gate reports 0 exact, normalised, near or semantic pairs and
0 clusters (`reports/batch01_t09_combined_duplicates.json`). Unit tests: 53 pass.

Artifacts:

- `data/raw/batch_01/b01_t07.jsonl` … `b01_t09.jsonl`: draft records.
- `data/reviewed/batch_01/b01_t07.jsonl` … `b01_t09.jsonl`: the same content, status `reviewed`.
- `reports/batch01_t0{7,8,9}_validation.json`, `reports/batch01_t0{7,8,9}_statistics.json`,
  `reports/batch01_t0{7,8,9}_draft_validation.json`, `reports/batch01_t09_combined_duplicates.json`.

`reviewed` still means automated gates plus author self-review. External human
approval is pending; no t07–t09 records are `approved` or assigned to final splits.
Limits are the same as earlier tranches: the duplicate gate is a text-similarity
heuristic, no protected-term list was loaded, and the factual claims were not
independently verified.

Reproduce the gates:

```bash
for t in t07 t08 t09; do python3 scripts/build_batch.py --batch b01 --tranche $t --check-only; done
python3 scripts/validate.py --input data/reviewed/batch_01/b01_t09.jsonl --stage batch --strict
python3 scripts/deduplicate.py --input data/reviewed --exhaustive --fail-on-dup \
    --report reports/batch01_t09_combined_duplicates.json
python3 -m unittest discover -s tests -v
```

Next unauthored tranche: t10; 9,100 records remain in Batch 01.
