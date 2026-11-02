# Dibs bounty model (2 Nov 2026)

Models the bounty rules of spec §80, adopted by the owner on 2 November 2026 (`protocol/spec/08-bounties.md` R8.1 to R8.30): a bounty is a dibs stake in UNB that releases only on the poster's own passed paid call; the builder gets `bounty.builder_share` (50%) with the burn (5%) and platform (5%) shares taken from it; the rest stays staked on the route in the poster's name; silence on a report past `bounty.respond_window` (30 epochs) burns the whole stake; a failed route's remaining stake moves to the next route the poster verifies, whose builder gets 50% of what remains.

It replaces, for bounties, `sim/launch-2026-10-27/`, whose reserve-paid, founder-judged bounties and match §80 retired.

**Status:** modelled. The rules fix every number here; nothing is measured and nothing forecasts behaviour or price. How much a poster's public record of declines deters it from declining working routes is UNMEASURED.

## Run

```
python3 -I sim/dibs-2026-11-02/run.py     # ~0.3 s, standard library, reads protocol/params.toml; writes results.md; prints DIBS_SIM_PASSED
```

Seeded (20261102) for the random-stake check; everything else is closed form.

## What it checks

1. 200,000 random stakes: release conserves the stake (builder net + burn + platform + left = stake) and agrees with the Lean definitions of `formal/UnbEconomy.lean` §12 (`dibsBurn`, `dibsPlatform`). Result: 0 failures, 0 mismatches.
2. One 20,000 UNB release at the adopted 50% and at the 20% option: a self-dealing poster gets back 90% (95% if it also owns the platform), never 100% or more (`Unb.dibs_self_dealing_loses`).
3. The respond window: a decline burns nothing, silence burns all (`Unb.dibs_only_silence_burns`).
4. Six successive releases after route failures: each conserves the stake (`Unb.dibs_rerelease_conserves`); at 50% the poster's stake halves per failed route.

Results: `results.md`. The calculator asks the same question as D1 (`python3 -I calc ask D1`).
