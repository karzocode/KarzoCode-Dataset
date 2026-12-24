"""Turn hand-authored content dicts into schema-compliant dataset records.

Shared by build_pilot.py and build_batch.py so IDs, flags and metadata cannot
drift between the pilot and production batches.
"""
from __future__ import annotations

import re

VERSION = "1.0"


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s[:38] or "group"


def build_messages(item: dict) -> list[dict]:
    if "messages" in item:
        return item["messages"]
    return [{"role": role, "content": content.strip()} for role, content in item["turns"]]


def build_record(cat: str, abbr: str, seq: int, item: dict, batch: str = "pilot",
                 source: str = "hand_authored", generator: str = "scripts/pilot_content") -> dict:
    messages = build_messages(item)
    joined = "\n".join(m["content"] for m in messages)
    lang = item["lang"]

    meta = {
        "id": item.get("id") or f"kc-{batch}-{abbr}-{seq:04d}",
        "category": cat,
        "subcategory": item["sub"],
        "language": lang,
        "difficulty": item["diff"],
        "style": item["style"],
        "source_type": "generated",
        "quality_status": item.get("status", "draft"),
        "version": VERSION,
        "batch": batch,
        "group_id": f"g-{slug(item.get('group') or item['sub'])}",
        "requires_tool": any(m.get("tool_calls") for m in messages),
        "contains_code": "```" in joined,
        "multi_turn": sum(1 for m in messages if m["role"] == "user") > 1,
        "security_relevance": item.get("security", "none"),
        "sensitive": bool(item.get("sensitive", False)),
        "topic_tags": item["tags"],
        "provenance": {
            "origin": source,
            "generator": generator,
            "reference": item.get("reference", "original"),
            "license": "project_owned",
        },
        "review_notes": item["note"],
    }
    if lang == "ar":
        meta["dialect"] = item.get("dialect") or "egyptian"

    record = {"messages": messages, "metadata": meta}
    tools = item.get("tools")
    if tools:
        record["tools"] = tools
    return record
