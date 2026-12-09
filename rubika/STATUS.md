# Rubika Bot Progress — 2026-12-09

## Confirmed project decisions
- Standalone Rubika bot; Telegram source remains untouched.
- Language: Python 3.11.
- Transport: direct Rubika Bot API v3 over HTTPS using requests.
- Development folder: `C:\\Rokhpad_Lab\\RokhpadRubikabot`.
- Bot username: `RokhpadRubikabot`.
- Display name: `ROKHPAD`.
- Bot ID: `b0BXxR09b15d793fd2b199ca64139e96`.
- Public bot URL: https://rubika.ir/RokhpadRubikabot

## Local environment reported by owner
- `requests 2.34.2`
- `python-dotenv 1.2.4`
- Python 3.11
- Local `.env` contains `RUBIKA_BOT_TOKEN`; it must never be committed or printed.

## Confirmed API tests

### getMe — PASS
A local `test_rubika_api.py` calls:
`POST https://botapi.rubika.ir/v3/{TOKEN}/getMe`
and received HTTP 200, `status: OK`, with the expected bot username and ID.
The local test file is preserved and should not be overwritten.

### getUpdates — PASS
A local `test_rubika_updates.py` called `getUpdates` and received:
- HTTP 200
- API status `OK`
- 2 updates, including a `NewMessage`
- The incoming text `سلام` was present.
- A next offset was available.
The test output was sanitized; no token or chat ID was printed.

### sendMessage — PASS
A local `test_rubika_send.py` retrieved the latest `NewMessage` and sent a reply:
- getUpdates HTTP: 200
- sendMessage HTTP: 200
- sendMessage API status: `OK`
- Message sent: `True`
- Owner confirmed that the reply was visible in the Rubika chat.

## API behavior observed
- Endpoint pattern: `https://botapi.rubika.ir/v3/{TOKEN}/{METHOD}`.
- Requests use POST with JSON bodies.
- Updates are returned under `data.updates`.
- The response includes `data.next_offset_id`; the continuous bot passes this value as `offset_id` on the next poll.
- The sendMessage test used `chat_id`, `text`, and, when available, `reply_to_message_id`.

Third-party API references used during implementation:
- https://github.com/AliRn76/rubika-bot/blob/master/rubika_bot/requests.py
- https://github.com/AliRn76/rubika-bot/blob/master/docs/fa/docs/methods.md

## First continuous bot implementation
File: `rubika/rubika_bot.py`
- Continuous `getUpdates` polling loop.
- Uses `next_offset_id` as the next request's `offset_id`.
- Handles `NewMessage` and ignores other update types.
- Replies using `sendMessage` and `reply_to_message_id` when available.
- Reads the token only from local `.env`.
- Logs no token, chat ID, or message content.
- Retries after network/API errors; Ctrl+C stops the process.
- Current handler is intentionally temporary and sends a basic welcome/receipt response. Main menu and business workflows are next.

## Security and deployment rules
- Never commit `.env`, tokens, or token-bearing URLs.
- Keep this Rubika project separate from the Telegram bot.
- Test on the main Windows PC first.
- Only after successful functional tests, transfer to the local RokhpadServer and test without VPN.
- Do not claim production readiness until local-server connectivity is verified.

## Current status
- Bot identity / getMe: PASS.
- Receiving updates / getUpdates: PASS.
- Sending message / sendMessage API: PASS.
- Owner visual confirmation of reply: PASS.
- First continuous polling implementation: COMMITTED; local run test pending.
- Main menu, service requests, recovery-data requests, bot-building orders, SQLite storage, manager notifications: NOT YET IMPLEMENTED.
- Local server deployment: NOT YET TESTED.

## Next step
Copy `rubika_bot.py` into `C:\\Rokhpad_Lab\\RokhpadRubikabot`, run it locally, and confirm that it answers a fresh message without manually running test scripts. Then build the service menu and SQLite workflow.
