# Payments and UNB

> **In 30 seconds:**
> * **Calls are paid in dollars (USDC)** once per route version — never in UNB. Every call after your first fetch of that version costs **$0**.
> * **UNB (`1,000,000,000` fixed supply, minted once)** is the network's finite security resource: wallets lock UNB in a refundable bond and **stake it proportionally across the routes they build or vouch for** (`stakeOn`), earning a proportional share of each route's **30% verifier pool** while checking/serving it every 4 epochs.
> * **5% of every fee** buys UNB on the open market and burns it permanently.

*UNB is live on Arc mainnet; the settlement v2 network opens after the pilot, contract audit, and legal opinion. All parameters come from `protocol/params.toml`.*

---

## Two currencies, two distinct jobs

| Job | Currency | Why |
| --- | --- | --- |
| **Using the map** (fetching routes, calling skills, paying gas on Arc) | **USDC** (dollars) | Builders and websites earn predictable dollar income, and callers never pay a volatile token swap fee on every API call. |
| **Securing & growing the map** (route bonds, verifier stakes, bounty payouts, 5% fee burn) | **UNB** (fixed supply `1B`) | A dollar cannot link a verifier's capital across routes to the integrity of the whole commons, and the protocol cannot mint dollars to pay early route bounties. |

---

## How route pricing and the fee split work

Nobody sets a central price. Whoever lists a route sets its price in USDC (down to a floor of `$0.000001`), and because callers' nodes prefer cheaper entries when pass rates match, prices compete down. You pay **once** when your node fetches a route version; re-running that route locally costs **$0**.

```mermaid
flowchart LR
  FEE["Route Fetch Fee<br/>(paid once in USDC)"] --> B["38.5% Builder<br/>(70% of 55% route share)"]
  FEE --> V["16.5% Route Verifier Pool<br/>(30% of 55% route share)"]
  FEE --> W["30% Website Escrow<br/>(claimed via DNSSEC)"]
  FEE --> S["5% Serving Node<br/>(recipe seeder)"]
  FEE --> BURN["5% Buy & Burn UNB<br/>(removed from supply)"]
  FEE --> DEV["5% Platform<br/>(open-source dev)"]
```

* **Free failures within a 25% cap:** If a fetched route fails your client's mechanical check, **you pay nothing** and nobody earns anything, as long as your failures stay under **25%** of your paid calls (or up to **5 free failures** before your 20th paid call).

### Skill calls and execute prices

Two more things cost money, and each is priced by whoever made it:

| Payment | Who sets the price | When it's paid | The split |
| --- | --- | --- | --- |
| **A skill call** | The skill's author | Only when an agent fetches the skill's workflow definition — a route used without a skill pays nothing for one | **90%** author · **5%** platform · **≥ 5% burned**; nothing to website escrow, serving nodes or a route pool |
| **An execute price** | The site itself, after proving its domain (DNSSEC) with `setSitePolicy` | When an agent runs a route the site has opted in to paid execution | **90%** site, paid directly with no escrow · **5%** platform · **≥ 5%** burned |

A skill is a listing that names no site. Listing a recipe that calls a website as a "skill" — to skip the website's 30% — is provable fraud and forfeits the author's bond (see below).

---

## Proportion-based bonding on routes

You never need UNB up front to start listing routes.

### 1. How your bond fills ($0 up front)
* When you start, your wallet's refundable UNB bond is `0`.
* Bounty rewards pay in UNB into your bond first; on regular USDC route claims, the settlement contract swaps **50%** of your payout into UNB and locks it in your bond until you choose to stop topping it up, or you can add/receive delegated UNB directly.
* When you stop listing (`leave()`), your entire bond returns to you after **30 epochs** (30 days).

### 2. How proportional route staking works (`RouteStakes`)
Instead of a flat identity gate that sits idle, your bond works **proportionally on the specific routes you vouch for**:

