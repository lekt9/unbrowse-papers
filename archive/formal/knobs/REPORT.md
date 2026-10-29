# Reflexive channels: does token price spark the flywheel? (2026-10-22)

**Answer: no, not through price.** The best setting gets a spark in 9.5% of worlds. That spark
comes from the mining subsidy reaching small, costly worlds. A rising price is not the cause.
Run: 200 worlds x 365 days, 2,700 old settings + 57,600 reflexive settings (576 gate-passing x 100 new-knob combos).

Spark = real (not self-dealt) paid $/day on day 365 >= 1.5x the same world, same setting, pool off.

## Top settings vs v49

| Setting | P(spark) | price med | price p10 | farmed (med) |
|---|---|---|---|---|
| Best: USDC via UNB, burn 5%, lock 10%, 50/40/10, 3-mo pledge, withhold 50% + pool 10% flat, anti-Sybil on, airdrop 10% vested, treasury cliff | 9.5% | x4.31 | x0.37 | 0.43% |
| Same, airdrop 5% instant | 9.0% | x4.61 | x0.42 | 0.56% |
| Same, airdrop 10% instant + treasury milestones | 8.5% | x5.57 | x0.44 | 0.59% |
| v49 + pool 10% flat + anti-Sybil on (best v49 variant) | 4.0% | x4.37 | x0.40 | 1.90% |
| **v49** (USDC, 60/30/10, 1-mo pledge, withhold 50%, no pool) | 0% (by definition) | x5.33 | x0.44 | 0% |

All of the top 10 use pool 10% flat, anti-Sybil on, burn 5% and split 50/40/10. Only 12% of pool-on settings reach P(spark) >= 5%.

## Why price is not the cause (attribution, same worlds)

- **Price channel cut.** Mined UNB is valued at launch price instead of market price. P(spark) goes 9.5% -> 9.0% (v49+pool: 4.0% -> 3.5%), so the price adds about 0.5 points.
- **Pool-on price was above pool-off in only 7 of the 19 spark worlds.** The pool lowers price: median x5.65 with no pool, x4.99 with 10% flat. Miners sell their share.
- **Where sparks happen.** Spark worlds have median launch demand of $51/day (all worlds: $533) and route cost of $0.10/route/day (all: $0.03). The subsidy matters where fees can't keep routes alive. In big worlds coverage is already saturated, so a pool can't add 1.5x.
- **Attention without a pool.** Momentum buyers who become paying teams lift v49's day-365 usage >= 1.5x (vs attention off) in 9.5% of worlds. This is the one price-driven usage channel, and it rests on assumed parameters: a $250 ticket, 0-2% conversion and $2-50/day per team.

## Marginal effect of each new knob (mean P(spark) over pool-on settings; median price)

| Knob | P(spark) | price med | p10 | farmed |
|---|---|---|---|---|
| pool 0 / 5% flat / 5% halving / 10% flat / 10% halving | 0 / 3.27 / 2.52 / 3.60 / 3.11% | x5.65 / 5.30 / 5.13 / 4.99 / 4.73 | 0.43 / 0.41 / 0.39 / 0.39 / 0.35 | 0 / 0.11 / 0.71 / 1.54 / 1.87% |
| anti-Sybil off -> on | 2.87 -> 3.38% | x5.02 -> 4.95 | 0.39 -> 0.38 | 1.41 -> 0.66% |
| airdrop 0 -> 10% (instant ~ vest) | 3.08 -> 3.15% | x5.56 -> 4.74-4.82 | 0.45 -> 0.35 | 1.22 -> 0.91% |
| treasury cliff -> volume milestones | 3.23 -> 3.02% | x4.34 -> 5.71 | 0.36 -> 0.42 | 0.95 -> 1.10% |
| burn 0 -> 5% (raises wash cost) | 2.94 -> 3.33% | x4.82 -> 5.20 | 0.38 -> 0.39 | 1.40 -> 0.75% |

