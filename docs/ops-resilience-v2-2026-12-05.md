# RokhpadBot Resilience v2 — 2026-12-05

## Goal
Reduce long downtime gaps caused by GitHub Actions schedule delays and missed runs.
Keep the bot as a continuously available reference implementation (including future Iranian messenger ports).

## Changes applied

1. **bot.yml**
   - Schedule changed from every 3 hours → **every 60 minutes** (`0 * * * *`)
   - Same ~5h50m session length and concurrency protection

2. **watchdog.yml**
   - Frequency increased from every 5 min → **every 3 minutes**
   - Stale detection tightened (cancel sessions older than ~6h15m)
   - Faster re-dispatch when no healthy session exists

3. **keepalive.yml** (new)
   - Runs hourly (offset)
   - Updates `docs/keepalive.txt` to keep the repository active
   - Secondary check: if no bot session is running, dispatches one

## Expected behaviour
- Overlapping protection still enforced (only one poller)
- Gaps between sessions should shrink dramatically
- Multiple independent recovery paths (schedule + watchdog + keepalive)

## Still not a paid VPS SLA
GitHub can still delay or drop schedules under load. This design maximises recovery chances within free Actions limits.

## Authority
Founder request 2026-12-05. Implemented as resilience upgrade v2.
