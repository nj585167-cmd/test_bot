import requests
import os
from ai_agent import final_agent

from langchain_core.messages import HumanMessage

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
# ---------------------------------------------------------------------------
# Config / environment
# ---------------------------------------------------------------------------

tel_key = "tel_key"

# ---------------------------------------------------------------------------
# Telegram helpers
# ---------------------------------------------------------------------------
def verify_bot_token():
    resp = requests.get(f"https://api.telegram.org/bot{tel_key}/getMe", timeout=10)
    resp.raise_for_status()
    print(resp.json())

def extract_text(msg) -> str:
    """Gemini sometimes returns a LIST of blocks instead of a plain string."""
    c = msg.content
    if isinstance(c, str):
        return c
    parts = [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
    return "\n".join(p for p in parts if p).strip() or "(no reply)"


def force_takeover():
    """Kick any old bot instance off this token before polling starts."""
    import time

    base = f"https://api.telegram.org/bot{tel_key}"
    requests.post(f"{base}/deleteWebhook", params={"drop_pending_updates": True}, timeout=10)
    try:
        requests.get(f"{base}/getUpdates", params={"offset": -1, "timeout": 0}, timeout=10)
    except Exception:
        pass
    time.sleep(3)
    print("Takeover done")


import nest_asyncio
nest_asyncio.apply()

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("GOT:", update.message.text)

    result = await final_agent.ainvoke(
        {"messages":[HumanMessage(content=update.message.text)]},
        config={"configurable":{"thread_id": str(update.effective_chat.id)}}
    )

    reply = extract_text(result["messages"][-1])
    print("REPLY:", reply[:80])
    await update.message.reply_text(reply)

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
import sys
import asyncio
from telegram.request import HTTPXRequest
from telegram.ext import Application


def main():
    verify_bot_token()
    force_takeover()

    # Disable HTTP connection pooling to prevent httpcore async errors
    custom_request = HTTPXRequest(
        connection_pool_size=1,
        read_timeout=20.0,
        write_timeout=20.0,
        connect_timeout=20.0,
        pool_timeout=20.0
    )

    app = (
        Application.builder()
        .token(tel_key)
        .request(custom_request)
        .get_updates_request(custom_request)
        .build()
    )

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

    print("BOT IS LIVE - message it on Telegram")
    app.run_polling(close_loop=False)

if __name__ == "__main__":
    main()