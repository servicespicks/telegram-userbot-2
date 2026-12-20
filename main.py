import asyncio
import json
import logging
import os
from datetime import datetime
from threading import Thread
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv
from flask import Flask
from telethon import TelegramClient
from telethon.sessions import StringSession

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("telegram-userbot-2")

app = Flask(__name__)


@app.get("/")
def health():
    return {"status": "ok", "service": "telegram-userbot-2"}


def start_health_server():
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def load_schedule():
    raw = os.getenv("SCHEDULE_JSON", "[]")
    try:
        schedule = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("SCHEDULE_JSON must be valid JSON.") from exc

    if not isinstance(schedule, list):
        raise RuntimeError("SCHEDULE_JSON must be a JSON list.")

    for index, item in enumerate(schedule):
        if not isinstance(item, dict):
            raise RuntimeError(f"Schedule item {index + 1} must be an object.")
        time_value = item.get("time")
        message = item.get("text")
        if not isinstance(time_value, str) or len(time_value) != 5:
            raise RuntimeError(f"Schedule item {index + 1} needs time in HH:MM format.")
        try:
            datetime.strptime(time_value, "%H:%M")
        except ValueError as exc:
            raise RuntimeError(f"Invalid schedule time: {time_value}") from exc
        if not isinstance(message, str) or not message.strip():
            raise RuntimeError(f"Schedule item {index + 1} needs non-empty text.")

    return schedule


async def run_userbot():
    api_id = int(required_env("API_ID"))
    api_hash = required_env("API_HASH")
    session_string = required_env("SESSION_STRING")
    chat_id = int(required_env("CHAT_ID"))
    timezone_name = os.getenv("TIMEZONE", "Asia/Dhaka").strip()
    startup_message = os.getenv("STARTUP_MESSAGE", "").strip()
    schedule = load_schedule()

    try:
        local_tz = ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError(f"Unknown timezone: {timezone_name}") from exc

    client = TelegramClient(StringSession(session_string), api_id, api_hash)

    async with client:
        me = await client.get_me()
        target = await client.get_entity(chat_id)
        log.info("Signed in as Telegram user ID %s. Target group verified.", me.id)

        if startup_message:
            await client.send_message(target, startup_message)

        sent_this_minute = None
        while True:
            now = datetime.now(local_tz)
            minute_key = now.strftime("%Y-%m-%d %H:%M")

            if minute_key != sent_this_minute:
                for item in schedule:
                    if item["time"] == now.strftime("%H:%M"):
                        try:
                            await client.send_message(target, item["text"])
                            log.info("Scheduled message sent at %s.", now.strftime("%H:%M"))
                        except Exception:
                            log.exception("Could not send scheduled message.")
                sent_this_minute = minute_key

            await asyncio.sleep(5)


if __name__ == "__main__":
    Thread(target=start_health_server, daemon=True).start()
    asyncio.run(run_userbot())
