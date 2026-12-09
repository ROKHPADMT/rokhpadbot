import os
import requests
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("RUBIKA_BOT_TOKEN")

if not token:
    raise SystemExit("ERROR: RUBIKA_BOT_TOKEN not found in .env")

url = f"https://botapi.rubika.ir/v3/{token}/getUpdates"

try:
    response = requests.post(url, json={"limit": 10}, timeout=30)
    print("HTTP Status:", response.status_code)
    response.raise_for_status()
    payload = response.json()

    print("API status:", payload.get("status", "UNKNOWN"))
    data = payload.get("data") or {}
    updates = data.get("updates") or []

    print("Updates received:", len(updates))
    print("Next offset available:", bool(data.get("next_offset_id")))

    for index, update in enumerate(updates, start=1):
        message = update.get("new_message") or {}
        print(f"Update {index}:")
        print("  type:", update.get("type", ""))
        print("  chat_id available:", bool(update.get("chat_id")))
        print("  message_id available:", bool(message.get("message_id")))
        print("  sender_id available:", bool(message.get("sender_id")))
        print("  text:", (message.get("text") or "")[:300])

    if not updates:
        print("No pending updates. Send a message to @RokhpadRubikabot and run this test again.")

except requests.exceptions.Timeout:
    print("ERROR: Request timed out")
except requests.exceptions.RequestException as exc:
    print("ERROR:", type(exc).__name__)
except ValueError:
    print("ERROR: API returned invalid JSON")
except (AttributeError, TypeError):
    print("ERROR: Unexpected API response structure")
