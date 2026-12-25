"""15 original cross-language rows for b01/t19."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t19", "bilingual", [
    ("mixed_ar_en", "changes-saved-ar", "Translate «تم حفظ التعديلات» for a settings notification.", "Changes saved successfully.", ("Make it friendlier.", "Your changes have been saved successfully.")),
    ("technical_translation", "file-unreadable-ar", "Translate «تعذر قراءة الملف» into English for an error message.", "The file could not be read."),
    ("dialect_switching", "today-ar", "Explain in English when «النهاردة» is more suitable than «اليوم».", "«النهاردة» is informal Egyptian Arabic for 'today'; «اليوم» is the standard choice in formal writing."),
    ("language_detection", "mixed-arabizi-ar", "What language is 'good morning, 3ayez msaceh?' Answer in English.", "It mixes English with Egyptian Arabic written in Latin letters and asks for help.", ("Is it formal?", "No, the Arabic part is informal and direct.")),
    ("arabic_topic_in_english", "definite-article-ar", "In English, explain the Arabic definite article with one example.", "The definite article «الـ» turns a noun into a specific known item, as in «الكتاب» for 'the book'."),
    ("english_topic_in_arabic", "debug-term-ar", "In English, explain why 'debug' is often kept in English in Arabic technical text.", "Debug is a standard programming term, so retaining it matches developer documentation and error messages."),
    ("terminology_choice", "cancel-undo-ar", "In English, explain when «إلغاء» is better than «تراجع».", "Use «إلغاء» to cancel an operation before it finishes, and «تراجع» to reverse an action already completed."),
    ("mixed_ar_en", "window-locked-ar", "Translate «تم قفل النافذة» into English.", "Window locked successfully."),
    ("technical_translation", "currently-unavailable-ar", "Translate «غير متاح حاليًا» into English for a service status.", "Currently unavailable."),
    ("technical_translation", "file-saved-ar", "ترجم 'File saved' إلى رسالة نجاح بالمصري.", "تم حفظ الملف بنجاح."),
    ("dialect_switching", "casual-late-ar", "إزاي أعتذر لصديق عن تأخير بسيط؟", "قول «آسف على التأخير، أنا في طريقي».", ("ولرسالة رسمية؟", "استخدم «أعتذر عن التأخير، وسأوافيكم في أقرب وقت».")),
    ("terminology_choice", "export-import-ar", "ما الفرق بين «تصدير» و«استيراد»؟", "تصدير يعني إخراج البيانات لملف، واستيراد يعني إدخال بيانات من ملف إلى التطبيق."),
    ("mixed_ar_en", "backup-completed-ar", "ترجم: Backup completed.", "تم إنشاء نسخة احتياطية بنجاح."),
    ("terminology_choice", "restore-repair-ar", "لماذا نفضل «استعادة» بدل «ترميم» عند استعادة ملف من نسخة احتياطية؟", "«استعادة» تعني إعادة الملف من نسخة محفوظة، أما «ترميم» فيعني إصلاح تلف أو ضرر."),
    ("english_topic_in_arabic", "widget-term-ar", "لماذا نترك «Widget» بالإنجليزية في واجهة عربية؟", "لأنه مصطلح واجهة شائع، وتركه بالإنجليزية يطابق قوائم التطبيقات ودليل التصميم."),
])
