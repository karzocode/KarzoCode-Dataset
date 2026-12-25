"""15 newly authored cross-language situations for b01/t10."""
from .._rows import make_rows

EXAMPLES = make_rows("t10", [
    ("mixed_ar_en", "b", "en", "code-copied-ar", "Translate «تم نسخ الكود إلى الحافظة» for a small notification.", "Code copied to clipboard.", ("Make it friendlier.", "Your code has been copied successfully.")),
    ("technical_translation", "i", "en", "session-timeout-ar", "Translate «انتهت صلاحية الجلسة» into a short error message.", "Your session has expired. Please sign in again."),
    ("dialect_switching", "a", "en", "yalla-hayya-ar", "Explain in English when to use Egyptian «يلا» instead of «هيا».", "Use «يلا» in casual Egyptian conversation or a friendly message. Use «هيا» in formal writing or speech."),
    ("language_detection", "i", "en", "arabizi-greeting-ar", "What language is 'ezayak, 3amel eh?' and what does it mean? Answer in English.", "It is Egyptian Arabic written in Latin letters, meaning 'How are you, what's up?' in a casual way.", ("Is it formal Arabic?", "No, it is informal and suits friends or casual messages.")),
    ("arabic_topic_in_english", "i", "en", "dual-form-ar", "In English, explain the Arabic dual form with one example.", "The dual form refers to exactly two things. For example, «كتابان» means 'two books'."),
    ("english_topic_in_arabic", "a", "en", "loanword-ar", "In English, explain why Arabic messages often keep the word 'WhatsApp'.", "It is a brand name, so keeping it in Latin letters preserves the product name and avoids an awkward translation."),
    ("terminology_choice", "i", "en", "cart-label-ar", "Explain in English which Arabic label is clearer for a shopping cart: «السلة» or «العربة».", "«السلة» is the usual label for an online shopping cart because users recognise it. Keep the wording consistent across the interface."),
    ("mixed_ar_en", "b", "en", "upload-done-ar", "Translate «اكتمل رفع الملف» into English.", "The file upload is complete."),
    ("technical_translation", "a", "en", "retry-later-ar", "Translate «حاول مرة أخرى لاحقًا» into formal English for an error dialog.", "Please try again later."),
    ("technical_translation", "i", "eg", "reset-link-ar", "ترجم 'Password reset link sent' إلى رسالة بالمصري.", "بعتلنا رابط إعادة تعيين كلمة المرور."),
    ("dialect_switching", "i", "eg", "good-luck-ar", "إزاي أقول لصاحبي «بالتوفيق» قبل الامتحان بالمصري؟", "قول «ربنا يوفقك» أو «بالتوفيق يا بطل»، وكلها طبيعية في الكلام اليومي.", ("وأقولها لمدير رسمي؟", "في سياق رسمي، استخدم «بالتوفيق» أو «أتمنى لك التوفيق» بدل اللهجة العامية.")),
    ("terminology_choice", "i", "ms", "shipping-delivery-ar", "ما الفرق بين «الشحن» و«التوصيل» في متجر إلكتروني؟", "الشحن يشير إلى نقل البضاعة، أما التوصيل فيعني إيصال الطلب إلى العميل. استخدم المصطلح وفق الوظيفة."),
    ("technical_translation", "b", "ms", "download-complete-ar", "ترجم 'Download complete' إلى العربية الفصحى.", "تم تحميل الملف بنجاح."),
    ("language_detection", "i", "mx", "code-switch-ar", "الجملة فيها كلمات إنجليزية كتير بس أساسها عربي، إيه اسمها؟", "اسمها تبديل لغوي أو code-switching، وهي شائعة بين المتحدثين ثنائيي اللغة."),
    ("english_topic_in_arabic", "a", "mx", "password-term-ar", "لماذا نترك «Password» بالإنجليزية في صفحة تسجيل الدخول العربية؟", "لأنه مصطلح واجهة شائع، وتركه بالإنجليزية يطابق حقول كلمة المرور في التطبيقات."),
])
