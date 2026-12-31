import os
import sys
import random
import asyncio
import html
from datetime import date

from telegram import Bot, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from facts import FACTS

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])

EMOJI = {"physics": "⚛️", "biology": "🧬", "psychology": "🧠", "math": "📐"}
TITLES = {"physics": "Physics", "biology": "Biology", "psychology": "Psychology", "math": "Math"}


def build_all_facts():
    cats = ["physics", "biology", "psychology", "math"]
    cats += [c for c in FACTS if c not in cats]
    max_len = max(len(FACTS[c]) for c in cats)
    all_facts = []
    for i in range(max_len):
        for c in cats:
            if i < len(FACTS[c]):
                all_facts.append((c, FACTS[c][i]))
    return all_facts


def pick_daily_fact():
    all_facts = build_all_facts()
    day = date.today().timetuple().tm_yday
    return all_facts[day % len(all_facts)]


def format_fact(cat, item):
    url = html.escape(item["url"], quote=True)
    text = html.escape(item["text"])
    return (
        f"{EMOJI.get(cat, '💡')} <b>{TITLES.get(cat, cat)}</b>\n\n"
        f"{text}\n\n"
        f'<a href="{url}">Подробнее</a>'
    )


async def send_once():
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    if event_name != "schedule":
        cat, item = random.choice(build_all_facts())
    else:
        cat, item = pick_daily_fact()

    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(
        chat_id=CHAT_ID,
        text=format_fact(cat, item),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    print(f"Отправлено ({cat}): {item['text']}")


# --- Режим постоянного бота (для Mac / сервера) ---

async def reply_fact(update: Update, cat=None):
    if cat:
        item = random.choice(FACTS[cat])
    else:
        cat, item = random.choice(build_all_facts())
    await update.message.reply_text(
        format_fact(cat, item),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот с фактами 🧠\n\n"
        "Команды:\n"
        "/fact — случайный факт\n"
        "/physics — физика\n"
        "/biology — биология\n"
        "/psychology — психология\n"
        "/math — математика"
    )


async def cmd_fact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await reply_fact(update)


async def cmd_physics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await reply_fact(update, "physics")


async def cmd_biology(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await reply_fact(update, "biology")


async def cmd_psychology(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await reply_fact(update, "psychology")


async def cmd_math(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await reply_fact(update, "math")


def run_serve():
    
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("fact", cmd_fact))
    app.add_handler(CommandHandler(["physics", "phys"], cmd_physics))
    app.add_handler(CommandHandler(["biology", "bio"], cmd_biology))
    app.add_handler(CommandHandler(["psychology", "psy"], cmd_psychology))
    app.add_handler(CommandHandler(["math", "maths"], cmd_math))

    print("Бот слушает команды. Ctrl+C — остановить.")
    app.run_polling()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        run_serve()
    else:
        asyncio.run(send_once())