Readings:
- The pool buys a little usage and costs price.
- Halving is worse than flat. It front-loads emission while worlds are smallest, which is exactly when washing pays.
- Treasury milestones are the biggest price lever, at +32% median.
- Airdrops only cost price. Vesting makes no difference at these sizes.
- Farming stays small in the median: worst setting median 6.9% with anti-Sybil off, 2.9% with it on. Washing still paid on 31-57% of days in the top settings.

## Proofs (Knobs.lean, no `sorry`, axioms only propext + Quot.sound)

New:
- `pool_no_issuance`: pool releases + remainder = the pre-minted pool, under any daily schedule.
- `pool_released_le`: releases never exceed the pool.
- `wash_unprofitable_with_pool`: a self-dealer never profits if the pool reward per call is at most burn + platform cut.
- `wash_profits_above`: the bound is tight. A dealer holding all stake profits as soon as the reward exceeds it.
- `wash_no_pool_case`: the old result is the reward = 0 case.

All old theorems are unchanged. The four gates are unchanged: 576/2,700 pass, as before.
The simulator's farming switches on only above this bound.

## Model (assumptions that drive the numbers)

- Supply = 2x the pool's launch UNB, so the AMM float is 50% of supply.
- Emission is per day, split pro rata over paid volume: flat = pool/730 per day; halving = pool/180 halving every 90 days.
- Miners keep a world share U(0.2,0.8). Route growth counts mined UNB at market price.
- Farm share = farmMax U(0,0.4) x clamp(reward per $ / wash cost - 1, 0, 1), using the previous day's reward. Anti-Sybil caps farm share at 5% for a 3% demand haircut. Farmed volume pays burn + platform, sells all its UNB and adds no coverage. It does count toward treasury milestones, because farmed accounts pass as unrelated.
- Momentum = U(0,1%) of pool USDC per day per unit of 30-day log return (clamped +-0.5). Buyers convert at U(0,2%) to teams spending logU($2,$50)/day, with 0.5%/day churn.
- Airdrop recipients sell U(0.2,0.9) of their unlocks. Instant airdrops are sold over 10 days.
- Treasury = 10% of supply and sells half of each unlock over 90 days. Unlock is either a day-180 cliff or 25% at each counted $0.1M / $1M / $10M / $100M.
- Treasury proceeds and airdrop holders don't feed demand (not modelled).
- The new channels change the old sweep's numbers. v49 usage moves from x11.9 to x13.7 from attention teams, and price from x5.05 to x5.33.
- `knobsmc 200 --legacy` switches every new channel off and reproduces the previous results.csv byte-for-byte (checked with cmp).

## Files and commands

- `results.csv`: old 2,700-setting sweep, new channels at defaults.
- `results_reflexive.csv`: 57,600 rows, P(spark), price med/p10, farmed share, wash-profitable days.
- Run: `lake build && .lake/build/bin/knobsmc 200`. Takes 18 min on 10 threads.

---

# Organic difficulty: does a site market change the answer? (2026-10-22)

**Answer: no. Price still does not spark the flywheel.** Best P(spark) is 8.5% (was 9.5%). Cutting the price channel leaves it at 8.5%. The spark still comes from the pool subsidy, and it is weakened, not helped, by organic emission and by a realistic site market.

Run: 200 worlds x 365 days, 576 gate-passing settings x 300 new-knob combos = 172,800 settings (`results_organic.csv`, 2,700 base rows in `results_sites.csv`, log `run_organic.log`, EXIT 0). Gates unchanged (576/2,700). Spark = real paid $/day on day 365 >= 1.5x the same world with the pool off.

## What changed in the model

- Sites have Zipf-Mandelbrot call popularity, world exponent a ~ U(1.1, 2.0). Routes map to the most popular sites first. Entry and exit follow the frontier site's income, not the average.
- Contest: pass rate first, then price. Stake is pass/fail only (Knobs P8 `pick_ignores_stake`).
- Challenger share (0/5/10%): that share of a contested site's calls goes to challengers. A challenger arrives about every 90 days per slot and needs 30 days (5%) or 15 days (10%) of record.
- Breaks: logU(0.001, 0.02) per site per day. An uncontested break costs fixDays of calls. The reopened site goes to a newcomer.
- Emission: halving replaced by `organic`, a fixed UNB per verified paid $ set to the flat schedule's day-0 rate, no clock.
- `--legacy` is byte-identical to the previous binary. `--v1 --no-reflexive` reproduces `results.csv` byte-for-byte.

