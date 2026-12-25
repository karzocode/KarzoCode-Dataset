"""15 original cross-language rows for b01/t12."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t12", "bilingual", [
    ("mixed_ar_en", "text-copied-ar", "Translate «تم نسخ النص إلى الحافظة» for a notification.", "Text copied to clipboard.", ("Make it shorter.", "Text copied successfully.")),
    ("technical_translation", "server-offline-ar", "Translate «الخادم غير متاح حاليًا» into English for a status page.", "The server is currently unavailable."),
    ("dialect_switching", "ahlan-marhaban-ar", "Explain in English when «أهلًا» and «مرحبًا» are interchangeable.", "Both are common greetings, but «مرحبًا» often sounds slightly more formal. Choose based on the setting and audience."),
    ("language_detection", "arabizi-numbers-ar", "What language is '2ayak, 3ayiz msaceh?' Answer in English.", "It is Egyptian Arabic written in Latin letters, asking for help or a favour in a casual way.", ("Does the script prove the language?", "No, Latin letters can represent many languages; the wording gives the main clue.")),
    ("arabic_topic_in_english", "arabic-root-ar", "In English, explain an Arabic root with one example.", "An Arabic root is a set of consonants that carries a related meaning. For example, «كتب» appears in words about writing."),
    ("english_topic_in_arabic", "debug-brand-ar", "In English, explain why 'debug' is often left untranslated in Arabic documentation.", "It is a technical verb used by developers, so leaving it in English preserves the term they will encounter in tools."),
    ("terminology_choice", "remove-label-ar", "In English, explain why «إزالة» may be better than «حذف» for a reversible list action.", "«إزالة» sounds less final than «حذف» and better matches an action that can be undone."),
    ("mixed_ar_en", "dark-mode-ar", "Translate «تم تفعيل الوضع الليلي» into English.", "Dark mode has been enabled."),
    ("technical_translation", "wait-processing-ar", "Translate «يرجى الانتظار أثناء المعالجة» into English for a progress message.", "Please wait while it is being processed."),
    ("technical_translation", "text-copied-ar", "ترجم 'Text copied' إلى رسالة نجاح بالمصري.", "اتنسخ النص بنجاح."),
    ("dialect_switching", "ahlan-formal-ar", "إزاي أرحب بضيوف رسميين بالمصري؟", "قول «أهلًا وسهلًا بكم» بصياغة مهذبة، أو استخدم «مرحبًا بكم» في سياق رسمي.", ("والصديق القريب؟", "مع صديق قريب، «أهلًا يا صديقي» أو «أهلًا بيك» طبيعي.")),
    ("terminology_choice", "archive-delete-ar", "ما الفرق بين «أرشفة» و«حذف» في تطبيق؟", "الأرشفة تحفظ العنصر للرجوع إليه لاحقًا، أما الحذف فيزيله من الواجهة. استخدم الأرشفة لما تحتاج استرجاعه."),
    ("mixed_ar_en", "enable-dark-mode-ar", "ترجم: Please enable dark mode.", "يرجى تفعيل الوضع الليلي."),
    ("language_detection", "mixed-message-ar", "الجملة «hello، إزايك؟» فيها لغتين، إيه وصفها الأنسب؟", "وصفها الأنسب نص مختلط عربي-إنجليزي، لأن كل جزء بيستخدم لغة مختلفة."),
    ("english_topic_in_arabic", "github-brand-ar", "لماذا نترك «GitHub» بالإنجليزية في Docs العربية؟", "لأنه اسم منصة معروفة، وتركه بالإنجليزية يحافظ على اسمه ويمنع اللبس."),
])