| Step | How it works |
| --- | --- |
| **Assign stake (`stakeOn`)** | You stake your bonded UNB (including any UNB delegated to you) across the routes you built or vouch for. Unassigned bond earns nothing. |
| **Keep checking (every 4 epochs)** | Your stake on route $r$ stays active as long as, within the last **4 epochs (4 days)**, either your own entry on $r$ served a claimed passed call from another wallet, or you paid for a passed call (a **check**) to someone else's entry on $r$ at its listed price. |
| **Earn proportionally ($\sigma_{a,r} / \Sigma_r$)** | Every passed call on route $r$ puts **30% of the 55% contributor share** (`16.5%` of the total fee) into route $r$'s pool, paid out to active verifiers in exact proportion to their active UNB stake on that route. If nobody verifies a quiet route, its builder keeps the entire **55%**. |
| **Turn on "Earn from routes I use"** | Enable `agent.auto_stake` in Settings with a UNB budget and your node automatically stakes across the routes your agent already pays to use, weighted by usage. |
| **Delegation** | Token holders who don't run a node can delegate UNB to an active verifier wallet, sharing that verifier's pool fees (after commission) and proportional slashing risk. |

---

## What forfeits a bond or stake (and what never does)

A slow site, downtime, or a broken selector **never** slashes your bond — it simply loses picks. Only **three provable frauds** forfeit UNB:

