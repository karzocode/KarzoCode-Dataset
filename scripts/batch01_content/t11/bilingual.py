"""15 original cross-language rows for b01/t11."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t11", "bilingual", [
    ("mixed_ar_en", "local-changes-ar", "Translate «تم حفظ التغييرات محليًا» for a small notification.", "Changes saved locally.", ("Make it friendlier.", "Your changes have been saved locally.")),
    ("technical_translation", "upload-error-ar", "Translate «فشل رفع الملف، حاول مرة أخرى» into English.", "The file upload failed. Please try again."),
    ("dialect_switching", "msa-egyptian-ar", "Explain in English when a speaker should switch from Egyptian to MSA.", "Switch to MSA in formal speech, official writing or when addressing an audience that prefers standard Arabic."),
    ("language_detection", "latin-arabic-ar", "What language is 'kifak, 3amel eih?' Answer in English.", "It is Egyptian Arabic in Latin letters, meaning 'How are you, what's up?'", ("Is it MSA?", "No, it is informal Egyptian Arabic.")),
    ("arabic_topic_in_english", "arabic-case-ar", "In English, explain Arabic case endings with one example.", "Case endings show a word's grammatical role. For example, the ending in «الطالبُ» marks it as the subject."),
    ("english_topic_in_arabic", "email-brand-ar", "In English, explain why 'email' is often kept in Arabic text.", "It is a widely used technical term, so keeping it avoids a longer and less precise translation."),
    ("terminology_choice", "download-label-ar", "In English, explain whether «تحميل» or «تنزيل» is better for a download button.", "Use «تحميل» for a download action because it is concise and familiar in Arabic interfaces."),
    ("mixed_ar_en", "local-settings-ar", "Translate «تم حفظ الإعدادات محليًا» into English.", "Settings saved locally."),
    ("technical_translation", "try-again-ar", "Translate «حاول مرة أخرى» into a short English error message.", "Please try again."),
    ("technical_translation", "download-cancelled-ar", "ترجم 'Download cancelled' إلى رسالة بالمصري.", "تم إلغاء التحميل."),
    ("dialect_switching", "good-luck-formal-ar", "إزاي أقول «بالتوفيق» لصديق عنده امتحان؟", "قول «ربنا يوفقك» أو «بالتوفيق يا بطل» بالمصري.", ("ولمدير في اجتماع؟", "في الاجتماع استخدم «أتمنى لك التوفيق» أو «بالتوفيق» بصياغة رسمية.")),
    ("terminology_choice", "shipping-ar", "ما الفرق بين «الشحن» و«التوصيل»؟", "الشحن يعني نقل البضاعة، والتوصيل يعني إيصال الطلب للعميل."),
    ("technical_translation", "upload-cancelled-ar", "ترجم 'Upload cancelled' إلى العربية الفصحى.", "تم إلغاء رفع الملف."),
    ("language_detection", "code-switch-ar", "إيه اسم الجملة اللي فيها إنجليزي كتير وأساسها عربي؟", "اسمها code-switching أو التبديل اللغوي."),
    ("english_topic_in_arabic", "whatsapp-brand-ar", "لماذا نترك «WhatsApp» بالإنجليزية في النص العربي؟", "لأنه اسم علامة تجارية، فيحافظ على اسمه الأصلي ويصبح أوضح للمستخدم."),
])
