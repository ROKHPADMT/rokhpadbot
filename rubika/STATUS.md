# Rubika Bot Progress — 2026-12-10

## Project scope and operating decision
- This chat is dedicated to completing the Rubika bot.
- The final mission in this chat is to transfer the verified Rubika bot to RokhpadServer, configure it there, and verify that it runs from the server.
- Other messaging-platform bots are to be prepared first; only after the bot set is ready will they be activated sequentially from the server.
- The owner will physically reassemble RokhpadServer and return before server-transfer work begins.
- The owner reports that drive C: on the main PC is becoming critically full. Avoid unnecessary downloads, duplicate environments, caches, and large temporary files on the main PC. Prefer moving suitable runtime/deployment work to the server when appropriate, without prematurely moving the unfinished bot.
- Keep this scope narrow: finish Rubika, document it, then server transfer/activation as the final Rubika task. Do not start unrelated bot platforms in this chat.

## Behavioral source of truth
- Telegram bot source `rokbot.py` is the canonical behavioral reference for labels, menu order, prompts, workflow steps, and request logic.
- Rubika implementation is standalone; do not modify Telegram code while completing Rubika.
- The known Telegram missing-user-identity issue is deferred to a later version and is not a blocker for launch.

## Rubika identity and local setup
- Username: `RokhpadRubikabot`
- Display name: `ROKHPAD`
- Bot ID: `b0BXxR09b15d793fd2b199ca64139e96`
- Public URL: https://rubika.ir/RokhpadRubikabot
- Local project folder: `C:\\Rokhpad_Lab\\RokhpadRubikabot`
- Python 3.11; dependencies `requests` and `python-dotenv`.
- Local `.env` contains the private `RUBIKA_BOT_TOKEN` and the manager destination setting. Never print, transmit, or commit `.env`, the bot token, or private chat identifiers.

## Current implementation files
- `rubika/rubika_bot.py`: first polling echo/welcome implementation; preserve as known-good baseline.
- `rubika/rubika_bot_menu.py`: current menu/workflow implementation.
- `rubika/test_rubika_api.py`, `rubika/test_rubika_updates.py`, `rubika/test_rubika_send.py`: API test scripts; preserve.
- Runtime SQLite database `rokhpad_rubika.db` is created beside the local script. It is local operational data, intentionally not committed. Do not delete/overwrite; back it up before migration.

## Menu and workflows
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
service selection → problem description → Tehran area → home/workplace → phone number → summary → confirmation/save.

Bot order flow:
purpose/description → platform (Telegram, Rubika, Bale, multi-messenger/other) → phone number → save.

Expert contact flow:
phone number → register contact request.

Services information:
show service list.

Cancel and return-to-main-menu handling are implemented.

## Verified behavior (owner-confirmed)
- `getMe`: HTTP 200 / API OK; correct bot identity.
- `getUpdates`: HTTP 200 / API OK; incoming updates received.
- `sendMessage`: HTTP 200 / API OK; owner received the reply.
- Continuous polling/reply was tested successfully.
- `rubika_bot_menu.py` started successfully with:
  `ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.`
- Owner visually confirmed the four-button main menu.
- Owner tested the menu interactions and reported that the bot's functions and results worked correctly.
- Initially, manager notification was skipped because `RUBIKA_ADMIN_CHAT_ID` was not configured. The owner then added the Rubika manager chat destination to the local `.env` (private value intentionally excluded from GitHub).
- After restarting the bot, the owner submitted a test request through **«صحبت با کارشناس»**. The owner explicitly confirmed: **the manager notification was successfully delivered**.
- The earlier `Admin notification skipped` condition is therefore resolved in the owner's local configuration and actual delivery test.
- The owner reports that phone number is delivered, allowing direct follow-up with the customer.

## Known issue — defer to Version 2
- Manager notifications do not currently include the customer's display name / clickable identity in the way the original Telegram bot did.
- The same symptom exists in the newer Telegram implementation; the older Telegram prototype included the user's name, which could be clicked to open the user's profile/chat.
- Rubika manager notification delivery and phone-number delivery work; this identity-display issue is not blocking order intake.
- Owner decision: do not interrupt current rollout to fix this. Record it for Version 2 and investigate consistently across Telegram and Rubika then.
- Do not claim user identity is fully captured. Phone number is currently the available contact route.
- Do not modify Telegram `rokbot.py` as part of the current Rubika work.

## Remaining Rubika work before server transfer
1. Continue final review of Rubika code and systematically test each workflow: service request, bot order, expert contact, services information, cancel, and return-to-main-menu.
2. Check local SQLite persistence and verify records without exposing personal customer data in GitHub.
3. Review startup/recovery behavior and safe configuration for long-running server operation.
4. Preserve a clear local backup of the working source and database before moving anything.
5. When the owner has reassembled RokhpadServer, transfer the Rubika project and its required runtime configuration securely, without committing `.env` or the database.
6. Start the bot on the server and verify real Rubika updates, replies, and manager notifications there. This is the final mission of this chat.

## Server context (known, not yet deployment-verified)
- Windows 10 Pro 64-bit, version 22H2.
- Hostname: `DESKTOP-RMK48FV`.
- LAN address previously recorded: `192.168.1.100`.
- Hardware: Pentium E5200 2.5 GHz, 4 GB DDR2 RAM, 250 GB HDD.
- Server was physically disassembled by the owner and is to be reassembled before deployment.
- No claim is made that Rubika has already been deployed or tested on this server.

## Handoff/security rules
- Never commit `.env`, bot tokens, private manager chat IDs, customer phone numbers, or the runtime SQLite database.
- Keep the Telegram source untouched; it remains the behavioral reference.
- Keep the current Version 1 operational unless a concrete defect blocks order intake.
- Commit source/documentation changes to `ROKHPADMT/rokhpadbot` and verify the resulting GitHub files.


## Server deployment update — 2026-12-11
- Server deployment is now successful: the owner copied the seven Rubika project entries into `D:\\RokhpadServer\\Rubika`; the original main-PC source remains intact.
- Server Python 3.11 was present. The owner installed `requests 2.34.2`; `python-dotenv 1.0.1` was already available. No reinstall is needed unless a later concrete error indicates otherwise.
- From `D:\\RokhpadServer\\Rubika`, `py rubika_bot_menu.py` launched successfully and logged: `ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.`
- The owner tested the bot in Rubika and confirmed that it works correctly on the server.
- A subsequent power outage stopped the server process. The files and Python packages are not reported lost; the bot simply needs to be relaunched after boot until startup automation is configured.
- Remaining final task: configure and test automatic startup/recovery on Windows. NSSM at `C:\\NSSM\\nssm.exe` is a historical note only and must be checked before use.
- Full current server layout, file inventory, runtime details, exact launch command, power-loss behavior, security rules, and automation handoff are documented in [SERVER_DEPLOYMENT_CHECKPOINT_2026-12-11.md](SERVER_DEPLOYMENT_CHECKPOINT_2026-12-11.md).
- Do not commit `.env`, the SQLite database, tokens, private chat IDs, or customer data. Do not modify Telegram source.
