# The UNB economy: functions, relations and loops

This page maps the economy the protocol specifies now (spec §68 to §91; `protocol/spec` chapters 4, 6, 8 and 9). It covers the functions that move money, how each one feeds the next, and the loops they close. `calc/economy.py` implements every function and loop below. Questions V1 to V10 measure them (`python3 -I calc ask V9`). Lean proves the contract functions (`formal/`). Protocol numbers come from `protocol/params.toml` by key. The model's own inputs are `calc/params.toml` `[economy]`, calibrated where possible to real networks (`COMPARABLES.md`).

Simulations report. They never set a protocol number.

## 1. The functions

USDC moves on the use side and UNB on the stake side. The withholding swap and the burn swap connect the two.

| # | Function | Rule | Where | In | Out |
|---|---|---|---|---|---|
| f1 | Line split | R4.1 | `line_split`, `Unb.split_conserves` | price `p` | contributor 55%, website 30%, server 5%, platform 5%, burn 5% + rounding |
| f2 | Entry / pool | R6.25 | `entry_pool`, `UnbPool.pool_split_conserves` | contributor share `c` | entry 70%, route pool 30% (all to the entry when nothing counts) |
| f3 | Pool payout | R6.26 | `pool_payout`, `UnbPool.pool_payouts_within_pool` | route pool, counted stakes | USDC claims pro rata; dust stays |
| f4 | Counting | R6.27, §91 | `UnbVerify.countedOnceChecked` | stake, first serve or check | counted stake `Σ_r` (no lapse) |
| f5 | Withholding | R6.9 | `withhold`, `UnbPool.stake_withhold_conserves` | a listing wallet's claim | 50% paid now, 50% swapped to UNB |
| f6 | Withheld by route | R6.8 (b) | `withheld_by_route` | withheld UNB, what each route paid | stake per route; dust (destination OPEN) |
| f7 | Burn batch | R4.6 | `burn_batch` | burn buffer, pool USDC | UNB bought and burned, at most 0.5% of the pool's USDC an epoch |
| f8 | Skill split | R4.9 | `skill_split`, `Unb.call_split_conserves` | skill or execute price | author 90%, platform 5%, burn 5% |
| f9 | Bounty release | R8.9 | `bounty_release`, `Unb.bounty_release_conserves` | bounty stake `x` UNB | builder 40% staked, poster 50% staked, burn 5%, platform 5% |
| f10 | Fraud forfeit | R6.16, R6.31 | `fraud_forfeit`, `UnbVerify.fraud_burn_conserves` | own bond, backers | reporter 25% of own bond, rest burned; backers lose ≤ 10× own bond |
| f11 | Unstake | R6.24 | `simulate` | stake | cools 30 epochs, then the wallet's |
| f12 | Locks | R9.12 | `insider_unlocked`, `UnbLaunch.team_release_bounds` | month | team 8% and treasury 5% at month 3, treasury 10% at month 6 |
| f13 | Pool swap | R9.27, §68.2 | `Amm` | USDC or UNB | the other, less the 4% fee, which is the trade tax to Unbrowse (§97) |
| f14 | Capacity | R6.12 | `Unb.capacity_monotone` | clean fees `V_a` | daily cap `K_0 + γ·V_a`; reads no stake |

Composed, one passed $1 line on a route whose builder serves it and holds all its stake (V1):

```
$1.00 ─f1─┬─ 0.30 website escrow (USDC, held until a domain proof)
          ├─ 0.05 platform (USDC)
          ├─ 0.05 burn buffer ─f7─▶ UNB bought and burned
          ├─ 0.05 server ─┐
          └─ 0.55 ─f2─┬─ 0.385 entry ─┤
                      └─ 0.165 pool ─f3─▶ stakers pro rata (builder here)
                                      │
                  builder's claim 0.60 ─f5─┬─ 0.30 paid now (USDC)
                                           └─ 0.30 ─f13─▶ UNB ─f6─▶ staked on the route
```

When builders serve their own entries, use buys about 35% of every paid dollar as UNB: 30% stays staked and 5% burns. Withholding outweighs the burn six to one.

## 2. How the parts relate

An arrow from A to B with `+` means more A gives more B. With `−`, more A gives less B.

```mermaid
flowchart LR
  use[paid use, USDC] -->|+ f1| fees[contributor + server]
  use -->|+ f1| burnbuf[burn buffer]
  fees -->|+ f2| pool[route pools]
  fees -->|+ f5| withheld[withheld USDC]
  pool -->|+ f3| claims[stakers' claims]
  claims -->|+ f5, if they list| withheld
  withheld -->|+ f13 buy| price[UNB price]
  withheld -->|+| stake[counted stake]
  burnbuf -->|+ f7 buy| price
  burnbuf -->|− supply| float[liquid UNB]
  pool -->|+| apr[pool yield]
  stake -->|−| apr
  price -->|−| apr
  apr -->|+ top-ups| stake
  apr -->|+ top-ups buy| price
  apr -->|− if below hurdle| unstake[unstaking]
  unstake -->|+ after 30 epochs| sells[sells]
  unlocks[insider unlocks] -->|+| sells
  price -->|+ profit taking| sells
  sells -->|−| price
  price -->|+ marks withheld pay| realpay[contributors' real pay]
  realpay -->|+| map[map growth]
  map -->|+| use
  bounties[bounty stakes] -->|− float, + stake| stake
  bounties -->|+ f9| burnbuf
  bounties -->|+ routes| map
  dormant[idle verifiers, §91] -->|+ still counted| stake
```

Use never reads the price. Payments are in USDC (R0.6), and picks read no stake (R5.21). So the token reaches use through one link: contributors' real pay, whose withheld half is marked to market. A price fall slows map growth through that link. It cannot stop paid use.

## 3. The loops

The inputs are calibrated to real networks (`COMPARABLES.md`). Run `python3 -I calc ask V9` for the full table: it cuts each link in turn and reports price, stake and paid use at months 6, 12 and 24. The month-24 column below gives price / stake / paid use with the link cut, against the run with everything on.

