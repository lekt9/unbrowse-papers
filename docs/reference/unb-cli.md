# The `unb` command

`unb` is the lightweight CLI client that talks to your local node's agent API on `127.0.0.1:7788`. The top-level `unbrowse` command forwards all task subcommands directly to `unb`, so `unbrowse do …` and `unb do …` behave identically.

## Subcommands

| Command | Purpose |
| --- | --- |
| `do <goal> --url <page>` | Execute a known route immediately, or walk the page once, distil the winning API request, and return clean JSON. |
| `browse <command…>` | Drive the node's browser step by step (`open`, `goto`, `click`, `fill`, `type`, `press`, `select`, `snapshot`, `eval`, `screenshot`, `close`), learning routes along the way. |
| `search [words]` | Search signed route listings across the peer network. |
| `call <id> [name=value …]` | Call a specific learned route ID directly with typed parameters. |
| `logins` | List available vault login references (symbolic handles only, never secret values). |
| `whoami` | Print this node's wallet and `ERC-8004` identity. |
| `connect` | Verify connectivity to the local node daemon. |

## Unified `unbrowse` routing

```sh
unbrowse app                 open the native desktop window
unbrowse start               start the headless node daemon
unbrowse do <goal> --url …   -> unb do
unbrowse browse <command…>   -> unb browse
unbrowse search / call / …   -> unb
unbrowse agent|vault|wallet  owner key, vault and wallet commands
unbrowse skill [dir]         install the AI agent skill
unbrowse where               print resolved binary locations
```

## Programmatic SDK

The exact same methods (`do`, `browse`, `search`, `call`) are available as typed functions via `new Unbrowse()` in TypeScript or `Unbrowse()` in Python (`npm install unbrowse` or `pip install unbrowse`). See [The SDK](../architecture/the-sdk.md).

## Two habits that save compute

* Route every web interaction **through your local node** rather than an external browser.
* **Call learned route IDs directly** once discovered instead of re-driving multi-step UI flows.
