# Launch simulation: pure-UNB limits, founder majority, 20% reserve for bounties (27 Oct 2026)

*Records the design as of 27 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Simulates the start of the network under the owner's decision of 27 Oct 2026 (spec §48). Limits are in pure UNB, with no dollar anchor and no price feed. The founder holds the majority of the 1,000,000,000 UNB at launch and distributes it to indexers over time. The 20% rewards reserve pays bounties. Fees stay in USDC (55/30/5/5/5, §47.2). The 5% burn swaps USDC for UNB and burns it.

It answers §48.2: the allocation, the distribution schedule, how the reserve pays bounties, the bond size in UNB, when the founder falls below 50% and 33%, and pump and crash behaviour.

It also tests the proposal of 27 Oct (section "Proposal of 27 Oct", `tables.md` §8–12):
1. a seat bond tied to the UNB its route's fees burned;
2. reserve-lent starter bonds;
3. the founder's distribution earmark.

> **Superseded for bounties (2 Nov 2026).** Spec §80, adopted by the owner on 2 November 2026, replaced the bounties this simulation models (paid from the rewards reserve, judged by the founder, with phases, a daily budget and a reserve match) with bounty stakes that holders post from their own UNB and that release only on the poster's own passed paid call. Nothing in §80 pays from the reserve, so this simulation's bounty, farming, review-order, deposit, earmark and reserve-phase results describe a retired design. They are kept, unedited and not rerun, as the evidence for that change. The bounty rules are modelled in `sim/bounty-2026-11-02/` and asked as `calc` question D1. Its supply, bond-price and pump-and-crash runs were computed with the reserve's bounty outflows in the flows; read them as results of the retired design wherever those outflows matter. Not rerun: the model has no bounty mechanism, and adding one would be a new simulation, not a rerun.

**Status:** a proposal. Nothing here is decided. Every result is **modelled on assumed inputs** (labels below). Nothing is measured, and nothing is a forecast of price or return.

## Run

```
~/.local/bin/uv run sim/launch-2026-10-27/run.py                   # everything: 541 scenarios, ~11 min on 10 cores
~/.local/bin/uv run sim/launch-2026-10-27/run.py --only "prop|"    # the 27 Oct proposal only (139 scenarios, ~2.5 min);
                                                                   # merges into results.json, rewrites tables.md §8-12
~/.local/bin/uv run sim/launch-2026-10-27/run.py --seeds 4    # quick look
~/.local/bin/uv run sim/launch-2026-10-27/sim.py --seeds 2 --set bond_B0=250000 founder_seats=500 handover=1
~/.local/bin/uv run sim/launch-2026-10-27/crosscheck.py       # sim formulas vs formal/launch_defs.json (Lean), ~5 s
```

The proposal scenarios (`prop|`) are switches that default off. With them off, every earlier scenario gives bit-identical results; this was checked against the committed `sim.py` on four scenarios × two seeds. Their random draws come from separate streams, so a proposal variant stays paired with its baseline.

- Python 3.12, numpy, scipy (PEP 723 headers; `uv` installs them).
- Seeded: seeds 0–23 for every scenario. Shocked and unshocked runs share their random draws, so shock effects are paired.
- Measured run: 447 s for everything (541 scenarios, 11,436 runs) on a 10-core laptop (Apple silicon, 10 workers); the proposal alone is 1,017 CPU-s, about 2 min wall.
- Files:
  - `sim.py`: model. Section 1 holds the contract formulas as small pure functions, with integer twins matching `formal/UnbLaunch.lean`.
  - `run.py`: scenarios, parallel runner, summaries, tables.
  - `crosscheck.py`: checks the formulas against the Lean export.
  - `results.json`: every scenario; mean / p5 / p50 / p95 per metric, crossings, shock effects, parameters with labels.
  - `tables.md`: every table, generated.
- `calc/` is imported, not copied:
  - demand path and map growth: `calc/headline.network_path`;
  - seat capture: `calc/headline.seats_needed` and `capture_fraction`, the exact hypergeometric law of `formal/UnbSeats.lean`;
  - lock days.
  - Calculator parameters are read from `calc/params.toml` by key, so the two cannot drift.

## Model (daily, 48 months)

**Supply ledger (UNB).**
- Buckets: founder wallet, founder bonds, reserve (20%), public pool, treasury/investors (80% − F, vesting 12 + 36 months; never sells, ASSUMPTION), indexers (bonds + free), ex-indexers, platform, farmer, sell and unbond queues, burned. Exogenous traders form one bucket that may go negative: UNB from outside the model.
- Supply only shrinks, by burning.
- Checked at every monthly snapshot and at the end of every run:
  - total supply conserved;
  - the reserve's outflow never above its 20%;
  - the per-indexer arrays equal the ledger's indexer bucket.
- Founder share F includes the UNB the founder seeds into the pool (founder = sole LP, LP locked: ASSUMPTION). Lean's genesis has `founderBps = F − pool share`.

**Pool.**
- Constant product, 4% fee kept in the pool (Uniswap v2 form, as in Lean).
- Launch: $100k of USDC against 100M UNB at $0.001.
- Price moves only by trades:
  - burn buys;
  - buyer-bounty swaps;
  - bond buys (withheld half of claims, posted starts, farmer);
  - indexer, leaver, farmer and founder sales;
  - exogenous noise: monthly vol 60%, unwinding 10% a day;
  - shocks: −80% or ×5 at month 6 or 18, persistent, as a trade.

**Demand (USDC).**
- Base: calc's `[demand]` path, $200 a month from month 6, +25% a month (growth spread ±5 points across seeds, daily noise).
- Variants:
  - `g1`: calc's network path, $7 → $80 a month, from prod telemetry;
  - `low`: $20 a month, flat.
- Fees split 55/30/5/5/5. Contributor fees go to the founder in proportion to its routes in the map (643 at launch, R(t) from calc). Holder fees are split among bonded seats.

**Indexers.**
- 19 at launch.
- Arrivals and churn follow calc's flywheel contributor model: (2 + 0.15·C) a month × attraction, where attraction = pay / (pay + $100 reservation); churn 2 × 5% × (1 − attraction). The rule is daily Poisson.
- Productivity is lognormal (σ = 1).
- Each indexer has one wallet and one bond.
- Zero-stake start (§38.3): bounty UNB fills the bond first, then the withheld half of USDC claims swapped through the pool. Variant: posted start, where the bond is bought on joining.
- They sell share s of earned UNB after 14-day vesting. Leavers unbond after 30 days.

