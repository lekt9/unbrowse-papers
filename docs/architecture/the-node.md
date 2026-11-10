# The node

`unbrowse-node/` — the program agents talk to. It links the [browser engine](the-browser-engine.md), learns and serves routes, settles payments, and runs the owner's window. CLI name `unb`; daemon name `unbrowse-node`; window `unbrowse-window`.

## Layout

```
unbrowse-node/
├── crates/
│   ├── core        keys and the keystore (the OS keystore, or a file)
│   ├── learn       the learner: provenance, the route graph, the replay transport, the solver
│   └── net         the peer network: a Kademlia DHT keyed by site, admission by identity
├── app/src/        the node itself (one binary, many modules)
│   ├── main.rs         startup, the owner command table, root-key store
│   ├── api.rs          the agent API and the owner door on 127.0.0.1
│   ├── learn.rs        a walk → a route; replay; healing
│   ├── browse.rs       the interactive browser path; cookies
│   ├── browsers.rs     which Chromium browser to drive, and where its profile is
│   ├── import.rs       import a site's session from the owner's browser
│   ├── vault.rs        logins and sessions; the Keychain
│   ├── chain.rs        the local devnet and the chain client
│   ├── erc8004.rs      on-chain identity (ERC-8004)
│   ├── peers.rs        joining and using the peer network
│   ├── rank.rs         ranking which copy of a route to call
│   ├── update.rs       keeping the node up to date; the network minimum version
│   └── store.rs        ~/.unbrowse: routes, jars, settings, activity
└── window/         the native app window (Zig + nanoui), and a web window
```

## The two doors

The node opens two kinds of endpoint on `127.0.0.1`:

* **The agent API** (`/v1/...`, and an MCP endpoint): `do`, `browse`, `search`, `call`, `whoami`, `logins`. This is what the [client](the-sdk.md) and an AI agent use. The node can be paused; agents then get a clear refusal.
* **The owner door** (`/owner/...`): the window's private channel, authorised by a token in `~/.unbrowse/owner.token` that only the owner's processes can read. It drives settings, the wallet, the vault and live events.

## What lives on disk

Everything is under `~/.unbrowse` (override with `UNBROWSE_HOME`):

* `routes/` — the routes this node knows.
* `jars/<host>.json` — the session (cookies) for a site, as a simple name→value map.
* `settings.json` — the node's settings.
* `activity.jsonl` — the log of calls and walks.
* `versions/` — unpacked releases the [updater](../guides/updates.md) installed.
* `owner.token` — the owner door's token, readable only by the owner.

The **root key** (the node's identity and the seed every agent token derives from) lives in the OS keystore — the Keychain on macOS, the Credential Manager on Windows, the Secret Service on Linux — or, on a headless Linux box, in a file only its user can read.

## Serving routes to other nodes

The protocol design is content-addressed. A route's body is named by the hash of its bytes, its content identifier. A node that fetched and paid for a body may seed it by posting a provider record under that hash in the peer table, and any node may fetch from any provider: the client checks the bytes against the hash in the contributor's signed listing, never pays for or uses a mismatch, and drops that provider. Payment follows the listing, whose root is on chain, so the route's share goes to the stakers of the listed entry's coin whoever served; serving itself takes no share of the fee. Today's `net` crate keys the table by site only; provider records by content identifier follow. Why, and the limits: [Routes and the map](../concepts/routes-and-registry.md#torrent-style-serving-on-chain-credit).

## Startup, in order

1. If a newer release is unpacked locally, re-exec into it.
2. Open the root key (on macOS this may wait on a Keychain prompt; the API and window run meanwhile and say what they're waiting on).
3. Pick the browser; download Chrome for Testing if there is none.
4. Start the local chain client; once the identity unlocks, advertise the node and join the [peer network](../concepts/decentralised.md) — unless this node is older than the network's minimum version, in which case it stays off until it updates.
5. Serve the agent API and the owner door.

Related: [Run the node](../start/run-the-node.md) · [Node settings](../reference/node-settings.md).
