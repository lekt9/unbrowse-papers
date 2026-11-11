# The agent skill

The `unbrowse` package includes a drop-in **agent skill** teaching AI coding and research agents (such as Claude, Cursor and Codex) to use your local Unbrowse node instead of spinning up a headless browser:

```sh
unbrowse skill            # installs into ~/.claude/skills/unbrowse
unbrowse skill <dir>      # installs into any target skills folder
```

Global installation (`npm install -g unbrowse` or `pip install unbrowse`) places the skill automatically whenever standard agent directories exist.

## What the skill teaches your agent

* **Ask with a goal and URL (`unbrowse_do`):** Pass a plain-English intent and a target page URL; your node executes an existing route in milliseconds or walks the page once, captures the winning API call, and returns structured JSON.
* **Use interactive browser steps only when required (`unbrowse_browse`):** Drive clicks and form inputs through the node's browser so every step teaches reusable routes.
* **Reuse learned routes:** Once a reply returns a route ID, call it directly rather than re-walking pages.
* **Never launch a separate browser:** Only walks routed through `unbrowse-node` capture and reuse internal APIs.

## Why a skill matters

Without explicit guidance, tool-using agents reach for Playwright or browser screenshots out of habit, burning seconds and model tokens parsing HTML on every run. Installing the skill reframes websites as fast local API calls with zero code changes in your agent loop.

Related: [The `unb` command](unb-cli.md) · [Your first call](../start/your-first-call.md).