## Top settings vs v49

Newcomer share = newcomer routes' share of route income. Launch ratio = a launch route's income over a newcomer route's.

| Setting | P(spark) | P(lift>=1.1x) | price med | price p10 | farmed | newcomer share | launch ratio |
|---|---|---|---|---|---|---|---|
| Best: USDC, burn 5%, lock 10%, 50/40/10, 3-mo pledge, withhold 50%, pool 10% flat, chal 10%, anti-Sybil, airdrop 10% vested, cliff | 8.5% | 23.0% | x3.84 | x0.28 | 0.88% | 67.7% | x8.0 |
| Same via UNB | 8.5% | 22.5% | x3.90 | x0.35 | 0.71% | 67.2% | x8.4 |
| Same, chal 5% | 8.5% | 22.5% | x3.84 | x0.28 | 0.86% | 62.9% | x8.3 |
| Best with organic emission (pool 10%, chal 10%, milestones) | 6.0% | 13.0% | x5.69 | x0.42 | 1.24% | 67.5% | x7.9 |
| **v49 plain, chal 0%** | 0% | 0% | x4.85 | x0.41 | 0% | 49.9% | x10.7 |
| v49 plain, chal 5% | 0% | 0% | x4.85 | x0.41 | 0% | 65.2% | x9.5 |
| v49 plain, chal 10% | 0% | 0% | x4.85 | x0.41 | 0% | 68.6% | x9.1 |
| v49 + 10% flat pool + anti-Sybil, chal 0% | 5.0% | 13.5% | x4.12 | x0.35 | 2.35% | 49.1% | x12.0 |
| v49 + 10% flat pool + anti-Sybil, chal 5% | 5.0% | 13.5% | x4.17 | x0.36 | 2.35% | 64.3% | x10.0 |
| v49 + 10% flat pool + anti-Sybil, chal 10% | 5.0% | 13.5% | x4.14 | x0.36 | 2.35% | 69.2% | x9.8 |
| v49 + same pool, organic emission, chal 0/5/10% | 4.5% | 9.5% | x3.85 | x0.32 | 1.29% | 48.5 / 64.1 / 68.3% | x11.3 / 9.6 / 9.2 |
| v49 + flat pool + anti-Sybil + treasury milestones, chal 5% | 5.5% | 15.0% | x5.66 | x0.41 | 2.82% | 65.3% | x10.1 |

Top 10 by P(spark) all use pool 10% flat, anti-Sybil on, burn 2-5%, split 50/40/10, 2-3 mo pledge. Best by median price with the pool off: x7.80 (p10 x0.59, P(spark) 0%).

## Does price cause the spark? Same worlds, one channel cut

| Probe | Best setting P(spark) | v49 + pool P(spark) |
|---|---|---|
| As run | 8.5% | 5.0% |
| Price-blind (mined UNB valued at launch price) | 8.5% | 5.5% |
| Attention off (no momentum teams) | 13.0% | 9.5% |
| Organic emission, same pool | 5.5% | 4.5% |

- Cutting the price channel changes nothing, or helps slightly. Price is not the mechanism.
- Attention off raises P(spark) 8.5 -> 13.0% and 5.0 -> 9.5%. Price momentum pulls in teams that dilute the frontier, not mappers.
- Organic emission cuts P(spark) 8.5 -> 5.5% and P(lift>=1.1x) 22.5 -> 12.5%. Capping organic at the wash bound drops v49's to 0.5%.
- Pool on adds P(spark) mean 4.4-5.0% over pool off at 0%. Pool 10% flat is best, 10% organic is next, 5% organic is worst.

## Marginal effects

