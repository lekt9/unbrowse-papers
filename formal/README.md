# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the lean design (notes/unb-spec.md §27) for **every** value of every input. Amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 46 theorems.

`UnbSeats.lean` proves the key-share seat claims of spec §33.6 the same way: `lean formal/UnbSeats.lean`. 19 theorems, standard axioms only.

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

## Key-share seats (`UnbSeats.lean`, spec §33.6)

A route's key is split 3 of 5 among the five identities nearest it on the ring. a = attacker identities, b = honest ones, p = a/(a+b).

| Theorem | Statement |
|---|---|
| `total_mass`, **`capture_formula`** | Binomial model (seats independent): summing the 32 seat outcomes, the chance of holding 3 or more of 5 is c(p) = 10p³(1−p)² + 5p⁴(1−p) + p⁵ exactly |
| `capture_half` | a = b reads exactly half the routes |
| `capture_nine_to_one`, `capture_eight_to_one_short` | a = 9b reads at least 99%; a = 8b reads less than 99% |
| `capture_monotone` | More attacker identities never read fewer routes |
| **`identities_per_fraction`** | To read a fraction c of routes takes a/b ≥ 1.9·c attacker identities per honest one, at every share (certificate proof; true minimum ≈ 1.996) |
| `capture_le_five_quarters_share` | c(p) ≤ 1.25·p: with random positions, each seat held reads at most 0.25 routes on average (true maximum of c/p ≈ 1.198) |
| `combos_length`, `combos_count`, **`exact_capture`** | Exact model: a route's 5 holders are 5 *different* identities. Of the C(N,5) possible holder sets, exactly C(T,3)C(F,2) + C(T,4)C(F,1) + C(T,5) let T attackers read it (hypergeometric). The binomial is only its large-N limit |
| `sum_countBy_le`, `sum_countBy_eq` | Counting seats route by route (or identity by identity) never exceeds, and with full coverage equals, the number of seats |
| **`attack_cost_ge_three_fees`** | With a fee f per seat, reading any set of distinct routes costs at least 3·f per route, whatever the placement: ground ids included |
| **`fee_half_rebuild_secures`** | f ≥ rebuild/2 per seat ⇒ cost of reading any routes ≥ 1.5 × cost of rebuilding them |
| `fee_bound_tight` | 3 identities per route pay exactly 3·f per route: the bound cannot be improved |
| `seats_per_holder` | 5 seats per route ⇒ seats sum to 5R, also summed over holders: average routes per holder k = 5R/N |
| `honest_fee_total` | Holders of R routes pay 5·f·R in seat fees in total (2.5 × rebuild cost at f = rebuild/2) |

What the proofs assume, and the Monte Carlo checks (S1–S4 in `run_mc.sh`):
- **S1** every placement of A attackers on rings of N = 5..14 slots: the share reading a route equals the proved hypergeometric count, 0 mismatches.
- **S2** the real ring, 64-bit random positions, the 5 nearest by ring distance: measured capture rate within 4 standard errors of the exact law in every row, 0 mismatches. The binomial is off at small N (N = 10, A = 4: 0.317 vs 0.262 exact), and routes that share holders are correlated (variance up to 2.9× independent at N = 10, ≈1× at N = 400).
- **S3** ground ids: positions are H(agentId) and agentId is free, so 30 ground ids read 10 chosen routes among 400 honest ids in 200 of 200 rings; at random positions the same 30 read a route with chance 0.0028. Ring position alone does not stop placement. The fee bound held in all 200.
- **S4** the exact law at every N ≤ 400: the 1.9 bound fails only at (N, A) = (5, 3), (7, 4); the 1.25 bound fails only for N ≤ 17. From N = 20: lowest (A/H)/c = 1.9963, highest c/p = 1.2410. At H = 200 honest: half needs A = 200, 99% needs A = 1,686 (8.43 H).

## Monte Carlo

`sh formal/run_mc.sh` checks the proofs, then runs `UnbMonteCarlo.lean`. It draws 450,000 random scenarios (seed 2026) for the economy, plus the seat checks S1–S4 (seed 20261026), runs them through the exact definitions above, and compares each with an independent reference written the way a contract would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. The market questions the proofs can't reach are simulated in `sim/market_mc.py`; findings are in `sim/RESULTS.md`.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-26:** added `UnbSeats.lean` (19 theorems) and seat checks S1–S4 for spec §33.6.

- **2026-10-20:** rebuilt for the lean design (spec §27). Removed with the mechanisms they modelled: the cost floor and reserve top-ups, the replay floor, the failed-call cap, verifier panels and splitting, delegation, the panel-weight cap, the earning cap. Added: direct claims from signed receipts (`claims_bounded`). Older theorems are in git history (commit 2ea9a69 and before).
