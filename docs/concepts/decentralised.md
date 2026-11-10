# Decentralised by design

> **In 30 seconds:** No Unbrowse server sits on the call path. Nodes discover routes over a Kademlia DHT keyed by site, seed recipe bytes by content hash like BitTorrent, verify software updates by cryptographic signature rather than TLS server trust, and settle money through immutable smart contracts on Arc that still hold even when peers run mixed client versions.

---

## What is decentralised — and why

| Layer | How it works without a central server | Why it matters |
| --- | --- | --- |
| **Calling websites** | Your node calls the target website's API directly from your IP/session. | No middleman sees your queries, responses, or cookies. |
| **Finding routes** | Kademlia DHT keyed by domain name; nodes query at least 2 distinct `ERC-8004` identities. | No central registry to shut down, censor, or charge rent. |
| **Serving recipes** | Content-addressed seeding by recipe hash (`cid`); any node that paid for a recipe can seed it, and by default it seeds what it keeps. | Popular routes stay findable while their lister is offline. |
| **Settling money** | Immutable contracts on Arc; no owner, no admin key, no pause button, no upgrade proxy. | Neither Unbrowse nor a governance vote can change the fee split or seize balances. |

---

## Designed for peers that don't all update at once

In a real peer-to-peer network, old and modified clients stay online. Unbrowse places every rule where a cheating peer cannot profit by skipping it:

* **Rules that move money or stake live on chain (Settlement and the route-coin contracts):** A modified client cannot pay itself a higher split or fake a check, because the contract verifies EIP-712 voucher signatures and Merkle proofs directly.
* **Rules that pick routes live in the client:** Each client picks in proportion to rank, read from each route coin's price and the stake its users hold. A client that ranks otherwise, such as an old one that picks by pass rate, only picks differently for its own owner.
* **Minimum protocol version for P2P admission:** Each peer advertises its release version and `ERC-8004` identity; peers below the network minimum version are refused on the DHT until they update.

---

## Honest failure modes

* **If the Arc chain halts or is compromised:** On-chain claims and new-route voucher checks pause. Routes your node has already fetched keep running directly against websites with zero chain dependency.
* **Telemetry & release signing:** Release builds report anonymous usage events (which you can disable anytime with `unbrowse-node telemetry off`) and verify binary updates against Unbrowse's offline Ed25519 release signing key — a compromised npm mirror or TLS certificate authority can at most delay an update, never install fake code.

Next: [Design rationale](design-rationale.md).
