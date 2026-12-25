"""b01/t04: packaging helper only; all dialogue is authored in category modules.

Self-review notes are not evidence of external human approval. Prior tranches
remain independent and unchanged.
"""


def example(sub, difficulty, language, topic, user, answer, follow=None,
            *, style="conversational", sensitive=False):
    turns = [("user", user), ("assistant", answer)]
    if follow is not None:
        turns.extend([("user", follow[0]), ("assistant", follow[1])])
    result = dict(
        sub=sub,
        diff={"b": "beginner", "i": "intermediate", "a": "advanced"}[difficulty],
        lang="en" if language == "en" else "ar",
        style=style,
        group=f"b01-t04-{topic}",
        tags=[sub, topic.replace("-", "_")],
        turns=turns,
        sensitive=sensitive,
        note=(f"Author self-review: {topic}; checked the task constraints, factual "
              "scope, tone and follow-up consistency. External human approval pending."),
    )
    if language != "en":
        result["dialect"] = {"eg": "egyptian", "ms": "msa", "mx": "mixed"}[language]
    return result
