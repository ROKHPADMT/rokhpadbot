# ROKHPAD Shared Bot Core — Stage 4: Shared Test Contract

**Date:** 2026-12-11  
**Project:** ROKHPAD Shared Bot Core + Messenger Adapters  
**Status:** Design complete (no implementation yet)

This document defines the mandatory test contract that every Adapter and the Core itself must satisfy. The goal is to guarantee identical business behaviour across messengers and to prevent the class of defects that appeared in the Rubika production bot (duplicate processing, repeated stage transitions, multiple manager notifications).

---

## 1. Purpose of the Shared Test Contract

- One logical user action must produce at most one business side-effect.
- Restart, redelivery, or concurrent delivery must not create duplicate requests or notifications.
- Validation rules, state transitions and notification content must be identical regardless of the messenger.
- Each new Adapter can be verified against the same acceptance criteria before it is allowed to go live.

---

## 2. Core-only Tests (no network, no Adapter)

These tests run purely against `BotEngine` + in-memory or temporary SQLite persistence.

### 2.1 Idempotency / Exactly-once

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| C-IDEM-01 | Same `event_id` delivered twice in succession | First call produces the normal response(s); second call produces empty list and no DB write |
| C-IDEM-02 | Same `event_id` delivered after process restart | Claim table survives restart → second delivery is ignored |
| C-IDEM-03 | Two different `event_id`s for the same chat | Both are processed normally (independent claims) |
| C-IDEM-04 | Missing / empty `event_id` | Defined policy (currently: process but do not record claim) is followed consistently |

### 2.2 Workflow Correctness

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| C-WF-01 | Full service-request happy path | Correct sequence of steps, final record in `requests`, one manager notification text generated |
| C-WF-02 | Full bot-order happy path | Correct sequence, final record in `bot_orders`, one manager notification text |
| C-WF-03 | Expert-contact happy path | Phone accepted, one manager notification text, state cleared |
| C-WF-04 | Cancel at every step | State cleared, user returned to main menu, no request/order record created |
| C-WF-05 | Invalid service selection | Stays on same step, error message returned |
| C-WF-06 | Invalid / non-Iranian phone | Stays on same step, validation error message |
| C-WF-07 | `/start` and `/menu` | State cleared, greeting or main menu shown |

### 2.3 Validation

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| C-VAL-01 | `09123456789` | Accepted and normalised |
| C-VAL-02 | `+989123456789`, `00989123456789`, `989123456789` | All normalised to `09123456789` |
| C-VAL-03 | Persian/Arabic digits | Converted and accepted when length/pattern correct |
| C-VAL-04 | Too short / too long / land-line / letters | Rejected |

### 2.4 State Persistence

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| C-ST-01 | Mid-flow state survives simulated restart | User can continue from the same step |
| C-ST-02 | Successful finish clears state | Subsequent message starts from main menu |
| C-ST-03 | Cancel clears state | Same as above |

---

## 3. Adapter Contract Tests (must pass for every platform)

These tests are written once and executed against each Adapter (Rubika, Bale, Telegram, …) using either real test credentials or a recorded fixture.

### 3.1 Single-Action Guarantee

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| A-SA-01 | Simulate one button press (one IncomingEvent) | Exactly one set of OutgoingResponse(s) that advance the workflow once |
| A-SA-02 | Simulate platform redelivery of the identical event | Second delivery produces no additional side-effect (no second DB row, no second admin message) |
| A-SA-03 | Rapid double-click simulation (two events with different ids but same logical action) | Behaviour is deterministic and documented (normally two separate processings unless the Adapter collapses them) |

### 3.2 Restart / Recovery

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| A-RR-01 | Kill process mid-flow, restart, continue | User state is restored; no duplicate claim of already-processed events |
| A-RR-02 | Kill process after claim but before send | On restart the event is already claimed → no re-execution of business logic |

### 3.3 Notification Exactly-once

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| A-NT-01 | Complete service request | Manager receives exactly one notification |
| A-NT-02 | Complete bot-order | Manager receives exactly one notification |
| A-NT-03 | Expert contact | Manager receives exactly one notification |
| A-NT-04 | Force redelivery after successful finish | No second notification |

### 3.4 Platform Mapping Fidelity

| Test ID | Description | Expected Result |
|---------|-------------|-----------------|
| A-MAP-01 | Main menu keyboard rendered | User sees the four expected buttons (platform-specific rendering is allowed) |
| A-MAP-02 | Text of a menu button arrives as correct `text` in IncomingEvent | Core receives the exact button label it expects |
| A-MAP-03 | Username extraction | `username` field is populated when the platform provides it; otherwise `None` |

---

## 4. Test Implementation Guidelines

- Core tests use a temporary SQLite file or an in-memory fake of `persistence.py`.
- Adapter tests may use:
  - recorded HTTP fixtures (recommended for CI),
  - a dedicated test bot token (never the production token),
  - or a fully mocked transport layer.
- Every test that creates a request/order must clean up or use a disposable database.
- No test may print or assert on real phone numbers, tokens or private chat IDs.
- The claim table and state table must be inspectable after each test for assertions.

---

## 5. Definition of “Ready for Production” for a new Adapter

An Adapter may be considered ready for production only when:

1. All Core tests (section 2) still pass.
2. All Adapter contract tests (section 3) pass against that Adapter.
3. A manual end-to-end test of the three flows has been performed on the real platform and recorded.
4. The Adapter does not contain any business logic that belongs in Core.
5. Secrets remain outside the repository.

---

## 6. Mapping to the Original Rubika Defect

The original double-processing bug is directly covered by:

- C-IDEM-01, C-IDEM-02
- A-SA-02
- A-NT-01 … A-NT-04
- A-RR-02

Any future Adapter that fails these tests will be rejected before it can affect production.

---

**End of Stage 4 design.**

Next stage (Stage 5) will be the gradual extraction of the Core from the existing Rubika source **without** disrupting the live production bot.
