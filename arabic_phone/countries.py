"""بيانات الدول: أكواد الاتصال، بادئات الموبايل، أكواد المحافظات.

الجداول قابلة للتوسعة بسهولة: ضيف دولة أو بادئة وهتشتغل معاك على طول.
"""

# كود الدولة -> بياناتها
COUNTRIES = {
    "EG": {
        "name": "مصر",
        "code": "20",
        "trunk": "0",
        "mobile_length": 10,          # بعد كود الدولة، بدون الصفر
        "mobile_prefixes": {
            "10": "فودافون",
            "11": "إي آند (اتصالات سابقًا)",
            "12": "أورنج",
            "15": "وي",
        },
        "landline_area_codes": {
            "2": "القاهرة والجيزة والقليوبية",
            "3": "الإسكندرية",
            "40": "الغربية",
            "45": "البحيرة",
            "47": "كفر الشيخ",
            "48": "المنوفية",
            "50": "الدقهلية",
            "55": "الشرقية",
            "57": "دمياط",
            "64": "السويس",
            "65": "البحر الأحمر",
            "66": "بورسعيد",
            "69": "شمال سيناء",
            "82": "بني سويف",
            "84": "الفيوم",
            "86": "المنيا",
            "88": "أسيوط",
            "92": "الأقصر",
            "93": "سوهاج",
            "95": "أسوان",
            "96": "قنا",
        },
    },
    "SA": {
        "name": "السعودية",
        "code": "966",
        "trunk": "0",
        "mobile_length": 9,
        "mobile_prefixes": {
            "50": "STC",
            "53": "STC",
            "55": "STC",
            "54": "موبايلي",
            "56": "موبايلي",
            "58": "زين",
            "59": "زين",
        },
        "landline_area_codes": {"11": "الرياض", "12": "مكة المكرمة", "13": "المنطقة الشرقية", "14": "المدينة المنورة"},
    },
    "AE": {"name": "الإمارات", "code": "971", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"50": "اتصالات", "52": "du", "54": "du", "55": "du", "56": "du", "58": "du"}, "landline_area_codes": {"2": "أبوظبي", "4": "دبي", "6": "الشارقة", "7": "رأس الخيمة"}},
    "KW": {"name": "الكويت", "code": "965", "trunk": "", "mobile_length": 8, "mobile_prefixes": {"5": "موبايل", "6": "موبايل", "9": "موبايل"}, "landline_area_codes": {"2": "مدينة الكويت"}},
    "QA": {"name": "قطر", "code": "974", "trunk": "", "mobile_length": 8, "mobile_prefixes": {"3": "موبايل", "5": "موبايل", "6": "موبايل", "7": "موبايل"}, "landline_area_codes": {"4": "الدوحة"}},
    "BH": {"name": "البحرين", "code": "973", "trunk": "", "mobile_length": 8, "mobile_prefixes": {"3": "موبايل"}, "landline_area_codes": {"1": "المنامة"}},
    "OM": {"name": "عمان", "code": "968", "trunk": "", "mobile_length": 8, "mobile_prefixes": {"7": "موبايل", "9": "موبايل"}, "landline_area_codes": {"2": "مسقط"}},
    "JO": {"name": "الأردن", "code": "962", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"77": "زين", "78": "أمنية", "79": "أورنج"}, "landline_area_codes": {"6": "عمان"}},
    "MA": {"name": "المغرب", "code": "212", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"6": "موبايل", "7": "موبايل"}, "landline_area_codes": {"5": "ثابت"}},
    "DZ": {"name": "الجزائر", "code": "213", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"5": "موبايل", "6": "موبايل", "7": "موبايل"}, "landline_area_codes": {"2": "ثابت"}},
    "TN": {"name": "تونس", "code": "216", "trunk": "", "mobile_length": 8, "mobile_prefixes": {"2": "موبايل", "5": "موبايل", "9": "موبايل"}, "landline_area_codes": {"7": "ثابت"}},
    "IQ": {"name": "العراق", "code": "964", "trunk": "0", "mobile_length": 10, "mobile_prefixes": {"77": "موبايل", "78": "موبايل", "79": "موبايل"}, "landline_area_codes": {"1": "بغداد"}},
    "SD": {"name": "السودان", "code": "249", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"9": "موبايل"}, "landline_area_codes": {"1": "الخرطوم"}},
    "YE": {"name": "اليمن", "code": "967", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"7": "موبايل"}, "landline_area_codes": {"1": "صنعاء"}},
    "LB": {"name": "لبنان", "code": "961", "trunk": "0", "mobile_length": 8, "mobile_prefixes": {"3": "موبايل", "7": "موبايل"}, "landline_area_codes": {"1": "بيروت"}},
    "SY": {"name": "سوريا", "code": "963", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"9": "موبايل"}, "landline_area_codes": {"11": "دمشق"}},
    "PS": {"name": "فلسطين", "code": "970", "trunk": "0", "mobile_length": 9, "mobile_prefixes": {"5": "موبايل"}, "landline_area_codes": {"2": "الضفة", "8": "غزة"}},
}

# أكواد مرتبة بالأطول أولًا، عشان 966 تسبق 9
CODE_TO_COUNTRY = sorted(
    ((data["code"], code) for code, data in COUNTRIES.items()),
    key=lambda item: -len(item[0]),
)

#: مصر هي الافتراضي لأن أغلب الاستخدام عربي مصري، وغيّرها بـ country="SA"
DEFAULT_COUNTRY = "EG"
