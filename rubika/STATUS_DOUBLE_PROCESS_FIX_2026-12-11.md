# Rubika Bot — Double-Process Fix Checkpoint
Date: 2026-12-11 (late afternoon CET)
Repository: ROKHPADMT/rokhpadbot
Branch: main
File: rubika/rubika_bot_menu.py

## Problem reported
After deploying version 4 to the server (`D:\\RokhpadServer\\Rubika`), a single button press sometimes caused:
- Duplicate stage transitions
- Duplicate bot replies
- Duplicate manager notifications / request records

Bot was stopped and must remain stopped until the root cause is fixed and verified.
Owner confirmed only one process instance is running (Task Scheduler + manual excluded).

## Root causes identified in the supplied version-4 source
1. **Weak idempotency (primary)**  
   `is_processed` check followed by `process_text` then `mark_processed`.  
   Any redelivery of the same update (API behaviour, restart without offset, or edge timing) could pass the check twice before the mark landed.

2. **Offset only in memory**  
   On any restart the bot started with `offset_id = None` and could re-fetch recent updates.

3. **Literal `\\n` in expert-contact strings**  
   In the `expert_phone` branch the success message and admin notification contained escaped backslash-n sequences, so the manager saw literal `\\n` instead of real newlines. (Other flows were already correct.)

## Fixes applied (mother-pattern clean version)
- **Claim-first idempotency**: `try_claim_update(message_key)` does an atomic `INSERT OR IGNORE` and returns True only for the first claimant. Processing occurs only after a successful claim. Duplicate deliveries are logged and skipped.
- **Persisted offset**: new `bot_meta` table stores `offset_id`. Loaded on start, saved after every successful batch. Restart no longer re-processes the same updates.
- **Correct newlines** in the expert-contact path (admin notification + user confirmation).
- Diagnostic log lines are minimal and contain only truncated keys / exception type (no tokens, phones, or full IDs).
- Existing features retained: Iranian mobile normalisation, username-only admin contact lines, keypad de-duplication (`_ACTIVE_KEYPADS`), state persistence, all three workflows.

## Files changed
- `rubika/rubika_bot_menu.py` — replaced with the fixed mother-pattern implementation.
- This checkpoint document.

## What was NOT touched
- Telegram code / `rokbot.py`
- `.env`
- Runtime database `rokhpad_rubika.db` (schema is additive only; existing tables remain)
- Any server-side Task Scheduler configuration

## Next steps required on the server (owner / next node)
1. Keep the bot stopped.
2. Copy the new `rubika_bot_menu.py` to `D:\\RokhpadServer\\Rubika` (overwrite the previous version-4 file). Preserve `.env` and the existing `.db`.
3. Run `py -m py_compile rubika_bot_menu.py` to confirm syntax.
4. Start once manually: `py rubika_bot_menu.py`
5. Test each of the three flows once (service request, bot-order, expert contact). Confirm:
   - Single reply / single stage advance per button press
   - Single manager notification
   - Correct newlines in the expert notification
6. If clean, leave running or re-enable the scheduled task.
7. Do not apply further code changes without a new review cycle.

## Status
Code fix is ready in the repository. Awaiting owner verification on the live server before declaring the critical double-process defect closed.
