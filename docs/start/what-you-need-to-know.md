# What you need to know

> **In 30 seconds:** Read this before turning on peer networking. It explains what Unbrowse costs, who pays gas, how withdrawals and unstaking work, why passed fetches buy and stake route coins for you, and what stays private on your machine.

---

## Your progression, step by step

Every step is optional. Blue boxes touch USDC or route coins on Arc; grey boxes run locally for free with zero chain writes.

```mermaid
flowchart LR
  A[1. Install] --> C[2. Node's own Arc wallet<br/>no account · no sign-in]
  A -.-> B[Optional: stay local<br/>network off · 100% on your machine]
  C --> D[Deposit USDC on Arc]
  D --> E[Fetch peers' routes<br/>pay once per version]
  C --> F[Proven routes list by default<br/>0 gas · $0 upfront]
  E --> I[Passed fetch buys & stakes<br/>the route's coin for you]
  I --> G[Staked coins earn USDC<br/>from subsequent fetches]
  G --> H[Withdraw USDC]
  classDef money fill:#e3ebfa,stroke:#1d4fa8,color:#1d4fa8;
  class D,E,G,H,I money;
```

| Step | What you do | Cost | Who pays gas |
|---|---|---|---|
| **Join the network** | Nothing: your node uses its own locally generated Arc wallet (`ERC-8004` identity) | **$0** | Your node, once (a few cents of USDC on Arc) |
| **Stay local (optional)** | Toggle peer networking off; learn and run your own routes on `127.0.0.1` | **$0** | Zero transactions |
| **Add USDC** | Fund your deposit in USDC on Arc (also Arc's native gas currency) | Your chosen deposit | You (a fraction of a cent in USDC) |
| **Fetch a peer's route** | Paid once per version; all local calls after are **$0**. Passed fetches also buy and stake that route's coin for you | Set by the lister (default node cap: `$0.05` / fetch) | Batch-settled on chain |
| **List routes you learn** | Shared automatically after passing 3 days or 5 runs (unless marked private); once credited, launches your route's coin with 1% of your wallet's UNB by default (0 skips and earns USDC directly) | **$0 upfront to list**; 1% UNB default first buy (optional) | **0 gas to sign**; your node pays its root's and launch gas |
| **Trade or stake extra coins** | Strictly when you explicitly ask | Your choice | You, in USDC |
| **Claim & withdraw** | Withdraw earned USDC whenever you choose | **$0 protocol fee** | Your node (sub-cent USDC), or payer backstop claim at **$0 to you** |

---

## Where every route fee goes

When a route you fetched passes your node's mechanical check, the settlement contract divides its USDC price into three clean parts:

| Share | Goes to |
|---|---|
| **65%** | **The route:** every coin in its fixed supply holds an equal claim. Coins staked before this epoch by verified wallets receive their share in USDC; the remaining share swaps into UNB to buy and stake the route's coin in your name (if uncoined, pays the credited lister directly). |
| **30%** | **The website** whose internal API the route calls, held in on-chain domain escrow until the publisher proves domain control. |
| **5%** | **UNB buy-and-burn**, permanently reducing token supply. |

Neither the peer serving the bytes nor the platform takes a cut.

* **Failed calls are free:** If a fetched route fails your node's response check, you pay **$0**, however many of your fetches fail. A server earns nothing on a failed fetch and may choose to stop serving a payer that fails too often.
* **No hidden tolls:** Searching is free, executing cached routes is free, and there are no skill fees or execute prices.

---

## Timers for withdrawals and unstaking

| Action | Timing |
|---|---|
| Withdraw unused USDC deposit | **2 epochs (48 hours)** after request, once prior signed vouchers settle |
| Unstake a route coin | **Your chosen exit delay** (`24 hours` default), earning $0 during cooldown |
| New stake begins earning USDC | **Next epoch close** after staking |
| Stake counts toward route rank | **Immediately** once your wallet has checked the route, until it asks to unstake (your node does so on its own failed call) |

---

## Why your fetches buy route coins, and what you risk

* **$0 upfront, zero slashing:** There is no bond, no payout withholding and no fraud court. Downtime or a site redesign costs a route traffic and fees, never a slashed deposit.
* **Users become verifiers:** Turning part of each passed fetch into staked coins means the people relying on a route automatically back its rank while it works and pull their stake out of its rank if a future refetch fails. You never handle UNB manually.
* **Market risk:** Route coins and UNB can fall in price, and there is no promised return.

---

## What stays private on your machine

* **Network off:** Zero bytes leave `127.0.0.1`.
* **Network on:** Only scrubbed route templates (URLs, header shapes, schemas) share after proving themselves; you can keep any route or domain private in one click.
* **Secrets never enter recipes:** Passwords, cookies and tokens stay in your OS Keychain as local vault placeholders filled at HTTP call time, backed by pre-listing and post-fetch credential scans ([Security](../operating/security.md#credentials-never-reach-a-recipe)).

Next: [Install](install.md).
