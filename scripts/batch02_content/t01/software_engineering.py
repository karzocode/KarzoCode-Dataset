"""Ten engineering decisions with explicit validation criteria."""
from functools import partial
from .. import E
S = partial(E, "t01")

EXAMPLES = [
    S("architecture", "a", "en", "outbox-boundary", "A service commits an order then publishes an event. A crash between them loses the event. Design a fix without claiming magical exactly-once delivery.",
      "Write the order and an outbox entry in the same database transaction. A separate publisher retries unsent entries, and consumers deduplicate by stable event ID. Marking a publish complete can race with a crash, so duplicate delivery remains possible. Monitor outbox age, backlog, and repeated failures; test crashes before commit and after broker acceptance.",
      follow=("Can I mark it sent before publishing to avoid duplicates?", "That trades duplicates for lost events if the publisher crashes before sending. Prefer retryable publication and idempotent consumers; reconcile ambiguous outcomes rather than claiming the gap vanished.")),
    S("clean_code", "b", "en", "name-domain", "Review a function named process(data) that validates an address, sends an email, and updates a billing record.",
      "The name hides three separate responsibilities and failure modes. Give the use case a domain name, extract validation and external boundaries, and make the sequence explicit. Don't split mechanically into tiny functions without contracts; test what happens if email succeeds but the billing write fails."),
    S("testing_strategy", "i", "en", "test-layers", "Which tests should cover a new repository adapter without repeating every domain test against a real database?",
      "Keep domain rules in fast tests against a defined repository contract. Run adapter integration tests for real constraints, transactions, query semantics, and mapping. Add a few end-to-end journeys for wiring. A fake repository can support domain tests, but it doesn't prove the database adapter respects the contract."),
    S("deployment", "a", "en", "expand-contract", "Deploy a rename of a heavily used database column while old and new application versions overlap.",
      "Use expand/contract: add the new representation compatibly, deploy code that tolerates overlap, backfill with progress checks, switch reads after verification, then remove old writes and finally the old column. Plan consistency during dual writes and rollback compatibility. Test mixed versions and interrupted backfills; a rename-only migration can break live old instances.",
      follow=("Can I drop the old column as soon as one new instance is healthy?", "No. Other instances, workers, scripts, or rollback versions may still depend on it. Establish that all readers/writers have migrated and the rollback window has closed before contraction.")),
    S("observability", "i", "en", "latency-slo", "Our dashboard shows average latency only. What would make it useful for a user-facing API objective?",
      "Define the user-visible operation, latency threshold, success criteria, and time window. Track the fraction meeting the objective plus error rates and latency distribution, separated by important routes or cohorts. Document exclusions. An average can hide a slow tail and doesn't directly measure how many requests met the goal."),
    S("modularity", "b", "en", "dependency-direction", "Explain why a core pricing rule shouldn't import the web framework's request object.",
      "It couples a domain rule to one transport and complicates tests and reuse. Parse and validate the request at the boundary, then pass explicit domain values into the pricing function. Keep authentication and transport concerns at their proper boundaries without duplicating business rules."),
    S("code_review", "i", "eg", "review-transaction", "براجع PR بيعمل delete ثم insert بدل update لبيانات عميل. أسأل عن إيه؟",
      "اسأل عن ثبات الـ ID، والعلاقات الخارجية، والـ audit trail، والـ triggers، وحالة الفشل بين العمليتين. اطلب test يثبت العقد المقصود ويفحص rollback والتزامن. ممكن يكون replacement مقصود، بس متتعاملش مع العمليتين كأنهم update مكافئ تلقائيًا."),
    S("technical_debt", "i", "eg", "debt-evidence", "عايز أقنع الفريق يسدد technical debt بدل ما أقول الكود وحش وخلاص.",
      "اربط الدين بتكلفة مقاسة: زمن تعديل متكرر، عيوب، أو تأخر نشر. اقترح جزء محدود وتحسين واضح، وحدد معيار توقف ومقياس قبل وبعد. تغيير أسلوب الكود لمجرد الذوق مش نفس إزالة سبب بيعطل التسليم."),
    S("technical_documentation", "b", "ms", "adr-minimal", "ما الحد الأدنى المفيد لسجل قرار معماري صغير؟",
      "اكتب السياق والقيود، والقرار وحالته وتاريخه، والبدائل الجدية، والعواقب والمقايضات. اربط الأدلة عند وجودها، وحدد ما قد يستدعي إعادة النظر. لا تحوّل السجل إلى شرح لكل تفاصيل التنفيذ؛ الهدف حفظ سبب القرار."),
    S("ci_cd", "i", "mx", "artifact-promotion", "الـ CI بيبني image جديدة في كل environment. ليه promote لنفس artifact ممكن يكون أحسن؟",
      "عشان اللي اختبرته يبقى نفسه اللي بتنشره، بدل builds مختلفة بسبب وقت أو dependencies. ابنِ artifact مرة بمعرّف غير قابل للتغيير، واختبره ثم رقّه. خلي config البيئة منفصلة مع تحقق توافق، ووثّق أي migrations وصلاحيات مطلوبة؛ نفس artifact مش ضمان إن كل البيئات متطابقة."),
]
