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

## Confirmed API test
A local `test_rubika_api.py` calls:
`POST https://botapi.rubika.ir/v3/{TOKEN}/getMe`
and received HTTP 200, `status: OK`, with the expected bot username and ID.
The local test file is preserved and should not be overwritten.

## Next API tests
1. Polling: `POST https://botapi.rubika.ir/v3/{TOKEN}/getUpdates` with JSON body such as `{"limit": 10}`; optional cursor `offset_id`.
2. Response data is expected under `data.updates`, with `data.next_offset_id`.
3. Sending: `POST https://botapi.rubika.ir/v3/{TOKEN}/sendMessage` with `{"chat_id":"...","text":"..." }`.
4. Confirm the exact live response shape and actual incoming message before implementing the full bot.

The request shape above is supported by third-party Python API client source and documentation, not yet independently verified against this bot's live getUpdates call:
- https://github.com/AliRn76/rubika-bot/blob/master/rubika_bot/requests.py
- https://github.com/AliRn76/rubika-bot/blob/master/docs/fa/docs/methods.md

## Security and deployment rules
- Never commit `.env`, tokens, or token-bearing URLs.
- Keep this Rubika project separate from the Telegram bot.
- Test on the main Windows PC first.
- Only after successful polling and sendMessage tests, transfer to the local RokhpadServer and test without VPN.
- Do not claim production readiness until local-server connectivity is verified.

## Current status
- Bot identity / getMe: PASS.
- Receiving updates: NOT YET TESTED.
- Sending message: NOT YET TESTED.
- Full menu, SQLite requests, manager notifications: NOT YET IMPLEMENTED.
- Local server deployment: NOT YET TESTED.
