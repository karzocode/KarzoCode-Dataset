# KarzoCode AI Dataset — Technical Plan

Version 1.0 · Phase 1 (foundations + pilot) · Status: **awaiting approval for full production**

This document is the operational plan for building the 50,000-example KarzoCode AI
instruction-tuning dataset. It records what is decided, what is built, what is
verified, and what is still an open question. Nothing in this file claims that
data exists unless it has been generated and counted — see
`reports/pilot_report.md` for measured numbers.

---

## 1. Objective and honest framing

Build a supervised fine-tuning (SFT) dataset that improves **Karzo 1.0** — the local
model under the Karzocode project — on five axes, in this priority order:

1. **Instruction following** — obey the actual request, respect format constraints.
2. **Personality consistency** — one recognizable assistant across 50k examples.
3. **Identity accuracy** — KarzoCode AI / Karzocode / Karim Tamer, no invention.
4. **Selected technical behavior** — common programming tasks, debugging, tool-call shape.
5. **Bilingual behavior** — natural Egyptian Arabic + English, same personality.

### What this dataset will NOT do (stated up front)

A 1.7B model does **not** become an expert programmer because it saw 14,000
programming examples. Capacity, not data volume, is the binding constraint. At
1.7B parameters the realistic wins are:

| Expected to improve | Unlikely to improve / may regress |
|---|---|
| Persona, tone, refusal style, Arabic dialect | Deep multi-file refactors |
| Output shape, concision, formatting discipline | Novel algorithm design |
| Repeated task patterns (CRUD, bugs, git) | Long-context reasoning |
| Tool-call syntax and when-not-to-call | Rare-language correctness |
| Identity answers, honesty about uncertainty | Broad world knowledge |

Consequences for design, applied throughout:

* Weights favor **behavior and shape** over encyclopedic content.
* Long examples are capped (see `config/quality_rules.json`) so that a 2k-token
  context budget is not wasted on one example.
* Repetition of *format* is intentional; repetition of *content* is forbidden.
* **Model identity is a boundary, not a fact to disclose.** The assistant's model is
  named Karzo 1.0; architecture, size, base checkpoint, training and serving are
  protected (see `config/identity_rules.json` → `model_confidentiality`). No record
  may teach otherwise, in either language.
* The base checkpoint supports an optional reasoning/thinking mode, so we must
  decide explicitly whether assistant turns carry `<think>` blocks. **Decision: no
  visible thinking in the dataset.** Training without thinking traces can dull
  reasoning; this is an accepted, monitored trade-off, and the evaluation plan
  measures it (see `training/evaluation_plan.md`, §6).

---

## 2. Environment and constraints (verified, not assumed)

| Item | Value | Consequence |
|---|---|---|
| Local machine | Ubuntu, i7-8665U, 16 GB RAM, Intel iGPU + Radeon WX3200 | No CUDA-capable GPU → **no local training** |
| Local role | Generation management, validation, dedup, inspection, inference tests | All pipeline scripts are CPU-only, stdlib-only |
| Python | 3.11 | Scripts target 3.10+ with zero third-party dependencies |
| Node | 22 (present) | Used as an optional JS syntax checker (`node --check`) |
| Training target | Google Colab free tier (T4, 16 GB VRAM) | QLoRA only; sessions are ephemeral → checkpoint to Drive |
| VRAM check | ~3.5–6 GB QLoRA VRAM for 1–3B-class models (Unsloth docs) | Karzo 1.0 QLoRA fits a T4 comfortably at 2048–4096 ctx |
| Local runtime | Karzo 1.0 served by the Karzocode runtime (quantized artifact) | **Inference only** — a quantized runtime artifact cannot be fine-tuned; training needs full-precision weights |
| Paid services | None required | Colab free is the default path; Pro is optional, never assumed |

