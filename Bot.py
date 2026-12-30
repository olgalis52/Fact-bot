import os
import asyncio
from datetime import date
from telegram import Bot
from facts import FACTS

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = int(os.environ["CHAT_ID"])


def pick_fact():
    day = date.today().timetuple().tm_yday
    all_facts = [(cat, f) for cat, facts in FACTS.items() for f in facts]
    return all_facts[day % len(all_facts)]


async def main():
    cat, fact = pick_fact()
    emoji = {"physics": "⚛️", "biology": "🧬", "psychology": "🧠", "math": "📐"}
    text = f"{emoji[cat]} *{cat.capitalize()}*\n\n{fact}"
    bot = Bot(token=BOT_TOKEN)
    await bot.send_message(chat_id=CHAT_ID, text=text, parse_mode="Markdown")
    print("Факт отправлен!")


if __name__ == "__main__":
    asyncio.run(main())
