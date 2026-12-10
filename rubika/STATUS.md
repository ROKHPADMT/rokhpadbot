# Rubika Bot Progress — 2026-12-10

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
- `rubika/rubika_bot_menu.py`: menu and workflow implementation matching the Telegram reference.
  - Uses Rubika `chat_keypad` for reply keyboards.
  - Persists service requests and bot orders in SQLite (`rokhpad_rubika.db`).
  - Persists in-progress user flow state in SQLite.
  - Includes cancel handling and a main-menu return.
  - Includes duplicate message protection.
  - Reads manager destination only from optional `RUBIKA_ADMIN_CHAT_ID`; do not reuse Telegram `ADMIN_CHAT_ID` because it is a different platform/chat identifier.
  - If `RUBIKA_ADMIN_CHAT_ID` is not configured, requests are saved locally and manager notification is skipped.
- `test_rubika_api.py`, `test_rubika_updates.py`, and `test_rubika_send.py` are test scripts; preserve them.
- Local database file is generated beside the running script; it is runtime data and is not committed. Keep a local backup of it if submitted requests must be retained.

## 2026-12-10 local menu run and owner verification
- The owner downloaded `rubika_bot_menu.py` into `C:\\Rokhpad_Lab\\RokhpadRubikabot`; observed file size was 18,531 bytes.
- Command used: `py rubika_bot_menu.py`.
- Startup confirmed by console: `ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.`
- Console processed incoming messages continuously without a reported runtime exception.
- Owner visually confirmed the four-button main menu in Rubika:
  - 🔧 درخواست سرویس
  - 🤖 سفارش ساخت ربات
  - 📞 صحبت با کارشناس
  - ℹ️ خدمات رخپاد
- Owner reported that the bot and its tested interactions were working well.
- At 14:18 local console time, the service/order workflow reached the manager-notification step and logged:
  `Admin notification skipped: RUBIKA_ADMIN_CHAT_ID is not configured.`
  This is expected configuration behavior, not a bot crash. The manager notification was not sent.
- Repeated welcome/menu prompts visible during the first run were attributed by the owner to messages/actions from prior manual experimentation; do not treat them as a confirmed code defect.
- The owner stopped the running process with Ctrl+C at the end of the prior work session. To resume, open PowerShell and run:
  `cd C:\\Rokhpad_Lab\\RokhpadRubikabot`
  `py rubika_bot_menu.py`

## Known deferred item
- The missing sender identifier in the Telegram manager notification is a known Telegram-side defect. Owner explicitly deferred fixing it until after the menu workflows are completed. Do not divert current work to this issue.
- Do not treat the Telegram manager chat ID as a Rubika manager chat ID.

## Current status (handoff)
- Rubika API authentication, update reception, message sending: PASS.
- Automatic polling and reply: PASS.
- Main menu rendering in Rubika: PASS (owner visually verified).
- Menu/workflow execution: owner reports successful operation in local test; further systematic branch-by-branch regression remains appropriate during final review.
- Local manager notification: NOT ENABLED; `RUBIKA_ADMIN_CHAT_ID` is not configured.
- SQLite persistence is implemented; inspect the local database before claiming specific submitted records are present.
- Final review / small fixes: pending.
- Local RokhpadServer deployment: NOT TESTED.
- Telegram sender-ID defect: deferred, unchanged.

## Next actions (in order)
1. Obtain the Rubika manager chat ID safely and set `RUBIKA_ADMIN_CHAT_ID` in the local `.env`; never share the bot token.
2. Restart the Rubika menu bot and submit a test request; verify the manager receives the notification.
3. Review the saved SQLite records and systematically test each menu branch, cancellation, and return-to-main-menu behavior.
4. Only after local verification, plan deployment to RokhpadServer.
5. Keep Telegram `rokbot.py` unchanged unless the owner explicitly resumes the deferred Telegram defect.
