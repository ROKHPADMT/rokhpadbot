import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("RUBIKA_BOT_TOKEN")

if not token:
    raise SystemExit("ERROR: RUBIKA_BOT_TOKEN not found in .env")

base = f"https://botapi.rubika.ir/v3/{token}"

try:
    poll = requests.post(
        f"{base}/getUpdates",
        json={"limit": 10},
        timeout=30
    )
    print("getUpdates HTTP:", poll.status_code)
    poll.raise_for_status()
    poll_data = poll.json()

    if poll_data.get("status") != "OK":
        print("getUpdates API status:", poll_data.get("status"))
        raise SystemExit("Could not retrieve updates")

    updates = (poll_data.get("data") or {}).get("updates") or []
    target = None

    for update in reversed(updates):
        if update.get("type") == "NewMessage":
            message = update.get("new_message") or {}
            if message.get("chat_id") or update.get("chat_id"):
                target = (update, message)
                break

    if not target:
        raise SystemExit(
            "No NewMessage found. Send a new message to @RokhpadRubikabot, then run again."
        )

    update, message = target
    chat_id = message.get("chat_id") or update.get("chat_id")
    message_id = message.get("message_id")

    payload = {
        "chat_id": chat_id,
        "text": "سلام! پیام شما دریافت شد. ربات رخپاد در حال راه‌اندازی است."
    }
    if message_id:
        payload["reply_to_message_id"] = message_id

    sent = requests.post(
        f"{base}/sendMessage",
        json=payload,
        timeout=30
    )
    print("sendMessage HTTP:", sent.status_code)
    sent.raise_for_status()

    result = sent.json()
    print("sendMessage API status:", result.get("status", "UNKNOWN"))

    if result.get("status") == "OK":
        data = result.get("data") or {}
        print("Message sent:", bool(data.get("message_id")))
        print("SUCCESS: Check the Rubika chat for the bot reply.")
    else:
        print("Send failed. API status detail:", result.get("status_det", "not provided"))

except requests.exceptions.Timeout:
    print("ERROR: Request timed out")
except requests.exceptions.RequestException as exc:
    print("ERROR:", type(exc).__name__)
except ValueError:
    print("ERROR: API returned invalid JSON")
except (AttributeError, TypeError):
    print("ERROR: Unexpected API response structure")
