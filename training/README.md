# Training preparation — KarzoCode AI (Karzo 1.0)

Status: **prepared, not executed.** No training has been run and no fine-tuned
artifact exists. This directory documents what will happen after the dataset is
approved, and what was verified rather than assumed.

---

## 0. Model-identity policy (read this first)

The model is **Karzo 1.0**, built under the Karzocode project.

That is the *only* model identity that appears in this repository, in the dataset,
or in anything the assistant says. The base checkpoint this project starts from is
recorded **outside the repo**, in `.env.local` (gitignored):

```bash
# .env.local  (never committed)
KARZO_BASE_CHECKPOINT=<checkpoint id you use for training>
```

Why it works this way:

- The dataset teaches the assistant to name Karzo 1.0 and to refuse implementation
  detail (`config/identity_rules.json` → `model_confidentiality`). A repository that
  spelled the base checkpoint out in plain text would be the leak the policy exists
  to prevent — one `grep` away, shipped with every clone.
- `scripts/validate.py` enforces the rule: if the user asks about the model, the
  answer must name Karzo 1.0 and must not state parameter counts; any occurrence of a
  protected term is an error. The term list itself is local
  (`config/protected_terms.local.json`, gitignored), for the same reason.

Training still has to know which weights to load. That is a runtime secret, not
documentation — hence the environment variable.

## 1. What this plan relies on

| Assumption | Status |
|---|---|
| The template is ChatML-shaped: `<\|im_start\|>{role}\n{content}<\|im_end\|>` | verify against the loaded tokenizer's `chat_template` at run time |
| Tool calling: schemas in a `<tools>` block, calls as `<tool_call>{"name":…,"arguments":{…}}</tool_call>`, results as user turns containing `<tool_response>` | verify with `apply_chat_template` on one tool record |
| The base checkpoint's EOS token must be set explicitly when fine-tuning | check `tokenizer.eos_token`; it is usually `<\|im_end\|>` for this template |
| QLoRA at 1–3B-class size needs roughly 3.5–6 GB VRAM | Unsloth's published table: <https://unsloth.ai/docs/get-started/fine-tuning-for-beginners/unsloth-requirements> |
| Colab free tier (T4, ~16 GB) is enough for this fine-tune | verify at run time; allocation changes |

**Re-check before training day:** library APIs (Unsloth/TRL/PEFT) change between
releases, Colab limits move, and the quantized artifact already loaded in the local
runtime is **not** the thing you train. Training needs full-precision weights; the
runtime artifact is inference only. Always confirm both were built from the same
checkpoint.

## 2. Hardware reality

- **Laptop** (i7-8665U, 16 GB RAM, Intel iGPU + Radeon WX3200): no CUDA. Use it for
  validation, dedup, inspection, and for running the *baseline* model locally to
  capture scores. Do not attempt training here.
- **Colab free tier** (T4, ~16 GB VRAM, session limits, disconnects): the training
  target. A 1–3B-class model QLoRA fits comfortably at 2048–4096 tokens with batch
  size 1–2 and gradient accumulation.
- Consequences: checkpoint to Drive every N steps, keep runs resumable, and never
  store the only copy of anything in the Colab VM.

## 3. Serialization

`scripts/export_dataset.py --format chatml` produces one JSON object per line:

```json
{"text": "<|im_start|>system\n…<|im_end|>\n<|im_start|>user\n…<|im_end|>\n<|im_start|>assistant\n…<|im_end|>\n", "id": "kc-b01-…"}
```

- The system prompt lives in `training/system_prompt.txt` and is injected at export
  time, so the dataset stays prompt-independent.
- Tool records render the tool template exactly (verified in
  `reports/pilot_export_dryrun/`).
- Records containing a literal reserved token (`<|im_start|>` etc.) are rejected by
  the exporter, because they would corrupt the template.
- **No `<think>` blocks are emitted.** See §6.

## 4. Tokenization checks (run in Colab, not here)

Local Python has no `transformers`, so this is a documented Colab step:

```python
import os
from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained(os.environ["KARZO_BASE_CHECKPOINT"])
lengths = [len(tok(row["text"])["input_ids"]) for row in dataset]
```

Record p50/p90/p99/max, then set `max_seq_length` so that **<1% of examples are
truncated**. Current estimate from the pilot (chars/4 for Latin, chars/2.5 for
Arabic) is p50 ≈ 330, p90 ≈ 570, max ≈ 750 tokens per conversation — those are
estimates from `reports/category_statistics.json`; replace them with measured values
before choosing 2048 vs 4096.

## 5. Training configuration

See `training_config.yaml`. Starting points and why:

| Choice | Value | Reason |
|---|---|---|
| Method | QLoRA (4-bit NF4) + LoRA | only option on 16 GB; base weights untouched |
| LoRA rank / alpha | 16 / 32 | enough capacity for style + task shape at this size |
| Target modules | q,k,v,o + gate,up,down | all linear layers; attention-only leaves accuracy behind |
| LR | 1e-4 (cosine) | standard for adapters; 2e-4 is aggressive for a 4.5k-step run |
| Epochs | 1–2 | SFT imprints voice fast; more risks memorisation |
| Max seq len | 2048 (start), 4096 only if measured p99 demands it | VRAM and attention cost |
| Effective batch | 16 (1 × grad-accum 16) | fits a T4 with gradient checkpointing |
| Eval | every 250 steps on the validation split | early stopping on eval loss + behaviour suite |

The adapter (tens of MB) is the artifact. The base weights are never modified;
serving means base + adapter (a merged runtime artifact for local inference comes
later, and must be checked against the same tokenizer).

## 6. The thinking-mode trade-off (open question, tracked)

The base checkpoint supports an optional reasoning mode. This dataset trains
**without** reasoning traces, because they double sequence length, teach visible
chain-of-thought, and the product answers concisely.

Known risk: fine-tuning a model that can reason on non-reasoning data can degrade
reasoning. Mitigation plan:

1. Measure reasoning on the sealed test set **before and after** (`evaluation_plan.md`).
2. If reasoning regresses beyond tolerance, regenerate the reasoning category
   (4,500 records) with short `<think>` traces and train a second adapter with
   thinking disabled at inference.

Do not describe this as solved.

## 7. Run order

1. Dataset passes review → split → export.
2. Baseline: run the untrained base model on the `evaluation_plan.md` suites, save scores.
3. Train the adapter on `data/exports/train.chatml.jsonl`.
4. Evaluate on the **sealed** test split + behaviour suites.
5. Only if the pre/post report shows improvement without regressions: merge, build a
   runtime artifact for the Karzocode runtime, smoke test.
6. Keep the original weights and the baseline scores forever; they are the comparison.

## 8. Costs and honesty

- Colab free is sufficient at this model size. Nothing here requires a paid service.
- A fine-tune that "completed with low loss" proves nothing. The acceptance signal is
  the evaluation report in `evaluation_plan.md`.
- 50,000 examples will not turn a 1–3B-class model into a strong programmer. See
  `docs/TECHNICAL_PLAN.md` §1 for what this training can and cannot achieve.
