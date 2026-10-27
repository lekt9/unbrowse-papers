# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the design in the whitepaper (`src/whitepaper.html`) and the working spec (`notes/unb-spec.md`): the economy decisions of 24 October 2026 (one entry bond per wallet, 4% pool fee) with the route detail fee split of spec §47.2, adopted 27 October 2026 (55% contributor, 30% website escrow, 5% burn, 5% platform, 5% the holders that served the use; a failed line under the refund right pays the serving holders their 5% and nothing else), the Draft 50/51 rules of 26 October 2026 (zero-stake start, earned refund right, stake out of picks, time vesting, reputation domains), spec §41 of 27 October 2026 (payments in USDC, the bond in UNB) and spec §42 of the same day (bounties paid out in UNB, with a reserve match bounded by the burn), for **every** value of every input. Amounts are natural numbers in a token's smallest unit, and shares are basis points that round down, as the contracts will. Since §41 the payment theorems (split, claims, deposits, self-payment, write fees, refund right, zero-stake withholding) read in USDC's smallest unit ($0.000001); the bond, forfeit and supply theorems read in UNB's. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 81 theorems.

`UnbSeats.lean` proves the key-share seat claims of spec §39.6 the same way: `lean formal/UnbSeats.lean`. 19 theorems, standard axioms only.

## What is proved

