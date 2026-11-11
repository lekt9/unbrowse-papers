# Bounty model (2 Nov 2026)

*Records the design as of 2 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Models the bounty rules of spec §80, adopted by the owner on 2 November 2026, as amended by §84 on 3 November 2026 after the contracts audit (`protocol/spec/08-bounties.md` R8.1 to R8.31): a bounty is a stake in UNB that releases only by the poster's own counting call to the entry whose signed line names the stake and the report (no separate approval); the builder gets `bounty.builder_share` (50%) with the burn (5%) and platform (5%) shares taken from it; the rest stays staked on the route in the poster's name; silence on a report past `bounty.respond_window` (30 epochs) burns the whole stake; a failed route's remaining stake moves to the next route the poster verifies, whose builder gets 50% of what remains.

It replaces, for bounties, `sim/launch-2026-10-27/`, whose reserve-paid, founder-judged bounties and match §80 retired.

**Status:** modelled. The rules fix every number here; nothing is measured and nothing forecasts behaviour or price. How much a poster's public record of declines deters it from declining working routes is UNMEASURED.

## Run

```
python3 -I sim/bounty-2026-11-02/run.py     # ~0.3 s, standard library, reads protocol/params.toml; writes results.md; prints BOUNTY_SIM_PASSED
```

Seeded (20261102) for the random-stake check and (20261103) for the random event sequences; everything else is closed form.

## What it checks

1. 200,000 random stakes: release conserves the stake (builder net + burn + platform + left = stake) and agrees with the Lean definitions of `formal/UnbEconomy.lean` §12 (`bountyBurn`, `bountyPlatform`). Result: 0 failures, 0 mismatches.
2. One 20,000 UNB release at the adopted 50% and at the 20% option: a self-dealing poster gets back 90% (95% if it also owns the platform), never 100% or more (`Unb.bounty_self_dealing_loses`).
3. The respond window: a decline burns nothing, silence burns all (`Unb.bounty_only_silence_burns`).
4. Six successive releases after route failures: each conserves the stake (`Unb.bounty_rerelease_conserves`); at 50% the poster's stake halves per failed route.
5. Withdrawal and the window.
6. Audit B-1: one routine call against 10 declined reports released 10 stakes under §80 as written; under §84 calls naming no stake release 0, a line naming a declined report releases 0, and one named line releases exactly the one stake it names, whether the wallet or a granted agent key signed it (`Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`, `Unb.bounty_one_line_one_stake`, `Unb.bounty_declined_never_released`).
7. Audit B-2: the same builder churning reopen took 70% of the stake in 3 cycles before; after, 40% and no more (`Unb.bounty_reopened_pair_never_repaid`).
8. Audit B-3: N spam reports needed N declines before; after, one batch decline, and a report filed after a withdrawal request never burns (`Unb.bounty_batch_decline_clears`, `Unb.bounty_late_report_never_burns`).
9. Audit S-1: lines below `max(route fee, fees.smallest_unit)` never count (`Unb.bounty_dust_line_never_counts`).
10. Audit D-3: `correctCredit` refused after `listing.credit_final` (OPEN, candidate 14 epochs; `Unb.credit_final_after_window`).
11. 2,000 random event sequences through a state machine of the §84 rules, with lines that name nothing, the right report, another report or another stake: 890 releases, 0 invariant violations.

The audit: `audits/unbrowse-core-contracts-2026-11-02/REPORT.md` (B-1, B-2, B-3, S-1, D-3).

Results: `results.md`. The calculator asks the same question as D1 (`python3 -I calc ask D1`).
