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

A capture's income is bounded by the site's demand, not by its stake. `demandfacts.qnt` assumes the strongest case for the attacker — it wins **every** pick, so every agent that needs the site pays it once — and asks how many agents that takes.

| UNB price | Agents needed | Versions of a 200-agent site |
|---|---|---|
| $0.001 | 51 | 1 |
| $0.10 | 1,369 | **7** |
| $1.00 | 13,686 | **69** |

A single version of a two-hundred-agent site is not enough at ten cents a UNB (200 < 1,369). It repays only after **seven versions** of the route — seven site changes, each re-paying every agent, roughly 630 epochs at 90 epochs a version. At a dollar a UNB it takes 69 versions.

So the last parameter is now tied down: the attack is not "buy 51% and collect", it is "hold the top rank of a site while that site changes seven times". That is a multi-year position against a moving target, and the version changes are exactly when a competing route can appear.

Caveat: the model assumes the attacker keeps the top rank through every version, which is the best case for it. Losing the top for one version removes that version's payers entirely.


## The version boundary, and who arrives

The seven-version plan assumes nobody contests it. `compete.qnt` puts a rival at each boundary.

| Rival outranks from | Payers by then | Repays at $0.10? |
|---|---|---|
| after version 1 | 200 | **no** |
| after version 3 | 600 | **no** |
| after version 6 | 1,200 | **no** |
| after version 7 | 1,400 | yes |

Every boundary before the seventh ends the plan: the capture needs **all seven** versions uncontested. Even where the demand only splits rather than transfers — 200 + six halves — it does not repay (800 < 1,369), and after a rival takes the top the incumbent keeps only the 5% exploration share, which does not close the gap either.

And the symmetry is arithmetic, not a guess: `worthDoingAt` uses the same break-even for the incumbent and for a rival, so **the route worth capturing is the route worth contesting**. A capture plan that needs seven quiet versions is a plan for a site nobody else wants.

Caveat: the model cannot show that a rival *will* appear. It shows that if one does before the seventh boundary, the capture fails — so the attack's viability rests entirely on an uncontested sequence the attacker does not control.

## Why the old "three captures" number moved

That figure was `identity cost ÷ income per captured call`, with two assumptions I did not state: that the attacker is the **lister** (so it takes the 1,925 cut as well) and that it holds **all** the stake (so it takes the whole 3,025 holders' part). Under those, income per call is 4,950 and an identity costing about one fee plus a registration repays in three calls. Drop either assumption and it changes: as a non-lister holding 51%, income per call is 1,542 and repayment takes seven. Raise the registration cost and it changes again. The ratio is a property of the role and the stake share, not of the design, which is why this model reports dollars and the curve instead.

## Limits

The incumbent's side is fixed rather than curved; one attacker, one competitor, three payers; the window is an expiry on the most recent payment rather than a rolling sum; UNB's price is a fixture, so every dollar figure scales with it. No claim about equilibrium.

## Run

```sh
QUINT=/path/to/quint sh check.sh
```
