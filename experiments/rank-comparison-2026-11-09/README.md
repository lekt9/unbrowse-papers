# Permanent-curve rank comparison

Research for graph node `quint.rank-comparison`, proposed in
[graph PR 6](https://github.com/unbrowse-ai/unbrowse-graph/pull/6). Existing design nodes remain unchanged.

This experiment compares the current combined rank with two collateral-only candidates under the same
no-graduation market. It changes no token parameters or production contracts.

`coins-source.qnt` is a frozen research input from the uncommitted core PR 540 worktree, based on commit
`0a026f0f241abb37ba7cc6e5e3bdbceb3674513e`. `source.sha256` pins the exact bytes, including that worktree's
uncommitted changes. It is not a second maintained protocol spec. `comparison.qnt` imports it and defines the
candidates and comparison scenarios. The trading actions still use that input's virtual-reserve formula and
real-reserve payout cap; this experiment does not test a replacement curve formula.

The baseline is `rank.score` as the input implements it. The aggregate candidate applies a reputation discount
to each share of one joint last-out collateral budget. The conservative candidate sums discounted incremental
last-out values, treating all other circulating coins, including other stakers' coins, as selling before each
wallet. It caps each allocation by the time-weighted price. This pessimistic allocation avoids assigning the
same reserve to several wallets. Neither candidate multiplies by market cap or recent holder payouts.

The conservative candidate's score is:

`sum_i min(TWAP * n_i, sale(N) - sale(N - n_i)) * w_i / (w_i + m)`

Here `N` is circulating supply, `n_i` is checked, aged stake, `sale` uses the input's cumulative pre-fee
liquidation quote, and `w_i` and `m` follow `rank.weight` and the input's mean-paid calculation. The actual code
uses the input's integer scales and rounding. These are proposed formulas, not adopted rules.

Seven deterministic scenarios currently pass:

| Scenario | Observation |
|---|---|
| No new holder payouts, otherwise identical state | Baseline goes from 2,211,412 to zero; conservative remains 1,285,725 |
| Break unknown to clients, holders retain stake | Conservative score remains unchanged |
| Positive-rank reachability | Both collateral candidates and baseline score positive |
| Zero-weight holder stakes its coins | Conservative stays 1,285,726; aggregate rises from 1,633,495 to 1,710,906 |
| Unstaked pump | Market cap rises from 6,824,734 to 61,603,257; conservative moves from 1,285,725 to 1,285,724 |
| Aggregate allocation's zero-weight effect | The preceding increase is reproducible, not a neutrality guarantee |
| Same world, split identities versus merged controller | Baseline rises from 1,758,907 to 2,147,884; conservative falls from 2,096,468 to 1,052,738 |

Scores have different meanings across formulas; compare changes within a formula. Values are internal model
units, not prices, coverage estimates or investor returns. The split case merges both stake and paid/reputation
weight while holding the underlying world and network mean fixed. It models a known controller for the test;
clients cannot generally identify common ownership.

The conservative candidate removes the demonstrated splitting bonus but favours concentrated ownership.
It therefore does not establish the desired combination of broad backing and Sybil resistance. The no-payout
scenario removes payment observations without changing elapsed time, because a longer wait would also expire
identity records. The result isolates payout scaling; it does not claim reputation lasts forever.

A pilot checked 1,000 random sequences of 25 steps with seed `0x1`, with no violation of the candidate reserve,
aggregate budget, identity-splitting, paid-failure exclusion and conservation invariants. The full run checked
10,000 sequences of 25 steps per seed (`0x1` and `0x2`), with no invariant violation. It took 170 and 96 seconds
respectively. `results.log` records the output. The seven deterministic scenarios passed in that run too. A simulation pass is bounded
evidence. The deterministic scenarios ensure the important rank states are reachable even if random sampling
misses them.

Run with Quint 0.33.1 and Node on PATH:

```sh
QUINT=/path/to/quint ./run.sh > results.log 2>&1
```

The local failure gate covers failures in the imported paid-call standing. Cached-call observations, route
selection, changing network averages, adoption economics, controller discovery, live ERC-8004 registry semantics,
and a USDC valuation of UNB remain outside this comparison. No economic ranking recommendation follows yet.

Quint Studio MCP currently exposes the original project's verification scripts as a component, not `coins.qnt`
as the route economy. The comparison uses the Quint CLI directly; its output is not a Studio-verified contract
model. Studio's rescan and existing fixes remain separate work.
