# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the lean design (notes/unb-spec.md §27) for **every** value of every input. Amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 30 theorems.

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
| Stake | `payout_ignores_stake` | A node's payout doesn't depend on its stake |
| | `listing_capacity`, `capacity_monotone` | With pledge P per listing, n listings exactly when n·P ≤ stake; more stake never lowers capacity |
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows` | Over any sequence of payments, pledges, forfeits and cash-outs, total supply is constant, burns are permanent, circulating supply never grows |
| Onboarding | `funding_conserves`, `credit_farming_gains_nothing` | Credit-funded calls pay only holders; farming credits on your own routes and site earns nothing |
| | `issue_le_budget` | Sponsored writes, starter pledges and trial credits never exceed the epoch's budget |
| | **`credit_holder_take_le_budget`** | **Limit:** a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost` | Dollar cost moves with the token; a pool round trip keeps 99.0025% |

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-20:** rebuilt for the lean design (spec §27). Removed with the mechanisms they modelled: the cost floor and reserve top-ups, the replay floor, the failed-call cap, verifier panels and splitting, delegation, the panel-weight cap, the earning cap. Added: direct claims from signed receipts (`claims_bounded`). Older theorems are in git history (commit 2ea9a69 and before).
