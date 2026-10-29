# Run the node

The node is one program, `unbrowse-node`. You rarely run it by that name — `unbrowse start` runs it without the window, and `unbrowse app` starts it for you.

```sh
unbrowse start          # run the node in the foreground, no window
```

Agents reach it on `127.0.0.1:7788` (change the port in [Settings](../reference/node-settings.md)). It keeps all of its state under `~/.unbrowse` (override with `UNBROWSE_HOME`).

## What it needs

* **A Chromium browser** to walk sites — Chrome, Brave, Edge, Arc, Vivaldi, or the Chrome for Testing it downloads when there's none. Safari and Firefox can't be driven the way the node records.
* **Foundry's Anvil** (`~/.foundry/bin/anvil`, from `foundryup`) for the local chain it runs for payments.

## Pausing

A paused node gives agents a clear refusal while it's paused, and resumes on command. Pause it in the app's Settings, or `unbrowse` exposes the node's own commands:

```sh
unbrowse agent …        # authorise / list / revoke agent keys
unbrowse vault …        # logins and sessions
unbrowse wallet …       # balance, deposit, withdraw
unbrowse where          # where the programs are
```

## Keeping it current

A node installed from a release keeps itself up to date: it checks for newer releases, verifies them against Unbrowse's signing key, and restarts into them once no call is in flight. Turn it off in Settings. A node built from source never updates itself. See [Updates and versions](../guides/updates.md).

## Headless Linux

On a Linux box with no desktop session there's no Secret Service to hold the root key, so the node keeps it in `~/.unbrowse/root.key`, readable only by its user. Everything else works the same; the window needs GTK (4, or 3).

Related: [Node settings](../reference/node-settings.md) · [Platforms](../guides/platforms.md).
