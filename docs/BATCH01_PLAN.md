# Batch 01 — production plan (10,000 records)

**Status: tranche t01 complete (100 / 10,000).** Everything below is measured, not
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
| Done (t01) | 100 |
| Remaining in batch 01 | 9,900 |
| Remaining in the dataset (50,000 target) | 49,797 |

At the rate a tranche can be authored *with review* — one tranche per working session,
each hand-written and then read by a human — batch 01 is 99 more tranches. That is the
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

I am not going to write 9,900 records tonight and call it a batch.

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
