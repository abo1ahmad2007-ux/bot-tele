from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu_kb():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📝 تسجيل طالب", callback_data="register"),
            InlineKeyboardButton("📢 الإعلانات", callback_data="announcements"),
        ],
        [
            InlineKeyboardButton("📅 الفعاليات", callback_data="events"),
            InlineKeyboardButton("📚 الملفات الدراسية", callback_data="files"),
        ],
        [
            InlineKeyboardButton("❓ الأسئلة الشائعة", callback_data="faq"),
            InlineKeyboardButton("📝 اقتراح أو شكوى", callback_data="suggestion"),
        ],
        [
            InlineKeyboardButton("📊 التصويتات", callback_data="polls"),
            InlineKeyboardButton("👥 تواصل مع الهيئة", callback_data="contact"),
        ],
        [
            InlineKeyboardButton("🎁 النقاط والمكافآت", callback_data="points"),
            InlineKeyboardButton("💬 المساعد الذكي", callback_data="ai"),
        ],
        [
            InlineKeyboardButton("🎯 الأنشطة والمسابقات", callback_data="activities"),
            InlineKeyboardButton("🛠️ أدوات ومساعدات", callback_data="tools"),
        ],
    ])


def back_kb(target="main"):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 رجوع", callback_data=f"back_{target}")]
    ])


def back_main_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
    ])


def events_list_kb(events):
    buttons = []
    for e in events:
        buttons.append([InlineKeyboardButton(
            f"📅 {e['title']} - {e['event_date']}",
            callback_data=f"event_detail_{e['id']}"
        )])
    buttons.append([InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def event_detail_kb(event_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ سجّل في الفعالية", callback_data=f"event_join_{event_id}")],
        [InlineKeyboardButton("🔙 رجوع للفعاليات", callback_data="events")],
    ])


def files_filter_kb():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("1️⃣ السنة الأولى", callback_data="files_year_1"),
            InlineKeyboardButton("2️⃣ السنة الثانية", callback_data="files_year_2"),
        ],
        [
            InlineKeyboardButton("3️⃣ السنة الثالثة", callback_data="files_year_3"),
            InlineKeyboardButton("4️⃣ السنة الرابعة", callback_data="files_year_4"),
        ],
        [
            InlineKeyboardButton("5️⃣ السنة الخامسة", callback_data="files_year_5"),
            InlineKeyboardButton("📋 كل الملفات", callback_data="files_all"),
        ],
        [InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")],
    ])


def polls_list_kb(polls):
    buttons = []
    for p in polls:
        buttons.append([InlineKeyboardButton(
            f"📊 {p['title']}",
            callback_data=f"poll_view_{p['id']}"
        )])
    buttons.append([InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def poll_options_kb(poll_id, options):
    buttons = []
    for i, opt in enumerate(options):
        buttons.append([InlineKeyboardButton(opt, callback_data=f"poll_vote_{poll_id}_{i}")])
    buttons.append([InlineKeyboardButton("📊 عرض النتائج", callback_data=f"poll_results_{poll_id}")])
    buttons.append([InlineKeyboardButton("🔙 رجوع", callback_data="polls")])
    return InlineKeyboardMarkup(buttons)


def activities_list_kb(activities):
    buttons = []
    for a in activities:
        buttons.append([InlineKeyboardButton(
            f"🎯 {a['title']}",
            callback_data=f"activity_detail_{a['id']}"
        )])
    buttons.append([InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def activity_detail_kb(activity_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ سجّل في النشاط", callback_data=f"activity_join_{activity_id}")],
        [InlineKeyboardButton("🔙 رجوع للأنشطة", callback_data="activities")],
    ])


def faq_list_kb(faqs):
    buttons = []
    for f in faqs:
        short_q = f['question'][:35] + "..." if len(f['question']) > 35 else f['question']
        buttons.append([InlineKeyboardButton(f"❓ {short_q}", callback_data=f"faq_view_{f['id']}")])
    buttons.append([InlineKeyboardButton("💬 سؤال جديد (AI)", callback_data="faq_ai")])
    buttons.append([InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def suggestion_type_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💡 اقتراح", callback_data="sugg_type_اقتراح")],
        [InlineKeyboardButton("😤 شكوى", callback_data="sugg_type_شكوى")],
        [InlineKeyboardButton("🙏 طلب", callback_data="sugg_type_طلب")],
        [InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")],
    ])


def tools_list_kb(tools):
    buttons = []
    for t in tools:
        buttons.append([InlineKeyboardButton(
            f"{t['emoji']} {t['title']}",
            url=t['url']
        )])
    buttons.append([InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)


def points_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏆 المتصدرون", callback_data="points_leaderboard")],
        [InlineKeyboardButton("📜 سجل نقاطي", callback_data="points_log")],
        [InlineKeyboardButton("🏠 رجوع", callback_data="main_menu")],
    ])


# ===== ADMIN KEYBOARDS =====
def admin_main_kb():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📢 إرسال إعلان", callback_data="adm_new_ann"),
            InlineKeyboardButton("📅 إضافة فعالية", callback_data="adm_new_event"),
        ],
        [
            InlineKeyboardButton("📝 مراجعة الشكاوي", callback_data="adm_suggestions"),
            InlineKeyboardButton("📚 رفع ملف", callback_data="adm_upload_file"),
        ],
        [
            InlineKeyboardButton("📊 إنشاء تصويت", callback_data="adm_new_poll"),
            InlineKeyboardButton("🎯 إضافة نشاط", callback_data="adm_new_activity"),
        ],
        [
            InlineKeyboardButton("👥 إدارة الطلاب", callback_data="adm_users"),
            InlineKeyboardButton("🎁 منح نقاط", callback_data="adm_give_points"),
        ],
        [
            InlineKeyboardButton("📢 رسالة جماعية", callback_data="adm_broadcast"),
            InlineKeyboardButton("📊 إحصائيات", callback_data="adm_stats"),
        ],
    ])