| Knob | Effect |
|---|---|
| Challenger share 0 -> 5 -> 10% | P(spark) 3.45 -> 3.45 -> 3.46% mean. Price x4.65 unchanged, farmed 0.84% unchanged. Newcomer income share 49 -> 64 -> 69%. Launch ratio x11.3 -> 9.6 -> 9.35. Moves who earns, not whether it sparks. |
| Break rate 0 -> 0.001 -> 0.005 -> 0.02 (best setting) | P(spark) 8.0 -> 8.0 -> 8.0 -> 8.5%. Price x3.84 -> 3.80. Newcomer share 52 -> 56 -> 68 -> 86%. Launch ratio x9.9 -> 9.5 -> 8.2 -> 7.3. Breaks hand newcomers income. They do not change spark or price. |
| Coverage cap 2x (base) -> 3x -> 5x (best setting) | P(spark) 8.5 -> 11.5 -> 15.5%. Usage x9.6 -> 13.7 -> 20.8. Price x3.84 -> 4.77 -> 5.80, p10 x0.28 -> 0.38. Farmed 0.88 -> 0.75 -> 0.57%. Newcomer share 68 -> 75 -> 83%. v49 + pool: P(spark) 5.0 -> 7.0 -> 9.5%, usage x9.7 -> 13.9 -> 22.3. Biggest lever found. |
| Zipf exponent 1.1 / 1.5 / 2.0 (best setting) | P(spark) 0 / 8.5 / 12.0%. Usage x7.4 / 10.0 / 11.4. Flat head (a = 1.1) kills the spark. |
| Emission flat -> organic (10% pool) | P(spark) mean 4.99 -> 4.40%. Price x4.48 -> 4.29. Farmed 2.02 -> 1.93%. |
| Anti-Sybil off -> on (pool on) | P(spark) mean 4.06 -> 4.58%. Farmed 1.58 -> 0.80%. |
| Treasury cliff -> milestones | Price x4.12 -> 5.40, p10 x0.33 -> 0.40. P(spark) 3.36 -> 3.55%. |
| Airdrop 0 -> 10% (pool on) | P(spark) mean 4.44 -> 4.2-4.3%. Price x5.15 -> 4.2-4.3. Costs price, buys nothing. |

## Readings

- The site market does not rescue the token-price story. P(spark) drops from 9.5% (old model) to 8.5%, and v49 + pool moves 4.0% -> 5.0%. Both are within noise of the old conclusion.
- Spark is rare and comes from the pool reaching small worlds, as before. It is not caused by a rising price.
- The coverage cap is the lever worth pulling. 5x raises P(spark) to 15.5% and usage to x20.8. It needs no token.
- Challengers and breaks matter for fairness. They lift newcomers' share of route income from ~50% to ~69-86%. A launch route still earns 7-12x a newcomer route.
- Organic emission is worse than flat on every spark measure here. Likely cause: sell pressure grows with usage. Unverified. The attention-off probe shows momentum teams are the larger drag.
- Farming stays small: 0.7-2.8% of volume with anti-Sybil on. Washing is profitable on 40-67% of days in the top pool-on settings, so the bound still gates it.
- Caveat: n=200 worlds, P(spark) steps in 0.5-point units. Differences under about 1.5 points are not resolved.

## Files

- `results_sites.csv`: 2,700 base settings under the site market.
- `results_organic.csv`: 172,800 rows.
- `run_organic.log`: full output including probes. Run: `lake build && .lake/build/bin/knobsmc 200` (about 70 min).

---

# Demand mechanisms: can UNB create paid demand? (2026-10-24)

Full write-up: `~/work/launch-2026-10-26/sim/demand-mechanisms-2026-10-24.md`. Run: `.lake/build/bin/knobsmc 1000 --demand` (`results_demand.csv`, `run_demand.log`, EXIT 0, 10 min).
New flags in `Ext` (all off by default; `--sites-only 200` reproduces `results_sites.csv` byte-for-byte). New proofs P11-P13 in Knobs.lean (8 theorems, no sorry).

Answer: only integrator distribution grants create lasting paid demand. A 10% grant (wash-safe) gives P(lift >= 1.5x) 7.9% and P(>= 1.1x) 21.8%, 95 days after it stops, at $0.10 per $1 of new paid usage. Site opt-in raises usage x1.11 with no token. Bounties inside the wash bound, rebates and hold-to-discount: about 0.