| Loop | Kind | Path | Holds because | Cut it, month 24 |
|---|---|---|---|---|
| R1 Withholding buys | flywheel | use → claims → 50% swapped → stake ↑ | contract (R6.9) | −9% / +4% / −4.3%: top-ups replace most of it |
| R2 Burn buyback | flywheel | use → 5% → UNB burned → float ↓ | contract (R4.6) | −4% / +5% / +0.7% |
| R3 Pool compounding | flywheel | pool → builder's claim → withheld → builder's stake | contract (R6.9 on pool claims) | −1%: the builder's pool share is its own stake |
| R4 Yield draws stake | flywheel | fees → yield > hurdle → top-ups bought → price ↑ | holders, and nodes with `agent.auto_stake` (R6.35) | −84% / −47% / −6.4%: the largest buyer |
| R5 Real pay and the map | flywheel up, brake down | price → withheld pay marked to market → map growth → use | contributors' choice | paid use −4% to +11% across months when cut |
| R6 Bounties | flywheel | holders lock UNB → routes; 90% stays staked | contract (R8.9), poster's choice | +12% / +3% / +16% at 1M UNB of bounties a month |
| B1 Yield dilution | balancing | stake ↑ or price ↑ → yield ↓ → fewer top-ups | arithmetic of R6.26 | pulls yield from 24% at month 12 to 4.4% by month 24 (V2) |
| B2 Low yield, unstaking | balancing | yield < hurdle → unstake → sell after 30 epochs | holders' choice | never fires: top-ups stop first |
| B3 Insider sells | ruled out | Unbrowse never sells: the treasury and reserve (25%) are held and the team line (8%) funds bounties (Lewis, 5 Nov 2026) | decided | had it sold 5% a month: the largest seller (V8) |
| B4 Profit taking | balancing | price ↑ → holders sell float | holders' choice | +15% / −15% |
| B6 Burn cap | balancing | burn > 0.5% of pool USDC an epoch → burn waits | contract (R4.6) | binds above $1,005 a day at 3% liquidity (V4) |
| B7 Buyback valuation | balancing | price far above 12× yearly buybacks → holders sell | holders' choice | +44% / −36% |

Behaviour adds nine more loops when `psych.mode = on` (`PSYCH.md`, V14, V15): FOMO (R7), panic (B8), speculative staking (R8), the disposition effect (B9), loss aversion on withheld UNB (B10), defaults (R9), fear after a slash (B11), attention (R10) and market noise.

Four results follow:

1. **Paid use runs the flywheels, and price does not.** Every reinforcing loop of the rational model starts at paid use. With behaviour on, attention adds a link from price to node joins, but paid use still moves only about 14% across all behaviour (V14). The token can't pump the network, and a price crash can't stop paid use.
2. **The token's first year belongs to outside stakers, and would have belonged to unlocks.** At comparable liquidity (a pool with about $10k of USDC), insiders selling 5% of unlocked UNB a month would take the price to 0.08× by month 6, against 0.27× with none (V8). Unbrowse sells none (Lewis, 5 Nov 2026). Yield-seeking top-ups are the largest buyer, while paid use at comparable growth is $300–$3k a month in year one.
3. **Withholding and top-ups substitute for each other.** Withheld stake lowers the yield, so fewer top-ups come in. Withholding's job is to keep earners' stake on the routes they serve, not to hold the price up. With behaviour on, withholding has a cost the rational model misses: contributors discount locked UNB and feel losses twice, which costs about 15% of paid use (V14).
4. **Stake follows fees.** In steady state, counted stake is worth about pool fees × 365 / hurdle. The staked share at month 36 lands at 16–28% of supply across the demand scenarios, inside the 24–68% that GRT, AKT, ETH, LPT, ATOM and SOL show, or just below it (`COMPARABLES.md` §2).

## 4. Gaps this map found

