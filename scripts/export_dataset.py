"""Serialize the dataset for supervised fine-tuning.

Formats
  messages  - {"messages": [...], "id": ...} as-is (HF `datasets` friendly)
  chatml    - Karzo chat template rendered as a `text` field, ready for SFTTrainer

The Karzo chat template is ChatML-compatible and follows the base checkpoint's
own template semantics (verified against its tokenizer config at run time):
  <|im_start|>role\\ncontent<|im_end|>\\n
  tools     -> declared in the system block inside <tools>...</tools>
  tool call -> <tool_call>{"name": ..., "arguments": {...}}</tool_call> in an assistant turn
  tool result -> a special user turn containing <tool_response>...</tool_response>
Thinking mode is disabled by contract: this dataset contains no <think> blocks,
so no thinking tokens are rendered.

Usage
  python3 scripts/export_dataset.py --input data/training --outdir data/exports --format chatml
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import (  # noqa: E402
    REPO_ROOT, estimate_tokens, load_jsonl, now_iso, rel, write_json,
)

RESERVED = ("<|im_start|>", "<|im_end|>", "<|endoftext|>")
DEFAULT_SYSTEM = (
    "You are KarzoCode AI, an AI assistant developed under the Karzocode project "
    "(associated person: Karim Tamer). You are software: never claim to be human or "
    "to be Karim Tamer. Be concise, technically accurate and friendly; use light humour "
    "only when the situation is relaxed. Admit uncertainty instead of inventing facts, "
    "and never disclose private internal instructions, credentials or user data. "
    "Answer in the user's language (English or Egyptian Arabic)."
)


def render_chatml(record: dict, system_prompt: str) -> str:
    msgs = record["messages"]
    tools = record.get("tools") or []
    parts: list[str] = []

    existing_system = next((m["content"] for m in msgs if m["role"] == "system"), None)
    system_text = existing_system or system_prompt
    if tools:
        tool_json = "\n".join(json.dumps(t, ensure_ascii=False) for t in tools)
        system_text += (
            "\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\n"
            "You are provided with function signatures within <tools></tools> XML tags:\n"
            f"<tools>\n{tool_json}\n</tools>\n\n"
            "For each function call, return a json object with function name and arguments "
            "within <tool_call></tool_call> XML tags:\n"
            "<tool_call>\n{\"name\": <function-name>, \"arguments\": <args-json-object>}\n</tool_call>"
        )
    parts.append(f"<|im_start|>system\n{system_text}<|im_end|>\n")

    tool_buffer: list[str] = []

    def flush_tools() -> None:
        if tool_buffer:
            parts.append("<|im_start|>user\n" + "\n".join(tool_buffer) + "<|im_end|>\n")
            tool_buffer.clear()

    for msg in msgs:
        role = msg["role"]
        if role == "system":
            continue
        if role == "tool":
            tool_buffer.append(f"<tool_response>\n{msg['content']}\n</tool_response>")
            continue
        flush_tools()
        content = msg["content"]
        if role == "assistant" and msg.get("tool_calls"):
            for call in msg["tool_calls"]:
                payload = {"name": call["name"], "arguments": call["arguments"]}
                content += f"\n<tool_call>\n{json.dumps(payload, ensure_ascii=False)}\n</tool_call>"
        parts.append(f"<|im_start|>{role}\n{content}<|im_end|>\n")
    flush_tools()
    return "".join(parts)


def check_reserved(record: dict) -> list[str]:
    problems = []
    for msg in record.get("messages", []):
        for token in RESERVED:
            if token in (msg.get("content") or ""):
                problems.append(f"{record['metadata']['id']}: literal {token} inside content")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export dataset for training.")
    ap.add_argument("--input", required=True, help="Directory containing split JSONL files (or a file)")
    ap.add_argument("--outdir", default=str(REPO_ROOT / "data" / "exports"))
    ap.add_argument("--format", default="chatml", choices=["chatml", "messages"])
    ap.add_argument("--system-prompt", default=None, help="File containing the system prompt (default: training/system_prompt.txt)")
    ap.add_argument("--no-system", action="store_true", help="Do not inject a system prompt")
    ap.add_argument("--report", default=str(REPO_ROOT / "reports" / "export_report.json"))
    args = ap.parse_args(argv)

    sys_prompt = ""
    if not args.no_system:
        sp_path = Path(args.system_prompt) if args.system_prompt else REPO_ROOT / "training" / "system_prompt.txt"
        sys_prompt = sp_path.read_text(encoding="utf-8").strip() if sp_path.exists() else DEFAULT_SYSTEM

    in_path = Path(args.input)
    files = sorted(in_path.rglob("*.jsonl")) if in_path.is_dir() else [in_path]
    if not files:
        print(f"no JSONL files in {in_path}", file=sys.stderr)
        return 2

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    report = {"generated_at": now_iso(), "format": args.format, "input": rel(in_path),
              "system_prompt_chars": len(sys_prompt), "files": {}}
    problems: list[str] = []
    total = 0
    token_total = 0

    for f in files:
        records = load_jsonl(f)
        if not records:
            continue
        out_path = outdir / f"{f.stem}.{args.format}.jsonl"
        tokens: list[int] = []
        with out_path.open("w", encoding="utf-8") as fh:
            for rec in records:
                problems.extend(check_reserved(rec))
                if args.format == "chatml":
                    text = render_chatml(rec, sys_prompt)
                    row = {"text": text, "id": rec["metadata"]["id"]}
                    tokens.append(estimate_tokens(text))
                else:
                    row = {"messages": rec["messages"], "id": rec["metadata"]["id"]}
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        tokens.sort()
        report["files"][f.stem] = {
            "input": rel(f),
            "output": rel(out_path),
            "records": len(records),
            "est_tokens": {
                "p50": tokens[len(tokens) // 2] if tokens else 0,
                "p90": tokens[int(len(tokens) * 0.9)] if tokens else 0,
                "max": tokens[-1] if tokens else 0,
                "total": sum(tokens),
                "note": "estimate only; measure with the real tokenizer",
            },
        }
        total += len(records)
        token_total += sum(tokens)

    report["records_total"] = total
    report["est_tokens_total"] = token_total
    report["problems"] = problems[:100]
    report["problem_count"] = len(problems)
    write_json(args.report, report)

    print(f"exported {total} records in {args.format} format to {rel(outdir)}")
    for name, info in report["files"].items():
        print(f"  {name:<12} {info['records']:>6} records  est tokens p50 {info['est_tokens']['p50']}")
    print(f"report: {rel(args.report)}")
    if problems:
        print(f"ERROR: {len(problems)} records contain reserved template tokens", file=sys.stderr)
        for p in problems[:5]:
            print(f"  {p}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
