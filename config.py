import os

# ============ الإعدادات من Environment Variables ============
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# ضع ID الأدمن هنا - مفصولين بفاصلة في Render مثلاً: 123456,789012
_admin_raw = os.environ.get("ADMIN_IDS", "")
ADMIN_IDS = [int(x.strip()) for x in _admin_raw.split(",") if x.strip().isdigit()]

# اسم البوت
BOT_NAME = "بوت اتحاد الطلاب 🎓"

# معلومات التواصل مع الهيئة (عدّلها)
UNION_CONTACTS = {
    "رئيس الهيئة": "@president_username",
    "نائب الرئيس": "@vice_username",
    "قناة الهيئة": "https://t.me/your_channel",
    "صفحة انستقرام": "https://instagram.com/your_page",
    "واتساب": "https://wa.me/9641234567890",
}
