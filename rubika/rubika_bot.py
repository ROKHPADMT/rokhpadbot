import os
import time
import logging
import requests
from dotenv import load_dotenv

# Load the bot token from the local .env file.
load_dotenv()
TOKEN = os.getenv("RUBIKA_BOT_TOKEN")

if not TOKEN:
    raise SystemExit("ERROR: RUBIKA_BOT_TOKEN not found in .env")

BASE_URL = f"https://botapi.rubika.ir/v3/{TOKEN}"
POLL_TIMEOUT = 30
RETRY_DELAY = 5
POLL_LIMIT = 100

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("rokhpad-rubika")


def api_call(method, payload):
    """Call one Rubika Bot API method and return its JSON response."""
    response = requests.post(
        f"{BASE_URL}/{method}",
        json=payload,
        timeout=POLL_TIMEOUT,
    )
    response.raise_for_status()
    result = response.json()

    if result.get("status") != "OK":
        detail = result.get("status_det") or result.get("status") or "Unknown API error"
        raise RuntimeError(f"Rubika API {method} failed: {detail}")

    return result.get("data") or {}


def send_text(chat_id, text, reply_to_message_id=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
    }
    if reply_to_message_id:
        payload["reply_to_message_id"] = reply_to_message_id

    api_call("sendMessage", payload)


def make_reply(text):
    """Temporary first-stage handler; the service menu will be added next."""
    incoming = (text or "").strip()

    if not incoming:
        return (
            "سلام! به ربات رخپاد خوش آمدید.\n"
            "پیام شما دریافت شد. بخش خدمات رخپاد در حال راه‌اندازی است."
        )

    return (
        "سلام! به ربات رخپاد خوش آمدید.\n"
        "پیام شما دریافت شد. بخش خدمات رخپاد در حال راه‌اندازی است.\n"
        "به‌زودی می‌توانید از طریق همین ربات درخواست خدمات ثبت کنید."
    )


def process_update(update):
    """Handle a single update. Returns True when it was handled or safely ignored."""
    if update.get("type") != "NewMessage":
        return True

    message = update.get("new_message") or {}
    chat_id = message.get("chat_id") or update.get("chat_id")
    message_id = message.get("message_id")
    text = message.get("text") or ""

    if not chat_id:
        log.warning("NewMessage ignored: chat_id is missing.")
        return True

    reply = make_reply(text)
    send_text(chat_id, reply, message_id)
    log.info("A new message was answered.")
    return True


def run():
    offset_id = None
    log.info("ROKHPAD Rubika bot is running. Stop with Ctrl+C.")

    while True:
        try:
            payload = {"limit": POLL_LIMIT}
            if offset_id:
                payload["offset_id"] = offset_id

            data = api_call("getUpdates", payload)
            updates = data.get("updates") or []

            # Process updates in the order returned. Do not advance the cursor
            # until all updates in this batch have been handled.
            for update in updates:
                process_update(update)

            next_offset_id = data.get("next_offset_id")
            if next_offset_id:
                offset_id = next_offset_id

            if not updates:
                time.sleep(1)

        except KeyboardInterrupt:
            log.info("Bot stopped by user.")
            break
        except requests.exceptions.RequestException as exc:
            log.error("Network error (%s). Retrying in %s seconds.", type(exc).__name__, RETRY_DELAY)
            time.sleep(RETRY_DELAY)
        except (ValueError, RuntimeError, TypeError, AttributeError) as exc:
            log.error("%s. Retrying in %s seconds.", str(exc), RETRY_DELAY)
            time.sleep(RETRY_DELAY)


if __name__ == "__main__":
    run()