- **Dormant stake (spec §91, OPEN for Lewis).** Stake counts once checked and never lapses, so a verifier that stops using a route keeps its pro-rata pool share. That reopens the passive path §89 closed when it removed delegation. Its fraud exposure also fades, because R6.31 reaches only stake that checked through the entry that cheated. At 5% of verifiers going idle a month, dormant stake takes 15% of all pool earnings by month 24 and 30% by month 36 (V5). The nearest real case is The Graph, which paid 15.2% of 2025 indexing rewards to indexers that added nothing and then built an eligibility oracle. A lapse after L idle epochs needs no node timer: the contract reads it at claim time from one stored epoch per (route, wallet). `formal/UnbRecent.lean` (proposed) puts the gap on record (`dormant_earns_as_active`, `dormant_dilutes`) and proves the lapse rule (`recent_le_once`, `recent_checker_keeps_count`, `dormant_counts_nothing`).
- **Withholding dust (R6.8 (b)).** The spec doesn't say where the remainder of the per-route floor shares goes. Lean bounds it below the number of routes (`UnbPool.prop_dust_lt_routes`) and proves the dust-to-first-route variant exact (`prop_exact_sums`).
- **What withholding covers (R6.9).** R6.9 withholds from "each claim of a wallet that lists". It doesn't say whether that covers the serving share and collected pool earnings, or only the entry share. Lean's line theorem (`UnbPool.line_flow_conserves`) withholds the entry part. This model withholds all three, the reading under which withholding buys about 30% of paid volume rather than about 19%.
- **Withholding when the swap fails.** `LeanSettlement.sol:849` pays a claim in full if its swap fails, so batching claims dodges the 50% (PR #86 item 9; Lewis: fix it in core). Lean proves the fixed rule (`UnbPool.withhold_independent_of_swap`, `withhold_batch_no_gain`) and shows the deployed one breaks (`withhold_on_failed_swap_breaks`). Monte Carlo T7b found the deployed rule overpaying in 18,647 of 20,000 runs.
- **Company revenue.** The platform share alone needs $300k of paid detail volume a month to cover $15k. No comparable network reached that inside 36 months without a product step, and the whole x402 category ran $0.2–0.4M a month raw in 2026 (V7, `COMPARABLES.md` §9). The trade tax's mode decides the rest (OPEN §68.4).
- **Thin pool.** At 3% liquidity, selling 10% of the month-3 unlock at once takes the price to 20% (V8), and the burn cap binds above $1,005 of paid volume a day (V4). Discretionary traders are held to 2% of the pool a day (`economy.max_trade_share`), and the result depends on it. Deeper liquidity (`pool.own_lp`, OPEN) and the team's intended buy (R9.4a) are the levers. The model leaves both out.

## 5. Inputs to measure first

The UNDECIDED pass (`python3 -I calc all`) names, for each question, the input that flips its verdict. The comparables settled the hurdle, the top-up speed, selling, liquidity and the shape of demand. What only the pilot can measure:

- the paid volume of month 0 (`economy.start_usd_month`);
- whether a product step comes (`economy.step_x`);
- how fast verifiers go idle (`economy.dormant_share_month`);
- how fast FDRY airdrop holders sell once nothing is left to forfeit (`system.airdrop_sell_month`).

The trade tax's mode was Lewis's decision: spec §97 (5 Nov 2026) made it the pool's own fee (`pool_fee`).

## 6. Proposal: bidding for stake so earlier stakers earn more (PROPOSED, nothing adopted)

This section answers Lewis's question of 4 November 2026. Today a route's pool pays counted stake pro rata (R6.26), so a UNB staked in month 1 earns what a UNB staked in month 24 earns. `calc/stakebid.py` models the alternatives on one route, and `formal/UnbBid.lean` proves the ladder.

**The rules compared:**

- **Ladder.** Weight is bought along a rising price and fixed at entry, as on The Graph's curation curve. The route keeps `C_r`, the UNB ever staked on it, which never falls. A deposit `d` at `C` gets `W(C, d)`: the sum of `max(1, M − i·δ)` over its UNB, where `i` is the tranche of `T` UNB each unit falls in. Unstaking returns the wallet's own UNB at par.
- **Vintage.** Weight = stake × a multiplier set by the route's age at entry.
- **Graph-style curve.** Exits are paid back along the curve. Included for comparison only.

**What Lean proves** (`UnbBid.lean`, proposed, 12 theorems):

- `ladder_split`, `ladder_many_wallets`: splitting a deposit, or spreading it across wallets, gains nothing.
- `ladder_later_le`: the same deposit made later gets no more weight.
- `ladder_restake_no_gain`: unstaking and restaking never buys an earlier place.
- `ladder_flat_is_pro_rata`: a flat ladder is §71's pro rata.
- `ladder_pool_within`: the pool never pays out more than it holds.
- `curve_exit_takes_from_late` and `curve_exit_zero_sum`: the Graph-style exit pays early exits from later deposits.

**What the model finds** (V11 to V13, at 2x on a route paid $10 a day):

| | pro rata now | ladder | vintage |
|---|---|---|---|
| Early verifiers' yield, §91 as adopted | 10.6% | 11.9% | 13.0% |
| Verifiers who stake, §91 as adopted | 345 | −2% | −10% |
| Verifiers who stake, with the lapse | 354 | 0% | 0% |
| Sniper's pool share, §91 as adopted | 27% | 32% | 36% |
| Sniper's pool share, with the lapse | 0% | 0% | 0% |
| Same, if the sniper checks once a window | 32% | 37% | 41% |

1. **Early stakers earn more, and later verifiers pay for it.** Late stakers stake only while their own terms beat the hurdle, so they stay near it. An early multiplier therefore leaves less room for later frequent and recent users, the stakers §91 relies on. It cost 10% of verifiers under vintage while idle stake still counts.
2. **The lapse decides whether this is safe.** Once idle stake stops counting (V5, `UnbRecent.lean`), early multipliers cost no verifiers, and the extra goes to early stakers who keep using the route.
3. **A sniper willing to pay a few cents a window still collects the multiplier.** That calls for a window at listing where every staker gets the same weight, and a modest `M` of 1.5–2x. Both follow what The Graph learned (`COMPARABLES.md` §10).
4. **A ladder in fixed UNB tranches barely helps busy routes,** because their stake passes the tranches within days. A multiplier by the route's age works the same on every route.
5. **Paying exits along the curve fails.** When the earliest 30% leave, they take 42.8M UNB more than they staked, and 1,067 of the stakers who remain are left underwater (V13). The proposal returns stake at par.

**Cheaper entry instead of more weight (V16).** A rising, non-refundable entry fee keeps weight at one per UNB and makes later entry cost more, as Bittensor's registration burn and The Graph's curation tax do. On a route paid $10 a day:

- Early verifiers earn 12.6% on what they paid in, against 10.6% pro rata.
- **Burned fee.** It costs 12% of verifiers and halves the stake on the route, because late stakers' fees leave the bond. Every holder gains from the burn, but the route has half the backing. Withheld claims and bounty releases would have to be exempt, which lifts the builder's pool share from 9% to 15%.
- **Fee paid to the stakers already there.** Early returns reach 86%, almost all of it from later stakers' fees rather than from route use. Those returns last only while new stakers keep arriving, which is the failure of V13.
- A sniper pays almost no fee at listing, so the fee rewards sniping like any early edge.

The ladder gets the same early reward without burning backing.

**Staking is bidding: a share price for each route (V17).** Staking buys shares of a route's pool, and the pool pays per share:

- New shares mint at a price that rises with the shares outstanding.
- Each share locks a fixed UNB collateral. That collateral is the slashable stake, and also the price floor: any holder can redeem a share for it.
- The premium above collateral goes to the builder, or is burned.
- Holders exit by selling to bidders at the market price, or by redeeming the collateral.

On a $10-a-day route, the earliest tenth return 74% a year, mostly from the share price rising to 3.3× collateral, against 11% pro rata. Bidders price a route's pool at about pool fees / hurdle. So on a $100-a-day route the premiums sum to about 96M UNB (about $96k at the start price), against $6k a year of pool fees. With the premium going to the builder, the market pays builders upfront for routes that earn.

The costs:

- **Fewer verifiers.** The rising price prices out later frequent and recent users: −22% at $10 a day, −32% at $100.
- **Late buyers carry the premium as market risk:** −8% a year at $100 a day with par redemption.
- **Snipers.** A sniper takes 40% of a $10 route's pool, against 27% pro rata.

With the collateral as the floor, no run leaves anyone short of their collateral under either exit. Selling back along the curve hands late buyers' premiums to earlier sellers; par redemption leaves the premiums with the builder. Shares that trade between wallets are per-route revenue tokens. That is a product and token decision, for steefpls as well as Lewis.

**Optimising for the S-curve (V18, `scurve.py`).** Ming Wu's KPI, from Steve's notes on the 21 Oct 2026 call, is profit from being an early primary indexer. The S-curve and the first-mover incentive were never put to him.

The model:

- A route's paid use follows a logistic S-curve.
- The primary indexer builds the route at listing.
- An optimiser searched three rules (vintage, ladder, usage), three groups who could get the multiplier (all stakers, builders, earned stake), and a range of multipliers and fade scales.
- The objective was the indexer's pool earnings, judged robustly across 18 S-curve shapes and route sizes.
- Constraints, in the worst case: verifiers after the inflection at no less than 95% of pro rata's, and a sniper at no more than 5 points above pro rata.

**The answer: a usage multiplier on earned stake, 12× fading by e for each $1,000 of the route's cumulative paid use.**

- "Earned stake" means withheld claims and bounty releases, never top-ups.
- The indexer's pool earnings are 1.77× pro rata's at the median and 1.22× in the worst case.
- Verifiers stay at 97% or more, and snipers gain nothing.
- V21 (§8) later found V18's cases too narrow: it tested only routes reaching $10 and $100 a day. Across a Zipf-shaped map, most routes never pass 693 USDC, and active verifiers keep only 0.23× of pro rata's pool earnings.

Why the alternatives fail:

- **Open to all stakers:** it pays snipers.
- **Open to every builder:** it scores higher here, but if any wallet may list the same route (PR #86 item 1), a sniper lists it too.
- **On a calendar clock:** it misses the flat start when adoption is slow.
- **Higher multipliers or a slower fade:** they cost verifiers on steep curves.

The pool is the smaller part of what an early indexer makes, so its total income rises 1.11×. The rest of its S-curve payoff comes from:

- the entry share on paid use;
- being the reliable route clients keep picking (R5.17);
- withheld UNB bought while the token is cheap.

On chain, the rule needs one cumulative-paid counter per route.

**Contract cost.** Weight is fixed at entry, so the pool keeps one running sum of weights per route, as R6.26 keeps one of stake. It needs no loop and no recompute, and adds one cumulative counter per route. This is a contract rule because it moves money; no client chooses it. Settlement is immutable, so it would ship as a new deployment that peers move to by choice. Until then, the deployed pro-rata pool keeps paying.

**For Lewis to decide:**

- whether early stake should earn more at all;
- if it should, vintage or ladder, the size `M`, and the length of the listing window;
- whether to pair it with the §91 lapse, which the model says it needs.

**Staking as a bidding auction (V20, `scurve.py`, proposed; Lewis, 5 Nov 2026).** Every UNB staked on a route, earned or bought, bids in a daily uniform-price batch auction for a fixed amount of the route's new pool weight. The model:

- each bid gets weight in proportion to its UNB, at that day's clearing price, up to a reserve cap of weight per UNB;
- bids stay staked as slashable stake and come back at par with their weight on unstaking, so there is no fee and no resale of weight;
- voluntary bidders enter while the yield at the clearing price beats the hurdle;
- it runs on the same 18 shapes × 2 route sizes as V18, scored against a patient sniper ($2,000 over the first 90 days) and a whale ($20,000 at the inflection).

**The answer: it rewards early capital, not the early builder.**

- **Early verifiers:** the flat start clears cheap, so they earn 1.6× to 21× pro rata.
- **The indexer:** its pool earnings stay at 0.94× to 1.05× pro rata at the median, against 1.77× under §93. Its withheld stake bids in the same batches as everyone's. Early on it is small against verifiers' budgets, and late in the curve it pays the high price.
- **Late verifiers:** they pay for the early gains, down to 0.75× at the median and 0.49× at worst, against 0.74× at worst under §93.
- **Snipers:** one who bids a little each day through the flat start takes up to 19 points more of the pool than pro rata. Under §93 it gets nothing extra.
- **Whales:** fixed daily issuance means nobody can buy a pool at once. $20,000 staked on one day ends with 6% or less of the pool's earnings, against 76% pro rata, and spreading it over 90 days still gets only 15–37%.

Settings that make the auction harmless (a large daily issuance, a low reserve) turn it into pro rata.

## 7. Accelerating adoption while staying secure (V19, `accelerate.py`)

The model is the growth core of the two-sided model, calibrated to production telemetry from 26 October 2026, with contributors paid from fees only. Two levers the old model lacked are added:

- sites seeded with bounty stakes, which add both published sites and coverage;
- partner fleets whose agents don't churn.

| Levers | Month to $10k/mo | Month to $100k/mo |
|---|---|---|
| Baseline | never | never |
| Loops: retention (monthly churn from 92% to 30%) and sharing by default (21.7% to 80%) | 33 | never |
| Steps: seed 10,000 top sites, plus a 1,000-agent fleet | never | never |
| Loops + steps | 20 | 43 |
| Loops + steps + agents calling 3× as often | 12 | 28 |
| Same, with monthly churn at 15% | 10 | 22 |

1. **Retention is the binding constraint.** With 92% of users leaving each month, nothing compounds, and every other lever is wasted.
2. **Loops change the growth rate; steps lift the level.** Retention and sharing are loops. Bounty seeding and partner fleets are steps that give the loops a bigger base.
3. **Referrals barely matter while churn is high.**
4. **Every lever here runs on rules already proved, or on product work:**
   - bounty seeding: the founder posts as an ordinary holder, and self-dealing loses;
   - fleets: paying your own routes loses, and the S-curve multiplier counts only earned stake;
   - referrals: safe if paid from the platform share, since a self-referral then returns at most 5% while paying yourself loses at least 10%.
5. **The accelerants to avoid are the ones the comparables show get farmed:** faucets, airdrops, subsidised calls and FOMO marketing.


## 8. The coupled system (V21, `system.py`)

The models above each hold the others fixed:

- V19 grows coverage with no token and no pool rule.
- V1–V10 run the token on demand that doesn't depend on coverage, under a pro-rata pool.
- V18 and V20 score pool rules on one route, with nothing feeding back.

`system.py` runs all of them as one model. Routes sit in cohorts by demand rank (Zipf) and by the month they were built, and each cohort has its own pool, split by weight as R6.26 and §93 say. The links it adds:

| Link | What it carries |
|---|---|
| pool rule → builder pay | builders' claims (entry share, their pool share, served share), marked to market at the price, are what contributors earn |
| pool rule → depth worth building | the builder's take on routes under 6 months old sets how deep into the long tail building pays |
| pool rule → held stake | builders and verifiers each unstake on the yield of their own weight |
| pool rule → top-ups | verifiers top up on the yield per unit of weight times the weight a new UNB gets |
| coverage → retention | agents who find routes stay (`system.retention_coverage`, unmeasured, off by default) |
| seeded bounties → stake | seeded sites' bounty UNB is locked, then released as earned and poster stake |
| price → agents | attention and FOMO, with `psych.mode` on |

**What it finds:**

- **No pool rule moves coverage.** Every rule lands within about 1% of pro rata's paid use at month 48.
  - Coverage comes from agents. Cutting discovery (published sites drawing agents) removes nearly all paid use. The coverage-to-retention link, if real, is worth about a quarter of it.
  - The depth worth building never binds: cutting the rule's route to it changes nothing. Shared learns, not paid builders, add most routes.
- **§93 as adopted fails at network scale.** Most of the verifier pool sits on the thousands of mid-ranked routes that never earn 693 USDC in total. On those routes the builder's earned stake keeps nearly 12× weight for good.
  - Network-wide, active verifiers keep 0.23× of pro rata's pool earnings, and builders gain 1.05×.
  - Top-ups fall, so the price at month 12 is 0.72× pro rata's.
  - Stake value per paid dollar falls to 0.86× (0.43× with behaviour on, 0.22× on today's telemetry).
  - V18 tested only routes reaching $10 and $100 a day, so it missed this.
- **The §91 lapse is the strongest pool rule.** Pro rata with the lapse pays active verifiers 1.33× and lifts stake per paid dollar 1.17×. A small §93 (2×, fading every 100 USDC) on top keeps those gains, at 0.97× and 1.16×, while builders gain 1.03×.
- **Locked supply doesn't set the price.** Cutting top-ups or withholding buys raises the locked share while the price falls 60–95%. The price follows buying (withholding, top-ups, the burn) against selling (insiders, unstaked UNB).

The §93 rows at other sizes change protocol numbers only inside the run. Changing §93 or adopting the lapse is Lewis's decision.

**Does a rising price get bountied sites indexed? (V22)** With `system.bounty_mode = claimed`, bountied sites wait for a builder. A builder takes one when the builder's part (40%, as stake), valued at the price, beats the cost of indexing a hard site (`system.bounty_cost_usd`, unmeasured, $20).

The answer is yes, but late, because the price falls before it rises:

- Without seeding, the accelerated path's price is 0.22× the start at month 12, as team and treasury unlocks sell into a thin pool. It is 52× by month 48.
- With 10,000 sites at 10,000 UNB each, half are claimed by month 20 at the live price. If the bounty held its dollar value, half would be claimed by month 8.
- Paid use at month 24 is 1.33× no seeding at the live price, 1.63× at a held dollar value, and 2.81× if every site were built at month 0.
- On today's telemetry the price keeps falling, and most bounties go unclaimed.

The rising price comes from paid use, which comes after coverage, so it can't start the loop. To make bounties work early:

- size them in dollars;
- fund few sites well;
- protect the year-one price.

The drafted seeding plan (about 1,170 UNB a site) pays the builder $0.47 at the start price.

## 9. Optimising for fast coverage, security and a steady price (V23, `optimise.py`)

Lewis, 5 Nov 2026: "we dont sell at all", then "25% supply held 8% to bounties. 7% supply airdrop to FDRY".

The model reads this as:

- the treasury and reserve (15% + 10%) are held and never sold;
- the team line (8%) is the bounty budget;
- the FDRY airdrop (70M UNB, `unbrowse-ai/unbrowse-claim`) comes from the team's launch buy.

Selling, treasury bounties and vesting are therefore not levers. `optimise.search` covers the rest, with behaviour on:

- the pool rule;
- auto-staking;
- founder bounties sized at $20 from the launch buy;
- a platform-fee buyback;
- pool depth.

**Findings (accelerated case, no market noise):**

- **Not selling is the largest price decision, and it is made.** Against selling 5% of unlocked UNB a month, it cuts the largest drawdown from 91% to 67% and lifts month 48 from 63× to about 100× the start.
- **Coverage comes from the product.** The levers here add about 20% to paid use at month 24. Retention, default sharing, calls per agent and activated inflow each move it several times over.
- **Security needs the §91 lapse.** §93 as adopted fails in every setting.
- **The recommended setting:**
  - pro rata (or a small §93) with the lapse;
  - nodes auto-stake by default;
  - founder bounties sized in dollars;
  - half the platform fee buys UNB.

  It takes the largest drawdown to about 55%.
- **What is left** is a year-one trough at about 0.5× the start:
  - FOMO and panic cause part of it: without them, the drawdown is 40%;
  - the rest comes from holders marking the token to its buybacks before use has grown;
  - verifiers' top-ups and withholding hold the price up.
- **Market noise:** at 7% a day, the largest drawdown stays near 87%.
- **On today's telemetry no lever saves the price.**

## 10. The FDRY airdrop and the 8% bounty budget (V24)

**The airdrop.** It pays 20% at launch, and the other 80% unlocks over 12 monthly steps, each 1.5× the last. About 57% of the 70M unlocks in months 10–12. A wallet holding less than it was sent forfeits its unclaimed vesting to the burn address.

- **The hold rule keeps holders in until month 12, then frees them at once,** at the end of the year-one trough. With the airdrop, the price is 0.97× the start at month 18, against 2.61× without.
- **Sellers' forfeits burn about 14M UNB,** which helps later.
- **Holders can't stake for a year.** `FdryAirdrop` checks `balanceOf < received`, so a route stake counts as a sale and the 427 holders can't stake behind checks for 12 months. Counting route stake as held, with 35% staked, lifts month 18 to 1.23×. The contract is under Argus review and not yet deployed.

**The 8% bounty budget.**

- **Spent as fast as $20 bounties allow,** the budget goes in the trough, when a bounty costs the most UNB. It buys about 600 claimed sites.
- **Paced at 5% of what's left a month,** it buys about 9,000 sites for 66M UNB by month 48, with a shallower trough.
- **Bounties add about 3% to paid use,** because agents drive coverage.

## 11. Stake that arrives before a route is popular (V25, `curation.py`)

Lewis wants market forces to put stake on routes before they become popular, so security leads traffic. The other models can't test this, because they know each route's demand in advance.

`curation.py` sets up uncertainty instead:

- 400 routes, each with a heavy-tailed future size and random timing;
- informed stakers, who see that future with noise;
- reactive verifiers, who follow today's yield;
- a spray sniper, who stakes on every route at listing.

| Rule | Under-secured growth-phase paid use (good / poor information) | Pool to informed / reactive | Spray sniper's yield |
|---|---|---|---|
| Pro rata | 37% / 37% | 0% / 100% | 3.6% |
| Usage curve, every stake, 2× per $500 | 6% / 14% | 13% / 87% | 2.9% |
| Usage curve, every stake, 4× per $500 | 9% / 11% | 17% / 83% | 3.9% |
| Usage curve, every stake, 12× per $500 | 8% / 11% | 23% / 77% | 5.4% |
| Bonding curve on stake, K = $200 | 7% / 13% | 45% / 55% | 18.5% |

**Findings:**

- **Pro rata can't do it.** Entering early buys nothing extra, so informed stake waits for fees.
- **A usage curve does.** A price for weight that rises with the route's own paid use, applied to every stake (§93's curve without the earned-only limit), draws informed stake ahead of traffic. Informed stakers get a share of pools for their foresight.
- **Keep the multiplier at 4× or below.** At that size a sniper earns no more than the 4% hurdle, because most routes it backs never grow. At 12× the sniper starts to profit.
- **The network model agrees** (`system.py`, rule `usage_all`). The all-stake curve with the lapse leaves active verifiers, price and security at pro rata's or slightly above. §93's earned-only version cut active verifiers to about a fifth.

## 12. Three economies coupled, as built and improved (V26, `royalty.py`)

Lewis asked for the route token (papers PR #95, its spec §96) modelled with everything feeding everything else, over
every route and five years, with traction that takes off like Unbrowse's March 2026 peak but better, Monte Carlo on top,
and route coins (§101 with §103) beside it. Then: "isnt paying directly for hard sites done by bounties? also 4 try all
that yes". `royalty.py` runs one month at a time over every site of the indexable web, in demand-rank bins, in one of
three modes, each as built and with its proposed fixes:

- **Today's model** (the lean design): the entry share to the lister, half withheld and bonded, the pool to verifiers.
  *Improved:* bounties.
- **The route token:** units once the credit is final, sold to investors and callers at fair value; protections stop
  delisting and price changes, leaving a competing variant. *Improved:* bounties; a lister sells at most half its units
  (`royalty.sell_cap`), released over 12 months (`royalty.sell_vest_months`); units mint only after 100 paid first
  fetches (`royalty.units_min_buys`), so thin sites never get them.
- **Route coins:** CoinSettlement's split (35% lister, 10% platform, 55% staked coins) with no withholding and no route
  pool; a coin per route on a curve against UNB, launched by its lister only where that pays; investors buy UNB to buy
  coins up the curve; a dead route's holders sell back into it; a rival can buy rank. *Improved:* half of claims
  withheld and bonded (`royalty.coin_withhold`), the route pool to verifiers and the bond (`royalty.coin_pool`), and
  bounty launches (R6.3): the bounty buys a coin's first coins, half to the builder, half to the poster.

Bounties are the hard-site payment Lewis named: Unbrowse posts them from its 8% (`system.bounty_budget_share`, never
sold) at 5% of what's left a month (V24's pace), each worth `system.bounty_usd_site` ($20) to the builder at the day's
price, on uncovered hard sites, highest demand first. A person builds a bountied site when the bounty and what listing
pays cover `system.bounty_cost_usd`. The builder's part is bonded; the poster's half stays staked on the route and earns
its pool share.

The same in every mode: each agent pays an entry once, on its first fetch (§77); `royalty.hard_share` of sites only a
person can build; agents, contributors and maintenance as accelerate.path; breaks rise when a lister has sold; rugs.
Every party is counted: listers' cash plus bonded UNB and coins at what selling them into the pool fetches; investors'
cash, bond, units or coins and redemptions against what they paid; verifiers' pool income and stake against the UNB
they bought; sites, servers, the platform, the burn and the bounty poster. Traction draws: 1-3x the peak's arrivals
(about 800 a month), churn 30-70%, referrals 1.2-6%, sharing 22-80%, 1-3x calls, an agent market of 0.3M-3M, fleets up
to 1,000, callers buying 0-10%, and every UNMEASURED royalty and coin input over its range. 200 draws, medians:

| Traction takes off | Covered, month 60 | vs today | Hard sites bountied | Listers' 5-year take | Investors' 5-year return (dollars in) | Verifiers (last price / sold at once) | Platform | UNB, month 60 |
|---|---|---|---|---|---|---|---|---|
| Today's model | 47.9% | | | 1.00x | | 30% / -63% | $0.50M | 14.5x |
| Today + bounties | 50.0% | +1.9 pts | 5,991 | 1.11x | | 24% / -65% | $0.56M | 15.0x |
| Token, protections | 48.8% | +0.7 pts | | 1.01x | 45% ($853k), 1% of draws lose | 30% / -62% | $0.52M | 14.7x |
| Token, improved | 51.0% | +2.7 pts | 10,402 | 1.20x | 28% ($595k), 1% lose | 24% / -64% | $0.58M | 14.8x |
| Coins, 30M (as decided) | 48.5% | +0.6 pts | | 1.55x | 22% ($79k), 25% lose | none | $1.08M | 0.3x |
| Coins, improved, 30M | 51.1% | +3.1 pts | 17,123 | 1.04x | 15% ($19k), 49% lose | 22% / -68% | $1.02M | 14.3x |
| Coins, improved, 1M | 51.1% | +3.0 pts | 17,294 | 1.04x | -10% ($57k), 59% lose | 19% / -68% | $1.02M | 13.8x |

**Findings:**

- **Bounties do most of the work.** On today's model alone they add 1.9 points by paying for about 6,000 hard sites.
  The budget's dollar value is the limit: 8% of supply at the day's UNB price funds about $300k of claims, so a bigger
  bounty per site can build fewer sites (on today's model $50 a site built more than $20, and $200 the fewest).
- **The improved token adds 2.7 points and keeps investors whole.** The sell cap, vesting and the gate cut investors'
  return from 45% to 28% (fewer, slower units on busier sites) and raise listers' take to 1.20x of today's, because
  listers keep more of their own income.
- **Improved coins cover the most (3.1 points) and pay investors worst.** Withholding and the pool bring UNB demand
  and verifiers back (UNB at 14x instead of 0.3x). Coin investors still lose in half the draws, and listers take
  1.04x: a builder can sell its half of a bounty launch at once, so bounty UNB reaches the pool, where a bonded bounty
  stays locked.
- **Coins as decided pay listers most (1.55x) and sink UNB** to 0.3x of its start: no withholding, no pool, no
  verifiers, and the platform's 10% cut doubles its take.
- **Coverage differs by a few points at most.** Every version fills the agent market by month 24; the rest is the hard
  sites that listing and bounties pay for.
- **At today's measured traction nothing moves.** Coverage stays near 13%, too few contributors exist to claim
  bounties, and the platform earns nothing in any mode.

Fixes to V26 in this pass, each of which changed its earlier numbers (59% coverage, UNB at 1,400x):

- Agents overshot the market. accelerate.path's step measures the market's room before churn, so one month could add
  25M agents to a 3M market, then crash. V26 measures room after churn. **accelerate.py has the same step**; the
  questions that read it are not changed here.
- Verifiers' stake on a dead route vanished; now it comes back and is restaked or sold.
- Verifiers sized stake against the day's price in a thin pool and swung it each month; they now use a six-month
  average.
- Averaging two coin launches in one bin left coins no one owned, which counted as investors'. They now go to the
  lister and the poster, and a test checks every coin is owned.
- Investors' return is now over all draws' dollars. A median of ratios let draws with $300 invested report 1,900%.

Limits: units and coins in one bin share one average curve or royalty; investors' returns are sensitive to what
listers expect the market to fill; UNB's absolute price comes from a pool kept at 3% of market cap, so compare rows.

## 13. Fraud proofs against opportunity cost alone (V27, `royalty.py`)

Lewis, 6 Nov 2026: "would it be better to remove fraud altogether and juts rely on opp cost to deter? bc attacks can
happen to hurt a routes dominance". `royalty.fraud` runs three rules in V26's coupled model, on its take-off draws:

- **As adopted** (§73, §73.5, with §91): an equivocation proof forfeits the fraudster's bond and unvested claims, plus
  up to `fraud.backing_cap` (10) times that bond of the stake of every verifier that ever checked through its entry,
  and marks them for 90 epochs.
- **Own bond only** (papers PR #86 item D3, which Lewis agreed on 5 Nov): only the fraudster's bond and unvested
  claims.
- **No fraud proofs:** a cheater loses only the route's future income and leaves with its stake.

What's fraud here is what R6.15 can prove: equivocation. A dishonest lister bait-and-switches on a route it serves when
the off-chain gain (`royalty.cheat_gain_months` of the route's fees, 0-24) beats what it would lose; caught, it leaves
the ranking. Dishonest listers are `royalty.dishonest` of each new listing and are used up as they're caught. As
adopted, a griefer also lists an entry on a route with verifiers, is checked through exploration picks, and
equivocates on purpose to burn `royalty.grief_reach` of the route's verifier stake (`royalty.grief_month`). Verifiers
price expected forfeits and marks into the yield they need. 200 draws, medians:

| Today's model | Covered, month 60 | Routes cheated, 5 years | A cheater risks (months of its fees) | Backers burned: by cheats / by griefers (their spend) | Stake cheaters kept | Verifiers' stake | UNB, month 60 |
|---|---|---|---|---|---|---|---|
| As adopted | 46.6% | 2.49M | 2.1 + 3.4 bond | $475k / $203k ($20k) | | $0.19M | 6.1x |
| Own bond only | 46.5% | 2.50M | 2.1 + 2.6 bond | | | $0.48M | 13.9x |
| No proofs | 46.5% | 2.70M | 2.1 | | $111k | $0.48M | 13.8x |

The improved token gives the same picture (`calc run V27`).

**Findings:**

- **Coverage doesn't depend on the rule.** All three are within 0.3 points.
- **Backers' forfeit drives verifiers away.** Verifiers can't tell a lister that will cheat from one that won't, so
  they price the forfeit in and stake 60% less. UNB ends at 6x its start against 14x, and honest verifiers lose $475k
  to other people's cheats.
- **Griefing works at the cap's leverage.** Griefers spend $20k to burn $203k of verifiers' stake.
- **The fraudster's own bond more than doubles what cheating costs.** Under §77 a route's future income is about two
  months of its fees; the withheld bond adds about three. With no proofs, 8% more routes are cheated, and cheaters
  leave with $111k of stake.
- **Own bond only does best on every measure but one.** It cheats about as little as the rule as adopted, with no
  griefing, full verifier stake and UNB demand. The one place it loses: a fresh wallet with no bond risks only the
  route's income under any rule.

Limits: the off-chain gain from cheating is a guess over a wide range, so the count of cheats is illustrative; the
comparison between rules holds across it. No accident vote releases anything here (a griefer's equivocation is
deliberate; an honest mistake would be spared by the vote or a self-retraction).

## 14. The KPIs, and levers for the two that miss (V28)

Lewis, 6 Nov 2026: "what about our kpis", then "okay yes" to scoring them and testing levers. Spec §39.10 sets three
KPIs: **money** ($25k a month of verified paid use from 25 unrelated payers, for 3 months), **security** (an attack's
cost over its gain, target 1.5) and **issuance** (paid dollars over dollars of UNB released, above 1). Lewis's value band
(26 Oct) wants UNB worth 10-30x a year's paid use. `royalty.kpis` scores every run; V26 and V27 print a KPI table, and
V28 tests levers on today's model with bounties and fraud proofs that take only the cheater's own bond (D3).

Security here is the bond a cheater forfeits over a month of the fees it could take. Verifiers' stake isn't counted:
under D3 the attacker doesn't lose it, and under §73 honest verifiers lose it, not the attacker. 200 take-off draws,
medians:

| Setting | Money (month) | Security, month 12 / 24 / 60 | Security stays at 1.5 from | Issuance | Value band, month 60 | Listers' take |
|---|---|---|---|---|---|---|
| D3, as is | 9 | 2.07 / 0.78 / 2.45 | month 48 | 52 | 5.0x | 1.00x |
| Bond to 1.5 months of fees (80% withheld until then) | 9 | 2.32 / 1.16 / 2.61 | month 35 | 55 | 5.1x | 0.93x |
| Bond to 3 months of fees (all withheld until then) | 9 | 2.65 / 1.46 / 3.32 | month 24 | 55 | 5.2x | 0.78x |
| Platform buys and burns UNB with all its take | 9 | 2.06 / 0.78 / 2.45 | month 47 | 52 | 5.0x | 1.00x |
| Sensitivity: pool at 10% of UNB's value | 9 | 1.50 / 1.95 / 3.41 | month 21 | 52 | 6.7x | 1.10x |
| Sensitivity: outside holders don't sell into rises | 9 | 1.97 / 2.16 / 3.50 | month 19 | 52 | 78.9x | 1.15x |

**Findings:**

- **Money and issuance pass** once traction takes off. Money passes by month 9 in every draw (the dollars rest on the
  $0.01 placeholder price). At today's measured traction money never passes.
- **Security dips in year two.** Bounty bonds carry year one; then fees grow faster than the withheld half bonds them,
  and a cheater's bond is under one month of fees until about year four.
- **Bonding a route to a multiple of its fees halves the wait.** Withholding all of a route's claims until its bond
  holds 3 months of fees lifts month 24 to 1.46 and holds 1.5 from month 24, with coverage unchanged and 4% fewer
  cheats. Listers pay for it: 0.78x of their five-year take, because early pay is bonded. 1.5 months at 80% costs less
  (0.93x) and gets to month 35. The contract can check the rule from claimed lines and the bond it holds.
- **The buyback does nothing.** The platform's whole five-year take is about $0.4M.
- **Outside holders decide the value band.** UNB is worth about 5x a year's paid use whatever the protocol does, against
  10-30x. If the outside float didn't sell into rises the band would be 79x; a deeper pool gives 7x. Selling into rises
  (`economy.float_sell_elasticity`) is UNMEASURED, so the band is a market outcome, not a lever. That matches V23.

Limits: one fixed holder-selling rate in the base runs; the bond rule's cost to listers is counted, but its effect on
listers deciding to build is only through what bonded pay is worth to them.

## 15. UNB's expected value, from the cash its holders receive (V29)

Lewis, 6 Nov 2026: "chart unb price expected value - figure out how to model and derive it", after "the TAM is inifnite
bro". `royalty.holder_value` values a UNB as the cash its holders receive, discounted:

- **What holders receive.** Each month's paid use sends the burn share (5%: USDC buys UNB and burns it, a buyback) and
  the route pool (the contributor share less the entry share, 16.5%) to whoever holds UNB, the pool through stake on
  routes. That is 21.5% of paid use. Withholding is listers' own money turned into UNB: it is demand for the token, not
  cash to its holders, so it is left out.
- **The value.** At month t, the flows after t discounted at `royalty.discount_apr` (25%; 15-40% drawn as rows), plus a
  terminal value at month 60 (a year's flow growing at `royalty.terminal_growth`, 2%, over r - g), divided by supply
  less burned. The expected value is the mean over 200 draws; over both traction cases it is p times the take-off
  value, where p is the chance traction takes off, which the model doesn't set.

Today's design with bounties and D3; 200 draws:

| Case | Value per UNB at month 1 (25% a year) | 15% / 40% a year | vs start price | Value at month 60 | Simulated market price, month 60 |
|---|---|---|---|---|---|
| Traction takes off, no cap on agents | $1.97 | $4.04 / $0.99 | 1,967x | $3.27 | $12.10 |
| Traction takes off, agent market 0.3M-3M | $0.0028 | $0.0053 / $0.0016 | 3x | $0.0038 | $0.014 |
| Today's measured traction | about $0 | | | | $0.0008 |

**Findings:**

- **How many agents can pay decides it.** With no cap a UNB is worth about $2 at month 1; with a 0.3M-3M market,
  three thousandths of that.
- **The price per entry matters less than proportionally,** because calls fall as the price rises: $0.001 gives
  $0.57, $0.05 gives $4.60 (against $1.97 at the $0.01 placeholder).
- **The simulated market trades above holders' cash** (about 3.5x at month 60), because withholding and stake hold
  UNB off the market. A price that rests on that demand rather than cash falls if the demand stops.
- **At today's traction the value is about zero.** The expected value is close to p x $1.97, so it rests on the
  chance traction takes off.

Limits: every agent counts as a payer (a fleet on one node pays once under §77); no tax, no cost of holding beyond the
discount; nothing after month 60 but the terminal growth.
