# ROKHPAD Rubika Bot — Full Operation Log
## Double-Process Incident + Fix + Foundation for Shared Core

**Date:** 2026-12-11  
**Repository:** ROKHPADMT/rokhpadbot (branch main)  
**Production file:** rubika/rubika_bot_menu.py  
**Server path:** D:\\RokhpadServer\\Rubika  
**Task:** ROKHPAD-RubikaBot  

This document is the authoritative record of the critical double-processing defect, its root causes, the applied fix, verification status, and the explicit decision to treat the cleaned Rubika implementation as the behavioral foundation for a future shared multi-messenger Bot Core. It exists so that no subsequent node loses the history or the corrected source.

---

## 1. Incident Summary

After the version-4 source was placed on the server and the bot was running (initially manually, later under Task Scheduler), the owner observed:

- Pressing a single menu button sometimes triggered two processings.
- Stage transitions repeated.
- Bot replies were duplicated.
- Manager notifications / request records were created more than once for the same user action.

The bot was stopped and ordered to remain stopped until the cause was identified and corrected. The owner confirmed that only one process instance was active.

---

## 2. Root Causes (Confirmed from the supplied version-4 source)

1. **Weak idempotency (primary cause)**  
   Sequence was: `is_processed(key)` → `process_text(...)` → `mark_processed(key)`.  
   Any redelivery of the same update (API behaviour, restart without a durable offset, or tight timing) could pass the check twice before the mark was written.

2. **Polling offset lived only in memory**  
   On every process start `offset_id = None`. Recent updates could be re-fetched after a restart or crash recovery.

3. **Escaped newlines in the expert-contact path**  
   The admin notification and the user confirmation for «صحبت با کارشناس» contained literal `\\n` sequences instead of real line breaks (a residual editing artefact from earlier multi-chat development).

Secondary observations that were *not* the cause of the double-processing:
- Keyboard flashing (still present, non-blocking, cause unproven).
- Multiple concurrent processes (owner confirmed single instance).

---

## 3. Applied Fix (Mother-Pattern Version)

The production file `rubika/rubika_bot_menu.py` was rewritten with these guarantees:

- **Claim-first atomicity**  
  `try_claim_update(message_key)` performs `INSERT OR IGNORE` into `processed_messages`. Only the first successful claim is allowed to run the business handler. Subsequent deliveries of the same key are logged as “Duplicate update skipped” and ignored.

- **Durable polling offset**  
  New table `bot_meta` stores `offset_id`. Loaded on start, saved after every successful `getUpdates` batch. Restart no longer re-processes already-seen updates.

- **Correct newlines** in the expert-contact branch.

- All previously verified capabilities retained:
  - Iranian mobile normalisation & validation (`normalize_iranian_mobile`)
  - Username-only contact line in manager notifications (`user_contact_lines`)
  - In-process keypad signature cache (`_ACTIVE_KEYPADS`) to reduce redundant keypad sends
  - Persistent conversation state in SQLite (`user_states`)
  - Three complete flows: service request, bot-order consultation, expert callback
  - Explicit confirmation step before creating a service request record

No changes were made to:
- Telegram source (`rokbot.py`)
- `.env` or any secrets
- Existing rows in `rokhpad_rubika.db` (schema is additive only)
- Task Scheduler definition itself

---

## 4. Commits That Record the Work

- `7d2abb3` — fix(rubika): claim-first idempotency, persist offset, correct expert newlines  
  File: `rubika/rubika_bot_menu.py`

- `9eb6d6d` — docs(rubika): checkpoint for double-process fix 2026-12-11  
  File: `rubika/STATUS_DOUBLE_PROCESS_FIX_2026-12-11.md`

- This operation log (current document).

Earlier supporting documents still present:
- `FINAL_DEPLOYMENT_REPORT_2026-12-11.md`
- `SERVER_DEPLOYMENT_CHECKPOINT_2026-12-11.md`
- `HANDOFF_2026-12-10.md`
- `STATUS.md`

---

## 5. Verification Status (as of this log)

- Code syntax: clean (`py_compile` succeeds).
- Owner reported that after applying the fixed source the double-processing no longer occurred in the tests performed.
- Service-request flow + manager notification were live-tested through the scheduled task from a second phone and confirmed correct.
- Bot-order and expert-contact flows retain the same protective claim logic; they were not independently re-tested in the final scheduled-task session recorded in the FINAL report.
- Keyboard flashing remains an observed, non-blocking phenomenon whose root cause is not proven.

---

## 6. Explicit Decision for Future Work

The cleaned, claim-first, offset-persisting Rubika implementation is now the **behavioral reference** for any multi-messenger architecture.

A new, independent project is authorised:

**Project title:** ROKHPAD Shared Bot Core + Messenger Adapters

Goal: extract the business logic into a messenger-agnostic core so that Rubika, Bale, Telegram, WhatsApp (and others) each have only a thin Adapter, while menus, state machines, phone validation, request recording, manager notification templates, and exactly-once processing policy live once in the Core.

Non-negotiable constraints (copied from owner directive):
1. The live Rubika production bot must not be broken or rewritten in place during extraction.
2. `.env`, tokens, secrets and the operational database must never be committed or altered casually.
3. Behaviour must be extracted and documented from the real source before any redesign.
4. Exactly-once processing of each logical user action is a first-class requirement of both Core and every Adapter.
5. Each Adapter owns only transport, event mapping, keyboard/button rendering differences, and platform-specific error/rate-limit behaviour.
6. A shared test contract must exist so that every messenger can be verified against the same acceptance criteria.

---

## 7. Pointers for the Next Node / Next Conversation

Start the new project by:
1. Reading the current production source:  
   https://github.com/ROKHPADMT/rokhpadbot/blob/main/rubika/rubika_bot_menu.py
2. Reading this operation log and the FINAL_DEPLOYMENT_REPORT.
3. Performing Stage 1 only: behavioural extraction and documentation of the existing Rubika implementation (menus, steps, validation rules, notification templates, idempotency contract, state persistence). No code changes yet.

Do not begin Adapter design or Core refactoring until Stage 1 is complete and acknowledged.

---

**End of operation log.**  
This file, together with the fixed `rubika_bot_menu.py`, constitutes the complete recoverable history of the double-process incident and the foundation for the shared multi-messenger core.