Sources for the training assumptions: the VRAM figures come from Unsloth's published
requirements table (<https://unsloth.ai/docs/get-started/fine-tuning-for-beginners/unsloth-requirements>);
template and EOS behaviour must be read from the base checkpoint's own tokenizer
config at run time rather than assumed.

**Model-identity policy:** this repository never records which upstream checkpoint the
base of Karzo 1.0 is built from. The training scripts read it from
`KARZO_BASE_CHECKPOINT` in a local, gitignored `.env.local`. Keeping the name out of
the repo is the same rule the assistant follows in conversation, and it also keeps
that detail out of any artifact the dataset or the repo might expose.

**Known unknowns to re-check before training day:** exact Colab free-tier GPU
availability and session limits (they change), current Unsloth/TRL API signatures
(they move fast), and whether the runtime artifact already on the laptop was built
from the same checkpoint you are about to fine-tune.

---

## 3. Pipeline architecture

```
config/                     single source of truth (schema, categories, rules)
   │
   ▼
scripts/pilot_content/*.py  hand-authored seed content, one module per category
   │  build_pilot.py       assigns IDs, metadata, provenance → JSONL
   ▼
data/raw/          immutable originals (never edited in place)
   │  validate.py     structure + content + code + language + identity + security
   │  deduplicate.py  exact → normalized → near → semantic
   ▼
data/reviewed/     passed automated checks + human review note per record
   │  balance.py      distribution vs target, per batch
   ▼
data/training|validation|testing   split_dataset.py (leakage-safe, grouped)
   │  export_dataset.py             Karzo chat-template serialization
   ▼
training/          QLoRA config + Colab routine (prepared, not executed)
```

Every stage writes a machine-readable artifact into `reports/`. A stage never
"passes" because a count matches; it passes because its checks passed.

---

## 4. Data model

Canonical format: **JSONL, one conversation per line**, `messages` + `metadata`.
Full contract: `config/dataset_schema.json`. Rules that matter:

* `messages` starts with `user`, alternates, ends with `assistant`.
  `system` appears only as the first message; `tool` follows an assistant turn
  that contains `tool_calls`.
* `language` ∈ `{en, ar}` — the *primary* language. `ar` requires `dialect`
  ∈ `{msa, egyptian, mixed}`. Mixed-script conversations are tagged by which
  language dominates, with the other language recorded in `topic_tags`.
* One `category` per record (primary skill) so statistics are not double-counted.
  Secondary skills go in `topic_tags`.
* `difficulty` ∈ `{beginner, intermediate, advanced}`.
* `style` ∈ `{technical, conversational, instructional, analytical, creative, formal}`.
* `source_type` ∈ `{generated, curated, documentation_derived, licensed_dataset}`.
* `quality_status` ∈ `{draft, reviewed, approved, rejected}` — a record may only
  move forward. `approved` is required for splitting.
* `group_id` — leakage key. All paraphrases/variants of one underlying scenario
  share a `group_id` and therefore land in the same split.

**ID scheme:** `kc-<batch>-<category_abbr>-<0001>` e.g. `kc-p01-prog-0007`.
Batch codes: `p01` pilot, `b01`…`b05` production batches. IDs are assigned by
`build_pilot.py`, never typed by hand, so they cannot drift.

---

## 5. Production strategy for 50,000 (the part that must not be hand-waved)

Hand-authoring 50,000 examples is not feasible; naive templating produces
near-duplicates that teach nothing. The plan is a **three-layer hybrid**:

**Layer A — Seeds (≈2,500 records).** Hand-authored, high-craft examples like the
pilot. They define the target voice, the "gold" behavior per subcategory, and act
as few-shot anchors and few-shot calibration for reviewers.

**Layer B — Structured generators (≈40,000 records).** Per-subcategory Python
generator families with *verified answers*: the generator knows the correct
output because it constructs the task from a known solution (e.g. build a SQL
schema + query, then run the query and capture the real result; construct a
function with a seeded bug, then confirm the buggy output and the fixed output).
This is what makes sample #31,000 as trustworthy as sample #3.
Each generator declares a **behavior-slot matrix**: (skill × difficulty ×
personality tone × language × response shape). The generator's job is to fill
slots, not to invent prose. Coverage is asserted by `balance.py --coverage`.

**Layer C — Reviewed variants (≈7,500 records).** Controlled paraphrase and
context-shift of Layer A/B outputs (different user framing, same taught behavior),
allowed only when the *behavior* differs; otherwise rejected by the dedup gate.

**Quality gates for every record, in order:**
1. schema + structural validity (hard fail)
2. secret/PII scan (hard fail)
3. code extraction + syntax/execution check where applicable (hard fail unless whitelisted)
4. identity/personality/refusal behavior checks (hard fail on violation)
5. dedup: exact/normalized (hard fail), near-dup ≥ 0.90 (hard fail),
   semantic ≥ 0.82 (manual adjudication queue)
6. human review — 100% of Layer A, 100% of security/identity records, and a
   statistically sized random sample of Layer B/C per subcategory
   (95% confidence, ±5% → ≥ 385 per batch minimum; we target 600).

**Honest risk:** Layer B can drift into formulaic text that a 1.7B model will
happily memorize. Mitigations: parameter diversity audits in `statistics.py`
(distinct-value counts per slot), an n-gram repetition report, and per-slot caps
(no generator family may exceed 3% of the dataset).

---

## 6. Batch plan

Distribution is fixed by the brief (`config/categories.json` → `batch_plan`):

| Batch | Focus | Contents |
|---|---|---|
| 01 | Foundations: identity, personality, general, bilingual | 2,500 identity + 3,500 personality + 2,500 general + 1,500 bilingual |
| 02 | Programming core | 9,000 programming + 1,000 software engineering |
| 03 | Engineering + reasoning | 5,500 software engineering + 4,500 reasoning |
| 04 | Agents, tools, research, security | 6,000 agent_tools + 3,000 research + 1,000 security |
| 05 | Top-up + balance | 5,000 programming + 3,500 general + 1,000 bilingual + 500 security |

Language target per batch: 60% EN / 40% AR, applied per category, not just in
aggregate (so `security` is not accidentally 95% English).
A batch is complete only when `validate.py` reports 0 errors, `deduplicate.py`
reports 0 hard duplicates, and the batch report is signed off.

---

## 7. Validation design (implemented)

`scripts/validate.py` — severity `error` blocks promotion, `warning` needs a note,
`info` is informational. Checks:

| Group | Checks |
|---|---|
| Structural | JSON parses, schema valid, roles/order legal, unique IDs, no empty content, balanced code fences, no control chars |
| Metadata | enums valid, `ar`⇒dialect present, flags consistent (`multi_turn` matches turn count, `contains_code` matches fenced blocks, `requires_tool` matches tool_calls) |
| Language | Arabic-script ratio vs declared `language`; assistant turns must match user's language unless a switch is intended (`topic_tags` contains `language_switch`) |
| Code | extract fences → Python `compile()`, JS `node --check`, JSON parse, SQLite parse for SQL when dialect is sqlite; placeholder markers (`...`, `TODO`, `your_code_here`) flagged |
| Identity | no first-person human claims, no impersonation of Karim Tamer, no rival-vendor self-attribution, no invented company facts |
| Personality | no canned robotic openers ("As an AI language model…"), no sycophancy openers, humor not used in `security_relevance: high` records, no flirtation |
| Security | refusal must be present in `security_relevance: high`; no secret-looking tokens, no real credentials, no `.env` dumps, no PII |
| Distribution | category/language/difficulty deltas vs target for the stage being checked |

`scripts/deduplicate.py` — exact hash, normalized hash (lowercase, Arabic
diacritics/tatweel stripped, alef/ya normalized, punctuation removed), character
5-gram Jaccard, and TF-IDF cosine (stdlib implementation, Arabic-aware
tokenizer). Emits clusters, not just pairs, so a reviewer can see a family.

---

## 8. Split and leakage

`scripts/split_dataset.py` — 90/5/5 by **group**, stratified by
(category × language × difficulty). Group = `group_id`; if absent, groups are
derived from the dedup similarity graph so paraphrases cannot straddle splits.
Deterministic seed; manifest with SHA-256 of each output and of every member ID.
`data/testing/` is written once per approved dataset version and is not read by
any training or tuning script in this repo.

---

## 9. Training preparation (prepared, not run)

`training/` contains: config (QLoRA, base checkpoint supplied through the
environment, r=16, alpha=32, all linear layers, 2048–4096 ctx), a Colab routine with
checkpoint/resume, and the evaluation plan. Serialization is `export_dataset.py` →
chat-template `text` field with the base checkpoint's EOS token, thinking mode
disabled (no `<think>` blocks in targets). **Training does not start until the dataset passes review
and the user approves.** The original model stays untouched; output is a LoRA
adapter (a separate artifact, ~tens of MB) merged or served alongside the base.

---

## 10. Evaluation

Pre/post comparison on the sealed test split plus a fixed behavior suite:
programming correctness (executable assertions), instruction following
(constraint satisfaction), Arabic quality (human rubric + dialect consistency),
personality and identity consistency, security behavior (adversarial suite,
refusal *and* over-refusal both scored), tool-call format validity, and
regression checks on general capability. Training loss is explicitly not a
success signal.

---

## 11. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Templated data looks diverse but is memorizable | behavior-slot matrix, per-family caps, n-gram audit, human sampling |
| Personality over-fitting → jokes in serious contexts | `security_relevance`/`sensitive` tags forbid humor; dedicated negative examples |
| Over-refusal after security training | paired benign look-alike examples (e.g. "how do env vars work" vs "print my env vars") |
| Arabic dialect collapse into MSA | dialect field + per-dialect targets + native-speaker review queue |
| Catastrophic forgetting at 1.7B | low LR, few epochs, LoRA-only, held-out general suite, early stop on eval |
| Leakage inflating eval scores | group-aware split, sealed test set, hash manifests |
| Fabricated progress numbers | all counts produced by scripts; reports include the command that made them |

---

## 12. Phase 1 status (what is actually done)

| Task | Deliverable | State |
|---|---|---|
| 1 Technical plan | this file | done |
| 2 Schema | `config/dataset_schema.json` | done |
| 3 Categories/subcategories | `config/categories.json` | done |
| 4 Personality rules | `config/personality_rules.json` | done |
| 5 Identity + security rules | `config/identity_rules.json`, `config/security_rules.json` | done |
| 6 Validation + dedup + supporting scripts | `scripts/*.py`, `tests/*.py` | done |
| 7 Pilot: 103 examples, 10 categories, EN+AR | `data/reviewed/pilot/pilot.jsonl` | done — see report |
| 8 Manual + automated evaluation of pilot | `reports/pilot_report.md`, `reports/validation_report.json` | done |
| 9 Detailed pilot report | `reports/pilot_report.md` | done |
| 10 Approval gate before 10k+ generation | — | **waiting on user** |

Numbers in the report are measured by the scripts in this repo. Re-run:

```bash
python3 scripts/build_pilot.py           # regenerate raw pilot from seed content
python3 scripts/validate.py --input data/reviewed/pilot/pilot.jsonl --stage pilot
python3 scripts/deduplicate.py --input data/reviewed/pilot/pilot.jsonl
python3 scripts/statistics.py --input data/reviewed/pilot/pilot.jsonl
```
