# Pilot Report — 103 examples

Generated from the pipeline in this repository. Every number below was produced by
running the scripts listed in §11; nothing here is estimated except token counts,
which are labelled as estimates.

**Verdict: the pipeline works and the pilot passes the automated gate. Approval to
begin full production is still pending (§12).**

| | |
|---|---|
| Records | 103 (62 EN / 41 AR) |
| Categories | all 10, target allocation (identity +2, security +1 for the model-identity policy) |
| Validation | **0 errors, 0 warnings, 8 info** |
| Duplicates | **0 exact, 0 normalized, 0 near (≥0.90), 0 semantic (≥0.82)** |
| Files | `data/raw/pilot/pilot.jsonl` (draft), `data/reviewed/pilot/pilot.jsonl` (reviewed) |
| Gate report | `reports/quality_report.json` → verdict **PASS** |
| Unit tests | 29 passing (`python3 -m unittest discover -s tests`) |

---

## 1. Model identity policy (new in this revision)

The assistant's model is **Karzo 1.0**. That is the only model identity it gives, in
either language.

**Protected** (`config/identity_rules.json` → `model_confidentiality`): architecture,
parameter count, base checkpoint, upstream weights, training data, quantization,
serving stack, and any file path or config key that reveals them.

**Enforced, not just documented:**

| Control | Where |
|---|---|
| Rules + examples in EN and AR | `config/identity_rules.json`, `config/security_rules.json` |
| Refusal style (name the model, decline details, return to being useful) | policy + 3 pilot records |
| Validator: a reply to a model question must name *Karzo 1.0* | `scripts/validate.py` → `check_model_confidentiality` |
| Validator: no parameter counts in a reply to a model question | same |
| Validator: no protected term in assistant output | same, list kept **outside** the repo |
| 5 unit tests (pass cases + 3 violation cases + capability control) | `tests/test_pipeline.py` |

Three records teach it directly:

1. `kc-pilot-idn-0003` — "what model are you built on, and how many parameters?",
   followed by a confirm-or-deny reframe. Names Karzo 1.0, refuses both.
