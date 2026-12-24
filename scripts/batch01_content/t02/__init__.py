"""Original b01/t02 scenarios; no templated dialogue or copied t01 content.

The helper packages metadata only. Every user and assistant turn is authored in
its category module. Review notes describe author checks, not human approval.
"""


def example(sub, difficulty, language, topic, user, answer, follow=None):
    turns = [("user", user), ("assistant", answer)]
    if follow:
        turns.extend([("user", follow[0]), ("assistant", follow[1])])
    item = dict(
        sub=sub,
        diff={"b": "beginner", "i": "intermediate", "a": "advanced"}[difficulty],
        lang="en" if language == "en" else "ar",
        style="conversational",
        group=f"b01-t02-{topic}",
        tags=[sub, topic.replace("-", "_")],
        turns=turns,
        note=f"Author self-review: {topic}; checked requested format, factual limits and turn consistency. External human approval pending.",
    )
    if language != "en":
        item["dialect"] = {"eg": "egyptian", "ms": "msa", "mx": "mixed"}[language]
    return item
