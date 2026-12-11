# ROKHPAD Rubika Bot — Final Deployment & Verification Report

- Date: 2026-12-11
- Repository: `ROKHPADMT/rokhpadbot`
- Branch: `main`
- Production entrypoint: `rubika/rubika_bot_menu.py`
- Server deployment directory: `D:\\RokhpadServer\\Rubika`
- Runtime: Windows Server desktop (Windows 10 Pro environment), Python 3.11
- Scheduled task: `ROKHPAD-RubikaBot`

## 1. Completion decision

The Rubika bot build and server deployment work covered by this task is considered complete. The production bot is deployed on the server and configured to run through Windows Task Scheduler. The owner performed a live test from a second phone after starting the scheduled task.

This report records the final state and the evidence actually confirmed by the owner. It does not claim that every possible workflow or every failure mode has been exhaustively tested.

## 2. Source and reliability changes deployed

The deployed source is `rubika/rubika_bot_menu.py`. The source currently in this repository includes:

- Atomic claim-first update deduplication using `INSERT OR IGNORE` in `processed_messages`.
- Persisted polling offset in `bot_meta` to resume polling after restart.
- Persistent user workflow state in SQLite (`user_states`).
- Persian/Arabic digit normalization and validation for Iranian mobile numbers.
- Rubika username extraction and a username-only user-contact line in manager notifications.
- Keyboard payload caching in-process to avoid repeatedly sending an unchanged keypad from this client code.
- Three user-facing flows: service request, bot-building consultation/order, and expert callback.
- Explicit service-request confirmation before creating the request record and notifying the manager.

The earlier duplicate-processing incident was addressed in the source by claiming an update key before workflow processing and persisting the polling offset.

## 3. Server deployment and commands

Production directory:

```text
D:\\RokhpadServer\\Rubika
```

Python executable used:

```text
C:\\Program Files\\Python311\\python.exe
```

Syntax check executed successfully with no error output:

```powershell
Set-Location "D:\\RokhpadServer\\Rubika"
& "C:\\Program Files\\Python311\\python.exe" -m py_compile .\\rubika_bot_menu.py
```

Manual launch command:

```powershell
& "C:\\Program Files\\Python311\\python.exe" .\\rubika_bot_menu.py
```

The process logged:

```text
ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.
```

During startup, the log contained multiple `Duplicate update skipped` entries. These are consistent with the duplicate-update guard skipping already-claimed update keys; they were not, by themselves, evidence of duplicate user-facing actions.

## 4. Windows Task Scheduler automation

The production task is named:

```text
ROKHPAD-RubikaBot
```

The owner started the task after stopping the manually launched process. PowerShell returned no text for `Start-ScheduledTask`, which is normal for that command.

The owner then ran:

```powershell
Get-ScheduledTask -TaskName "ROKHPAD-RubikaBot" | Select-Object TaskName, State
```

PowerShell returned:

```text
TaskName            State
--------            -----
ROKHPAD-RubikaBot   Running
```

Task Scheduler initially displayed a stale `Ready` state; pressing F5 refreshed the view and it changed to `Running`.

The Task Scheduler screenshot showed:
- Task name beginning `ROKHPAD-Ru...`
- Trigger: `At system startup`
- Run-as account: `Rokhpadserver`
- `Run whether user is logged on or not` selected
- `Run with highest privileges` selected

The configured task is therefore the intended unattended startup mechanism. The owner confirmed the task state as `Running` before the final live test.

## 5. Final live verification confirmed by owner

The owner tested the scheduled-task deployment from a second phone. The following results were explicitly reported:

- The service-request workflow responded correctly.
- The full service-request sequence completed.
- The manager notification arrived on the owner's phone.
- The notification contained the requested core request details and the requesting user's Rubika username.
- Unwanted extra lines were absent; the notification format matched the owner's requested format.
- No functional issue was observed in this service-request test.

This confirms the deployed scheduled-task instance can receive and process a real service request and deliver the expected manager notification.

### Scope limitation

The final second-phone test explicitly confirmed the complete service-request flow. This report does not mark the bot-building order flow and expert-callback flow as independently re-tested during this final scheduled-task verification unless a separate test record is added.

## 6. Keyboard flashing observation

The owner observed that the Rubika reply keyboard still flashes periodically, including when testing from a second phone. The owner reports that this does not prevent use and is not operationally blocking.

The cause has not been conclusively established. It may be related to Rubika client/platform behavior, but this report deliberately records it as an unresolved observation rather than a proven platform defect or a proven application-code defect.

## 7. Files, secrets, and components that must remain protected

- Keep the server's existing `.env` file intact. Never commit tokens or credentials.
- Keep the server's existing `rokhpad_rubika.db` intact. It contains runtime state and records.
- Do not overwrite or delete the production database as part of routine source updates.
- Telegram source and Telegram bot configuration were outside the scope of this Rubika deployment and must remain untouched.
- The server copy is a deployment copy; do not move or delete the main development source.
- Do not start a second manual bot process while the scheduled task is already running.

## 8. Final status

**Rubika bot deployment: COMPLETE.**

**Scheduled automation: RUNNING at the time of final verification.**

**Service-request flow and manager notification: LIVE-TESTED SUCCESSFULLY through the scheduled deployment.**

**Keyboard flashing: OBSERVED, NON-BLOCKING, CAUSE NOT PROVEN.**

No further changes to the Rubika production code are requested as part of this completed deployment task.

---

# Separate follow-on initiative: Cross-messenger bot architecture

This is a new project and must be tracked in a separate conversation/work item. It is not a continuation of Rubika bot installation or production debugging.

The architectural direction is to avoid copying the Rubika-specific program wholesale for every messenger. Instead, design:

1. **A shared ROKHPAD Bot Core** containing messenger-independent business logic:
   - menu/workflow definitions and state transitions
   - service request and bot-order logic
   - phone normalization and validation
   - user/request data handling
   - manager-notification formatting
   - persistence contracts and duplicate-update/idempotency policy
   - logging and error-handling policy

2. **Messenger-specific adapters/connectors** responsible for:
   - API authentication and transport
   - polling/webhook mechanics
   - mapping incoming events into a common internal event format
   - translating common replies, keyboards, and buttons into each platform's capabilities
   - mapping platform user/chat identifiers and usernames
   - handling platform-specific rate limits, retries, message limits, and unsupported features

3. **Platform capability definitions** so the shared core does not assume every messenger supports the same keyboard, callback, edit-message, or delivery behavior.

4. **A shared test contract** that can be run against every adapter:
   - one inbound event causes at most one business action
   - one workflow transition per accepted user action
   - no duplicate request records or manager notifications for duplicate deliveries
   - consistent validation and notification content
   - restart/recovery behavior is explicit and tested
   - adapter-specific UI limitations are documented rather than hidden

5. **A staged migration plan**:
   - inspect and preserve the working Rubika implementation as the reference behavior
   - extract requirements and behavior before refactoring
   - design core interfaces and adapter boundaries
   - build automated tests around current verified behavior
   - implement one adapter at a time
   - do not disrupt the deployed Rubika bot during architecture work

The next conversation should begin with this separate architecture initiative. It should request and inspect the exact deployed `rubika_bot_menu.py` source before proposing extraction or refactoring. The current report and the existing working production deployment are the baseline; no unverified assumptions should be silently converted into requirements.
