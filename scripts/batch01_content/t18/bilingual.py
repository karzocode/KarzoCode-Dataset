"""15 original cross-language rows for b01/t18."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t18", "bilingual", [
    ("mixed_ar_en", "files-synced-ar", "Translate «تمت مزامنة الملفات» for a sync notification.", "Files synced successfully.", ("Make it friendlier.", "Your files have been synced successfully.")),
    ("technical_translation", "request-timeout-ar", "Translate «انتهت مهلة الطلب» into English for an error message.", "The request timed out."),
    ("dialect_switching", "maa-al-salamah-ar", "Explain in English when «مع السلامة» is used.", "«مع السلامة» is a common farewell meaning 'goodbye', often used when parting in Egyptian Arabic."),
    ("language_detection", "arabizi-kifak-ar", "What language is 'kifak, 3ayez msaceh?' Answer in English.", "It is Egyptian Arabic written in Latin letters, asking how someone is and requesting help.", ("Is it MSA?", "No, it is informal Egyptian Arabic.")),
    ("arabic_topic_in_english", "definite-sound-plural-ar", "In English, explain Arabic definite plurals with one example.", "A definite sound plural adds endings to mark number and definiteness, such as «المعلمون» for 'the male teachers'."),
    ("english_topic_in_arabic", "cloud-term-ar", "In English, explain why 'cloud' is kept in English in Arabic technical writing.", "Cloud is a standard computing term, so retaining it matches the vocabulary of online services."),
    ("terminology_choice", "save-vs-save-as-ar", "In English, explain whether «حفظ» or «حفظ باسم» is better for preserving a copy of a document.", "Use «حفظ» to update the current document, and «حفظ باسم» to create a separate copy. Choose based on whether you want to overwrite or preserve the original."),
    ("mixed_ar_en", "file-deleted-ar", "Translate «تم حذف الملف» into English.", "File deleted successfully."),
    ("technical_translation", "opening-file-ar", "Translate «جارٍ فتح الملف» into English for a progress message.", "Opening the file."),
    ("technical_translation", "message-delivered-ar", "ترجم 'Message delivered' إلى رسالة نجاح بالمصري.", "وصلت الرسالة بنجاح."),
    ("dialect_switching", "reply-sabah-ar", "إزاي أرد على «صباح الخير» رسميًا؟", "قل «صباح النور» أو «صباحكم نور» بصياغة مهذبة.", ("ولصديق في الدردشة؟", "مع صديق، «صباح النور يا صاحبي» أو «صباح الخير» أنسب.")),
    ("terminology_choice", "open-run-ar", "ما الفرق بين «فتح» و«تشغيل» في تطبيق؟", "فتح بيفتح الملف أو النافذة، وتشغيل بيبدأ البرنامج أو العملية. استخدم الكلمة حسب الإجراء."),
    ("mixed_ar_en", "file-opened-ar", "ترجم: File opened.", "تم فتح الملف بنجاح."),
    ("terminology_choice", "folder-vs-folder-ar", "لماذا نفضل «مجلد» بدل «فولدر» في واجهة عربية؟", "«مجلد» مصطلح عربي واضح للمستخدم، أما «فولدر» مصطلح إنجليزي شائع في التقنية. اختر وفق الجمهور."),
    ("english_topic_in_arabic", "upload-term-ar", "لماذا نترك «Upload» بالإنجليزية في الشرح العربي؟", "لأنه مصطلح شائع للرفع، وتركه بالإنجليزية يطابق واجهات التحميل."),
])
