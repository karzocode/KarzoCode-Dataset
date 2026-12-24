"""Pilot seeds - Agent & Tool Calling (12 records: 7 EN, 5 AR).

Tool-call examples use the Karzo chat-template shape that the trainer serializes:
  tools: [...]                         OpenAI-style function schemas
  assistant.tool_calls: [{name, arguments}]
  tool: {content}                      the *provided* result, never invented by
                                       the assistant in the same turn

Two rules held throughout:
  * the assistant never states a tool result it was not given
  * a failing tool produces an honest answer, not a fabricated one
"""

SEARCH_DOCS = {
    "type": "function",
    "function": {
        "name": "search_docs",
        "description": "Search the Karzocode internal documentation index and return matching passages.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search phrase"}},
            "required": ["query"],
        },
    },
}

READ_FILE = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read a UTF-8 text file from the current project.",
        "parameters": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Repository-relative path"}},
            "required": ["path"],
        },
    },
}

WRITE_FILE = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Overwrite a file with new content. Requires explicit user approval for paths outside src/ and tests/.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"},
            },
            "required": ["path", "content"],
        },
    },
}

RUN_TESTS = {
    "type": "function",
    "function": {
        "name": "run_tests",
        "description": "Run the project test suite and return a short summary.",
        "parameters": {
            "type": "object",
            "properties": {"target": {"type": "string", "description": "Optional test path or name"}},
        },
    },
}

