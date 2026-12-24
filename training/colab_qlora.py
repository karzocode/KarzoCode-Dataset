"""QLoRA fine-tuning routine for KarzoCode AI (Google Colab, free tier).

STATUS: NOT EXECUTED. This file is a reviewed starting point, not a tested
training run. Unsloth/TRL argument names change between releases — check the
current docs before running, and treat any error here as expected first-run work.

Before running:
  1. The dataset must have passed review (quality_report.json verdict=pass).
  2. Run scripts/export_dataset.py to produce data/exports/*.chatml.jsonl.
  3. Capture the baseline evaluation FIRST (training/evaluation_plan.md).

Colab cells map roughly to the sections below: install, load, tokenize check,
train, evaluate, save.
"""

# %% [1] install (Colab)
# !pip install -q unsloth
# !pip install -q --no-deps trl peft accelerate bitsandbytes datasets

import json
import os
from pathlib import Path

# %% [2] configuration
# The base checkpoint is read from the environment, never written here: the model
# the product exposes is Karzo 1.0, and its build details are protected.
BASE_MODEL = os.environ.get("KARZO_BASE_CHECKPOINT", "")
MAX_SEQ_LEN = 2048
TRAIN_FILE = "data/exports/train.chatml.jsonl"
VAL_FILE = "data/exports/validation.chatml.jsonl"
OUTPUT_DIR = "/content/drive/MyDrive/karzocode/runs/sft-v1"
SEED = 20260101


def load_records(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


# %% [3] load model + tokenizer (4-bit QLoRA)
def load_model():
    from unsloth import FastLanguageModel

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=BASE_MODEL,
        max_seq_length=MAX_SEQ_LEN,
        load_in_4bit=True,
        dtype=None,          # let the runtime pick fp16 on T4 / bf16 on Ampere+
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        lora_alpha=32,
        lora_dropout=0.0,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=SEED,
    )
    # The base checkpoint's own tokenizer must supply the template and the EOS token.
    assert tokenizer.chat_template, "base checkpoint has no chat template — stop and inspect it"
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    return model, tokenizer


# %% [4] tokenization sanity checks — run BEFORE training
def token_length_report(records: list[dict], tokenizer, max_seq_len: int) -> dict:
    """Measure real token lengths and the truncation rate.

    Replace the char-based estimates in reports/category_statistics.json with
    these measured numbers, then decide 2048 vs 4096.
    """
    lengths = sorted(len(tokenizer(row["text"])["input_ids"]) for row in records)
    n = len(lengths)
    truncated = sum(1 for length in lengths if length > max_seq_len)
    report = {
        "records": n,
        "p50": lengths[n // 2],
        "p90": lengths[int(n * 0.9)],
        "p99": lengths[int(n * 0.99)],
        "max": lengths[-1],
        "truncated": truncated,
        "truncated_pct": round(100 * truncated / n, 2),
    }
    if report["truncated_pct"] > 1.0:
        print(f"WARNING: {report['truncated_pct']}% of examples exceed {max_seq_len} tokens")
    return report


def check_chat_template(tokenizer) -> None:
    """A rendered sample must round-trip through the chat-template markers."""
    sample = [
        {"role": "system", "content": "You are KarzoCode AI, running on Karzo 1.0."},
        {"role": "user", "content": "مرحبا"},
        {"role": "assistant", "content": "أهلاً، إزيك؟"},
    ]
    rendered = tokenizer.apply_chat_template(
        sample, tokenize=False, add_generation_prompt=False, enable_thinking=False
    )
    assert "<|im_start|>" in rendered and "<|im_end|>" in rendered, rendered
    assert "<think>" not in rendered, "thinking blocks must stay disabled"
    print(rendered)


# %% [5] train
def train():
    from datasets import load_dataset
    from trl import SFTConfig, SFTTrainer

    if not BASE_MODEL:
        raise SystemExit(
            "KARZO_BASE_CHECKPOINT is not set. Export it from your local .env.local "
            "before training; the checkpoint id must not live in this repository."
        )
    model, tokenizer = load_model()
    train_ds = load_dataset("json", data_files=TRAIN_FILE, split="train")
    val_ds = load_dataset("json", data_files=VAL_FILE, split="train")

    check_chat_template(tokenizer)
    print(token_length_report(load_records(TRAIN_FILE), tokenizer, MAX_SEQ_LEN))

    args = SFTConfig(
        output_dir=OUTPUT_DIR,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=16,
        num_train_epochs=1,
        learning_rate=1e-4,
        lr_scheduler_type="cosine",
        warmup_ratio=0.03,
        optim="adamw_8bit",
        max_grad_norm=1.0,
        fp16=True,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=250,
        save_strategy="steps",
        save_steps=250,
        save_total_limit=3,
        seed=SEED,
        max_seq_length=MAX_SEQ_LEN,
        dataset_text_field="text",
        packing=False,             # keep conversations intact
        report_to="none",
    )
    trainer = SFTTrainer(model=model, tokenizer=tokenizer,
                         train_dataset=train_ds, eval_dataset=val_ds, args=args)
    trainer.train(resume_from_checkpoint=True)   # safe no-op on a first run
    trainer.save_model(OUTPUT_DIR + "/adapter")
    tokenizer.save_pretrained(OUTPUT_DIR + "/adapter")
    print(f"adapter saved to {OUTPUT_DIR}/adapter")


# %% [6] after training
def post_training_checklist() -> None:
    print("""
1. Evaluate on the SEALED test split + behaviour suites (training/evaluation_plan.md).
2. Compare every suite against the stored baseline; publish deltas and failures.
3. Reject the adapter if any fail_condition in training_config.yaml is hit.
4. Only then: merge -> build the Karzocode runtime artifact -> smoke test.
5. The original model and baseline scores stay untouched as the comparison point.
""")


if __name__ == "__main__":
    print(__doc__)
    print("This script is intended to run on Colab. Uncomment §5 to train.")
    post_training_checklist()
