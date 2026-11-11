# Three roles, one node

> **In 30 seconds:** Callers, route contributors and websites all meet through the **same open-source node software**. Callers pay once per route version in USDC (which also buys and stakes that route's coin for them), the route's verified stakers and the target website split the fee automatically on chain, and a single `ERC-8004` wallet identity spans all of a user's machines.

---

## How participants interact

```mermaid
flowchart TB
  AG["Caller's node<br/>Pays once per route version in USDC<br/>Receives staked coins of the route"]
  CON["Contributor / seeder node<br/>Learns, lists & seeds route recipes<br/>Earns USDC as a verified coin staker"]
  WEB["Target website<br/>Accrues 30% of every fetch fee in USDC<br/>Held in escrow until domain control is proven"]

  AG -- "1. Fetch recipe once (off-chain USDC voucher)" --> CON
  AG -- "2. Direct HTTP API calls ($0 after fetch)" --> WEB
```

Caller, contributor and seeder are roles played by the same node binary under one wallet rather than separate account tiers:

| Role | What they do | What they pay or earn |
| --- | --- | --- |
| **Callers (agents)** | Point Claude, Cursor or application code at `127.0.0.1:7788` to read data or take actions on websites. | Pay **one USDC fee** when first fetching a route version; all subsequent calls to that cached version cost **$0**, and the passed fetch automatically buys and stakes the route's coin in their name. |
| **Contributors & seeders** | Capture routes passively while browsing, publish signed listings at 0 gas, and seed cached bytes over the DHT. | Earn USDC in proportion to the verified coins they hold staked on working routes (or receive the 65% directly before a coin launches); seeding itself takes no separate cut. |
| **Websites** | Operate the backend API called by a route, with zero integration required. | Accrue **30%** of every passed fetch fee in on-chain USDC escrow, claimable anytime via DNSSEC or HTTP witnesses. |

---

## Why the fee split has three clean parts

| Share | Recipient | Why this share exists |
| --- | --- | --- |
| **65%** | **The route** | Pays verified prior stakers in USDC and uses the remaining supply share to buy and stake coins for the caller, aligning discovery and ongoing verification. |
| **30%** | **Website escrow** | Compensates publishers for the page views agents skip, accruing automatically even before a site hears of Unbrowse. |
| **5%** | **UNB buy-and-burn** | Swaps USDC for UNB once per epoch and destroys it, creating an irreversible cost that makes wash volume unprofitable. |

Neither the serving peer nor the platform takes a cut of fetch fees, there are no skill fees or execute tolls, and failed fetches cost callers nothing within a 25% rolling allowance ([Payments and UNB](payments-and-unb.md)).

---

## One portable identity across your machines

* **Zero-signup local wallet:** Your node derives an Arc wallet from its own 12-word root key, joins the network without accounts or passwords, and registers one **ERC-8004** identity on Arc.
* **Private local toggle:** Switching peer networking off keeps every route and call strictly on `127.0.0.1`.
* **Optional linked wallet:** Connect an external or email-backed wallet anytime to receive withdrawals or fund multiple machines.
* **Multi-machine sync:** Your laptop and cloud servers can operate under one identity, sharing a single USDC deposit and route-coin portfolio.

Next: [Routes and the map](routes-and-registry.md).
