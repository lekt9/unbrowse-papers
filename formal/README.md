# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the lean design (notes/unb-spec.md §27) for **every** value of every input. Amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 46 theorems.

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
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows` | Over any sequence of payments, pledges, forfeits and cash-outs, total supply is constant, burns are permanent, circulating supply never grows |
| Onboarding | `funding_conserves`, `credit_farming_gains_nothing` | Credit-funded calls pay only holders; farming credits on your own routes and site earns nothing |
| | `issue_le_budget` | Sponsored writes, starter pledges and trial credits never exceed the epoch's budget |
| | **`credit_holder_take_le_budget`** | **Limit:** a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost` | Dollar cost moves with the token; a pool round trip keeps 99.0025% |

## Monte Carlo

`sh formal/run_mc.sh` checks the proofs, then runs `UnbMonteCarlo.lean`. It draws 450,000 random scenarios (seed 2026), runs them through the exact definitions above, and compares each with an independent reference written the way a contract would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. The market questions the proofs can't reach are simulated in `sim/market_mc.py`; findings are in `sim/RESULTS.md`.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-20:** rebuilt for the lean design (spec §27). Removed with the mechanisms they modelled: the cost floor and reserve top-ups, the replay floor, the failed-call cap, verifier panels and splitting, delegation, the panel-weight cap, the earning cap. Added: direct claims from signed receipts (`claims_bounded`). Older theorems are in git history (commit 2ea9a69 and before).

## Design optimality (`UnbDesign.lean`)

Which settings are best, not only what a setting guarantees (notes/design-variables.md §7). 19 theorems, checked by `sh formal/run_mc.sh`.

| Theorem | Statement |
|---|---|
| `minFee_meets`, `minFee_least` | ⌈target / t⌉ is the least fee per seat that makes t seats cost the target; every smaller fee misses (tight) |
| `gas_alone_secures` | If gas per seat already reaches the target, no fee is needed |
| `minFee_antitone`, `honest_cost_antitone` | A higher threshold never needs a higher fee |
| `avail_antitone`, `available_down` | Availability falls as the threshold rises; available thresholds form a down-set |
| `best_threshold` | The cheapest safe threshold is the largest one that meets the availability target |
| `majority_balances`, `majority_unique_odd` | t = n/2 + 1 maximises the smaller of the seats needed to read and to stall; for 5 seats, only t = 3 |
| `wash_bound`, `wash_profitable`, `no_share_no_issuance` | Release worth v per faked dollar is safe with margin m iff m·v ≤ b; with b = 0 (60/30/10) only zero is safe |
| `net_subsidy_le` | With a lifetime cap per payer, the net subsidy per new payer is at most fake-payer cost / m |
| `halving_period_iff`, `halving_all_periods` | Under value = band × annual use, period-0 release ≤ paid use / m iff T ≥ 6·m·band; then every period |
| `gate_free_without_share` | With b = 0 the launch gate costs only its fake payers |
| `bond_undetected_is_carry` | An earned bond that cannot be slashed costs an attacker only its carry |
