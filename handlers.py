"""
جميع handlers في ملف واحد
"""

import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, CallbackQueryHandler, filters
)
import database as db
import keyboards as kb
from config import ADMIN_IDS, UNION_CONTACTS, OPENAI_API_KEY

# ============ States ============
# Registration
REG_NAME, REG_COLLEGE, REG_YEAR, REG_GOV = range(4)
# Suggestion
SUGG_TYPE, SUGG_TEXT = range(10, 12)
# AI
AI_QUESTION = 20
# Admin
ADM_STATE = range(30, 60)
(ADM_ANN_TITLE, ADM_ANN_TEXT, ADM_EVENT_TITLE, ADM_EVENT_DESC,
 ADM_EVENT_LOC, ADM_EVENT_DATE, ADM_EVENT_TIME, ADM_POLL_TITLE,
 ADM_POLL_OPTIONS, ADM_FILE_TITLE, ADM_FILE_YEAR, ADM_FILE_COLLEGE,
 ADM_FILE_DOC, ADM_BROADCAST_TEXT, ADM_ACTIVITY_TITLE, ADM_ACTIVITY_DESC,
 ADM_ACTIVITY_DEADLINE, ADM_GIVE_POINTS_ID, ADM_GIVE_POINTS_VAL) = range(30, 49)


def is_admin(user_id):
    return user_id in ADMIN_IDS


# ==================== START ====================
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"أهلاً وسهلاً {user.first_name}! 🎓\n\n"
        f"مرحباً بك في *بوت اتحاد الطلاب* 🌟\n"
        f"اختر ما تريد من القائمة أدناه:"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=kb.main_menu_kb())


async def main_menu_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.edit_message_text(
        "🏠 *القائمة الرئيسية* - اختر ما تريد:",
        parse_mode="Markdown",
        reply_markup=kb.main_menu_kb()
    )


# ==================== REGISTRATION ====================
async def register_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user_data = db.get_user(q.from_user.id)
    if user_data:
        await q.edit_message_text(
            f"✅ أنت مسجل بالفعل!\n\n"
            f"👤 الاسم: {user_data['full_name']}\n"
            f"🏫 الكلية: {user_data['college']}\n"
            f"📅 السنة: {user_data['year']}\n"
            f"📍 المحافظة: {user_data['governorate']}\n"
            f"🎁 نقاطك: {user_data['points']}",
            reply_markup=kb.back_main_kb()
        )
        return ConversationHandler.END
    await q.edit_message_text(
        "📝 *تسجيل طالب جديد*\n\n"
        "الخطوة 1️⃣ - أرسل اسمك الكامل الرباعي:",
        parse_mode="Markdown"
    )
    return REG_NAME


