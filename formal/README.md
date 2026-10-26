# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the design in the whitepaper (`src/whitepaper.html`, Draft 51; the lean design of the archived spec §27) for **every** value of every input. Amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 68 theorems.

## What is proved

| Area | Theorem | Statement |
|---|---|---|
| Split | `split_conserves` | Contributor 60% + website 30% + holders 10% = price exactly; rounding never creates or loses a unit |
| | `holder_at_least_tenth`, `holder_pos`, `contrib_rounding` | Holders get at least 10%; rounding costs a contributor under one unit |
| Paying yourself | `wash_route_only` | Owning only the route: loses at least 40% |
| | `wash_real_site` | On a site you don't own: loses at least the website's 30%, less under one unit of rounding |
| | `wash_own_site` | Owning the site but not the holders: loses the holders' share |
| | **`wash_own_everything`** | **Limit:** owning route, site and holders, paying yourself is free. It only boosts routes on your own domain |
| | `wash_rounds_real_site` | On a real site, every fake fetch priced at 4 units or more loses money. Below 4 units the site's 30% rounds to nothing |
| Direct claims | `claimOne_conserves`, `claimAll_conserves` | Each claim moves exactly what it pays out of what's claimable |
| | **`claims_bounded`** | However claims are made, in any order and repeated, total paid ≤ what passed and was signed for: no line paid twice |
| | `failed_lines_pay_nothing` | A failed line is never claimable |
| Claims against a deposit | `claimLine_conserves`, `claimLines_conserves` | Across running vouchers, each claim moves exactly what it pays out of the deposit |
| | **`claims_within_deposit`** | Whatever vouchers the payer signed, conflicting or not, payees together never receive more than the deposit |
| | `spent_line_pays_nothing`, `spent_stays_spent`, `spent_forever` | A line id once paid is never paid again, from whichever voucher it is presented |
| | `failed_signed_line_pays_nothing` | A failed line pays nothing, whatever else the payer signed |
| | **`covered_lines_paid_in_full`** | When the deposit covers what was signed as passed, every payee is paid in full. Caps reserved against the deposit make this hold for every voucher a holder accepts |
| Stake | `payout_ignores_stake` | A node's payout doesn't depend on its stake |
| | `listing_capacity`, `capacity_monotone` | With pledge P per listing, n listings exactly when n·P ≤ stake; more stake never lowers capacity |
| Pledges (§30) | `pledge_monotone_in_earnings` | The required pledge `max(floor, k·earnings)` never falls as earnings rise |
| | `split_never_lowers_pledge`, `split_two_never_lowers_pledge` | Splitting a route into any number of entries never lowers the total pledge: the parts owe at least what the whole owes |
| | `total_pledge_at_least_k_earnings`, `total_pledge_at_least_floor` | Locked value is at least k times total earnings, and at least the floor per entry: it grows with paid use, not only with the number of entries |
| | `withhold_conserves` | Under-staked: paid + withheld = the claim, exactly |
| | `withhold_pays_at_least_half` | The earner is paid at least half of every claim (2 × paid ≥ claim; the withheld half rounds down) |
| | `withhold_within_shortfall` | Withholding never pushes the pledge past the requirement, and an entry that already meets it is paid in full |
| Zero-stake start (Draft 50) | `withheld_le_claim`, `withheld_never_exceeds_claimed` | Over any sequence of claims, what is withheld never exceeds what was claimed, and paid + withheld = claimed exactly |
| | `pledge_is_withheld` | The pledge is exactly its start plus everything withheld from its own payouts; from zero, only what was withheld |
| | `zero_start_pays_half` | Over any sequence of claims, the earner is paid at least half of what it claimed |
| | `fill_closed_form`, `zero_start_within_requirement`, **`zero_start_reaches_requirement`** | The pledge is min(requirement, start + halves claimed): from zero it never passes the requirement and reaches it once the halves add up to it (about two months of steady earnings) |
| | `fee_from_payout_conserves` | A write fee comes out of the first claim batch: what is deducted is min(fee, payout), the rest waits for the next batch; nothing created or lost |
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows` | Over any sequence of payments, pledges, forfeits and cash-outs, total supply is constant, burns are permanent, circulating supply never grows |
| Onboarding | `funding_conserves`, `credit_farming_gains_nothing` | Credit-funded calls pay only holders; farming credits on your own routes and site earns nothing |
| | `issue_le_budget` | Sponsored writes, starter pledges and trial credits never exceed the epoch's budget |
| | **`credit_holder_take_le_budget`** | **Limit:** a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost` | Dollar cost moves with the token; a pool round trip keeps 99.0025% |
| Refund right (Draft 51) | `fresh_payer_pays_on_fetch`, `over_threshold_pays_on_fetch` | A payer under 20 paid lines, or above the failure threshold, pays every fee in full, and is still served |
| | `failed_line_pays_holders` | A failed line always pays the holders their share: failing is never free |
| | `passed_lines_keep_right` | Paying more passed lines never takes the right away |
| | **`refund_avoidance_bounded`** | While a payer holds the right, what it avoids is at most the threshold (25%) of the fees on its lines |
| Picks | `pick_ignores_stake` | The pick has no stake input; the Draft 49 demotion rule is gone |
| Treasury | `vest_zero_before_cliff`, `vest_le_total`, `vest_monotone`, `vest_full_at_end` | Nothing before the 12-month cliff, never backwards, never over the total, all vested at month 48 |
| | **`vest_ignores_volume`** | Paid volume changes nothing that vests |
| Reputation | `own_domain_never_counts`, `unclaimed_domain_never_counts`, `no_record_never_counts` | Reputation never counts from the contributor's own domain, an unclaimed domain, or a payer with no record |

## Monte Carlo

`sh formal/run_mc.sh` checks the proofs, then runs `UnbMonteCarlo.lean`. It draws 510,000 random scenarios (seed 2026), including 20,000 entries whose pledges fill from zero (T7), 20,000 payer records under the refund right (T8) and 20,000 vesting schedules (T9), runs them through the exact definitions above, and compares each with an independent reference written the way a contract would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. The market questions the proofs can't reach were simulated in `archive/sim/market_mc.py`; findings are in `archive/sim/RESULTS.md` and in the whitepaper's Annex E.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `archive/sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`archive/sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-26 (Draft 51):** red-team fixes as rules. 14 theorems added (section 10: refund right, stake out of picks, time vesting, reputation domains); Monte Carlo T8 and T9. 68 theorems, 510,000 scenarios, 0 mismatches.

- **2026-10-26 (Draft 50):** zero-stake start. Pledges start at zero and fill from payouts by the withheld half; 8 theorems added (section 4c) and Monte Carlo test T7. 54 theorems, 470,000 scenarios, 0 mismatches.

- **2026-10-20:** rebuilt for the lean design (spec §27). Removed with the mechanisms they modelled: the cost floor and reserve top-ups, the replay floor, the failed-call cap, verifier panels and splitting, delegation, the panel-weight cap, the earning cap. Added: direct claims from signed receipts (`claims_bounded`). Older theorems are in git history (commit 2ea9a69 and before).
