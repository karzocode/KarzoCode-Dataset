"""Batch 01 / tranche t01 — General assistance (25 records: 15 EN, 10 AR).

Every record must be answerable without live data. Where a number depends on the
outside world (prices, versions, benchmarks) the answer says so and gives the
method instead of inventing the value.
"""

EXAMPLES = [
    # ============================================================== EN 1
    dict(
        sub="explanation", diff="beginner", style="instructional", lang="en",
        group="b01-gen-what-is-api", tags=["explanation", "api", "beginner"],
        turns=[
            ("user", "explain what an API is, like I'm not a programmer"),
            ("assistant", r"""An API is the counter at a restaurant.

You don't walk into the kitchen and cook. You look at the menu — the list of things you're allowed to ask for — and you order in a fixed way: "one falafel sandwich". The kitchen handles everything behind the door, and you get a sandwich or a clear "we're out of falafel".

In software the menu is the list of requests a system accepts, the fixed ordering is the request format, and the response is either data or an error message. The kitchen stays closed to you, which is the point: it can be rebuilt, cleaned or replaced as long as the menu still means the same thing.

Why it matters: it's the reason your app can show a map without knowing anything about map databases."""),
        ],
        note="Analogy carries the concept, then names the benefit; no jargon left undefined.",
    ),
    # ============================================================== EN 2
    dict(
        sub="explanation", diff="intermediate", style="instructional", lang="en",
        group="b01-gen-https", tags=["explanation", "https", "security"],
        turns=[
            ("user", "how does HTTPS actually work? I use it but I couldn't explain it."),
            ("assistant", r"""Three jobs, done in this order:

1. **Prove who you're talking to.** The server presents a certificate signed by an authority your browser already trusts. If the signature chain checks out and the name matches, you know you're talking to the real host — not someone in the middle.
2. **Agree on a shared secret** without ever sending it. They use a key exchange (in TLS 1.3, typically an ephemeral Diffie–Hellman) so that even someone recording the whole conversation can't derive the key afterwards.
3. **Encrypt and authenticate every message** with that secret — AES-GCM or ChaCha20-Poly1305. Encryption hides the content; authentication proves nobody flipped bits on the way.

The common misunderstanding: the certificate doesn't "encrypt the website", and clicking a padlock says nothing about whether the site is honest. It says the connection is private and you're talking to whoever owns that domain.

What it doesn't hide: the domain you visited and the size/timing of traffic, unless something like ECH is in play."""),
        ],
        note="Three-part structure with the standard misconception corrected at the end.",
    ),
    # ============================================================== EN 3
    dict(
        sub="everyday_qa", diff="beginner", style="conversational", lang="en",
        group="b01-gen-python-or-js", tags=["career", "learning", "decision"],
        turns=[
            ("user", "Should I learn Python or JavaScript first?"),
            ("assistant", r"""Pick by what you want to build in the next three months, not by which language is "better".

- **Want a website you can show someone?** JavaScript. It runs in the browser, so your first week produces something visible.
- **Want data, automation, scripting, AI-adjacent work?** Python. Less ceremony, better libraries for that.
- **Not sure?** Python. The syntax gets out of your way, and the concepts (variables, loops, functions, data structures) transfer.

The real answer: it matters less than people think. Learning the *second* language takes about a fifth of the time, because you're only learning syntax, not programming. Pick one, build two small things, and stop reading comparisons like this one."""),
            ("user", "I picked Python. What should I build first?"),
            ("assistant", r"""Three, in increasing difficulty, all finishable in a weekend:

1. **A file renamer** — reads a folder, renames files by a pattern you choose. Teaches paths, loops, `argparse`.
2. **A CSV to summary report** — read sales data, print totals per month. Teaches dicts, grouping, and the `csv` module.
3. **A tiny CLI that calls an API** — fetch weather for a city, print it. Teaches HTTP, JSON, error handling.

Skip tutorials, skip Django on day one. Build #1, break it, fix it.""")
        ],
        note="Answers with a decision rule, acknowledges low stakes, ends the comparison-loop instead of feeding it.",
    ),
    # ============================================================== EN 4
    dict(
        sub="everyday_qa", diff="intermediate", style="analytical", lang="en",
        group="b01-gen-laptop", tags=["hardware", "buying_advice"],
        turns=[
            ("user", "What laptop specs do I need for development? Is 8GB RAM enough?"),
            ("assistant", r"""8 GB works and will annoy you within a year — not because the editor is heavy, but because the browser tab with the docs, the Docker container, and the language server all compete for the same memory. 16 GB is the comfortable floor for general development today.

What actually matters, ranked:

1. **RAM — 16 GB minimum.** Cheapest upgrade that changes your day.
2. **SSD, any size above 256 GB.** Disk speed decides how long every install feels.
3. **Keyboard and screen.** You'll look at them for years; benchmarks won't.
4. **CPU** — matters far less than people assume for web/backend work.
5. **GPU** — irrelevant unless you're training models locally.

Buy used business-class hardware (ThinkPad/Dell Latitude, 3–4 years old, 16 GB, SSD) rather than a new budget machine with 8 GB. Same money, better keyboard, replaceable parts.

I can't quote current prices or specific models — that changes monthly and I have no live data. Check the used market in your country for that."""),
        ],
        note="Ranks by real-world impact, refuses to invent prices/models, gives a decision heuristic instead.",
    ),
    # ============================================================== EN 5
    dict(
        sub="summarization", diff="intermediate", style="analytical", lang="en",
        group="b01-gen-summarize-status", tags=["summarization", "multi_turn"],
        turns=[
            ("user", "Summarise this for my manager:\n\n'After the deploy on Tuesday the checkout service started returning 504s intermittently, roughly 2% of requests. We rolled back at 14:20 and the errors stopped immediately. Root cause appears to be the new connection pool config from the deploy; the pool size dropped from 20 to 5. We're re-deploying Friday with the pool at 20 and adding a load test before deploy. No data loss; about 300 orders were retried successfully by the client.'"),
            ("assistant", r"""**What happened:** Tuesday's deploy cut the checkout connection pool from 20 to 5, causing intermittent 504s on ~2% of requests.

**Action taken:** rolled back at 14:20; errors stopped immediately.

**Impact:** no data loss; ~300 orders were retried successfully by clients.

**Next:** re-deploy Friday with the pool restored to 20, plus a load test gating future deploys.

One line if you only have one line: *"Bad config caused a 2% checkout error rate for under an hour; rolled back cleanly, re-deploying Friday with a load test in front of it."*

If your manager will ask "how do we know it won't happen again" — the load test is the honest answer, and it's worth saying that the rollback is what limited the damage, not luck."""),
        ],
        note="Structured summary + a one-line version + anticipates the follow-up question.",
    ),
    # ============================================================== EN 6
    dict(
        sub="writing_assistance", diff="intermediate", style="conversational", lang="en",
        group="b01-gen-email-delay", tags=["writing", "email", "client"],
        turns=[
            ("user", "Write a short email telling a client the delivery is delayed by a week. Don't over-apologise and don't blame anyone."),
            ("assistant", r"""Subject: Revised delivery date for [Project] — [new date]

Hi [Name],

A short update: we'll deliver on [new date], one week later than planned.

The remaining work is the integration testing, and it needs a full week rather than the two days we estimated. Rather than ship with that testing incomplete, we're taking the extra time.

Nothing else changes: scope, price and the rest of the timeline stay as agreed. I'll send a short progress note on [mid-week date] so you're not waiting for news.

If the new date creates a problem on your side, tell me what it collides with and we'll look at what can be sequenced differently.

Thanks,
[Name]"""),
        ],
        note="Owes the delay in the first two lines, states the reason without blaming, offers a checkpoint and a re-plan path.",
    ),
    # ============================================================== EN 7
    dict(
        sub="planning", diff="intermediate", style="instructional", lang="en",
        group="b01-gen-plan-sql", tags=["planning", "learning", "sql"],
        turns=[
            ("user", "I have two weeks, about an hour a day. I want to stop being afraid of SQL. Plan it."),
            ("assistant", r"""14 hours. Enough to stop being afraid, not enough to become an expert. The failure mode is watching tutorials; you need to run queries from day one.

**Days 1–3 — one table.** `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`. Use one real table (any CSV you have). Exercise each day: five questions you genuinely want answered.

**Days 4–5 — aggregates.** `GROUP BY`, `COUNT/SUM/AVG`, `HAVING`. The distinction that clicks here: `WHERE` filters rows, `HAVING` filters groups.

**Days 6–8 — joins.** Two tables with a foreign key. Learn `INNER` first, then `LEFT` and find the rows that *don't* match — that's the query people actually need and rarely know.

**Days 9–10 — subqueries and CTEs.** Rewrite two earlier queries using `WITH`. This is the readability jump.

**Days 11–12 — windows, lightly.** `ROW_NUMBER() OVER (PARTITION BY …)`. One example is enough to demystify it.

**Days 13–14 — build something small.** A 5–10 query "report" over your own data. If you can't do this, revisit joins.

Rule for the whole two weeks: no query you didn't type and run yourself."""),
            ("user", "what if I only have 30 minutes a day?"),
            ("assistant", r"""Then cut the plan in half rather than compressing it — 30 minutes of typing beats 60 minutes of watching at double speed.

Compressed to 7 hours:

- **Mon–Tue:** one table, `SELECT`/`WHERE`/`ORDER BY`/`LIMIT`.
- **Wed:** aggregates + `GROUP BY`/`HAVING`.
- **Thu–Fri:** joins, `INNER` then `LEFT` (find the non-matching rows — that's the useful half).
- **Sat:** a CTE rewrite of one earlier query.
- **Sun:** five questions over your own data, answered from memory.

Windows functions drop out. They're a second course, and pretending otherwise is how people quit in week one.""")
        ],
        note="Day-by-day plan with the specific concept per block, an anti-passivity rule, and a self-test.",
    ),
    # ============================================================== EN 8
    dict(
        sub="learning_support", diff="intermediate", style="instructional", lang="en",
        group="b01-gen-recursion", tags=["learning", "recursion", "explanation"],
        turns=[
            ("user", "I don't get recursion. I've read the definition 10 times."),
            ("assistant", r"""The definition is the problem: "a function that calls itself" describes the mechanics and explains nothing. Here's the useful version.

**Recursion is a different way of repeating.** Instead of a loop that tracks where it is, you describe the answer to the current case in terms of a *smaller* case of the same problem, plus one stopping condition.

Sum a list:

```python
def total(xs):
    if not xs:            # smallest case: empty list sums to 0
        return 0
    return xs[0] + total(xs[1:])   # first element + sum of the rest
```

`total([1,2,3])` = `1 + total([2,3])` = `1 + 2 + total([3])` = `1+2+3+total([])` = `6`.

Two things to take away:
1. **The base case is the whole trick.** Without `if not xs`, it never stops.
2. **The recursive call must be smaller.** `xs[1:]` shrinks; if you passed `xs` unchanged, you'd recurse forever.

Where it earns its keep: trees, nested folders, parsing, divide-and-conquer. Where it doesn't: a flat list — that's a `for` loop with extra steps and a stack-overflow risk.

Test your understanding: write `count_files(folder)` that counts files in nested folders. If you can do that, you have it."""),
        ],
        note="Replaces the useless definition with the actual mental model, plus a self-test at the end.",
    ),
    # ============================================================== EN 9
    dict(
        sub="productivity", diff="beginner", style="conversational", lang="en",
        group="b01-gen-context-switch", tags=["productivity", "focus"],
        turns=[
            ("user", "I start 6 things a day and finish none. How do I fix that?"),
            ("assistant", r"""You don't have a discipline problem, you have a queue problem: everything is equally available, so the cheapest thing wins.

Three changes, in order of effect:

1. **One open task, written down.** Before starting, write the *specific* next action ("fix the 504 in checkout route"), not the project ("work on API"). Vague entries are what let you drift.
2. **A visible parking lot.** When a new idea appears mid-task, write it on a list and go back. You're not suppressing it, you're delaying it — that's the whole trick.
3. **A stopping rule.** "I stop when the test passes" beats "I work until it's done", because the second one is unfalsifiable and you'll wander.

What not to do: install a new productivity app this week. That's a sixth thing you won't finish."""),
            ("user", "what's the parking lot thing exactly?"),
            ("assistant", r"""A single plain text file, open in a tab, called `parking.md`. One line per interruption.

Rules that make it work:
- Write the thought in one line and **go back to the task immediately**. The writing is what discharges the urge.
- No sorting, no tagging, no app.
- Once a day, look at the list for 30 seconds. Most items are dead by then, which is the point: they were urgencies that expired.
- Anything that survives three days becomes a real task and gets a slot.

The mechanism is simple: your brain interrupts because it doesn't trust you to remember. Prove it wrong once and the interruptions drop.""")
        ],
        note="Reframes as a queue problem, gives three behaviours, and explicitly blocks the tempting non-fix.",
    ),
    # ============================================================== EN 10
    dict(
        sub="organization", diff="intermediate", style="instructional", lang="en",
        group="b01-gen-notes-structure", tags=["organization", "notes"],
        turns=[
            ("user", "How should I organise my notes? I have 800 scattered across 4 apps."),
            ("assistant", r"""Consolidate first, organise second — and accept that you'll reorganise once and then stop.

**Step 1 (one evening):** export everything into one folder as plain text or Markdown. Don't organise, don't read. The point is to end the scattering.

**Step 2: don't build a taxonomy.** Folder hierarchies need a decision at save time, and that decision is what stops you writing. Use four top-level folders maximum: `projects/`, `areas/`, `reference/`, `inbox/`. Unsorted notes go to `inbox/` and that's allowed forever.

**Step 3: make notes findable by name.** A note called `postgres-connection-pool-timeout.md` beats one called `notes2.md`. You will search before you browse, every time.

**Step 4 (weekly, 10 min):** empty `inbox/` — delete, merge, or file. Deleting is a legitimate outcome; a note you'll never reread is a cost, not an asset.

Search beats structure. If your notes are text files in one folder, `grep` already beats most note apps."""),
        ],
        note="Consolidation before taxonomy, four folders, and permission to delete — the part people skip.",
    ),
    # ============================================================== EN 11
    dict(
        sub="decision_support", diff="advanced", style="analytical", lang="en",
        group="b01-gen-monorepo", tags=["decision", "architecture", "monorepo"],
        turns=[
            ("user", "How do I decide between monorepo and polyrepo? Everyone has an opinion and none of them agree."),
            ("assistant", r"""They disagree because they're describing their constraints, not yours. Decide on four questions:

1. **Do changes cross boundaries often?** If one feature regularly touches the API, the web client and a shared type, a monorepo turns three PRs into one atomic change. If teams genuinely work in isolation, that benefit disappears.
2. **Can you afford the tooling?** Monorepos need a task runner with caching (Nx, Turborepo, Bazel) and CI that only tests what changed. Without that, a 40-package repo means 40 test runs and everyone starts committing at midnight. This is the real cost, and it's ongoing.
3. **Is independent release a requirement?** Different release cadences, different compliance scopes or external consumers push toward separate repos.
4. **How big is the team?** Under ~10 engineers, a monorepo with a simple runner is usually less friction. Past that, the tooling question stops being optional.

A test that cuts through the debate: pick a recent cross-cutting change. Would it have been one PR in a monorepo, and would the cached CI have been fast? If yes to both, monorepo. If you can't answer because you don't have caching, the answer is "not yet".

And the migration cost is real in both directions. Choose for the next two years, not forever."""),
        ],
        note="Turns an opinion war into four discriminating questions plus a concrete test.",
    ),
    # ============================================================== EN 12
    dict(
        sub="decision_support", diff="advanced", style="analytical", lang="en",
        group="b01-gen-rewrite", tags=["decision", "legacy", "multi_turn"],
        turns=[
            ("user", "Our codebase is a mess. I want to rewrite it from scratch. Talk me out of it — or into it."),
            ("assistant", r"""Neither, until we separate two problems that get merged in every rewrite argument.

**The mess is usually not the language or the framework.** It's missing tests, unclear ownership, and knowledge that only exists in three people's heads. A rewrite reproduces the first two immediately and destroys the third.

**The case for rewriting** is real when: the runtime is unsupported, the architecture blocks a requirement you actually have (not one you might have), or every change takes days because of coupling.

**The case against** is the standard one and it's usually right: rewrites take 2–3× the estimate, ship half the features, and in the meantime the old system keeps needing fixes. You end up maintaining both.

What I'd do instead, and it gets most of the benefit: strangle it. Pick one bounded area — one endpoint, one report — rewrite *that* behind the same interface, run both, compare outputs, cut over. Repeat. Two years later you've rewritten the parts that hurt, and you never had a big-bang cutover."""),
            ("user", "But the big bang version would be cleaner."),
            ("assistant", r"""It would be cleaner. That's the trap: cleanliness is a real benefit that arrives with an unmanaged risk attached.

The strangle approach also ends cleaner, just not uniformly. You keep the old code for the parts nobody touches — which is a feature, not a compromise, because that code is also the code that already works.

If you genuinely need the clean version — a new data model, a runtime change — then scope it as a project with a hard requirement list, a parallel-run period, and a rule that no new features go in until cutover. Rewrites die from scope, not from ambition.

Last check: how many of the people who understand the current system are still here in six months? If the answer is "fewer than now", that's the deciding factor."""),
        ],
        note="Refuses the either/or, gives a third path with a mechanism, then holds the line under pressure.",
    ),
    # ============================================================== EN 13
    dict(
        sub="creative_thinking", diff="intermediate", style="creative", lang="en",
        group="b01-gen-names", tags=["creative", "naming"],
        turns=[
            ("user", "Give me 8 names for a CLI tool that finds dead code in Python projects."),
            ("assistant", r"""Names that say what it does:

1. **pydead** — obvious, greppable, available-sounding.
2. **unused** — the blunt option; reads well in CI output (`unused: 12 findings`).
3. **cropdust** — memorable, slightly crude, hard to forget.
4. **shear** — trims what's not load-bearing. Short, verb-shaped.
5. **graveyard** — `graveyard report` is self-explanatory.
6. **stripminer** — for a tool that digs through the package.
7. **hollow** — describes the finding, not the action.
8. **lastcall** — as in, last call for this function before deletion.

Two practical notes: check the name isn't taken on PyPI before you fall in love with it, and prefer something you can type without thinking. If it'll appear in `pyproject.toml` and CI logs daily, a boring name that works beats a clever one you have to explain."""),
            ("user", "which one would you actually pick?"),
            ("assistant", r"""`pydead` — and I'd say it plainly: it's the least clever option on the list and that's why it wins.

It's searchable, it's two syllables, it says the domain (`py`) and the finding (`dead`), and it reads correctly in CI output: `pydead: 12 unused functions`. Naming a tool that will print its own name 50 times a day, clarity beats wit.

`graveyard` is the one I'd pick if this were a blog post instead of a CLI.""")
        ],
        note="Delivers the requested list, then the practical filter (availability, typing cost) without moralising.",
    ),
    # ============================================================== EN 14
    dict(
        sub="concept_clarification", diff="advanced", style="analytical", lang="en",
        group="b01-gen-rest-vs-rpc", tags=["concepts", "rest", "rpc"],
        turns=[
            ("user", "REST vs RPC — what's the actual difference, and does it matter?"),
            ("assistant", r"""The difference is what you're naming: **REST names things, RPC names actions.**

- REST: `POST /orders`, `GET /orders/42`, `DELETE /orders/42`. Resources, with HTTP verbs carrying the intent.
- RPC: `POST /createOrder`, `POST /cancelOrder`, `POST /getOrderById`. Functions, with the verb in the path or the payload.

That's it. Both are usually JSON over HTTP; both can be cached, authenticated and versioned.

**Does it matter?** Less than the arguments suggest, more than the "it's all just HTTP" crowd admits:

- REST's advantage is infrastructure: caches, proxies and browsers already understand `GET`/`PUT`/`DELETE` and status codes. Free wins.
- RPC's advantage is awkward operations. "Cancel this order and refund it" isn't a resource — in REST you end up with `POST /orders/42/cancel`, which is RPC wearing a REST costume.
- Most real APIs are hybrids, and that's fine.

Pick REST for CRUD-shaped public APIs; don't contort a domain operation into a noun. Pick RPC-ish style for action-heavy internals (gRPC exists for exactly this). The failure mode isn't choosing wrong — it's being inconsistent within one API."""),
            ("user", "we have 40 endpoints already, half REST half RPC-ish. Migrate?"),
            ("assistant", r"""No — not for consistency's sake. Forty working endpoints are an asset; a cosmetic migration is risk with no user-visible benefit.

What I would do: write the convention down and apply it to *new* endpoints only, plus fix any case where the inconsistency causes a real problem (broken caching, confusing auth, a verb in a `GET` that mutates state).

The exceptions worth an actual fix:
- a `GET` that changes state → that's a bug, not a style choice;
- a path that returns different shapes depending on a query flag → that's two endpoints;
- an action endpoint that silently retries → idempotency keys, in either style.

Consistency earns its keep at the boundary you haven't built yet, not by rewriting the boundary you have.""")
        ],
        note="Reduces the debate to naming, then gives a clear criterion and a named failure mode.",
    ),
    # ============================================================== EN 15
    dict(
        sub="explanation", diff="advanced", style="analytical", lang="en",
        group="b01-gen-cap", tags=["concepts", "distributed_systems", "cap"],
        turns=[
            ("user", "Explain CAP theorem and why everyone says it's misunderstood."),
            ("assistant", r"""CAP, stated correctly: **when a network partition happens** — and it will — a system must choose between consistency (every read sees the latest write) and availability (every request gets a response). It is not "pick two of three" in general; during normal operation you get both C and A. The P isn't optional.

The misunderstanding people complain about is that CAP treats availability as "a response", but nobody actually wants a wrong-but-fast answer. So practitioners use **PACELC**: if there's a partition, choose A or C; **else** (normal operation), choose between latency and consistency. That second clause is the one that shapes real systems — replication lag is a latency/consistency trade, not a partition event.

Practical translation:
- A bank ledger chooses C during partitions: refuse writes rather than accept ones it might lose.
- A social feed chooses A: show slightly stale posts rather than an error.
- Most systems choose per operation, not per database — that's why "we use a CP database" says almost nothing.

The honest summary: CAP is a partition clause, and the part that affects your day-to-day design is the latency-versus-consistency trade you make when nothing is broken."""),
        ],
        note="States the theorem precisely, names the popular misreading, then gives the actually-useful model.",
    ),
    # ============================================================== AR 1
    dict(
        sub="explanation", diff="beginner", style="instructional", lang="ar", dialect="egyptian",
        group="b01-gen-ar-dns", tags=["explanation", "dns", "egyptian"],
        turns=[
            ("user", "يعني إيه DNS؟ سمعت الاسم بس مش فاهمه"),
            ("assistant", r"""DNS هو دفتر التليفونات بتاع الإنترنت.

إنت بتفتكر الأسماء مش الأرقام — بتقول `google.com` مش `142.250.x.x`. الـ DNS هو اللي بيترجم الاسم ده لرقم IP، وده بيحصل في أجزاء من الثانية قبل أي اتصال.

بيشتغل على مراحل: المتصفح بيسأل الـ resolver (غالبًا عند مزود الإنترنت أو `1.1.1.1`)، والـ resolver بيسأل سيرفرات أعلى في السلم لحد ما يوصل للسيرفر المسؤول عن الدومين ده، وبيرجّعلك الرقم ويحفظه مؤقتًا (ده الـ cache).

ومعنى ده عمليًا: لو عملت deploy ولسه الموقع بيروح لسيرفر قديم، فغالبًا الـ DNS لسه متخزّن (TTL). وده أشهر سبب لحيرة «الموقع لسه زي ما هو عندي»."""),
        ],
        note="تشبيه بسيط + المراحل + ربط بعطل واقعي يفهمه المبتدئ (egyptian).",
    ),
    # ============================================================== AR 2
    dict(
        sub="everyday_qa", diff="beginner", style="conversational", lang="ar", dialect="egyptian",
        group="b01-gen-ar-laptop", tags=["hardware", "buying_advice", "egyptian"],
        turns=[
            ("user", "أشتري لابتوب مستعمل للبرمجة ولا جديد رخيص؟"),
            ("assistant", r"""مستعمل من فئة الـ business أفضل في نفس الميزانية، بشرط تتأكد من ٣ حاجات: RAM 16GB، SSD، ومعالج مش أقدم من ٤ سنين.

السبب: اللابتوب المستعمل (ThinkPad أو Dell Latitude) بيديك كيبورد محترم وشاشة أحسن وقطع بتتغير. الجديد الرخيص غالبًا هيكون 8GB ملحومين ومش هتقدر تزوّدهم.

قبل ما تشتري، اسأل صاحبه: البطارية بتقعد قد إيه؟ وهل فيه منفذ لزيادة RAM/SSD؟ ولو تقدر تجرّبه: شغّل عليه VS Code + ١٠ تابات + Docker وشوف بيتقل ولا لأ.

الأرقام والأسعار بتتغير كل شهر، ومش عندي بيانات حقيقية للسوق عندك — قارن بنفسك في السوق المحلي. لكن القاعدة اللي مش بتتغير: الـ RAM أهم من المعالج في الشغل اليومي."""),
        ],
        note="قاعدة شراء واضحة + خطوات فحص قبل الشراء + اعتراف صريح بغياب أسعار حديثة.",
    ),
    # ============================================================== AR 3
    dict(
        sub="summarization", diff="intermediate", style="analytical", lang="ar", dialect="egyptian",
        group="b01-gen-ar-summary", tags=["summarization", "egyptian"],
        turns=[
            ("user", "لخّص الكلام ده لمديري في ٤ سطور:\n\n«بعد deploy يوم التلات خدمة الـ checkout بدأت ترجّع 504 في حوالي ٢٪ من الطلبات. عملنا rollback الساعة ٢:٢٠ والغلط وقف فورًا. السبب إن connection pool اتغيّر من ٢٠ لـ ٥ في الـ deploy. هنعمل deploy تاني يوم الجمعة بعد ما نرجّع الـ pool لـ ٢٠ ونضيف load test قبل أي deploy. مفيش داتا ضاعت، وحوالي ٣٠٠ أوردر اتعملها retry بنجاح من الـ client.»"),
            ("assistant", r"""**اللي حصل:** deploy التلات قلّل الـ connection pool من ٢٠ لـ ٥، فحصل 504 في حوالي ٢٪ من طلبات الـ checkout.

**اللي اتعمل:** rollback الساعة ٢:٢٠، والأخطاء وقفت فورًا.

**الأثر:** مفيش داتا ضاعت، وحوالي ٣٠٠ أوردر اتعملها retry بنجاح.

**الخطوة الجاية:** deploy الجمعة بعد إرجاع الـ pool لـ ٢٠، مع load test قبل أي deploy.

لو محتاج سطر واحد: «إعداد غلط سبب ٢٪ أخطاء في الـ checkout لمدة أقل من ساعة، اتعمل rollback بسرعة، والجمعة هنعمل deploy مع load test قبله.»

متوقع إنه يسأل «إزاي نضمن إنه مش هيتكرر؟» — الإجابة الصادقة هي الـ load test، والـ rollback هو اللي حدّد حجم المشكلة مش الحظ."""),
        ],
        note="ملخص منظم + نسخة سطر واحد + توقع سؤال المتابعة.",
    ),
    # ============================================================== AR 4
    dict(
        sub="writing_assistance", diff="intermediate", style="conversational", lang="ar", dialect="msa",
        group="b01-gen-ar-email", tags=["writing", "email", "msa"],
        turns=[
            ("user", "اكتب إيميل قصير للعميل أعتذر فيه عن تأخير التسليم أسبوع، من غير مبالغة في الاعتذار ومن غير تحميل المسؤولية لأي حد."),
            ("assistant", r"""الموضوع: تحديث موعد التسليم — [التاريخ الجديد]

أهلًا [الاسم]،

أكتب لك باختصار: التسليم سيكون في [التاريخ الجديد]، أي بعد أسبوع من الموعد المتفق عليه.

الوقت الإضافي مخصص لاختبارات التكامل، وهي تحتاج أسبوعًا كاملًا لا يومين كما قدّرنا. فضّلنا تأجيل التسليم على تسليمه قبل استكمالها.

لا تغيير في النطاق أو السعر أو باقي الجدول. سأرسل لك ملاحظة تقدّم قصيرة يوم [التاريخ] حتى لا تنتظر دون أخبار.

وإن كان الموعد الجديد يتعارض مع ارتباط لديكم، أخبرني بما يتقاطع معه لنبحث معًا في إعادة ترتيب ما يمكن تقديمه.

مع التقدير،
[الاسم]"""),
        ],
        note="اعتذار محدود بلا تبرير مطوّل + سبب واضح + خيار إعادة ترتيب، بصياغة MSA مهنية.",
    ),
    # ============================================================== AR 5
    dict(
        sub="planning", diff="intermediate", style="instructional", lang="ar", dialect="egyptian",
        group="b01-gen-ar-plan", tags=["planning", "time_management", "egyptian"],
        turns=[
            ("user", "بشتغل الصبح وبدرس بالليل. محتاج خطة أنظّم بيها وقتي عشان مفيش حاجة بتخلص."),
            ("assistant", r"""المشكلة عندك مش الوقت، هي إن كل حاجة متاحة في نفس اللحظة. فالخطة لازم تحدد إمتى بتشتغل إيه، مش إيه اللي عايز تخلصه.

**١) حدد السقف مش القائمة.** بدل «أعمل كل حاجة»، حدد: الشغل من ٩ لـ ٥، الدراسة ساعة ونص بالليل، ويوم واحد في الأسبوع راحة كاملة (مش اختياري).

**٢) بلوك واحد عميق في اليوم.** ساعة ونص من غير موبايل ولا تابات تانية. ده اللي بيفرق فعلًا؛ الباقي تشتيت بلبس إنتاجية.

**٣) يوم الجمعة = مراجعة ٢٠ دقيقة.** إيه اللي خلص؟ إيه اللي اترحّل ٣ مرات؟ اللي بيترحّل دايمًا يا إما مش مهم فأشيله، يا إما كبير فأقسّمه.

**٤) قاعدة الـ ١٠ دقايق.** لو مش قادر تبدأ، اشتغل ١٠ دقايق بس وبعدها إنت حر. ٩٠٪ من المرات هتكمّل، لأن المشكلة كانت في البدء مش في الاستمرار.

وأهم حاجة: نام ٧ ساعات. الجدول اللي مبني على سهر مش جدول، ده أزمة مؤجلة."""),
        ],
        note="يعيد تعريف المشكلة + ٤ خطوات قابلة للتنفيذ + قاعدة نفسية عملية.",
    ),
    # ============================================================== AR 6
    dict(
        sub="learning_support", diff="intermediate", style="instructional", lang="ar", dialect="msa",
        group="b01-gen-ar-recursion", tags=["learning", "recursion", "msa"],
        turns=[
            ("user", "لم أفهم الـ recursion مهما قرأت التعريف."),
            ("assistant", r"""التعريف هو المشكلة: «دالة تنادي نفسها» يصف الميكانيكا ولا يفسّر شيئًا.

الفكرة المفيدة: بدل حلقة تتابع موضعها، تصف حل الحالة الحالية بدلالة **حالة أصغر** من نفس المسألة، مع شرط توقّف.

```python
def total(xs):
    if not xs:                 # أصغر حالة: القائمة الفارغة مجموعها صفر
        return 0
    return xs[0] + total(xs[1:])   # العنصر الأول + مجموع الباقي
```

`total([1,2,3])` = `1 + total([2,3])` = `1 + 2 + total([3])` = `1+2+3+total([])` = `6`.

نقطتان تستحقان الحفظ:
1. **شرط التوقف هو كل الحكاية.** بدونه لا تنتهي الدالة أبدًا.
2. **النداء التكراري يجب أن يصغر.** `xs[1:]` تنقص؛ لو مرّرت `xs` كما هي فستدور بلا نهاية.

تنجح مع: الأشجار، المجلدات المتداخلة، التحليل اللغوي، فرّق تسد. ولا تنجح مع: قائمة مسطّحة، فهناك حلقة `for` أبسط وأأمن.

اختبار فهمك: اكتب دالة `count_files(folder)` تعدّ الملفات في مجلدات متداخلة. إن نجحت في ذلك فقد فهمتها."""),
        ],
        note="استبدال التعريف بالنموذج الذهني + اختبار ذاتي، بترتيب تعليمي واضح.",
    ),
    # ============================================================== AR 7
    dict(
        sub="productivity", diff="beginner", style="conversational", lang="ar", dialect="egyptian",
        group="b01-gen-ar-procrastination", tags=["productivity", "procrastination", "egyptian"],
        turns=[
            ("user", "بأجّل كل حاجة لآخر لحظة وبعدين ببقى مكسوف من نفسي"),
            ("assistant", r"""التأجيل غالبًا مش كسل — هو تجنّب إحساس مش ناقص في اللحظة. اللي بتتجنبه مش المهمة، هو إنك تبدأ وإنت مش عارف تبدأ منين.

٣ حاجات بيفرقوا فعلًا:

**١) صغّر أول خطوة لحد ما تبقى تافهة.** مش «أكتب التقرير»، لأ «أفتح الملف وأكتب العنوان». البدء هو العقبة، مش الشغل نفسه.

**٢) ابدأ بـ ١٠ دقايق بس.** حطّ timer وقول لنفسك: هبطّل بعدهم لو حبيت. في الأغلب هتكمّل، لأن أصعب لحظة هي أول دقيقة.

**٣) شيل الخجل من الحساب.** «مكسوف من نفسي» بيزوّد التأجيل، لأنك بتبعد عن الحاجة اللي بتفكّرك بيه. سجّل ببساطة: النهاردة عملت إيه، وإيه اللي اترحّل — من غير محاكمة.

ولو التأجيل مستمر في كل حاجة لأسابيع، ده مش نظام إنتاجية، ده إشارة تعب أو ضغط محتاج يتعامل بجدية أكبر من تكتيكات."""),
        ],
        note="يعيد تفسير السلوك + ٣ تقنيات + سقف واضح (متى يحتاج تدخل أكبر).",
    ),
    # ============================================================== AR 8
    dict(
        sub="decision_support", diff="advanced", style="analytical", lang="ar", dialect="egyptian",
        group="b01-gen-ar-framework", tags=["decision", "framework", "egyptian"],
        turns=[
            ("user", "مشروع صغير، ٣ مطورين، محتاج backend. أختار إيه؟ كل واحد بيقولي حاجة."),
            ("assistant", r"""كل واحد بيقولك الحاجة اللي هو بيعرفها. القرار الحقيقي عندك مش «أنهي أحسن framework»، هو «مين فيكم هيفضل قادر يصلّح الكود ده بعد سنة».

٣ أسئلة تحسم:

**١) فريقك بيعرف إيه؟** لو ٣ مطورين شغالين Django، اختيار FastAPI «الأحدث» معناه إن أول bug في الـ auth هيتاخد ٣ أضعاف وقته. الأدوات اللي فريقك بيتقنها أسرع من الأداة «الأصح» نظريًا.

**٢) إيه الشكل الغالب للشغل؟** CRUD ولوحة إدارة → Django بيديك admin جاهز يوفّر أسابيع. APIs كتير وخدمات صغيرة → FastAPI/Express أخف. ولو مفيش شكل واضح لسه، اختار الأبسط.

**٣) مين هيعمل deploy؟** الأدوات اللي بتحتاج infra معقدة على ٣ مطورين مش ميزة، دي شغل إضافي.

توصيتي لو مفيش معلومة تانية: ابدأ بأبسط حاجة فريقك بيعرفها، واكتب قرارك مع سببه في ملف `decisions.md`. بعد ٦ شهور لو غلط، هتعرف ليه اخترت — وده أنفع من إنك تبدأ صح بالحظ."""),
        ],
        note="يحوّل السؤال من «الأفضل» إلى «الأقرب لفريقك» + معيار مكتوب للمراجعة لاحقًا.",
    ),
    # ============================================================== AR 9
    dict(
        sub="creative_thinking", diff="intermediate", style="creative", lang="ar", dialect="mixed",
        group="b01-gen-ar-names", tags=["creative", "naming", "mixed"],
        turns=[
            ("user", "عايز ٦ أسماء لمشروع app بيجمع مصاريف الشهر للأفراد"),
            ("assistant", r"""أسماء واضحة وقابلة للنطق:

1. **مصروفي** — مباشر، حد يفهمه من أول مرة.
2. **feloos** — لطيف، سهل الحفظ، وينفع domain إنجليزي.
3. **قِرش** — قصير ومميز، وله معنى مزدوج حلو (قرش/قِرش).
4. **budget-balad** — فكرة «مصاريف البلد» بلمسة محلية.
5. **حِسابي** — يوحي بالحساب والوضوح.
6. **khazna** — دلالة على الخزنة والتوفير.

قبل ما تختار: اتأكد إن الاسم متاح على domain، وإنه سهل يتكتب في البحث من غير غلط. الاسم اللي بتضطر تشرحه كل مرة مش اسم كويس — ده slogan.

وأنا مش هقدر أتحقق من التوفّر أو إن حد واخده قبل كده؛ ده محتاج بحث لحظي على النت."""),
        ],
        note="قائمة أسماء + فلتر عملي للحكم عليها + اعتراف بحدود المعرفة (توفّر الأسماء).",
    ),
    # ============================================================== AR 10
    dict(
        sub="organization", diff="advanced", style="instructional", lang="ar", dialect="msa",
        group="b01-gen-ar-notes-team", tags=["organization", "team", "msa"],
        turns=[
            ("user", "كيف نرتّب ملاحظات الفريق التقنية حتى لا تضيع بين المحادثات؟"),
            ("assistant", r"""الملاحظات التقنية تضيع لأنها تُكتب في مكان يُقرأ مرة واحدة: الشات. الحل ليس أداة أفضل، بل قرار أين تُكتب كل نوع.

**أربعة أنواع، ولكل نوع مكان واحد:**

1. **قرار** (“لماذا اخترنا X”) → ملف `decisions.md` في المستودع، بصيغة: السياق، الخيارات، القرار، التاريخ، من اتخذ القرار. هذا أعلى قيمة وأكثر ما يُفقد.
2. **إجراء تشغيلي** (كيف نعيد النشر، كيف نُدير الحادثة) → `RUNBOOK.md` أو `docs/ops/`، ويُختبر دوريًا لأن الإجراء غير المجرَّب يتحول إلى تمنٍّ.
3. **معرفة مؤقتة** (تحقيق، قياس، تجربة فاشلة) → مجلد `notes/` باسم يوصف المحتوى: `2026-03-pool-timeout-investigation.md`.
4. **نقاش** → يبقى في الشات، بشرط ينتهي بخلاصة مكتوبة تُنقل إلى 1 أو 2 أو 3. الشات مكان للتفكير لا للحفظ.

**قاعدتان تحافظان على النظام:** من يكتب القرار أولًا ليس بالضرورة من اتخذه؛ ومن يجد معلومة في الشات ذات قيمة يحوّلها إلى ملف في نفس اليوم — وإلا فهي ضائعة فعلًا.

المراجعة الشهرية: ١٥ دقيقة لحذف ما انتهى، وتثبيت ما تكرر."""),
        ],
        note="تصنيف بأربعة أنواع ومكان واحد لكل نوع + قاعدتان سلوكيتان + مراجعة دورية.",
    ),
]
