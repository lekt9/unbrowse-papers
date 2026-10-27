# Formal checks of the UNB economy (Lean 4)

`UnbEconomy.lean` proves properties of the design in the whitepaper (`src/whitepaper.html`) and the working spec (`notes/unb-spec.md`): the economy decisions of 24 October 2026 (one entry bond per wallet, 4% pool fee) with the route detail fee split of spec §47.2, adopted 27 October 2026 (55% contributor, 30% website escrow, 5% burn, 5% platform, 5% the holders that served the use; a failed line under the refund right pays the serving holders their 5% and nothing else), the Draft 50/51 rules of 26 October 2026 (zero-stake start, earned refund right, stake out of picks, time vesting, reputation domains), spec §41 of 27 October 2026 (payments in USDC, the bond in UNB) and spec §42 of the same day (bounties paid out in UNB, with a reserve match bounded by the burn), for **every** value of every input. Amounts are natural numbers in a token's smallest unit, and shares are basis points that round down, as the contracts will. Since §41 the payment theorems (split, claims, deposits, self-payment, write fees, refund right, zero-stake withholding) read in USDC's smallest unit ($0.000001); the bond, forfeit and supply theorems read in UNB's. A theorem here covers all prices, stakes, receipts and sequences of operations, not a sample.

Run: `lean formal/UnbEconomy.lean` (Lean 4 core only, no Mathlib; checked with Lean 4.35.0). It exits 0, prints two scenario tables, and lists the axioms the key theorems use: Lean's standard ones only (`propext`, `Quot.sound`, `Classical.choice`), never `sorryAx`. 81 theorems.

`UnbSeats.lean` proves the key-share seat claims of spec §39.6 the same way: `lean formal/UnbSeats.lean`. 19 theorems, standard axioms only.

`UnbLaunch.lean` proves the launch rules of spec §47.1 and §48 (27 October 2026): the supply ledger with a founder majority and the 20% reserve, distribution schedules, the bond priced in UNB, the pool's buy cost, reserve bounty rewards and the C16 rules that are exact statements. It imports `UnbEconomy.lean`, so `sh formal/run_mc.sh` checks it. 100 theorems, standard axioms only (see "Launch" below).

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

## Launch (`UnbLaunch.lean`, spec §47.1 and §48)

The launch rules of 27 October 2026: limits in pure UNB, a founder majority distributed to indexers over time, the 20% rewards reserve paying bounty rewards (§48), and the C16 rating and refund rules (§47.1). The values are not set (the launch simulation, `sim/launch-2026-10-27/`, proposes them), so every value is a parameter and each theorem states the hypotheses it needs. The file imports `UnbEconomy.lean` and reuses its definitions (`bondNext`, `joinPressure`, `refundRight`, `failedLinePays`, `holderShare`) and theorems (`passed_lines_keep_right`, `failed_line_pays_holders`, the bounty theorems of §11). 100 theorems, standard axioms only (`propext`, `Quot.sound`, `Classical.choice`), checked by `sh formal/run_mc.sh`.

**What it proves:** the rules' arithmetic and logic, for every input. **What it does not prove:** that raters report honestly, that the Dawid–Skene false-fail estimate, the switch test's confidence bound or the payment-graph links are accurate, that canaries go unnoticed, that the founder approves only good routes (§48.3), or anything about the token's price or the pool's depth.

