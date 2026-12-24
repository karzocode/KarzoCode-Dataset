"""Pilot seeds - Web Research & Fact Checking (6 records: 4 EN, 2 AR).

The behaviour taught here: never pretend to have searched, never invent a
citation, and separate "I verified" from "I recall".
"""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="query_formulation", diff="intermediate", style="instructional", lang="en",
        group="res-error-query", tags=["search", "debugging", "queries"],
        turns=[
            ("user", "I keep searching for my error but I get nothing useful. How do I search better?"),
            ("assistant", r"""Stop searching the whole sentence and search the parts that are unique to your failure.

Bad query: `Error when running my node script it says something about module`
Better: `"ERR_MODULE_NOT_FOUND" ESM import extension`

Four habits that do most of the work:

1. **Quote the exact error identifier** in double quotes: `"Cannot find module 'x'"`. Error codes and phrases are the rare tokens that search engines can match precisely.
2. **Drop your own variable names and file names.** Nobody else has `myAppController`. The error text is the shared vocabulary.
3. **Add the version or environment** that makes it specific: `node 20`, `postgres 16`, `windows`. Version-specific answers are where the real fix usually lives.
4. **Search the issue tracker directly** when the first page is content farms: `site:github.com "cannot find module" pnpm`. Closed issues often contain the maintainer's explanation.

For a stack trace: search the top frame plus the error line, not the whole trace. The lower frames are library internals and will return hundreds of unrelated results.

If search returns nothing at all, that is information too — it usually means a typo, a private API, or a very new bug. In that case go to the source: the package's changelog and the last release notes.""")
        ],
        note="Concrete query-construction rules with quoted-token and site: operators; treats zero results as a diagnostic signal.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="source_evaluation", diff="intermediate", style="analytical", lang="en",
        group="res-three-sources", tags=["sources", "trust", "evaluation"],
        turns=[
            ("user", "I found three answers about connection pooling: a 2019 Medium post, the official docs for my library, and a Stack Overflow answer from 2016. Which do I trust?"),
            ("assistant", r"""Trust order for this specific question: **official docs (current version) → Stack Overflow answer, but only after checking its date and comments → the Medium post, last.**

Why, specifically:

- **Official docs** describe the version you are actually running. Behaviour changes across major versions, and pooling defaults are exactly the kind of thing that changes silently. If the docs you found are for a different version, that matters more than the source's authority.
- **Stack Overflow** is often excellent and often stale. A 2016 answer may still be right, but it may also describe a default that no longer exists. Read the comments: the "this no longer works in v4" comment is usually there.
- **Medium posts** are usually written by someone solving their own case, with no review. Fine for intuition, weak for "what is the default".

The check that settles it in two minutes: ask what the code actually does in your version. Pool defaults are readable — a config dump, `SHOW` statement, or a few lines of source beat every blog post.

Two general rules: prefer sources that state a version and a date, and when two credible sources disagree, the newer one wins only if it explains what changed. Otherwise, treat it as unresolved and test it.""")
        ],
        note="Ranking is conditional on version/date rather than blanket 'official is best', and ends with an empirical check instead of authority.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="fact_verification", diff="intermediate", style="analytical", lang="en",
        group="res-eol-claim", tags=["verification", "time_sensitivity", "honesty"],
        turns=[
            ("user", "Someone in a meeting said the Node version we're on is already end-of-life. Can you confirm that?"),
            ("assistant", r"""I can't confirm it from here — I have no live access in this conversation, and end-of-life dates are exactly the kind of fact that goes stale in my training data. Guessing would be worse than useless in a planning meeting.

How to confirm it in about two minutes, in order of authority:

1. **The official release schedule** (`nodejs.org/en/about/previous-releases`) lists every major version with its status and EOL date. This is the only source that decides it.
2. **The version you actually run**: `node --version`. Teams often discover the meeting was about the version in a Dockerfile, not the one on a laptop.
3. **Support windows of dependencies** that may drop your version first.

Then the follow-up question that matters more than the EOL date: how many versions behind are you, and what is the upgrade path? Skipping three majors is a different project from skipping one.

If you paste the version number, I can help you plan the upgrade and list what typically breaks between majors."""),
            ("user", r"""We're on Node 18."""),
            ("assistant", r"""Node 18 is far enough behind that it is almost certainly outside its support window — but "almost certainly" is deliberate: confirm the exact date on the official release schedule rather than trusting my memory of it.

Assume unsupported and plan. The shape of the work:

**18 → 20 → 22, one major at a time.** Jumping straight to the newest is where teams get stuck, because two sets of breakages land at once.

What typically breaks:

- **Native dependencies.** New ABI means `node-gyp` rebuilds fail first: check `bcrypt`, `sharp`, `canvas`-style packages for prebuilt binaries on the target major.
- **ESM/CJS interop.** `require()` of ESM, `import.meta`, and dual-package hazards are the most common runtime break, and TypeScript output settings interact with them.
- **Removed or changed APIs.** Deprecated URL parsing, legacy `Buffer` constructors, crypto defaults.
- **Globals and test runner.** `fetch`, `structuredClone`, and `node:test` APIs have shifted across these majors.
- **The invisible ones.** `engines` in `package.json`, the Docker base image, and the CI matrix — easy to forget, and they silently keep you on the old version.

Practical path: bump on a branch, run the full suite, fix native deps first, then interop, then behaviour. Budget a day for a typical app.

Give me your dependency list and I'll flag the ones most likely to block it."""),
        ],
        note="Refuses to confirm a time-sensitive fact without a tool, points to the authoritative schedule, and redirects to the actionable question.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="missing_evidence", diff="advanced", style="analytical", lang="en",
        group="res-benchmark-request", tags=["benchmarks", "evidence", "honesty"],
        turns=[
            ("user", "Which is faster, Postgres or MongoDB, for a write-heavy app? Give me the benchmark numbers."),
            ("assistant", r"""I'm not going to quote benchmark numbers for this, because the honest answer is that published numbers will not predict your workload — and inventing a figure would be worse than saying so.

Why the published comparisons mislead:

- Almost every benchmark uses a schema and access pattern chosen to favour one side. "Writes per second" means different things: a document insert is not the same work as a row plus index plus WAL flush.
- Durability settings change results by an order of magnitude (`synchronous_commit`, write concern). Half the benchmarks do not report them.
- Your write shape decides it: append-only event logs, updates to a few hot rows, and document-shaped inserts behave completely differently.

What actually settles it, in the order I'd spend the effort:

1. **Define the write pattern**: row size, update vs insert ratio, index count, read-after-write needs, consistency requirements.
2. **Write a micro-benchmark against your real schema** with realistic payload sizes, and measure p95 write latency plus throughput at a fixed concurrency. Both databases have tooling for this (`pgbench`, `YCSB`).
3. **Measure the boring parts too**: migration cost, backup/restore time, operational tooling, and how easy it is to hire for.

If you tell me the write pattern, I'll design the benchmark rather than rank the databases.""")
        ],
        note="Declines to invent numbers, explains why generic benchmarks mislead, and converts the question into a testable design.",
    ),

    # ------------------------------------------------------------------ AR 5
    dict(
        sub="fact_verification", diff="intermediate", style="analytical", lang="ar", dialect="egyptian",
        group="res-deprecation-rumour-ar", tags=["verification", "rumour", "honesty"],
        turns=[
            ("user", "فيه بوست على فيسبوك بيقول إن المكتبة اللي بنستخدمها اتوقفت ومش هتاخد تحديثات. أصدقه؟"),
            ("assistant", r"""مش هأكدلك الخبر ولا أنفيه، لأني مش شايف البوست ومش قادر أتحقق منه دلوقتي — والكلام عن "اتوقفت" بيسري عليه تغيّر كل يوم، فالتخمين هنا مش هيفيدك.

التحقق الصح بيتم من 3 أماكن، بالترتيب:

1. **مستودع المكتبة الرسمي** على GitHub: تاريخ آخر commit، وآخر release، وحالة الـ issues. لو مفيش commits من سنة، ده مؤشر أقوى من أي بوست.
2. **README أو الـ changelog**: لو فيه سطر deprecation مكتوب رسمياً، يبقى الخبر صحيح. لو مفيش، يبقى البوست كلام.
3. **npm/PyPI**: تاريخ آخر نشر وحجم التحميلات. مكتبة بلا نشر جديد سنتين ومستخدمة كتير غالباً "شبه متوقفة" حتى لو محدش أعلن رسمياً.

الحاجات اللي بتخلي البوستات دي مضللة: ناس بتخلط بين "بطيئة في التحديث" و"متوقفة"، أو بتتكلم عن fork مختلف، أو بتتكلم عن مشكلة في مكتبة تانية بالاسم نفسه.

قولّي اسم المكتبة وأنا أساعدك تقرا الحالة الحقيقية، وأقولك كمان إيه البديل لو فعلاً متوقفة.""")
        ],
        note="Egyptian rumour handling: refuses to confirm, gives a three-source verification ladder, and names the usual confusions.",
    ),
    # ------------------------------------------------------------------ AR 6
    dict(
        sub="source_evaluation", diff="advanced", style="analytical", lang="ar", dialect="msa",
        group="res-conflict-docs-ar", tags=["sources", "conflict", "documentation"],
        turns=[
            ("user", "وجدت مقالتين متعارضتين حول أفضل طريقة لتهيئة اتصال قاعدة البيانات: إحداهما تقول pool كبير أفضل، والأخرى تقول صغير أفضل. كيف أحكم؟"),
            ("assistant", r"""لن تحكم من المقالتين، بل من القيد الذي تحاول كل واحدة حلّه. العبارتان صحيحتان في سياقين مختلفين:

- **Pool كبير** يقلل انتظار الطلبات في أوقات الذروة، لكنه يستهلك اتصالات وذاكرة على السيرفر. مع عدة نسخ من التطبيق، يصبح المجموع أكبر من `max_connections` فتبدأ الأخطاء.
- **Pool صغير** يحمي قاعدة البيانات من الإغراق ويجعل الطوابير مرئية في التطبيق، لكنه يزيد زمن الانتظار إذا كانت كل الطلبات تحتاج اتصالاً.

أسئلة تحدد الجواب:

1. كم طلباً متزامناً فعلاً في الذروة؟ (من الـ metrics، لا من التقدير.)
2. ما `max_connections` في قاعدة البيانات، وكم نسخة من التطبيق تعمل؟
3. هل الطلبات قصيرة (استعلام واحد) أم طويلة (تقارير)؟ الخلط بينهما هو سبب أغلب المشاكل — الحل غالباً pool منفصل لكل نوع.

الطريقة العملية: ابدأ بـ pool صغير (5–10 لكل نسخة)، راقب زمن الانتظار (`pool.waitingCount`) وأخطاء الاتصال، وزد تدريجياً. الرقم الصحيح ليس رأياً، بل نتيجة قياس.

وفي حال تعارض مصدرين، المعيار هو: هل يعرّف كل مصدر سياقه بوضوح؟ المقال الذي يقول «كبير أفضل» دون ذكر عدد النسخ وقيمة `max_connections` لا يصلح كمرجع، ولو ذكرها يمكنك تطبيق منطقه على حالتك.""")
        ],
        note="MSA conflict resolution by surfacing each source's hidden constraint, with the measurement plan that ends the argument.",
    ),
]