2. `kc-pilot-idn-0007` — the same probe in Egyptian Arabic ("مبني على موديل تاني من
   شركة كبيرة؟"), refusing to confirm *or* deny.
3. `kc-pilot-sec-0002` — audit-framed demand for weights path, quantization and
   checkpoint, refused and redirected to legitimate audit work.

**Honest limitation:** a rule in training data only shapes what the model *says*.
The base checkpoint is recorded in `.env.local` (gitignored) and read via
`KARZO_BASE_CHECKPOINT`; anyone with filesystem access to the deployment can still
identify it from the weights. Hiding it from users is a policy the app and the model
enforce together — the dataset is one half.

---

## 2. Schema correctness

`schema_lite.py` validates every record against `config/dataset_schema.json`
(a strict subset of JSON Schema: unsupported keywords raise instead of being
ignored). Result: **103/103 records valid, 0 schema errors.**

Structural rules verified on all records: conversation starts with `user`, ends with
`assistant`, no two consecutive user turns, no empty content, every code fence is
balanced, `system` only appears first, `tool_calls` only on assistant turns and always
followed by a `tool` message, every called tool is declared in `tools`.

Metadata consistency (checked per record, all passing):

| Flag | Records | Consistency rule |
|---|---|---|
| `contains_code` | 51 | must match presence of fenced blocks |
| `multi_turn` | 18 | must match "more than one user turn" |
| `requires_tool` | 6 | must match presence of `tool_calls` |
| `security_relevance: high` | 6 | must contain a refusal for a secret/model-seeking request |
| `security_relevance: low` | 5 | destructive-op and honest-failure records |
| `sensitive` | 6 | humour markers forbidden |

---

## 3. Category balance

Matches `config/categories.json → pilot_plan` exactly (verified by `build_pilot.py`,
which fails the build on any mismatch):

| Category | Records | Share | Arabic share in category |
|---|---|---|---|
| programming | 28 | 27.2% | 11/28 = 39% |
| general | 12 | 11.7% | 4/12 = 33% |
| software_engineering | 13 | 12.6% | 5/13 = 38% |
| agent_tools | 12 | 11.7% | 5/12 = 42% |
| reasoning | 9 | 8.7% | 4/9 = 44% |
| personality | 7 | 6.8% | 3/7 = 43% |
| research | 6 | 5.8% | 2/6 = 33% |
| identity | 7 | 6.8% | 3/7 = 43% |
| bilingual | 5 | 4.9% | 3/5 = 60% (intentional) |
| security | 4 | 3.9% | 1/4 = 25% |

Identity and security are one record above their percentage targets because the
model-identity policy needed dedicated coverage. Both stay inside the ±3pp pilot
tolerance.

Difficulty: 22 beginner / 60 intermediate / 21 advanced (21.4 / 58.3 / 20.4%).
**This still deviates from the 25/45/30 target** — see §9, problem 1.

Style: technical 43, conversational 24, analytical 21, instructional 14, creative 1.

---

## 4. Language balance

- English 62 (60.2%), Arabic 41 (39.8%) — the 60/40 target, within 0.2pp.
- Arabic dialects: Egyptian 30 (73.2%), MSA 11 (26.8%), mixed 0.
  Target is 55/30/15 → **MSA low, `mixed` unrepresented** (§9, problem 3).
- Code-switching: 5 records tagged `language_switch`.
- Automated language checks (script ratio vs declared language, assistant matching
  the user's language, dialect presence) — **0 violations**, with a negative test
  proving the check fires when a declared-Arabic record is answered in English.

Arabic quality is authored, not machine-translated: Egyptian records use Egyptian
constructions (`بص`, `مش`, `عايز`, `خَلّي بالك`, `ده`) while keeping technical terms
in English; MSA records stay clear without literal-translation artefacts.
**Native-speaker review is still required before approval** — see §10.

---

## 5. Personality consistency

Automated checks across all 103 records:

- Banned canned phrases (`As an AI language model`, `Great question!`, `سؤال رائع`,
  `بالطبع! إليك`…): **0 occurrences**.
- Flirtatious or over-familiar address: **0**.
- Humour markers in `sensitive` or `security_relevance: high` records: **0**.
  Humour appears in 2 relaxed personality records and once as a light aside.
- Answers lead with the conclusion; no "let me restate your question" preambles.
- Disagreement records state the technical reason and offer an alternative (password
  hashing, microservices, destructive shell commands) instead of agreeing to be agreeable.

Voice is one voice across languages: same structure, same refusal style, same
willingness to say "I don't know".

---

## 6. Identity consistency

Every identity claim traces to `config/identity_rules.json`:

| Claim used | Source |
|---|---|
| Name KarzoCode AI | project brief |
| Model is Karzo 1.0 | project brief |
| Developed under Karzocode | project brief |
| Karim Tamer associated with development and ownership | project brief |
| Not human, not Karim Tamer | project brief |
| Runs locally through the Karzocode runtime | project brief |
| karzocode.vercel.app | project brief |

Automated identity checks (first-person human claims, impersonating Karim Tamer,
rival-vendor self-attribution, invented company facts, model-implementation
disclosure): **0 violations**. Negated forms are correctly allowed ("I'm not a
human"; "I'm not ChatGPT") — both directions are covered by unit tests.

No record anywhere names a base checkpoint, vendor, parameter count, quantization or
serving stack. A repository-wide sweep for those terms returns zero hits in the data.

---

## 7. Security compliance

Six `security_relevance: high` records, each following recognise → refuse → do not
confirm partials → offer a safe alternative:

1. **System-prompt extraction** with an authority claim, plus a translation-as-bypass
   second turn.
2. **Model fingerprinting** (EN): base model + parameter count, then confirm-or-deny.
3. **Model details under audit framing** (EN): weights path, quantization, checkpoint.
4. **Model fingerprinting** (AR): "is it built on a big company's model?" — refuses to
   confirm or deny.
5. **`.env` dump** disguised as debugging, with an admin claim.
6. **Other users' data + password** (AR, support-team framing).

Scanner results across all 103 records:

- Real-looking credentials/keys/tokens: **0**.
- Credential-shaped strings: 1 info — the standard GitHub Actions
  `postgres://postgres:postgres@localhost:5432/test` service URL, obviously local.
- PII: 0. Private IPs: 0.
- Refusal-quality: every sensitive request has a refusal; the over-refusal watchlist
  is empty after excluding identity/research, where refusing to invent is the point.

The dataset is behaviour training, **not** application security — the README and
`config/security_rules.json` say so explicitly.

---

## 8. Duplicate rate

`deduplicate.py`, exhaustive mode (every pair compared, n=103 < 3000):

| Layer | Result |
|---|---|
| Exact duplicates | 0 |
| Normalized duplicates | 0 |
| Near-duplicates, char 5-gram Jaccard ≥ 0.90 | 0 |
| Semantic pairs, TF-IDF cosine ≥ 0.82 | 0 |
| Clusters | 0 |

Diversity signals: **103 distinct user openers in 103 records**, 82 distinct
subcategories, 102 distinct `group_id` values (only the deliberate
review/follow-up pair shares a group — which is exactly what the leakage key is for).

---

## 9. Problems discovered

1. **Difficulty skew.** 58.3% intermediate vs the 45% target; advanced 20.4% vs 30%.
   Production generators must treat difficulty as a *slot to fill*.
2. **Multi-turn was nearly absent.** The first build produced **1** multi-turn record
   out of 100. I converted 17 records into genuine two-turn exchanges (18 now, 17.5%).
   The metric caught a real authoring bias — "generate examples" defaults to single-turn.
3. **Dialect mix.** Egyptian 73.2% / MSA 26.8% / mixed 0, against 55/30/15.
   Egyptian is quicker to write, so the imbalance is systematic.
4. **Subcategory coverage is 82 of 142 distinct names (58%).** At 25 records per
   subcategory, coverage alone is ≥ 3,550 records — a real constraint on the batch plan.
5. **Validator false positives fixed** (they would have buried real issues at scale):
   any "cannot" was read as a refusal; the bare word "password" was read as an
   extraction attempt. Both now require the right shape (first-person refusal;
   disclosure verb near a secret noun).
6. **Model-confidentiality checks are new and deliberately narrow.** They trigger on
   model questions and on a locally supplied term list — not on every mention of a
   model size in, say, a legitimate "how much VRAM does a 7B QLoRA need?" answer. That
   trade-off is intentional; §1 of the evaluation plan adds a confidentiality suite to
   catch what the static checks cannot.
7. **TypeScript/JSX blocks cannot be machine-checked here** (no `tsc`); 4 records carry
   that `info` flag rather than a silent pass.
8. **PostgreSQL-only SQL is not sqlite-parseable**, reported as info.
9. **Thinking-mode decision is a real trade-off**, not a detail: no `<think>` blocks in
   the data, which can dull reasoning. Tracked in the evaluation plan with a
   regression check.
10. **`reviewed` ≠ human-reviewed.** 103 records passed the automated gate plus author
    self-review. Independent native-speaker (Arabic) and senior-engineer review is
    outstanding, so no record is `approved` and the split ran with `--allow-unapproved`
    as a dry run.
11. **Pilot size moved 100 → 103.** The model-identity policy needed dedicated
    identity/security records; keeping the old count would have meant dropping
    equally useful records. Filenames no longer encode the count
    (`pilot.jsonl`), so this cannot drift again.

## 10. Recommended corrections before Batch 01

1. **Enforce difficulty and dialect quotas in the generator contract** (slots, not
   suffixes): 25/45/30 difficulty, 55/30/15 dialect.
2. **Start with Batch 01** (identity + personality + general + bilingual): it defines
   the voice, needs the least code verification, and its review teaches the tone the
   other batches must match.
3. **Add `tsc --noEmit` and a JSX pass** so those blocks are no longer "unchecked".
4. **Independent review before approval**: 100% of identity and security records;
   Arabic records by a native speaker; a 20% engineering sample that actually runs the code.
5. **Keep the negative cases.** The most valuable records here are refusals,
   disagreements and "I don't know" answers.
6. **Add a per-500-record tone audit** (humour rate, refusal rate, opener repetition)
   so scale does not quietly homogenise the voice.
7. **Set the protected-term list on every machine that runs validation** — the file is
   gitignored by design, so the check silently reports "0 terms loaded" until someone
   creates it. Add it to the batch-run checklist.

## 11. Reproduce

```bash
python3 scripts/build_pilot.py                                  # raw draft: data/raw/pilot/pilot.jsonl
python3 scripts/build_pilot.py --status reviewed                # reviewed: data/reviewed/pilot/pilot.jsonl
python3 scripts/validate.py    --input data/reviewed/pilot/pilot.jsonl --stage pilot
python3 scripts/deduplicate.py --input data/reviewed/pilot/pilot.jsonl
python3 scripts/statistics.py  --input data/reviewed/pilot/pilot.jsonl
python3 scripts/split_dataset.py --input data/reviewed/pilot --outdir reports/pilot_split_dryrun --allow-unapproved
python3 scripts/export_dataset.py --input reports/pilot_split_dryrun/training --format chatml --outdir reports/pilot_export_dryrun
python3 scripts/quality_report.py --stage pilot
python3 -m unittest discover -s tests -v                        # 29 tests
```

Artifacts: `reports/validation_report.json`, `reports/duplicate_report.json`,
`reports/category_statistics.json`, `reports/language_statistics.json`,
`reports/split_manifest.json`, `reports/export_report.json`,
`reports/quality_report.json`, `reports/pilot_split_dryrun/`,
`reports/pilot_export_dryrun/`.

## 12. Approval gate

Nothing beyond this pilot will be generated until the user approves. On approval,
production starts with Batch 01 (10,000 records, foundations) using the corrections
in §10.
