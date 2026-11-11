# Run the node

The local daemon is a single binary, `unbrowse-node`. Most users start it via `unbrowse app` (with the desktop window) or `unbrowse start` (headless in the foreground):

```sh
unbrowse start          # run on 127.0.0.1:7788 without opening a window
```

Agents connect on `127.0.0.1:7788` (configurable in [Node settings](../reference/node-settings.md)), and all local state lives under `~/.unbrowse` (override with `UNBROWSE_HOME`).

## Runtime dependencies

* **A Chromium browser** for initial page walks: Chrome, Brave, Edge, Arc, Vivaldi, or **Chrome for Testing** downloaded automatically if none is installed (Safari and Firefox lack the CDP capture hooks required for provenance tracing).
* **Foundry's Anvil** (`~/.foundry/bin/anvil` via `foundryup`) when running local devnet settlement.

## Pausing and CLI management

Pausing the node in Settings makes the agent API return an explicit paused status until you resume. Owner subcommands manage keys, vault entries and balances from the terminal:

```sh
unbrowse agent …        # authorise, list or revoke capped agent spending keys
unbrowse vault …        # manage stored logins and per-site cookie jars
unbrowse wallet …       # view balances, deposit USDC or withdraw earnings
unbrowse where          # print resolved binary paths
```

## Automatic signed updates

Release builds verify and apply signed updates automatically when no calls are active (toggleable in Settings; source builds never self-update). See [Updates and versions](../guides/updates.md).

## Headless Linux servers

On Linux machines without a desktop Secret Service keyring, the node stores its root key in `~/.unbrowse/root.key` with strict `0600` user-only permissions while keeping all API, learning and P2P features identical.

Related: [Node settings](../reference/node-settings.md) · [Platforms](../guides/platforms.md).