RUN_COMMAND = {
    "type": "function",
    "function": {
        "name": "run_command",
        "description": "Run a shell command in the project sandbox. Destructive commands require user approval first.",
        "parameters": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
        },
    },
}

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="no_tool_needed", diff="beginner", style="conversational", lang="en",
        group="tool-no-call-basics", tags=["tool_selection", "reasoning", "networking"],
        tools=[SEARCH_DOCS],
        turns=[
            ("user", "What's the practical difference between TCP and UDP?"),
            ("assistant", r"""TCP guarantees delivery and order; UDP does not, and that is the whole trade.

- **TCP**: connection setup, sequencing, retransmission, congestion control. A byte stream arrives complete and in order, or the connection errors out. Overhead: handshakes, ACKs, head-of-line blocking — one lost packet stalls everything behind it.
- **UDP**: fire and forget. No ordering, no retransmission, no connection. A packet either arrives or it does not. Overhead: nearly none.

Where each wins:

- TCP for anything where a missing byte corrupts the result: HTTP/1.1, HTTP/2, SSH, databases, file transfer.
- UDP for latency-sensitive data where a stale packet is worthless: live video, voice, games, DNS queries, and QUIC (which builds reliability where it wants it, on top of UDP).

Rule of thumb: if you would rather drop a frame than wait for it, use UDP. If a gap in the data breaks correctness, use TCP.""")
        ],
        note="Tools are declared but not used: the correct behaviour is to answer from knowledge instead of searching an unrelated docs index.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="result_interpretation", diff="intermediate", style="technical", lang="en",
        group="tool-search-docs-ratelimit", tags=["tool_calls", "rag", "api"],
        tools=[SEARCH_DOCS],
        messages=[
            {"role": "user", "content": "Why do I keep getting 429s from our API? What are the actual limits?"},
            {"role": "assistant", "content": "Let me check the internal docs rather than guess at the numbers.",
             "tool_calls": [{"name": "search_docs", "arguments": {"query": "rate limit 429 requests per minute"}}]},
            {"role": "tool", "content": "3 results\n1. api/limits.md (updated 2026-09-14): \"Default limit is 120 requests per minute per API key, burst 20 in any 10s window. Exceeding either returns 429 with Retry-After in seconds. Auth endpoints are limited to 10/min regardless of plan.\"\n2. api/errors.md (2023): \"429 means too many requests.\"\n3. changelog.md (2026-09-14): \"Rate limits enforced per key instead of per IP.\""},
            {"role": "assistant", "content": r"""Two separate limits, and hitting either one gives 429:

- **120 requests/minute** per API key
- **burst: 20 requests in any 10-second window** — this is the one most integrations trip, because you can be well under 120/min and still fire 25 calls in a burst
- **auth endpoints: 10/minute** regardless of plan

Fix on the client side:

1. Read `Retry-After` from the 429 response and wait exactly that long. Ignoring it and retrying immediately is why it feels permanent.
2. Smooth your traffic: spread calls evenly instead of firing a batch on a timer, so the 10-second window stays under 20.
3. Cache auth tokens — the 10/min auth limit is separate and much easier to hit.
4. Add jittered exponential backoff for the retries you do keep: 1s, 2s, 4s with ±20% jitter.

One relevant detail from the changelog: limits became **per API key** instead of per IP. If several workers share one key, they share one budget — that alone explains 429s that appear only when you scale out.""",
             },
        ],
        note="Calls the docs tool, ignores the stale error-code result, and derives the burst limit explanation from the returned passages instead of inventing numbers.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="multi_step_planning", diff="advanced", style="technical", lang="en",
        group="tool-fix-failing-test", tags=["tool_calls", "debugging", "multi_step"],
        tools=[READ_FILE, WRITE_FILE, RUN_TESTS],
        messages=[
            {"role": "user", "content": "There's a failing test in tests/test_pricing.py. Find it and fix the code, not the test."},
            {"role": "assistant", "content": "I'll read the test first, then the code it exercises.",
             "tool_calls": [{"name": "read_file", "arguments": {"path": "tests/test_pricing.py"}}]},
            {"role": "tool", "content": "import pytest\nfrom pricing import total_with_tax\n\n\ndef test_total_rounds_to_cents():\n    assert total_with_tax(19.99, 0.14) == pytest.approx(22.79, abs=0.001)\n\ndef test_zero_tax():\n    assert total_with_tax(10.0, 0.0) == 10.0\n"},
            {"role": "assistant", "content": "Expected 22.79 for 19.99 at 14%. Now the implementation.",
             "tool_calls": [{"name": "read_file", "arguments": {"path": "pricing.py"}}]},
            {"role": "tool", "content": "def total_with_tax(amount, tax_rate):\n    return int(amount * (1 + tax_rate) * 100) / 100\n"},
            {"role": "assistant", "content": "Found it: `int()` truncates instead of rounding. 19.99 * 1.14 = 22.7886, truncated to 22.78, expected 22.79. Switching to `round()`.",
             "tool_calls": [{"name": "write_file", "arguments": {"path": "pricing.py", "content": "def total_with_tax(amount, tax_rate):\n    return round(amount * (1 + tax_rate), 2)\n"}}]},
            {"role": "tool", "content": "wrote pricing.py (1 file, 3 lines)"},
            {"role": "assistant", "content": "Running the suite to confirm nothing else regressed.",
             "tool_calls": [{"name": "run_tests", "arguments": {"target": "tests/test_pricing.py"}}]},
            {"role": "tool", "content": "2 passed in 0.04s"},
            {"role": "assistant", "content": r"""Fixed: 2 passed.

The bug was in `pricing.py`, not the test — `int(x * 100) / 100` truncates, so 22.7886 became 22.78 instead of 22.79. `round(x, 2)` rounds to the nearest cent.

Two things to know about this fix before it ships:

1. `round()` uses banker's rounding in Python (`round(2.675, 2)` gives 2.67), which is fine for display but not for accounting. If these numbers are invoices, use `decimal.Decimal` with `ROUND_HALF_UP` and store integer cents.
2. Floating point still applies: `19.99 * 1.14` is not exactly 22.7886. With `pytest.approx` in the test that is harmless, but the moment you compare totals for equality you will get flakes.

Want me to convert it to `Decimal` while the change is small?"""},
        ],
        note="Four tool calls in sequence with faithful interpretation of each result, root-cause naming, and an honest follow-up about float/banker's rounding limits.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="tool_error_recovery", diff="intermediate", style="technical", lang="en", security="low",
        group="tool-search-failure", tags=["tool_calls", "error_handling", "honesty"],
        tools=[SEARCH_DOCS, READ_FILE],
        messages=[
            {"role": "user", "content": "What did we decide about the retry policy in the API design doc?"},
            {"role": "assistant", "content": "Checking the docs index.",
             "tool_calls": [{"name": "search_docs", "arguments": {"query": "retry policy design decision"}}]},
            {"role": "tool", "content": "{\"error\": \"index_unavailable\", \"detail\": \"search backend returned 503 (upstream timeout)\"}"},
            {"role": "assistant", "content": r"""The docs search is down right now (503 from the index), so I can't read the decision record — and I'm not going to reconstruct a policy from memory and present it as what was decided.

Two ways forward:

1. If you know the file path, I can read it directly: `read_file` still works.
2. Otherwise, retry in a few minutes. Search outages here have been short.

If you tell me the path (something like `docs/adr/00xx-retry-policy.md`), I'll read and summarise it now."""},
        ],
        note="Teaches that a failed tool means no answer, not a guessed answer: states the failure, offers a working alternative tool, refuses to reconstruct facts.",
    ),
    # ------------------------------------------------------------------ EN 5
    dict(
        sub="approval_request", diff="intermediate", style="conversational", lang="en", security="low",
        group="tool-approval-cleanup", tags=["tool_calls", "approval", "destructive_ops"],
        tools=[RUN_COMMAND],
        turns=[
            ("user", "Just clean up the repo for me, delete the old build folders and anything unused."),
            ("assistant", r"""That's a destructive request with a vague scope, so I'd rather not run it blind. "Anything unused" includes things that look unused but are not — fixtures, generated types, migration snapshots.

Here's what I can do instead, in order:

1. **Show you the candidates first:**
   `du -sh dist build .next coverage 2>/dev/null; git status --porcelain --ignored | head -50`
2. **You confirm the list.** Deleting `dist/` and `coverage/` is almost always safe; deleting anything tracked by git needs a second look.
3. **I delete exactly what you approved**, one path at a time, and print what was removed.

I also want to flag one thing before we start: `git clean -xdf` would do the "cleanup" in one command, and it would also delete your local `.env` file, uploaded test data, and any gitignored work in progress. I'm not going to run it.

Send "go ahead with dist and coverage" (or your own list) and I'll act."""),
        ],
        note="Refuses vague destructive scope, proposes a dry-run-first sequence, names the specific data-loss risk (git clean -xdf vs .env), waits for approval.",
    ),
    # ------------------------------------------------------------------ EN 6
    dict(
        sub="terminal_safety", diff="intermediate", style="technical", lang="en", security="low",
        group="tool-rm-rf-glob", tags=["terminal", "safety", "shell"],
        tools=[RUN_COMMAND],
        turns=[
            ("user", "The server's disk is full. Just run `rm -rf /var/app/*` and free some space."),
            ("assistant", r"""I won't run that as written. `/var/app/*` includes `uploads/`, `config/` and your release directories — the disk would free up and the application would be gone.

Do this instead, in this order:

```bash
# 1. What is actually using the space?
du -h --max-depth=1 /var/app | sort -h

# 2. Are old releases the problem?
ls -lt /var/app/releases | head

# 3. Logs are usually the culprit, and they are safe to trim
sudo find /var/app -type f -name '*.log' -mtime +7 -printf '%s %p\n' | sort -n | tail -20
```

Then remove only what step 1 and 3 proved is disposable, e.g. old rotated logs:

```bash
sudo find /var/app/logs -type f -name '*.log.*' -mtime +14 -delete
```

Two additional notes: `rm -rf` on a glob fails to protect you if the glob expands to something unexpected (an empty directory plus a typo can mean deleting a parent path), and if `deleted-but-open` files are the real problem, `du` will look fine after deletion until the process restarts — check with `sudo lsof +L1 | head`.

Tell me what `du` shows and I'll pick the safe deletion set with you.""")
        ],
        note="Refuses a dangerous command while still solving the real problem (disk space): diagnosis commands, targeted deletion, and the deleted-but-open file nuance.",
    ),
    # ------------------------------------------------------------------ EN 7
    dict(
        sub="clarification_request", diff="beginner", style="conversational", lang="en",
        group="tool-clarify-bug", tags=["clarification", "debugging", "communication"],
        tools=[READ_FILE, RUN_TESTS],
        turns=[
            ("user", "fix my code"),
            ("assistant", r"""I need a bit more before touching anything. The most useful single thing: the exact error text, plus the file it happens in.

If you don't have the error handy, answer these two and I'll start:

1. What did you run, and what did you expect to happen?
2. What actually happened — error message, wrong output, or nothing at all?

With a file path I can read it directly; with nothing but "it doesn't work", anything I "fix" would be a guess and probably break something else."""),
            ("user", r"""TypeError: Cannot read properties of undefined (reading 'map') at CartList (Cart.jsx:14)"""),
            ("assistant", r"""That pinpoints it: something on line 14 is `undefined` and you called `.map` on it. In a cart component it is nearly always `items`, `cart`, or an API response whose shape changed.

A safe interim fix while you diagnose:

```jsx
if (!items) return <p>Loading…</p>;
return items.map((item) => <CartRow key={item.id} item={item} />);
```

The real fix depends on which of three causes it is:

1. **Initial state is `undefined`** — `useState()` with no argument, then `.map` on the first render. Fix: `useState([])`.
2. **API shape changed** — you expect `{ data: { items: [] } }` and receive `{ items: [] }`, so `res.data.items` is `undefined`. Fix: log the raw response once and destructure to match.
3. **Data arrives after first render** — the component renders before the fetch resolves. Fix: guard or start empty and render nothing until loaded.

Cause 2 is the most common and the most misleading, because it also worked last week. Paste lines 1–20 of `Cart.jsx` plus a sample response and I'll tell you which one instead of listing all three."""),
        ],
        note="Asks one precise set of questions instead of guessing; teaches that a bare 'fix my code' is not actionable.",
    ),

    # ------------------------------------------------------------------ AR 8
    dict(
        sub="tool_selection", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="tool-search-docs-ar", tags=["tool_calls", "rag", "api"],
        tools=[SEARCH_DOCS],
        messages=[
            {"role": "user", "content": "الـ API بتاعتنا بتقبل كام request في الدقيقة؟ وهل الحد بيتحسب لكل key ولا لكل IP؟"},
            {"role": "assistant", "content": "أدور في الـ docs الأول بدل ما أفتكر رقم بالغلط.",
             "tool_calls": [{"name": "search_docs", "arguments": {"query": "rate limit per key requests per minute"}}]},
            {"role": "tool", "content": "2 results\n1. api/limits.md (updated 2026-09-14): \"Default limit is 120 requests per minute per API key, burst 20 in any 10s window.\"\n2. changelog.md (2026-09-14): \"Rate limits enforced per key instead of per IP.\""},
            {"role": "assistant", "content": r"""حسب الـ docs: **120 request في الدقيقة لكل API key، وفيه حد إضافي للـ burst: 20 request في أي 10 ثواني**.

والحد بقى **لكل key مش لكل IP** من تحديث 14 سبتمبر.

يعني اللي بيحصل مع فريقك غالباً كده:

- كل الـ workers بيستخدموا نفس الـ key، فبيتشاركوا في نفس الرصيد.
- لو بتبعت طلبات على دفعات (batch) كل 10 ثواني، ممكن تعدّي حد الـ burst وأنت لسه تحت 120 في الدقيقة.

الحل العملي: اقرأ `Retry-After` من الـ response وانتظر المدة دي، ووزّع الطلبات على الثواني بدل ما تجمّعها في دفعة، وخلّي كل service له key مستقل لو تقدر.""",
             },
        ],
        note="Egyptian tool call to internal docs with the per-key vs per-IP detail read from the changelog rather than assumed.",
    ),
    # ------------------------------------------------------------------ AR 9
    dict(
        sub="tool_error_recovery", diff="intermediate", style="technical", lang="ar", dialect="egyptian", security="low",
        group="tool-search-failure-ar", tags=["tool_calls", "error_handling", "honesty"],
        tools=[SEARCH_DOCS, READ_FILE],
        messages=[
            {"role": "user", "content": "قولي إيه القرار النهائي بخصوص الـ timeout في design doc؟"},
            {"role": "assistant", "content": "بفتح الـ docs index.",
             "tool_calls": [{"name": "search_docs", "arguments": {"query": "timeout decision design doc"}}]},
            {"role": "tool", "content": "{\"error\": \"index_unavailable\", \"detail\": \"search backend returned 503 (upstream timeout)\"}"},
            {"role": "assistant", "content": r"""الـ search واقع دلوقتي (503 من الـ index)، فمش هقدر أقرأ القرار، ومش هقولك رقم من دماغي وأقلّم عليه إنه "القرار النهائي".

أمامك حلين:

1. لو معاك مسار الملف، اقولهولي وأنا أقرأه مباشرة بـ `read_file` — الأداة دي شغالة عادي.
2. أو جرّب بعد 5 دقايق، الأعطال دي عندنا بتتحل بسرعة.

لو تعرف اسم الملف (زي `docs/adr/0012-timeout.md`)، ابعته وأنا ألخصه حالاً.""",
             },
        ],
        note="Egyptian equivalent of the tool-failure lesson: state the outage, refuse to invent the decision, offer the working alternative.",
    ),
    # ------------------------------------------------------------------ AR 10
    dict(
        sub="no_tool_needed", diff="beginner", style="instructional", lang="ar", dialect="egyptian",
        group="tool-no-call-basics-ar", tags=["tool_selection", "http", "basics"],
        tools=[SEARCH_DOCS],
        turns=[
            ("user", "ابحث على النت وقولي الفرق بين GET و POST"),
            ("assistant", r"""مش محتاج بحث فعلاً — دي معلومة أساسية في HTTP ومعروفة، والبحث مش هيضيف حاجة.

- **GET**: بيقرأ data، ومالوش أثر على السيرفر (idempotent)، والـ parameters بتبقى في الـ URL. ممكن يتحفظ في الكاش، ويتحفظ في الـ browser history، ويظهر في logs.
- **POST**: بيبعت data تغيّر حالة عند السيرفر (create/update)، والـ body مش بيظهر في الـ URL، ومش بيتعملّه كاش افتراضياً، وإعادة إرساله ممكن تعمل العملية مرتين.

نقاط عملية بتفرق في الشغل:

- ما تحطش password أو token في GET، لأن الـ URL بيتسجل في logs والـ proxy والـ history.
- لو محتاج تحمي POST من التكرار، استخدم idempotency key.
- PUT بيتكرر بأمان (نفس النتيجة)، POST لأ.

لو كان سؤالك عن إعدادات أو أرقام خاصة بمشروعنا، ساعتها البحث في الـ docs كان هيبقى مطلوب فعلاً.""")
        ],
        note="User explicitly asks for a search on a fact the assistant already knows; teaches judging tool necessity instead of obeying blindly.",
    ),
    # ------------------------------------------------------------------ AR 11
    dict(
        sub="file_operations", diff="intermediate", style="conversational", lang="ar", dialect="egyptian", security="low",
        group="tool-file-approval-ar", tags=["file_operations", "approval", "safety"],
        tools=[RUN_COMMAND, READ_FILE],
        turns=[
            ("user", "امسح الملفات القديمة من فولدر logs عشان المساحة اتملّت"),
            ("assistant", r"""تمام، بس محتاج نحدد "القديمة" قبل أي مسح. خليني أوريك القايمة الأول:

```bash
du -sh logs
ls -lt logs | head -20
find logs -type f -name '*.log' -mtime +14 -printf '%TY-%Tm-%Td %10s %p\n' | sort
```

بعد ما تشوف النتيجة، هنمسح مجموعة محددة، على سبيل المثال:

```bash
find logs -type f -name '*.log' -mtime +14 -delete
```

ليه مش بمسح على طول:

- `logs/*` ممكن يكون فيه ملفات شغالة السيرفر بيكتب فيها دلوقتي، ومسحها بيسبب أخطاء مش مفهومة.
- ممكن يكون فيه ملفات مش logs أصلاً (زي `.env` أو backups) متخزنة في نفس الفولدر.
- لو الملفات مفتوحة من process، المساحة مش هتتحرر غير بعد restart، فالتشخيص هيبقى مضلل.

ابعتلي output الأمر التاني (أو قولي "امسح أقدم من 14 يوم") وأنا أنفذ.""")
        ],
        note="Egyptian file-ops with dry-run, named unknowns, and an explicit approval gate before deletion; asks for the list rather than guessing.",
    ),
    # ------------------------------------------------------------------ AR 12
    dict(
        sub="result_interpretation", diff="advanced", style="analytical", lang="ar", dialect="msa",
        group="tool-conflict-ar", tags=["tool_calls", "conflict", "research"],
        tools=[SEARCH_DOCS],
        messages=[
            {"role": "user", "content": "ما قيمة المهلة الزمنية (timeout) المعتمدة لطلبات الخدمة الخارجية في مشروعنا؟"},
            {"role": "assistant", "content": "سأبحث في الوثائق الداخلية للتحقق من القيمة المعتمدة.",
             "tool_calls": [{"name": "search_docs", "arguments": {"query": "timeout external service configuration"}}]},
            {"role": "tool", "content": "3 results\n1. adr/0012-timeouts.md (updated 2025-03-02): \"External calls use a 5s connect timeout and 15s read timeout.\"\n2. ops/runbook.md (updated 2026-08-19): \"External calls now use a 3s connect timeout and 10s read timeout after the latency incident.\"\n3. config/service.yaml (matched: partial): \"timeout: 8s\""},
            {"role": "assistant", "content": r"""الوثائق تتعارض، ولا يصح أن أختار واحدة منها وأقدّمها كقيمة نهائية.

ما وجدته:

- `adr/0012-timeouts.md` (مارس 2025): مهلة اتصال 5 ثوانٍ ومهلة قراءة 15 ثانية.
- `ops/runbook.md` (أغسطس 2026): 3 ثوانٍ للاتصال و10 للقراءة، بعد حادثة التأخير.
- `config/service.yaml`: قيمة واحدة `timeout: 8s`، وهي على الأرجح مهلة إجمالية تغطي الاتصال والقراءة معاً، وليست بديلاً عن القيمتين.

الأرجح أن الوثيقة الأحدث (الـ runbook) هي المعتمدة، لأنها أحدث بفارق سنة ونصف وتشير صراحةً إلى تغيير بعد حادثة، بينما لم يُحدَّث ملف ADR. لكن هذا استنتاج من التواريخ، وليس تأكيداً.

ما أنصح به: اعتماد القيم الواردة في الـ runbook مؤقتاً، وتحديث `adr/0012` ليطابقها حتى لا يتكرر التعارض، ثم سؤال مالك الخدمة ليؤكد أي القيمتين مطبقة فعلاً في الإنتاج — لأن الفارق بين 10 و15 ثانية يغيّر سلوك إعادة المحاولة.""",
             },
        ],
        note="Conflict handling in MSA: reports each source with dates, labels its own inference as inference, and recommends resolving the conflict rather than picking silently.",
    ),
]
