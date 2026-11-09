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

## Why the old "three captures" number moved

That figure was `identity cost ÷ income per captured call`, with two assumptions I did not state: that the attacker is the **lister** (so it takes the 1,925 cut as well) and that it holds **all** the stake (so it takes the whole 3,025 holders' part). Under those, income per call is 4,950 and an identity costing about one fee plus a registration repays in three calls. Drop either assumption and it changes: as a non-lister holding 51%, income per call is 1,542 and repayment takes seven. Raise the registration cost and it changes again. The ratio is a property of the role and the stake share, not of the design, which is why this model reports dollars and the curve instead.

## Limits

The incumbent's side is fixed rather than curved; one attacker, one competitor, three payers; the window is an expiry on the most recent payment rather than a rolling sum; UNB's price is a fixture, so every dollar figure scales with it. No claim about equilibrium.

## Run

```sh
QUINT=/path/to/quint sh check.sh
```
