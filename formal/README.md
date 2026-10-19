# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the economy in notes/unb-spec.md §14, §15 and §17 for **every** value of every input: amounts are natural numbers in UNB's smallest unit, and shares are basis points that round down, as the contracts will. A theorem here covers all prices, cost floors, stakes, failure rates and sequences of operations, not a sample of them.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints scenario and friction tables computed by Lean, and lists the axioms each key theorem uses: only Lean's standard axioms (`propext`, `Quot.sound`, and `Classical.choice` in two lemmas), never `sorryAx`.

## What is proved

| Area | Theorem | Statement |
|---|---|---|
| Split | `split_conserves` | Contributor + website + network = price exactly; rounding never creates or loses a unit |
| | `net_at_least_tenth`, `net_pos` | The network gets at least 10% of any price, and at least 1 unit of any positive price |
| | `network_receives_floor`, `payment_conserves` | The network receives exactly max(share, c_net); what the payer pays equals what receivers get |
| Paying yourself | `wash_full_control_loss`, `_tenth`, `_floor` | Owning route and site loses max(share, c_net): at least 10% of the price and at least c_net |
| | `wash_route_only` | Owning only the route loses at least 40% |
| | `wash_strict`, `wash_rounds_lose` | Every fake fetch loses at least 1 unit when the price or c_net is positive; n rounds lose at least n |
| | **`wash_free_with_service_capture`** | **Finding:** if the self-payer also controls the service nodes paid from the network share, paying itself costs nothing |
| | **`reserve_drain`, `reserve_drain_rounds`** | **Finding:** while the reserve pays the cost-floor top-up, such a self-payer gains the whole top-up per fake fetch, n top-ups over n fetches (price 1, c_net 50: +49 per fetch) |
| | `fix_no_profit`, `fix_loss_replay_part` | **Fix (adopted, spec §19):** if top-ups pay only randomly assigned work, a self-payer never profits, and loses at least the replay part of the share |
| | `replay_floor_half` | With the proposed replay floor (half the network share, spec §19), a self-payer controlling every node it can choose loses at least that half, about 5% of the price, on every fake fetch |
| Misreporting | `charged_floor`, `misreport_gain_bounded` | Any report is charged at least n − allowance; misreporting gains at most allowance − true failures |
| | `no_gain_when_measured_le_true` | If replays don't over-measure failures, misreporting gains nothing |
| | **`honest_overcharge`** | **Finding:** if replays under-measure failures, an honest payer is charged for calls that really failed |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Earning cap | (removed, spec §22) | The cap and its theorems were removed with the rule. The friction review that motivated it found a new node earning $1,000 a month with no UNB lost $7,622 of its first $11,000 to the cap |
| Supply | `run_total`, `run_burned`, `circulating_never_grows` | Over any sequence of payments (payer- or reserve-funded top-ups), stakes, slashes and cash-outs, total supply is constant, burns are permanent and circulating supply never grows |
| Delegated stake (§20.2) | `delegatorPayout_le`, `delegation_split_conserves` | A node's part plus its delegators' part is exactly what it earned |
| | `slash_split` | A pro-rata slash splits exactly and never takes more from the node or its delegators than they hold |
| | ~~`capped_weight_le`, `split_never_lowers_capped`~~ (removed with the cap, spec §23) | **Finding:** a per-identity cap on panel weight bounds one identity, but splitting stake across identities never lowers total capped weight, so the cap stops accidental concentration, not a coalition |
| Friction (spec §21) | `paid_at_least_floor`, `floor_binds_iff`, `floor_binds_below_tenfold` | After the reserve ends, a fetch costs the payer at least c_net whatever the price; the floor binds below about 10 × c_net |
| | `dollar_cost_follows_price`, `round_trip_cost`, `contrib_rounding` | Dollar cost rises with the token; a pool round trip keeps 99.0025%; rounding costs a contributor under one unit per fetch |
| Capacity stake (§24) | `payout_ignores_stake` | A node's payout doesn't depend on its stake: stake never holds back earnings |
| | `listing_capacity`, `capacity_monotone` | With pledge P per listed entry, a node can list n entries exactly when n·P ≤ stake; more stake never lowers capacity |
| | `write_fee_covers_gas`, `relayer_margin` | The UNB write fee always covers the relayer's gas, and the relayer earns exactly the margin |
| Onboarding (§25) | `funding_conserves` | Paid or credit-funded, a call's shares add up exactly to its price |
| | **`credit_farming_gains_nothing`** | A farmer who owns every route and site it calls with free trial credits receives nothing, over any number of calls |
| | `issue_le_budget` | Budgeted issuance (sponsored gas, seed stake, trial credits) never exceeds the epoch's budget, however many identities ask. Seed stake's loss to slashing is bounded by `slash_split` |
| Panels | `split_identity_neutral` | With seats drawn with replacement by stake, splitting an identity changes no stake total, so it gains nothing |

## What is not proved here

- **Token price.** Whether repricing pulls a call's dollar cost back to cost, and how fast, needs a market model; the spec claims no price floor and none is proved.
- **Panel capture without replacement.** The finite-operator result (splitting helps a coalition) is computed exactly in `arxiv/sim/panels.py`; it is probabilistic and not formalised here.
- **Ranking, verification quality and demand.** These are empirical.

## History

- **2026-10-19:** the earning cap was removed (spec §22). Its theorems (`cap_conserves`, `cap_price_neutral`, `stake_needed`, `ramp_conserves`, `lock_conserves` and others) were deleted with it; they are in git history at commit 4a77925.
- **2026-10-19:** the 10% panel-weight cap and the 10% own-stake minimum were removed (spec §23), and the cap theorems (`capped_weight_le`, `split_never_lowers_capped`) with them. 37 theorems remain.
- **2026-10-19:** capacity stake and UNB write fees added (spec §24). 42 theorems.
- **2026-10-19:** onboarding (spec §25): trial credits pay no contributor or site; budgeted issuance. 45 theorems.