async def reg_name(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["reg_name"] = update.message.text.strip()
    colleges = [
        "كلية الطب", "كلية الهندسة", "كلية العلوم",
        "كلية القانون", "كلية الآداب", "كلية التربية",
        "كلية الاقتصاد", "كلية الصيدلة", "كلية طب الأسنان", "أخرى"
    ]
    buttons = [[InlineKeyboardButton(c, callback_data=f"col_{c}")] for c in colleges]
    await update.message.reply_text(
        "الخطوة 2️⃣ - اختر كليتك:",
        reply_markup=InlineKeyboardMarkup(buttons)
    )
    return REG_COLLEGE


async def reg_college(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    ctx.user_data["reg_college"] = q.data.replace("col_", "")
    years = ["السنة الأولى", "السنة الثانية", "السنة الثالثة", "السنة الرابعة", "السنة الخامسة"]
    buttons = [[InlineKeyboardButton(y, callback_data=f"yr_{y}")] for y in years]
    await q.edit_message_text(
        "الخطوة 3️⃣ - اختر سنتك الدراسية:",
        reply_markup=InlineKeyboardMarkup(buttons)
    )
    return REG_YEAR


async def reg_year(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    ctx.user_data["reg_year"] = q.data.replace("yr_", "")
    govs = [
        "بغداد", "البصرة", "الموصل", "أربيل", "النجف",
        "كربلاء", "الحلة", "الديوانية", "ذي قار", "واسط",
        "ميسان", "المثنى", "صلاح الدين", "الأنبار", "ديالى",
        "كركوك", "دهوك", "السليمانية"
    ]
    rows = [govs[i:i+3] for i in range(0, len(govs), 3)]
    buttons = [[InlineKeyboardButton(g, callback_data=f"gov_{g}") for g in row] for row in rows]
    await q.edit_message_text(
        "الخطوة 4️⃣ - اختر محافظتك:",
        reply_markup=InlineKeyboardMarkup(buttons)
    )
    return REG_GOV


async def reg_gov(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    gov = q.data.replace("gov_", "")
    uid = q.from_user.id
    db.register_user(
        uid,
        ctx.user_data["reg_name"],
        ctx.user_data["reg_college"],
        ctx.user_data["reg_year"],
        gov
    )
    await q.edit_message_text(
        f"✅ *تم تسجيلك بنجاح!*\n\n"
        f"👤 الاسم: {ctx.user_data['reg_name']}\n"
        f"🏫 الكلية: {ctx.user_data['reg_college']}\n"
        f"📅 السنة: {ctx.user_data['reg_year']}\n"
        f"📍 المحافظة: {gov}\n\n"
        f"🎁 حصلت على *10 نقاط* ترحيبية!",
        parse_mode="Markdown",
        reply_markup=kb.back_main_kb()
    )
    return ConversationHandler.END


# ==================== ANNOUNCEMENTS ====================
async def announcements(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    anns = db.get_announcements(10)
    if not anns:
        await q.edit_message_text("📢 لا توجد إعلانات حالياً.", reply_markup=kb.back_main_kb())
        return
    text = "📢 *آخر الإعلانات:*\n\n"
    for a in anns:
        pin = "📌 " if a["is_pinned"] else ""
        text += f"{pin}*{a['title']}*\n{a['content']}\n🕐 {a['created_at'][:10]}\n\n{'─'*20}\n\n"
    await q.edit_message_text(text[:4000], parse_mode="Markdown", reply_markup=kb.back_main_kb())


# ==================== EVENTS ====================
async def events(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    evs = db.get_events()
    if not evs:
        await q.edit_message_text("📅 لا توجد فعاليات قادمة حالياً.", reply_markup=kb.back_main_kb())
        return
    await q.edit_message_text(
        "📅 *الفعاليات القادمة:*\nاضغط على أي فعالية لمزيد من التفاصيل:",
        parse_mode="Markdown",
        reply_markup=kb.events_list_kb(evs)
    )


async def event_detail(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    event_id = int(q.data.replace("event_detail_", ""))
    ev = db.get_event(event_id)
    if not ev:
        await q.answer("الفعالية غير موجودة!", show_alert=True)
        return
    count = db.get_event_registrations_count(event_id)
    text = (
        f"📅 *{ev['title']}*\n\n"
        f"📝 {ev['description']}\n\n"
        f"📍 المكان: {ev['location']}\n"
        f"🗓 التاريخ: {ev['event_date']}\n"
        f"⏰ الوقت: {ev['event_time']}\n"
        f"👥 المسجلون: {count} طالب"
    )
    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb.event_detail_kb(event_id))


async def event_join(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    event_id = int(q.data.replace("event_join_", ""))
    success = db.register_for_event(event_id, q.from_user.id)
    if success:
        await q.answer("✅ تم تسجيلك في الفعالية! حصلت على 5 نقاط 🎁", show_alert=True)
    else:
        await q.answer("⚠️ أنت مسجل في هذه الفعالية بالفعل!", show_alert=True)


# ==================== FILES ====================
async def files(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await q.edit_message_text(
        "📚 *الملفات الدراسية*\nاختر السنة الدراسية:",
        parse_mode="Markdown",
        reply_markup=kb.files_filter_kb()
    )


async def files_list(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    year = None
    if "files_year_" in q.data:
        yr_num = q.data.replace("files_year_", "")
        years_map = {"1": "السنة الأولى", "2": "السنة الثانية", "3": "السنة الثالثة",
                     "4": "السنة الرابعة", "5": "السنة الخامسة"}
        year = years_map.get(yr_num)
    file_list = db.get_files(year=year)
    if not file_list:
        await q.edit_message_text(
            "📚 لا توجد ملفات لهذا الاختيار حالياً.",
            reply_markup=kb.back_main_kb()
        )
        return
    buttons = []
    for f in file_list:
        label = f"📄 {f['title']} ({f['downloads']} تحميل)"
        buttons.append([InlineKeyboardButton(label, callback_data=f"file_get_{f['id']}")])
    buttons.append([InlineKeyboardButton("🔙 رجوع", callback_data="files")])
    await q.edit_message_text(
        f"📚 *الملفات المتاحة:*",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons)
    )


async def file_send(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    file_db_id = int(q.data.replace("file_get_", ""))
    files_data = db.get_files()
    f = next((x for x in files_data if x["id"] == file_db_id), None)
    if f:
        db.increment_downloads(file_db_id)
        await ctx.bot.send_document(
            chat_id=q.from_user.id,
            document=f["file_id"],
            caption=f"📄 *{f['title']}*\n🏫 {f['college']} - {f['year']}",
            parse_mode="Markdown"
        )
        await q.answer("✅ تم إرسال الملف!", show_alert=False)


# ==================== FAQ ====================
async def faq(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    faqs = db.get_faqs()
    await q.edit_message_text(
        "❓ *الأسئلة الشائعة:*\nاختر سؤالاً أو اسأل المساعد الذكي:",
        parse_mode="Markdown",
        reply_markup=kb.faq_list_kb(faqs)
    )


async def faq_view(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    faq_id = int(q.data.replace("faq_view_", ""))
    faqs = db.get_faqs()
    f = next((x for x in faqs if x["id"] == faq_id), None)
    if f:
        await q.edit_message_text(
            f"❓ *{f['question']}*\n\n✅ {f['answer']}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع للأسئلة", callback_data="faq")]
            ])
        )


# ==================== SUGGESTIONS ====================
async def suggestion_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await q.edit_message_text(
        "📝 *اقتراح أو شكوى*\nما نوع رسالتك؟",
        parse_mode="Markdown",
        reply_markup=kb.suggestion_type_kb()
    )
    return SUGG_TYPE


async def sugg_type(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    ctx.user_data["sugg_type"] = q.data.replace("sugg_type_", "")
    await q.edit_message_text(
        f"✍️ اكتب {ctx.user_data['sugg_type']}ك وسنراجعها في أقرب وقت:"
    )
    return SUGG_TEXT


async def sugg_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    db.add_suggestion(uid, ctx.user_data.get("sugg_type", "اقتراح"), update.message.text)
    # إشعار الأدمن
    for admin_id in ADMIN_IDS:
        try:
            user = db.get_user(uid)
            name = user["full_name"] if user else f"مستخدم #{uid}"
            await ctx.bot.send_message(
                admin_id,
                f"📝 *{ctx.user_data.get('sugg_type', 'اقتراح')} جديد*\n\n"
                f"👤 من: {name}\n"
                f"💬 {update.message.text}",
                parse_mode="Markdown"
            )
        except:
            pass
    await update.message.reply_text(
        "✅ *شكراً!* تم إرسال رسالتك للهيئة وسنردّ عليك قريباً 🙏",
        parse_mode="Markdown",
        reply_markup=kb.back_main_kb()
    )
    return ConversationHandler.END


# ==================== POLLS ====================
async def polls(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    active_polls = db.get_polls()
    if not active_polls:
        await q.edit_message_text("📊 لا توجد تصويتات نشطة حالياً.", reply_markup=kb.back_main_kb())
        return
    await q.edit_message_text(
        "📊 *التصويتات النشطة:*",
        parse_mode="Markdown",
        reply_markup=kb.polls_list_kb(active_polls)
    )


async def poll_view(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    poll_id = int(q.data.replace("poll_view_", ""))
    poll = db.get_poll(poll_id)
    if not poll:
        return
    await q.edit_message_text(
        f"📊 *{poll['title']}*\nاختر إجابتك:",
        parse_mode="Markdown",
        reply_markup=kb.poll_options_kb(poll_id, poll["options"])
    )


async def poll_vote(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    parts = q.data.split("_")
    poll_id, option_idx = int(parts[2]), int(parts[3])
    success = db.vote_poll(poll_id, q.from_user.id, option_idx)
    if success:
        await q.answer("✅ تم تسجيل صوتك! +2 نقطة 🎁", show_alert=True)
    else:
        await q.answer("⚠️ صوّتَ بالفعل في هذا الاستطلاع!", show_alert=True)


async def poll_results(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    poll_id = int(q.data.replace("poll_results_", ""))
    poll = db.get_poll(poll_id)
    results = db.get_poll_results(poll_id)
    total = sum(results.values()) or 1
    text = f"📊 *نتائج: {poll['title']}*\n\n"
    for i, opt in enumerate(poll["options"]):
        count = results.get(i, 0)
        pct = int(count / total * 100)
        bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
        text += f"{opt}\n{bar} {pct}% ({count} صوت)\n\n"
    await q.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="polls")]
        ])
    )


# ==================== CONTACT ====================
async def contact(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    text = "👥 *تواصل مع الهيئة الطلابية:*\n\n"
    buttons = []
    for name, link in UNION_CONTACTS.items():
        text += f"• *{name}:* {link}\n"
    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb.back_main_kb())


# ==================== POINTS ====================
async def points_menu(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    user = db.get_user(uid)
    pts = user["points"] if user else 0
    await q.edit_message_text(
        f"🎁 *نقاطك ومكافآتك*\n\n"
        f"⭐ نقاطك الحالية: *{pts}* نقطة\n\n"
        f"🔹 طرق كسب النقاط:\n"
        f"• التسجيل: 10 نقاط\n"
        f"• حضور فعالية: 5 نقاط\n"
        f"• المشاركة في تصويت: 2 نقاط\n"
        f"• التسجيل في نشاط: 5 نقاط",
        parse_mode="Markdown",
        reply_markup=kb.points_kb()
    )


async def points_leaderboard(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    leaders = db.get_leaderboard(10)
    text = "🏆 *المتصدرون:*\n\n"
    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7
    for i, u in enumerate(leaders):
        name = u["full_name"] or "بدون اسم"
        text += f"{medals[i]} {name} - {u['points']} نقطة\n"
    await q.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="points")]
        ])
    )


async def points_log(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    logs = db.get_points_log(q.from_user.id)
    text = "📜 *سجل نقاطك:*\n\n"
    if not logs:
        text += "لا يوجد سجل بعد."
    for log in logs:
        sign = "+" if log["points"] > 0 else ""
        text += f"{sign}{log['points']} نقطة - {log['reason']} ({log['created_at'][:10]})\n"
    await q.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 رجوع", callback_data="points")]
        ])
    )


# ==================== AI ASSISTANT ====================
async def ai_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await q.edit_message_text(
        "💬 *المساعد الذكي* 🤖\n\n"
        "اكتب سؤالك وسأجيبك فوراً!\n"
        "أرسل /cancel للإلغاء."
    )
    return AI_QUESTION


async def ai_answer(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    question = update.message.text
    await update.message.reply_text("⏳ أفكر في إجابتك...")

    if not OPENAI_API_KEY:
        # رد افتراضي بدون AI
        await update.message.reply_text(
            f"💬 سؤالك: *{question}*\n\n"
            f"🤖 للأسف خدمة AI غير متوفرة حالياً. "
            f"تواصل مع الهيئة مباشرة للمساعدة.",
            parse_mode="Markdown",
            reply_markup=kb.back_main_kb()
        )
        return AI_QUESTION

    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "أنت مساعد ذكي لبوت اتحاد الطلاب في جامعة عراقية. أجب بالعربية بشكل مختصر ومفيد."},
                {"role": "user", "content": question}
            ],
            max_tokens=500
        )
        answer = response.choices[0].message.content
    except Exception as e:
        answer = f"عذراً، حدث خطأ في الاتصال بالمساعد الذكي. حاول مرة أخرى لاحقاً."

    await update.message.reply_text(
        f"💬 *{question}*\n\n🤖 {answer}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("❓ سؤال آخر", callback_data="ai")],
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="main_menu")]
        ])
    )
    return AI_QUESTION


