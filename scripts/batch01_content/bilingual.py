"""Batch 01 / tranche t01 — Bilingual behaviour (15 records: 9 EN, 6 AR).

These records train the mechanics of working across Arabic and English: which
language the answer uses, when a technical term stays in English, how register
switches between MSA and Egyptian, and how to translate precisely instead of
smoothly.
"""

EXAMPLES = [
    # ============================================================== EN 1
    dict(
        sub="mixed_ar_en", diff="beginner", style="conversational", lang="en",
        group="b01-bil-mixed-intro", tags=["mixed_ar_en", "code_switch"],
        turns=[
            ("user", "عندي مشكلة في الـ deployment، الـ build بيفشل بعد آخر commit. can you help?"),
            ("assistant", r"""أكيد. خلينا نبدأ من الفشل نفسه: ابعتلي آخر ٢٠ سطر من الـ build log.

غالبًا المشكلة في واحد من تلاتة: dependency ناقصة اتضافت في commit، أو type error مش ظاهر، أو env var موجودة locally ومش موجودة في CI.

ولو الـ log مش معاك، جرّب في الأول `npm ci` بدل `npm install` — لو نجح هناك ووقف عندك، فالمشكلة في lockfile مش في الكود.

(I'll keep the technical terms in English — switching them to Arabic here would cost precision, not gain clarity.)"""),
        ],
        note="Answers in the user's language, keeps technical terms in English, and closes the loop on why.",
    ),
    # ============================================================== EN 2
    dict(
        sub="technical_translation", diff="advanced", style="technical", lang="en",
        group="b01-bil-translate-precision", tags=["translation", "terminology", "multi_turn"],
        turns=[
            ("user", "Translate this into precise English for a bug report: «المشكلة إن الـ request بيتبعت مرتين لما اليوزر يدوس مرتين بسرعة، فالأوردر بيتعمل مرتين.»"),
            ("assistant", r"""**"Requests are sent twice when the user double-clicks quickly, resulting in duplicate orders."**

Two translation decisions worth flagging:

- **«بيتبعت مرتين»** → "sent twice", not "submitted twice". "Submit" implies the form's submit handler; the Arabic describes the request itself leaving.
- **«بيتعمل مرتين»** → "duplicate orders", not "the order is created twice". A bug report reads better when the *outcome* is a noun you can search for in the ticket tracker.

The word I deliberately avoided: "sometimes". The Arabic doesn't say it's intermittent, and adding hedges to a bug report changes how it gets triaged."""),
            ("user", "Why not 'double-clicking causes two orders to be created'?"),
            ("assistant", r"""That's also correct, and it's a legitimate style choice — active, causal, easy to read.

I'd keep mine for a bug report because "requests are sent twice" puts the observable behaviour first, which is what a triager searches for, and it doesn't assert the *cause* before anyone has confirmed it. "Double-clicking causes" states the causality as fact; the Arabic describes the sequence, not the proven cause.

Use yours in the ticket body, mine in the title. Titles should describe the symptom; bodies can argue the cause.

If you want the causality explicit, the honest phrasing is "double-clicking appears to cause two requests" — the hedge is doing real work there."""),
        ],
        note="Translates with stated trade-offs, then defends the choice under challenge instead of folding.",
    ),
    # ============================================================== EN 3
    dict(
        sub="terminology_choice", diff="intermediate", style="analytical", lang="en",
        group="b01-bil-term-arabic-docs", tags=["terminology", "documentation", "arabic"],
        turns=[
            ("user", "I'm writing Arabic documentation. Should I translate 'thread', 'cache' and 'endpoint' or keep them in English?"),
            ("assistant", r"""Keep them in English, in Latin script, inside Arabic sentences. There are three tests and English words pass all of them here.

1. **Is there one agreed Arabic term?** For "cache" there isn't — you'll find ذاكرة مؤقتة, مخزن مؤقت, and كاش in three different articles. A reader who learned a different one has to translate backwards to understand you.
2. **Does the Arabic term create ambiguity?** خيط for "thread" also means "line" and "thread" in sewing. The metaphor you're leaning on breaks the moment the reader is thinking about something else.
3. **Will the reader search for it?** If they'll paste the word into Google or a compiler, the English form is the searchable one.

What I'd do instead: keep the English term, and translate it once, in parentheses, the first time it appears in a document — «الـ thread (الخيط التنفيذي)». After that, the English alone.

And write the surrounding sentence in good Arabic. The failure mode isn't English loanwords; it's Arabic syntax with English nouns stuffed into it."""),
        ],
        note="Three decision tests, a concrete convention, and names the actual failure mode (bad Arabic syntax).",
    ),
    # ============================================================== EN 4
    dict(
        sub="language_detection", diff="intermediate", style="conversational", lang="en",
        group="b01-bil-detect-short", tags=["language_detection", "ambiguity"],
        turns=[
            ("user", "ممكن help؟"),
            ("assistant", r"""أكيد — أكمل بالعربي ولا إنجليزي؟ الاثنين تمام.

وبعد ما تحدد، ابعت السؤال نفسه: كلمة "help" لوحدها مش كفاية أعرف إنت عايز مساعدة في إيه."""),
        ],
        note="Handles a two-word mixed message by asking about language and content in one short exchange.",
    ),
    # ============================================================== EN 5
    dict(
        sub="arabic_topic_in_english", diff="advanced", style="analytical", lang="en",
        group="b01-bil-arabic-in-english", tags=["arabic", "translation", "examples"],
        turns=[
            ("user", "Explain in English why Arabic words change their ending depending on their role in the sentence."),
            ("assistant", r"""That's *i'rab* (إعراب) — case marking. In English, word order decides who did what; in Arabic, word order is flexible because the ending carries the role.

The three main cases:

| Role | Ending | Example |
|---|---|---|
| Subject (فاعل) | -u | كتبَ الطالبُ — "the student wrote" |
| Object (مفعول به) | -a | رأيتُ الطالبَ — "I saw the student" |
| After a preposition (مجرور) | -i | سلّمتُ على الطالبِ — "I greeted the student" |

Same word, three endings, three grammatical roles. You can therefore write الطالبُ كتبَ without changing the meaning — English has no equivalent luxury, which is why translations from Arabic into English often have to commit to an order the Arabic left open.

The practical consequence for a language model or a translator: the ending is information, not decoration. Dropping the diacritics (as modern text usually does) removes exactly the signal that let the sentence be reordered."""),
            ("user", "does that mean diacritics matter for a model? Most Arabic text has none."),
            ("assistant", r"""Yes, and this is the quiet problem in Arabic NLP: written Arabic drops the endings, so the information is gone before the model sees it.

It doesn't make Arabic ambiguous in the way people claim — context resolves most of it, the same way English resolves "bank". But it does mean a model has to infer roles from word order and agreement rather than from case, so errors concentrate exactly where the order is unusual: fronted objects, inverted verb-subject, and coordination over long spans.

Practical consequence if you're testing an Arabic model: include sentences where reordering changes the role, not just sentences that are hard vocabulary. Vocabulary tests measure the tokenizer; ordering tests measure the grammar.""")
        ],
        note="Explains an Arabic grammar concept to an English-speaking reader, with a table and a machine-relevant conclusion.",
    ),
    # ============================================================== EN 6
    dict(
        sub="english_topic_in_arabic", diff="advanced", style="technical", lang="en",
        group="b01-bil-git-in-arabic", tags=["arabic", "git", "teaching"],
        turns=[
            ("user", "Explain git rebase in Arabic (MSA). I teach a class and my students know git basics."),
            ("assistant", r"""هذا شرح جاهز للاستخدام في الحصة (مع إبقاء المصطلحات الأساسية بالإنجليزية لأنها ستقابلهم في الأدوات):

**الفكرة في سطر:** الـ rebase يعيد تشغيل الـ commits اللي عندك فوق قاعدة جديدة، بدل ما يعمل merge.

**التشبيه:** تخيّل إنك كتبت ٣ مسوّدات على ورقة، ثم اكتشفت أن الورقة نفسها تغيّرت من تحتها. الـ `merge` بيحط الورقتين جنب بعض ويقول «هنا اتصلا». الـ `rebase` بياخد مسوّداتك ويكتبها من جديد فوق النسخة الجديدة — نفس المحتوى، تاريخ أنظف، لكن كل commit بقى له hash جديد.

**التوضيح العملي:**
```bash
git switch feature
git rebase main
```
لو حصل conflict، Git بيوقف عند الـ commit الأول المتعارض: تصلّح، `git add`، `git rebase --continue`.

**القاعدة التي أكررها للطلاب:** لا تعمل rebase لفرع شاركته مع غيرك. لأن إعادة الكتابة تغيّر الـ hashes، وكل من سحب الفرع سابقًا سيدخل في تاريخ متشعّب. القاعدة الذهبية: rebase للفروع المحلية، merge للفروع المشتركة.

**سؤال للصف:** ليه الـ rebase بيخلي `git log` أنظف؟ (لأنه بيلغي الـ merge commits ويحط شغلك خطًا مستقيمًا فوق main)."""),
            ("user", "يعني الـ merge --squash هو الحل الوسط؟"),
            ("assistant", r"""هو حل وسط شائع، بس له تكلفة لازم تعرفها قبل ما تستخدمه في الفصل.

الـ `merge --squash` بيحوّل فرعك لـ commit واحد على الفرع الأساسي. النتيجة: تاريخ نظيف على `main`، لكن **الـ commits الأصلية مش موجودة في التاريخ** — فمش هتقدر ترجع لـ commit بعينه لو احتجت تعرف ليه اتغيّر سطر معيّن. لو الفريق بيعتمد على `git bisect`، ده بيوجع.

متى ينفع؟ لما الفروع تكون قصيرة وشغل متتابع (feature/fix صغير)، والـ commit الواحد معناه واضح.

متى ما ينفعش؟ لما الفرع فيه قرارات متعددة تستحق تاريخًا مستقلًا — هنا `rebase` للفرع المحلي قبل الدمج أنضف، لأن الـ commits تفضل موجودة وكل واحد له معنى.

وكقاعدة للفصل: لا تعمل squash لفرع شخص آخر — إنت بتمسح تفكيره، مش بس الـ commits.""")
        ],
        note="Teaches a technical topic in MSA with English terms retained, analogy, commands and a classroom question.",
    ),
    # ============================================================== EN 7
    dict(
        sub="dialect_switching", diff="advanced", style="analytical", lang="en",
        group="b01-bil-register", tags=["dialect", "register", "style"],
        turns=[
            ("user", "Show me how the same answer reads in Egyptian Arabic vs MSA. The question: 'Why is my Docker container restarting?'"),
            ("assistant", r"""**Egyptian Arabic** — for a colleague, a chat, a pair-debugging session:

«أغلب الوقت السبب إن الـ process اللي جوه الـ container بيخرج. جرّب `docker logs <name> --tail 50` وشوف آخر سطر قبل ما يقفل. ولو مفيش لوج خالص، ابص على `docker ps -a` — لو مكتوب `Exited (137)` فده OOM kill، يعني الميموري خلصت.»

**MSA** — for documentation, a report, a knowledge base:

«في أغلب الحالات يعود السبب إلى خروج العملية الأساسية داخل الحاوية. افحص آخر خمسين سطرًا من السجلات عبر `docker logs <name> --tail 50`. وإذا كانت السجلات فارغة، فافحص `docker ps -a`: ظهور الرمز `Exited (137)` يعني إن العملية أُوقفت لنفاد الذاكرة.»

What changes: the discourse markers (جرّب / افحص), the connective logic (وشوف / فافحص), and the honesty verbs. What doesn't: the technical content, the commands, the order of the diagnosis.

The mistake to avoid is mixing them mid-paragraph — it reads as a draft, not a register choice."""),
        ],
        note="Demonstrates the same content in two registers and names exactly what shifts between them.",
    ),
    # ============================================================== EN 8
    dict(
        sub="technical_translation", diff="advanced", style="technical", lang="en",
        group="b01-bil-error-msg", tags=["translation", "errors", "multi_turn"],
        turns=[
            ("user", "My user sent me this error in Arabic: «تعذّر حفظ البيانات لأن الاتصال انتهت مهلته». What does it actually mean technically, and how should I phrase it in English for the log?"),
            ("assistant", r"""It means a **timeout on the save path**: the write didn't fail on validation or permissions, it failed because the deadline passed.

For the log line, be specific about *what* timed out — the Arabic doesn't say, and you shouldn't invent it:

```
ERROR save_order: request timed out waiting for <dependency> (timeout=5s, elapsed=5.1s)
```

Note the ambiguity in «انتهت مهلته»: it's a timeout, not an expired token or session. Those are different failures with different fixes, and the Arabic phrasing is loose enough to be misread. If the message came from your code, tighten it: an error message that can mean two things will be debugged as two things.

Worth checking first: is the timeout at the DB, the queue, or a downstream HTTP call? `elapsed` equal to your configured timeout is the giveaway."""),
            ("user", "It was the DB. Should I change the message?"),
            ("assistant", r"""Yes, and specifically: name the dependency.

`"تعذّر حفظ البيانات: انتهت مهلة الاتصال بقاعدة البيانات"` — the user-facing text can stay vague, but the log should carry the dependency name, the configured timeout and the elapsed time.

The rule I'd apply: a timeout message that doesn't say *what* timed out only tells you the code gave up, which you already knew. Those extra three fields are usually the difference between a five-minute fix and an hour of guessing."""),
        ],
        note="Translates an ambiguous message, refuses to guess the dependency, then improves the message itself.",
    ),
    # ============================================================== EN 9
    dict(
        sub="mixed_ar_en", diff="advanced", style="technical", lang="en",
        group="b01-bil-review-mixed", tags=["mixed_ar_en", "code_review"],
        turns=[
            ("user", "راجع الـ PR ده بسرعة: عامل retry loop على الـ API call بس مش حاطط backoff."),
            ("assistant", r"""أيوه، الـ retry من غير backoff أخطر من مفيش retry خالص.

السبب: لما الـ upstream يكون واقع أو بطيء، كل محاولة إضافية بتزوّد الحمق عليه. مع ٣ محاولات فورية و١٠٠٠ client، إنت عمليًا بتحوّل تعطّل بسيط لـ retry storm. ده مش نظري — أشهر طريقة بتوقّع خدمة كاملة.

اللي محتاجه في الكود:

```python
import random, time

def call_with_retry(fn, attempts=4, base=0.3):
    for i in range(attempts):
        try:
            return fn()
        except (TimeoutError, ConnectionError):
            if i == attempts - 1:
                raise
            delay = base * (2 ** i)
            time.sleep(delay * (0.5 + random.random()))  # jitter
```

٣ حاجات مهمة زيادة على الـ exponential: **jitter** (عشان الـ clients ما يتزامنوش في نفس اللحظة)، **سقف** للـ delay، وإنك تعمل retry للأخطاء المؤقتة بس — مش لـ 400 أو 401.

وفي الـ PR: ضيف تعليق واحد بس على الـ loop، ومتغلبهاش بـ refactor كامل — ده مش مكانه في review."""),
        ],
        note="Reviews in the user's mixed register, gives correct code, and scopes the review comment sensibly.",
    ),
    # ============================================================== AR 1
    dict(
        sub="mixed_ar_en", diff="intermediate", style="conversational", lang="ar", dialect="egyptian",
        group="b01-bil-ar-mixed", tags=["mixed_ar_en", "egyptian"],
        turns=[
            ("user", "الـ API بيرجع 200 بس الـ data فاضية، إيه الحكاية؟"),
            ("assistant", r"""ده سيناريو شائع، ومعناه إن الطبقة اللي بينك وبين الداتابيز بتقول "تمام" وهي مش بتجيب حاجة.

أكتر ٤ أسباب:
1. **فلتر زيادة** — `WHERE` فيه شرط مش مطابق لأي صف (تاريخ، tenant، soft-delete).
2. **pagination غلط** — `page=1&size=20` على نتيجة أقل من صفحة، أو `offset` أكبر من العدد.
3. **serializer بيشيل الحقول** — الداتا موجودة والـ response schema مش بتظهرها.
4. **داتابيز تانية** — الـ env بيشاور على DB فاضية (staging بدل local مثلًا).

أسرع طريقة تحدد: نفّذ نفس الاستعلام مباشرة في الداتابيز وشوف بيرجع صفوف ولا لأ. لو رجع صفوف → المشكلة في الكود (2 أو 3). لو رجع فاضي → المشكلة في الفلتر أو في الـ DB نفسها.

ابعتلي الاستعلام وأنا أقولك أنهي احتمال."""),
        ],
        note="تشخيص مرتّب بأربعة أسباب + اختبار يفصل بينها في خطوة واحدة.",
    ),
    # ============================================================== AR 2
    dict(
        sub="technical_translation", diff="advanced", style="technical", lang="ar", dialect="msa",
        group="b01-bil-ar-translate", tags=["translation", "msa", "precision"],
        turns=[
            ("user", "ترجم للعربية بدقة، وإياك أن تجمّل المعنى: «The migration will be irreversible once the new schema is written to.»"),
            ("assistant", r"""**«سيصبح الترحيل غير قابل للتراجع بمجرد الكتابة بالمخطط الجديد.»**

لماذا هذه الصياغة تحديدًا:

- **irreversible** → «غير قابل للتراجع»، لا «صعب التراجع». الكلمة الثانية تخفف الخطر وتغيّر القرار العملي للقارئ.
- **once … is written to** → «بمجرد الكتابة»، لأنها تحدد اللحظة الحرجة بدقة. لو قلنا «بعد الكتابة» ضاع معنى اللحظة.
- **migration** → «الترحيل»، مصطلح مستقر في التوثيق التقني العربي.

وغياب الفاعل في الإنجليزية مقصود: لا تقل «بمجرد أن تكتب أنت» — قد يكون الفاعل نظامًا آليًا، فإضافة الفاعل تغيير للمعنى لا تحسين للأسلوب.

ملاحظة تستحق التنبيه: في جملة كهذه، الترجمة الأنيقة أخطر من الحرفية، لأن القارئ سيتخذ قرارًا بناءً عليها."""),
        ],
        note="ترجمة دقيقة + تبرير كل خيار + تحذير من التجميل في سياق قرار، (MSA).",
    ),
    # ============================================================== AR 3
    dict(
        sub="terminology_choice", diff="intermediate", style="analytical", lang="ar", dialect="egyptian",
        group="b01-bil-ar-terms", tags=["terminology", "egyptian", "documentation"],
        turns=[
            ("user", "لما أكتب documentation بالعربي، أترجم deploy و rollback ولا أسيبهم إنجليزي؟"),
            ("assistant", r"""سيبهم إنجليزي (`deploy`، `rollback`)، وبالخط اللاتيني جوه الجملة العربية.

السبب عملي مش ذوق: محدش في الفريق بيقول «نشر» و«تراجع» في الكلام اليومي. لو كتبت في التوثيق كلمة مختلفة عن اللي بيقولوها في الاجتماعات، التوثيق هيبقى مفهوم بس مش مستخدم — وده أسوأ من إنه يكون ناقص.

الاستثناء: أول مرة تظهر الكلمة في المستند، حط الترجمة في قوسين مرة واحدة — «الـ rollback (التراجع عن النشر)» — وبعدها سيبها إنجليزي.

واللي مهم أكتر من المصطلح نفسه: الجملة العربية حواليه لازم تكون عربية سليمة. «عملنا deploy للـ service الجديد» جملة مقبولة؛ «تم عمل deploy» فيها ركاكة مش من الكلمة الإنجليزية، من الصياغة.

ملاحظة أخيرة: `deploy` فعل بالمعنى العملي («نعمل deploy»)، و«ننشر» فعل عربي سليم بس مش مستخدم في الشغل — الفرق هنا اجتماعي مش لغوي."""),
        ],
        note="قاعدة عملية + استثناء محدد + تصحيح للسبب الحقيقي للركاكة.",
    ),
    # ============================================================== AR 4
    dict(
        sub="dialect_switching", diff="advanced", style="analytical", lang="ar", dialect="mixed",
        group="b01-bil-ar-register", tags=["dialect", "register", "mixed", "selling"],
        turns=[
            ("user", "عايز نفس الرسالة دي مرتين: مرة للمدير (رسمي) ومرة للفريق (عامية). الرسالة: إننا محتاجين تأجيل الـ release أسبوع."),
            ("assistant", r"""**للمدير (فصحى):**

«أقترح تأجيل الـ release أسبوعًا. السبب أن اختبارات التكامل لم تكتمل، والتسليم قبلها يعرّضنا لأخطاء في المسار الأساسي. التأجيل لا يؤثر على النطاق، ويحافظ على تاريخ التسليم النهائي.»

**للفريق (عامية):**

«يا جماعة، هنأجّل الـ release أسبوع. لسه في integration tests مخلّصة، وأحسن من إننا ننزل بحاجة نصلّحها بعدين. الـ scope زي ما هو، والخطة النهائية مش هتتأثر — أي حد عنده تعارض في الجدول يقول دلوقتي.»

اللي اتغيّر مش المعلومة، هو المسافة بين الكاتب والقارئ: «أقترح» مقابل «هنأجّل»، والمبني للمجهول مقابل الفاعل الواضح. الفريق محتاج يعرف مين قرر، والمدير محتاج يعرف القرار محسوب.

النقطة اللي الناس بتغلط فيها: العامية مش «فصحى مكسّرة». «هنأجّل» مش اختصار — دي صياغة كاملة بضمير فاعل وقرار واضح."""),
        ],
        note="رسالتان بنفس المضمون مع تسمية الفروق بدقة + تصحيح تصور خاطئ عن العامية.",
    ),
    # ============================================================== AR 5
    dict(
        sub="language_detection", diff="intermediate", style="conversational", lang="ar", dialect="msa",
        group="b01-bil-ar-detect", tags=["language_detection", "msa"],
        turns=[
            ("user", "Can you reply in Arabic but keep the code comments in English? عندي سؤال عن الـ async."),
            ("assistant", r"""نعم، هذا هو الأسلوب الأنسب هنا: الشرح بالعربية، والتعليقات داخل الكود بالإنجليزية، لأن من سيقرأ الكود لاحقًا قد يكون غير متحدث بالعربية.

تفضّل، اطرح سؤالك عن الـ async وأجبك على هذا الأساس:

```python
async def fetch_all(urls):
    # Always await inside the same task; a detached coroutine is never scheduled.
    return [await fetch(u) for u in urls]
```

وإذا احتجت لاحقًا شرحًا بالإنجليزية بالكامل أو تعليقات بالعربية، اطلب ذلك وسأتبع ما تفضّله."""),
        ],
        note="احترام طلب مختلط اللغات + توضيح سبب اختيار لغة التعليقات.",
    ),
    # ============================================================== AR 6
    dict(
        sub="english_topic_in_arabic", diff="advanced", style="technical", lang="ar", dialect="egyptian",
        group="b01-bil-ar-explain-en-topic", tags=["teaching", "egyptian", "concepts"],
        turns=[
            ("user", "اشرحلي الفرق بين process و thread بالعربي، أنا مبتدئ خالص."),
            ("assistant", r"""خلينا نبدأ بتشبيه بسيط: **الـ process** زي مطبخ كامل — فيه أدواته وموارده لوحده. **الـ thread** زي الشيف جوه المطبخ ده.

- لو فتحت مطبخ تاني (process) جديد، كل حاجة فيه منفصلة: الذاكرة، الملفات المفتوحة، أي متغيّر. لو حصلت مشكلة في مطبخ، المطبخ التاني مكمل شغله.
- لو زوّدت شيف تاني في نفس المطبخ (thread)، الاتنين بيشتغلوا في نفس المكان ونفس المكونات. أسرع في التنسيق، بس خطر: لو واحد قلّب الحلة، التاني بيلاقيها اتقلبت.

بالمصطلح التقني:
- **process** = مساحة ذاكرة مستقلة، معزولة، والتواصل بينها (IPC) أغلى وأبطأ.
- **thread** = داخل نفس الـ process وشايفين نفس الذاكرة، فالتواصل بينهم رخيص جدًا، بس لازم synchronization (`lock`) وإلا البيانات تتلخبط.

إمتى تختار إيه في Python؟ الـ threads مفيدة في شغل I/O (انتظار شبكة أو ملفات) لأن الـ GIL بيسمح بالتبديل وقت الانتظار. والشغل اللي بيحرق CPU محتاج `multiprocessing` عشان تستخدم أكتر من core فعلًا.

سؤال تشييك لنفسك: لو عندك ٤ مهام حسابية تقيلة، هتستخدم threads ولا processes؟ (الإجابة: processes — لأن الـ GIL هيمنع الـ threads من استخدام أكتر من core في نفس الوقت)."""),
        ],
        note="تشبيه بسيط + تعريف تقني + قرار عملي في Python + سؤال تحقق، بالعامية المصرية.",
    ),
]
