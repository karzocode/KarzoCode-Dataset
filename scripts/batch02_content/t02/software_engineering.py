"""Ten additional engineering scenarios: recovery, scale and maintainability."""
from functools import partial
from .. import E
S = partial(E, "t02")

EXAMPLES = [
    S("scalability", "a", "en", "backpressure-overload", "Workers consume jobs slower than producers generate them. Why isn't increasing queue capacity a complete scaling plan?",
      "A bigger queue delays overload and increases waiting time; it doesn't increase service rate. Measure arrival rate, processing rate, queue age, and retry load. Bound capacity, apply backpressure or admission control, define priority and expiry, and scale the actual bottleneck. Test sustained overload and recovery, not only a short burst.",
      follow=("Should we retry immediately when the queue is full?", "That can amplify load. Use a bounded retry budget with backoff where retry is appropriate, or reject with a clear retry contract. Distinguish temporary overload from invalid jobs that will never succeed.")),
    S("solid", "b", "en", "interface-segregation", "A read-only reporting client must implement save and delete methods to use a repository interface. What design issue does that suggest?",
      "The interface bundles capabilities the client doesn't need. Separate a query-facing contract from mutation capabilities where the use cases justify it. Avoid inventing dozens of one-method interfaces without a real boundary; the goal is useful, stable dependencies, not maximum abstraction count."),
    S("testing_strategy", "i", "en", "contract-provider", "A mocked payment provider always succeeds, but production fails after a provider response field changes. What's missing?",
      "Keep business tests with controlled doubles, but add provider contract checks against documented examples and a supported sandbox where available. Validate response schema and unknown states, test timeout and malformed responses, and monitor integration failures. Sandbox success doesn't guarantee production availability or all edge cases."),
    S("deployment", "a", "en", "rollback-data", "We can roll application code back instantly. Does that make a release with an irreversible data rewrite safe?",
      "No. Old code may no longer understand rewritten data. Separate code rollback from data recovery, prove compatibility windows, test restore procedures and reconciliation, and define go/no-go checks before the rewrite. A backup isn't a recovery plan until restoration time and correctness have been exercised.",
      follow=("Can a feature flag undo the data rewrite?", "Not by itself. It can change code paths, but transformed or deleted data needs a compatible reverse operation, retained originals, or recovery from a verified source. Document those separately.")),
    S("observability", "i", "en", "metric-cardinality", "We put user IDs and request IDs in metric labels, and monitoring costs exploded. What should change?",
      "Those unbounded labels create high cardinality. Keep metrics on bounded dimensions such as operation and status class. Use appropriately controlled logs or traces for per-request investigation, with sampling and privacy controls. Removing labels trades detail for tractability; verify aggregate signals still answer operational questions."),
    S("maintainability", "b", "en", "abstraction-timing", "Two functions share five lines today. Should I immediately build a generic framework for them?",
      "Not automatically. Compare why they change and whether the shared contract is stable. Small duplication can be cheaper than an abstraction full of mode flags. Extract a focused helper when the common concept is clear, and keep tests around each caller's distinct behaviour."),
    S("security_review", "i", "eg", "object-authorization", "الـ endpoint بيتأكد إن المستخدم logged in وبياخد document ID من URL. كده حماية كفاية؟",
      "لأ. لازم تحقق صلاحية المستخدم على المستند نفسه في كل عملية، بما فيها القراءة والتعديل والتنزيل. طبّق التقييد في مسار الوصول للبيانات، ومتثقش في ID جاي من العميل. اختبر مستخدم يحاول مورد مستخدم تاني، وحالات المشاركة وسحب الصلاحية، من غير كشف بيانات المورد في رسالة الخطأ."),
    S("performance_analysis", "i", "eg", "capacity-test", "اختبار load بمستخدم واحد سريع. ينفع أستنتج إن الخدمة هتستحمل ألف مستخدم؟",
      "لأ. صمّم workload واقعي بخلطة عمليات وبيانات وحجم تزامن، وارفع الحمل تدريجيًا مع قياس throughput وtail latency والأخطاء والتشبع. راقب الـ DB والاتصالات والذاكرة، واختبر recovery بعد الضغط. نجاح طلب منفرد مش قياس capacity."),
    S("technical_documentation", "b", "ms", "runbook-actionable", "كيف أجعل runbook لانقطاع خدمة قابلًا للاستخدام تحت الضغط؟",
      "حدّد الأعراض ومعايير التأكد، وخطوات تشخيص آمنة مع نتائج متوقعة، وإجراءات تخفيف وحدود صلاحياتها، وشروط التوقف والتصعيد، ثم التحقق من التعافي. ميّز القراءة عن الأوامر المغيّرة للحالة، واختبر الدليل دوريًا دون وضع أسرار داخله."),
    S("architecture", "i", "mx", "cache-invalidation", "بنحط نتائج permissions في cache طويل عشان الأداء. نحدد policy إزاي من غير ما نخفي خطر سحب الصلاحية؟",
      "حدد زمن قبول الصلاحية القديمة حسب المخاطر، وطريقة invalidation عند السحب وتغيير العضوية، وسلوك فقد الاتصال بالمصدر. استخدم مفاتيح تشمل tenant/version المناسبين، واختبر سحب صلاحية مع cache دافئ. TTL حل لتحديد مدة stale data، مش ضمان فوري إن الصلاحية المسحوبة اختفت."),
]