# ==================== ACTIVITIES ====================
async def activities(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    acts = db.get_activities()
    if not acts:
        await q.edit_message_text("🎯 لا توجد أنشطة حالياً.", reply_markup=kb.back_main_kb())
        return
    await q.edit_message_text(
        "🎯 *الأنشطة والمسابقات:*",
        parse_mode="Markdown",
        reply_markup=kb.activities_list_kb(acts)
    )


async def activity_detail(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    activity_id = int(q.data.replace("activity_detail_", ""))
    acts = db.get_activities()
    act = next((a for a in acts if a["id"] == activity_id), None)
    if not act:
        return
    count = db.get_activity_participants_count(activity_id)
    text = (
        f"🎯 *{act['title']}*\n\n"
        f"📝 {act['description']}\n\n"
        f"⏰ آخر موعد: {act['deadline']}\n"
        f"👥 المسجلون: {count}"
    )
    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb.activity_detail_kb(activity_id))


async def activity_join(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    activity_id = int(q.data.replace("activity_join_", ""))
    success = db.register_for_activity(activity_id, q.from_user.id)
    if success:
        await q.answer("✅ تم تسجيلك! +5 نقاط 🎁", show_alert=True)
    else:
        await q.answer("⚠️ أنت مسجل في هذا النشاط بالفعل!", show_alert=True)


# ==================== TOOLS ====================
async def tools(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    tool_list = db.get_tools()
    await q.edit_message_text(
        "🛠️ *أدوات ومساعدات للطلاب:*\nاضغط على أي أداة للوصول إليها:",
        parse_mode="Markdown",
        reply_markup=kb.tools_list_kb(tool_list)
    )


# ==================== ADMIN ====================
async def admin_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ غير مصرح لك بالوصول.")
        return
    stats = {
        "users": db.get_users_count(),
        "events": len(db.get_events()),
        "files": len(db.get_files()),
        "polls": len(db.get_polls()),
    }
    await update.message.reply_text(
        f"🛠️ *لوحة تحكم الأدمن*\n\n"
        f"👥 الطلاب: {stats['users']}\n"
        f"📅 الفعاليات: {stats['events']}\n"
        f"📚 الملفات: {stats['files']}\n"
        f"📊 التصويتات: {stats['polls']}",
        parse_mode="Markdown",
        reply_markup=kb.admin_main_kb()
    )


async def adm_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    if not is_admin(uid):
        await q.answer("⛔ غير مصرح!", show_alert=True)
        return
    await q.answer()
    data = q.data

    if data == "adm_stats":
        stats_text = (
            f"📊 *إحصائيات البوت:*\n\n"
            f"👥 إجمالي الطلاب: {db.get_users_count()}\n"
            f"📅 الفعاليات: {len(db.get_events(False))}\n"
            f"📚 الملفات: {len(db.get_files())}\n"
            f"📊 التصويتات: {len(db.get_polls(False))}\n"
            f"📝 الاقتراحات: {len(db.get_suggestions())}"
        )
        await q.edit_message_text(stats_text, parse_mode="Markdown", reply_markup=kb.admin_main_kb())

    elif data == "adm_suggestions":
        suggs = db.get_suggestions("pending")
        if not suggs:
            await q.edit_message_text("📝 لا توجد اقتراحات جديدة.", reply_markup=kb.admin_main_kb())
            return
        text = f"📝 *الاقتراحات والشكاوي الجديدة ({len(suggs)}):*\n\n"
        for s in suggs[:10]:
            text += f"#{s['id']} - {s['type']} من {s['full_name'] or 'مجهول'}\n{s['content']}\n\n---\n\n"
        await q.edit_message_text(text[:4000], parse_mode="Markdown", reply_markup=kb.admin_main_kb())

    elif data == "adm_users":
        users = db.get_all_users()[:20]
        text = f"👥 *الطلاب المسجلون ({db.get_users_count()}):*\n\n"
        for u in users:
            text += f"• {u['full_name']} | {u['college']} | {u['year']}\n"
        await q.edit_message_text(text[:4000], parse_mode="Markdown", reply_markup=kb.admin_main_kb())

    elif data in ["adm_new_ann", "adm_new_event", "adm_new_poll",
                  "adm_upload_file", "adm_broadcast", "adm_new_activity",
                  "adm_give_points"]:
        instructions = {
            "adm_new_ann": "📢 أرسل: *عنوان الإعلان | نص الإعلان*\nمثال: `أهم إعلان | محتوى الإعلان هنا`",
            "adm_new_event": "📅 أرسل: *العنوان | الوصف | المكان | التاريخ (YYYY-MM-DD) | الوقت (HH:MM)*\nمثال: `ندوة علمية | وصف | قاعة A | 2025-03-15 | 10:00`",
            "adm_new_poll": "📊 أرسل: *عنوان الاستطلاع | خيار1 , خيار2 , خيار3*\nمثال: `أفضل وقت للفعاليات؟ | الصباح , المساء , الليل`",
            "adm_upload_file": "📚 أرسل: *عنوان الملف | السنة | الكلية*\nثم أرفق الملف في الرسالة.",
            "adm_broadcast": "📢 اكتب نص الرسالة الجماعية:",
            "adm_new_activity": "🎯 أرسل: *عنوان النشاط | الوصف | آخر موعد (YYYY-MM-DD)*\nمثال: `مسابقة تصوير | وصف | 2025-04-01`",
            "adm_give_points": "🎁 أرسل: *ID المستخدم | عدد النقاط | السبب*\nمثال: `123456789 | 20 | مشاركة مميزة`",
        }
        ctx.user_data["adm_action"] = data
        await q.edit_message_text(
            instructions[data],
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("❌ إلغاء", callback_data="adm_cancel")]
            ])
        )

    elif data == "adm_cancel":
        await admin_cmd_callback(update, ctx)


