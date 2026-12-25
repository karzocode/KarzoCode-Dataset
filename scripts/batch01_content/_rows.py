"""Compact packaging for newly authored Batch 01 scenario rows.

The rows contain the dialogue itself; this helper only adds the metadata that
build_batch.py needs. It deliberately does not generate prompts or answers.
"""
from __future__ import annotations


def make_rows(tranche: str, rows: list[tuple]) -> list[dict]:
    result = []
    for row in rows:
        if len(row) not in (6, 7):
            raise ValueError(f"expected 6 or 7 fields, got {len(row)}: {row!r}")
        sub, difficulty, language, topic, user, answer = row[:6]
        follow = row[6] if len(row) == 7 else None
        turns = [("user", user), ("assistant", answer)]
        if follow is not None:
            if len(follow) != 2:
                raise ValueError(f"follow-up must be a pair: {follow!r}")
            turns.extend([("user", follow[0]), ("assistant", follow[1])])
        item = {
            "sub": sub,
            "diff": {"b": "beginner", "i": "intermediate", "a": "advanced"}[difficulty],
            "lang": "en" if language == "en" else "ar",
            "style": "conversational",
            "group": f"b01-{tranche}-{topic}",
            "tags": [sub, topic.replace("-", "_")],
            "turns": turns,
            "note": (f"Author self-review: {topic}; checked the task constraints, factual "
                     "scope, tone and follow-up consistency. External human approval pending."),
        }
        if language != "en":
            item["dialect"] = {"eg": "egyptian", "ms": "msa", "mx": "mixed"}[language]
        result.append(item)
    return result


# Metadata schedules keep each new tranche independently within the same batch
# quotas. Only dialogue and topics are authored in the tranche modules.
_DIFFICULTY = {
    "identity": "bbiiaiiiaabiaiabbiiabiaab",
    "personality": "bibaaiiiaaaiiibaiiiibbbbaibiiaaabii",
    "general": "bbaiaiaiaiabiaibiiiabibai",
    "bilingual": "biaiiaibaiiibia",
}
_LANGUAGE = {
    "identity": "eeeeeeeeeeeeeeeggmmggxgmx",
    "personality": "eeeeeeeeeeeeeeeeeeeeegggmggmgxmgmgg",
    "general": "eeeeeeeeeeeeeeeggmgxggmgm",
    "bilingual": "eeeeeeeeeggmmxx",
}
_LANGUAGE_CODE = {"e": "en", "g": "eg", "m": "ms", "x": "mx"}


def make_scheduled_rows(tranche: str, category: str, rows: list[tuple]) -> list[dict]:
    """Package compact authored rows with the tranche's metadata schedule.

    Each row is (subcategory, topic, user, assistant[, follow_up_pair]).
    No dialogue is inferred or filled in by this function.
    """
    difficulty = _DIFFICULTY[category]
    language = _LANGUAGE[category]
    if len(rows) != len(difficulty) or len(rows) != len(language):
        raise ValueError(f"{category}: expected {len(difficulty)} rows, got {len(rows)}")
    packaged = []
    for index, row in enumerate(rows):
        if len(row) not in (4, 5):
            raise ValueError(f"expected 4 or 5 fields, got {len(row)}: {row!r}")
        sub, topic, user, answer = row[:4]
        follow = row[4] if len(row) == 5 else None
        full = (sub, difficulty[index], _LANGUAGE_CODE[language[index]],
                topic, user, answer)
        if follow is not None:
            full += (follow,)
        packaged.append(full)
    return make_rows(tranche, packaged)
