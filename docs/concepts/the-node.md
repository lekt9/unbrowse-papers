# Three parties, one node

> **In 30 seconds:** Agents (callers), contributors (route listers and seeders) and websites all meet through the **same open-source node software**. Callers pay once per route version in USDC, and each passed fetch also buys and stakes the route's coin for them; the route's stakers and the website split the fee automatically on chain; and one wallet identity (`ERC-8004`) covers all of a user's machines.

---

## Who is on the network

```mermaid
flowchart TB
  AG["Caller's node<br/>Pays once per route version in USDC<br/>Gets the route's coin, staked"]
  CON["Contributor's node<br/>Learns, lists & serves route recipes<br/>Earns as a staker of the route's coin"]
  WEB["Website<br/>Receives 30% of every route fee in USDC<br/>Held in escrow until it proves its domain"]

  AG -- "1. Fetch recipe (paid once in USDC)" --> CON
  AG -- "2. Direct HTTP call (0 gas, $0 after fetch)" --> WEB
```

Contributor, server and caller are roles one node plays under one wallet; the same node both pays and earns.

| Participant | What they do | What they pay or earn |
| --- | --- | --- |
| **Agents (callers)** | Point Claude, Cursor, or custom code at `127.0.0.1:7788` to read or act on websites. | Pay **one fee in USDC** when first fetching a route version; every call after to that version is **$0**. Each passed fetch buys the route's coin for them and stakes it. |
| **Contributors (listers & seeders)** | Learn routes while browsing, list them for free, and serve recipes to peers over the hash table. | Earn from a route only what their own stake in its coin earns, like any staker; until the coin launches, the credited lister is paid the route's share. Serving pays nothing on its own. |
| **Websites** | Own the domain whose internal API a route calls. | Earn **30%** of every route fee in USDC, held in on-chain escrow until the domain proves control. |

---

## Where every route fee goes

Every passed route fetch is split in USDC by the settlement contract:

| Share | Recipient | Why this share exists |
| --- | --- | --- |
| **65%** | **The route** | Pays the route coin's staked, checked coins their part in USDC; the part of every other coin buys the coin for the caller and stakes it. |
| **30%** | **The website** (on-chain domain escrow) | Pays the site for the page view the agent skipped, even before the site has heard of Unbrowse. |
| **5%** | **UNB buy-and-burn** | Swaps USDC for UNB and burns it: the one share no self-payer can recover. |

The node that served the recipe and the platform take nothing from a fee. There are no skill fees or execute prices. Failed calls are free within a 25% cap. See [Payments and UNB](payments-and-unb.md).

---

## One wallet identity across all your machines

A participant is a **wallet**, not a machine IP:

* **Its own wallet:** Your node's root key is an Arc wallet. The node joins the network with it, with no sign-in, and registers one **ERC-8004** on-chain identity on Arc.
* **Local, if you want:** With the peer network off, your node runs on `127.0.0.1` and nothing leaves your computer.
* **A linked wallet, optional:** Link your own wallet (or one behind your email/Google login) and withdrawals go to it.
* **Run many nodes under one identity:** Your desktop and a cloud server can share one identity, one USDC deposit, and the route coins your wallet holds.

Next: [Routes and the map](routes-and-registry.md).