async def admin_cmd_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.edit_message_text(
        "🛠️ *لوحة تحكم الأدمن:*",
        parse_mode="Markdown",
        reply_markup=kb.admin_main_kb()
    )


async def adm_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """معالجة رسائل الأدمن"""
    if not is_admin(update.effective_user.id):
        return
    action = ctx.user_data.get("adm_action")
    if not action:
        return
    text = update.message.text or ""
    parts = [p.strip() for p in text.split("|")]

    try:
        if action == "adm_new_ann":
            if len(parts) >= 2:
                db.add_announcement(parts[0], parts[1], update.effective_user.id)
                await update.message.reply_text("✅ تم إضافة الإعلان!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ تنسيق خاطئ! أرسل: العنوان | النص")

        elif action == "adm_new_event":
            if len(parts) >= 5:
                db.add_event(parts[0], parts[1], parts[2], parts[3], parts[4], update.effective_user.id)
                await update.message.reply_text("✅ تم إضافة الفعالية!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ تنسيق خاطئ!")

        elif action == "adm_new_poll":
            if len(parts) >= 2:
                options = [o.strip() for o in parts[1].split(",")]
                db.add_poll(parts[0], options, update.effective_user.id)
                await update.message.reply_text("✅ تم إنشاء التصويت!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ تنسيق خاطئ!")

        elif action == "adm_broadcast":
            all_ids = db.get_all_user_ids()
            sent, failed = 0, 0
            await update.message.reply_text(f"⏳ جاري الإرسال لـ {len(all_ids)} طالب...")
            for uid in all_ids:
                try:
                    await ctx.bot.send_message(uid, text, parse_mode="Markdown")
                    sent += 1
                    await asyncio.sleep(0.05)
                except:
                    failed += 1
            await update.message.reply_text(
                f"✅ اكتمل الإرسال!\n✔ نجح: {sent}\n✖ فشل: {failed}",
                reply_markup=kb.admin_main_kb()
            )

        elif action == "adm_new_activity":
            if len(parts) >= 3:
                db.add_activity(parts[0], parts[1], parts[2])
                await update.message.reply_text("✅ تم إضافة النشاط!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ تنسيق خاطئ!")

        elif action == "adm_give_points":
            if len(parts) >= 3:
                db.add_points(int(parts[0]), int(parts[1]), parts[2])
                await update.message.reply_text(f"✅ تم منح {parts[1]} نقطة!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ تنسيق خاطئ!")

        elif action == "adm_upload_file":
            doc = update.message.document
            if doc and len(parts) >= 3:
                db.add_file(parts[0], doc.file_id, doc.mime_type, parts[2], parts[1], update.effective_user.id)
                await update.message.reply_text("✅ تم رفع الملف!", reply_markup=kb.admin_main_kb())
            else:
                await update.message.reply_text("❌ أرسل النص أولاً ثم الملف معاً.")

    except Exception as e:
        await update.message.reply_text(f"❌ خطأ: {e}")

    ctx.user_data.pop("adm_action", None)


async def cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data.clear()
    await update.message.reply_text("❌ تم الإلغاء.", reply_markup=kb.back_main_kb())
    return ConversationHandler.END
