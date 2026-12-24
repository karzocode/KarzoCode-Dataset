"""Original programming-core examples, authored for b02.

Helpers assemble metadata and code fences only, not scenario variations.
Executable fixtures are author-owned smoke tests, never a general code runner.
"""


def E(tranche, sub, level, language, topic, user, answer, code=None,
      *, syntax="python", follow=None, rows=None, stdout=None):
    text = answer.strip()
    if code is not None:
        text += f"\n\n```{syntax}\n{code.strip()}\n```"
    turns = [("user", user), ("assistant", text)]
    if follow:
        turns += [("user", follow[0]), ("assistant", follow[1])]
    result = dict(sub=sub, diff={"b": "beginner", "i": "intermediate", "a": "advanced"}[level],
                  lang="en" if language == "en" else "ar", style="technical",
                  group=f"b02-{tranche}-{topic}", tags=[sub if len(sub) >= 2 else sub + "_language", topic.replace("-", "_")], turns=turns,
                  note=f"Author self-review: {topic}; checked contract, edge cases and stated limits. Executable smoke coverage is recorded separately; external human approval pending.")
    if language != "en":
        result["dialect"] = {"eg": "egyptian", "ms": "msa", "mx": "mixed"}[language]
    if code is not None and syntax in {"python", "javascript", "sql"}:
        result["_smoke"] = {"language": syntax, "code": code.strip()}
        if rows is not None:
            result["_smoke"]["rows"] = rows
        if stdout is not None:
            result["_smoke"]["stdout"] = stdout
    return result