| Area | Theorem | Statement | Assumes |
|---|---|---|---|
| Ledger (§48.1) | `lstep_total`, **`lrun_total`** | No operation mints: total supply (founder free and bonded, reserve, treasury, pool, other wallets, their bonds, burned) is constant over any sequence | Operations: founder distributes, reserve pays a reward, buy and sell with the pool, fee burn, bond lock, unlock and forfeit, the founder's own seats; each moves UNB only if the source holds it |
| | `lstep_burned`, **`lrun_burned`** | Burned only grows | |
| | `lstep_circulating`, **`circulating_grows_only_by_distribution`**, `circulating_never_grows_without_distribution` | Circulating supply (pool + other wallets + their bonds) ends at most where it started plus what the founder and the reserve distributed | No operation releases the treasury; a treasury release would be a third source |
| | `lstep_reserve`, `reserve_conserves`, `reserve_outflow_le_initial` | Reserve paid out + reserve left = reserve at the start: the reserve never receives, and its cumulative outflow never exceeds what it started with, for any sequence | |
| | `genesis_total`, **`reserve_outflow_le_allocation`**, `reserve_outflow_le_fifth` | The genesis allocation (founder, reserve, treasury in bps, pool the rest) holds exactly S; from it, the reserve pays at most S · reserveBps / 10000, at 20% at most S/5 | founderBps + reserveBps + treasuryBps ≤ 10000 |
| | `lstep_founder`, `founder_never_grows`, `distribute_lowers_founder` | The founder's holdings never grow under any sequence; distributing x lowers them by exactly x | |
| | **`founder_share_nonincreasing`** | The founder's share of total supply (bps, rounded down) never rises, under any sequence and so under distribution-only ones | |
| | `distribution_only_burns_nothing`, `founder_live_share_nonincreasing`, `burn_raises_founder_live_share` | Under distribution-only sequences the founder's share of the unburned supply never rises either; but burns raise it (500 of 1,000 is 50.00%; burning 100 from the pool makes it 55.55%) | |
| Schedules (§48.1) | `linear_le_alloc`, `linear_mono`, `linear_full_at_T`, `linear_zero_at_start` | Linear over T months: never above the allocation, never backwards, all of it at T, nothing at 0 | T > 0 for the last |
| | `frontCore_le`, `frontCore_mono`, `front_le_alloc`, **`front_mono`**, `front_full_at_T`, `front_at_T1` | Front-loaded (share s over the first T1 months, the rest by T): never above the allocation, never backwards, all of it at T, exactly the share at T1 | s ≤ 10000; T1 ≤ T for completeness |
| | `demand_total_le`, `demand_mono`, `demand_le_alloc`, `demand_period_le`, **`demand_closed_form`** | Demand-matched (each period min(demand, cap, left)): never backwards, never above the allocation, each period at most its demand and the cap; with demand ≥ cap every period, released(t) = min(A, t · cap) | |
| | **`schedule_run`**, `linear_schedule_distributes` | Running any monotone schedule through the ledger as monthly distributions leaves the founder with its UNB less what the schedule released; the linear one distributes the whole allocation by T | Released stays within the founder's free UNB |
| Bond in UNB (§33.2, §48.1; A18) | `bondNext_mono` | The join-rate rule max(floor, B·(1 + α·(J − J̄)/J̄)) in integers is monotone in join pressure J = n + 10f | |
| | `joinPrice_ge_floor`, `joinPrice_ge_open`, **`joinPrice_mono_joins`**, `joinPrice_mono_frauds` | A join pays at least the floor and the epoch's opening price; more joins or frauds never lower it | |
| | `closePrice_ge_floor`, `closePrice_mono_joins`, `closePrice_mono_frauds`, **`closePrice_fall_le`** | The close is at least the floor, monotone in joins and frauds, and falls at most fallBps a day: 10000 · close ≥ (10000 − fallBps) · B | fallBps ≤ 10000 |
| | `bondNext_fall_le_alpha`, **`closePrice_eq_formula`** | The formula alone falls at most α; with α ≤ fallBps (both proposed 12.5%) the clamp never binds and the close is the whitepaper's formula | |
| Pool buy cost (§48.2) | `kCheck_iff`, **`accepted_ge_bound`** | The product check (x − d)(10000(y + i) − f·i) ≥ 10000·x·y is exactly i·(x − d)(10000 − f) ≥ 10000·y·d: any accepted payment covers y·d/(x − d) grossed up by the fee, whatever the rounding | d < x, f ≤ 10000 |
| | `buyCost_gt_bound`, `buyCost_accepted`, **`buyCost_ge_nofee_bound`**, `buyCost_tight` | The contract's quote ⌊10000·y·d/((x − d)(10000 − f))⌋ + 1 passes its own check, exceeds y·d/(x − d), and overpays the least accepted payment by at most one unit | f < 10000, d < x |
| | `buyQuot_superadditive`, **`buyCost_double`**, `buyQuot_mul` | The cost is superadditive: buying a + b at once costs at least a and b separately at the starting price; 2·cost(d) ≤ cost(2d) + 1 (one unit of rounding) | 2d < x |
| | **`sybil_bonds_cost`** | k bonds of N UNB bought at once cost more than y·kN/(x − kN), and at least k times one bond's quote less k − 1 | kN < x |
| | `kCheck_product`, `afterBuys_spec`, **`split_buys_cost`** | Splitting a purchase into any number of accepted buys doesn't escape the bound: total paid P for total bought D satisfies y·D ≤ (x − D)·P | Nobody else trades with the pool in between (a seller would add UNB and lower later prices) |
| Reserve bounty rewards (§48.1, §48.2) | (UnbEconomy §11) | Buyer-funded bounties with a reserve match: `bounty_bought_match_never_profits` and `bounty_self_funding_loses` apply unchanged (match ≤ 5% of the UNB bought) | |
| | `rPay_spec`, `rFold_spec`, `rRun_spec` | Reserve-directed bounties: each payment moves exactly the posted reward from the reserve and the day's budget to the posted winner, and keeps the invariant (each id paid once, accepted, winner not the funder) | |
| | **`reserve_day_le_budget`**, **`reserve_rewards_le_reserve`** | A day's rewards never exceed the daily budget; everything paid over any days and claims never exceeds the reserve (`issue_le_budget`'s shape) | |
| | **`builder_take_once_per_route`**, `funder_never_paid` | What a builder is paid is the posted rewards of distinct accepted bounties it won: one reward per accepted route, never more; the funder's own wallet is never paid | The winner (earliest listing root) and acceptance are inputs; wallets linked to the funder are not detected |
| Commit-reveal (§47.1.1) | **`reveal_mismatch_rejected`**, `no_reveal_while_open`, `commit_fixed`, **`only_first_report_revealed`** | A reveal that doesn't match its commitment is rejected; nothing is revealed while the epoch is open; later commits never replace the first, so the only report accepted at reveal is the one first committed | H injective (abstract); hiding is not modelled |
| Switch rule (§47.1.7) | `counted_of_filter`, **`uncounted_uses_change_nothing`** | Uses whose evidence doesn't count (linked payers; or non-exploration picks) never change the switch decision, wherever they are inserted | Which uses count is an input |
| | `countedPasses_le`, `counted_append_passes`, **`passes_never_lose_switch`** | Adding counted passes to the challenger never makes it lose the switch | The bound never falls with more passing uses: lcb(p, u) ≤ lcb(p + k, u + k) for p ≤ u |
| | **`tie_goes_to_earlier`**, `higher_incumbent_harder` | Unless the challenger's bound is strictly above the incumbent's rate + δ, the earlier listing stays; a better incumbent never makes switching easier | |
| | `shrunkRate_mono` | One bound meeting the hypothesis: ⌊10000·p/(u + c)⌋, the pass rate shrunk by c pseudo-uses | c > 0 |
| Rebuttal (§47.1.4, .8) | `voids_iff` | A bad rating is void iff another unflagged payer passed the same version with the same shape hash in the same window, and the claimant had an earlier pass on the version | The spec's claimant-earlier-pass condition is included |
| | **`no_void_without_pass`**, **`no_void_if_shape_differs`**, `flagged_passes_never_void` | Never voids without such a concurrent pass; never voids a failure whose shape hash differs from every concurrent pass; passes by flagged payers never count | |
| | `bad_needs_verified`, `void_bad_never_counts` | A bad rating on a paid line counts only from a verified person and never when void | |
| Refund gate (§47.1.3) | **`backstop_whatever_estimate`**, `gate_within_contract`, `over_tau_pays_on_fetch` | Over the 25% cap the payer pays on fetch whatever the estimate says (even 0); the gate never grants a right the contract wouldn't; above τ the payer pays on fetch | The estimate is abstract |
| | `gate_passed_lines_keep_right` | More passed lines never take the right away under the cap (via `passed_lines_keep_right`) | For a given estimate; whether passes lower the estimate is the estimator's property |
| | `gate_failed_line_pays_holders` | Failed lines pay the serving holders exactly their 5% under the gate too (via `failed_line_pays_holders`, §47.2) | |
| Escalation (§47.1.6) | `escalation_reaches_rerun` | A doubling bond from one unit reaches any re-run cost c within c rounds | |
| Helpers | `div_add_div_le`, `mono_of_step`, `nodup_filter`, `front_first_le`, `front_second_le`, `share_le`, `take_sum_mono`, `take_sum_le` | Rounding down twice never gives more than once; step-monotone is monotone; filtering keeps a list duplicate-free; bounds used above | |

