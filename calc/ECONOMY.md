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
and route coins (§101 with §103) beside it; then "isnt paying directly for hard sites done by bounties? also 4 try all
that yes", "the TAM is inifnite bro", and, on the review below, "okay update it yes". `royalty.py` runs one month at a
time over every site of the indexable web, in demand-rank bins, in one of three modes, each as built and with its
proposed fixes:

- **Today's model** (the lean design): the entry share to the lister, half withheld and bonded, the pool to verifiers.
  *Improved:* bounties.
- **The route token:** units once the credit is final, sold to investors and callers at fair value; protections stop
  delisting and price changes, leaving a competing variant. *Improved:* bounties; a lister sells at most half its units
  (`royalty.sell_cap`), released over 12 months (`royalty.sell_vest_months`); units mint only after 100 paid first
  fetches (`royalty.units_min_buys`).
- **Route coins:** CoinSettlement's split (35% lister, 10% platform, 55% staked coins) with no withholding and no route
  pool; a coin per route on a curve against UNB; investors buy UNB to buy coins up the curve; a rival can buy rank.
  *Improved:* withholding (`royalty.coin_withhold`), the route pool (`royalty.coin_pool`) and bounty launches (R6.3).

Bounties come from Unbrowse's 8% (`system.bounty_budget_share`, never sold) at 5% of what's left a month, each worth
`system.bounty_usd_site` to the builder, on uncovered hard sites, highest demand first. Every party is counted: listers'
cash, bond and coins at sale value; investors' cash, bond, units or coins and redemptions against what they paid;
verifiers' pool income and stake against what they bought; sites, servers, the platform, the burn and the poster.

**How the model grows and prices, after the review of 7 Nov 2026:**

- **No cap on agents** (Lewis: "the TAM is inifnite bro"). Agents never pass the market's room after churn.
- **Discovery follows demand** (`royalty.discovery_basis` = coverage). New people arrive through AI assistants, search
  and GitHub at a rate that grows with the share of calls listed routes answer, at most 1/coverage0 = 17x today's.
  Counting every listed site at today's rate per site (accelerate.path's rule, the first runs here) let 125M tail
  sites each draw as many people as one of today's 512 popular ones, and gave 500M agents.
- **So traction takes off only when word of mouth beats churn.** The take-off draws have churn of 5-20% a month and
  referrals of 1.1-2x churn, with 1-3x the March 2026 peak's arrivals; the peak-and-better draws keep the first runs'
  churn of 30-70% and referrals of 1.2-6%.
- **Outside holders trade toward UNB's cash value** (`royalty.price_anchor`): with foresight, they close half the gap
  between the price and V29's value a month (`royalty.float_giveback`). Selling a share of the whole outside float per
  point of rise, as before, let a $1k buy into the $10k starting pool set off a sale of half the pool.
- Verifiers' stake on a dead route comes back to them; they size stake on a six-month average price; coins left
  unowned by bin averaging go to the lister and poster; investors' return is over all draws' dollars.

200 draws a case, medians, traction taking off:

| Economy | Covered, month 60 | vs today | Hard sites bountied | Listers' 5-year take | Investors (dollars in) | UNB, month 60 |
|---|---|---|---|---|---|---|
| Today's model | 52.4% | | | 1.00x | | 165x |
| Today + bounties | 55.4% | +2.6 pts | 18,444 | 1.25x | | 175x |
| Token, protections | 52.7% | +0.0 pts | | 1.03x | 209% ($677k) | 162x |
| Token, improved | 55.7% | +3.2 pts | 24,142 | 1.35x | 206% ($763k) | 185x |
| Coins, as decided | 53.2% | +1.0 pts | | 1.41x | | 14x |
| Coins, improved, 30M | 57.3% | +4.2 pts | 53,929 | 1.27x | 67% ($7k) | 168x |

**Findings:**

- **Only word of mouth makes it take off.** At the March 2026 peak and better (churn 30-70%) today's design covers
  24.4% of calls at month 60, and at today's traction 13.0%. No economy changes that.
- **Bounties are the biggest lever,** +2.6 points; the 8% funds about $922k of claims at the day's price.
- **The improved token adds 3.2 points and pays everyone more:** listers 1.35x today's, investors 206%.
- **Coins improved cover the most** (+4.2 points) but coin investors barely buy ($7k).
- **Coins as decided leave UNB at 14x its start against 165x,** with no withholding, pool or verifiers.

Limits: units and coins in one bin share one average curve or royalty; how fast discovery grows with coverage
(`growth.discovery_elasticity`) is unmeasured.

## 13. Fraud proofs against opportunity cost alone (V27, `royalty.py`)

Lewis, 6 Nov 2026: "would it be better to remove fraud altogether and juts rely on opp cost to deter? bc attacks can
happen to hurt a routes dominance". `royalty.fraud` runs three rules on V26's take-off draws:

- **As adopted** (§73, §73.5, with §91): an equivocation proof forfeits the fraudster's bond and unvested claims, plus up
  to `fraud.backing_cap` (10) times that bond of the stake of every verifier that ever checked through its entry, and
  marks them for 90 epochs.
- **Own bond only** (papers PR #86 item D3, which Lewis agreed on 5 Nov): only the fraudster's bond and unvested claims.
- **No fraud proofs:** a cheater loses only the route's future income and keeps its stake.

A dishonest lister bait-and-switches on a route it serves when the off-chain gain (`royalty.cheat_gain_months` of the
route's fees) beats what it would lose; caught, it leaves the ranking. As adopted, a griefer also lists an entry, is
checked through exploration picks and equivocates on purpose to burn the verifiers it reached. Verifiers price expected
forfeits and marks into the yield they need. Today's model, medians:

| Rule | Covered, month 60 | Routes cheated, 5 years | A cheater risks (months of its fees) | Backers burned: by cheats / by griefers (their spend) | Stake cheaters kept | Verifiers' stake | UNB, month 60 |
|---|---|---|---|---|---|---|---|
| As adopted | 51.0% | 1.99M | 2.1 + 1.7 bond | $652k / $348k ($35k) | | $0.94M | 74x |
| Own bond only | 50.8% | 1.98M | 2.1 + 1.5 bond | | | $2.18M | 159x |
| No proofs | 50.8% | 2.03M | 2.1 | | $134k | $2.16M | 158x |

**Findings:** coverage doesn't depend on the rule. Backers' forfeit makes verifiers stake 57% less and halves UNB, and
griefers burn ten times what they spend. With no proofs, 2% more routes are cheated and cheaters leave with their stake.
Own bond only does best on every measure; a fresh wallet with no bond risks only the route's income under any rule.

## 14. The KPIs, and levers for the two that missed (V28)

Spec §39.10 sets three KPIs: **money** ($25k a month of verified paid use from 25 unrelated payers, for 3 months),
**security** (an attack's cost over its gain, target 1.5) and **issuance** (paid dollars over dollars of UNB released,
above 1). Lewis's value band (26 Oct) wants UNB worth 10-30x a year's paid use. `royalty.kpis` scores every run; V28
tests levers on today's model with bounties and D3. Security is the bond a cheater forfeits over a month of the fees it
could take. Months count from 1. Medians, traction taking off:

| Setting | Money | Security, month 12 / 24 / 60 | Security holds 1.5 from | Value band, month 60 | Listers' take |
|---|---|---|---|---|---|
| D3, as is | month 14 | 1.00 / 1.44 / 1.62 | month 56 | 13.3x | 1.00x |
| Bond to 1.5 months of fees (80% withheld until then) | month 14 | 1.39 / 1.73 / 1.84 | month 14 | 13.7x | 0.98x |
| Bond to 3 months of fees (all withheld until then) | month 15 | 1.71 / 2.47 / 2.75 | month 11 | 14.0x | 0.88x |
| Platform buys and burns UNB with all its take | month 14 | 1.00 / 1.44 / 1.61 | month 56 | 13.3x | 1.00x |
| Sensitivity: pool at 10% of UNB's value | month 14 | 1.17 / 1.49 / 1.66 | month 34 | 5.6x | 0.99x |
| Sensitivity: outside holders hold | month 14 | 1.52 / 2.59 / 3.46 | month 12 | 74.4x | 1.34x |

**Findings:** money and issuance pass once traction takes off; at today's traction money never passes. Security sits
just under 1.5 until year five. Bonding a route to 1.5 months of its fees gets there by month 14 for 2% of listers'
take, and the contract can check it from claimed lines and the bond it holds. The value band lands inside 10-30x when
outside holders trade toward value; the platform buyback is too small to move anything.

## 15. UNB's expected value, from the cash its holders receive (V29)

Lewis, 6 Nov 2026: "chart unb price expected value - figure out how to model and derive it". `royalty.holder_value`
values a UNB as the cash its holders receive, discounted:

- **What holders receive.** The burn share (5% of paid use buys UNB and burns it) and the route pool (16.5%, paid to
  stake): 21.5% of paid use. Withholding is listers' own money turned into UNB, demand rather than cash to holders.
- **The value.** At month t, the flows after t discounted at `royalty.discount_apr` (25%; 15% and 40% as rows), plus a
  terminal value at month 60 growing at `royalty.terminal_growth` (2%), over supply less burned. The expected value is
  the mean over 200 draws; over the cases it is close to p times the take-off value, where p is the chance traction
  takes off, which the model doesn't set.

| Case | Value per UNB at month 1, 25% (15% / 40%) | Median value, month 60 | Simulated market price, month 60 |
|---|---|---|---|
| Traction takes off | $0.094, 94x the $0.001 start ($0.24 / $0.036) | $0.014 | $0.18 |
| The March 2026 peak and better | about $0 | | $0.0001 |
| Today's traction | about $0 | | |

**Findings:** the expected value is close to p x $0.094 a UNB and rests on word of mouth beating churn. The value is
skewed: the mean at month 1 comes from the draws that grow most. The market trades above holders' cash because
verifiers stake at a 4% yield (`economy.hurdle_apr`), well under the 25% the cash is discounted at; the two rates
disagree, and the price sits between them. Price per entry moves the value less than proportionally ($0.001: $0.024;
$0.05: $0.25), because calls fall as it rises.

Limits: every agent counts as a payer (a fleet on one node pays once under §77); the $0.01 price per entry is a
placeholder; half the value at month 1 comes after month 60.

## 16. Stake routes: no credit, builders paid by bounties (V30, `royalty.py` mode `stake`)

Lewis, 7 Nov 2026: "what if made fraud free market based too and removed credit because we have bounties already", then
"they should still make money from stkaing the routes - how about the ability to track health and demand with route
prices". The plan is `notes/stake-routes-plan-2026-11-07.md`. In the model:

- **No credit** (mode `stake`). The whole contributor share goes to the route pool. Builders earn only through their
  bonded bounty part, as stake (`royalty.builder_weight` for §94's early weight).
- **Bounties that cover the build.** Each pays `royalty.stake_bounty_markup` (1.5) of the build cost after the bond
  discount. At today's $20 a site with no credit, builders leave and coverage falls to 39% at month 60. At 3x, fewer
  sites are bought.
- **Escrow** (`royalty.escrow`). The builder part is paid once `royalty.escrow_payers` (25) distinct payers have paid,
  at the route's rate of first fetches. Funders size the bounty for the wait. A junk build (`royalty.junk_share`, drawn
  0-30%) passes once, dies and is never paid.
- **Repair slice** (`royalty.repair_slice`). A share of each route's pool income buys UNB into the open bounties.
  UNB's cash value (`holder_value`) counts the rest of the pool and the burn.

Ten years, 200 take-off draws, own-bond fraud (D3) everywhere, medians:

| Economy | Covered, month 60 | Month 120 | Builders' take vs today | Builders left, month 120 | Security, month 120 | UNB, month 120 |
|---|---|---|---|---|---|---|
| Today's model | 50.6% | 77.0% | 1.00x | 59,564 | 1.5 | $9.53 |
| Today + bounties | 53.4% | 80.3% | 1.15x | 66,405 | 1.8 | $11.77 |
| Route token improved, callers buy 10% | 54.5% | 81.7% | 1.25x | 71,714 | 1.8 | $12.66 |
| Stake routes (escrow, repair 50%) | 62.0% | 80.2% | 0.58x | 47,599 | 1.1 | $17.68 |
| Plan, repair 10% | 62.8% | 76.6% | 0.41x | 34,671 | 0.3 | $25.73 |
| Plan, no repair slice | 62.9% | 73.7% | 0.36x | 28,997 | 0.2 | $25.38 |
| Plan, no escrow | 61.4% | 79.6% | 0.48x | 42,697 | 0.9 | $17.65 |

**Findings:**

- **The plan covers 8.6 points more at month 60.** With all route income going to stake, UNB rises, and Unbrowse's 8%
  pays for more builds.
- **It's level by month 120 only with a large repair slice,** which keeps bounties funded after the 8% runs down.
- **Builders earn 0.58x today's.** The credit paid listers of easy routes too.
- **Security is thin late (1.1).** Builders' bonds stop growing, and verifiers' stake isn't at risk under D3.
- **Escrow saves $15.7M** that would have been paid for junk builds.

The attack table is in V30 and in the plan.

Not yet modelled: pledge matching, and stake leaving a breaking route ahead of its repair. Servers' bonds are V31 (§17).

Also tested on 7 Nov and not adopted:

- **Callers' nodes crowdfunding bounties for half the units** (`royalty.crowd_bounty`, `royalty.presale_share`). Money
  came in, but coverage didn't move: crowd money replaced Unbrowse's on the same sites, because a fixed-size bounty
  doesn't change which sites are worth building.
- **Callers buying units as the only investors** (`royalty.callers_buy`, with `investor_usd_month` at 0) beat outside
  investors from 10% up: 57.0% covered at month 60, security from month 24. That is the route token row above.

## 17. Servers' own bonds and generous early bounties (V31)

**Withdrawn, 7 Nov 2026.** A server can't change the recipe it serves (R2.4, R7.19), so a server bond guards against
nothing. Lewis: "why do they need to bond to serve? they can just copy and serve for fun to strengthen the network".
The table below is a record. The early-bounty finding stands.

Lewis, 7 Nov 2026: "yeah they have to pay their own unless theres a bounty. we'll be generous with early bounties". In
the model:

- **Servers bond their own UNB** (`royalty.server_bond_months`). Payers' clients send a route's calls only to servers
  whose own bond covers N months of the fees they serve. A bountied builder's bond counts first. Servers buy the rest
  each month, and their bond earns the route pool like any stake. Proven fraud forfeits it, and it's sold when its route
  dies. Security now counts it.
- **Generous early bounties**, two ways. `royalty.early_bounty_markup` makes each bounty bigger. `royalty.early_bounty_pace`
  posts more of the 8% a month. Each starts at its early value and falls to the usual one (1.5x, 5% a month) by
  `royalty.early_bounty_months` (24).

Ten years, V30's 200 draws, medians:

| Economy | Covered, month 60 | Month 120 | Builders' take vs today | Security, month 24 / 120 | Holds 1.5 from | Servers' UNB bought |
|---|---|---|---|---|---|---|
| Today + bounties | 53.4% | 80.3% | 1.15x | 2.0 / 1.8 | month 26 | none |
| Stake routes (V30) | 62.0% | 80.2% | 0.58x | 13.5 / 1.1 | never | none |
| Plan, servers bond 1 month of fees | 62.0% | 80.1% | 0.56x | 19.9 / 1.8 | month 1 | $73M |
| Plan, servers bond 1.5 months | 62.0% | 80.1% | 0.55x | 21.3 / 2.2 | month 1 | $117M |
| Plan, servers bond 3 months | 61.8% | 80.0% | 0.52x | 24.5 / 4.2 | month 1 | $272M |
| 1.5 months, early bounties 3x the size | 61.8% | 80.1% | 0.54x | 24.6 / 2.2 | month 1 | $117M |
| 1.5 months, early bounties posted 3x as fast | 61.6% | 80.0% | 0.53x | 22.2 / 2.2 | month 1 | $117M |

**Findings:**

- **Servers' bonds fix the plan's late security.** At 1.5 months, security is 2.2 at month 120 against 1.1. In nine
  draws of ten it never falls below 1.6 after month 12.
- **Serving pays for the bond.** Servers earn 5% of fees, so a bond of 1.5 months of fees earns 40% a year at the line.
  The pool adds about 3% a year.
- **The cost is small.** Coverage moves 0.1 point. Builders take 0.55x against 0.58x, because servers' stake shares the
  route pool with theirs.
- **Generous early bounties don't add coverage.** Bigger bounties build fewer sites with the same 8% and don't raise
  builders' total. Posting faster spends the 8% while UNB is cheapest. Early coverage is limited by builders and
  demand, not bounty money. To add coverage early, the bounties would need money from outside the 8% (pledges, rule 5
  of the plan).

## 18. The plan as corrected, with pledges (V32)

Lewis, 7 Nov 2026: "okay now simulate again", after the server bonds were withdrawn. V32 runs the plan with anyone
serving and no bond, and with no bait and switch anywhere (`royalty.cheat_gain_months` 0). Every payer gets the same
hash-checked bytes (R7.19), so an author can't send good recipes to checkers and bad ones to others. It adds callers'
pledges (`royalty.crowd_bounty`, now in mode `stake` too) and Unbrowse matching them from the 8% (`royalty.pledge_match`,
`royalty.pledge_match_only`). Ten years, V30's 200 draws, medians:

| Economy | Covered, month 60 | Month 120 | Builders' take vs today | Pledged | UNB, month 120 |
|---|---|---|---|---|---|
| Today + bounties | 55.2% | 81.5% | 1.14x | none | $12.55 |
| Route token improved, callers buy 10% | 56.5% | 83.9% | 1.20x | none | $13.28 |
| Stake routes | 63.6% | 82.1% | 0.60x | none | $20.20 |
| Plan, pledges 5% of what callers pay, matched 1:1 | 63.8% | 82.5% | 0.68x | $67M | $20.85 |
| Plan, pledges 10%, matched 1:1 | 63.9% | 82.9% | 0.76x | $137M | $21.52 |
| Plan, pledges 5%, not matched | 63.7% | 82.5% | 0.69x | $67M | $20.88 |
| Plan, pledges 5%, 8% posted only as matches | 55.6% | 81.5% | 0.43x | $54M | $18.51 |
| Stake routes with V27's bait and switch (V30) | 62.0% | 80.2% | 0.55x | none | $17.68 |

**Findings:**

- **The plan leads for five years and the token leads at ten.** The plan is 7.1 points ahead of the token at month 60,
  and the token is 1.8 points ahead at month 120. Builders earn twice as much under the token.
- **Pledges add a little:** 0.4 points at month 120 for 5% of what callers pay, and builders' take rises to 0.68x.
- **Matching adds nothing.** The 8% is all posted within ten years either way, so matching moves only its timing.
  Posting the 8% only as matches leaves 93% of it unspent at month 120.
- **Bait and switch cost every design 1.2 to 2.2 points** at month 120. R7.19 rules it out, so V26-V31 understate
  coverage by that much.

## 19. Bounties posted on a miss, and listers' default stake (V33)

Lewis, 7 Nov 2026: "arent bounties intentional if they need to get a route that doesnt exist", then "make a default
self purchase of 1% of balance for whatever the lister lists so they own some by default, but they dont have to and can
rely on bounties to fund it". V32's pledges came from what callers paid on routes that exist, which was wrong. In V33:

- **A miss pledges to its site** (`royalty.miss_pledge_share`). Each call to an uncovered hard site is browsed at
  `mapvalue.rebuild_model_usd` ($0.126). The node buys that share of it in UNB and stakes it on the site's bounty. A
  builder takes the site once the pledges, released after the escrow wait, beat the build cost. The part not paid to
  the builder stays staked on the route in the pledgers' name.
- **A lister stakes 1% of its balance** (`royalty.self_stake_share`, `royalty.lister_balance_usd` $100) on each route
  it lists, from a balance it doesn't top up. So a node listing k routes stakes $100 x (1 - 0.99^k) in all.

Ten years, V30's 200 draws, no bait and switch, medians:

| Economy | Covered, month 60 | Month 120 | Builders' take vs today | Builders, month 120 | Pledged on misses |
|---|---|---|---|---|---|
| Today + bounties | 55.2% | 81.5% | 1.14x | 68,400 | none |
| Route token improved, callers buy 10% | 56.5% | 83.9% | 1.20x | 73,350 | none |
| Stake routes | 63.6% | 82.1% | 0.60x | 50,987 | none |
| Plan, a miss pledges 2% of the browse cost | 63.8% | 82.5% | 0.89x | 65,081 | $130M |
| Plan, a miss pledges 10% | 64.2% | 84.2% | 1.40x | 81,738 | $609M |
| Plan, a miss pledges 25% | 64.7% | 86.6% | 1.87x | 88,505 | $1,331M |
| Plan, a miss pledges 10%, no 8% | 56.7% | 83.9% | 1.04x | 74,776 | $566M |
| Today + bounties, a miss pledges 10% | 57.0% | 84.3% | 1.43x | 77,701 | $580M |
| Route token, a miss pledges 10% | 57.5% | 84.7% | 1.43x | 78,439 | $589M |
| Plan, listers stake 1% of balance | 64.1% | 82.2% | 0.36x (1.40x at the last price) | 75,147 | none |

**Findings:**

- **Bounties posted on a miss are the strongest lever modelled.** At 10% of the browse cost, coverage at month 120
  rises 2.1 points, and builders' take more than doubles. Pledgers make 111%, because their stake stays on the routes
  they asked for.
- **They help late, not early.** Misses follow agents, so only $1M is pledged by month 24. Unbrowse's 8% carries the
  early years.
- **They work on every design.** With them, the token leads the plan at month 120 (84.7% against 84.2%), and the plan
  leads at month 60 (64.2% against 57.5%).
- **Listers' default stake changes coverage by 0.1 point.** It costs about $1 a listing, $240M in all. Its gain is UNB's
  rise: valued at the last price, listers take 1.40x today's, but selling it all at once fetches 0.36x.

## 20. A fixed supply of UNB, and the unbond wait (V34)

Lewis, 7 Nov 2026: "limited supply of unb implies limited reputation and only so much everyone in total can allocate to
the different routes of the intrnet". No UNB is minted after launch (§7), so the UNB that can back routes is fixed in
units. V34 measures whether that cap binds, and what the unbond wait costs under it. New settings:

- **The wait** (`royalty.unbond_days`, `royalty.lock_cost`). With `idle`, stake coming off a dead route waits that many
  days before it can restake or sell, and stakers ask for the yield it loses on each move (12 x `flywheel.route_decay`
  moves a year). With `price`, they also ask for the price risk on the share of stake that leaves UNB in a year
  (`royalty.exit_year`, 30%), priced as an at-the-money put on the wait: 0.4 x `royalty.unb_vol` (0.8) x sqrt(days /
  365). Both are assumptions. `off` is V33.
- **The proof race** (`royalty.proof_days`): proofs land after an exponential wait with this mean. A proof that lands
  after the unbond wait finds the cheater's bond already unstaked.

The plan is V33's with a miss pledging 10%. Ten years, V33's 200 draws, medians:

| Run | Covered, month 60 / 120 | Staked share of supply, month 120 (90th pct) | Not staked, month 120 (10th pct) | Stake, month 120 | UNB, month 120 | Builders' take vs the plan |
|---|---|---|---|---|---|---|
| Today + bounties | 55.2% / 81.5% | 38.4% (62.5%) | 44% (23%) | $4.5B | $12.55 | 0.80x |
| Route token, a miss pledges 10% | 57.5% / 84.7% | 31.0% (39.0%) | 41% (20%) | $5.9B | $17.43 | 1.08x |
| Plan, a miss pledges 10% | 64.2% / 84.2% | 40.0% (49.8%) | 44% (23%) | $10.6B | $26.10 | 1.00x |
| Plan, wait 3 days, idle | 64.2% / 84.2% | 38.8% (48.1%) | 44% (23%) | $10.3B | $26.05 | 1.00x |
| Plan, wait 30 days, idle | 64.2% / 84.2% | 37.7% (46.5%) | 44% (24%) | $9.7B | $25.44 | 1.00x |
| Plan, wait 3 days, idle and price risk | 64.1% / 84.2% | 36.3% (44.7%) | 45% (24%) | $8.3B | $22.55 | 0.94x |
| Plan, wait 30 days, idle and price risk | 64.0% / 84.2% | 31.4% (39.3%) | 47% (26%) | $5.7B | $18.19 | 0.87x |
| Plan, wait 90 days, idle and price risk | 63.9% / 84.2% | 27.3% (35.8%) | 49% (27%) | $4.5B | $16.17 | 0.83x |

**Findings:**

- **The cap doesn't bind in ten years.** The plan stakes 40.0% of the supply at month 120, and 49.8% in the busiest tenth
  of draws. At least 23% is still unstaked in nine draws of ten. Comparable networks stake 24-68% of theirs
  (`economy.stake_ratio_ref`).
- **The fixed supply shows up as price.** Stake on the plan's routes is worth $10.6B at month 120, 94 months of fees.
  Stakers buy UNB until its yield falls to what they accept, so the dollar backing on all routes is set by route income
  over that yield. The unit count only sets how it's divided.
- **The wait's idle stake costs little.** 30 days instead of 3 leaves 3.3 more points of stake idle and lowers UNB by
  2.3%. Coverage doesn't move.
- **Its price risk may cost much more.** If stakers price being locked in while they want out of UNB, UNB is $22.55 at
  3 days and $18.19 at 30, and builders take 0.94x and 0.87x of the unpriced plan's. With 10% of stake leaving UNB a
  year instead of 30%, it's $24.43 and $22.18. Coverage still doesn't move, because bounties and demand set it. This
  rests on two unmeasured numbers, and a liquid staking wrapper would remove most of it.
- **What the wait buys is the proof race, and it's small.** With a fraud worth a month of a route's fees and proofs
  landing in 7 days on average, a 3-day wait lets cheaters unstake $281k of bonds ahead of their proofs over ten years,
  and a 30-day wait $2k. With proofs in a day, a 3-day wait lets $7k out. The fraud itself costs 0.3 points of coverage
  at month 120 at either wait.
- **A route breaking forfeits nothing** (honest bugs cost $0), so leaving before a known break gains only the wait. The
  wait guards against fraud alone, and needs to be only as long as proofs take to land. Its length is a lock, so it's
  Lewis's call (`pledge.unbond_epochs`, 30 now).

## 21. How many fetches at $0.001 each (V35)

Lewis, 7 Nov 2026: "assume 0.001 per fetch and try modeling how many fetches we get". Spec §77 sets no price, since
contributors set it, so $0.001 is an assumption for this run only. A fetch is an agent's first paid download of an
entry; its later calls are free.

**A timing fix** (`royalty.fetch_timing`). V26-V34 booked every first fetch a new agent would make in its life in the
month it arrived, and never counted the agents there at the start. While agents grow, that runs ahead of calls: at
month 120 it booked 1.2 fetches per call. V35 books each first fetch the month it happens, from the share of active
agents not yet holding the entry, so fetches stay below calls (25% of calls at month 12, 77% at month 120). Coverage
barely moves, but paid use and UNB's price fall. The V26-V34 runs keep the old timing (the default) until it's switched.

Calls per agent scale as ($0.01 / fee) to the power `flywheel.fee_elasticity` (unmeasured, 0.5), so $0.001 gives 3.2x
the calls per agent. Ten years, V33's 200 draws, monthly timing, medians:

| Design | Fee | Paid fetches a month, month 12 / 24 / 60 / 120 | Paid a month, month 24 / 60 / 120 | Money target | Covered, month 60 / 120 | UNB, month 120 |
|---|---|---|---|---|---|---|
| Plan, misses 10% | $0.01 | 2.0M / 11.9M / 197M / 11.6B | $61k / $1.0M / $70M | month 20 | 63.1% / 84.0% | $17.01 |
| Plan, misses 10% | $0.001 | 5.6M / 35.0M / 586M / 38.7B | $18k / $317k / $23M | month 30 | 61.9% / 87.0% | $10.24 |
| Plan, misses 10% | $0.001, use flat | 1.9M / 11.0M / 176M / 11.1B | $6k / $84k / $6.6M | month 45 | 57.7% / 83.7% | $3.80 |
| Plan, misses 10% | $0.001, use rises in proportion | 17.0M / 105M / 1.9B / 129B | $56k / $1.3M / $76M | month 20 | 66.4% / 89.2% | $27.02 |
| Plan, misses 10% | $0.001, V26-V34 timing | 12.8M / 57.4M / 968M / 57.7B | $30k / $542k / $36M | month 25 | 62.3% / 87.1% | $12.12 |
| Today + bounties | $0.001 | 3.5M / 18.1M / 384M / 22.3B | $8k / $175k / $11M | month 37 | 51.3% / 74.6% | $1.39 |
| Route token, misses 10% | $0.001 | 4.8M / 28.0M / 537M / 33.8B | $14k / $275k / $21M | month 32 | 59.4% / 86.4% | $8.49 |

**Findings:**

- **At $0.001 the plan gets about 35M paid fetches a month by month 24 and 590M by month 60.** Over ten years that's
  567B fetches and $340M. Agents number 3.4M at month 60 and 164M at month 120, each paying about 245 first fetches a
  month by then.
- **A tenth of the fee brings 3x the fetches but a third of the money,** at the default elasticity. The money target
  ($25k a month for three months) moves from month 20 to month 30, and UNB at month 120 from $17.01 to $10.24.
- **Coverage holds where misses pledge.** A miss pledges a share of the $0.126 browse cost, not of the fee, so more calls
  mean more misses and more bounties: the plan covers 87.0% at month 120 against 84.0% at $0.01. Today's design, with no
  miss pledges, falls from 79.9% to 74.6%.
- **It all hangs on the elasticity, which nobody has measured.** If agents use routes no more when they're cheaper,
  $0.001 brings 176M fetches and $84k a month at month 60, and the money target waits to month 45. If use rises in
  proportion to the price cut, revenue holds and coverage rises.
- **The top tenth of draws is unbounded.** With no cap on agents, it reaches agent counts far beyond any real market.
  Read the medians.

## 22. Natural demand: the outside market of agent web tasks (V36)

Lewis, 7 Nov 2026: "didyou model natural demand too", then "okay look at markets of adjacent stuff". Until V35 every
fetch came from Unbrowse's own users and their word of mouth, with no ceiling on agents. Agents already do web tasks
for their own reasons, so V36 adds that market (`royalty.demand = market`), sized from adjacent markets read on 7 Nov
2026:

- **Agent browser tasks now** (`royalty.market_tasks0`): about 300M a month. Browserbase runs 35M+ sessions a month
  (36.9M in March 2026), scaled 2-3x for peers that publish nothing (Browser Use, Steel, Kernel, Hyperbrowser, Bright
  Data's browser). The range is 100M to 1B: HUMAN Security puts Browserbase at 2-2.8% of the agent traffic it sees.
  Agents' web-data API calls are a separate 3B-10B a month (Bright Data alone handles over 100M agent interactions a
  day), but most are single fetches a route saves little on.
- **Growth** (`royalty.market_growth0`, `royalty.market_growth10`): 3x in year one (Browserbase about 4x into 2026;
  DataDome's agent requests +41-45% a quarter; HUMAN's AI traffic 2.9x in 2025; Bright Data about 1.5x a year), falling
  in a straight line to 1.45x by year ten (AI agent market forecasts of 41.5-45.8% a year).
- **Adoption** (`royalty.market_adopt`, unmeasured): each month 1% of the market's agents not using Unbrowse start,
  scaled by the share of calls a listed route answers.

One task is one call, and the room for agents is the market over calls per agent. The plan is V33's with misses
pledging 10%, at $0.001 a fetch, fetches booked the month they happen. Ten years, 200 draws, medians:

| Run | Agents, month 60 / 120 | Paid fetches a month, month 24 / 60 / 120 | Paid a month, month 60 / 120 | Money target | Covered, month 60 / 120 | UNB, month 120 |
|---|---|---|---|---|---|---|
| Plan, no outside market (V35) | 3.4M / 163M | 35M / 586M / 38.7B | $317k / $23M | month 30 | 61.9% / 87.0% | $10.24 |
| Plan, market 300M, 3x then 1.45x | 15.5M / 417M | 75M / 3.0B / 116B | $1.5M / $66M | month 24 | 71.2% / 91.7% | $23.01 |
| Small market: 100M, 1.5x then 1.15x | 580k / 1.6M | 20M / 85M / 298M | $48k / $186k | month 44 | 50.7% / 62.1% | $0.24 |
| Large market: 1B, 4x then 1.6x | 154M / 9.8B | 296M / 35B / 2.7T | $17M / $1.6B | month 17 | 82.9% / 93.9% | $425.93 |
| Slow to adopt (0.1% a month) | 4.1M / 158M | 37M / 732M / 44B | $395k / $24M | month 29 | 61.3% / 89.1% | $12.31 |
| Quick to adopt (5% a month) | 36M / 703M | 232M / 8.2B / 198B | $4.1M / $116M | month 17 | 78.5% / 93.1% | $38.95 |
| Market, $0.01 a fetch | 51M / 1.3B | 67M / 3.8B / 121B | $18M / $694M | month 13 | 80.7% / 92.0% | $126.55 |
| Today + bounties, market | 13.6M / 399M | 49M / 2.2B / 92B | $1.0M / $51M | month 27 | 60.7% / 78.0% | $6.08 |
| Route token, misses 10%, market | 15.1M / 416M | 64M / 2.9B / 116B | $1.4M / $66M | month 25 | 70.6% / 91.3% | $19.67 |
| Today's traction, no outside market | 314 / 355 | 4k / 9k / 13k | $8 / $11 | never | 19.9% / 22.8% | $0.00 |
| Today's traction, market | 790k / 19.6M | 2.0M / 56M / 2.5B | $33k / $1.5M | month 59 | 43.6% / 72.4% | $1.41 |
| Today's traction, market, quick to adopt | 5.1M / 114M | 17M / 471M / 16.9B | $268k / $10M | month 36 | 55.9% / 84.3% | $5.88 |

**Findings:**

- **Natural demand roughly triples fetches and gives agents a ceiling.** With the 300M market the plan gets 3.0B paid
  fetches a month at month 60 against 586M on word of mouth alone, and agents reach 31% of the market's by month 120.
  The top tenth of draws now stops at 738M agents instead of running unbounded.
- **It makes Unbrowse grow at today's traction.** On today's telemetry (92% monthly churn), word of mouth alone never
  takes off: 314 agents at month 60. With the market, agents reach 790k at month 60 and $33k a month, and the money
  target passes at month 59. If agents adopt at 5% a month, it passes at month 36.
- **The market's size is the biggest unknown.** 100M tasks slowing to 1.15x a year gives 298M fetches a month at month
  120 and UNB $0.24; 1B growing 1.6x gives 2.7T and $425.93. Measuring agent browser tasks (Browserbase-style session
  counts, the node's own misses) would narrow it most.
- **With a fixed market of tasks, a lower fee doesn't bring more fetches.** If agents' tasks are set by what they need,
  $0.01 and $0.001 bring about the same fetches at month 120 (121B and 116B), and $0.01 pays ten times the money. Both
  are far below the $0.126 browse. V35's 3x more fetches at $0.001 came from assuming agents call more when routes are
  cheaper, with no limit on how many agents there are.
- **The designs keep their order.** With the market, the plan leads at month 60 (71.2%, against 70.6% for the token and
  60.7% for today's design) and stays level with the token at month 120 (91.7% against 91.3%).

## 23. The confirmation: every design under the same corrections (V37)

Lewis, 7 Nov 2026: "so did we decide the route coin route token or current yet", then "run the confirmation". Every
design runs with every correction so far: fetches booked the month they happen (V35), the outside market of agent web
tasks (V36), own-bond fraud with no bait and switch (V32), and misses pledging 10% of the browse cost (V33). Builders'
take is against today's model under the same corrections, with no bounties and no pledges. Ten years, 200 draws, medians.

$0.01 a fetch, market of 300M tasks a month, traction takes off:

| Design | Covered, month 24 / 60 / 120 | Builders' take, at sale / at month-120 price | UNB, month 120 | Investors' or pledgers' return (draws losing) |
|---|---|---|---|---|
| Today + bounties | 47.0% / 75.2% / 91.7% | 1.41x / 1.66x | $92.20 | 29% (0%) |
| Route token, callers buy 10% | 47.1% / 75.4% / 91.9% | 1.40x / 1.53x | $92.48 | 43% (0%) |
| Route coins, improved, 30M | 47.2% / 74.7% / 91.0% | 1.10x / 1.06x | $102.87 | -18% (94%) |
| Stake routes (the plan) | 49.7% / 80.7% / 92.0% | 1.30x / 2.08x | $126.55 | 55% (0%) |

The plan's lead over the token, in points of coverage:

| Case | Month 60 | Month 120 |
|---|---|---|
| $0.01, market 300M | +5.4 | +0.1 |
| $0.001, market 300M | +0.6 | +0.4 |
| $0.01, small market (100M, 1.5x then 1.15x) | +1.0 | 0.0 |
| $0.01, large market (1B, 4x then 1.6x) | 0.0 | -0.3 |
| $0.01, today's traction | +3.3 | -0.5 |

**Findings:**

- **The route token adds nothing over today's design once both have bounties and miss pledges.** They're within 0.4
  points of coverage in every case, builders take the same, and UNB is the same. The token's earlier lead came from
  comparing it with today's design without miss pledges.
- **Route coins lose.** Coverage is the same or lower (62.1% at month 60 against 71.2% for the plan at $0.001), builders
  take 1.10x against 1.30-1.41x, and coin investors lose money in 94% of draws at $0.01.
- **The plan leads early and ties late.** It's ahead at month 60 in four cases of five (5.4 points in the main case, 3.3
  at today's traction) and level with every other design by month 120. UNB is highest under it ($126.55 against
  $92.48) because all route income goes to stake.
- **Builders' take under the plan depends on how it's valued.** Sold all at once into the pool, it's 1.30x today's model
  against 1.40x for the token; at the month-120 price it's 2.08x against 1.53x. Builders hold their pay as stake, so its
  value rises with UNB.
- **The big lever is bounties posted on a miss, in any design.** With them, today's design comes within a point of the
  token.
