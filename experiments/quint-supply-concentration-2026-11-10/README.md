# Supply concentration, in Quint

Experimental support for graph nodes `research.supply-concentration` and `attack.supply-majority`. No production rule or token number changes.

## What is modelled

`supply.qnt` reduces `rank.score` to the term that decides the question. With every route coin at the same supply, price and recent payouts, `S = √(Q·M)·p/(p+m_p)` orders exactly as `Q`, and

```
Q = (Σ_i √(v_i·w_i/(w_i+m)))²   orders as   Σ_i √(v_i·w_i/(w_i+m))
```

`v` is an identity's share of a route's coin supply in bps, `w` its paid-record weight in bps, `m` the network mean (5,000 bps here). The model also carries the coalition's UNB balance, the burn, and per-route stakes, so two other claims are checkable: a holder that never sells gains share from every burn, and capital that is not staked ranks nothing.

Fixtures: the coalition has weight 10,000; a comparison crowd is 49 holders sharing the remaining supply at one percent each with weight 500. Those are hypothetical; the model's output is ordinal, not a price.

## Results

Ten tests pass (`quint test supply.qnt --main=tests`). Numbers come from a `quint run` of module `numbers`, not from a script.

| Comparison | Coalition rank minus the crowd |
|---|---|
| 51% as **one** wallet, against 49 holders with paid records | **−8,919** (loses) |
| 51% as one wallet, against 49 holders with **no** paid record | **+5,830** (wins) |
| 51% as one wallet, against 200 weighted holders | −23,570 (loses harder) |

So the breadth term does what it was written to do: a single whale is beaten by dispersed holders who have used routes.

| Coalition share | Equal identities needed to take the top rank from 49 weighted holders |
|---|---|
| 51% | **7** |
| 40% | **10** |
| 20% | **27** |
| 5% | never, by splitting (0) |

Splitting is monotonically profitable: `Σ √((v/k)·w/(w+m))` grows as `√k`, so beyond the threshold more wallets only help. Each additional identity needs a paid record — one fetched line on someone else's route — and its share of the stake.

**The finding.** The identity term is a real defence against concentration in a single wallet, and a weak one against concentration with a handful of wallets: a majority needs about **seven** paid identities, and a fifth of the supply needs about **twenty-seven**. At one cheap line per identity, the penalty is not a barrier. So "the majority wins, given a few wallets" is the accurate form, and the mechanism that was supposed to prevent it costs a few dollars to step around.

## Not modelled

Curve impact, price, payouts, time-weighted collateral, the burn's effect on the coalition's own share over a horizon, and the cost of the paid records themselves. The route-count figure (`routesHeld`) is linear in capital and inverse in route value, and its absolute value is an artefact of the 1,000 UNB route value assumed in `report`; only the scaling is meaningful.

Empirical inputs are still MISSING: what a paid record costs, what a route's coin is worth, and how many identities a real buyer would create.

## Run

```sh
QUINT=/path/to/quint
$QUINT typecheck supply.qnt
$QUINT test supply.qnt --main=tests --seed=0x1
$QUINT run supply.qnt --main=numbers --step=stay --invariant=holds --max-steps=0 --mbt --out-itf=report.itf.json
```
