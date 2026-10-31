# Node settings

*Mirrors `unbrowse-core` (`unbrowse-node/app/src/store.rs`) as of 30 October 2026.*

Settings live in `~/.unbrowse/settings.json` and are changed in the app's **Settings** screen; each control saves itself. The fields:

| Setting | Default | What it does |
| --- | --- | --- |
| `paused` | off | A paused node gives agents a clear refusal until you resume. |
| `map_while_browsing` | on | Walks the node's browser makes can be kept as routes. Off: browsing teaches nothing. |
| `hold_routes` | off | Whether this node holds and serves other nodes' routes for the network. |
| `signed_in_calls` | on | Whether calls run with the vault's session for the site. |
| `api_port` | 7788 | The port agents reach the node on (`127.0.0.1`). Takes effect next start. |
| `private_network` | off | Let a call follow a public name to an address **inside** your network, for an intranet. Off: such a name is refused. |
| `auto_update` | on | Fetch newer releases and restart into them (a release build only). See [Updates](../guides/updates.md). |
| `share_routes` | `used` | Routes are shared by default. Which routes the node lists on the network by itself: `used` (routes that passed on 3 different days or 5 times; at most 5 listings a day), `all` (every route once it has run successfully; at most 20 a day) or `off`. Turning it off delists nothing. `list_per_day` overrides the daily number. |
| `peer_network` | on | Whether the node advertises itself and joins the peer network. |
| `light` | off | Light mode: the node searches, pays and learns, but serves nothing for others. It answers no lookups and serves no route body, not even for routes it lists itself. |
| `passkeys` / `passkeys_never` | on / — | Whether the vault keeps website passkeys and signs in with them, and the sites it never uses one on. |
| `chain` | build's default | The chain the node runs on: `devnet` (its own Anvil) or a live network by name. |
| `max_fetch_usdc` | 0.05 | The most the node pays, in USDC, to fetch one route another contributor lists. A dearer entry is passed over. Agents spend up to it on their own, with nothing to approve. 0: only free entries and the node's own routes. |
| `deposit_floor_usdc` / `gas_reserve_usdc` | 0.5 / 0.25 | On a live chain, the deposit the node keeps topped up for its agents' fetches, and the USDC it always leaves in the wallet for its own writes. |
| `claim_gas_share` | 0.1 | The node claims a batch by itself once its gas is at most this share of what the batch pays. |
| `storage_gb` | 4 | How much disk the node may use for what it holds. |
| `excluded` | — | Sites the node never learns from: a walk there is refused before the browser opens. |

## Browser

Settings also chooses which Chromium browser the node walks and browses in — any of the ones installed (Chrome, Brave, Edge, Arc, Vivaldi), or Chrome for Testing to download. A new choice applies to the next browser the node starts.

## Environment

A few things are set by environment, not the file:

* `UNBROWSE_HOME` — where the node keeps its state (default `~/.unbrowse`).
* `UNBROWSE_BIN` / `UNBROWSE_APP` — where the programs or the app bundle are, when not found the usual way.
* `UNBROWSE_REGISTRY` — the package registry the updater reads (default npm).

Related: [Run the node](../start/run-the-node.md).
