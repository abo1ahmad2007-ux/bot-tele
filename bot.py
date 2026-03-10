"""
🎓 بوت اتحاد الطلاب - النسخة الكاملة
مُصمَّم للنشر على Render.com
"""

import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, filters
)
from config import BOT_TOKEN, ADMIN_IDS
from database import init_db
import handlers as h

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def build_app():
    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    reg_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(h.register_start, pattern="^register$")],
        states={
            h.REG_NAME:    [MessageHandler(filters.TEXT & ~filters.COMMAND, h.reg_name)],
            h.REG_COLLEGE: [CallbackQueryHandler(h.reg_college, pattern="^col_")],
            h.REG_YEAR:    [CallbackQueryHandler(h.reg_year,    pattern="^yr_")],
            h.REG_GOV:     [CallbackQueryHandler(h.reg_gov,     pattern="^gov_")],
        },
        fallbacks=[CommandHandler("cancel", h.cancel)],
    )

    sugg_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(h.suggestion_start, pattern="^suggestion$")],
        states={
            h.SUGG_TYPE: [CallbackQueryHandler(h.sugg_type, pattern="^sugg_type_")],
            h.SUGG_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, h.sugg_text)],
        },
        fallbacks=[CommandHandler("cancel", h.cancel)],
    )

    ai_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(h.ai_start, pattern="^ai$"),
            CallbackQueryHandler(h.ai_start, pattern="^faq_ai$"),
        ],
        states={
            h.AI_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, h.ai_answer)],
        },
        fallbacks=[CommandHandler("cancel", h.cancel)],
    )

    app.add_handler(CommandHandler("start",  h.start))
    app.add_handler(CommandHandler("admin",  h.admin_cmd))
    app.add_handler(CommandHandler("cancel", h.cancel))

    app.add_handler(reg_conv)
    app.add_handler(sugg_conv)
    app.add_handler(ai_conv)

    app.add_handler(CallbackQueryHandler(h.main_menu_callback, pattern="^main_menu$"))
    app.add_handler(CallbackQueryHandler(h.announcements,      pattern="^announcements$"))
    app.add_handler(CallbackQueryHandler(h.events,             pattern="^events$"))
    app.add_handler(CallbackQueryHandler(h.event_detail,       pattern="^event_detail_"))
    app.add_handler(CallbackQueryHandler(h.event_join,         pattern="^event_join_"))
    app.add_handler(CallbackQueryHandler(h.files,              pattern="^files$"))
    app.add_handler(CallbackQueryHandler(h.files_list,         pattern="^files_"))
    app.add_handler(CallbackQueryHandler(h.file_send,          pattern="^file_get_"))
    app.add_handler(CallbackQueryHandler(h.faq,                pattern="^faq$"))
    app.add_handler(CallbackQueryHandler(h.faq_view,           pattern="^faq_view_"))
    app.add_handler(CallbackQueryHandler(h.polls,              pattern="^polls$"))
    app.add_handler(CallbackQueryHandler(h.poll_view,          pattern="^poll_view_"))
    app.add_handler(CallbackQueryHandler(h.poll_vote,          pattern="^poll_vote_"))
    app.add_handler(CallbackQueryHandler(h.poll_results,       pattern="^poll_results_"))
    app.add_handler(CallbackQueryHandler(h.contact,            pattern="^contact$"))
    app.add_handler(CallbackQueryHandler(h.points_menu,        pattern="^points$"))
    app.add_handler(CallbackQueryHandler(h.points_leaderboard, pattern="^points_leaderboard$"))
    app.add_handler(CallbackQueryHandler(h.points_log,         pattern="^points_log$"))
    app.add_handler(CallbackQueryHandler(h.activities,         pattern="^activities$"))
    app.add_handler(CallbackQueryHandler(h.activity_detail,    pattern="^activity_detail_"))
    app.add_handler(CallbackQueryHandler(h.activity_join,      pattern="^activity_join_"))
    app.add_handler(CallbackQueryHandler(h.tools,              pattern="^tools$"))
    app.add_handler(CallbackQueryHandler(h.adm_callback,       pattern="^adm_"))

    if ADMIN_IDS:
        app.add_handler(MessageHandler(
            (filters.TEXT | filters.Document.ALL) & ~filters.COMMAND & filters.User(ADMIN_IDS),
            h.adm_message
        ))

    return app


def main():
    app = build_app()
    logger.info("🚀 البوت يعمل...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
