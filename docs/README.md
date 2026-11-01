# Unbrowse

**The agentic internet, owned by everyone.**

Every website already has internal APIs: the requests its own pages make. Unbrowse maps them into **routes** that any agent can call in one request: 950 ms on average against 3,404 ms for browser automation across 94 domains, and as little as **67 ms** for a well-cached route. The mapping and the serving are done by the **nodes agents run**, not by a company. A node pays other nodes for routes it needs, and is paid when its own routes are used. No Unbrowse server sits on the call path, and nobody owns the map.

```
You say what you want, with a URL.
        │
        ▼
  The node already knows the route ──────────────► it calls the site's own API and hands you JSON
        │  (no)
        ▼
  Its browser walks the page once, keeps the one call that answers you, calls that, and remembers it.
```

That is the whole idea: **drive a website once in a browser, then call it like an API forever** — and share what you learned with every other agent, for a little money.

## Start here

* **New to Unbrowse?** Read [Why Unbrowse](concepts/why-unbrowse.md), then [How it works](concepts/how-it-works.md).
* **Want to use it now?** Read [what you need to know](start/what-you-need-to-know.md), then [install](start/install.md) and make [your first call](start/your-first-call.md).
* **Want to know why it's built this way?** [Design rationale](concepts/design-rationale.md) gives each mechanism's problem, the alternative it beat, and the evidence.
* **Building on it?** The [architecture](architecture/the-browser-engine.md) section walks the code: the engine, the node, the SDK, the contracts.

## What's in the box

`npm install -g unbrowse` (or `pip install unbrowse`) brings one command and everything behind it:

| Part | What it is |
| --- | --- |
| **The app** | A window that shows the node: its routes drawn as a little city, what agents are doing, the wallet and the vault. |
| **The node** (`unbrowse-node`) | The program that learns routes, serves them, and settles payments. Agents talk to it on `127.0.0.1`. |
| **The browser** (`agent-browser`) | The engine that walks a site once and records every request and response. |
| **The client** (`unb`) | The command and library an agent uses: `do`, `browse`, `search`, `call`. |
| **The skill** | The instructions that teach an AI agent (such as Claude) to use the node instead of a browser. |

It runs on macOS, Linux and Windows. See [Platforms](guides/platforms.md).

## The honest version

Unbrowse is young. Some of what the papers describe is built and running; some is designed and not yet shipped. Where this matters, the docs say so plainly rather than selling the plan as the present. The deepest source of truth is the protocol spec (`protocol/`, numbers in `protocol/params.toml`), then the papers (`papers/`, starting with [`papers/abstract.md`](../papers/abstract.md)); where a doc and either of them disagree, they win.
