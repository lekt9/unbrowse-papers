# The SDK

`unbrowse-sdk/` — the `unbrowse` package: the one command an agent installs, the client library behind it, and the agent skill. There is a TypeScript edition and a Python edition; they behave the same.

## Layout

```
unbrowse-sdk/
├── typescript/src/
│   ├── cli.ts        the `unbrowse` command: app | start | do | browse | search | call | …
│   ├── client.ts     the client an agent calls (do/browse/search/call/whoami)
│   ├── owner.ts      the owner door, for the window's own use
│   ├── http.ts       the transport
│   └── index.ts      the public surface
└── python/src/unbrowse/
    ├── cli.py        the same command, for Python
    ├── client.py     the same client
    └── models.py     the types
```

## The one command

`unbrowse` is the only thing the package installs. It finds the programs — in the app bundle on a Mac, or in the package's `bin/` on Linux and Windows — and runs them:

```
unbrowse app                 open the window (it starts the node if none is running)
unbrowse start               run the node without the window
unbrowse do <goal> --url …   the client: ask for something
unbrowse browse <command…>   drive the node's browser by hand
unbrowse search [words]      find routes other nodes listed
unbrowse call <id> k=v …     call a route by id
unbrowse agent|vault|wallet  the node's own commands
unbrowse skill [dir]         install the agent skill
```

The package ships each machine's programs as an optional dependency (npm) or a platform-tagged wheel (PyPI), so you install `unbrowse` and get only the build for the machine you're on. See [Install](../start/install.md) and [Platforms](../guides/platforms.md).

## The client

The client is a thin, typed wrapper over the node's local agent API. Importing it in your own code gives you `do`, `browse`, `search` and `call` as functions, against the node on `127.0.0.1`. `npm install unbrowse` (without `-g`) in a project gives you just the client.

## The skill

The package carries the **agent skill** — the instructions that teach an AI agent (such as Claude) to reach for the node instead of a browser. A global install drops it where the agent looks for skills; `unbrowse skill [dir]` puts it anywhere. See [The agent skill](../reference/the-skill.md).

Related: [The `unb` command](../reference/unb-cli.md) · [Your first call](../start/your-first-call.md).
