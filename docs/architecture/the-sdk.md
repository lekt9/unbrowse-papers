# The SDK

`unbrowse-sdk/` publishes the `unbrowse` package in matching TypeScript (npm) and Python (PyPI) editions, bundling the unified CLI launcher, typed client library, and drop-in AI agent skill.

## Layout

```
unbrowse-sdk/
├── typescript/src/
│   ├── cli.ts        `unbrowse` launcher: app | start | do | browse | search | call | …
│   ├── client.ts     typed agent client (do, browse, search, call, whoami)
│   ├── owner.ts      private owner-door client used by the UI window
│   ├── http.ts       local loopback HTTP transport
│   └── index.ts      exported library surface
└── python/src/unbrowse/
    ├── cli.py        matching CLI entrypoint for Python environments
    ├── client.py     typed Python client
    └── models.py     data schemas
```

## One launcher command

Installing `unbrowse` globally exposes a single command that locates your platform's native binaries (inside `Unbrowse.app` on macOS or `bin/` on Linux and Windows):

```
unbrowse app                 open the native window (starts the node if needed)
unbrowse start               run the headless node in the foreground
unbrowse do <goal> --url …   ask for structured data or an action from a URL
unbrowse browse <command…>   drive the node's browser interactively
unbrowse search [words]      search peer-listed routes
unbrowse call <id> k=v …     execute a specific route ID with typed inputs
unbrowse agent|vault|wallet  manage spending keys, vault credentials and balances
unbrowse skill [dir]         install the AI agent skill
```

Platform-specific optional dependencies (npm) and platform wheels (PyPI) ensure you download only the binaries built for your OS and architecture: see [Install](../start/install.md) and [Platforms](../guides/platforms.md).

## Typed library client

Adding `unbrowse` as a project dependency (`npm install unbrowse` without `-g`, or `pip install unbrowse`) gives your application a lightweight typed wrapper around `127.0.0.1:7788` exposing `do`, `browse`, `search` and `call`.

## Built-in agent skill

Each package ships the **agent skill** teaching Claude, Cursor, Codex and custom agents to call your local node rather than launching a browser (`unbrowse skill [dir]` installs it into any custom folder). See [The agent skill](../reference/the-skill.md).

Related: [The `unb` command](../reference/unb-cli.md) · [Your first call](../start/your-first-call.md).
