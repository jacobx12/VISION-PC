# VISION PC 1.4.0

PC (Windows) version of the **VISION — Autonomous Intelligence System**
assistant, at parity with mobile VISION 8.13.0: same dark HUD with the
animated blue particle core, same providers (Gemini, OpenRouter, NVIDIA,
Groq, Cloudflare, OpenAI, Claude, Custom), Auto mode with FREE FIRST and
fallback, long-term memory, voice via the browser, Studio drafts, tools.

**New in 1.1.0 — Pilot PC:** a Skydive-style computer-control mode. Give
VISION a task and it operates the PC step by step: screenshot → a vision
model (your own provider/key, vision-capable model) returns one JSON
action → the action runs on Windows via ctypes/Win32 (click, double-click,
type, keys, scroll, wait). Big STOP button, Escape key and a top-left
corner failsafe; sensitive actions (send/delete/pay…) wait for your
confirmation; moving your mouse pauses it; a dry-run test mode only plans
and logs. Real control is Windows-only — see `SKYDIVE-CHECKLIST.md` in the
project folder for an honest feature-by-feature comparison with Skydive.

**New in 1.4.0 — Agent + Connections:** an autonomous Agent that
thinks and works step by step: it searches and reads the web itself
(built-in Web panel, no key needed for search), looks into this PC
(files, folders, processes, system), saves notes, and uses **app
connections you create in the app** — GitHub, Telegram, Discord,
Notion, Todoist, Home Assistant, Spotify (search) — each with your own
token entered in the app and a real Test. Opening apps and sending
messages always waits for your confirmation; file reading is limited
to your user folders and text files. Without an AI key the Agent
falls back to a direct web search with sources.

**New in 1.3.0:** Pilot can take a **new instruction mid-task**
("Change task" field), Pilot **speed modes** (Deliberate / Balanced /
Fast), and a chat-router **provider health breaker** — after 3 transient
failures in a row a provider is skipped for a cooling-off period instead
of stalling every Auto request.

**New in 1.2.0 — own program + background (Ultron PC style):** pure
Python, no .exe. VISION opens in its **own program window** (Edge/Chrome
app mode, own taskbar icon) and can run **in the background** with no
console window (`Start VISION Pozadie.cmd`, via `pythonw`); reopen the
window any time with `Otvor VISION.cmd` (a second start never spawns a
second server) and stop the background cleanly with `Stop VISION.cmd`.

- Pure **Python 3 standard library** — nothing to pip-install.
- Runs locally on **127.0.0.1:8770**, UI in your browser.
- **Your API keys are entered by you in the app** and stored only in
  `data/config.json` on your PC. No keys are in this package.
- Interface: **English (base)** + Slovak option.
- No personal name anywhere — the greeting is neutral until you set
  your own name in Settings.

**Start:** double-click `Start VISION.cmd` (Windows). Linux:
`./start-linux.sh`, macOS: `start-mac.command`.
Full guide (Slovak): `NAVOD-PC-SK.md`.
