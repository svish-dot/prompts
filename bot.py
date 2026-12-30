from __future__ import annotations

import os
from pathlib import Path

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message, Update
from telegram.ext import ApplicationBuilder, CallbackQueryHandler, CommandHandler, ContextTypes

BASE_DIR = Path(__file__).resolve().parent
START_PHOTO_PATH = BASE_DIR / "assets" / "start.jpg"
START_CAPTION = (
    "Промпты для сайтов\n"
    "Готовые промпты для Claude Code, Cursor, Lovable и v0."
)
PLACEHOLDER_TEXT = "Раздел в разработке."
CALLBACK_DATA = {
    "catalog": "Каталог",
    "account": "Личный кабинет",
    "promo": "Промокоды",
    "support": "Поддержка",
}


def start_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text=text, callback_data=callback_data)]
        for callback_data, text in CALLBACK_DATA.items()
    ]
    return InlineKeyboardMarkup(buttons)


async def send_start(message: Message, photo_path: Path = START_PHOTO_PATH) -> None:
    with photo_path.open("rb") as photo:
        await message.reply_photo(
            photo=photo,
            caption=START_CAPTION,
            reply_markup=start_keyboard(),
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_message is not None:
        await send_start(update.effective_message)


async def show_placeholder(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    if query.message is not None:
        await query.message.reply_text(PLACEHOLDER_TEXT)


def build_application(token: str):
    application = ApplicationBuilder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        CallbackQueryHandler(
            show_placeholder,
            pattern="^(catalog|account|promo|support)$",
        )
    )
    return application


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and add your token."
        )
    build_application(token).run_polling()


if __name__ == "__main__":
    main()
