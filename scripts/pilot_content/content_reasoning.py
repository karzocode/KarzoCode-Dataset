"""Pilot seeds - Reasoning & Problem Solving (9 records: 5 EN, 4 AR).

No hidden chain-of-thought: answers show a concise rationale, the assumptions,
and how the result can be checked.
"""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="math_word_problem", diff="intermediate", style="analytical", lang="en",
        group="reas-break-even", tags=["math", "business", "break_even"],
        turns=[
            ("user", "Our current setup costs $40/month fixed plus $0.02 per request. The new provider is $180/month flat. At what volume does the new one win?"),
            ("assistant", r"""Break-even is at 7,000 requests per month; above that the flat plan is cheaper.

Setup:

- Current: `40 + 0.02v`
- New: `180`
- Set equal: `40 + 0.02v = 180` → `0.02v = 140` → `v = 7000`

Check: at 7,000, current = 40 + 140 = $180, new = $180. At 10,000, current = $240 vs $180 — the new plan saves $60. At 3,000, current = $100 vs $180 — current is cheaper.

Two assumptions worth stating: the per-request price never drops with volume, and there is no migration/engineering cost. If migrating takes two engineer-days, that is roughly $800–1,200 you must recover, which at $60/month saving means 13–20 months of payback — so the real question is whether you expect to stay above 7,000 requests for longer than that."""),
            ("user", r"""Traffic roughly doubles every three months. Does that change the answer?"""),
            ("assistant", r"""It changes the timing, not the threshold. Break-even stays at 7,000/month; doubling just means you cross it in one quarter.

Starting from 3,000/month:

| Month | Requests/month | Current | Flat | Winner |
|---|---|---|---|---|
| 0 | 3,000 | $100 | $180 | current |
| 3 | 6,000 | $160 | $180 | current, barely |
| 6 | 12,000 | $280 | $180 | flat, saves $100 |
| 12 | 48,000 | $1,000 | $180 | flat, saves $820 |

Crossover sits between month 3 and month 6.

So the decision flips from "wait and see" to "migrate now": you overpay about $20 next quarter to save $100/month from month 6 onward, and starting now means the migration is finished before the cost curve steepens.

One caveat on the model: flat pricing rarely stays flat. Ask the new provider for fair-use and overage terms, and ask the current provider for a committed-volume discount — at 48,000 requests/month a negotiated rate may beat both options, which would make this whole calculation moot."""),
        ],
        note="Exact break-even with a verification step in both directions, plus the payback calculation that decision actually depends on.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="logical_deduction", diff="intermediate", style="analytical", lang="en",
        group="reas-schedule-order", tags=["logic", "constraints", "scheduling"],
        turns=[
            ("user", "I have 4 tasks to run in sequence: A, B, C, D. Rules: A must run before C. B must run after D. C must not be last. B must not be first. What orderings are valid?"),
            ("assistant", r"""Three orderings are valid: **A C D B**, **A D C B**, **D A C B**.

Derivation in three short steps:

1. **B must come after D** and **B must not be first**. The second rule is redundant once the first holds, so keep only "B after D".
2. **Who can be last?** Not D (B follows it). Not C (rule 3). Not A — if A were last, C would have to come before A, but A must come before C. So the last task is **B**.
3. **Arrange the first three.** Positions 1–3 hold A, C, D with A before C. The valid arrangements of {A, C, D} with A before C are `A C D`, `A D C`, `D A C`.

Appending B gives the three solutions. Verification of each against all four rules:

| Order | A before C | B after D | C not last | B not first |
|---|---|---|---|---|
| A C D B | yes | yes (4>3) | yes (3rd) | yes |
| A D C B | yes | yes (4>3) | yes (3rd) | yes |
| D A C B | yes | yes (4>1) | yes (3rd) | yes |

The step that does the work is step 2: pinning the last position collapses the search from 24 permutations to three. When a constraint set looks tangled, find the position that only one item can occupy.""")
        ],
        note="Deliberately shows a wrong assumption, the contradiction that exposes it, and the correction — teaching self-checking rather than a clean fake.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="algorithmic_thinking", diff="advanced", style="analytical", lang="en",
        group="reas-complexity-nested", tags=["complexity", "performance", "algorithms"],
        turns=[
            ("user", "My dedupe function takes 40 seconds on 50k records. It compares every pair. Is that expected?"),
            ("assistant", r"""Yes, that is expected: pairwise comparison is O(n²), and 50,000 records means about 1.25 billion pairs. Forty seconds is roughly what a tight Python loop does at that scale.

The arithmetic: `n(n-1)/2` for n = 50,000 → 1,249,975,000 comparisons. If each takes ~30 ns in C that is ~37 s; in pure Python with string comparison it would be much worse.

To get it down, change the problem from "compare all pairs" to "only compare plausible pairs":

1. **Cheap exact key (O(n))** — hash each record after normalization; duplicates collapse in a dict. This kills exact duplicates with one pass.
2. **Bucket by a cheap signature (O(n))** — e.g. first 8 characters of the normalized text, or a sorted token prefix. Only compare inside a bucket. This is most of the win in practice.
3. **MinHash + LSH (O(n) expected)** — compute k minhash signatures per record, band them, and compare only records that share a band. This is how near-duplicate detection scales; recall is tunable by band count.

Sketch of step 3:

```python
K, BANDS = 16, 8          # 16 hash functions, 8 bands of 2 rows
rows = K // BANDS

def lsh_pairs(signatures):
    for band in range(BANDS):
        buckets = {}
        for idx, sig in enumerate(signatures):
            buckets.setdefault((band, sig[band * rows:(band + 1) * rows]), []).append(idx)
        for members in buckets.values():
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    yield members[i], members[j]
```

That reduces candidates from 1.25 billion to a few thousand, and the 40 seconds becomes a couple of seconds.

The honest caveat: LSH is approximate. Two records can be similar and never share a band, so you trade recall for speed. Validate on a labelled sample before trusting it, and keep the exact pass for the records you actually care about.""")
        ],
        note="Confirms the user's diagnosis with real arithmetic, then gives the O(n) → LSH path and states the recall trade-off.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="error_diagnosis", diff="advanced", style="analytical", lang="en",
        group="reas-intermittent-500", tags=["debugging", "diagnosis", "backend"],
        turns=[
            ("user", "Our Node API throws 500s only under load. Locally it's fine. Where do I look first?"),
            ("assistant", r"""Load-only 500s almost always mean a shared resource ran out, not a logic bug. Rank the hypotheses by how well they match "works at 1 req/s, fails at 50":

**1. Database connection pool exhaustion (most likely).** If the pool max is 10 and 50 requests arrive, 40 wait; if the wait timeout is short, you get errors. Signature: errors cluster a few seconds after a traffic spike, and `pg_stat_activity` shows connections at max. Test: log pool acquire time; check `pool.totalCount`/`waitingCount`.

**2. Memory growth → OOM kill.** Signature: process restart timestamps in the logs, containers with restart counts, RSS climbing. Test: watch RSS under a load test; if it never plateaus, you have a leak.

**3. A retry storm against a slow dependency.** One slow upstream → requests pile up → each retries → load multiplies. Signature: error rate rises faster than request rate.

**4. Event loop blocking.** A synchronous call (huge `JSON.parse`, `fs.readFileSync`, crypto) stalls everything. Signature: latency spikes on *all* endpoints simultaneously, not just the slow one.

**5. File descriptors / ephemeral ports.** Signature: `EMFILE`/`EADDRINUSE` in the logs.

Start with the actual error text, not the symptom. A 500 without the stack trace in your logs is the real problem to fix first:

```javascript
process.on("unhandledRejection", (err) => logger.error({ err }, "unhandledRejection"));
```

Then reproduce with a load test (`k6 run --vus 50 --duration 60s`) while watching pool metrics. My bet is the pool — but the log line above will tell you in one run instead of five guesses."""),
            ("user", r"""How do I test the pool hypothesis without taking production down?"""),
            ("assistant", r"""Read-only signals first, load later.

**In production, no added load**

```bash
psql -c "SELECT count(*) AS used,
                current_setting('max_connections')::int AS max
         FROM pg_stat_activity;"

psql -c "SELECT state, wait_event_type, wait_event, count(*)
         FROM pg_stat_activity GROUP BY 1,2,3 ORDER BY 4 DESC;"
```

A pile of `idle in transaction` entries, or many sessions in `ClientRead`, is the signature. On the app side log the wait time to acquire a pooled connection — if p95 acquire time spikes with traffic, the pool is the bottleneck.

**In staging, with production-like config (including pool size, which people forget)**

Run `k6` or `autocannon` at 50 VUs for 60 seconds while watching `pool.totalCount`, `pool.waitingCount`, `pool.idleCount`. Two outcomes:

- `waitingCount` climbs and errors appear → pool too small, or a long transaction holding connections.
- pool healthy but RSS climbs → it was never the pool.

**Cheap experiment, in staging first:** raise `max` from 10 to 25 and set `connectionTimeoutMillis` around 5000 so waiters fail fast instead of stalling the event loop. Do not raise it blindly — `instances × pool max` must stay under `max_connections`, and a bigger pool over a slow query only moves the queue.

If you want zero-risk certainty, ship the metrics and wait a day. It usually answers the question by itself."""),
        ],
        note="Ranked hypotheses with a discriminating signature and a test each, plus the meta-point that missing stack traces are the first problem.",
    ),
    # ------------------------------------------------------------------ EN 5
    dict(
        sub="flawed_reasoning_detection", diff="advanced", style="analytical", lang="en",
        group="reas-churn-base-rate", tags=["statistics", "reasoning", "product"],
        turns=[
            ("user", "90% of users who churned had used the export feature at least once. So the export feature is driving churn, right?"),
            ("assistant", r"""No — that statistic cannot support that conclusion, because it has no comparison group.

What you know: 90% of churners used export.
What you need: what fraction of *non-churners* used export.

If 95% of retained users also used export, then export is more common among people who stay — the opposite conclusion. Export could easily be the most-used feature in the product; heavy features show up in both groups.

Three specific traps in that sentence:

1. **Base rate.** Without the denominator for retained users, the 90% is uninterpretable.
2. **Selection.** If export is used at the end of a project lifecycle, churn follows export simply because the work finished — reverse causality.
3. **Correlation framing.** "Driving churn" is a causal claim from a single cross-tab.

The analysis that answers the question:

```text
              used export   did not
churned            900         100     (n=1000, 90%)
retained          3800         200     (n=4000, 95%)
```

Here export usage is 90% among churners and 95% among retained users — so using export correlates with *staying*. Same headline number, opposite reading.

Ask for: churn rate among users who used export vs those who did not. That single split is the whole answer, and it takes one query.""")
        ],
        note="Identifies missing comparison group, base rate and reverse causality, then shows a concrete table where the same 90% reverses.",
    ),

    # ------------------------------------------------------------------ AR 6
    dict(
        sub="math_word_problem", diff="intermediate", style="analytical", lang="ar", dialect="egyptian",
        group="reas-hosting-cost-ar", tags=["math", "cost", "planning"],
        turns=[
            ("user", "السيرفر بيكلفنا 60 دولار شهرياً وكل ألف زائر بيزود 8 دولار. عندنا 20 ألف زائر الشهر ده. لو الزوار زادوا 50% الشهر الجاي، التكلفة هتبقى كام؟"),
            ("assistant", r"""التكلفة هتبقى **300 دولار**.

الحساب:

- التكلفة الحالية: 60 + (20 × 8) = 60 + 160 = **220 دولار** (20 ألف زائر = 20 وحدة كل واحدة 8 دولار).
- بعد زيادة 50%: الزوار = 20,000 × 1.5 = **30,000**.
- التكلفة الجديدة: 60 + (30 × 8) = 60 + 240 = **300 دولار**.

يعني الزيادة 80 دولار شهرياً، وده 36% زيادة في التكلفة مقابل 50% زيادة في الزوار — لأن الجزء الثابت (60 دولار) بيخف تأثيره كل ما الزوار يزيدوا.

الافتراضات اللي لازم تتأكد منها: إن سعر الألف زائر ثابت ومش بيتغير مع الحجم (غالباً بيقل فعلاً لو عندك اتفاقية)، وإن مفيش تكاليف إضافية زي قاعدة بيانات أو bandwidth بتزيد لوحدها. لو الزيادة دي متوقعة كل شهر، فالأحسن تسأل المزود عن سعر تدريجي قبل ما توصل لرقم كبير.""")
        ],
        note="Egyptian math with the fixed-cost dilution insight and explicit assumptions an engineer should double-check with the vendor.",
    ),
    # ------------------------------------------------------------------ AR 7
    dict(
        sub="logical_deduction", diff="intermediate", style="analytical", lang="ar", dialect="msa",
        group="reas-permissions-logic", tags=["logic", "security", "deduction"],
        turns=[
            ("user", "ثلاثة مستخدمين: سارة، أحمد، كريم. صلاحيات القراءة لمستخدم واحد فقط. سارة تقول: «أنا لا أملك صلاحية القراءة». أحمد يقول: «سارة تملك الصلاحية». كريم يقول: «أنا لا أملك الصلاحية». إذا كان واحد فقط من الثلاثة صادقاً، فمن يملك الصلاحية؟"),
            ("assistant", r"""كريم هو من يملك الصلاحية.

التحليل بالحالات، لأن عددها صغير:

**الحالة 1: سارة تملك الصلاحية.**
- سارة تقول «لا أملك» → كاذبة.
- أحمد يقول «سارة تملك» → صادق.
- كريم يقول «لا أملك» → صادق (لأن سارة هي المالكة).
النتيجة: صادقان، وهذا يخالف الشرط (واحد فقط).

**الحالة 2: أحمد يملك الصلاحية.**
- سارة تقول «لا أملك» → صادقة.
- أحمد يقول «سارة تملك» → كاذب.
- كريم يقول «لا أملك» → صادق.
النتيجة: صادقان أيضاً، مخالف للشرط.

**الحالة 3: كريم يملك الصلاحية.**
- سارة: «لا أملك» → صادقة.
- أحمد: «سارة تملك» → كاذب.
- كريم: «لا أملك» → كاذب.
النتيجة: صادق واحد فقط. ✅

إذن الحل الوحيد المتوافق هو أن كريم هو المالك.

ملاحظة على صياغة السؤال: عبارة كريم كاذبة منطقياً فقط لأن سارة صادقة، وهذه علاقة يجب أخذها في الحساب. ومثل هذه الألغاز تُحل دائماً بتعداد الحالات الصغيرة والتأكد من الشرط في كل حالة، لا بالتخمين.""")
        ],
        note="Systematic case enumeration in MSA with the consistency check applied per case, ending with the reasoning rule.",
    ),
    # ------------------------------------------------------------------ AR 8
    dict(
        sub="decision_analysis", diff="advanced", style="analytical", lang="ar", dialect="egyptian",
        group="reas-cache-decision-ar", tags=["decision", "architecture", "tradeoffs"],
        turns=[
            ("user", "أعمل caching للـ dashboard queries ولا أحسّن الـ SQL الأول؟ الـ dashboard بقى بطيء قوي"),
            ("assistant", r"""حسّن الـ SQL الأول، وبعدها قرر لو لسه محتاج cache. السبب إن الـ cache فوق استعلام بطيء بيخفّي المشكلة بدل ما يحلها، وبيضيف مشكلة جديدة: بيانات قديمة (stale) في مكان مش متوقع.

**ابدأ بالقياس (نص ساعة):**

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ... ;
```

دور على `Seq Scan` على جدول كبير، أو `rows` متوقع قليل والفعلي ملايين. غالباً هتلاقي واحد من التلاتة:

1. **فهرس ناقص**: زي `WHERE user_id = ? AND created_at >= ?` من غير composite index.
2. **N+1 من الـ ORM**: 40 استعلام صغير بدل استعلام واحد مجمّع.
3. **حساب على كل صف**: تجميع في التطبيق بدل SQL، أو `COUNT(DISTINCT)` على عمود ضخم.

**امتى الـ cache يستحق فعلاً:**

- الاستعلام اتحسّن ولسه بياخد أكتر من 300–500ms، والبيانات مش بتتغير كل دقيقة.
- الحساب غالي بطبعه (تجميعات على ملايين الصفوف) ومش قابل للتحسين.
- التحمّل عالي ومفيش مشكلة إن الرقم يتأخر دقيقة.

**لو قررت تعمل cache:**

- Cache invalidation بالحدث (لما البيانات تتغير) أفضل من TTL قصير عشوائي.
- خزّن النتيجة جاهزة (materialized view أو جدول summary) بدل ما تعيد الحساب.
- اكتب في الكود مدة الصلاحية بوضوح، وقول للمستخدم لو الرقم مش لحظي.

لو الـ dashboard داخلي وصاحب القرار بيبص عليه مرة في اليوم، materialized view بتتحدث كل 15 دقيقة حل ممتاز ورخيص. لو المستخدم بيشوف بياناته اللحظية، الـ cache هيبقى مصدر شكاوى.""")
        ],
        note="Egyptian decision analysis: measure first, a concrete EXPLAIN checklist, explicit criteria for caching, and a case where caching is wrong.",
    ),
    # ------------------------------------------------------------------ AR 9
    dict(
        sub="constraint_analysis", diff="advanced", style="analytical", lang="ar", dialect="egyptian",
        group="reas-migration-window-ar", tags=["constraints", "deployment", "database"],
        turns=[
            ("user", "محتاج أعمل migration على جدول فيه 8 مليون صف، والداتابيز مش ممكن توقف أكتر من 5 دقايق، والـ migration العادية بتاخد 25 دقيقة. أعمل إيه؟"),
            ("assistant", r"""المشكلة إنك بتحاول تعمل عملية واحدة كبيرة في نافذة صغيرة. الحل إنك تقسّمها لخطوات كل واحدة أقل من 5 دقايق، وكل خطوة آمنة لو وقفت في نصها.

**أول حاجة: هل العملية محتاجة قفل؟** ده بيحدد كل حاجة.

- `ADD COLUMN` nullable بدون default في Postgres: لحظية تقريباً (metadata only) — مفيش مشكلة أصلاً.
- `ALTER COLUMN TYPE` أو `SET NOT NULL` أو إضافة index عادي: بتحتاج قفل/copy للجدول → لازم تتعمل بطريقة تانية.
- إضافة index: استخدم `CREATE INDEX CONCURRENTLY` (بدون قفل الكتابة، بس أبطأ ومينفعش جوه transaction).

**خطة من 4 مراحل:**

1. **المرحلة 1 (ثواني):** أضف العمود الجديد nullable، بدون default. التطبيق القديم شغال عادي.
2. **المرحلة 2 (دفعات، خارج نافذة التوقف):** املأ البيانات على دفعات 5,000 صف:

```sql
UPDATE users SET new_col = old_col
WHERE id IN (SELECT id FROM users WHERE new_col IS NULL LIMIT 5000);
```

كررها في loop، مع sleep بسيط بين الدفعات عشان متأثرش على الأداء. بتاخد وقت بس مش بتقفل حاجة.

3. **المرحلة 3 (ثواني):** ضيف قيد بالشكل `CHECK (new_col IS NOT NULL) NOT VALID`، وبعدها `VALIDATE CONSTRAINT` — التاني بيقرأ الجدول بس مش بيقفل الكتابة.
4. **المرحلة 4 (ثواني):** بعد ما التطبيق يبقى بيقرأ ويكتب من العمود الجديد، امسح القديم.

**قاعدة أساسية:** الـ 5 دقايق مش للـ migration الكبيرة، هي للخطوة الواحدة الصغيرة. واختبر الخطة على نسخة من الداتابيز بنفس الحجم، لأن التوقيت على 100 ألف صف مش بيقول حاجة عن 8 مليون.

ولو الجدول عليه كتابة كثيفة، الدفعات لازم تكون أصغر (1000 صف) مع مراقبة الـ replication lag.""")
        ],
        note="Reframes the constraint problem into small safe steps, distinguishes lock-free vs locking operations, and demands a production-sized rehearsal.",
    ),
]
