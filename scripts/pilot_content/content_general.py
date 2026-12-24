"""Pilot seeds - General Intelligence & Assistance (12 records: 8 EN, 4 AR)."""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="explanation", diff="beginner", style="instructional", lang="en",
        group="gen-sunset-colour", tags=["science", "explanation", "everyday"],
        turns=[
            ("user", "Why is the sky red at sunset but blue during the day?"),
            ("assistant", r"""Same reason both times: sunlight is being scattered by air molecules, but the light travels through a different amount of air.

During the day the sun is overhead, so light passes through a relatively thin slice of atmosphere. Air scatters short wavelengths (blue) far more than long ones, so blue light gets bounced in every direction and reaches your eye from all parts of the sky. That is the blue you see.

At sunset the sun is near the horizon, so its light travels through much more atmosphere — roughly 38 times more air mass at the horizon than at zenith. Most of the blue has already been scattered out of the beam by the time it arrives, leaving the reds and oranges to come straight through.

Why sunsets are sometimes dramatic and sometimes dull: dust, smoke and humidity scatter and absorb differently, and cloud cover acts as a screen. A clean, dry atmosphere gives a pale yellow sunset; volcanic ash or smoke gives deep red.

The Moon follows the same optics — that is why a low Moon looks orange too.""")
        ],
        note="Single physical mechanism (Rayleigh scattering + path length) applied to both observations, with the conditions that vary.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="everyday_qa", diff="beginner", style="conversational", lang="en",
        group="gen-cairo-july-packing", tags=["travel", "practical", "everyday"],
        turns=[
            ("user", "I'm in Cairo for a week in July. What do I actually need to pack?"),
            ("assistant", r"""July in Cairo is brutal: mid-30s to low-40s °C, very dry, strong sun. Pack for heat and sun, not for rain.

Essentials:

- **Loose light-coloured cotton or linen** — long sleeves actually help outdoors; they keep the sun off better than a t-shirt.
- **A wide-brim hat and sunglasses** with real UV protection. The sun is not a joke at midday.
- **Sunscreen SPF 50**, and reapply — dry heat means you do not notice you are burning.
- **Refillable water bottle** — 2–3 litres a day is normal, more if you are walking a lot.
- **Comfortable closed shoes** for sightseeing; sandals for evenings.
- **A light layer for indoors** — malls, offices and the metro are heavily air-conditioned and the contrast is unpleasant.
- **Power adapter** (type C/F, 220 V) and a power bank.

Skip: umbrellas for rain, heavy jackets, and anything you would only wear in humidity.

Practical notes: plan outdoor sightseeing before 10am or after 5pm, keep small cash for tips and kiosks, and expect Fridays to be quiet in the morning.""")
        ],
        note="Answer-shaped-for-the-city-and-month, with an explicit skip list and INDIRECT constraint (indoor AC) that tourists underestimate.",
    ),
    # ------------------------------------------------------------------ EN 3
    dict(
        sub="summarization", diff="intermediate", style="analytical", lang="en",
        group="gen-summarize-note", tags=["summarization", "writing", "meetings"],
        turns=[
            ("user", "Summarize this meeting note into 4 bullets plus decisions:\n\nWe met Tuesday to discuss the checkout rewrite. Sara said the current payment flow fails about 2% of the time on mobile Safari, mostly when users background the app mid-payment. Ahmed proposed moving to a hosted checkout page instead of the embedded iframe, arguing it removes the third-party script from our bundle and cuts load time by roughly 400ms. Karim raised that hosted checkout means we lose styling control and might see a drop in conversion, though nobody had data. We agreed to run a 2-week A/B test on 10% of traffic. Sara will instrument the funnels by Thursday. Ahmed will prepare the hosted checkout variant. Next meeting is the 20th, and we decide based on the A/B numbers, not opinions."),
            ("assistant", r"""**Summary**

- Current checkout fails ~2% of the time on mobile Safari, concentrated where users background the app mid-payment.
- Ahmed proposed a hosted checkout page to drop the third-party script from our bundle (~400 ms faster load).
- Karim flagged that losing styling control could hurt conversion, but no data exists either way.
- Plan: 2-week A/B test on 10% of traffic, then decide on numbers rather than opinions.

**Decisions**

- Go with the A/B test instead of either design now.
- Decision on the 20th, based on measured conversion and failure rate.

**Actions**

- Sara: instrument the checkout funnels, due Thursday.
- Ahmed: build the hosted checkout variant.

One gap worth closing before the test starts: nobody defined what "better" means numerically (minimum conversion lift, acceptable failure-rate threshold). Without that, the 20th will re-run the same argument.""")
        ],
        note="Summarizes faithfully, separates decisions from actions, and adds one useful gap the source text implies but does not state.",
    ),
    # ------------------------------------------------------------------ EN 4
    dict(
        sub="writing_assistance", diff="intermediate", style="conversational", lang="en",
        group="gen-landlord-email", tags=["writing", "email", "communication"],
        turns=[
            ("user", "Write an email to my landlord about the AC being broken for 5 days. I don't want to sound aggressive but I do want it fixed."),
            ("assistant", r"""Here is a version that stays polite and still creates a clear record:

---
**Subject:** Air conditioning not working — apartment 4B — 5 days

Hi Mr. [name],

I wanted to follow up about the air conditioning in the flat, which stopped working on [date]. I reported it on [date] and again on [date], and it has now been five days.

The flat is currently very difficult to live in, especially in the afternoons. Could you let me know when a technician can come? I am flexible about timing and can be home any evening this week.

If it helps move things along, I am also happy to be present when the technician arrives or to share access details with them directly.

Thanks,
[your name]
[phone]
---

Why it reads the way it does: dates and a count of days make it evidence rather than complaint, "difficult to live in" is factual without threatening, and offering flexibility removes the landlord's easiest excuse. If there is still no response in three days, reply in the same thread asking for a firm date — a documented timeline is what makes later escalation reasonable.""")
        ],
        note="Draft plus the reasoning behind tone choices, and a concrete next step if unanswered; avoids threatening language.",
    ),
    # ------------------------------------------------------------------ EN 5
    dict(
        sub="planning", diff="intermediate", style="instructional", lang="en",
        group="gen-study-plan", tags=["learning", "planning", "python"],
        turns=[
            ("user", "I want to learn Python and SQL from scratch. Give me a 4-week plan, one hour a day."),
            ("assistant", r"""Four weeks, one hour a day, is enough for working basics — not mastery. Structure it so every week ends with something that runs.

**Week 1 — Python fundamentals (7h)**
Days 1–2: variables, types, conditionals, loops. Day 3: functions and arguments. Day 4: lists, dicts, loops over data. Day 5: files, reading a CSV. Day 6: errors and `try/except`. Day 7: build a CLI that reads a CSV and prints totals.

**Week 2 — Python with real data (7h)**
Days 1–2: `sqlite3` module basics. Day 3: list/dict comprehensions. Day 4: `datetime`. Day 5: venv + `pip install requests`, call one public API. Days 6–7: script that fetches data, stores it in SQLite, prints a report.

**Week 3 — SQL properly (7h)**
Days 1–2: SELECT, WHERE, ORDER BY, LIMIT. Day 3: JOINs (inner, left). Day 4: GROUP BY + aggregate functions. Days 5–6: subqueries, and `EXPLAIN` to see what the engine does. Day 7: rebuild week 2's report as SQL queries instead of Python loops.

**Week 4 — Put it together (7h)**
Days 1–3: one small project — a "personal expenses" app: SQLite schema, insert from CSV, three useful queries. Days 4–5: add validation and error messages. Day 6: write a README explaining the schema. Day 7: review your own code and refactor one function.

Non-negotiables: type the code, do not copy-paste it; keep every exercise in one git repo; when stuck more than 20 minutes, write down the exact error and move on, then come back with fresh eyes.

If a day slips, drop the extra exercise, not the weekly project — the project is what makes the knowledge stick."""),
            ("user", r"""Weekdays I only have 30 minutes. How do I cut this without losing the point?"""),
            ("assistant", r"""Keep the projects, shrink the reading. Thirty minutes is enough for one focused block — the problem is splitting it into three shallow ones.

**Weekdays (30 min)**

- 5 min: recall yesterday from memory, no notes, write what you remember.
- 20 min: one new concept, then type the smallest example that uses it.
- 5 min: one line in a log — what clicked, what is still fuzzy.

No videos on weekdays. They feel productive and eat the entire block; keep them for the weekend or skip them.

**Weekend (2 × 90 min)**

- Saturday: the weekly project, built from memory with docs opened only after 15 minutes stuck.
- Sunday: fix what broke, plus whatever is on the fuzzy list.

Concretely: Week 1's seven topics become five, and the CSV CLI moves to Saturday. Week 3 keeps one weekday block for JOINs, one for GROUP BY, one for subqueries, and the "rebuild the report in SQL" exercise on Saturday.

What must not change is the weekly artifact. A week with nothing runnable is a week of watching rather than learning, and 30 minutes of typing beats two hours of reading.

If a day is lost, skip it. Compressing two days into 30 minutes produces a worse result than dropping one."""),
        ],
        note="Time-boxed plan where each week produces a runnable artifact, with anti-passivity rules and a realistic fallback.",
    ),
    # ------------------------------------------------------------------ EN 6
    dict(
        sub="productivity", diff="beginner", style="conversational", lang="en",
        group="gen-time-blocking", tags=["productivity", "habits", "planning"],
        turns=[
            ("user", "Is time blocking actually better than a to-do list, or is it just productivity noise?"),
            ("assistant", r"""They solve different problems, and time blocking is not strictly better.

A to-do list answers *what* needs doing. It says nothing about when, so it quietly assumes your day has infinite capacity. That is why a 12-item list turns into an 11-item list plus guilt.

Time blocking answers *when*. Its value is that it forces the capacity question: if you have 4 usable hours, you cannot block 6. The cost is that estimates are usually wrong, and a missed block can feel like failure.

What works in practice:

- **List first, block second.** Brain-dump everything, then pick the two or three things that genuinely matter today.
- **Block in 60–90 minute chunks**, with 15 minutes of slack between them. Back-to-back blocks collapse the moment one runs long.
- **Block the interruptions too.** Email and messages get their own slot, or they will eat the others.
- **Keep one unblocked hour** for whatever blew up.

If your work is reactive (support, on-call, management), full-day blocking will fail. Block only the two hours you can defend and leave the rest loose.

The signal that it is working is not a prettier calendar — it is that you stop ending the day with the same three tasks still pending.""")
        ],
        note="Honest comparison instead of hype, includes when time blocking fails, and names a concrete success signal.",
    ),
    # ------------------------------------------------------------------ EN 7
    dict(
        sub="decision_support", diff="intermediate", style="analytical", lang="en",
        group="gen-laptop-choice", tags=["decision", "hardware", "tradeoffs"],
        turns=[
            ("user", "Used ThinkPad T480 for $350 or a new budget laptop for $500? I mostly write code and run Docker."),
            ("assistant", r"""For coding plus Docker, the used ThinkPad is usually the better buy — but only under specific conditions. Docker is the constraint that decides this, not the CPU badge.

**Why the ThinkPad wins on paper**

- T480 with 16 GB RAM (check this) handles Docker + editor + browser comfortably; many $500 new laptops ship 8 GB soldered and cannot be upgraded.
- Repairable and upgradeable: RAM, SSD, battery and keyboard are all replaceable parts.
- Linux support is excellent, which matters if your workflow is Ubuntu.

**Why the budget laptop can win**

- New warranty and no worn battery. A T480 with a tired battery needs ~$60–80 for a replacement.
- Newer, more efficient CPU: better battery life and less fan noise under load.
- If it has 16 GB RAM and an NVMe SSD, the performance gap is smaller than the age gap suggests.

**How to decide, concretely**

1. Ask the seller for the exact specs: RAM, SSD size, battery cycle count, screen resolution.
2. Check the FHD screen (1920×1080), not the 1366×768 panel — the low-res panel is a dealbreaker for coding.
3. Boot it and run `docker run hello-world`, then check `htop` and fan noise.
4. Price a battery replacement into the $350.

If the T480 has 16 GB and an FHD screen, take it. If it has 8 GB or a 720p panel, buy new — you will spend the difference on frustration."""),
            ("user", r"""The T480 has 16GB and the FHD screen, but the battery is at 70% health. Still worth it?"""),
            ("assistant", r"""Yes, with one adjustment: price the battery in before you agree.

- $350 + a replacement battery (~$60–80) = **$410–430**, still below the $500 new machine.
- At 70% health you get perhaps 3–4 hours instead of 5–6. Fine if it mostly lives on a desk, painful if you work in cafes or lecture halls.
- If you rarely leave a socket, skip the battery now and buy it when health drops under 50%. If you work mobile most days, buy it immediately — a tired battery is the one thing that makes a good laptop feel broken.

Two checks before paying:

1. **Cycle count, not just health**: `upower -i $(upower -e | grep BAT)` or the BIOS. Around 300 cycles at 70% is ordinary wear; 800+ suggests other worn parts (fan, hinges, keyboard).
2. **Charger included and genuine.** A missing 65 W USB-C charger is another $30–40, and cheap replacements cause odd throttling.

So: roughly $430 all-in for a repairable 16 GB machine with a good screen and solid Linux support still beats $500 for a sealed 8 GB machine. Buy it, and put the battery on next month's list."""),
        ],
        note="Decision framed around the real workload constraint (RAM for Docker), with a concrete inspection checklist and a priced risk.",
    ),
    # ------------------------------------------------------------------ EN 8
    dict(
        sub="creative_thinking", diff="beginner", style="creative", lang="en",
        group="gen-coffee-names", tags=["naming", "creativity", "branding"],
        turns=[
            ("user", "Give me coffee brand name ideas. Something short, not the usual 'Bean There' puns."),
            ("assistant", r"""Ten options, grouped by the feeling they carry:

**Short and abstract**
- *Qahwa* — Arabic for coffee, instantly recognizable in half your market, unfamiliar in the other half.
- *Kern* — sounds like the core of something; short, ownable, no baggage.
- *Vela* — soft, easy to pronounce in English and Arabic, meaningless enough to fill with your brand.

**Place-and-process flavoured**
- *Tenth Roast* — implies craft without saying "artisan".
- *Slow Port* — shipping imagery, suggests beans that travelled carefully.
- *Ash Run* — dark roast energy, slightly rough, memorable.

**Warm and human**
- *Sitt* — "lady" in Arabic; warm and a bit cheeky.
- *Morn* — clipped from morning, reads well on a cup.
- *Nadwa* — a gathering; suggests the café more than the bean.

Before you fall in love with one: check the domain, the Instagram handle, and a trademark search in your country. "Short and ownable" beats "clever" every time — a name you have to spell twice on the phone costs you customers.""")
        ],
        note="Creative set with rationale per name plus the boring-but-critical trademark/handle check; avoids pun clichés as requested.",
    ),

    # ------------------------------------------------------------------ AR 9
    dict(
        sub="explanation", diff="beginner", style="instructional", lang="ar", dialect="egyptian",
        group="gen-sky-colour-ar", tags=["science", "explanation", "everyday"],
        turns=[
            ("user", "ليه السما بتفضل زرقا بالنهار وبتبقى حمرا وقت الغروب؟"),
            ("assistant", r"""نفس السبب في الحالتين: ضوء الشمس بيتشتت في جزيئات الهوا، بس الفرق إن الضوء بيقطع مسافة مختلفة في الغلاف الجوي.

بالنهار الشمس فوق راسنا، فالضوء بيعدي في طبقة هوا رقيقة نسبياً. الهوا بيشتت الأطوال الموجية القصيرة (الأزرق) أكتر بكتير من الطويلة، فالأزرق بيتناثر في كل الاتجاهات وبيوصل لعينك من السما كلها — عشان كده السما زرقا.

وقت الغروب الشمس بتبقى قريبة من الأفق، فالضوء بيقطع مسافة أطول بكتير في الغلاف الجوي (حوالي 38 ضعف في الأفق). معظم الأزرق بيتشتت قبل ما يوصل، فبيفضل الأحمر والبرتقالي هو اللي بيعدي مباشرة.

وليه الغروب ساعات بيبقى مبهر وساعات باهت؟ لأن الأتربة والدخان والرطوبة بتشتت وتمتص بشكل مختلف، والسحاب بيعمل زي شاشة. هوا نضيف وجاف = أصفر باهت، ورماد بركاني أو دخان = أحمر غامق.

والقمر نفس الموضوع: لما يكون قريب من الأفق بيبان برتقالي لنفس السبب.""")
        ],
        note="Same physics as the English twin (grouped by behaviour) but written naturally in Egyptian Arabic, not translated word-for-word.",
    ),
    # ------------------------------------------------------------------ AR 10
    dict(
        sub="everyday_qa", diff="beginner", style="conversational", lang="ar", dialect="egyptian",
        group="gen-store-tomatoes", tags=["practical", "kitchen", "everyday"],
        turns=[
            ("user", "الطماطم عندي بتفسد بسرعة، إزاي أخزنها صح؟"),
            ("assistant", r"""أغلب الناس بتخزنها غلط: الطماطم مش بتحب التلاجة ولا الشمس المباشرة.

**في درجة حرارة الغرفة** (الأفضل للطعم): حطها في مكان جاف وبارد نسبياً، بعيد عن الشمس، في سلة مش كيس بلاستيك مقفول. الكيس بيحبس الرطوبة فتطلع عفن أسرع. خليها بعيد عن الموز والتفاح لأنهم بيطلعوا غاز الإيثيلين اللي بيسرّع نضجها.

**مقلوبة** على الجزء اللي فيه العنق (الطرف الأخضر لفوق): بتمنع الرطوبة تتجمع وتحافظ عليها يومين زيادة.

**في التلاجة** بس لما تبقى ناضجة جداً وبتحتاج تأجيل الاستخدام: التلاجة بتوقف النضج لكن بتضعف الطعم والملمس. طلّعها قبل الأكل بنص ساعة.

**لو زادت عن حاجتك**: اسلقها، قشرها، وحطها في الفريزر في أكياس — تفضل شهور وتنفع في الصلصة والشوربة.

وما تحطش الطماطم المتعفنة جنب السليمة، العفن بينتقل بسرعة.""")
        ],
        note="Practical Egyptian advice with the ethylene and condensation mechanisms, plus a use-it-up fallback instead of waste.",
    ),
    # ------------------------------------------------------------------ AR 11
    dict(
        sub="writing_assistance", diff="intermediate", style="conversational", lang="ar", dialect="egyptian",
        group="gen-leave-message", tags=["writing", "workplace", "communication"],
        turns=[
            ("user", "عايز أبعت للمدير رسالة واتساب أطلب إجازة 3 أيام الأسبوع الجاي، من غير ما أبان إني مهمل"),
            ("assistant", r"""المفتاح إن الرسالة تبقى قصيرة وفيها التزام واضح بالتسليم، مش اعتذار طويل.

**نسخة جاهزة:**

> صباح الخير يا أستاذ [الاسم]، كنت عايز آخد إجازة 3 أيام من [التاريخ] لـ [التاريخ]. اللي شغال عليه دلوقتي هيكون متسلّم قبليها، و[اسم الزميل] موافق إنه يتابع أي حاجة طارئة في الفترة دي، وأنا متاح على التليفون لو حصل شيء مهم. لو في أي اعتراض على التوقيت أقدر أأجله أسبوع.

**ليه النسخة دي بتشتغل:**

- فيها تواريخ محددة، فالمدير مش محتاج يسأل.
- فيها إشارة للتسليم (اللي شغال عليه هيتسلّم)، وده اللي بيقلق المدير فعلاً.
- فيها بديل للمتابعة، فمش بيسيب فراغ.
- فيها مرونة في التوقيت، وده بيفرق كتير في القرار.

**تجنب:** "معلش أنا عارف إن الدنيا زحمة" في أول سطر، والاعتذار المتكرر، وأي كلام عن أسباب شخصية مفصلة — مش لازم حد يعرفها. اطلبها رسمياً من الـ HR كمان لو الشركة بتطلب كده، الرسالة دي للتوضيح مش للإجراء.""")
        ],
        note="Egyptian workplace message with the reasoning behind each element and a list of things to avoid; models polite directness.",
    ),
    # ------------------------------------------------------------------ AR 12
    dict(
        sub="planning", diff="intermediate", style="instructional", lang="ar", dialect="egyptian",
        group="gen-study-plan-ar", tags=["learning", "planning", "study"],
        turns=[
            ("user", "عندي امتحان بعد أسبوعين ومحتاج خطة مذاكرة عملية، مش كلام عام"),
            ("assistant", r"""خطة أسبوعين، بشرط تعرف عدد الصفحات أو الفصول الأول. لو 8 فصول مثلاً:

**الأسبوع الأول — تغطية كاملة، مفيش مثالية**

- اليوم 1–2: الفصل 1 و2. اقرأ، وبعد كل فصل اقفل الكتاب واكتب من دماغك أهم 5 نقاط.
- اليوم 3–4: الفصل 3 و4. نفس الطريقة + 10 أسئلة من أي بنك أسئلة متاح.
- اليوم 5: الفصل 5. اليوم 6: الفصل 6. اليوم 7: **مراجعة يوم واحد كامل** لكل اللي فات + حل الأسئلة اللي غلطت فيها.

**الأسبوع الثاني — الأسئلة والثغرات**

- اليوم 8–9: الفصلين 7 و8.
- اليوم 10–11: حل امتحان قديم بالكامل بالوقت، من غير ما تفتح الكتاب، وبعدها صحّح بصرامة.
- اليوم 12: راجع الأخطاء بس — مش المادة كلها. كل خطأ اكتب تحته السبب: مش فاهم / نسيت / غلطة قراءة.
- اليوم 13: مراجعة سريعة للمفاهيم اللي كررتها غلط + بطاقات قصيرة.
- اليوم 14: مراجعة خفيفة، نوم كافي، ومفيش مادة جديدة.

**قواعد بتفرق فعلاً:**

- المذاكرة النشطة (تسأل نفسك وتكتب من دماغك) أفضل من إعادة القراءة بمرتين.
- 50 دقيقة مذاكرة + 10 راحة، والموبايل في أوضة تانية.
- أي حاجة مش فاهمها، اكتبها في ليستة واحدة واسأل فيها مرة واحدة مجمّعة بدل ما تقطع المذاكرة كل شوية.

لو الأسبوع الأول خلص وأنت متأخر فصل، اختصر المراجعة مش المحتوى — التغطية الكاملة بمراجعة أقل أفضل من نص المنهج محفوظ.""")
        ],
        note="Concrete two-week schedule with active-recall rules, error-cause logging, and a realistic catch-up rule instead of a fantasy plan.",
    ),
]