| Area | Theorem | Statement |
|---|---|---|
| Split (spec §47.2) | `split_conserves` | Contributor 55% + website 30% + platform 5% + serving holders 5% + burn 5% = price exactly; each share rounds down and the burn takes the rounding remainder |
| | `burn_at_least_twentieth`, `burn_pos`, `contrib_rounding` | The burn is at least 5% and at least one unit of any price; rounding costs a contributor under one unit (11p < 20·contributor + 20) |
| | `call_split_conserves`, `call_burn_at_least_twentieth` | Skill calls and execute prices: 90% author or site + 5% platform + 5% burn = price |
| Paying yourself | `wash_route_only` | Owning only the route: loses at least 45% |
| | `wash_real_site` | On a site you don't own, even as the platform owning the serving holders: loses at least 35% (the site's 30% and the burn); at least 40% unless it owns the holders |
| | `wash_own_site` | Owning route and site: loses the platform share, the holders' share and the burn, at least 15% |
| | `wash_own_site_holders` | Owning route, site and the serving holders: loses the platform share and the burn, at least 10% |
| | **`wash_own_everything`** | The platform owning route, site and holders still loses the burn, at least 5% |
| | **`wash_never_free`**, `wash_repeated` | Whatever is owned (route, site, platform, holders in any combination), every fake fetch of one unit or more loses money. (Under 60/30/10, owning route, site and holders made it free; that limit is gone.) Since §41 a self-payer pays in USDC and crosses no pool, so it pays no pool fee either way: the loss is exactly the shares lost, and the burn is always lost |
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
| | `withhold_conserves`, `withhold_pays_at_least_half`, `withhold_within_shortfall` | While a wallet's bond is under the network price, half of each claim is held back into it: paid + withheld = the claim, the earner gets at least half, and the bond never passes the price |
| Zero-stake start (Draft 50; the bond, Draft 56) | `withheld_le_claim`, `withheld_never_exceeds_claimed` | Over any sequence of claims, what is withheld never exceeds what was claimed, and paid + withheld = claimed exactly |
| | `pledge_is_withheld` | The bond is exactly its start plus everything withheld from its own payouts; from zero, only what was withheld |
| | `zero_start_pays_half` | Over any sequence of claims, the earner is paid at least half of what it claimed |
| | `fill_closed_form`, `zero_start_within_requirement`, **`zero_start_reaches_requirement`** | The bond is min(price, start + halves claimed): from zero it never passes the requirement and reaches it once the halves add up to it (about two months of steady earnings) |
| | `fee_from_payout_conserves` | A write fee comes out of the first claim batch: what is deducted is min(fee, payout), the rest waits for the next batch; nothing created or lost |
| Write fees | `write_fee_covers_gas`, `relayer_margin` | The relayer is always reimbursed its gas and earns exactly the margin |
| Participation | `revenue_below_savings` | If the network is the agent's cheaper choice, the fee it expects to pay is below the browser cost saved |
| Supply | `run_total`, `run_burned`, `circulating_never_grows`, `pay_burns` | Over any sequence of payments, bonds, forfeits and cash-outs, total supply is constant, burns are permanent, circulating supply never grows; every paid call burns. The ledger has a holders' account for their 5%. It models payments in UNB; since §41 the burn share is paid in USDC and swapped for UNB at claim time before it is burned, a step not modelled |
| Onboarding | `funding_conserves`, `credit_pays_nobody`, `credit_farming_gains_nothing` | A paid call splits exactly into the five shares; a credit call pays no one (holders included), so farming credits earns nothing whatever roles the farmer holds |
| | `issue_le_budget` | Sponsored writes, partner bonds and trial credits never exceed the epoch's budget |
| Friction | `dollar_cost_follows_price`, `round_trip_cost`, `round_trip_cost_at_scale` | An amount fixed in UNB costs more dollars as the token rises; a pool round trip keeps at most 92.16% at the 4% fee, 94.09% at 3%. Since §41 these describe the bond and cash-outs of UNB, not route calls: calls are paid in USDC and never cross the pool |
| Refund right (Draft 51) | `fresh_payer_pays_on_fetch`, `over_threshold_pays_on_fetch` | A payer under 20 paid lines, or above the failure threshold, pays every fee in full, and is still served |
| | `failed_line_pays_holders` | A failed line always pays the serving holders their 5% (`holderShare` = ⌊p/20⌋, the same share a passed line pays them; spec §47.2 replaced §38's 10%) and, with the right, nothing to contributor or site: failing is never free |
| | `passed_lines_keep_right` | Paying more passed lines never takes the right away |
| | **`refund_avoidance_bounded`** | While a payer holds the right, what it avoids is at most the threshold (25%) of the fees on its lines |
| Picks | `pick_ignores_stake` | The pick has no stake input; the Draft 49 demotion rule is gone |
| Treasury | `vest_zero_before_cliff`, `vest_le_total`, `vest_monotone`, `vest_full_at_end` | Nothing before the 12-month cliff, never backwards, never over the total, all vested at month 48 |
| | **`vest_ignores_volume`** | Paid volume changes nothing that vests |
| Reputation | `own_domain_never_counts`, `unclaimed_domain_never_counts`, `no_record_never_counts` | Reputation never counts from the contributor's own domain, an unclaimed domain, or a payer with no record |
| Bounties (spec §42) | `bounty_swap_at_launch` | At the 4% launch fee, the UNB a bounty buys at payout is the pool step `afterFee` |
| | **`bounty_self_funding_loses`** | With the reserve's match m ≤ 5% (the burn share b) and any pool fee up to 50%, a builder that funds its own bounty gets back its 90% of the UNB bought plus the match, at most what the swap kept: it loses at least the pool fee and never profits |
| | `bounty_match_over_burn_profits` | Mirror of `wash_profitable`: with m > 5%, a funder that is also the platform and the pool's only liquidity provider (so only the burn is lost) profits on every bounty of 30,000 units ($0.03) or more, at any fee. So m ≤ b is needed |
| | `bounty_posted_match_leaks`, **`bounty_bought_match_never_profits`** | For that funder, a 5% match measured on the dollars posted returns $1.002 per $1 at the 4% fee; measured on the UNB the bounty bought, everything it gets back is at most the bounty, at any fee |

## Key-share seats (`UnbSeats.lean`, spec §39.6)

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

`sh formal/run_mc.sh` checks the proofs, then runs `UnbMonteCarlo.lean`. It draws 510,000 random scenarios (seed 2026), including 20,000 entries whose pledges fill from zero (T7), 20,000 payer records under the refund right (T8) and 20,000 vesting schedules (T9), plus the seat checks S1–S4 (seed 20261026, `UnbSeats.lean` definitions), runs them through the exact definitions above, and compares each with an independent reference written the way a contract would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. The market questions the proofs can't reach were simulated in `archive/sim/market_mc.py`; findings are in `archive/sim/RESULTS.md` and in the whitepaper's Annex E.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `archive/sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`archive/sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.

## History

- **2026-10-27 (spec §47.2):** route detail fees split 55/30/5/5/5, replacing 60/30/5/5. `holderShare` is now 5% rounded down on passed and failed lines (was the 10% remainder, failed lines only); the burn still takes the remainder and stays at least 5%, so `wash_bound` and the 5% caps in `UnbDesign.lean` are unchanged. Restated: `split_conserves`, `burn_at_least_twentieth`, `contrib_rounding` (11p < 20c + 20), `wash_route_only` (45%), `wash_real_site` (35%, 40% without the holders), `wash_own_site` (15%), `wash_own_everything`, `wash_never_free` and `wash_repeated` (a holders flag added to `selfPayGain`), `failed_line_pays_holders` (5%, = ⌊p/20⌋). Added `wash_own_site_holders` (10%). The supply ledger and the onboarding funding gain a holders' account. No theorem renamed; bounty theorems unchanged. 81 theorems; Monte Carlo T1, T2 and T8 references restated for the new split, 510,000 scenarios, 0 mismatches.

- **2026-10-27 (Draft 58, spec §42):** ownership through bounties. Section 11 added to `UnbEconomy.lean`: `bounty_swap_at_launch`, `bounty_self_funding_loses`, `bounty_match_over_burn_profits`, `bounty_posted_match_leaks`, `bounty_bought_match_never_profits`, reusing `authorShare`, `platformShare`, `callBurn`, `call_split_conserves`, `call_burn_at_least_twentieth` and `afterFee`. Finding: the match must be measured on the UNB bought, not the dollars posted, for m = b to hold for a funder that is also the platform and the pool's liquidity provider. 80 theorems; Monte Carlo 510,000 scenarios, 0 mismatches (no new Monte Carlo test).

- **2026-10-27 (Draft 57, spec §41):** USDC is the operating currency; UNB is the bond. No `.lean` file changed. The payment theorems now read in USDC's smallest unit; `dollar_cost_follows_price`, `round_trip_cost` and `round_trip_cost_at_scale` describe the bond and cash-outs, not calls; self-payment no longer pays the pool fee each way. 75 theorems; Monte Carlo 510,000 scenarios, 0 mismatches.

- **2026-10-26 (Draft 56, consolidation):** the 24 Oct restatement and the Draft 50/51 additions merged. Zero-stake start now fills the per-wallet entry bond (§4b `withheld`/`paidNow` restored for the bond; per-entry `reqPledge` theorems stay removed). `holderShare` restored for failed lines only. Draft 51's treasury `vested` renamed `treasuryVested` (clash with the claim-vesting `vested`). 75 theorems; Monte Carlo T1-T9, 510,000 scenarios, 0 mismatches.

- **2026-10-26:** added `UnbSeats.lean` (19 theorems) and seat checks S1–S4 for spec §39.6 (PR #3, proposed; §33 on its branch).

- **2026-10-26 (Draft 51):** red-team fixes as rules. 14 theorems added (section 10: refund right, stake out of picks, time vesting, reputation domains); Monte Carlo T8 and T9.

- **2026-10-26 (Draft 50):** zero-stake start. Pledges start at zero and fill from payouts by the withheld half; 8 theorems added (section 4c) and Monte Carlo test T7.

- **2026-10-24:** restated for the economy decisions of 24 October 2026 (spec §31). Split 60/30/5/5 with the burn taking the remainder; `holderShare`, `holder_at_least_tenth`, `holder_pos`, `wash_rounds_real_site` and `credit_holder_take_le_budget` removed with the holder share; per-entry pledge theorems (`reqPledge`, `pledge_monotone_in_earnings`, `split_*_never_lowers_pledge`, `total_pledge_*`, `withhold_*`, `listing_capacity`) replaced by entry-bond, capacity, vesting and forfeit theorems; pool fee 4%. `sim/market_mc.py` still models the 60/30/10 split and is not yet updated.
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
