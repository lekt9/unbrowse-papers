# Payments and UNB

> **In 30 seconds:**
> * **Calls are paid in dollars (USDC)** once per route version, never in UNB. Every call after your first fetch of that version costs **$0**.
> * **Each listed route body has its own coin**, traded against UNB. When your fetch passes, the route's **65%** pays the coins already staked on it and buys that route's coin for you with the rest, staked in your name.
> * **30%** goes to the website, and **5%** buys UNB on the open market and burns it.

*UNB is live on Arc mainnet. Route coins ship as a new deployment of the contracts that nodes move to by choice (`protocol/spec/10-constitution.md`), and the network opens to everyone only after the pilot, a contract audit and a legal opinion (`protocol/spec/11-launch.md`). The rules are in `protocol/spec/04-fees.md` and `protocol/spec/06-route-coins.md`; every number comes from `protocol/params.toml`.*

---

## Two currencies, two jobs

| Job | Currency | Why |
| --- | --- | --- |
| **Using the map** (fetching route recipes, paying gas on Arc) | **USDC** (dollars) | Contributors and websites are paid in dollars, and a payer never handles a token. |
| **Owning and ranking routes** (route coins, bounties, the 5% burn) | **UNB** (fixed supply `1B`) | Each route's coin trades against UNB, bounties are posted in UNB, and the burn destroys UNB. |

UNB trades at a market price in its public pool on Arc. No protocol rule reads a price feed.

---

## How route pricing and the fee split work

Nobody sets a central price. Whoever lists a route sets its price in USDC, down to USDC's smallest unit (`$0.000001`), and a site that has proved its domain may set a floor for its own routes. Entries that work equally well compete on price, and your node never pays more than its per-fetch maximum (`$0.05` by default). You pay **once** when your node fetches a route version; re-running that route locally costs **$0**.

```mermaid
flowchart LR
  FEE["Route fetch fee<br/>(paid once in USDC)"] --> R["65% the route<br/>pays its staked coins ·<br/>the rest buys its coin for you"]
  FEE --> W["30% website escrow<br/>(claimed by proving the domain)"]
  FEE --> BURN["5% buys & burns UNB<br/>(removed from supply)"]
```

The node that served the recipe and the platform take no share of a fee. Searching is free, running a route is free, and there are no skill fees or execute prices.

* **Free failures within a 25% cap:** If a fetched route fails your client's mechanical check, **you pay nothing** and nobody is paid, as long as your failures stay within **25%** of your paid calls over 30 epochs (at most **5 free failures** before your 20th paid call). Beyond the cap a failed call pays like a passed one.

---

## Route coins

### One coin per route body

An entry is one recipe body, named by its hash, and it may have one coin with a fixed supply of **1,000,000,000**. An exact copy is the same entry and can't launch a second coin; a changed body is a new entry with its own coin. Listing is free and launches nothing. A coin launches only with a buy: the lister's own, or a bounty's.

**78%** of the supply sells on a curve against UNB, and the price rises as coins are bought, so the earliest buyers pay least. Each curve trade pays **1%** of its UNB to the platform. A buy in the first **5 minutes** after launch also pays a snipe tax that starts at **50%** and falls to nothing, and the tax is burned. When the curve sells out, anyone may graduate the coin into a pool whose position is locked forever; whether graduation stays is open.

### What your fetch does

1. Your passed fetch pays the route's **65%** in USDC.
2. Every coin of the fixed supply earns the same part of it. Coins staked before this epoch, by a wallet that has checked the route, are paid their part in USDC.
3. The part of every other coin (unsold on the curve, held unstaked, or staked too recently) is swapped to UNB and buys the route's coin for you in the same transaction. You never handle UNB.
4. Those coins are staked for you with your client's exit delay (**24 hours** by default). You have just seen the route work, so your stake counts in its rank at once and earns from the next epoch.

There is no lister cut: the lister earns as a staker of its own coin, like anyone. If an entry has no coin yet, or the part is too small to buy, the credited lister is paid it so nothing is stranded. On a new route almost nothing is staked, so nearly all of a fetch buys; as more of the supply is staked, more is paid out.

