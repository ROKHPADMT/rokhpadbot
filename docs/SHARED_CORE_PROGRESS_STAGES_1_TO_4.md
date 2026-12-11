# ROKHPAD Shared Bot Core — Progress Summary (Stages 1–4)

**Date:** 2026-12-11  
**Project:** Independent initiative — ROKHPAD Shared Bot Core + Messenger Adapters  
**Status:** Design complete through Stage 4. No production code changed. Live Rubika bot is untouched.

---

## Stage 1 — Behavioural Extraction (Completed & Confirmed)

Source of truth: production `rubika/rubika_bot_menu.py` (claim-first version).

Extracted and documented:
- Complete menus and button sets
- Three full workflows (service request, bot-order, expert contact) + services info + cancel
- Iranian mobile normalisation & validation rules
- Exact manager notification templates (username-only, no internal IDs)
- User state persistence model
- Claim-first idempotency policy + durable offset
- Clear separation of Rubika-specific vs messenger-agnostic parts

Documented in conversation and used as the foundation for all later stages.

---

## Stage 2 — Core / Adapter Boundary (Completed & Confirmed)

- **Core** owns: menus, state machine, validation, request/order recording, notification templates, claim policy, logging policy, internal event contract.
- **Adapter** owns: API auth & transport, polling/webhook, raw-event → IncomingEvent mapping, OutgoingResponse → platform rendering, platform IDs, rate-limits and platform-specific errors.
- Internal contracts defined: `IncomingEvent` and `OutgoingResponse`.
- Exactly-once processing declared a first-class requirement.

---

## Stage 3 — Folder Structure, Modules & Interfaces (Completed & Confirmed)

Proposed layout:

```text
rokhpad-bot-core/
├── core/           # models, menus, validation, persistence, notifications, workflows, engine
├── adapters/
│   ├── base.py     # Abstract BaseAdapter
│   ├── rubika/
│   ├── bale/
│   ├── telegram/
│   └── whatsapp/
├── tests/
│   └── contract/   # shared acceptance tests
└── docs/
```

Key interfaces:
- `BaseAdapter` with `poll_events()`, `send()`, `get_admin_chat_id()`
- `BotEngine.handle(event) → list[OutgoingResponse]`
- Clear ownership of every module

---

## Stage 4 — Shared Test Contract (Completed)

Full contract published at:

https://github.com/ROKHPADMT/rokhpadbot/blob/main/docs/SHARED_CORE_STAGE4_TEST_CONTRACT.md

Covers:
- Core-only tests (idempotency, workflows, validation, state persistence)
- Adapter contract tests (single-action guarantee, restart resilience, notification exactly-once, mapping fidelity)
- Definition of “Ready for Production” for any new Adapter
- Explicit mapping of the original Rubika double-process defect to concrete test IDs

---

## Current Artefacts on GitHub

| Document | Path |
|----------|------|
| Operation log of double-process incident + foundation decision | `rubika/OPERATION_LOG_DOUBLE_PROCESS_AND_CORE_FOUNDATION_2026-12-11.md` |
| Final deployment report (Rubika) | `rubika/FINAL_DEPLOYMENT_REPORT_2026-12-11.md` |
| Stage 4 Test Contract | `docs/SHARED_CORE_STAGE4_TEST_CONTRACT.md` |
| This progress summary | `docs/SHARED_CORE_PROGRESS_STAGES_1_TO_4.md` |
| Production Rubika source (reference) | `rubika/rubika_bot_menu.py` |

---

## Next Stage (Stage 5)

Gradual extraction of the Core from the existing Rubika source **without** disrupting the live production bot.

Rules that remain in force:
1. Live Rubika bot on the server stays operational and unmodified during extraction.
2. No secrets, tokens or operational database content may enter the repository.
3. Behaviour must stay identical to the extracted reference.
4. Exactly-once guarantees must be preserved.

---

**End of progress summary.**
