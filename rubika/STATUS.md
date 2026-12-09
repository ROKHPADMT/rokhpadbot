# Rubika Bot Progress — 2026-12-09

## Reference architecture
- Telegram bot source `rokbot.py` is the canonical behavioral template.
- All Rokhpad messaging bots must share the same menu labels, order, prompts, workflow steps, and registration logic.
- Rubika implementation is standalone; Telegram source remains untouched.
- Python 3.11, direct Rubika Bot API v3, `requests` and `python-dotenv`.

## Rubika identity and local setup
- Username: `RokhpadRubikabot`
- Display name: `ROKHPAD`
- Bot ID: `b0BXxR09b15d793fd2b199ca64139e96`
- Public URL: https://rubika.ir/RokhpadRubikabot
- Local project folder: `C:\\Rokhpad_Lab\\RokhpadRubikabot`
- Local `.env` contains `RUBIKA_BOT_TOKEN`; never print or commit it.
- Dependencies confirmed locally: `requests 2.34.2`, `python-dotenv 1.2.4`.

## Confirmed API tests
- `getMe`: PASS (HTTP 200, API status OK, correct bot identity).
- `getUpdates`: PASS (HTTP 200, API status OK, received NewMessage including text `سلام`).
- `sendMessage`: PASS (HTTP 200, API status OK, message sent true).
- Owner visually confirmed the bot's reply in the Rubika chat.
- Continuous polling bot was tested by owner; a new `سلام` received the expected automatic reply.

## Telegram reference menu copied from root `rokbot.py`
Main menu:
1. 🔧 درخواست سرویس
2. 🤖 سفارش ساخت ربات
3. 📞 صحبت با کارشناس
4. ℹ️ خدمات رخپاد

Service submenu:
- 🔧 مشکل کامپیوتر / لپ‌تاپ
- 💾 بازیابی اطلاعات
- 🖨️ پرینتر و تجهیزات
- 🌐 شبکه و اینترنت
- ❌ لغو

Service request flow:
service selection → problem description → Tehran area → منزل/محل کار → phone → summary → confirmation and save.

Bot order flow:
purpose → platform (تلگرام، روبیکا، بله، چند پیام‌رسان / سایر) → phone → save.

Expert contact flow:
phone → register contact request.

Services info:
show the same service list as Telegram.

## Rubika implementation files
- `rubika/rubika_bot.py`: first continuous polling echo/welcome bot; keep as the known-good baseline.
- `rubika/rubika_bot_menu.py`: first implementation of Telegram-matching menu and workflows.
  - Uses Rubika `chat_keypad` for reply keyboards.
  - Persists service requests and bot orders in SQLite (`rokhpad_rubika.db`).
  - Persists in-progress user flow state in SQLite.
  - Includes cancel handling and a main-menu return.
  - Includes duplicate message protection.
  - Reads manager destination only from optional `RUBIKA_ADMIN_CHAT_ID`; do not reuse Telegram `ADMIN_CHAT_ID` because it is a different platform/chat identifier.
  - If `RUBIKA_ADMIN_CHAT_ID` is not configured, requests are saved locally and manager notification is skipped.
- `test_rubika_api.py`, `test_rubika_updates.py`, and `test_rubika_send.py` are test scripts; preserve them.

## Known deferred item
- The missing sender identifier in the Telegram manager notification is a known Telegram-side defect. Owner explicitly deferred fixing it until after the menu workflows are completed. Do not divert current work to this issue.
- Do not treat the Telegram manager chat ID as a Rubika manager chat ID.

## Current status
- API authentication, update reception, message sending: PASS.
- Automatic polling and reply: PASS.
- Telegram-matching Rubika menu/workflow code: COMMITTED; local installation and functional test pending.
- Rubika manager chat destination: NOT CONFIGURED.
- Final review / small fixes: deferred until menu flows are tested.
- Local RokhpadServer deployment: NOT TESTED.

## Immediate next step
Install `rubika_bot_menu.py` as a new local file in `C:\\Rokhpad_Lab\\RokhpadRubikabot`, stop the old polling process with Ctrl+C before starting the new one, then test /start and each menu branch. Do not close or overwrite the owner's currently open Notepad windows; save the new script under its distinct filename.
