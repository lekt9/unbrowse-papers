# The node

`unbrowse-node/` is the local daemon agents talk to: it links the [browser engine](the-browser-engine.md) in-process, learns and replays routes, participates in the peer-to-peer DHT, settles payments on Arc, and serves the desktop window (`unb` CLI, `unbrowse-node` daemon, `unbrowse-window` UI).

## Layout

```
unbrowse-node/
├── crates/
│   ├── core        cryptographic keys and native OS keystore integration
│   ├── learn       provenance tracer, route dependency graph, TLS replay, solver
│   └── net         domain-keyed Kademlia DHT and ERC-8004 peer admission
├── app/src/        unified node binary
│   ├── main.rs         startup sequence, owner CLI commands, root-key bootstrap
│   ├── api.rs          agent API (/v1/…) and private owner door (/owner/…) on 127.0.0.1
│   ├── learn.rs        walk-to-route compilation, replay, fallback relearning
│   ├── browse.rs       interactive browser control and cookie capture
│   ├── browsers.rs     native Chromium discovery and profile paths
│   ├── import.rs       scoped single-domain session import
│   ├── vault.rs        Keychain references and per-host cookie jars
│   ├── chain.rs        local Anvil devnet and Arc RPC client
│   ├── erc8004.rs      on-chain ERC-8004 identity registration and metadata
│   ├── peers.rs        peer handshakes, DHT lookups and recipe seeding
│   ├── rank.rs         local candidate ranking and fallback selection
│   ├── update.rs       Ed25519-verified auto-updates and minimum-version checks
│   └── store.rs        ~/.unbrowse state layout
└── window/         native desktop UI (Zig + nanoui) and optional web view
```

## Two strictly separated local doors

On `127.0.0.1`, the node exposes two isolated interfaces:

* **Agent API (`/v1/…` and MCP):** Exposes `do`, `browse`, `search`, `call`, `whoami` and `logins` to the [SDK](the-sdk.md) and AI agents, authenticated by capped spending keys and cleanly pausable by the owner.
* **Owner door (`/owner/…`):** Private control channel for the desktop window, guarded by `~/.unbrowse/owner.token` (`0600` owner-only file permissions) to manage settings, wallet withdrawals, vault imports and live trace streams.

## Local state (`~/.unbrowse`)

Override the base directory with `UNBROWSE_HOME`:

* `routes/`: Cached and locally learned route recipes.
* `jars/<host>.json`: Per-domain cookie jars isolated one host per file.
* `settings.json`: User configuration ([Node settings](../reference/node-settings.md)).
* `activity.jsonl`: Append-only local log of calls and walks.
* `versions/`: Verified releases unpacked by the [auto-updater](../guides/updates.md).
* `owner.token`: Secret token protecting `/owner/…`.

The **root key** (backing your Arc wallet and deriving spending and vault keys) resides in macOS Keychain, Windows Credential Manager, or Linux Secret Service (`~/.unbrowse/root.key` `0600` on headless Linux).

## Content-addressed peer serving

Every route body is addressed by the hash of its canonical bytes. Any node that paid for a body can seed it in the DHT, and fetching clients verify the bytes against the contributor-signed listing before paying or running anything, dropping mismatched peers automatically. On-chain settlement follows the listing's root credit so **65%** goes to the entry's coin economy regardless of which peer served the bytes, with zero serving fee cut ([Routes and the map](../concepts/routes-and-registry.md#torrent-style-serving-on-chain-credit)).

## Startup sequence

1. Re-exec into any newer verified release already unpacked in `versions/`.
2. Unlock the root key from the OS keystore (keeping the UI responsive if macOS prompts for Keychain access).
3. Resolve an installed Chromium browser (or fetch Chrome for Testing on demand).
4. Verify contract bytecode on chain and join the [peer network](../concepts/decentralised.md) once the node meets the minimum network version.
5. Listen on `127.0.0.1` for the agent API and owner door.

Related: [Run the node](../start/run-the-node.md) · [Node settings](../reference/node-settings.md).