### Staking, checks and exit

| Step | How it works |
| --- | --- |
| **Stake** | Coins earn only while staked, from the epoch after they were staked. Coins you hold unstaked earn nothing. |
| **Check** | Staked coins earn only once your wallet has checked the route: you paid its listed price for a passed call another identity served, or your own listing served a passed call another identity paid. The check is recorded once and never lapses. A call you pay to your own entry is never a check. |
| **Exit delay** | You name your exit delay when you stake. Unstaking takes that long, earning nothing, and a longer delay counts for more in rank (how much is open). |
| **Claim** | Earnings are USDC claims of your wallet, taken whenever you choose. |
| **Sell** | You exit by selling into the curve, or into the pool once the coin has graduated. Coins never expire. |

Beyond what a fetch buys, your node buys, stakes or sells a coin only when you ask.

---

## What you can lose

There is no bond, no slashing and no fraud court, and nothing can forfeit stake. A holder's only risk is the route's coin losing its price and its calls. A slow site, downtime or a changed page costs the route picks and fees. Credentials never reach a recipe in the first place: see [Security](../operating/security.md#credentials-never-reach-a-recipe).

---

## Bounties

A bounty is UNB posted by anyone who needs a route that doesn't exist yet, for a site or an intent, and held by the bounty contract.

* **A limit order:** the poster names the most it pays per coin, fees and tax included. A release buys only what fills at or under that price, and what doesn't fill stays the poster's. With no limit, it buys at market.
* **Release by confirmation:** once the poster's own paid call on an entry has passed and been claimed, the poster may confirm. The release launches the entry's coin with the bounty as its first buy, or buys on the curve if the coin already trades. **50%** of the coins bought go to the entry's credited lister and the rest to the poster, both staked and both checked.
* **Release by use:** every counted paid call on the site after posting, from any wallet, releases a share of the bounty to that entry, in proportion to the USDC it paid and at most **5%** of that USDC. That is the burn's share, which a faker who owns the site and the stake never gets back.
* **Deadline:** a bounty that approves no entry by its deadline goes back to the poster, and the poster takes back whatever nobody used.

There is no judge and no reserve bounty pool. The founder posts bounties from its own UNB on the same terms as anyone, and its wallet may hold the coins they bought across many routes; that is disclosed. How a bounty matches an entry's site is still open.

---

## Buy-and-burn

**5%** of every passed fee is swapped for UNB once an epoch through the public pool and burned, and the snipe tax burns too. The burn is a buyback funded from fees and is disclosed as one, not as a price support. Nobody is paid for holding UNB.

---

## Supply and allocation (`1,000,000,000 UNB`)

Minted once on Arc mainnet with no mint function: supply can only fall as fees burn UNB.

| Allocation | Share | Unlock schedule |
| --- | --- | --- |
| **Public launch pool** | **67%** (`670M UNB`, proposed) | Open market from genesis |
| **Rewards reserve** | **10%** (`100M UNB`) | Locked in utility contract; posts listing roots, pays no bounty; remaining role open |
| **Treasury** | **15%** (`50M` + `100M UNB`) | `5%` locked 3 months · `10%` locked 6 months |
| **Team (incl. any investors)** | **8%** (`80M UNB`) | Locked 3 months |
| **Airdrop** | **0%** | None |

*Note: The team intends to buy up to 7% of supply on the open market at launch from disclosed wallets; that is counted as insider UNB, never outside demand. Every UNB trade in the public pool pays its 4% fee, the trade tax, to Unbrowse.*

---

## Honest caveats

* **No governance vote:** UNB carries no vote. Rules change only by a new deployment that users choose to move to.
* **Rank can be bought by locking capital:** rank reads a coin's market and the stake behind it, so a holder with more capital can outrank a better route until its own calls fail or it sells.
* **A far larger copy can out-earn the original:** a copy of a working route launched with much more capital than its lister staked is accepted as competition.
* **A silent holder keeps a broken route ranked:** only failed calls and sales take stake out of rank.
* **Price can rise or fall:** there is no price floor and no promised return.

Next: [Identity and the vault](identity-and-vault.md).