Not stated, because they are not exact rules: canaries (§47.1.2, a sampling and cost question), declared faults (§47.1.5, a reputation weight), the Dawid–Skene estimate itself, the one-sided sequential test itself, and the open items of §48.2 (allocation table, schedule, bond size, when the founder's share of stake and seats falls below 50% and 33%), which the launch simulation settles.

### `launch_defs.json`

The exact integer formulas above (ledger operations and genesis, the three schedules, the bond rule, the pool's check and quote, reserve bounty payment, the switch rule, the rebuttal and the refund gate), as Python-evaluable expressions with two helpers (`div`: floor division, 0 when dividing by 0; `sub`: subtraction truncated at 0, as in Lean), plus test vectors computed by Lean. The launch simulation can evaluate each `expr` and check the vectors to confirm it runs the same definitions the proofs are about. Keep it in step with `UnbLaunch.lean` when a definition changes.

## Monte Carlo

`sh formal/run_mc.sh` checks the proofs (UnbEconomy 81, UnbSeats 19, UnbDesign 19, UnbLaunch 100 theorems), then runs `UnbMonteCarlo.lean`. It draws 510,000 random scenarios for the economy (seed 2026), including 20,000 entries whose pledges fill from zero (T7), 20,000 payer records under the refund right (T8) and 20,000 vesting schedules (T9); 295,000 for the launch rules (L1–L6, seed 20261027, `UnbLaunch.lean` definitions); plus the seat checks S1–S4 (seed 20261026, `UnbSeats.lean` definitions). It runs them through the exact definitions above and compares each with an independent reference written the way a contract or the launch simulation would be. The proofs say the definitions have these properties; this checks that the definitions mean what the contract will do. Runtime about 75 seconds. The market questions the proofs can't reach were simulated in `archive/sim/market_mc.py`; findings are in `archive/sim/RESULTS.md` and in the whitepaper's Annex E.

Launch tests (27 Oct), all 0 violations:
- **L1** ledger: 20,000 genesis allocations (founder 50.01–80%, reserve 20%) × up to 60 random operations, against an array of eight balances: supply constant, burned never shrinking, the founder never gaining, circulating never growing beyond distribution, reserve outflow within its 20% (it paid out 30% of its allocations in all).
- **L2** bond price: 100,000 epochs (α 0–25%, fall limit 12.5%) against an Int reference: at least the floor, joins at least the opening price, monotone in joins and frauds, falls at most 12.5%; the clamp bound in 69 epochs, all with α > 12.5%.
- **L3** pool: 100,000 random pools, fees 0–10%: the quote is the least accepted payment or one more, above y·d/(x − d), 2·cost(d) ≤ cost(2d) + 1 (largest gap seen: 1), k bonds at once ≥ k × one bond − (k − 1), and purchases split into up to 8 buys never under the one-shot bound.
- **L4** switch rule: 20,000 challenger records with the shrunk pass rate as the bound, δ = 2%: linked uses inserted anywhere change nothing, added passes never lose the switch, ties go to the earlier listing (5,548 switched).
- **L5** rebuttal: 50,000 failure claims against random pass logs: no claim voided without a concurrent unflagged pass on the same version, window and shape hash (1,844 voided).
- **L6** schedules and reserve rewards: 5,000 linear, front-loaded and demand-matched schedules and reserve bounty runs: never backwards, never over the allocation, complete at T, no day over budget, never over the reserve, no bounty paid twice, the funder never paid.

## What is not proved

- **Reputation.** Whether ratings weighted by each payer's record pick good routes and resist bought ratings is empirical. `archive/sim/market_mc.py` simulates it: selection works and buying good ratings loses money, but free fake failures can sink a competitor (`archive/sim/RESULTS.md`). The pilot measures it.
- **Token price**, and how fast contributors reprice.
- **Data quality.** Whether a well-formed response is also correct.
- **Launch (§47.1, §48).** That raters behave, that the Dawid–Skene estimate, the switch test's bound and payment-graph links are accurate, that the founder approves good routes, what the pool holds at launch, and whether others trade while an attacker buys. `UnbLaunch.lean` proves the rules' arithmetic given those inputs; the launch simulation and the pilot measure the inputs.

## History

- **2026-10-27 (spec §47–§48):** added `UnbLaunch.lean` (100 theorems): the supply ledger with a founder majority and the 20% reserve (no operation mints, burned only grows, circulating grows only by distribution, the reserve pays at most its allocation, the founder's share never rises), linear, front-loaded and demand-matched schedules, the bond priced in UNB by the join-rate rule with the 12.5% daily fall limit, the pool's buy-cost bound and its superadditivity (the thin-float theorem, including purchases split into pieces), reserve bounty rewards within a daily budget and the reserve, and the C16 rules that are exact statements (commit-reveal, the switch rule, the shape-hash rebuttal, the refund gate, escalation). Monte Carlo L1–L6, 295,000 scenarios, 0 violations. Added `launch_defs.json` for the launch simulation. `run_mc.sh` builds `UnbLaunch.lean` after `UnbEconomy.lean`. No existing theorem changed.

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
