# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the lean design (notes/unb-spec.md §27) with the economy decisions of 24 October 2026 (§31: split 60/30/5/5, no holder share, one entry bond per wallet, 4% pool fee) for **every** value of every input. Amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 50 theorems.

## What is proved

| Area | Theorem | Statement |
|---|---|---|
| Split | `split_conserves` | Contributor 60% + website 30% + platform 5% + burn 5% = price exactly; the burn takes the rounding remainder |
| | `burn_at_least_twentieth`, `burn_pos`, `contrib_rounding` | The burn is at least 5% and at least one unit of any price; rounding costs a contributor under one unit |
| | `call_split_conserves`, `call_burn_at_least_twentieth` | Skill calls and execute prices: 90% author or site + 5% platform + 5% burn = price |
| Paying yourself | `wash_route_only` | Owning only the route: loses at least 40% |
| | `wash_real_site` | On a site you don't own, even as the platform: loses at least 35% |
| | `wash_own_site` | Owning route and site: loses the platform share and the burn, at least 10% |
| | **`wash_own_everything`** | The platform owning route and site still loses the burn, at least 5% |
| | **`wash_never_free`**, `wash_repeated` | Whatever is owned, every fake fetch of one unit or more loses money. (Under 60/30/10, owning route, site and holders made it free; that limit is gone.) |
| Direct claims | `claimOne_conserves`, `claimAll_conserves` | Each claim moves exactly what it pays out of what's claimable |
| | **`claims_bounded`** | However claims are made, in any order and repeated, total paid ≤ what passed and was signed for: no line paid twice |
| | `failed_lines_pay_nothing` | A failed line is never claimable |
| Claims against a deposit | `claimLine_conserves`, `claimLines_conserves` | Across running vouchers, each claim moves exactly what it pays out of the deposit |
| | **`claims_within_deposit`** | Whatever vouchers the payer signed, conflicting or not, payees together never receive more than the deposit |
| | `spent_line_pays_nothing`, `spent_stays_spent`, `spent_forever` | A line id once paid is never paid again, from whichever voucher it is presented |
| | `failed_signed_line_pays_nothing` | A failed line pays nothing, whatever else the payer signed |
| | **`covered_lines_paid_in_full`** | When the deposit covers what was signed as passed, every payee is paid in full. Caps reserved against the deposit make this hold for every voucher a holder accepts |
| Entry bond (§31) | `payout_ignores_stake`, `capacity_ignores_stake` | Neither payout nor capacity takes stake as an input |
| | `capacity_monotone` | Capacity `k0 + γ·clean fees` never falls as clean fees rise |
| | `fraud_raises_pressure` | Each proven fraud adds join pressure (counted as 10 joins) |
| | `bond_at_least_floor`, `bond_up_when_busy`, `bond_down_when_quiet` | The bond price never goes under the floor, never falls in a busy epoch, never rises in a quiet one |
| | `vesting_conserves` | Every claim is vested or vesting, never both, never lost |
| | **`forfeit_spares_vested`**, `forfeit_takes_recent` | A fraud forfeit takes the bond and every unvested claim; vested earnings are never clawed back |
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows`, `pay_burns` | Over any sequence of payments, bonds, forfeits and cash-outs, total supply is constant, burns are permanent, circulating supply never grows; every paid call burns |
| Onboarding | `funding_conserves`, `credit_pays_nobody`, `credit_farming_gains_nothing` | A paid call splits exactly; a credit call pays no one, so farming credits earns nothing whatever roles the farmer holds |
| | `issue_le_budget` | Sponsored writes, partner bonds and trial credits never exceed the epoch's budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost`, `round_trip_cost_at_scale` | Dollar cost moves with the token; a pool round trip keeps at most 92.16% at the 4% fee, 94.09% at 3% |

## Monte Carlo

`sh formal/run_mc.sh` checks the proofs, then runs `UnbMonteCarlo.lean`. It draws 450,000 random scenarios (seed 2026), runs them through the exact definitions above, and compares each with an independent reference written the way a contract would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. The market questions the proofs can't reach are simulated in `sim/market_mc.py`; findings are in `sim/RESULTS.md`.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-24:** restated for the economy decisions of 24 October 2026 (spec §31). Split 60/30/5/5 with the burn taking the remainder; `holderShare`, `holder_at_least_tenth`, `holder_pos`, `wash_rounds_real_site` and `credit_holder_take_le_budget` removed with the holder share; per-entry pledge theorems (`reqPledge`, `pledge_monotone_in_earnings`, `split_*_never_lowers_pledge`, `total_pledge_*`, `withhold_*`, `listing_capacity`) replaced by entry-bond, capacity, vesting and forfeit theorems; pool fee 4%. `sim/market_mc.py` still models the 60/30/10 split and is not yet updated.
- **2026-10-20:** rebuilt for the lean design (spec §27). Removed with the mechanisms they modelled: the cost floor and reserve top-ups, the replay floor, the failed-call cap, verifier panels and splitting, delegation, the panel-weight cap, the earning cap. Added: direct claims from signed receipts (`claims_bounded`). Older theorems are in git history (commit 2ea9a69 and before).
