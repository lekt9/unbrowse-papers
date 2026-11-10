# The route-coin release candidate

`coins.qnt` is a copy of the route-coin Quint spec in unbrowse-core (draft PR 540,
`unbrowse-settlement/spec/coins/coins.qnt`), kept here so this repo's gate runs its scenario tests. The spec's own
README in unbrowse-core is the write-up: its section "The design of 10 November" lists each of Lewis's decisions with
his words and the modelled results. The design itself is in unbrowse-graph (`quint.coins-rc` and the nodes it names).

`coins_current` is the design: the route's 65% of a paid line pays the stake that was there before it in USDC and
buys the entry's coin with the rest, staked for the payer; rank is `S = √(Q · M)` with no identity weight; a bounty is a
limit order; stakers choose their exit delay; UNB's price is a swap pool's; the pick follows rank with an exploration
share. `coins_before` is the design before the decisions of 10 November, and its 21 first-round scenarios still run.

Removed on 10 November because they were built on earlier rules (all in this branch's history): the comparison of five
rank forms (`candidates.qnt`), and the loop, pick, pump, rank-comparison, supply-concentration, reputation-grid and
scoped-endorsement models.

## Run it

```
sh experiments/run-quint.sh
```

It type-checks the spec and runs the scenario tests. The sampled invariants (random runs) stay with the spec's own
`check.sh` in unbrowse-core.
