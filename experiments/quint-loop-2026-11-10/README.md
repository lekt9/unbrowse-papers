# The closed loop: curve, epochs, payers

Experimental: graph nodes `quint.loop`, `quint.supply-concentration`, `attack.supply-majority`. This is the model the two halves were missing: an attacker buys on a constant-product curve, splits into identities, clients pay the top route once each, the payout feeds the next rank, and payments expire after a window.

## What it now includes

- **Curve impact.** Buying `n` coins costs `n·ur/(cr−n)` on virtual reserves, plus a 1% trade fee each way — the shape of the Clank curve in `coins.qnt`.
- **Epochs.** A payment counts for a 3-epoch window and then stops, so a broken route's rank decays to zero and it loses the pick. This is `rank.paid-scale` made mechanical.
- **Pay-once.** Clients pay a route once. Revenue is capped at `PAYERS × holders' part`, because a second call by the same payer pays nobody.
- **Priced identities.** Seven identities cost `7 × (fee + registration)`.
- **The loop.** Rank → pick → payment → payout → rank. The attacker's earnings are its stake's share of the holders' part, not the lister cut, because it is not the lister.

## Results

Fixtures: 10,000 coins, the curve opening at 100 mUNB (0.1 UNB) a coin, UNB at $0.10, three payers, one call worth 0.01 USDC.

| Quantity | Value |
|---|---|
| Buying 51% (5,100 coins) | 1,040,816 mUNB = **$105.12** with the fee |
| Price after | 416 mUNB a coin, from 100 |
| Selling it back | **$103.04** |
| Round-trip loss | **$2.08** (the two 1% fees) |
| Seven identities | **$0.0735** |
| Income from three payers | **$0.0031** |
| Net after the round trip | **−$2.15** |
| Rank while paying | 3,071,992 (top, pick `r2`) |
| Rank one window after a break | 0 (pick `r1`) |

**The answer to "does capturing a route pay": no, not from fees.** Capturing 51% wins the rank and loses about 700 times what it earns. The dominant cost is the curve's round trip — 2% of the position — not the identities, which are 0.07% of it. Revenue is bounded by the number of payers times the holders' part, and at a cent a call that is fractions of a cent.

So the majority can take rank and cannot extract income with it. The only way the position profits is the coin appreciating, which needs a later buyer: that is speculation, not extraction, and it is exactly the dynamic that makes a coin crash.

The second result is the time one: a broken route keeps its rank for one window and then falls to zero without anyone selling, which is what `rank.paid-scale` claims and what neither earlier model could show.


## When, if ever, capture pays

The two sides are in different units, which is the whole point: the position is priced in UNB, the fee income is paid in USDC. So UNB's price moves the cost and leaves the income alone.

Fixtures: 5,100 coins (51%), a 1% trade fee each way, three payers, a call at 0.01 USDC, the attacker holding 51% of the stake and not being the lister, so **1,542 µUSDC ($0.0015) per payer**.

| UNB price | Cost to buy 51% | Round-trip cost | Payers needed to break even |
|---|---|---|---|
| $0.001 | $1.05 | $0.021 | **14** |
| $0.01 | $10.51 | $0.21 | **136** |
| $0.10 | $105.12 | $2.08 | **1,351** |
| $0.30 | $315.37 | $6.25 | **4,051** |
| $1.00 | $1,051.23 | $20.82 | **13,501** |

Break-even payers scale **linearly** with UNB's price, because the cost is in UNB and the income in USDC. At today's 0.01 USDC a call, capture would need about **1,350 distinct payers** at a ten-cent UNB, and about **13,500** at a dollar. Equivalently, three payers would cover it only if a call cost **$4.50** — 450 times the assumed fee.

So capture pays only where the coin is nearly worthless in dollars relative to the fee: at a tenth of a cent per UNB, fourteen payers do it, and then there is nothing worth capturing. That is the honest answer to "does the majority profit by capturing routes": not while UNB is worth anything, because the curve makes the position expensive in the currency the fees are *not* paid in.

Two caveats. Break-even payers is a *flow* measure: a route that 1,350 people pay once each over its life does pay, so a long-lived popular route is a different case from a fresh capture. And the position is recoverable, so the real cost is the round trip plus the opportunity cost of the capital, which the model does not charge.


## Holding it, not trading it

`hold.qnt` asks the question the round trip avoids: buy, keep earning as new payers arrive once each, pay the cost of the capital every epoch, then sell. Five new payers an epoch, a pool of 1,000 for the route's life, 10% a year on the capital.

The decision is marginal, and it splits the two units again: a day of arrivals brings **7,710 µUSDC** (`5 × 1,542`), while a day of capital on a $105 position costs **28,515 µUSDC**. So holding pays only while UNB is cheap enough that a day of capital is less than a day of arrivals.

| UNB price | Capital a day | Arrivals a day | Best hold | Profit |
|---|---|---|---|---|
| $0.001 | $0.0003 | $0.0077 | 200 epochs (pool) | **+$1.46** |
| $0.01 | $0.0029 | $0.0077 | profitable | **+$0.76** |
| $0.10 | $0.0285 | $0.0077 | 1 epoch (sell at once) | **−$2.10** |
| $1.00 | $0.2852 | $0.0077 | 1 epoch | **−$21.10** |

