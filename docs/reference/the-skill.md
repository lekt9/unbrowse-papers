# The agent skill

The `unbrowse` package carries an **agent skill** — the instructions that teach an AI agent (such as Claude) to use the node instead of a browser. Install it where your agent looks for skills:

```sh
unbrowse skill            # into ~/.claude/skills/unbrowse
unbrowse skill <dir>      # anywhere
```

A global `npm install -g unbrowse` (or `pip install`) drops it in place automatically when the agent tooling is present.

## What it teaches

The skill tells the agent to reach the node for anything that needs a website:

* **Say what you want with a URL.** `unbrowse_do` with a goal and a page that does it — the node calls the route that does it, or walks the page once, keeps the call that answers, and calls that. The agent gets the site's JSON back.
* **Drive the browser only when the page needs hands.** `unbrowse_browse` for clicks and typing; the node learns from every step.
* **Use the route once learned.** When a reply names a route, call it — stop re-driving that flow.
* **Browse only through the node.** Never a browser of the agent's own: only the node learns, and only the node reuses.

## Why a skill helps

Left to itself an agent reaches for a browser, because that's what it knows. The skill reframes the web as something to **call**: one fast local endpoint, a route learned once and reused, data as JSON instead of scraped off a screen. The agent's code doesn't change when a route is learned — it asks for the same thing, and it just gets faster and cheaper.

Related: [The `unb` command](unb-cli.md) · [Your first call](../start/your-first-call.md).
