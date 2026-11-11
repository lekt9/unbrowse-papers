# Executable Quint specification of route coins

`coins.qnt` is the executable Quint specification of Unbrowse's route-coin contracts, bonding curves, limit-order bounties and `S = √(Q · M)` ranking (`quint.coins-rc` in `unbrowse-graph`, mirrored from `unbrowse-settlement/spec/coins/coins.qnt`). Keeping a verified copy in `experiments/` allows CI (`sh experiments/run-quint.sh`) to type-check the specification and run its deterministic scenario suite on every push.

Module `coins_current` models the chosen design:

- Every passed fetch splits **65%** to the route, **30%** to website escrow, and **5%** to the UNB burn.
- The route's 65% share pays coins staked *prior to the current epoch* by verified wallets pro rata in USDC, and swaps the remaining supply's share into UNB to buy and stake the entry's coin for the caller.
- Entries rank by `S = √(Q · M)` with linear last-out collateral `Q`, a 24-hour time-weighted price cap, holder-chosen exit delays, and zero per-identity reputation weights.
- Bounties operate as price-capped limit orders in UNB, releasing on sponsor confirmation (50/50 split) or organic paid use (capped at 5% of line USDC to match the burn).

Module `coins_before` preserves the pre-10-November candidate and its 21 regression scenarios; eight additional variant modules isolate single design choices (such as disabling graduation, keying coins by abstract route rather than byte hash, or retaining identity weights). Earlier exploratory models superseded by `quint.coins-rc` remain in git history.

## Running the suite

```sh
sh experiments/run-quint.sh                  # fast CI gate: typecheck + 147 deterministic scenario tests
SAMPLES=2000 STEPS=20 bash experiments/quint-coins-rc-2026-11-10/check.sh   # full random trace suite
```
