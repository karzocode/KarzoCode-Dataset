"""15 original cross-language rows for b01/t15."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t15", "bilingual", [
    ("mixed_ar_en", "document-saved-ar", "Translate «تم حفظ المستند» for a document notification.", "Document saved successfully.", ("Make it friendlier.", "Your document has been saved successfully.")),
    ("technical_translation", "internet-down-ar", "Translate «لا يوجد اتصال بالإنترنت» into English for an offline message.", "You are offline."),
    ("dialect_switching", "sabah-kheir-ar", "Explain in English when «صباح الخير» is appropriate.", "It is a common morning greeting in Arabic, suitable for casual and formal settings depending on tone."),
    ("language_detection", "arabizi-thanks-ar", "What language is 'mirsi 3ala msaceh?' Answer in English.", "It is Egyptian Arabic written in Latin letters, thanking someone for help.", ("Is it MSA?", "No, it is informal Egyptian Arabic.")),
    ("arabic_topic_in_english", "arabic-gender-ar", "In English, explain grammatical gender in Arabic with one example.", "Arabic nouns have grammatical gender. For example, «طالب» is masculine and «طالبة» is feminine."),
    ("english_topic_in_arabic", "router-term-ar", "In English, explain why 'router' is kept in English in Arabic technical guides.", "Router is a standard networking term, so retaining it matches the vocabulary used by technicians."),
    ("terminology_choice", "save-draft-ar", "In English, explain whether «حفظ» or «إرسال» better describes saving an unfinished draft.", "Use «حفظ» for preserving an unfinished draft; «إرسال» means submitting it for someone else to receive."),
    ("mixed_ar_en", "folder-created-ar", "Translate «تم إنشاء المجلد» into English.", "Folder created successfully."),
    ("technical_translation", "processing-wait-ar", "Translate «الرجاء انتظار اكتمال المعالجة» into English for a progress message.", "Please wait for processing to complete."),
    ("technical_translation", "draft-deleted-ar", "ترجم 'Draft deleted' إلى رسالة نجاح بالمصري.", "المسوّدة اتشالت."),
    ("dialect_switching", "sabah-formal-ar", "إزاي أحيّي ضيوف في صباح رسمي؟", "استخدم «صباح الخير» أو «صباح النور» بصياغة مهذبة حسب السياق.", ("ولصديق في العاشية؟", "مع صديق، «صباح الخير يا صاحبي» أو «إزيك» أنسب.")),
    ("terminology_choice", "save-send-ar", "ما الفرق بين «حفظ» و«إرسال» لمسودة غير مكتملة؟", "حفظ بيحفظ المسودة للتعديل لاحقًا، وإرسال بيبعتها للجهة المستلمة."),
    ("mixed_ar_en", "processing-complete-ar", "ترجم: Processing complete.", "اكتملت المعالجة."),
    ("dialect_switching", "goodnight-formal-ar", "إزاي أقول «good night» بصيغة عربية رسمية؟", "يمكنك قول «أتمنى لك ليلة سعيدة» أو «تصبح على خير» حسب السياق."),
    ("english_topic_in_arabic", "laptop-term-ar", "لماذا نترك «Laptop» بالإنجليزية في النصوص العربية؟", "لأنه اسم شائع للجهاز، وتركه بالإنجليزية يطابق المصطلح المستخدم في التقنية."),
])
