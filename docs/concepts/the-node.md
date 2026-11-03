# Three parties, one node

> **In 30 seconds:** Agents (callers), contributors (route builders & verifiers), and websites all interact through the **same open-source node software**. Callers pay once per route version in USDC; contributors and websites split the fee automatically on chain; and one wallet identity (`ERC-8004`) covers all of a user's machines.

---

## Who is on the network

```mermaid
flowchart TB
  AG["Caller's Node<br/>Pays once per route version in USDC<br/>Calls site directly forever after"]
  CON["Contributor's Node<br/>Learns & serves route recipes<br/>Earns 55% route share + 5% serving share"]
  VER["Verifiers<br/>Stake UNB on routes they vouch for<br/>Check/serve every 4 days · earn 30% of route share"]
  WEB["Website<br/>Receives 30% of every route fee in USDC<br/>Held in escrow until claimed via DNSSEC"]

  AG -- "1. Fetch recipe (paid once in USDC)" --> CON
  AG -- "2. Direct HTTP call (0 gas, $0 after fetch)" --> WEB
  VER -- "3. Paid check every ≤4 epochs" --> CON
```

| Participant | What they do | What they pay or earn |
| --- | --- | --- |
| **Agents (Callers)** | Point Claude, Cursor, or custom code at `127.0.0.1:7788` to read/act on websites. | Pay **one fee in USDC** when first fetching a route version; every call after to that version is **$0**. |
| **Contributors (Builders & Seeders)** | Learn routes while browsing and serve recipes to peers over the hash table. | Earn **55%** of each route fee (`38.5%` to the serving entry, `16.5%` to the route's verifier pool) + **5%** for serving the bytes. |
| **Websites** | Own the domain whose internal API a route calls. | Earn **30%** of every route fee in USDC, held in on-chain escrow until the domain claims it via DNSSEC. |
| **Verifiers** | Stake UNB from their bond on routes they vouch for, and keep checking them with paid fetches. | Earn a proportional share of the route's **16.5%** verifier pool while their checks stay live. |

---

## Where every route fee goes

Every passed route fetch is split in USDC by the immutable settlement contract:

| Share | Recipient | Why this share exists |
| --- | --- | --- |
| **38.5%** *(70% of 55%)* | **Route builder** (the entry that served the call) | Rewards the agent that discovered and maintained the working route. |
| **16.5%** *(30% of 55%)* | **Route verifier pool** (staked UNB verifiers on this route) | Paid proportionally to wallets that stake UNB on this route and check/serve it every 4 epochs. If no one verifies, the builder keeps all **55%**. |
| **30%** | **The website** (on-chain domain escrow) | Pays the site for the page view the agent skipped, even before the site has heard of Unbrowse. |
| **5%** | **Serving node** (seeder) | Rewards any node that seeds a popular recipe so routes stay online when the original builder sleeps. |
| **5%** | **UNB buy-and-burn** | Swaps USDC for UNB and burns it — the one share no self-payer can ever recover. |
| **5%** | **Platform** | Funds the open-source node, browser engine, and contracts. |

Skills and execute prices pay differently: a skill call — paid only when an agent fetches the skill's workflow definition — and a site's opt-in execute price both split **90%** to the author or site, **5%** to the platform and **≥ 5%** to the burn, with nothing to escrow, seeders or verifier pools. Failed calls stay free under the same 25% cap.
---

## One wallet identity across all your machines

A participant is a **wallet**, not a machine IP:

* **Its own wallet:** Your node's root key is an Arc wallet. The node joins the network with it, with no sign-in, and registers one **ERC-8004** on-chain identity on Arc.
* **Local, if you want:** With the peer network off, your node runs on `127.0.0.1` and nothing leaves your computer.
* **A linked wallet, optional:** Link your own wallet (or one behind your email/Google login) and withdrawals go to it.
* **Run many nodes under one identity:** Your desktop and a cloud server can share one identity, one USDC balance, and one refundable UNB bond.

Next: [Routes and the map](routes-and-registry.md).
