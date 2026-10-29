# The `unb` command

`unb` is the client an agent uses — the thin front end over the node's local API. The `unbrowse` command routes anything that isn't a node or window command to `unb`, so `unbrowse do …` and `unb do …` are the same.

## Commands

| Command | What it does |
| --- | --- |
| `do <goal> --url <page>` | Ask for something. The node calls the route that does it, or walks the page once, keeps the call that answers, and calls that. Returns the site's JSON. |
| `browse <command…>` | Drive the node's browser by hand: `open`, `goto`, `click`, `fill`, `type`, `press`, `select`, `snapshot`, `eval`, `screenshot`, `close`, and more. The node learns from every step. |
| `search [words]` | Find routes other nodes have listed. |
| `call <id> [name=value …]` | Call a learned route by its id, with its inputs. |
| `logins` | What logins the vault holds (as references, never values). |
| `whoami` | This node's identity. |
| `connect` | Connect the client to the node. |

## Through `unbrowse`

```sh
unbrowse app                 open the window
unbrowse start               run the node without the window
unbrowse do <goal> --url …   → unb do
unbrowse browse <command…>   → unb browse
unbrowse search / call / …   → unb
unbrowse agent|vault|wallet  the node's own commands
unbrowse skill [dir]         install the agent skill
unbrowse where               where the programs are
```

## As a library

The same surface is a typed library. `new Unbrowse()` (TypeScript) or `Unbrowse()` (Python) talks to the local node; `do`, `browse`, `search` and `call` are methods. `npm install unbrowse` (no `-g`) in a project gives you just the client. See [The SDK](../architecture/the-sdk.md).

## The golden rules

* Always go **through the node** — never a browser of your own.
* **Use the route once learned** — when a reply names a route, call it; stop re-driving that flow.
