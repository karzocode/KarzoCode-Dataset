"""15 original cross-language rows for b01/t16."""
from .._rows import make_scheduled_rows

EXAMPLES = make_scheduled_rows("t16", "bilingual", [
    ("mixed_ar_en", "file-copied-ar", "Translate «تم نسخ الملف» for a file notification.", "File copied successfully.", ("Make it friendlier.", "Your file has been copied successfully.")),
    ("technical_translation", "wifi-disconnected-ar", "Translate «انقطع اتصال الواي فاي» into English for a network message.", "Wi-Fi connection lost."),
    ("dialect_switching", "marhaban-salam-ar", "Explain in English when «مرحبًا» and «السلام عليكم» are used.", "Both are greetings, but «السلام عليكم» has a traditional and often formal or religious tone, while «مرحبًا» is a general welcome."),
    ("language_detection", "arabizi-goodnight-ar", "What language is 'tasbah 3ala kheir?' Answer in English.", "It is Egyptian Arabic written in Latin letters, wishing someone a good night.", ("Is it MSA?", "No, it is a casual Egyptian expression.")),
    ("arabic_topic_in_english", "sound-plural-ar", "In English, explain sound plural with one example.", "A sound plural changes a noun's ending regularly, such as «معلمون» for 'male teachers'."),
    ("english_topic_in_arabic", "keyboard-term-ar", "In English, explain why 'keyboard' is kept in English in Arabic tutorials.", "Keyboard is a common computing term, so keeping it matches the language of the hardware and software."),
    ("terminology_choice", "download-upload-ar", "In English, explain the difference between «تحميل» and «رفع».", "«تحميل» usually means downloading from a server, while «رفع» means uploading to a server."),
    ("mixed_ar_en", "folder-copied-ar", "Translate «تم نسخ المجلد» into English.", "Folder copied successfully."),
    ("technical_translation", "saving-changes-ar", "Translate «جارٍ حفظ التغييرات» into English for a progress message.", "Saving your changes."),
    ("technical_translation", "report-downloaded-ar", "ترجم 'Report downloaded' إلى رسالة نجاح بالمصري.", "التقرير اتحمّل."),
    ("dialect_switching", "formal-farewell-ar", "إزاي أودّع ضيوف في مناسبة رسمية؟", "قل «إلى اللقاء» أو «أتمنى لكم يومًا سعيدًا» بصياغة مهذبة.", ("ولصديق قريب؟", "مع صديق قريب، «مع السلامة» أو «إلى اللقاء» طبيعية.")),
    ("terminology_choice", "download-upload-ar", "ما الفرق بين «تحميل» و«رفع»؟", "تحميل يعني تنزيل الملف من الخادم، ورفع يعني إرسال الملف إلى الخادم."),
    ("mixed_ar_en", "settings-updated-ar", "ترجم: Settings updated.", "تم تحديث الإعدادات."),
    ("mixed_ar_en", "review-document-ar", "ترجم «يرجى مراجعة المستند» إلى الإنجليزية مع إبقاء «document» كما هي.", "Please review the document. — يرجى مراجعة المستند."),
    ("english_topic_in_arabic", "mouse-term-ar", "لماذا نترك «Mouse» بالإنجليزية في الشرح العربي؟", "لأنه مصطلح شائع للحاسوب، وتركه بالإنجليزية يطابق المصطلحات التقنية."),
])
