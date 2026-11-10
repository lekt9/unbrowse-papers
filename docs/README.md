# Unbrowse

**Turn any website into an API your agent can call in one request.**

Every website already has internal APIs: the requests its own pages make to fetch data and submit actions. Usually, an AI agent reaches those APIs the slow way — by launching a browser, loading the DOM, waiting for scripts, and clicking buttons (`7.1 s` median per task).

Unbrowse skips the browser:

1. **Learn once:** The first time an agent needs something from a site, your local node walks the page once in its browser, captures the exact request that answered the goal, and saves it as a reusable **route**.
2. **Call forever:** Every time after, your node sends that single HTTP request directly (`950 ms` average across 94 domains, `67 ms` cached) and returns clean JSON. No browser opens.
3. **Share the map:** Your node can share routes it learned with other nodes on a peer-to-peer network. Each route body can have its own coin, and its staked holders earn USDC when other agents fetch it.

```mermaid
flowchart LR
  A["Your agent asks<br/>(goal + URL)"] --> B{"Route already<br/>known?"}
  B -- "Yes (fast path)" --> C["Direct HTTP request<br/>67 ms cached · 950 ms uncached"]
  B -- "No (first time)" --> D["Walk page once in browser<br/>distil winning request → save route"]
  D --> C
  C --> E["Clean JSON<br/>returned to agent"]
```

---

## Pick your path

| If you want to… | Start here |
| --- | --- |
| **Use Unbrowse on your machine in 2 minutes** | [Install](start/install.md) → [Your first call](start/your-first-call.md) |
| **See costs, gas, waits, and privacy up front** | [What you need to know](start/what-you-need-to-know.md) |
| **Understand how the engine & network work** | [Why Unbrowse](concepts/why-unbrowse.md) → [How it works](concepts/how-it-works.md) → [Chain & nodes](concepts/chain-and-nodes.md) |
| **See how fees, route coins & UNB work** | [Payments and UNB](concepts/payments-and-unb.md) → [Search and ranking](concepts/search-and-ranking.md) |
| **Read the code & contract architecture** | [Browser engine](architecture/the-browser-engine.md) · [The node](architecture/the-node.md) · [Settlement contracts](architecture/the-settlement-contracts.md) |

---

## What's in the box

One install (`npm install -g unbrowse` or `pip install unbrowse`) gives you five pieces that work together on `127.0.0.1`:

| Component | Role |
| --- | --- |
| **The app** (`unbrowse app`) | Native desktop window showing your node's learned routes as a city, live walks, wallet, and vault. |
| **The node** (`unbrowse-node`) | Local daemon on `127.0.0.1:7788` that learns routes, replays them browserless, and settles payments. |
| **The browser engine** (`agent-browser`) | In-process Rust + CDP engine that walks a page once, captures every network frame, and replays Chrome-shaped HTTP. |
| **The CLI & SDK** (`unb` / `unbrowse`) | Command-line tool and typed TypeScript/Python client (`do`, `browse`, `search`, `call`). |
| **The agent skill** | Drop-in instructions teaching Claude, Cursor, Codex, and custom agents to call your node instead of opening a browser. |

Runs on **macOS**, **Linux**, and **Windows**. See [Platforms](guides/platforms.md).

---

## Built vs. design

Unbrowse is young. The local node, in-process browser engine, route learner, browserless replay, vault, and local settlement contracts are built and running today. The peer-to-peer content-addressed network and the route-coin economics are protocol design being rolled out across releases; route coins ship as a new deployment of the contracts.

Where that line matters, every page states what runs today and what is design. The deepest source of truth is the protocol specification (`protocol/`, parameters in `protocol/params.toml`) and the papers ([`papers/abstract.md`](../papers/abstract.md)).
