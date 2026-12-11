# Rokhpad Rubika Bot — Server Deployment Checkpoint
Date: 2026-12-11
Repository: https://github.com/ROKHPADMT/rokhpadbot
Branch: main

## Executive status
- The Rubika bot has been copied to RokhpadServer and has been launched successfully from the server.
- The owner tested the live bot in Rubika and confirmed that it works correctly.
- The remaining deployment task is Windows startup automation / unattended recovery after reboot or power restoration.
- The bot is NOT yet configured as an automatic Windows service or scheduled startup task. Do not describe it as auto-starting.

## Repository and source of truth
- Repository: `ROKHPADMT/rokhpadbot`, branch `main`.
- Current production entry point: `rubika_bot_menu.py`.
- The Telegram implementation remains untouched and is not part of this deployment change.
- Rubika bot username: `RokhpadRubikabot`; display name: `ROKHPAD`.
- Public profile: https://rubika.ir/RokhpadRubikabot

## Server and network
- Server runs Windows 10 Pro 64-bit, version 22H2 (previously recorded).
- Server host/user context shown in PowerShell: `Rokhpadserver`.
- Remote Desktop connection from the main PC works.
- On connection, Windows displayed a Remote Desktop certificate warning because the server certificate is not issued by a trusted certification authority. The owner selected "Don't ask me again for connections to this computer" and clicked Yes. This suppresses the prompt for that saved connection; it is not evidence of a server failure.
- Network arrangement: Neterbit router/modem connected to the server by USB; this arrangement supplies internet to the main PC and phone as previously described. Do not redesign this arrangement without the owner's request.
- A power outage shut down the server and closed its applications. The main PC had been hibernated and retained its session. Server-side bot process therefore stopped; the owner later reconnected by Remote Desktop.
- The owner may disconnect the modem to conserve limited data. The bot requires internet access to communicate with Rubika.

## Server directory architecture
Root: `D:\\RokhpadServer`

Approved isolated folders:
- `D:\\RokhpadServer\\Rubika`
- `D:\\RokhpadServer\\Bale`
- `D:\\RokhpadServer\\Telegram`
- `D:\\RokhpadServer\\OtherMessengers`
- `D:\\RokhpadServer\\Shared`
- `D:\\RokhpadServer\\Backups`
- `D:\\RokhpadServer\\Logs`

At the time of this checkpoint, the root and Rubika folders have been created. Do not assume the other subfolders have been created.

## Rubika files copied to server
Source on main PC: `C:\\Rokhpad_Lab\\RokhpadRubikabot`
Destination on server: `D:\\RokhpadServer\\Rubika`

The owner confirmed copying (not moving or deleting) the source contents. A screenshot of the server destination showed these seven entries:
- `.env` (private configuration; never commit or expose)
- `rokhpad_rubika.db` (SQLite operational database; preserve and back up; never commit)
- `rubika_bot.py` (Python baseline)
- `rubika_bot_menu.py` (production menu bot entry point)
- `test_rubika_api.py`
- `test_rubika_send.py`
- `test_rubika_updates.py`

The main-PC source was left intact. The screenshot showed all seven entries in the server destination. Do not overwrite or delete the database or .env.

## Python runtime and dependencies on server
- Python launcher command `py` works; Python 3.11 is installed.
- First server launch failed with `ModuleNotFoundError: No module named 'requests'`.
- The owner ran: `py -m pip install requests python-dotenv`.
- Installation completed successfully: `requests 2.34.2`, plus `charset_normalizer 3.5.3` and `urllib3 2.8.0`.
- `python-dotenv 1.0.1` was already installed in `C:\\Program Files\\Python311\\Lib\\site-packages`.
- Pip warned that the user Scripts directory is not on PATH; this does not block the bot because it imports the Python packages directly.
- Dependencies were installed for the Windows user account `Rokhpadserver`; use that same account/runtime when launching the bot.

## Successful server launch
Working directory:
```powershell
Set-Location "D:\\RokhpadServer\\Rubika"
```

Launch command:
```powershell
py rubika_bot_menu.py
```

Observed successful startup log:
```
16:18:25 | INFO | ROKHPAD Rubika menu bot is running. Stop with Ctrl+C.
```

The owner then tested the bot in Rubika and explicitly confirmed that it was working well. This is a successful live server deployment test, not merely a local test.

## Stop / restart behavior observed
- While running interactively, the bot occupies its PowerShell process.
- `Ctrl+C` stops the bot; the PowerShell window returns to its prompt.
- Closing the PowerShell window or losing power also stops the bot.
- After the power outage, applications/processes were closed. The project files and installed Python packages are not reported as lost; no reinstall or recopy should be performed unless a concrete error proves it necessary.
- To manually restart before automation, connect by Remote Desktop and run the working-directory and launch commands above.

## Remaining task: unattended startup automation
Goal: make the bot start automatically when Windows starts / after power is restored, without requiring an interactive PowerShell window or manual command.

Known historical note: NSSM was previously recorded at `C:\\NSSM\\nssm.exe` on this server, but its current presence has NOT been verified in this deployment session. Verify before relying on it. If available, NSSM can host the bot as a Windows service; otherwise choose a suitable built-in Windows Task Scheduler approach. Keep the implementation simple and robust for this older server (Pentium E5200, 4 GB RAM).

Before automation:
1. Confirm the current server is booted and connected to the network.
2. Ensure no duplicate Rubika bot process is already running before launching a service/task.
3. Preserve the existing `.env` and SQLite DB.
4. Configure the service/task to run as the same Windows account that can read the bot folder and private `.env`.
5. Set working directory to `D:\\RokhpadServer\\Rubika` and executable to the Python 3.11 launcher/interpreter actually used successfully.
6. Configure restart-on-failure / startup trigger as appropriate.
7. Test a controlled stop/start, then test reboot or sign-in behavior if practical.
8. Verify live Rubika response and manager notification after automation.
9. Record final service/task name, startup mode, executable, arguments, working directory, and recovery settings here. Never record the token or private chat ID.

## Security and preservation rules
- Never commit `.env`, bot tokens, private manager chat IDs, customer phone numbers, or `rokhpad_rubika.db`.
- Do not copy secrets into logs, screenshots, GitHub issues, or handoff documents.
- Do not alter Telegram bot source as part of this Rubika deployment.
- Keep the original main-PC source intact as a fallback.
- Do not claim automatic startup until it has been configured and tested.

## Version 1 deferred issue
Manager notifications currently deliver the request and customer phone number, but the customer's display name / clickable Rubika identity is not included. The owner previously approved deferring this to Version 2, coordinated with the Telegram behavior review. It is not a blocker for current service intake.


## Repository inventory note
The live server-folder screenshot includes `test_rubika_api.py`, but the current GitHub `rubika/` directory listing contains the production scripts, the other two test scripts, STATUS, HANDOFF, and this checkpoint; it does not list `test_rubika_api.py`. The test file exists on the server copy per the owner's screenshot, but its absence from the repository has not been corrected in this checkpoint. This is non-blocking for production runtime; preserve the server copy and optionally archive the test script in a later documentation/source sync.
