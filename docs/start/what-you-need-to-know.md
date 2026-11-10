# What you need to know

> **In 30 seconds:** Read this before your node joins the network. It covers what Unbrowse costs, who pays gas, how long withdrawals take, what the route coins your fetches buy do, and what stays private on your machine.

---

## The user journey

You take each step only when you want to. Blue boxes move money on Arc; grey boxes are completely free and off-chain.

```mermaid
flowchart LR
  A[1. Install] --> C[2. Your node's own wallet<br/>no account · no sign-in]
  A -.-> B[Optional: stay local<br/>network off · 100% on your machine]
  C --> D[Add USDC on Arc]
  D --> E[Fetch peers' routes<br/>pay once per version]
  C --> F[Your routes list by default<br/>0 gas · free]
  E --> I[Each passed fetch buys<br/>the route's coin, staked for you]
  I --> G[Staked coins earn USDC<br/>from later fetches]
  G --> H[Withdraw USDC]
  classDef money fill:#e3ebfa,stroke:#1d4fa8,color:#1d4fa8;
  class D,E,G,H,I money;
```

| Step | What you do | Cost | Who pays gas |
|---|---|---|---|
| **Join the network** | Nothing: the node uses its own Arc wallet (`ERC-8004` identity) | **$0** | Your node, once (~a few cents of USDC on Arc) |
| **Stay local (optional)** | Switch the peer network off; browse & call your own routes on `127.0.0.1` | **$0** | No transactions |
| **Add USDC** | Deposit USDC on Arc (also used as Arc's native gas) | Your chosen deposit | You (a fraction of a cent in USDC) |
| **Call a peer's route** | Paid once per route version; every call after is **$0**. The fee also buys the route's coin for you, staked | Set by the contributor (your node's default cap: `$0.05` / fetch) | Batch-claimed on chain |
| **List your routes** | Listed by default once the node is on the network; you earn as a staker of a route's coin | **$0 up front** | **0 gas to list** (signed off-chain; root poster batches hourly) |
| **Buy, stake or sell more coins** | Only when you ask | Your choice | You, in USDC |
| **Get paid & withdraw** | Claim staked coins' USDC earnings whenever you choose | **$0 fee** | Your node, a fraction of a cent in USDC, or the payer's backstop claim for a line, at **$0 to you** |

---

## Where every route fee goes

Every passed route fetch splits its USDC price automatically in the settlement contract:

| Share | Goes to |
|---|---|
| **65%** | **The route:** each coin of its fixed supply earns the same part. Coins staked and checked before this epoch are paid in USDC; the part of every other coin buys the route's coin for you, staked in your name. Until the route has a coin, its credited lister is paid this share. |
| **30%** | **The website** whose API the route calls, held in escrow until it proves its domain. |
| **5%** | **Bought as UNB and burned** permanently. |

The node that served the recipe and the platform take no share.

* **Failed calls are free (up to 25%):** If a route fails your client's check, you pay nothing as long as your failures stay within `25%` of your paid calls (or up to `5` free failures before your 20th paid call).
* **Nothing else is charged:** search is free, running a route is free, and there are no skill fees or execute prices.

---

## How long withdrawals & unstaking take

| Action | Wait |
|---|---|
| Withdraw unused USDC deposit | **2 days** after request, after the lines claimed against it in that time |
| Unstake a route coin | **The exit delay you chose** when staking (**24 hours** by default), earning nothing meanwhile |
| Stake starts earning | **From the next epoch** after it is staked |
| Stake counts in rank | **Once your wallet has checked the route** (one passed paid call, or your listing served one) and while your own latest call on it passed |

---

## Route coins: what your fetches buy

* **$0 up front:** There is no bond. Listing is free and locks nothing.
* **Bought as you use:** Each passed fetch buys the route's coin with the part of the fee earlier stakers aren't paid, and stakes it for you. You never handle UNB, and your node buys, stakes or sells more only when you ask.
* **Earned by stake:** Staked, checked coins earn their part of every later fee on that route in USDC. A lister earns the same way, as a staker of its own coin; there is no lister cut.
* **Nothing is forfeited:** Downtime, slow responses, or a site changing its HTML cost a route picks and fees. A coin can lose its price, and there is no promised return.

---

## No fraud penalties

There is no fraud court and no slashing. A broken route loses rank as its users' calls fail, and a better route replaces it as a new entry with its own coin. Credentials never reach a recipe: your node refuses to list one that holds a secret, and every fetcher refuses to run, keep, seed or pay for one (see [Security](../operating/security.md#credentials-never-reach-a-recipe)).

---

## What stays private vs. what is shared

* **With the network off:** Nothing leaves your machine.
* **On the network:** Public route recipes (URL templates + header shapes) are shared by default after passing 3 days or 5 times; you can mark any route or domain private.
* **Logins & cookies never leave your machine:** Your node strips credentials into `{{vault}}` placeholders before listing and fills them locally from your OS Keychain at call time.

Next: [Install](install.md).