**The crossover is 28 µUSDC a mUNB, or $0.028 a UNB.** Above it, capital costs more per day than arrivals earn and the best hold is to exit immediately — capture is a pure loss. Below it, capture pays, but slowly: at a tenth of a cent a UNB, 200 epochs and 1,000 payers buy $1.46 on a $1.05 position, and the whole thing depends on remaining top-ranked for most of a year.

Lifetime payers needed for the best hold to break even: **51** at $0.001 a UNB, **1,369** at $0.10, **13,686** at $1.

So patient holding does not rescue capture while UNB trades above about three cents. It becomes viable only where the coin is nearly free in dollars, which is the same regime where there is nothing much to win.

Caveats: arrivals are a fixed rate with a fixed pool; the hurdle is 10% a year; the route must stay ranked first to keep receiving them; and a real hold also carries the risk that the site changes and the route stops paying.


## Where the payers come from

**A version lasts until the site changes.** There is no scheduled reset, so one coin serves the site for as long as its route works; per-entry matters only when the site itself changes. Payers are finite — each agent pays once — while capital is charged every epoch. That asymmetry decides the capture.

| | At $0.10 a UNB | At $0.001 |
|---|---|---|
| Income a day (5 arrivals) | $0.0077 | $0.0077 |
| Capital a day on $105 | **$0.0285** | $0.0003 |
| Margin | **−$0.0208** | +$0.0074 |
| 200-agent pool: income / cost / profit | $0.31 / $3.22 / **−$2.91** | $0.31 / $0.04 / **+$0.28** |
| Best hold | exit at once | drain the pool (40 epochs) |

**Site size cannot rescue it at ten cents.** Income saturates at the payer pool while capital accrues every epoch, so when the margin is negative the loss grows with every agent and every day. The model checks every site size from 1 to 2,000: all lose. The crossover is the same **$0.028 a UNB**.

**A rival doesn't need a boundary.** It lists another route for the site whenever it likes — a different entry, so a different coin. Payers who already paid the incumbent don't pay it (pay-once), so a rival takes only the payers that have not arrived. Where every epoch loses money, that only shortens the loss (−$2.29 instead of −$2.91 at $0.10). Where holding pays, it takes profit away (+$0.13 instead of +$0.28 at $0.001).

So a route coin is a bet on one version of a route lasting until the site changes, and the capture question reduces to two numbers: **what a payer pays per epoch against what the position costs per epoch.** That price ratio, not the size of the site, is what decides it.


## Paying for a licence instead of a call

An agent buys **at least one coin** to use a route. That is enforceable where a per-call fee is not: a server withholds the bytes until the caller holds a coin, and the purchase is on chain, so no client edit avoids it.

| Quantity | Value (fixture: 10,000 coins, 0.1 UNB at the open, UNB at $0.10) |
|---|---|
| Licence price at the open | 100 mUNB = $0.01 |
| Licence after 5,000 admitted | $0.02 |
| Licence after 9,000 | $0.10 |
| Average over the first 1,000 | **$0.0104** — about one call fee |
| 1,000 licences raise | **$10.49** |
| Majority (5,100 coins) costs | $104.08 |
| Gain with no adoption | **−$5.70** (capital only) |
| Gain after 1,000 admissions | **+$11.80** |
| Gain at full adoption (4,900 licences) | **+$161.39** |

Two results, and the second overturns what the fee models said.

**A licence is worth about one fee at this depth.** Revenue per agent is the curve's marginal price, which starts at the opening price and only rises as supply leaves the curve. So switching from a fee to a licence does not change the money unless the opening price or the curve depth is a deliberate choice — a token number.

**But the licence flips who profits.** With virtual reserves the round trip is free, so a majority bought at the open loses only its capital if nothing happens (−$5.70) and earns **+$11.80** on a thousand admissions, **+$161** at the most the remaining supply allows. The fee models had the attacker earning fractions of a cent because fees are 0.3% of a call; here every new agent's licence payment lifts the whole position. So under licences, being early on a route that gets adopted is very profitable — and being early on one that doesn't is a small loss.

That is the intended incentive, and it is also the rush you wanted to avoid. It is not manipulation: the gain needs real admissions, which the attacker cannot manufacture by holding more. But it means the design pays for being first rather than for the route working.

**The supply is the user ceiling.** One coin per agent means a coin's supply caps how many agents can ever be licensed; a party holding 51% leaves only 49% of the supply for everyone else. At 10,000 coins that is 4,900 users — so supply must be large relative to expected users, and `param.route_coin.supply` is not a cosmetic number.

Note: `licence.qnt` uses the fee-free curve quotes, so the round trip here is free; adding the 1% each way costs about 2% of the position.


## At scale: up to a hundred million agents

One licence per agent means the curve has to be deep enough for the population. `scale.qnt` reserves twice the population, so the price doubles over it and the average licence is 1.5 cents.

