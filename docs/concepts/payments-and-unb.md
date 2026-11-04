# Payments and UNB

> **In 30 seconds:**
> * **Calls are paid in dollars (USDC)** once per route version — never in UNB. Every call after your first fetch of that version costs **$0**.
> * **UNB (`1,000,000,000` fixed supply, minted once)** is the network's finite security resource: wallets lock UNB in a refundable bond and **stake it proportionally across the routes they build or vouch for** (`stakeOn`), earning a proportional share of each route's **30% verifier pool** once checked as a side effect of use or serving.
> * **5% of every fee** buys UNB on the open market and burns it permanently.

*UNB is live on Arc mainnet; the settlement v2 network opens after the pilot, contract audit, and legal opinion. All parameters come from `protocol/params.toml`.*

---

## Two currencies, two distinct jobs

| Job | Currency | Why |
| --- | --- | --- |
| **Using the map** (fetching routes, calling skills, paying gas on Arc) | **USDC** (dollars) | Builders and websites earn predictable dollar income, and callers never pay a volatile token swap fee on every API call. |
| **Securing & growing the map** (route bonds, verifier stakes, bounties, 5% fee burn) | **UNB** (fixed supply `1B`) | A dollar cannot link a verifier's capital across routes to the integrity of the whole commons, and a bounty has to become route stake when it pays out, which a dollar balance can't be. |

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
* Your bond is exactly the UNB you have staked on routes. There is no bond price, no opening price and no floor.
* Bounty UNB you earn as a builder is staked on the bounty's route; on every USDC route claim, the settlement contract swaps **50%** of your payout into UNB and stakes it on the routes that claim came from. You can also top up, or stake UNB delegated to you.
* Unstaking waits **30 epochs** (30 days); when you stop listing (`leave()`), your entire bond returns to you after that delay.
* A fake identity has no stake, so it earns nothing from route pools and backs nothing.

### 2. How proportional route staking works (`RouteStakes`)
Instead of a flat identity gate that sits idle, your bond works **proportionally on the specific routes you vouch for**:

| Step | How it works |
| --- | --- |
| **Stake (`stakeOn`)** | Withheld payouts and bounty UNB are staked for you on their routes; you stake top-ups and any UNB delegated to you across the routes you built or vouch for. UNB not staked on a route is not bond and earns nothing. |
| **Checked by use (no repeated check timer)** | Your stake on route $r$ activates once your entry on $r$ serves a claimed passed call from another wallet, or you pay for a passed call (a **check**) to someone else's entry on $r$ at its listed price. Constant checking comes from frequent and recent users who use the route and stake on it because it works. |
| **Earn proportionally ($\sigma_{a,r} / \Sigma_r$)** | Every passed call on route $r$ puts **30% of the 55% contributor share** (`16.5%` of the total fee) into route $r$'s pool, paid out to active verifiers in exact proportion to their active UNB stake on that route. If nobody verifies a quiet route, its builder keeps the entire **55%**. |
| **Turn on "Earn from routes I use"** | Enable `agent.auto_stake` in Settings with a UNB budget and your node automatically stakes across the routes your agent already pays to use, weighted by usage. |
| **Delegation** | Token holders who don't run a node can delegate UNB to an active verifier wallet, sharing that verifier's pool fees (after commission) and proportional slashing risk. |

---

## What forfeits a bond or stake (and what never does)

A slow site, downtime, or a broken selector **never** slashes your bond — it simply loses picks. Only **three provable frauds** forfeit UNB:

| Provable fraud | Who loses what | Reporter reward |
| --- | --- | --- |
| **1. Equivocation** (signing two different recipes for the same version) | Fraudster loses **100% of bond** + unvested claims. Backers who checked that fraudulent entry through that entry lose stake on that route (capped at `10×` the fraudster's own bond, unless a 7-epoch juror vote rules it an accident). | **25%** of fraudster's own bond to first committed prover; **75% burned**. |
| **2. Credential leak** (publishing a recipe containing a secret/key, proven via zero-knowledge proof) | Leaker loses **100% of bond**; recipe is taken down immediately. **Backers lose 0.** | **25%** to prover; **75% burned**. |
| **3. Mislabelled skill** (listing a recipe that calls a website as a skill to dodge the website's 30% share) | Author loses **100% of bond**. **Backers lose 0.** | **25%** to prover; **75% burned**. |

---

## Bounties

A bounty is a **stake**: anyone holding UNB locks UNB on a route that doesn't exist yet, for an intent such as "index facebook" (any multiple of {{bounty.minimum}}). There is no posting fee and no deposit; the locked UNB is the cost. Bounties never expire, and there is no swap and no price feed.

* **No judge.** A builder *reports* its route against the bounty. The stake releases only on the poster's **own passed paid call** to the entry, paying at least the route's fee, whose **signed line names the stake and the report**. That one call is the release: signed by the key that makes it (the poster's wallet or an agent key it granted), with no separate approval step. A call that names no stake releases nothing, and a declined report can never be named. Nobody else's calls count, so faking calls gains nothing.
* **On release:** `bounty.builder_share` of the stake (**50%**) goes to the builder, filling its bond first. Out of that part, **5%** of the stake is burned and **5%** goes to the platform, so the builder nets **40%**. The rest **stays staked on the route in the poster's name** in `RouteStakes` and earns from the route's pool like any stake.
* **Withdrawing** waits the normal unstake period (30 epochs); a release that falls due inside it still pays.
* **If the route fails later,** the poster's remaining stake moves to the next builder's route the poster verifies by a named call, and that builder gets 50% of what remains, on the same terms. The builder and route that failed are never paid again on that stake, and reports from before the reopen are void.
* **Answer or lose it:** after a report the poster has `bounty.respond_window` (**30 epochs**, the same as the unstake period) to release by a named call or decline. Declining is free and public, one call declines every report on the stake, and a builder holds at most one live report per stake; **silence burns the whole stake**, though reports filed after a withdrawal request never do, so a poster can't stiff a builder by staying quiet, and junk reports can't burn a poster who declines them.
* **A verified builder's later fraud** costs the builder its bond and vesting bounty UNB; the poster's stake on the route does not burn.
* **Self-dealing never pays:** a poster that builds and verifies its own bounty only moves its own UNB and loses the burn and platform shares. There is no reserve pool, match or top-up to drain.

There is no protocol or reserve bounty pool. The founder posts bounty from its own UNB (for example on the most-used sites) on the same terms as anyone, and its wallet may hold bounty stakes across many routes; that is disclosed.

---

## The index and UNB flywheel: why a fixed supply backs a growing map

Because there are no subjective star ratings in Unbrowse, **UNB is the vouching layer of the index**: every route is backed by its author’s bond and by verifiers who stake UNB on it in `RouteStakes` checked in code as a side effect of use.

```mermaid
flowchart LR
  M["1. A holder stakes a bounty on a missing site<br/>the builder whose route the poster verifies is paid"] --> V["2. UNB vouches for the route<br/>staked in RouteStakes, checked by organic use"]
  V --> C["3. Agents call it in USDC<br/>38.5% to author · 16.5% to staked verifiers"]
  C --> L["4. Claims lock more UNB<br/>50% of each claim buys UNB staked on its route"]
  L --> B["5. 5% buys & burns UNB<br/>supply shrinks while the index grows"]
  B --> M
```

| As the index expands (demand for vouching) | While UNB supply only shrinks (`1B` minted once) |
| --- | --- |
| **More routes need UNB to vouch for them:** Callers discover routes backed by active UNB staked in `RouteStakes`. | **No minter, ever:** All `1,000,000,000 UNB` were minted once at genesis on Arc. No contract or admin key can mint another token. |
| **Claims auto-stake UNB:** `50%` of every USDC route claim a builder makes swaps for UNB in the pool and is staked on the claim's routes, in its refundable bond. | **5% of every fee burns UNB:** Every passed route fetch, skill call and execute call buys UNB (and 5% of every bounty release is burned) from the public pool and destroys it permanently. |
| **Active stake shares USDC call volume:** Each route sends `16.5%` of every paid fetch (`30%` of the `55%` route share) in USDC to the verifiers staked on that route. | **Fraud forfeits burn 75%:** When a route author equivocates or leaks a secret, `25%` goes to the reporter and `75%` is burned forever. |

### Why a higher UNB value makes the network harder to compromise

Why are route bonds and verifier stakes denominated in **UNB** rather than flat dollars? A fixed dollar bond stays equally cheap to burn even if the index grows 100× more valuable to attack.

* **Attack cost scales with UNB value:** On a proven equivocation attack (signing two different recipes for the same route version), `FraudCourt` forfeits **100% of the author’s UNB bond** plus up to **10× the author’s bond** from colluding backers who checked that recipe (`11 × B` UNB at risk in total). Every increase in the market price of UNB multiplies the dollar cost of compromising a route.
* **White-hat reporter bounties scale too:** The first prover to commit and reveal a fraud proof receives **25% of the fraudster’s bond** in UNB (while the remaining **75%** plus any slashed backer stake is burned forever) — so a higher UNB value directly increases the dollar reward for catching a cheating route.
* **Self-defending open market:** If an attacker tries to buy UNB in the public pool to compromise many routes at once, their own buying pushes the pool price — and their cost of attack — up against themselves.

### Why timing matters in the protocol’s rules

1. **First to map holds the route (route precedence):** Callers pick the route that passes in code at the lowest price. A duplicate listed later at the same price earns nothing, and a bounty pays only the route its poster verifies by its own call.
2. **No reserve bounty window:** The `10%` rewards reserve pays no bounties and no matches. Bounties are holders' own UNB, so nothing runs out; what the reserve does besides listing roots is open.
3. **Growing index against a shrinking float:** Every new domain mapped locks more UNB into active route bonds while `5%` of every call burns supply — so each later route competes for a smaller circulating pool of UNB to vouch for it.

---

## Supply and allocation (`1,000,000,000 UNB`)

Minted once on Arc mainnet with no mint function — supply can only fall as fees burn UNB.

| Allocation | Share | Unlock schedule |
| --- | --- | --- |
| **Public launch pool** | **67%** (`670M UNB`, proposed) | Open market from genesis |
| **Rewards reserve** | **10%** (`100M UNB`) | Locked in utility contract; posts listing roots, pays no bounty; remaining role open |
| **Treasury** | **15%** (`50M` + `100M UNB`) | `5%` locked 3 months · `10%` locked 6 months |
| **Team (incl. any investors)** | **8%** (`80M UNB`) | Locked 3 months |
| **Airdrop** | **0%** | None |

*Note: The team intends to buy up to 7% of supply on the open market at launch from disclosed wallets; that is counted as insider UNB, never outside demand.*

---

## Honest caveats

* **No governance vote:** UNB is a utility bond and staking resource, not a governance token.
* **Verifier fees require active work:** Unstaked UNB earns nothing, and staked UNB earns USDC fees only once its wallet checks or serves the route as a side effect of use.
* **Price can rise or fall:** Paid use burns UNB (`5%` of every fee) and route stakes lock UNB as call volume grows, but there is no price floor and no promised return.

Next: [Identity and the vault](identity-and-vault.md).
