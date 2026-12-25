"""15 original cross-language rows for b01/t14."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t14", "bilingual", [
    ("mixed_ar_en", "backup-copy-ar", "Translate «تم حفظ نسخة احتياطية» for a backup notification.", "Backup saved successfully.", ("Make it friendlier.", "Your backup has been saved successfully.")),
    ("technical_translation", "server-timeout-ar", "Translate «انتهت مهلة الاتصال بالخادم» into English for an error message.", "The connection to the server timed out."),
    ("dialect_switching", "marhaban-ahlan-ar", "Explain in English the difference between «مرحبًا» and «أهلًا».", "Both greet someone, but «مرحبًا» can sound more formal while «أهلًا» is widely used in both casual and formal settings."),
    ("language_detection", "arabizi-hello-ar", "What language is 'ahlan, 3ayez msaceh?' Answer in English.", "It is Egyptian Arabic written in Latin letters, asking for help.", ("Is the meaning clear without context?", "The greeting is clear, but the request may need context to identify exactly what help is needed.")),
    ("arabic_topic_in_english", "arabic-definite-ar", "In English, explain the Arabic definite article «ال».", "«ال» marks a noun as definite, roughly corresponding to 'the' in English."),
    ("english_topic_in_arabic", "backup-term-ar", "In English, explain why 'backup' is often kept in English in Arabic technical writing.", "Backup is a common technical term, so keeping it preserves clarity for readers familiar with the tools."),
    ("terminology_choice", "cancel-back-ar", "In English, explain when «إلغاء» is better than «رجوع».", "Use «إلغاء» when stopping the current action, and «رجوع» when returning to a previous screen."),
    ("mixed_ar_en", "backup-created-ar", "Translate «تم إنشاء النسخة الاحتياطية» into English.", "Backup created successfully."),
    ("technical_translation", "please-hold-ar", "Translate «يرجى البقاء على الخط» into English for a support message.", "Please hold while we assist you."),
    ("technical_translation", "file-saved-ar", "ترجم 'File saved' إلى رسالة نجاح بالمصري.", "اتحفظ الملف بنجاح."),
    ("dialect_switching", "marhaban-formal-ar", "إزاي أرحب بضيوف بطريقة رسمية؟", "استخدم «مرحبًا بكم» أو «أهلًا وسهلًا بكم» حسب المناسبة.", ("ولصديق قديم؟", "مع صديق قديم، «أهلًا بيك» أو «إزيك يا صاحبي» أنسب.")),
    ("terminology_choice", "cancel-back-ar", "متى أستخدم «إلغاء» بدل «رجوع»؟", "استخدم «إلغاء» لإيقاف العملية الحالية، و«رجوع» للعودة للشاشة السابقة."),
    ("mixed_ar_en", "report-generated-ar", "ترجم: Report generated.", "تم إنشاء التقرير."),
    ("language_detection", "mixed-status-ar", "الجملة «saved، تم الحفظ» فيها لغتين، إيه وصفها؟", "وصفها نص مختلط عربي-إنجليزي، لأن كل جزء بيستخدم لغة مختلفة."),
    ("english_topic_in_arabic", "server-term-ar", "لماذا نترك «Server» بالإنجليزية في النصوص العربية التقنية؟", "لأنه مصطلح تقني شائع، وتركه بالإنجليزية يطابق المصطلحات المستخدمة في الوثائق."),
])
