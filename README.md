# InstagramUnsend

**Human-supervised Python automation for bulk-unsending your own Instagram DM messages.**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-1.61.0-2EAD33?logo=playwright&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

InstagramUnsend drives a real Chromium browser via [Playwright](https://playwright.dev/python/)
to unsend **your own** outgoing messages from a single Instagram Direct Message
conversation. Instead of handling your Instagram credentials, the script reuses an
existing logged-in browser session stored in a local persistent Chromium profile — so
it never asks for or saves your password itself. That profile does contain your
authenticated Instagram session and must be kept private. You stay in control: you
open the conversation yourself, and the script only ever acts on messages that
Instagram itself confirms are yours (i.e. messages that expose an **Unsend** option).

> ⚠️ **Personal / educational tool.** Use it only on your own account and only on
> conversations you own. Automating Instagram may be contrary to Instagram's Terms
> of Use — use at your own risk. See [Safety and privacy](#safety-and-privacy).

![InstagramUnsend workflow](docs/instagram-unsend-workflow.png)

<!--
Demo (optional): add a screenshot or terminal GIF here once available, e.g.
![Demo](docs/demo.gif)
-->

---

## What it does

- Opens Instagram Direct in a Chromium window using your saved session.
- Waits for **you** to manually open the correct conversation.
- Scans the visible message list from the bottom up, identifies your own outgoing
  messages, and unsends them one at a time.
- Scrolls upward automatically to work through older messages, until it either
  reaches a configurable maximum or can no longer find any of your messages.

## Features

- **No credential handling in code.** The script never asks for or stores your
  Instagram password. Authentication comes from a local persistent Chromium profile
  that holds your existing logged-in session — keep that profile private (see
  [Safety and privacy](#safety-and-privacy)).
- **Human-in-the-loop safety.** You choose the conversation and confirm twice
  before anything is unsent.
- **Ownership verification.** Before unsending, the script confirms Instagram is
  showing an **Unsend** action for that message, so incoming messages are never
  affected.
- **Adaptive scrolling.** Cycles mouse position and applies periodic stronger
  scrolls to handle Instagram's virtualized, dynamically-rendered message list.
- **Bounded execution.** Hard limits on total messages and on consecutive empty
  scans prevent runaway or infinite loops.
- **Emergency stop.** Press `Ctrl+C` at any time to halt cleanly.

## How it works

The automation runs a single loop driven entirely by what is currently on screen:

1. **Launch.** A persistent Chromium context is started from the local
   `instagram_session/` profile and navigates to the Direct inbox.
2. **Manual selection.** You open the target conversation and press ENTER twice to
   confirm — the script never picks a conversation for you.
3. **Scan (bottom → top).** The script inspects the visible message elements and
   filters them by geometry: it ignores the header, the message-input area, and
   elements that are too small or too large to be a message bubble.
4. **Identify outgoing messages.** Candidates on the right-hand side of the
   conversation are treated as *yours* (Instagram right-aligns your own messages).
5. **Reveal the menu.** The script moves the mouse onto the message to trigger
   Instagram's hover-only "more options" control and opens the message menu.
6. **Confirm ownership.** It only proceeds if an **Unsend** action is present. If it
   is not (e.g. an incoming message), the menu is dismissed and the message skipped —
   this is the safeguard that prevents touching the other person's messages.
7. **Unsend.** It clicks **Unsend** and confirms the dialog, then re-scans, because
   the DOM changes after each removal.
8. **Adaptive scroll.** When no outgoing message is visible, the script scrolls
   upward (with a periodic stronger "boost" scroll) to load older messages, stopping
   after a configurable number of consecutive empty scans.

## Tech stack

- **Language:** Python 3.9+
- **Browser automation:** [Playwright for Python](https://playwright.dev/python/)
  (synchronous API)
- **Browser:** Chromium, bundled and managed by Playwright
- **Session handling:** Playwright `launch_persistent_context` with a local
  user-data directory, so an existing logged-in session is reused

## Requirements

- Python 3.9 or newer
- [Playwright for Python](https://playwright.dev/python/) (see
  [`requirements.txt`](requirements.txt))
- The Playwright-managed Chromium browser
- A desktop OS with a visible display (the browser runs **non-headless** by design)

## Installation

```bash
# 1. (Recommended) create and activate a virtual environment
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 2. Install Python dependencies
pip install -r requirements.txt
```

### Installing the Chromium browser

Playwright needs its own copy of Chromium. Install it once with:

```bash
playwright install chromium
```

## Usage

```bash
python unsend.py
```

On first run a Chromium window opens. If you are not already logged in, **log in to
Instagram manually in that window** — your session is then saved into the local
`instagram_session/` profile directory and reused on subsequent runs.

Then:

1. Wait for Instagram Direct to load.
2. **Open the specific conversation** you want to clean up.
3. Return to the terminal and press **ENTER** when prompted.
4. Review the reported limits and press **ENTER** again to start.
5. The script unsends your outgoing messages, printing progress as it goes.
6. Press `Ctrl+C` at any point to stop immediately.

## Configuration

All tunable settings live at the top of `unsend.py`:

| Variable | Default | Purpose |
|----------|---------|---------|
| `MAX_UNSEND` | `300` | Maximum number of messages to unsend in one run. |
| `DELAY_BETWEEN_UNSEND` | `1.0` | Seconds to wait after each successful unsend. |
| `HOVER_WAIT` | `0.35` | Seconds to wait after hovering a message (to reveal its menu). |
| `MENU_WAIT` | `0.20` | Seconds to wait after opening the message menu. |
| `SCROLL_UP` | `320` | Pixels scrolled up during a normal search scroll. |
| `SCROLL_WAIT` | `0.65` | Seconds to wait after a normal scroll. |
| `MAX_EMPTY_SCANS` | `80` | Consecutive empty scans before the script stops. |
| `BOOST_EVERY` | `5` | Perform a stronger "boost" scroll every N empty scans. |
| `BOOST_SCROLL` | `850` | Pixels per wheel event during a boost scroll. |

Increasing the delays makes the automation gentler and more reliable at the cost of
speed. Lowering them speeds things up but increases the chance of missed messages.

## Safety and privacy

### Safe operation

- **Only run this on your own account and your own conversations.** Unsending is
  effectively irreversible.
- **Automating Instagram may violate its Terms of Use.** This project is provided
  for personal and educational purposes; you are responsible for how you use it.
- The script deliberately runs a **visible** browser and requires **manual
  confirmation** so you can see exactly what it is doing.
- Test with a small `MAX_UNSEND` value first to confirm it behaves as you expect.
- Moving too fast can trigger Instagram rate limiting; keep the default delays
  unless you have a reason to change them.

### Keep your session private

The `instagram_session/` directory is a full Chromium user-data profile. It contains
your **logged-in Instagram session, cookies, and login data**. Anyone who obtains it
can access your account.

- **Never commit `instagram_session/` to Git.** It is excluded in
  [`.gitignore`](.gitignore) — do not override that.
- **Never share, upload, back up publicly, or paste the contents** of this
  directory anywhere.
- If you ever suspect it has been exposed, log out of Instagram (which invalidates
  the session) and delete the directory.

## Limitations

- **Instagram's UI/DOM changes over time.** This tool relies on the current
  structure and behavior of Instagram's web interface (hover menus, button labels,
  message layout). Instagram can change these at any time, which may break the
  automation until the selectors are updated.
- **English-language UI only.** Message actions are located by their English
  accessibility labels (e.g. *"See more options for message"*, *"Unsend"*). If your
  Instagram interface is set to another language, these locators will not match and
  the script will not find messages to unsend. Switch the Instagram web UI to
  English before running.
- **Outgoing messages are identified partly by on-screen position**, so unusual
  window sizes, zoom levels, or very narrow browser windows can reduce reliability.
  A run at a normal, reasonably wide window size works best.
- **One conversation at a time.** The script operates on whatever conversation you
  have open; it does not iterate across multiple chats.
- **Virtualized message list.** Instagram only renders messages near the viewport,
  so the script works by scrolling; extremely long histories take time.

## Project structure

```
InstagramUnsend/
├── unsend.py            # The automation script (entry point)
├── requirements.txt     # Python dependencies (Playwright)
├── README.md            # This file
├── LICENSE              # MIT License
├── .gitignore           # Excludes the session profile and other local files
└── instagram_session/   # Local Chromium profile — git-ignored, never committed
```

## Future improvements

Possible directions, none currently implemented:

- Language-independent element locators so the tool is not limited to the English UI.
- Configuration via command-line flags or environment variables instead of editing
  constants in the source.
- Optional verbose/debug logging to make failures easier to diagnose.
- Light refactor of the script into smaller functions to improve readability and
  testability, without changing the automation behavior.

## License

Released under the [MIT License](LICENSE).
