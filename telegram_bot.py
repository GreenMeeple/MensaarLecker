#!/usr/bin/env python3
"""@Mensaar_Bot — The wisest (and hungriest) Saarbrücken Mensa owl on Telegram."""

from __future__ import annotations

import logging
import os
import random
from datetime import time as dt_time

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from bot_src import (
    ABOUT,
    HELP,
    NOPE,
    QUOTES,
    SubscriberStore,
    get_menu,
    get_next_menu,
    get_stats,
    is_menu_query,
    menu_service,
)
from mensaar.config import BERLIN_TZ

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("mensaar_bot")

SUBSCRIBERS = SubscriberStore(os.getenv("SUBSCRIBERS_FILE", "subscribers.json"))


def build_owl_keyboard() -> InlineKeyboardMarkup:
    """Build the interactive owl control panel keyboard."""
    keyboard = [
        [
            InlineKeyboardButton("📜 UdS + HTW Today", callback_data="8J+TnCBBbGwgTWVudQ=="),
            InlineKeyboardButton("📅 Next Open Day", callback_data="next_all"),
        ],
        [
            InlineKeyboardButton("🍽️ UdS", callback_data="8J+Nve+4jyBVZFMgbWVudQ=="),
            InlineKeyboardButton("🍽️ HTW", callback_data="8J+Nve+4jyBIVFcgTWVudQ=="),
            InlineKeyboardButton("🏥 Homburg", callback_data="menu_hom"),
        ],
        [
            InlineKeyboardButton("🍟 Fries & Stats", callback_data="stats"),
            InlineKeyboardButton("🦉 Hoot", callback_data="8J+miSBIb290"),
        ],
        [
            InlineKeyboardButton("❓ Help", callback_data="4p2TIEhlbHA="),
            InlineKeyboardButton("ℹ️ About", callback_data="4oS577iPIEFib3V0"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return
    await query.answer()
    data = query.data or ""
    logger.info("Callback query received: %s", data)

    match data:
        case "8J+TnCBBbGwgTWVudQ==":  # 📜 All Menu
            msg = menu_service.get_combined_menu(("sb", "htwcrb"))
        case "8J+Nve+4jyBVZFMgbWVudQ==":  # 🍽️ UdS Menu
            msg = get_menu("UdS")
        case "8J+Nve+4jyBIVFcgTWVudQ==":  # 🍽️ HTW Menu
            msg = get_menu("HTW")
        case "menu_hom":
            msg = get_menu("hom")
        case "next_all":
            msg = menu_service.get_combined_menu(("sb", "htwcrb"), next_open=True)
        case "stats":
            msg = get_stats()
        case "4p2TIEhlbHA=":  # ❓ Help
            msg = HELP
        case "4oS577iPIEFib3V0":  # ℹ️ About
            msg = ABOUT
        case "8J+miSBIb290":  # 🦉 Hoot
            msg = random.choice(QUOTES)
        case _:
            msg = "❓ Sorry, I don't understand."

    await query.edit_message_text(
        text=msg,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=build_owl_keyboard(),
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    original_input = update.message.text
    user_input = original_input.lower()
    chat_type = update.message.chat.type
    bot_username = f"@{context.bot.username}".lower() if context.bot.username else "@mensaar_bot"

    logger.info("Text message from %s: %s", chat_type, original_input)

    if chat_type == "private" or (
        chat_type in ("group", "supergroup") and bot_username in user_input
    ):
        if is_menu_query(user_input):
            msg = menu_service.get_combined_menu(("sb", "htwcrb"))
        else:
            msg = NOPE
        await update.message.reply_text(
            msg, parse_mode=ParseMode.HTML, disable_web_page_preview=True
        )


async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await update.message.reply_text(
        "🦉 Hoot Hoot❗\nI'm glad that you chose this❗ Tell me what you want...\n"
        "Wait, why don't you just... click a button below❓",
        reply_markup=build_owl_keyboard(),
    )


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    arg = context.args[0].lower() if context.args else ""
    if arg in ("uds", "sb", "htw", "htwcrb", "hom", "homburg", "htwcas", "b4r1sta"):
        msg = get_menu(arg)
    else:
        msg = menu_service.get_combined_menu(("sb", "htwcrb"))
    await update.message.reply_text(
        msg, parse_mode=ParseMode.HTML, disable_web_page_preview=True
    )


async def tomorrow_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    msg = menu_service.get_combined_menu(("sb", "htwcrb"), day_offset=1)
    await update.message.reply_text(
        msg, parse_mode=ParseMode.HTML, disable_web_page_preview=True
    )


async def next_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    arg = context.args[0].lower() if context.args else ""
    if arg in ("uds", "sb", "htw", "htwcrb", "hom", "homburg", "htwcas", "b4r1sta"):
        msg = get_next_menu(arg)
    else:
        msg = menu_service.get_combined_menu(("sb", "htwcrb"), next_open=True)
    await update.message.reply_text(
        msg, parse_mode=ParseMode.HTML, disable_web_page_preview=True
    )


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await update.message.reply_text(
        get_stats(), parse_mode=ParseMode.HTML, disable_web_page_preview=True
    )


async def subscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    chat_id = update.effective_chat.id
    added = SUBSCRIBERS.add(chat_id)
    if added:
        text = (
            "🦉 Hoot Hoot❗ You're subscribed to the weekday morning Mensa drop!\n"
            "I'll swoop in before lunch (Mon–Fri) with today's UdS & HTW menus.\n"
            "Use /unsubscribe anytime if you suddenly learn how to cook."
        )
    else:
        text = "🦉 You're already subscribed, hungry mortal! Use /unsubscribe to opt out."
    await update.message.reply_text(text)


async def unsubscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    chat_id = update.effective_chat.id
    removed = SUBSCRIBERS.remove(chat_id)
    if removed:
        text = "🦉 Unsubscribed. Good luck surviving without my wisdom!"
    else:
        text = "🦉 You weren't subscribed anyway. Use /subscribe if you miss me."
    await update.message.reply_text(text)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await update.message.reply_text(
        "🦉 Hoot Hoot❗ Guess we have another mortal here❗\n"
        "If you have NO soul        --> /owl\n"
        "If you have NO food & soul --> /menu\n"
        "If you want tomorrow/next  --> /tomorrow or /next\n"
        "If you worship French Fries --> /stats\n"
        "If you want daily morning pings --> /subscribe\n"
        "If you HAVE a soul --> @Mensaar_Bot And start talking"
    )


async def daily_push_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send today's UdS & HTW menus to all subscribed chats on weekdays."""
    chat_ids = SUBSCRIBERS.list_chat_ids()
    if not chat_ids:
        return
    msg = "🦉 <b>Good morning, hungry mortals!</b>\n\n" + menu_service.get_combined_menu(
        ("sb", "htwcrb")
    )
    for chat_id in chat_ids:
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=msg,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
        except Exception as exc:
            logger.warning("Failed sending daily push to chat %s: %s", chat_id, exc)


def main() -> None:
    token = os.getenv("TOKEN")
    if not token:
        raise RuntimeError("TOKEN environment variable is required to run @Mensaar_Bot.")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("today", menu_cmd))
    app.add_handler(CommandHandler("tomorrow", tomorrow_cmd))
    app.add_handler(CommandHandler("next", next_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("owl", panel))
    app.add_handler(CommandHandler("subscribe", subscribe_cmd))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe_cmd))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    if app.job_queue is not None:
        push_hour = int(os.getenv("DAILY_PUSH_HOUR", "10"))
        push_min = int(os.getenv("DAILY_PUSH_MINUTE", "30"))
        app.job_queue.run_daily(
            daily_push_job,
            time=dt_time(hour=push_hour, minute=push_min, tzinfo=BERLIN_TZ),
            days=(0, 1, 2, 3, 4),
            name="daily_mensa_push",
        )
        logger.info("Scheduled daily weekday push at %02d:%02d Europe/Berlin", push_hour, push_min)

    logger.info("🦉 @Mensaar_Bot is running.")
    app.run_polling()


if __name__ == "__main__":
    main()
