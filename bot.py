from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from config import TOKEN


def main_menu():
    keyboard = [
        [InlineKeyboardButton("📊 Анализ текста", callback_data="choose_mode")],
        [InlineKeyboardButton("ℹ️ Что я умею", callback_data="about")],
    ]
    return InlineKeyboardMarkup(keyboard)


def mode_menu():
    keyboard = [
        [InlineKeyboardButton("📊 Слова + символы", callback_data="mode_all")],
        [InlineKeyboardButton("🔤 Только слова", callback_data="mode_words")],
        [InlineKeyboardButton("🔢 Только символы", callback_data="mode_symbols")],
        [InlineKeyboardButton("⬅️ В меню", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def back_menu():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ В меню", callback_data="menu")]]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я Telegram-бот для анализа текста.\n"
        "Выбери действие:",
        reply_markup=main_menu(),
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "menu":
        context.user_data.clear()
        await query.edit_message_text(
            "Главное меню:",
            reply_markup=main_menu(),
        )

    elif query.data == "about":
        await query.edit_message_text(
            "Я умею анализировать текст в разных режимах:\n"
            "- слова и символы\n"
            "- только слова\n"
            "- только символы\n\n"
            "Выбери режим и отправь текст.",
            reply_markup=back_menu(),
        )

    elif query.data == "choose_mode":
        await query.edit_message_text(
            "Выбери режим анализа:",
            reply_markup=mode_menu(),
        )

    elif query.data.startswith("mode_"):
        context.user_data["mode"] = query.data
        await query.edit_message_text(
            "Режим выбран. Отправь текст для анализа.",
            reply_markup=back_menu(),
        )


async def analyze_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    mode = context.user_data.get("mode")

    if not mode:
        await update.message.reply_text(
            "Сначала выбери режим анализа в меню.",
            reply_markup=main_menu(),
        )
        return

    words = len(text.split())
    symbols = len(text)

    if mode == "mode_all":
        response = (
            f"📊 Результат анализа:\n"
            f"Слова: {words}\n"
            f"Символы: {symbols}"
        )
    elif mode == "mode_words":
        response = f"🔤 Количество слов: {words}"
    elif mode == "mode_symbols":
        response = f"🔢 Количество символов: {symbols}"
    else:
        response = "Ошибка режима анализа."

    await update.message.reply_text(response, reply_markup=back_menu())


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, analyze_text))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
