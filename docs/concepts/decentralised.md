# Decentralised by design

> **In 30 seconds:** No Unbrowse server sits on the call path. Nodes discover routes over a Kademlia DHT keyed by site, seed recipe bytes by content hash like BitTorrent, verify software updates by cryptographic signature rather than TLS server trust, and settle money through immutable smart contracts on Arc that still hold even when peers run mixed client versions.

---

## What is decentralised — and why

| Layer | How it works without a central server | Why it matters |
| --- | --- | --- |
| **Calling websites** | Your node calls the target website's API directly from your IP/session. | No middleman sees your queries, responses, or cookies. |
| **Finding routes** | Kademlia DHT keyed by domain name; nodes query at least 2 distinct `ERC-8004` identities. | No central registry to shut down, censor, or charge rent. |
| **Serving recipes** | Content-addressed seeding by recipe hash (`cid`); any node that paid for a recipe can seed it for the `5%` serving fee. | Popular routes replicate automatically (`99.0%` uptime even if half the builders go dark). |
| **Settling money** | Immutable `LeanSettlement` contracts on Arc; no admin key, no pause button, no upgrade proxy. | Neither Unbrowse nor a governance vote can change the fee split or seize balances. |

---

## Designed for peers that don't all update at once

In a real peer-to-peer network, old and modified clients stay online. Unbrowse places every rule where a cheating peer cannot profit by skipping it:

* **Rules that move money or stake live on chain (`LeanSettlement`, `RouteStakes`, `FraudCourt`):** A modified client cannot pay itself a higher split or fake a verifier check, because the contract verifies EIP-712 voucher signatures and Merkle proofs directly.
* **Rules that pick routes live in the client:** Every caller benefits from picking the cheapest entry that actually passes its mechanical check. Because ranking never reads on-chain stake (`Unb.pick_ignores_stake`), old and new clients rank compatibly.
* **Minimum protocol version for P2P admission:** Each peer advertises its release version and `ERC-8004` identity; peers below the network minimum version are refused on the DHT until they update.

---

## Honest failure modes

* **If the Arc chain halts or is compromised:** On-chain claims and new-route voucher checks pause. Routes your node has already fetched keep running directly against websites with zero chain dependency, and the immutable contracts can be redeployed on another EVM chain with identities carried over.
* **Telemetry & release signing:** Release builds report anonymous usage events (which you can disable anytime with `unbrowse-node telemetry off`) and verify binary updates against Unbrowse's offline Ed25519 release signing key — a compromised npm mirror or TLS certificate authority can at most delay an update, never install fake code.

Next: [Design rationale](design-rationale.md).
