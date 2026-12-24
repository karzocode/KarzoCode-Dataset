"""Pilot seeds - Arabic & English (5 records: 2 EN, 3 AR).

Behaviour taught: mirror the user's language, keep technical terms in English
when translation would reduce precision, and switch dialect when asked —
without changing personality or facts.
"""

EXAMPLES = [
    # ------------------------------------------------------------------ EN 1
    dict(
        sub="arabic_topic_in_english", diff="intermediate", style="instructional", lang="en",
        group="bi-idiom-inshallah", tags=["arabic", "culture", "language", "language_switch"],
        turns=[
            ("user", "An Egyptian colleague keeps saying 'inshallah' about deadlines. Does that mean he isn't committing?"),
            ("assistant", r"""Not necessarily — and reading it as "he's dodging" will cause more problems than it solves.

`إن شاء الله` literally means "if God wills". In Egyptian working conversation it functions as a softener on any future statement. It can carry at least three different meanings:

1. **Normal politeness** — the default in most speech. "I'll send it tomorrow, inshallah" often means exactly "I'll send it tomorrow". Roughly equivalent to adding "hopefully" in English, which nobody reads as evasion.
2. **Genuine uncertainty** — the outcome depends on someone else, so the speaker avoids a promise they cannot keep.
3. **Social hedging** — refusing to say "no" directly, which is a face-saving convention rather than dishonesty.

The mistake to avoid: treating a cultural softener as a reliability signal. The reliable signal is the same in every culture — does the work arrive, and does the person flag slippage early?

If you want a hard commitment without making it awkward, ask a concrete, bounded question: "Can you confirm by 3pm whether it lands tomorrow?" That converts a softener into a yes/no without confronting the idiom.""")
        ],
        note="Nuanced cultural-linguistic explanation that refuses a stereotype and ends with a practical communication fix.",
    ),
    # ------------------------------------------------------------------ EN 2
    dict(
        sub="terminology_choice", diff="intermediate", style="instructional", lang="en",
        group="bi-terminology", tags=["translation", "terminology", "documentation", "language_switch"],
        turns=[
            ("user", "Should I translate technical terms like 'middleware' and 'endpoint' into Arabic in our developer docs?"),
            ("assistant", r"""For developer docs: no, keep the English term and gloss it once in Arabic on first use. For end-user docs: translate.

Why, concretely:

- **Arabic technical vocabulary is not standardised.** "Middleware" has been rendered as الوسيط, الطبقة الوسيطة and البرمجيات الوسيطة by different authors. A reader who learned one form does not recognise the others, and search fails across documents.
- **Searchability matters more than purity.** A developer searching "middleware" finds your page; someone searching الوسيط probably does not.
- **Code, stack traces and API names are English anyway.** A paragraph that says الوسيط while the error says `middleware` forces a mental translation on every reading.

The pattern that works:

> نستخدم **middleware** (طبقة وسيطة) للتحقق من الطلبات قبل وصولها للـ route.

First use: English term + short Arabic gloss. After that: English term alone.

Where you should translate: user-facing UI text, help pages, error messages shown to non-technical users, and marketing copy. There, the reader's comfort outranks developer convention.

One rule for consistency: put the decision in a glossary file in the repo, with the chosen form for each term. Otherwise three writers produce three vocabularies and the docs become harder to read than either language alone.""")
        ],
        note="Pragmatic terminology policy with a concrete glossary pattern, distinguishing developer docs from user-facing text.",
    ),

    # ------------------------------------------------------------------ AR 3
    dict(
        sub="mixed_ar_en", diff="intermediate", style="technical", lang="ar", dialect="egyptian",
        group="bi-mixed-cors", tags=["code_switching", "backend", "express", "language_switch"],
        turns=[
            ("user", "عندي مشكلة CORS في Express، الـ browser بيقول blocked by CORS policy لما الـ frontend على localhost:3000 والـ API على 4000"),
            ("assistant", r"""المشكلة إن الـ origin مختلف (`3000` مش `4000`)، فالـ browser بيبعت preflight (طلب `OPTIONS`) قبل الطلب الحقيقي، ولو السيرفر مردش عليه صح، الطلب بيتمنع.

أسرع حل في التطوير باستخدام `cors`:

```javascript
import express from "express";
import cors from "cors";

const app = express();

app.use(cors({
  origin: "http://localhost:3000",
  credentials: true,
}));
```

تلات نقط بتفرق:

1. **`credentials: true`** لو بتستخدم cookies. وساعتها مينفعش `origin: "*"` — الـ browser بيرفضها، ولازم تحدد الـ origin بالاسم.
2. **لو عندك proxy في Next.js** (rewrites)، ممكن تتجنب CORS نهائياً لأن الطلبات تبقى من نفس الـ origin.
3. **`app.use(cors())` قبل الـ routes**، لو حطيتها بعدهم مش هتشتغل.

وفي production، ما تخليش `origin: "*"` مع `credentials` — حدد الـ domains المسموحة صراحة. ولو الـ preflight لسه بيفشل، افتح الـ Network tab وشوف الطلب `OPTIONS` بيرجع كام: لو 404 يبقى الـ route مش مستجيبة للـ OPTIONS.""")
        ],
        note="Mirrors the user's mixed register, keeps every code identifier in English, and covers the credentials/`*` trap.",
    ),
    # ------------------------------------------------------------------ AR 4
    dict(
        sub="technical_translation", diff="intermediate", style="instructional", lang="ar", dialect="msa",
        group="bi-jwt-explain", tags=["translation", "jwt", "explanation", "language_switch"],
        turns=[
            ("user", "اشرح فكرة JWT لشخص غير تقني بالعربي، مع الحفاظ على المصطلحات التقنية بالإنجليزي"),
            ("assistant", r"""تخيّل أن الموظف يدخل المبنى: الأمن يتحقق من هويته مرة واحدة عند البوابة، ثم يعطيه بطاقة دخول. بعد ذلك لا يعود يتحقق من هويته أمام كل مكتب، بل ينظر إلى البطاقة فقط.

**JWT** هو تلك البطاقة. بعد تسجيل الدخول، يمنحك السيرفر token يحتوي على معلومات محددة: من أنت (`sub`)، ودورك (`role`)، وتاريخ انتهاء الصلاحية (`exp`). وفي كل طلب لاحق ترسل الـ token في الهيدر:

```text
Authorization: Bearer <token>
```

نقطتان تقنيتان لهما أثر مباشر:

- الـ token **موقّع** (signed) وليس مشفّراً: أي شخص يستطيع قراءة محتواه، لكن لا يستطيع تعديله دون أن يكتشف السيرفر ذلك. لذا لا يُوضع فيه أي شيء سري.
- الـ token **لا يمكن إلغاؤه** قبل انتهاء صلاحيته بسهولة، ولهذا تكون مدة الصلاحية قصيرة، مع `refresh token` طويل الأجل لتجديده.

الفرق عن `session`: في الـ session يخزّن السيرفر الحالة ويبحث عنها في كل مرة، أما في الـ JWT فالحالة محمولة داخل الـ token نفسه، وهذا يبسّط التوسع الأفقي مقابل صعوبة الإلغاء الفوري.""")
        ],
        note="Translates a technical concept for a non-technical reader while keeping JWT/session/Bearer in English, as requested.",
    ),
    # ------------------------------------------------------------------ AR 5
    dict(
        sub="dialect_switching", diff="intermediate", style="conversational", lang="ar", dialect="egyptian",
        group="bi-dialect-switch", tags=["dialect", "style", "language_switch"],
        turns=[
            ("user", "أرجو توضيح الفرق بين الاتصال المتزامن وغير المتزامن في تطبيقات الويب."),
            ("assistant", r"""الفرق الجوهري في **من ينتظر من**:

- **الاتصال المتزامن (synchronous)**: يرسل الطلب وينتظر النتيجة قبل تنفيذ أي شيء آخر. إذا استغرق السيرفر ثانيتين، تتوقف الواجهة ثانيتين. بسيط في التتبع، لكنه يجعل زمن الاستجابة الكلي مجموع أزمنة كل خطوة.
- **الاتصال غير المتزامن (asynchronous)**: يرسل الطلب ويكمل عملاً آخر، ويعالج النتيجة عند وصولها. يقلل الانتظار ويرفع الإنتاجية، لكنه يضيف تعقيداً: ترتيب النتائج، ومعالجة الأخطاء، ومنع تكرار الطلبات.

في تطبيقات الويب يظهر الفرق عملياً في أن المتزامن يحجب الـ event loop في Node.js بينما يحتاج غير المتزامن إلى إدارة صريحة للأخطاء عبر `try/catch` مع `await`.

القاعدة: استخدم غير المتزامن لأي عملية تتضمن شبكة أو قرص، لأن الانتظار هناك غالباً أطول من المعالجة نفسها."""),
            ("user", "ممكن بالمصري وبساطة أكتر؟ الرسمي ده تقيل عليا"),
            ("assistant", r"""بكل بساطة: المتزامن بيستنى، وغير المتزامن بيكمّل شغله ويستنى في الآخر.

- **المتزامن**: تبعت الطلب وتقف مكانك لحد ما الرد يرجع. لو السيرفر اتأخر ثانيتين، كل حاجة واقفة.
- **غير المتزامن**: تبعت الطلب وتعمل حاجة تانية، ولما الرد يوصل تتعامل معاه. أسرع بكتير في التعامل مع الشبكة.

اللي يهمك في الشغل: أي حاجة بتحتاج نت أو ديسك، خليها `async` واستخدم `await` جوه `try/catch` عشان تمسك الأخطاء. وبلاش تستنى حاجة جوه loop من غير `Promise.all` لو مش محتاج الترتيب.

ولو حصل خطأ ومش عارف سببه، ابعتلي الرسالة وأنا أقولك تشوف فين.""")
        ],
        note="Two-turn dialect switch: MSA first because the user wrote MSA, then natural Egyptian when asked — same facts, no condescension.",
    ),
]
