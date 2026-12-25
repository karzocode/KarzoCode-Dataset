"""15 original cross-language rows for b01/t17."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t17", "bilingual", [
    ("mixed_ar_en", "notifications-enabled-ar", "Translate «تم تفعيل الإشعارات» for a settings notification.", "Notifications enabled.", ("Make it friendlier.", "Your notifications have been enabled successfully.")),
    ("technical_translation", "page-not-found-ar", "Translate «تعذر العثور على الصفحة» into English for a 404 message.", "The page could not be found."),
    ("dialect_switching", "ahlan-vs-marhaban-ar", "Explain in English when «أهلًا» is more suitable than «مرحبًا».", "«أهلًا» is a broad welcome that works in many settings. «مرحبًا» may sound slightly more formal, so choose based on context."),
    ("language_detection", "arabizi-question-ar", "What language is '3amil eh, 2ayez msaceh?' Answer in English.", "It is Egyptian Arabic written in Latin letters, asking how someone is and requesting help.", ("Is it formal?", "No, it is informal and direct.")),
    ("arabic_topic_in_english", "verb-agreement-ar", "In English, explain Arabic verb agreement with one example.", "The verb agrees with its subject in person, number and gender. For example, «كتبَ الطالبُ» uses the masculine singular form."),
    ("english_topic_in_arabic", "download-term-ar", "In English, explain why 'download' is often kept in English in Arabic technical text.", "Download is a widely used technical term, so retaining it matches the vocabulary of the interface."),
    ("terminology_choice", "archive-delete-ar", "In English, explain when «أرشفة» is better than «حذف».", "Use «أرشفة» when you want to keep an item for later reference, and «حذف» when you want to remove it permanently."),
    ("mixed_ar_en", "window-closed-ar", "Translate «تم إغلاق النافذة» into English.", "Window closed successfully."),
    ("technical_translation", "downloading-file-ar", "Translate «جارٍ تحميل الملف» into English for a progress message.", "Downloading the file."),
    ("technical_translation", "message-sent-ar", "ترجم 'Message sent' إلى رسالة نجاح بالمصري.", "الرسالة اتبعتت."),
    ("dialect_switching", "formal-evening-ar", "إزاي أحيّي ضيف في مساء رسمي؟", "استخدم «مساء الخير» أو «أهلاً وسهلاً بكم» بصياغة مهذبة.", ("ولصديق في الدردشة؟", "مع صديق، «مساء الخير يا صاحبي» أو «إزيك» أنسب.")),
    ("terminology_choice", "update-edit-ar", "ما الفرق بين «تحديث» و«تعديل» في واجهة؟", "تحديث يعني جلب النسخة الأحدث، وتعديل يعني تغيير المحتوى الحالي. استخدم الكلمة وفق الإجراء."),
    ("mixed_ar_en", "changes-published-ar", "ترجم: Changes published.", "تم نشر التغييرات."),
    ("terminology_choice", "settings-options-ar", "لماذا نفضل «إعدادات» بدل «خيارات» في صفحة الإعدادات؟", "«إعدادات» أدق لأن الصفحة بتحتوي على تكوينات محددة، بينما «خيارات» أوسع."),
    ("english_topic_in_arabic", "wifi-term-ar", "لماذا نترك «Wi-Fi» بالإنجليزية في الشرح العربي؟", "لأنه اسم تقنية شائع، وتركه بالإنجليزية يطابق المصطلح المستخدم في الشبكات."),
])
