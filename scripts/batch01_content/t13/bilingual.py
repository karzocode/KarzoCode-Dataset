"""15 original cross-language rows for b01/t13."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t13", "bilingual", [
    ("mixed_ar_en", "local-copy-ar", "Translate «تم حفظ النسخة المحلية» for a settings toast.", "Local copy saved.", ("Make it friendlier.", "Your local copy has been saved successfully.")),
    ("technical_translation", "connection-lost-ar", "Translate «انقطع الاتصال بالشبكة» into English for an error banner.", "The network connection was lost."),
    ("dialect_switching", "salam-alaykum-ar", "Explain in English when «السلام عليكم» is appropriate.", "It is a traditional Arabic greeting often used in formal or religious contexts. In casual Egyptian chat, «أهلاً» or «صباح الخير» may feel more natural."),
    ("language_detection", "arabizi-question-ar", "What language is '3ayez msaceh, lo7?' Answer in English.", "It is Egyptian Arabic written in Latin letters, asking for help urgently.", ("Is it formal?", "No, it is casual and direct.")),
    ("arabic_topic_in_english", "broken-plural-ar", "In English, explain why Arabic has broken plurals.", "Broken plurals change the internal pattern of a noun rather than simply adding a suffix, as in «كتاب» becoming «كتب»."),
    ("english_topic_in_arabic", "cache-term-ar", "In English, explain why 'cache' is kept in English in Arabic developer docs.", "Cache is an established technical term, so retaining it matches the vocabulary developers use."),
    ("terminology_choice", "back-label-ar", "In English, explain why «رجوع» is better than «إلغاء» for returning to a previous screen.", "«رجوع» means going back, while «إلغاء» means stopping an action. Use the label that matches the actual result."),
    ("mixed_ar_en", "file-updated-ar", "Translate «تم تحديث الملف» into English.", "File updated successfully."),
    ("technical_translation", "please-wait-ar", "Translate «يرجى الانتظار» into English for a short progress message.", "Please wait a moment."),
    ("technical_translation", "settings-restored-ar", "ترجم 'Settings restored' إلى رسالة نجاح بالمصري.", "الإعدادات اترجعت."),
    ("dialect_switching", "salam-formal-ar", "إزاي أرحب بضيوف في مناسبة رسمية؟", "استخدم «السلام عليكم ورحمة الله» أو «أهلاً وسهلاً بكم» حسب المناسبة.", ("وفي دردشة عادية؟", "في الدردشة العادية، «أهلاً بيك» أو «صباح الخير» أنسب.")),
    ("terminology_choice", "back-cancel-ar", "ما الفرق بين «رجوع» و«إلغاء» في واجهة التطبيق؟", "رجوع بيرجع للشاشة السابقة، وإلغاء بيقصد إيقاف العملية. اختر الكلمة حسب نتيجة الزر."),
    ("mixed_ar_en", "download-started-ar", "ترجم: Download started.", "بدأ تحميل الملف الآن."),
    ("language_detection", "mixed-greeting-ar", "الجملة «good morning، صباح الخير» فيها لغتين، إيه وصفها؟", "وصفها نص ثنائي اللغة، لأن المعنى متكرر بلغتين."),
    ("english_topic_in_arabic", "api-term-ar", "لماذا نترك «API» بالإنجليزية في Documentation العربية؟", "لأنه مصطلح تقني شائع، وتركه بالإنجليزية يطابق المصطلحات التي يستخدمها المطورون."),
])
