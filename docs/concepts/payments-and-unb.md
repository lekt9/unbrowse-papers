# Payments and UNB

> **In 30 seconds:**
> * **Agents pay in dollars (USDC)** once per route version, never in UNB. Every subsequent call to that cached version costs **$0**.
> * **Each distinct route body can launch its own coin** on a curve against UNB. When your fetch passes, the route's **65%** share pays verified prior stakers in USDC and uses the rest to buy and stake that route's coin for you automatically.
> * **30%** goes to escrow for the website whose API is called, and **5%** buys UNB on the open market and burns it.

*UNB is live on Arc mainnet. Route coins ship as a new immutable contract deployment that nodes adopt voluntarily (`protocol/spec/10-constitution.md`), opening publicly only after the closed pilot, contract audit and legal review (`protocol/spec/11-launch.md`). Normative rules live in `protocol/spec/04-fees.md` and `protocol/spec/06-route-coins.md`, with parameters in `protocol/params.toml`.*

---

## Why two currencies exist

Forcing developers to hold a volatile token just to let their agent read a web page adds needless friction. Unbrowse separates everyday API payments from route ownership and ranking:

| Job | Currency | Why |
| --- | --- | --- |
| **Using the map** (fetching route recipes, paying Arc gas) | **USDC** (dollars) | Predictable dollar costs for builders, dollar payouts for stakers and websites, and zero token handling for callers. |
| **Owning and ranking routes** (bonding curves, bounties, the 5% burn) | **UNB** (fixed `1B` supply) | Common reserve asset pricing every route coin's curve and collateral, funding bounties, and shrinking via fee burns. |

UNB trades freely in its public pool on Arc, and no contract rule relies on an external price oracle.

---

## Open pricing and the three-way fee split

Nobody sets a central price table. Whoever lists a route sets its USDC price down to `$0.000001`, and verified domain owners may set a minimum floor for routes on their site. Equivalent routes compete side by side on price, and your node never spends above your per-fetch cap (`$0.05` default) without asking. You pay **once** when fetching a new route version; re-running your cached copy against the website costs **$0**.

```mermaid
flowchart LR
  FEE["Route fetch fee<br/>(paid once in USDC)"] --> R["65% to the route<br/>pays verified prior stakers in USDC ·<br/>remainder buys & stakes its coin for you"]
  FEE --> W["30% website escrow<br/>(claimed by proving domain control)"]
  FEE --> BURN["5% buys & burns UNB<br/>(permanently removed from supply)"]
```

Neither the peer serving the bytes nor the platform takes a cut of route fees, keeping settlement clean with no side shares to game. Searching is free, executing cached routes is free, and there are no protocol execute tolls or skill fees.

* **Risk-free trials:** If a fetched route fails your client's mechanical check, **you pay $0** and nobody gets paid, however many of your fetches fail. The cost: a payer signs pass or fail itself, so one that marks working fetches failed gets answers unpaid, and nothing on chain stops it. Each server decides for itself whether to keep serving such a payer.

---

## How route coins work, and why

### One coin per byte-exact recipe

If one shared pool represented "the route for Site X", someone would have to judge who gets to overwrite it when the site changes. Instead, each byte-exact recipe (`entry`, named by its hash) can launch at most one standard ERC-20 coin with a fixed supply of **1,000,000,000** units. An identical copy shares the same hash and cannot open a duplicate coin; an updated recipe after a site redesign gets a new hash and competes on its own coin.

Listing is free and launches nothing on chain. A coin launches only when backed by a real UNB purchase from its credited lister; bounties never launch a coin. By default, once a listing is credited on chain, the lister's node launches its coin with **1%** of its UNB balance and stakes those coins (configurable down to 0; a wallet holding no UNB skips launching and receives the 65% route share in USDC directly). The whole supply sells on a constant-product bonding curve against UNB where price rises as coins are bought, rewarding early discovery. Curve trades pay **1%** in UNB to the platform, and buys during the opening **5 minutes** pay an extra anti-snipe tax decaying from **50%** to zero into the UNB burn. Coins never expire; the curve is the coin's permanent market.

### How one rule handles early discovery and mature cash yield

Rather than giving the original uploader a permanent cut even if they walk away, the entire **65%** route share follows a single symmetric ownership rule:

1. Every coin in the fixed `1,000,000,000` supply holds an equal claim on that **65%**.
2. Coins staked **before the current epoch** by wallets that verified the route receive their proportional share directly in liquid USDC.
3. The share belonging to every remaining coin (still unsold on the curve, held unstaked, or staked this epoch) swaps automatically into UNB, buys the route's coin, and stakes it in your name under your client's exit delay (**24 hours** default).