| Agents | Licence sales | Per agent | Majority cost | Majority gain |
|---|---|---|---|---|
| 1,000,000 | **$15,000** | $0.015 | $15,504 | $4,896 |
| 10,000,000 | **$150,000** | $0.015 | $155,040 | $48,960 |
| 100,000,000 | **$1,500,000** | $0.015 | $1,550,400 | **$489,600** |

Supply needed at a hundred million agents: **200,000,000 coins** — inside the 1e9 supply, so the fork's number is right and my 10,000 fixture was not.

Revenue is linear in agents because each buys once: a hundred million agents raise **$1.5M** in total, against the fee model's $20k a *month* at 100M calls a month. So the licence is roughly six years of the fee model's revenue, collected once — and it is the enforceable one.

The majority's $490k is not an attack: it is the curve's price doubling, which is what early entry earns. At 32% over however long it takes to reach a hundred million agents, that is about 6% a year over five years — under the 10% hurdle, so it is a bet on reaching scale rather than a free lunch. The lever that changes it is the curve's headroom: reserving twice the population doubles the price, reserving 1.2× multiplies it sixfold and makes the last licences expensive.

Caveat: the average price is the trapezoid over the curve, about 8% above the exact harmonic sum, so read $1.5M as ~$1.4M.


## If everyone competes on price

Each lister sets its own fee (R3.30) and payers take the cheaper route, so the best response is to undercut by one unit. `bertrand.qnt` runs that to its end.

| | At one cent | At the floor (0.000001) |
|---|---|---|
| 1,000 calls earn | $10.00 | **$0.001** |
| Holders' part | $3.03 | **$0.0003** |
| Coin worth (income capitalised at the hurdle) | $363 | **$0.036** |

Undercutting needs 9,999 rounds to take a cent to the floor, and nothing stops it there: the floor is the smallest USDC unit, so the last move is always available. Competition therefore takes the coin from **$363 to 3.6 cents**, a 10,000-fold collapse, and holders' income to a rounding error.

To hold a price above the floor, a route needs a premium of **10,000× the floor per call** — that is, the dearer route must be worth a cent per call more than the free one. Only differentiation does that: a higher pass rate, or being the only route that works for that page.

So the earlier numbers are the *exclusive* case, not the competitive one:

| | One route for the site | Many equivalent routes |
|---|---|---|
| Licence revenue at 100M agents | $1.5M | ≈ $0 |
| Coin value | meaningful | ≈ the unit floor |
| Staking income | real | zero |

That is the design's real economic fault line: revenue is a function of market power, not of usage. A competitor can always cut to zero, so the only stable prices are where a route has no substitute — and the design's whole point is that routes *do* have substitutes.

What could hold a price above the floor: a pass-rate difference that payers can see before paying and will pay for; a site only one lister can route (a sign-in, an unusual flow); or a licence that is worth more than its fee because it avoids the cost of browsing, which the papers price at about $0.126. Note that the third one is a *ceiling*, not a floor — it caps what a lister can charge, it does not stop undercutting.


## Who enforces the opacity? A client that shows the price

The 12.6× result rests on the payer not seeing the price before the pick. `defect.qnt` adds a client that shows it, and its users take the cheapest route.

| | Rank-sorting client | Price-sorting client |
|---|---|---|
| Pays per call | $0.126 | **$0.000001** |
| Saves per 1,000 calls | — | **$125.99** |

A user on the price-sorting client saves $125.99 an epoch — more than the *entire* revenue of a route priced at a cent ($10). So the migration is not marginal: at two percent of users an epoch, ninety percent have moved in **45 epochs**. Listers chase them downward and reach the floor in 1,260 epochs at a hundred units a step.

So the fee is only worth what a payer will bear while the payer cannot see it. Clients are open source and a client that sorts on price serves its own owner better, at 126,000 times less cost per call. Nothing in the contract can stop that, because the price is chosen at pick time on the client.

That leaves the licence as the only price that survives, and only because it is an asset: a licence bought cheap can be resold at the market's price, so undercutting a licence is arbitraged rather than passed on. The fee has no such floor.

## Why the old "three captures" number moved

That figure was `identity cost ÷ income per captured call`, with two assumptions I did not state: that the attacker is the **lister** (so it takes the 1,925 cut as well) and that it holds **all** the stake (so it takes the whole 3,025 holders' part). Under those, income per call is 4,950 and an identity costing about one fee plus a registration repays in three calls. Drop either assumption and it changes: as a non-lister holding 51%, income per call is 1,542 and repayment takes seven. Raise the registration cost and it changes again. The ratio is a property of the role and the stake share, not of the design, which is why this model reports dollars and the curve instead.

## Limits

The incumbent's side is fixed rather than curved; one attacker, one competitor, three payers; the window is an expiry on the most recent payment rather than a rolling sum; UNB's price is a fixture, so every dollar figure scales with it. No claim about equilibrium.

## Run

```sh
QUINT=/path/to/quint sh check.sh
```
