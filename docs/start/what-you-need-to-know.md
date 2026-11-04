# What you need to know

> **In 30 seconds:** Read this before your node joins the network. It covers what Unbrowse costs, who pays gas, how long withdrawals take, how your refundable UNB bond works, what counts as provable fraud, and what stays private on your machine.

---

## The user journey

You take each step only when you want to. Blue boxes move money on Arc; grey boxes are completely free and off-chain.

```mermaid
flowchart LR
  A[1. Install] --> C[2. Your node's own wallet<br/>no account · no sign-in]
  A -.-> B[Optional: stay local<br/>network off · 100% on your machine]
  C --> D[Add USDC on Arc]
  D --> E[Fetch peers' routes<br/>pay once per version]
  C --> F[Your routes list by default<br/>0 gas · earn USDC when used]
  F --> G[Earnings vest 14 days]
  G --> H[Withdraw USDC]
  E --> I[Optional: Verify routes you use<br/>stake UNB · earn 30% pool]
  I --> H
  classDef money fill:#e3ebfa,stroke:#1d4fa8,color:#1d4fa8;
  class D,E,G,H,I money;
```

| Step | What you do | Cost | Who pays gas |
|---|---|---|---|
| **Join the network** | Nothing: the node uses its own Arc wallet (`ERC-8004` identity) | **$0** | Your node, once (~a few cents of USDC on Arc) |
| **Stay local (optional)** | Switch the peer network off; browse & call your own routes on `127.0.0.1` | **$0** | No transactions |
| **Add USDC** | Deposit USDC on Arc (also used as Arc's native gas) | Your chosen deposit | You (a fraction of a cent in USDC) |
| **Call a peer's route** | Paid once per route version; every call after is **$0** | Set by contributor (default cap `$0.05` / fetch) | Batch-claimed on chain |
| **Earn from your routes** | Listed by default once the node is on the network | **$0 up front** | **0 gas to list** (signed off-chain; root poster batches hourly) |
| **Verify routes you use** | Optional toggle (`Earn from routes I use`) | Stakes UNB across routes you check | You, in USDC |
| **Get paid & withdraw** | Earnings vest 14 days, then go to your wallet | **$0 fee** | Your node, a fraction of a cent in USDC — or the payer's backstop claim, at **$0 to you** |

---

## Where every route fee goes

Every passed route fetch splits its USDC price automatically in the settlement contract:

| Share | Goes to |
|---|---|
| **55%** | **The route:** `70%` (`38.5%` of total) to the contributor entry that served it, and `30%` (`16.5%` of total) to the route's verifier pool (paid proportionally to active UNB stakers on that route). On an unverified route, the contributor keeps all **55%**. |
| **30%** | **The website** whose API the route calls, held in escrow until claimed via DNSSEC. |
| **5%** | **The serving node** that delivered the recipe bytes. |
| **5%** | **Bought as UNB and burned** permanently. |
| **5%** | **The platform** that builds the open-source node and contracts. |

* **Failed calls are free (up to 25%):** If a route fails your client's check, you pay nothing as long as your failures stay within `25%` of your paid calls (or up to `5` free failures before your 20th paid call).
* **Skill calls and execute prices:** A skill call is paid only when an agent fetches the skill's workflow definition (its author sets the price), and a site that has proved its domain may set an execute price for routes it opts in. Both split **90%** to the author or site, **5%** to the platform and **≥ 5%** to the burn — no escrow, serving or verifier shares.

---

## How long withdrawals & unbonding take

The delays give the network time to catch provable fraud before the backing funds leave:

| Action | Wait |
|---|---|
| Withdraw unused USDC deposit | **2 days** after request |
| Claimed USDC earnings vest | **14 days** after claim |
| Unbond UNB after you stop listing (`leave()`) | **30 days** |
| Move UNB stake off a route (`cool`) | **30 days** |
| Activate verifier stake on a route | **1 passed call or served use (ongoing checks come from frequent/recent users)** |

---

## Your refundable UNB bond & proportional route stake

* **$0 up front:** Your wallet's bond starts at `0 UNB` and is exactly the UNB you have staked on routes. It fills from bounty UNB, `50%` of every USDC payout (swapped into UNB and staked on the routes it came from), top-ups, or delegation. There is no bond price and no floor.
* **Proportional route staking:** You stake on routes you built or vouch for (`stakeOn`). Your stake on a route earns a proportional share ($\sigma_{a,r} / \Sigma_r$) of that route's **30% verifier pool** once you have checked or served it (with ongoing checks coming from frequent and recent users who stake as a side effect of use).
* **Only provable fraud forfeits it:** Downtime, slow responses, or a site changing its HTML **never** touch your bond — they only cost you picks and verifier fees.

---

## What counts as provable fraud (only 3 things)

1. **Equivocation:** Signing two different recipes for the same route version.
2. **Leaking a credential:** Publishing a recipe containing a secret or API key (proven via a zero-knowledge proof that never reveals the secret on chain; see [Security](../operating/security.md#leaked-credentials)).
3. **Mislabelling a website route as a skill:** Listing a recipe that calls a website as a skill (which would skip the website's 30% share).

Proven fraud forfeits the fraudster's bond (`25%` to the reporter, `75%` burned). Credential leaks and mislabelled skills penalise **only** the author, never verifiers.

---

## What stays private vs. what is shared

* **With the network off:** Nothing leaves your machine.
* **On the network:** Public route recipes (URL templates + header shapes) are shared by default after passing 3 days or 5 times; you can mark any route or domain private.
* **Logins & cookies never leave your machine:** Your node strips credentials into `{{vault}}` placeholders before listing and fills them locally from your OS Keychain at call time.

Next: [Install](install.md).