Early in a route's life, almost the entire supply sits unsold on the curve, so nearly all of each fetch buys coins, lifting the curve to reward early backers while turning early callers into staked owners. As more callers adopt the route and keep their bought coins staked, a growing fraction of each fee pays out directly in USDC cash flow. If an entry has not launched a coin yet, its credited lister receives the 65% in USDC directly.

### Staking, verification and exit

| Step | How it works |
| --- | --- |
| **Stake** | Staked coins start earning from the next epoch close; unstaked coins earn $0. |
| **Verify once by use** | Staked coins earn only after your wallet has checked the route via a real counterparty call (paying the listed price for a passed fetch served by another identity, or serving one paid by another identity). Self-paid calls never count, and your check never expires on a timer. |
| **Exit delay** | You choose your unstaking cooldown when staking (`24 hours` default). Unstaking pauses earnings for that duration before returning your coins, and longer delays earn higher weight in route ranking. |
| **Claim** | Accrued USDC sits waiting as Merkle claims you withdraw whenever you choose. |
| **Sell** | Exit anytime by selling back into the curve, which is the coin's permanent market. |

Outside the automatic coin purchase inside each passed fetch and the default 1% UNB opening buy on credited listings (0 turns it off), your node never buys, stakes or sells coins unless you explicitly ask.

---

## No bonds and no slashing

Listing requires $0 upfront, nothing is withheld from payouts into a bond, and no court or vote can forfeit your stake. A holder's sole risk is the route's coin losing market price and call volume if a better route replaces it. Credential leaks are prevented locally before publication rather than punished after the fact: see [Security](../operating/security.md#credentials-never-reach-a-recipe).

---

## Limit-order bounties for missing sites

Anyone needing an unmapped site or workflow can lock UNB in the bounty contract as a **limit order**:

* **Front-run protection:** The sponsor names the maximum UNB price per coin (fees and snipe tax included) it will pay. If someone pre-launches and pumps a curve ahead of the bounty, anything above the limit refuses to fill and stays with the sponsor.
* **Sponsor confirmation:** Once the credited lister has launched the route's coin (and its 5-minute snipe window has passed) and the sponsor's own paid call on the entry passes, confirming buys on the curve up to the limit and splits the bought coins **50%** to the credited lister and **50%** to the sponsor (both staked and verified).
* **Automatic release by use:** Every counting paid call on the site after posting releases bounty UNB up to **5%** of that call's USDC (matching the irreversible 5% burn share so wash callers can never profit). Unspent UNB, including the share of any entry without a launched coin at settlement, returns to the sponsor after the deadline.

Unbrowse's founder posts bounties from its own UNB under these exact rules, disclosing any resulting staked positions.

---

## Buy-and-burn, supply and allocation (`1,000,000,000 UNB`)

**5%** of every passed fetch fee swaps for UNB once per epoch through UNB's public pool and burns permanently, alongside early-launch snipe taxes. This is disclosed plainly as a fee-funded buyback rather than a price floor. Total supply was minted once at genesis on Arc mainnet with zero mint function, so supply can only shrink:

| Allocation | Share | Unlock schedule |
| --- | --- | --- |
| **Public launch pool** | **67%** (`670M UNB`, proposed) | Open market from genesis in UNB's public pool |
| **Rewards reserve** | **10%** (`100M UNB`) | Utility contract; will only repay listing-root gas, never bounties or yield |
| **Treasury** | **15%** (`50M` + `100M UNB`) | `5%` cliff-locked 3 months · `10%` cliff-locked 6 months |
| **Team (incl. investors)** | **8%** (`80M UNB`) | Cliff-locked 3 months |
| **Airdrop** | **0%** | None |

*Note: The team intends to buy up to 7% of supply on the open market at launch from disclosed wallets (insider holdings, never outside demand). Swaps in UNB's public pool pay its 4% swap fee once to Unbrowse to fund operations.*

---

## Honest trade-offs

* **Exit over token voting:** UNB carries no governance vote; rules change only via new contract deployments that users adopt by choice.
* **Locked capital can buy rank:** Removing Sybil-fragile identity weights means large locked stake can outrank a smaller route, though within-cap failed calls remain free for callers and pay $0 to the holder.
* **Well-funded copies compete openly:** Because a modified copy and a genuine fix after a site break look identical on chain, a heavily funded copy can out-earn backing an under-staked original.
* **Dormant holders slow decay:** Only failing paid calls and sales pull stake out of a broken route's rank.
* **Market risk:** Both UNB and route coins can fall in value with no promised return.

Next: [Identity and the vault](identity-and-vault.md).