**Bond (§33.2 rule, in UNB).**
- B_{t+1} = max(floor, B_t(1 + 0.125(J − J̄)/J̄)), with J̄ the mean of 30 epochs, at least 20. Each join in a wave pays the price the wave has pushed up.
- B_0 is swept; floor = B_0 / 5 (§33.2's $2 on $10, in UNB).
- The founder's genesis seats post B_0 (or the floor, variant) and do not count as joins.
- **Seats:** the founder's seat wallets plus indexers with a full bond.
- **Handover (variant):** the founder unbonds one seat for each indexer that completes a bond, keeping the honest seat count at its launch value.

**Bounties.**
- **Buyer-funded (§42):** USDC posted = 10% of paid fees (ASSUMPTION), $20 a route. Swapped at payout and split 90/5/5. Delivery is capped by indexer capacity: 20 routes a month each.
- **Reserve-directed:** A UNB per route the founder accepts, under a daily budget (137k UNB = 200M over 48 months).
- **Match:** at most 5% of the UNB the bounty bought (§42.4), under the same budget.
- **Phases:**
  - A: founder-directed only;
  - B: match only;
  - C: A for T months, then B.

**Founder distribution.**
- Distributes everything above 10% of supply (ASSUMPTION), as grants to deliverers in proportion to the routes delivered that day.
- Schedules:
  - `linear24`, `linear48`;
  - `front`: 50% by month 12, the rest linear to 48 (Lean `frontRelease`);
  - `matched`: 1 UNB of grant per UNB of bounty delivered (Lean `demandRelease`).
- Undistributed scheduled UNB rolls forward.

**Farmer.**
- Submits junk to founder-directed bounties, one submission per wallet per bounty. Each is accepted with probability e (0 / 2% / 10%).
- Each month it picks its wallet count W (1–200) to maximise expected profit. Costs:
  - bonds bought from the pool;
  - carry at 10%;
  - gas of $0.006 a submission;
  - a deposit forfeited on rejection, where that rule is on.
- 50% of accepted junk is caught inside vesting and burned.
- Review order:
  - `first`: junk is reviewed first (worst case);
  - `random`;
  - `record`: wallets with a delivery record first, so junk competes only for bounties nobody honest delivered.

**Attacks (computed monthly from the live pool and bond state).**
- (a) 1,000 Sybil identities.
- (b) A majority of bonded stake, bought from the pool.
- (c) 3 of 5 seats on 10% and 50% of routes, with the identities needed from the hypergeometric law against the honest seat count.
- How the identities are bought:
  - UNB per identity follows the join-rate rule, taking the cheapest of spreading the joins over 1–120 days;
  - dollars come from the AMM buy cost y·Δx / ((x − Δx)(1 − fee)) on the current pool, as one purchase with no trades between (Lean: superlinear up to rounding, 2·cost(d) ≤ cost(2d) + 1).
  - each identity also pays a $0.20 payer record and a $0.006 registration.
- **Cost of corruption (CoC):** what the attacker loses. That is the pool round-trip loss plus 10% carry over 67 locked days. Reading keys is not provable fraud, so nothing is slashed.
- **Profit from corruption (PfC), two proxies:**
  - **copy:** share read × routes × $0.126, the measured model-driven rebuild cost (scripted: $0.00017);
  - **copy + sabotage:** plus one month of the captured routes' paid fees (`attack.hold_months`).
- KPI: CoC / PfC ≥ 1.5 (`pos.coc_pfc_margin`).
- Lending variant: borrow the UNB at 20% APR if it is under 5% of circulating supply.

## Spec §50 (28 Oct 2026): the four launch decisions and removal of withholding holders

`s50.py` → `tables-s50.md`, `results-s50.json` (21 scenarios × 24 seeds, about 40 s). `results.json` and `tables.md` are untouched. The new switches default off (`evict`, `onboard_day`), so every earlier scenario is bit-identical: the REC row of `tables-s50.md` equals REC above.

```
~/.local/bin/uv run sim/launch-2026-10-27/s50.py
```

- **S50** = REC + `founder_keep` 0 (the whole 41% earmarked; REC kept 10% of supply) + onboarding 50,000 UNB a day from the reserve, capped at 20M and sold at once (ASSUMPTION, worst case for price) + withholders removed (`evict`, detection lag 1 epoch).
- **Removal of withholding holders** (§38.4): the k-th offence takes the set off the ring for min(2^k, 32) epochs; shares are re-dealt at the next boundary, so a route is down only while each offence is detected. `down_epochs(L, n)` is Lean `downEpochs` (`UnbLaunch` §10), cross-checked in `crosscheck.py` part 4. The sabotage proxy counts the down epochs within `attack.hold_months` instead of the whole month.
- **Seats need the full bond:** already true in REC (seats = founder seat wallets + indexers with a full bond), so D-bond changes no number.

Findings (modelled, on assumed inputs; medians):
1. Removal raises copy + sabotage CoC/PfC about 4–6× (m12 1.83 → 3.14, m24 0.16 → 0.74, m36 0.040 → 0.23) and moves the first month below 1.5 from m13 to m17. It does not close the gap on the +25%-a-month demand path. At a 3-epoch detection lag most of the gain is gone (m14).
2. Only a 200k-UNB floor holds to about m33 (96% of months), at a newcomer bond of $94 at m12 and $219 at m36. 1,000 founder seats hold to m24 but slow the handover.
3. Earmarking the whole 41% changes no security, price or handover number (the earmark already kept the 10% off the pool). It distributes about 312M UNB by m48 against 276M, and leaves about 73M undistributed.
4. Onboarding at 50k a day, if sold at once, cuts the m12 price 21% (copy-only CoC/PfC 4.47 → 3.60) and reaches its cap at about m13. 20k a day halves the price effect.

## Spec §55 (28 Oct 2026): the earmark pays only for judged work

`judged_only` (default off, so every earlier table reproduces): the matched release counts only reviewed reserve bounty rewards, and on buyer-funded parts the earmark pays the match first, within m.

```
~/.local/bin/uv run sim/launch-2026-10-27/s55.py      # ~30 s
```

| S51 base, 24 seeds, means | m12 | m24 | m48 | left at m48 |
|---|---|---|---|---|
| Every bounty UNB counts (S51) | 12% | 16% | 75% (309M) | 101M |
| Judged bounties only (S55) | 12% | 12% | 14% (58M) | 352M |

Self-funded $1 part at the 4% pool fee: $1.776 back when buyer parts count (profit $0.776); $0.912 under §55 (loss $0.088). The model has no self-funding buyers, so the S51 row is the honest-buyer case only. Vesting of bounty UNB (§55.1 item 2) is not modelled.

## Headline (24 seeds; medians for months, CoC/PfC and shock effects, means for bond $)

The grid has the anti-farming deposit on (10% of the bounty, forfeited on rejection). Otherwise: 200 founder seats at B_0 = 10k UNB (floor 2k), bounty 10k UNB, base demand path. **REC** is the recommended combination below. Full grid, as-written grid and every variant: `tables.md` §1, §2, §6.

| scenario (F / schedule / phase) | founder bonded < 50% | < 33% | founder seats < 50% | reserve spent | newcomer bond $ m1 / m12 / m36 | CoC/PfC copy+sabotage m1 / m12 / m36 | CoC/PfC copy only m1 / m12 / m36 | crash −80% at m6 (m7, paired) | pump ×5 at m6 |
|---|---|---|---|---|---|---|---|---|---|
| F65 / linear24 / A | >48 (42% of seeds by 48) | >48 (8%) | m38 | m48 (71%) | $1.79 / $0.40 / $5.23 | 0.92 / 0.071 / 0.0023 | 0.92 / 0.11 / 0.086 | attack $ ×0.39, bond $ ×0.22 | bond $ ×4.24 |
| F65 / linear48 / C | >48 (42%) | >48 (8%) | m38 | never | $1.88 / $0.69 / $4.31 | 0.95 / 0.077 / 0.0023 | 0.95 / 0.12 / 0.14 | ×0.34, ×0.21 | ×4.40 |
| F65 / front / C | >48 (33%) | >48 (8%) | m38 | never | $1.79 / $0.40 / $4.79 | 0.92 / 0.071 / 0.0022 | 0.92 / 0.11 / 0.14 | ×0.39, ×0.22 | ×4.24 |
| F65 / matched / A | >48 (50%) | >48 (4%) | m37 | m48 (71%) | $1.94 / $1.00 / $3.06 | 0.95 / 0.084 / 0.0020 | 0.95 / 0.13 / 0.080 | ×0.31, ×0.21 | ×4.57 |
| F65 / matched / B | >48 (17%) | never | m40 | never | $2.01 / $2.32 / $6.96 | 1.2 / 0.15 / 0.0031 | 1.2 / 0.34 / 0.30 | ×0.28, ×0.20 | ×5.00 |
| F65 / matched / C (base) | >48 (29%) | >48 (4%) | m39 | never | $1.94 / $1.00 / $3.99 | 0.95 / 0.084 / 0.0023 | 0.95 / 0.13 / 0.15 | ×0.31, ×0.21 | ×4.57 |
| F80 / linear24 / A | >48 (42%) | >48 (8%) | m38 | m48 (71%) | $1.74 / $0.30 / $4.88 | 0.91 / 0.068 / 0.0021 | 0.91 / 0.10 / 0.078 | ×0.43, ×0.22 | ×4.14 |
| **REC** (F51 / matched / C, T = 12) | **m41** (96%) | **m42** (83%) | **m41** (92%) | never (31% by m48) | **$48.4 / $26.6 / $52.5** | 37.3 / **2.25** / 0.048 | 37.3 / **4.47** / **4.07** | attack $ ×0.19, bond $ ×0.21 | bond $ ×4.57, attack $ ×6.5 |
| REC + phase A | m40 | m41 (88%) | m40 | m48 (75%) | $48.4 / $26.6 / $30.6 | 37.3 / 2.25 / 0.030 | 37.3 / 4.47 / 2.04 | ×0.19 | ×4.57 |
| REC + B_0 1M (floor 200k) | m43 (88%) | >48 (33%) | m42 (75%) | never | $197 / $118 / $260 | 3,077 / 14.8 / ∞ | 3,077 / 28.9 / ∞ | ×0.05 | ×4.57 |
| As written: F65 / matched / C, no deposit, e = 2% | **m0** (the farmer's 200 wallets) | never | **m0** | never | $2.04 / $1.14 / $4.17 | 1.2 / 0.10 / 0.0021 | 1.2 / 0.20 / 0.19 | – | – |

F51 and F80 give the same bonded, seat, bond and attack numbers as F65 under every schedule × phase except the time schedules (`tables.md` §1). F changes supply concentration, the size of what is distributed, and post-vesting float. "∞": the pool does not hold the UNB needed.

## Findings (modelled, on assumed inputs)

1. **The founder's majority of supply does not become a majority of bonded stake or seats.**
   - One bond per wallet. A larger bond buys nothing (§33.2).
   - The founder's bonded share is set by how many seat wallets it bonds, not by F. In the base, 200 seats × 10k UNB is 2M UNB, 2% of the pool's float.
   - A majority of bonded stake costs **$2.2k** from the pool at launch. It buys nothing directly, since stake neither ranks nor votes.
   - What protects seats is the **honest seat count × the bond floor in UNB**.
   - F51 / F65 / F80 differ only in:
     - supply concentration: founder's share of live supply < 50% at m0 / m12 / m44 under REC;
     - the size of the distribution pot: 285M / 448M / 600M+ UNB;
     - post-vesting float: see 5.
2. **The join-rate rule sits on its floor.**
   - Organic joins are far below J̄'s minimum of 20 a day. The price falls 12.5% a day and reaches the floor within about 2 weeks, where it stays: base bond 2,000 UNB from month 1 in every seed.
   - **The floor is the bond.** B_0 matters only for the first fortnight and for genesis seats.
   - State the bond as its floor.
3. **At the §33 sizes (B_0 10k, floor 2k UNB, about $1–2), security fails from month 1.**
   - CoC/PfC, copy + sabotage: 0.95 at m1, 0.084 at m12.
   - Copy only: 0.13 at m12.
   - Holding 3/5 seats on half the routes takes 254 identities and **$318** at m12. The net loss after selling back is **$77**.
   - **Copy-only ≥ 1.5 from month 1 to month 36 needs a floor of about 50k UNB and about 500 honest seats** (REC: 4.47 at m12, 4.07 at m36). The seat count matters as much as the floor:
     - REC with 200 seats: 1.73 / 1.55;
     - REC with 1,000 seats: 9.5 / 9.1.
4. **No tested pure-UNB bond keeps up with the sabotage proxy once paid demand grows.**
   - On the `[demand]` path paid use is $259k a month at m36 and $2.1M at m48 (median), an assumed +25% a month for 42 months.
   - REC's copy + sabotage ratio: 2.25 at m12, 0.20 at m24, 0.048 at m36. It is below 1.5 from **month 14** (median; months 11–16 across seeds; every seed crosses).
   - Only B_0 1M holds, by making the needed UNB exceed the pool (∞ from m36).
   - The proxy overstates: withholders are evicted (§38.4), which is not modelled.
   - With low demand (`g1`), the ratio stays above 1.5 in 86% of months.
5. **Does the thin float protect?** Yes before a crash, partly after.
   - A crash by selling needs sellers. Non-founder holders hold a share of the UNB a −80% sell-off needs:
     - at m6: 0–60% across the grid (base 16%);
     - at m18: 1–58% (matched / C: F80 20%, F51 43%; the treasury vests from month 12);
     - by m36: 184% (base).
   - Higher F buys exactly this, for about 2 years.
   - Once a crash happens it puts UNB into the pool (pool UNB ×2.24, USDC ×0.46). The dollar cost of a 50% seat capture then falls to **×0.28–0.51** (grid) and **×0.19** (REC). The newcomer bond falls to ×0.20–0.35.
   - A ×5 pump raises the newcomer bond **×2.1–5.0** and attack cost ×1.8–6.5.
6. **Time schedules push founder UNB into a thin pool through indexers' sales.**
   - Price at m12: $0.00016 for F80 / linear24 or front, $0.00043 for F51 / linear48, against $0.00051 matched (medians).
   - Bond $ at m12: $0.30–0.84, against $1.00.
   - Matched releases only against delivered work: 11–18% distributed by m12, 36–53% by m36, 71% by m48 in the base (99% under REC, where F51 leaves a smaller pot).
7. **Reserve phases.**
   - A spends the reserve by m48 (the budget is sized for that). It keeps the founder as sole evaluator for 4 years and lowers price at m36: $0.00061 against $0.0011 under REC.
   - B pays almost nothing before demand arrives. Under REC there are 10 indexers at m12 against 54, and no bounty fills newcomers' bonds.
   - C (T = 12) spends 25% by m12 and 31% by m48. That leaves about 138M UNB for later rules.
8. **Farming. Founder-directed bounties as written are farmable.**
   - At e = 2% with no deposit, one farmer bonds 200 wallets. It takes 75% (random review) or 96% (junk first) of founder-directed UNB at m12.
   - Its wallets put the founder under 50% of bonded stake and seats **at launch**.
   - At e = 10%: 90–99%.
   - **Fix:**
     - a submission deposit forfeited on rejection, ≥ 5% of the bounty at e = 2% and 10% at e = 10% (farm share 0–9%); or
     - reviewing wallets with a delivery record first (0%).
   - The buyer-bounty match is bounded by §42.4: a self-funded bounty returns at most 0.95 × 0.96 = $0.912 per $1 (`bounty_bought_match_never_profits`).
   - Buyer bounties themselves pay on first fetch to the earliest listing (§42.1). So a junk listing that is listed first takes a buyer's USDC. That is not reserve farming and is not modelled.
9. **Burn and the founder's share (Lean `burn_raises_founder_live_share`).**
   - Burned by m48: 78M–270M UNB (demand path). Burns raise the founder's share of live supply.
   - Against live supply the thresholds come 0–4 months later than against the fixed 1B. Examples: REC + F80, < 50% at m44 against m40; base, < 33% at m42 against m40 (`tables.md` §4b).
   - The thresholds above are against live supply and bonded stake.
10. **Lending flips the cost.** If a UNB lending market exists, REC's half-map capture costs **$588 a month in borrow fees** at m12, about 1.7× the copy proxy. Buying costs $17k of capital and a $1.5k net loss. Thin float protects only while nobody lends.
11. **Low demand stalls hand-over.** On `g1` (prod-telemetry paid use, $60–80 a month), indexers fall to 6 by m36, the founder never drops below 50% of seats, and only 11–18% of the distribution happens.

## Recommended settings (for the owner; values are proposals)

| setting | value | reason |
|---|---|---|
| founder share F | **51%** (incl. the 10% pool seed; treasury/investors 29%) | Security and seat hand-over are identical at 51 / 65 / 80%. A higher F only adds concentration and a bigger pot to push through a thin pool. Trade-off: F80 halves sellable float at m18 (crash feasibility 20% vs 43%). |
| bond | **floor 50k UNB** (B_0 250k, reaction 0.125, J̄ ≥ 20) | Copy-only CoC/PfC ≥ 1.5 in every month to m36 with 500 seats. About $27–53 at modelled prices. 10k (§33's $10) fails from month 1. A 200k floor is safer (copy + sabotage 14.8 at m12, copy-only 28.9) but newcomers cannot fill it from bounties (40% at m1, 0% at m12). |
| founder seats | **500, posted at the floor, handed over one-for-one** as indexers bond | Keeps capture at about 500 identities while the founder's share of seats and bonded stake falls below 50% at **m41** and 33% at **m42** (median). Without hand-over: still above 50% of seats at m48 in half the seeds. |
| schedule | **demand-matched** (1 UNB per bounty UNB delivered) | Releases only against accepted work and never into an empty market. It does not crush the price as linear24 or front-loaded do. |
| reserve | **phase C: founder-directed for 12 months, then match only** (≤ 5% of UNB bought); 137k UNB a day; 50k UNB a route | Bootstraps indexers before paid demand (54 at m12 vs 10 under B). Ends founder judgment after a year, and keeps 69% of the reserve unspent at m48. Phase A if newcomer friction matters more: 73% fill at m12 vs 2%. |
| anti-farming | **record-first review + 10% submission deposit, forfeited on rejection** | Without it a single farmer takes 75–99% of founder-directed UNB and about half the seats. |
| lending | treat any UNB lending market as a security event | Borrowing undercuts buying (finding 10). |

## What the founder majority costs and buys

- **Buys:**
  - low cost to everyone else at launch: bounties fund bonds (92% of month-1 newcomers fill a 50k bond from bounties in 30 days);
  - trusted genesis seats;
  - a float too thin to crash by selling for the first 1–2 years. Non-founder holders hold 15% (m6) to 31% (m12) of what a −80% sell-off needs under REC.
- **Does not buy:**
  - security of seats beyond the seats the founder actually bonds. Supply share is not stake;
  - protection after a crash. The crash itself refills the pool.
- **Costs:**
  - one point of trust and failure: founder seat share ≥ 90% to m12 and Nakamoto coefficient 1 to about m40;
  - sole evaluator of founder-directed bounties (junk error e, unchecked);
  - LP control of the only pool, assumed locked;
  - securities exposure of distribution for work (§48.3, counsel).

## What flips under sensitivity

- **Floor:**
  - floor 10k (B_0 50k): copy-only 1.08 / 0.86 at m12 / m36, fails;
  - floor 200k: ≥ 14.8, but bounties fill 0–40% of newcomers.
- **Seats:**
  - 200 seats: fails by m36 (1.55 at m36, 1.73 at m12);
  - 1,000 seats: the founder stays above 50% of seats to m48.
- **Pool depth:**
  - $25k: half-map capture costs $638k at m1 and is unbuyable at m36, but when the price dips at m12 it costs $5.3k: copy-only 1.39, copy + sabotage 0.69;
  - $250k: similar to $100k.
- **Sell share:** 80% halves bond $ by m36 ($19.7 vs $52.5) and copy-only falls to 1.64 at m36.
- **Founder sells 1% a month:** copy-only 2.86 / 2.23; price −40% at m12.
- **Demand:** `g1` / `low` paths: few indexers, no hand-over; security ratio holds because revenue is small.
- **Junk acceptance and review order:** e and review order decide farming entirely (finding 8).
- **Insensitive:**
  - founder share F, for security and seats;
  - keep share, 10% vs 20% (matched never reaches it);
  - posted vs zero-stake start (newcomer fill +1 point; same security).

## Proposal of 27 Oct: three changes, tested (modelled, on assumed inputs)

Status: a proposal; nothing is adopted. Full tables: `tables.md` §8–12. Lean: `formal/UnbLaunch.lean` §7–9.

**The three changes:**
1. A seat's bond is tied to the UNB its route's fees burned.
2. Starter bonds are lent from the reserve.
3. The founder's distribution UNB is earmarked for indexers.

**Runs.** Recommended (REC) and Proposed (PROP) run on 24 seeds with every shock. Sweeps and sensitivity run on 12 seeds, paired.

### Model additions

**Change 1: seat bond tied to the route's burn (`seat_m`).**
- **Seats.** A seat is one (route, holder) pair. Each route has 5 seats, held by the 5 ring positions nearest it, so a wallet (one position) holds about 5R/H seats.
- **Fees by route.** Paid use is spread over routes by Zipf(1.1): calc's `market.zipf_s`, swept 0.6 and 1.5.
- **Burn.** 5% of each fee (USDC) is swapped for UNB in the pool and burned. burned30 is what a route's fees burned over the last 30 epochs.
- **Requirement.**
  - A seat needs m × burned30, where m multiplies the route's 30-day burn: m = 30 holds 30 months of the current burn.
  - A wallet needs max(floor, the sum over its seats).
  - So the floor (the §33 join-rate bond) applies once per wallet.
  - Lean's `walletReq` applies the floor per seat. That locks 5 × R × floor: 0.16B UNB at launch and 2.8B by m36 at a 50k floor, which cannot be posted. So the sim uses the per-wallet form.
- **Seat counts.** Drawn per position in log2 rank bands, Poisson(5 n_k / H), and redrawn monthly as the map and the ring change.
- **Holder fees.** They follow seat load: a route's 5% goes to its holders.
- **When a holder is short:**
  1. it tops up from its free UNB;
  2. it buys the rest from the pool if the seat's holder fees pay at least 10% + 2 × 4% pool fee a year on it;
  3. otherwise, once more than 7 epochs have passed since it first fell short (Lean `seatEpoch`), its busiest seats are reassigned. They go to the founder (topping up from its own, non-earmarked UNB), else to the indexer with the most spare UNB, else they stay **vacant**.
- **No forfeit.**

**Change 1, attack.**
- **Setup.** The attacker holds 3 of 5 seats on a random half of routes.
- **Its choice.** It chooses the share φ of that half's fee load to fund. Unfunded seats are reassigned. It needs UNB = max(join-rule UNB, 1.5 × φ × m × burned30), with the load spread evenly over its identities (its cheapest case).
- **Sabotage CoC/PfC** = the worst case over φ: φ = 0 is copy-only, φ = 1 funds everything. With m = 0 it is §1's copy + sabotage ratio, so REC's numbers are unchanged.
- **Pump attack.** Hold the price at ×2 for 30 epochs against the sim's noise reversion, so every 30-day burn halves. Then buy the halved requirement at the normal price while the window still remembers the pump.

**Change 2: reserve-lent starter bonds (`loan`).**
- **Eligibility.** 3 accepted bounties, vested 14 epochs. By default only reserve-paid, founder-directed acceptances count.
  - A discrete draw decides who won each day's bounties; the reward itself stays pro rata, as in §48.
- **The loan.** The bond's shortfall, all or nothing, within:
  - a daily budget;
  - outstanding loans ≤ 30% of the reserve's balance (Lean `issueOK`).
- **Repayment.** Repaid first, from later bounty UNB and from the withheld half of USDC claims.
- **Recall.**
  - Recalled after 14 idle epochs: no accepted bounty and no holder fees.
  - A leaver's bond repays its loan first.
- **Fraud.** A loan would be burned on proven fraud.
- **Reserve rewards.** They wait while loans sit at the cap (Lean `bountyOK`).
- **Farmer.** Priced at each month's state:
  - **junk path:** deposits forfeited at junk acceptance e and review order; a caught acceptance disqualifies the wallet;
  - **wash path:** fund your own buyer bounty from another wallet, if buyer bounties count.

**Change 3: earmark (`earmark`).**
- The distribution UNB reaches indexers only through grants and hand-over.
- The founder may sell only its own 10% keep, as it vests: cliff 12 months, then linear over 36 (Lean `founder_split`).
- Stress variant: no earmark, and the founder sells x% of its wallet a month.

### Recommended set vs Proposed set (24 seeds; medians for months and ratios, means for UNB)

PROP = REC + change 1 (m = 10, floor 50k) + change 2 (150k UNB a day, cap 30%) + earmark.

| | Recommended | Proposed |
|---|---|---|
| founder bonded < 50% / < 33% | m41 (96%) / m42 (83%) | m43 (79%) / >48 (17% of seeds by m48) |
| newcomers bonded within 30 d, m12 cohort (any means) / filled by bounties alone | 7% / 2% | 7% / 2% |
| newcomer bond $, median m1 / m12 / m36 | $48 / $27 / $53 | $48 / $27 / $199 |
| newcomer requirement $ incl. seat load, median m1 / m12 / m36 | $48 / $27 / $53 | $48 / $27 / $765 |
| CoC/PfC sabotage (worst case) m12 / m24 / m36 | 2.25 / 0.20 / 0.048 | 2.25 / 0.22 / 0.19 |
| CoC/PfC copy-only m12 / m24 / m36 | 4.47 / 2.43 / 4.07 | 4.47 / 2.65 / 16.6 |
| months 1–36 ≥ 1.5, sabotage / copy-only | 37% / 100% | 38% / 100% |
| crash −80% at m6, at m7 (paired) | requirement $ ×0.21, attack $ ×0.19, sabotage ×0.25 | the same: burn term not yet binding |
| crash −80% at m18, at m19 | requirement UNB ×1.00, requirement $ ×0.20, attack $ ×0.19 | requirement UNB ×3.44, requirement $ ×0.71, attack $ ×0.21, sabotage ×0.28 |
| pump ×5 at m6 / m18 | requirement $ ×4.57 / ×4.92 | ×4.57 / ×4.90 |
| loan losses, % of reserve | – | 0.000% (3.6 loans per run, all recalled or repaid) |
| farmer $ per loaned seat (m6) | – | ∞ under record-first review |
| buying a seat instead (m6 net loss per identity) | $3.78 | $3.78 |
| honest UNB locked m12 / m36 (founder's part m36) | 27M / 26M (17M) | 28M / 88M (66M) |
| vacant seat load / seats reassigned by m36 | 0 / 0 | 0% / 23 (16 on the busiest 1% of routes) |
| price m36 (median) | $0.0011 | $0.0040 |

### Findings

**1. Change 1 can protect revenue or keep honest holders solvent, not both.** (`tables.md` §8.1)
- **Honest side.** A seat earns 1% of its route's fees a month (5% to 5 holders) and must lock m × 5% of them in UNB. So its yield is 2.4 / m a year, whatever the price:
  - buying the shortfall pays only for m ≤ 13 (10% capital + 2 × 4% pool fee);
  - holding UNB already owned pays only for m ≤ 24.
- **Attacker side.** The sabotage CoC/PfC is about 0.15 × m × the attacker's round-trip loss rate, which is 10–15% in this pool. Reaching 1.5 needs m ≈ 70–100.
- **The sweep agrees:**

  | m (floor 50k) | sabotage m24 / m36 | vacant seat load m36 | requirement $ m36 (mean) |
  |---|---|---|---|
  | 0 (REC) | 0.23 / 0.043 | – | $120 |
  | 10 | 0.23 / 0.15 | 0% | $1,925 |
  | 30 | 0.39 / 0.43 | 45% | $3,362 |
  | 100 | 0.91 / 1.25 | 82% | $5,803 |
  | 300 | 1.65 / 3.11 | 94% | $16k |

  - Only m = 300 reaches ≥ 1.5 through m36 in most months (85%).
  - At m = 300, 91–94% of the fee-weighted seat load has no holder who can fund it.
- **What would close the gap:** withholding must be slashable. With a full forfeit the loss rate is 1, and m ≈ 10 already gives about 1.5. Eviction and slashing for withholding (§38.4) are not modelled.

**2. Change 1 does not help copy-only.**
- A copy-only attacker drops the busy seats and keeps the quiet ones its floor covers, so copy-only is set by the floor and the honest seat count, as before.
- **Floor 10k fails** at every m: copy-only 1.1 at m12, 0.6 at m24. **Floor 50k is needed.**
- Copy-only is higher at m36 under PROP (16.6 against 4.07) only because honest holders buy UNB for their seats and raise the price.

**3. It is pure UNB and still roughly dollar-stable where the burn term binds.** (§8.2)
- **After a crash** the same fees burn about ×4.9 the UNB. Where the burn term binds, the requirement rises ×4.9 in UNB and stays ×1.0 in $. Example: m = 100, crash at m18: requirement UNB ×4.93, $ ×1.01, attack $ ×2.48.
- **Where the floor binds**, nothing changes: crash ×0.21 in $, as in §48. At m = 10 the floor binds for most positions until about m24.
- **The copy-only ratio still falls** about ×0.27 after a crash, because copy-only is floor-bound.
- **Pumps:** ×5 lowers the burn-tied requirement ×0.20 in UNB, ×1.0 in $.

**4. Pumping to lower the requirement does not pay.** (§8.3)
- Holding ×2 for 30 epochs against the noise reversion costs $65k–$90k to m24 and $180k–$250k at m36. That cost is the reversion traders' profit.
- **Gain on the 50% capture:** $0–$2k to m24, $0.3k–$17k at m36.
- **Gain on the busiest route's 3 seats:** under $2k at m = 10.
- The weak spot is the 30-epoch window. The requirement lags the price by up to 30 epochs, in both directions.

**5. Busy routes and honest lock.**
- **Under PROP (m = 10):**
  - 23 seats reassigned per run by m36, 16 of them on the busiest 1% of routes;
  - no vacancies;
  - honest UNB locked 88M at m36 against 26M, 66M of it the founder's top-ups from its own UNB;
  - honest indexers buy about $194k of UNB from the pool by m36 (mean).
- **Costs:**
  - the founder stays above 33% of bonded stake to m48 in 83% of seeds;
  - the median newcomer requirement at m36 is $765 against $53;
  - newcomers bonded at m24: 72% against 76%.
- **At m ≥ 30**, 9k–340k seat reassignments and vacancies of 12–94% of the load.

**6. Change 2 does nothing for honest newcomers in this design.** (§9)
- **Why:** 3 accepted 50k-UNB bounties already fill a 50k bond, because the zero-stake start fills the bond from bounty UNB first. Under phase C, nobody can earn 3 accepted bounties after month 12, which is exactly when newcomers stop filling.
- **Bonded within 30 days, m12 cohort:** 6% with or without loans at 50k, 150k or 500k a day, or a 10% cap.
  - With the 1-bounty gate it is still 6% (15 loans per run).
  - With 10k bounties, 9% with or without loans.
  - Phase A without loans: 61% (filled by bounties: 70%).
- **The caps never bind:**
  - at most 0.02% of the reserve is outstanding (3% if buyer bounties count);
  - losses are 0: every loan is repaid or recalled in full, since honest bonds are never slashed.
- **Farming a loaned seat costs:**

  | junk acceptance e, review order | $ per loaned seat (m1–m12) |
  |---|---|
  | e = 2%, random | $3.6k–$6.7k |
  | e = 10%, random | $540–$1k |
  | e = 10%, junk first | $160–$300 |
  | record-first, or e = 0 | ∞: junk is never reviewed while honest capacity exceeds the posted bounties |

  - If buyer-funded bounties count toward the 3, a wash path (self-funded bounties) costs **$10.5 a seat**: $5.2k for the 500 identities of a 50% capture, at most 3 a day under a 150k budget.
  - Buying a seat and selling it back costs $3.8 an identity, so loans never open a cheaper attack than the pool.
  - **Count only reserve-paid acceptances.**

**7. Change 3: the earmark protects the price, distribution and attack cost.** (§10, PROP otherwise)
- **Confirmed:** with the earmark on and no sell variant, the founder sells 0 UNB (asserted in every run).
- **Earmark not enforced, founder sells 1% / 5% a month:**

  | | earmark kept | sells 1% / month | sells 5% / month |
  |---|---|---|---|
  | price at m12 | $0.00054 | $0.00034 | $0.00013 |
  | newcomer requirement $ at m12 | $27 | $17 | $7.7 |
  | 50%-capture attack $ at m12 | $17k | $10k | $3.7k |
  | copy-only at m12 | 4.58 | 2.92 | 1.27 (fails) |
  | sabotage at m12 | 2.25 | 1.42 | 0.62 |
  | founder bonded < 50% | m43 | m30 | m21 |

  - The founder falls below 50% bonded earlier because, short of its own UNB, it stops topping up its seats.
- **Earmark enforced, founder tries 5% a month:** sales are capped at its vested own part. 66M UNB by m36, nothing before m12, so the price at m12 is unchanged.

**8. Sensitivity (PROP, §12).**
- **Low demand** (`g1` telemetry path and `low`):
  - sabotage 1.82 / 1.68 at m24 / m36 on `g1`;
  - ≥ 1.5 in 92–94% of months;
  - the burn term never binds.
- **Lending variant:** sabotage with borrowed UNB 0.87 at m12 and 0.054 at m36 (REC 0.87 / 0.016). Lending still undercuts buying.
- **Without honest seat buys:** 39% of the load is vacant at m36.
- **Without founder top-ups:** 30% vacant, and the founder is under 50% of bonded stake at m27.
- **Pool depth $25k and 200 seats** fail copy-only as in REC.

### Settings

**Best settings found:**

| setting | value | reason |
|---|---|---|
| m (change 1) | **10** | The only tested value where every busy seat stays funded: 0% vacant; holders buy because 2.4 / m ≥ 18% a year. Sabotage at m36 is 0.19 against 0.048. Higher m buys sabotage ratio only by leaving most busy seats unheld. |
| floor | **50k** | 10k fails copy-only from month 1 at every m. |
| loan caps (change 2) | **150k UNB a day, ≤ 30% of the reserve** | No tested cap ever binds. 150k a day bounds a wash farmer to 3 seats a day. Count reserve-paid acceptances only. |

**What fails:**
- Sabotage CoC/PfC ≥ 1.5 through m36 at any m with honest seats funded. PROP is below 1.5 from **m14**, as REC is.
- Change 2's purpose: no gain in newcomers bonded under phase C. The gate is unreachable exactly when it is needed.
- Newcomer cost at m36 under change 1: requirement $765 median, $1,760 mean, against $53 / $115.
- The founder's bonded share stays above 33% to m48 in most seeds, because it tops up its seats.

**Proposal limits (in addition to "Limits" below):**
- Seat counts are redrawn monthly, not tracked route by route.
- A vacant seat's fees go to its route's other holders.
- The attacker's even spreading of the load over its identities is its cheapest case.
- Eviction and slashing for withholding are not modelled. That is the lever finding 1 points to.
- Loan eligibility uses a discrete winner draw, while rewards stay pro rata.
- Honest loans are never slashed, so loan losses are 0 by construction.
- The farmer is priced analytically, not simulated.

## Lean cross-check

- `crosscheck.py` evaluates every expression in `formal/launch_defs.json` on 20,000 random inputs. Each runs against the sim's integer twin: bondNext, joinPrice, closePrice, buyCost, kCheck, linear and front-loaded release, genesis. It runs the 25 test vectors that apply (shrunkRate is C16, outside this sim) and checks the proved ledger invariants on random operation sequences.
- **Result: 0 mismatches.**
- It also checks the sim's float twins against the integers, and these properties:
  - buyCost accepted by kCheck and tight to one unit;
  - 2·cost(d) ≤ cost(2d) + 1;
  - splits sum exactly with the burn taking the remainder;
  - match ≤ 5%;
  - per-bounty reserve payments within budget and reserve;
  - reserve outflow ≤ 20%.
- The daily loop uses float twins. Its J̄ is the exact mean, where Lean's integer J̄ floors it.
- **Proposal (part 3).** `formal/launch_defs.json` now exports `seat_bond`, `starter_loans` and `founder_split` (UnbLaunch §7–9).
  - **Expressions:** every one is evaluated on 20,000 random inputs against the sim's integer functions:
    - `burnShare`, `unbOut`, `seatReq`, `capOf`;
    - the `issue(w, x)` guard text itself, against `loan_issue_int`;
    - `treasuryVested`, `splitFounder`.
  - **Test vectors:** all 15 run through the sim:
    - `unbOut`, `burnShare`;
    - `burned30`, including the requirement after a price fall;
    - `walletReq`, `seat_run`;
    - both `starter_loans` books, recall and fraud;
    - `treasuryVested`, `splitFounder`.
  - **Random runs:** random loan-book sequences check what Lean proves:
    - reserve + outstanding + burned + rewards conserved;
    - outstanding ≤ cap;
    - a day's issuance ≤ budget;
    - no loan below the gate.
  - **Result: 0 mismatches.**
- **Where the sim and Lean differ, on purpose (proposal):**
  - **Floor.** Lean's `walletReq` puts the floor on every seat: the sum of max(floor, m × burn). The sim puts it once per wallet: max(floor, the sum of m × burn), and `wallet_req_perseat_int` is the Lean form, checked equal.
    - The per-seat form locks 5 × R × floor network-wide. At a 50k floor that is 0.16B UNB at launch, 1.8B at m24 and 2.8B at m36 (median map 643 / 7,231 / 11,330 routes), so it cannot be posted (see Proposal, change 1).
    - With one seat the two forms are equal.
  - **Founder split.** Lean's `founder_split` bonds the founder's seats from the earmark and passes a handed-over bond to the new holder. The sim bonds the seats from the founder's wallet and returns a handed-over bond to it. In both, nothing earmarked reaches the pool.

## Limits, bluntly

- **Assumptions:**
  - The demand path is an assumption (+25% a month for 42 months). Price and bond $ after month 36 are driven by it and are not meaningful: m48 price median $0.048, 90% band $0.0018–$17.
  - Bounty volume (10% of fees), indexer arrival and churn, reservation pay, sell share and junk-acceptance error are all assumptions.
  - Treasury/investors never sell.
  - The founder never sells in the base, and its LP is locked.
- **Exogenous traders:**
  - Their noise trades and shocks are abstract. Their bucket ends up to −72M UNB: UNB the model lets them sell without holding.
  - The crash is a stress test. Whether anyone could sell that much is reported separately (crash feasibility).
- **Attacks:**
  - The attacker buys in one block from the current pool, with no other trades between purchases. It does not buy OTC from indexers.
  - Placement grinding (calc R1) is not applied. Capture assumes random ring positions (a beacon).
  - Bribery of honest holders is not modelled; the design has no answer to it (§45).
- **Map:** map size is calc's network path plus bounty routes. Paid demand does not respond to map size or price.
- **Capacity:** the capacity cap ($2 + 0.2 × clean fees) is not applied. At modelled earnings it rarely binds.
- **Proxies:** the sabotage proxy ignores withholder eviction. The copy proxy uses the model-driven rebuild cost; the scripted one ($0.00017) would make copying worth almost nothing.
- **Farming:**
  - one optimising farmer;
  - honest builders never submit junk;
  - the founder's review capacity is unlimited;
  - buyer-bounty front-running is not modelled.
- **Not modelled at all:** taxes, legal outcome, and the securities question.

## Parameters (every input; label and source)

Defaults as in `sim.PARAMS`. The scenario base in `run.py` adds `sub_deposit = 0.10`; REC overrides are listed above.

| name | value | label | source |
|---|---|---|---|
| `months` | 48 | MODEL | brief: 48 months, daily epochs (1 epoch = 1 day, calc capacity.vest_epochs) |
| `supply` | 1,000,000,000 | DOCUMENTED | calc/params.toml supply.total_unb: §12 Table 14 |
| `reserve_share` | 0.2 | DOCUMENTED | calc/params.toml supply.reserve_share: Annex B Draft 56: 20% rewards reserve (24 Oct 2026) (§48.1: the 20% rewards reserve goes to bounty rewards) |
| `founder_share` | 0.65 | DECIDED (value swept) | §48.1 'me owning majority of unb'; brief sweeps 51 / 65 / 80%. Includes the UNB the founder seeds into the public pool (founder = sole LP, ASSUMPTION; LP locked) |
| `founder_keep` | 0.1 | ASSUMPTION | share of supply the founder keeps after distributing; calc flywheel.founder_cap (0.10, DECIDED for the earned-release design) used as the reference point |
| `launch_price` | 0.001 | DOCUMENTED | calc/params.toml supply.launch_price: spec §20.3: $1M FDV planning value, never public |
| `pool_depth_usd` | 100,000 | ASSUMPTION | calc/params.toml pool.depth_usd: assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k (USDC side at launch; pool UNB = depth / launch price) |
| `pool_fee` | 0.04 | DOCUMENTED | calc/params.toml fees.pool_fee: Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026) |
| `treasury_cliff` | 12 | DOCUMENTED | calc/params.toml treasury.cliff_months: A24 (treasury / investors = 80% - founder share; vests, never sells (ASSUMPTION)) |
| `treasury_linear` | 36 | DOCUMENTED | calc/params.toml treasury.linear_months: A24 |
| `vol_month` | 0.6 | ASSUMPTION | calc/params.toml shock.vol_month: assumption: monthly volatility of a new small-cap token (exogenous noise trades, daily sd = vol / sqrt(30.44)) |
| `noise_revert` | 0.1 | ASSUMPTION | calc/params.toml pool.revert_per_day: assumption: share of a price gap other traders close per day (noise traders unwind this share of their accumulated price offset a day) |
| `crash` | -0.8 | DECIDED | calc/params.toml shock.crash: Lewis 26 Oct, red team S6 (stress size) (persistent: the seller does not buy back (ASSUMPTION)) |
| `pump` | 4.0 | DECIDED | calc/params.toml shock.pump: Lewis 26 Oct: +5x means price x5 (= +400%) (price x5, persistent) |
| `shock` | none | MODEL | none / crash / pump |
| `shock_month` | 6 | MODEL | brief: month 6 or 18 |
| `demand_path` | demand | MODEL | demand = calc [demand] (the calculator's default demand path); g1 = calc network path paid use (prod telemetry loop); low = calc holding.demand_low_usd_month flat |
| `demand_start` | 200 | ASSUMPTION | calc/params.toml demand.start_usd_month: red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01 |
| `demand_arrival` | 6 | ASSUMPTION | calc/params.toml demand.arrival_month: assumption: month paid demand starts growing |
| `demand_growth` | 0.25 | ASSUMPTION | calc/params.toml demand.growth_month: memory 24 Oct: +25%/month case (a scenario, not a measurement) |
| `demand_growth_sd` | 0.05 | ASSUMPTION | Monte Carlo spread of the monthly growth rate across seeds |
| `demand_level_sd` | 0.3 | ASSUMPTION | Monte Carlo spread of the level (g1, low paths) across seeds, log sd |
| `demand_daily_sd` | 0.2 | ASSUMPTION | day-to-day log noise on paid use |
| `demand_low` | 20.0 | ASSUMPTION | calc/params.toml holding.demand_low_usd_month: assumption: the low-demand case, paid $ a month held flat (= demand.start_usd_month's lo end, growth 0) |
| `fee_split` | 55/30/5/5/5 | DOCUMENTED | spec §47.2 (contributor / website / burn / platform / serving holders) |
| `bounty_split` | 90/5/5 | DOCUMENTED | spec §42.1 (builder / burn / platform) |
| `match_m` | 0.05 | DOCUMENTED | spec §42.4: match <= 5% of the UNB the bounty bought |
| `bounty_share` | 0.1 | ASSUMPTION | buyer-funded bounties posted, as a share of paid fees (no data) |
| `bounty_usd` | 20.0 | ASSUMPTION | buyer bounty per route; spec §42.4's worked example uses $20 |
| `reserve_bounty_unb` | 10,000.0 | ASSUMPTION | founder-directed reserve bounty per accepted route (= $10 at the $0.001 planning price); swept 2k / 10k / 50k |
| `reserve_budget_day` | 136,893.0 | ASSUMPTION | reserve UNB a day for bounties and match: 200M / 1,461 days spends the reserve in exactly 48 months; swept |
| `phase` | C | MODEL | A = founder-directed only; B = match only; C = A for the first phase_T months then B |
| `phase_T` | 12 | ASSUMPTION | months of founder-directed bounties in phase C |
| `bond_B0` | 10,000.0 | ASSUMPTION | start price B_0 in UNB; §33.2's $10 at the $0.001 planning price; swept |
| `bond_floor_ratio` | 0.2 | DOCUMENTED | floor F = B_0 / 5 (§33.2: $2 floor on a $10 start, unit changed to UNB by §48.1) |
| `bond_alpha` | 0.125 | DOCUMENTED | calc/params.toml capacity.bond_alpha: spec §33.2: price reaction alpha = 0.125 a day against the 30-epoch mean join rate (at least 20) |
| `jbar_min` | 20 | DOCUMENTED | §33.2: J-bar at least 20 |
| `jbar_window` | 30 | DOCUMENTED | §33.2: mean over the last 30 epochs |
| `zero_stake` | True | DOCUMENTED | §38.3: the bond fills from bounty UNB first, then the withheld half of USDC claims (§41.1); False = posted start: buy the bond from the pool on joining |
| `withheld_share` | 0.5 | DOCUMENTED | calc/params.toml pledge.withheld_share: Annex B: 50% of each claim into a short pledge (§41.1: half of each USDC claim swapped into the bond while short) |
| `vest_days` | 14 | DOCUMENTED | calc/params.toml capacity.vest_epochs: spec §33.2: claims vest 14 epochs (1 epoch = 1 day) (claims and bounty UNB withdrawable after 14 epochs) |
| `unbond_days` | 30 | DOCUMENTED | calc/params.toml pledge.unbond_epochs: Annex B, proposed |
| `genesis_at_floor` | False | MODEL | variant: the founder's genesis seats post the floor price F instead of B_0 |
| `handover` | False | MODEL | variant: the founder unbonds one seat for each indexer that completes a bond, keeping founder seats + bonded indexers at the launch seat count (never re-bonds); the unbonded UNB returns to its wallet |
| `genesis_exempt` | True | ASSUMPTION | the founder's launch seats are genesis bonds at B_0 and do not count as joins |
| `founder_seats` | 200 | ASSUMPTION | calc/params.toml seats.honest_seats: assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0 (founder's bonded seat wallets at launch; swept 50 / 200 / 1,000) |
| `founder_routes` | 643.072 | MEASURED | map.sites0 x map.routes_per_site = 643 routes at launch, all the founder's (market.founder_share = 1.0, DECIDED) |
| `schedule` | matched | MODEL | linear24 / linear48 / front (50% by month 12, the rest linear to 48) / matched (released 1:1 with bounty UNB delivered) |
| `front_share` | 0.5 | ASSUMPTION | front-loaded schedule: share released by front_T1 (Lean frontRelease s; its test vector uses 50% by month 12 of 48) |
| `front_T1` | 12 | ASSUMPTION | front-loaded schedule: months to release front_share; the rest is linear to month 48 |
| `matched_k` | 1.0 | ASSUMPTION | founder UNB released per bounty UNB delivered under the matched schedule |
| `founder_sell_month` | 0.0 | MODEL | variant: founder sells this share of its wallet a month into the pool |
| `C0` | 19 | ASSUMPTION | calc market.contributors - 1 (founder plus ~19) |
| `organic` | 2.0 | ASSUMPTION | calc/params.toml flywheel.organic_contributors: assumption: contributors a month who arrive without referral, at full attraction (indexers a month at full attraction) |
| `speed` | 0.15 | ASSUMPTION | calc/params.toml flywheel.contributor_speed: assumption: most a contributor base can grow in a month by referral when pay is far above reservation (referral growth at full attraction) |
| `churn` | 0.05 | ASSUMPTION | calc/params.toml flywheel.churn: assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above) (doubled when pay collapses, 0 when far above reservation) |
| `elasticity` | 1.0 | ASSUMPTION | calc/params.toml flywheel.elasticity: assumption: elasticity of contributor attraction to pay / reservation pay |
| `reservation_usd` | 100.0 | ASSUMPTION | flywheel.entry_cost_usd / flywheel.payback_months = $100 a month |
| `indexer_pool` | 100,000 | ASSUMPTION | calc/params.toml flywheel.contributor_pool: assumption: people who could ever contribute; needs Lewis's number |
| `routes_per_indexer` | 20.0 | ASSUMPTION | calc/params.toml flywheel.routes_per_contributor_month: assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept rou... |
| `w_sigma` | 1.0 | ASSUMPTION | lognormal sd of indexer productivity (share of fees and bounties) |
| `sell_share` | 0.5 | ASSUMPTION | share of earned UNB indexers sell once vested (brief sweeps 0-80%; calc market.earner_sell_share = 0.8) |
| `max_indexers` | 80,000 | MODEL | array size |
| `junk_accept` | 0.02 | ASSUMPTION | founder's junk-acceptance error e (brief: 0 / 2% / 10%) |
| `p_claw` | 0.5 | ASSUMPTION | calc/params.toml attack.p_detect: assumption: chance fraud is proven and the bond burned (share of accepted junk caught inside the 14-epoch vesting window and forfeited (burned)) |
| `gas_usd` | 0.006 | DOCUMENTED | calc/params.toml gas.write_usd: §12: about $0.006 per write observed on Arc (paper's observation, not re-measured here) (one submission or listing write) |
| `review_order` | random | ASSUMPTION | order the founder reviews submissions for a bounty: first = junk first (worst case, junk is fast), random, record = wallets with a delivery record first (junk reviewed only on bounties no honest indexer delivered) |
| `sub_deposit` | 0.0 | MODEL | variant: deposit per bounty submission, share of the bounty, forfeited if rejected |
| `capital_apr` | 0.1 | ASSUMPTION | calc/params.toml identity.capital_apr: assumption: attacker's cost of capital |
| `lock_days` | 67.0 | DECIDED | calc lock_days(pos.activation_epochs 7, attack.hold_months 1, pos.unbond_epochs 30) = 67 days |
| `record_usd` | 0.2 | DOCUMENTED | a seat needs a payer record: refund.min_lines 20 x fees.fee_usd $0.01 |
| `register_usd` | 0.006 | DOCUMENTED | calc/params.toml ring.register_usd: §12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write) |
| `rebuild_model` | 0.126 | MEASURED | calc/params.toml mapvalue.rebuild_model_usd: sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2... |
| `rebuild_scripted` | 0.00017 | MEASURED | calc/params.toml mapvalue.rebuild_scripted_usd: sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68)... |
| `hold_months` | 1.0 | ASSUMPTION | calc/params.toml attack.hold_months: assumption: how long a captured seat set is held (attacker's choice) (sabotage proxy: a captured set withholds keys this long) |
| `margin` | 1.5 | DECIDED | calc/params.toml pos.coc_pfc_margin: Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5 |
| `borrow_apr` | 0.2 | ASSUMPTION | calc/params.toml lending.borrow_apr: assumption |
| `borrow_share` | 0.05 | ASSUMPTION | calc/params.toml lending.borrow_share_supply: assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply') |
| `sybil_k` | 1,000 | MODEL | brief: 1,000 Sybil identities |
| `seat_m` | 0 (PROP 10) | MODEL (value swept) | change 1: seat requirement = max(floor, m × UNB the route's fees burned over the last 30 epochs); 0 = off (§48 rule); swept 10 / 30 / 100 / 300 |
| `seat_grace_days` | 7 | ASSUMPTION | change 1: a short holder keeps the seat while at most 7 epochs have passed since it first fell short (Lean `seatEpoch`), then the seat is reassigned with no forfeit |
| `route_zipf_s` | 1.1 | ASSUMPTION | calc/params.toml market.zipf_s (assumption: E6): route r's share of paid use, and so of the burn; swept 0.6 / 1.5 |
| `seat_founder_topup` | True | ASSUMPTION | change 1: the founder tops its seats up from its own (non-earmarked) UNB and unbonds any excess |
| `seat_buy` | True | ASSUMPTION | change 1: a short indexer uses its free UNB, then buys the rest from the pool if the seat's holder fees pay ≥ capital_apr + 2 × pool fee a year on it |
| `loan` | False (PROP True) | MODEL | change 2: reserve-lent starter bonds |
| `loan_min_bounties` | 3 | DECIDED (proposal) | change 2: accepted bounties, vested 14 epochs, before a wallet may borrow |
| `loan_count_buyer` | False | MODEL | change 2 variant: buyer-funded bounties count toward the 3 (default: only reserve-paid, founder-directed ones) |
| `loan_idle_days` | 14 | DECIDED (proposal) | change 2: recalled after 14 epochs with no accepted bounty and no served seat (holder fees) |
| `loan_cap_share` | 0.30 | DECIDED (proposal) | change 2: outstanding loans ≤ 30% of the reserve's balance (Lean `capOf`); reserve rewards wait while the cap binds (Lean `bountyOK`) |
| `loan_budget_day` | 150,000 | ASSUMPTION (value swept) | change 2: UNB lent a day at most (3 floor bonds); swept 50k / 150k / 500k |
| `earmark` | False (PROP True) | MODEL | change 3: the distribution UNB reaches indexers only by bounty grants and hand-over. The founder may sell only its own part (its 10% keep) as that vests (cliff 12, linear 36; Lean `founder_split`). False keeps the §48 founder-sells variant unrestricted |
