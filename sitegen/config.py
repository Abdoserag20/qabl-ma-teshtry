# -*- coding: utf-8 -*-
"""Site-wide configuration. One place to change brand, nav, categories, affiliate tag."""

SITE_URL = "https://abdoserag20.github.io/qabl-ma-teshtry"
GA4_ID = "G-EGP8ZRJTMW"

BRAND = "قبل ما تشتري"
BRAND_EN = "Qabl Ma Teshtry"
TAGLINE = "دليل شراء الأجهزة المنزلية في مصر — بالمواصفات، مش بالإعلانات"
DESCRIPTION = ("منصة عربية مستقلة تساعدك تختار الجهاز المنزلي الصح قبل ما تدفع: "
               "مواصفات حقيقية، مقارنات، مميزات وعيوب، ومين يناسبه المنتج — بدون أسعار مختلقة.")
CONTACT_EMAIL = "abdoserag100@gmail.com"
LOCALE = "ar_EG"
TZ = "Africa/Cairo"

# Amazon: leave AFFILIATE_TAG empty until the Associates account is approved.
# When it is approved, set e.g. AFFILIATE_TAG = "qablmateshtry-21" and every
# product link gets the tag automatically (see sitegen/render.py:amazon_url).
ACCOUNTS_ENABLED = True
SUPABASE_URL = "https://kifruxpqyffaerhvzlqu.supabase.co"
SUPABASE_ANON_KEY = "sb_publishable_VJmPB-aFjlJOo6m7SJGyyw_BQg9UHSa"

AMAZON_DOMAIN = "www.amazon.eg"
AFFILIATE_TAG = ""

# Google AdSense: publisher client id used for the site-verification script + meta tag.
# Ad units are NOT placed yet — this only proves site ownership and prepares the account.
ADSENSE_CLIENT = "ca-pub-8844162648081093"

NAV = [
    ("index.html", "الرئيسية"),
    ("products.html", "المنتجات"),
    ("radar.html", "الرادار"),
    ("lab.html", "المختبر"),
    ("guides.html", "الأدلة"),
    ("compare.html", "المقارنة"),
    ("favorites.html", "المفضلة"),
]

# slug, Arabic name, icon key, short blurb
CATEGORIES = [
    ("washing-machines", "غسالات", "washer", "حمولة، برامج، استهلاك مياه وكهرباء"),
    ("refrigerators", "ثلاجات", "fridge", "سعة، نوفروست، إنفرتر، أبعاد"),
    ("air-conditioners", "تكييفات", "ac", "قدرة BTU، إنفرتر، صوت، تركيب"),
    ("cookers", "بوتاجازات", "cooker", "شُعل، أمان، تحكم في الحرارة"),
    ("microwaves", "ميكروويف", "microwave", "سعة، قدرة، نوع التسخين"),
    ("kitchen-appliances", "أجهزة المطبخ", "kitchen", "ميكروويف، قلاية، شفاط، غسالة أطباق"),
    ("coffee-machines", "ماكينات القهوة", "coffee", "إسبريسو، كبسولات، فلتر"),
    ("water-heaters", "سخانات", "heater", "سعة، قدرة، كهرباء أو غاز"),
    ("fans", "مراوح", "fan", "تبريد اقتصادي للصيف"),
    ("vacuum-cleaners", "مكانس كهربائية", "vacuum", "نوع، قوة شفط، فلاتر، سلك أو بطارية"),
]
CATEGORY_NAMES = {c[0]: c[1] for c in CATEGORIES}

# Which buying-guide article belongs to which category (used for cross-links).
ARTICLE_CATS = {
    "washing-machine-buying-guide": "washing-machines",
    "washer-8kg-family": "washing-machines",
    "washer-10kg-guide": "washing-machines",
    "washer-13kg-guide": "washing-machines",
    "washer-automatic-vs-semi": "washing-machines",
    "washer-dryer-vs-separate": "washing-machines",
    "washing-programs-temperature": "washing-machines",
    "best-5-washing-machines": "washing-machines",
    "fridge-buying-guide": "refrigerators",
    "fridge-16-cuft-small-kitchen": "refrigerators",
    "fridge-two-door-vs-french": "refrigerators",
    "fridge-maintenance-savings": "refrigerators",
    "ac-capacity-calculator": "air-conditioners",
    "ac-1-5-vs-2-25": "air-conditioners",
    "ac-open-living-room": "air-conditioners",
    "inverter-vs-standard-ac": "air-conditioners",
    "split-vs-window-ac": "air-conditioners",
    "fan-vs-ac": "air-conditioners",
    "cooker-5-burner-guide": "cookers",
    "cooker-maintenance-safety": "cookers",
    "gas-vs-electric-cooker": "cookers",
    "kitchen-hood-guide": "kitchen-appliances",
    "microwave-guide": "kitchen-appliances",
    "air-fryer-worth-it": "kitchen-appliances",
    "dishwasher-worth-it": "kitchen-appliances",
    "coffee-machine-egypt": "coffee-machines",
    "water-heater-guide": "water-heaters",
    "electricity-cost-calculator": "kitchen-appliances",
    "appliance-buying-mistakes": "kitchen-appliances",
}

# Static pages under /pages/
STATIC_PAGES = ["about", "methodology", "disclosure", "privacy", "terms", "cookies", "faq", "help", "contact", "developer"]

# Footer columns
FOOTER_COLS = [
    ("المنصة", [("products.html", "كل المنتجات"), ("guides.html", "أدلة الشراء"), ("compare.html", "قارن منتجين"),
                ("favorites.html", "المفضلة"), ("search.html", "البحث")]),
    ("الحساب", [("account.html", "حسابي"), ("login.html", "تسجيل الدخول"), ("signup.html", "إنشاء حساب"),
                ("forgot-password.html", "استعادة كلمة السر")]) if ACCOUNTS_ENABLED else
    ("الموقع", [("pages/about.html", "من نحن"), ("pages/methodology.html", "منهجية المراجعة"),
                ("pages/faq.html", "الأسئلة الشائعة"), ("pages/help.html", "مركز المساعدة")]),
    ("الموقع", [("pages/about.html", "من نحن"), ("pages/methodology.html", "منهجية المراجعة"),
                ("pages/faq.html", "الأسئلة الشائعة"), ("pages/help.html", "مركز المساعدة"),
                ("pages/contact.html", "تواصل معنا"), ("pages/developer.html", "المطور والتقنية")]),
]

LEGAL_LINKS = [
    ("pages/privacy.html", "الخصوصية"),
    ("pages/terms.html", "الشروط والأحكام"),
    ("pages/cookies.html", "ملفات تعريف الارتباط"),
    ("pages/disclosure.html", "إفصاح التسويق بالعمولة"),
]
