# Launch simulation: pure-UNB limits, founder majority, 20% reserve for bounties (27 Oct 2026)

Simulates the start of the network under the owner's decision of 27 Oct 2026 (spec §48). Limits are in pure UNB, with no dollar anchor and no price feed. The founder holds the majority of the 1,000,000,000 UNB at launch and distributes it to indexers over time. The 20% rewards reserve pays bounties. Fees stay in USDC (55/30/5/5/5, §47.2). The 5% burn swaps USDC for UNB and burns it.

It answers §48.2: the allocation, the distribution schedule, how the reserve pays bounties, the bond size in UNB, when the founder falls below 50% and 33%, and pump and crash behaviour.

**Status:** a proposal. Nothing here is decided. Every result is **modelled on assumed inputs** (labels below). Nothing is measured, and nothing is a forecast of price or return.

## Run

```
~/.local/bin/uv run sim/launch-2026-10-27/run.py              # 402 scenarios x 24 seeds = 9,648 runs, ~9 min on 10 cores
~/.local/bin/uv run sim/launch-2026-10-27/run.py --seeds 4    # quick look
~/.local/bin/uv run sim/launch-2026-10-27/sim.py --seeds 2 --set bond_B0=250000 founder_seats=500 handover=1
~/.local/bin/uv run sim/launch-2026-10-27/crosscheck.py       # sim formulas vs formal/launch_defs.json (Lean), ~20 s
```

- Python 3.12, numpy, scipy (PEP 723 headers; `uv` installs them).
- Seeded: seeds 0–23 for every scenario. Shocked and unshocked runs share their random draws, so shock effects are paired.
- Measured run: 543 s on a 10-core laptop (Apple silicon, 10 workers).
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