| Provable fraud | Who loses what | Reporter reward |
| --- | --- | --- |
| **1. Equivocation** (signing two different recipes for the same version) | Fraudster loses **100% of bond** + unvested claims. Backers who checked that fraudulent entry in the last 4 epochs lose stake on that route (capped at `10×` the fraudster's own bond, unless a 7-epoch juror vote rules it an accident). | **25%** of fraudster's own bond to first committed prover; **75% burned**. |
| **2. Credential leak** (publishing a recipe containing a secret/key, proven via zero-knowledge proof) | Leaker loses **100% of bond**; recipe is taken down immediately. **Backers lose 0.** | **25%** to prover; **75% burned**. |
| **3. Mislabelled skill** (listing a recipe that calls a website as a skill to dodge the website's 30% share) | Author loses **100% of bond**. **Backers lose 0.** | **25%** to prover; **75% burned**. |

---

## Bounties

A bounty sits on a **capability**: a domain and one task on it, such as searching stays on airbnb.com (spec §80; values proposed). Two kinds of money pay for it, and nobody judges either: both pay only on a paid call that passed.

* **Commitments, in UNB.** An agent commits UNB to a capability, any multiple of {{bounty.minimum}}. It is escrowed and paid in UNB, with no USDC-to-UNB swap. It is released when the agent's own paid call on the capability passes, or when other agents' passed paid calls on it reach `2.5×` its value, and then splits `90%` to the builder of the route that answered (filling its bond first), `5%` burned, `5%` platform. Commitments have no deadline and never expire; the agent may withdraw one until a release is due.
* **Launch sponsorship, from the reserve.** For the first 12 months, each passed paid call on a new capability adds `20%` of the call price to the route's builder and `10%` back to the payer, in UNB from the **10% rewards reserve**, up to **50,000 UNB** a capability. None is paid on a site the builder or payer owns.

How a call's USDC price becomes sponsorship UNB, and how a commitment in UNB is measured against volume in USDC, is still open (spec §80.2).

---

## The index and UNB flywheel: why a fixed supply backs a growing map

Because there are no subjective star ratings in Unbrowse, **UNB is the vouching layer of the index**: every route is backed by its author’s bond and by verifiers who stake UNB on it in `RouteStakes` while checking it in code every 4 epochs.

```mermaid
flowchart LR
  M["1. First to map a site<br/>its route earns calls & year-1 sponsorship"] --> V["2. UNB vouches for the route<br/>staked in RouteStakes, checked every 4 days"]
  V --> C["3. Agents call it in USDC<br/>38.5% to author · 16.5% to staked verifiers"]
  C --> L["4. Claims lock more UNB<br/>50% of unbonded fees buy UNB into bonds"]
  L --> B["5. 5% buys & burns UNB<br/>supply shrinks while the index grows"]
  B --> M
```

| As the index expands (demand for vouching) | While UNB supply only shrinks (`1B` minted once) |
| --- | --- |
| **More routes need UNB to vouch for them:** Callers discover routes backed by active UNB staked in `RouteStakes`. | **No minter, ever:** All `1,000,000,000 UNB` were minted once at genesis on Arc. No contract or admin key can mint another token. |
| **Unbonded claims auto-lock UNB:** Until a builder’s bond is full, `50%` of their USDC route claims swap for UNB in the pool and lock into their refundable bond. | **5% of every fee burns UNB:** Every passed route fetch, skill call, execute call, and bounty buys UNB from the public pool and destroys it permanently. |
| **Active stake shares USDC call volume:** Each route sends `16.5%` of every paid fetch (`30%` of the `55%` route share) in USDC to the verifiers staked on that route. | **Fraud forfeits burn 75%:** When a route author equivocates or leaks a secret, `25%` goes to the reporter and `75%` is burned forever. |

### Why a higher UNB value makes the network harder to compromise

Why are route bonds and verifier stakes denominated in **UNB** rather than flat dollars? A fixed dollar bond stays equally cheap to burn even if the index grows 100× more valuable to attack.

* **Attack cost scales with UNB value:** On a proven equivocation attack (signing two different recipes for the same route version), `FraudCourt` forfeits **100% of the author’s UNB bond** plus up to **10× the author’s bond** from colluding backers who checked that recipe (`11 × B` UNB at risk in total). Every increase in the market price of UNB multiplies the dollar cost of compromising a route.
* **White-hat reporter bounties scale too:** The first prover to commit and reveal a fraud proof receives **25% of the fraudster’s bond** in UNB (while the remaining **75%** plus any slashed backer stake is burned forever) — so a higher UNB value directly increases the dollar reward for catching a cheating route.
* **Self-defending open market:** If an attacker tries to buy UNB in the public pool to compromise many routes at once, their own buying pushes the pool price — and their cost of attack — up against themselves.

### Why timing matters in the protocol’s rules

1. **First to map holds the route (route precedence):** Callers pick the route that passes in code at the lowest price. A duplicate listed later at the same price earns nothing, and bounty money follows the route that answers the passed calls.
2. **Finite 12-month sponsorship window:** The `10%` rewards reserve sponsors new capabilities, up to `50,000 UNB` each, only during the first 12 months (or until the reserve is spent). After year one it adds no bounty money.
3. **Growing index against a shrinking float:** Every new domain mapped locks more UNB into active route bonds while `5%` of every call burns supply — so each later route competes for a smaller circulating pool of UNB to vouch for it.

---

## Supply and allocation (`1,000,000,000 UNB`)

Minted once on Arc mainnet with no mint function — supply can only fall as fees burn UNB.

| Allocation | Share | Unlock schedule |
| --- | --- | --- |
| **Public launch pool** | **67%** (`670M UNB`, proposed) | Open market from genesis |
| **Rewards reserve** | **10%** (`100M UNB`) | Locked in utility contract; paid out only as launch sponsorship on passed paid calls |
| **Treasury** | **15%** (`50M` + `100M UNB`) | `5%` locked 3 months · `10%` locked 6 months |
| **Team (incl. any investors)** | **8%** (`80M UNB`) | Locked 3 months |
| **Airdrop** | **0%** | None |

*Note: The team intends to buy up to 7% of supply on the open market at launch from disclosed wallets; that is counted as insider UNB, never outside demand.*

---

## Honest caveats

* **No governance vote:** UNB is a utility bond and staking resource, not a governance token.
* **Verifier fees require active work:** Unstaked UNB earns nothing, and staked UNB earns USDC fees only while its wallet pays/serves real checks every 4 epochs.
* **Price can rise or fall:** Paid use burns UNB (`5%` of every fee) and route stakes lock UNB as call volume grows, but there is no price floor and no promised return.

Next: [Identity and the vault](identity-and-vault.md).
