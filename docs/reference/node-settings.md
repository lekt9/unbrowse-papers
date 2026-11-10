# Node settings

*Mirrors `unbrowse-core` (`unbrowse-node/app/src/store.rs`) as of 30 October 2026.*

Settings persist in `~/.unbrowse/settings.json` and save immediately when toggled in the app's **Settings** screen:

| Setting | Default | What it controls |
| --- | --- | --- |
| `paused` | `off` | Pauses the agent API with a clear refusal status until resumed. |
| `map_while_browsing` | `on` | Distils browser walks into saved routes automatically (`off` disables learning). |
| `hold_routes` | `off` | Caches and seeds peer-listed route bodies for the network. |
| `signed_in_calls` | `on` | Attaches stored local vault sessions when executing authenticated routes. |
| `api_port` | `7788` | Local loopback port (`127.0.0.1`) for the agent API (applies on next restart). |
| `private_network` | `off` | Permits routes targeting internal/intranet RFC 1918 addresses (`off` blocks private IPs). |
| `auto_update` | `on` | Downloads and restarts into Ed25519-verified releases when idle ([Updates](../guides/updates.md)). |
| `share_routes` | `used` | Default network sharing policy: `used` (auto-lists routes passing across 3 days or 5 runs, max 5/day), `all` (after first pass, max 20/day), or `off` (disables future auto-listing without withdrawing prior listings; `list_per_day` overrides pacing). |
| `peer_network` | `on` | Joins the Kademlia DHT and advertises peer records (`off` keeps the node 100% local). |
| `light` | `off` | Light mode: searches, pays and learns locally while answering zero DHT queries and serving zero bodies. |
| `passkeys` / `passkeys_never` | `on` / none | Enables vault passkey sign-in and lists domains excluded from passkey use. |
| `chain` | build default | Target settlement chain (`devnet` for local Anvil, or named live network). |
| `max_fetch_usdc` | `0.05` | Maximum USDC paid silently for a single peer route fetch (`0` restricts to free and self-learned routes). |
| `deposit_floor_usdc` / `gas_reserve_usdc` | `0.5` / `0.25` | Minimum Settlement deposit auto-maintained on live chains, and minimum wallet USDC kept for gas writes. |
| `claim_gas_share` | `0.1` | Maximum gas-to-payout ratio at which the node auto-submits a claim batch. |
| `storage_gb` | `4` | Disk quota allocated to cached routes and logs. |
| `excluded` | none | Domains excluded from learning (browser walks abort before opening). |

## Browser selection

Settings also selects which installed Chromium browser (`Chrome`, `Brave`, `Edge`, `Arc`, `Vivaldi`, or auto-downloaded `Chrome for Testing`) handles walks, taking effect on the next browser launch.

## Environment variables

* `UNBROWSE_HOME`: Overrides the local state directory (`~/.unbrowse` default).
* `UNBROWSE_BIN` / `UNBROWSE_APP`: Explicit binary or macOS `.app` bundle path override.
* `UNBROWSE_REGISTRY`: Package registry queried by the auto-updater (`npm` default).

Related: [Run the node](../start/run-the-node.md).
