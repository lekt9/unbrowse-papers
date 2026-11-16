# Unbrowse economy calculator: report

> **Historical.** This report models the design before route coins (the entry bond, the route pool, bounty shares and the 55/30/5/5/5 split), with protocol numbers from `calc/protocol-before-route-coins.toml`. The current design is in `protocol/spec/`; its evidence is the Quint spec in unbrowse-core (`unbrowse-settlement/spec/coins/`). Verdicts that turn on the split, the bond, the route pool, bounties or forfeits do not carry over.
>
> Within that design, the models run on Draft 57 defaults and predate spec §70–§72: their verdicts on seats, the refund right and the deposit describe retired rules, and S4 describes the Draft 50 bounty and match that spec §80 retired. D1 checks the bounties of spec §80 (adopted 2 Nov 2026).

Generated 2026-11-11 from commit 3e96fcf with `python3 -I calc all`. Defaults are Whitepaper Draft 57 (calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.

## Verdicts

Status comes from the UNDECIDED pass (calc/undecided.py): every input in params.toml marked UNMEASURED, and every MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' verdict that is the scenario the Metric line names (Q4: contributors reprice, so FIRM breaks). E*/S* reproductions are swept over params.toml inputs only; market_mc.py internals are not swept.

Map size is a function of time (Lewis, 26 Oct 2026): sites(t) grows from today's 512 registry hosts (month 0 only; the API's 641-643 counts tools) toward the indexable web (`map.ceiling_sites`, Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames) by the two-sided growth model fitted to prod telemetry (G1: published sites draw agents, agents' learns and paid calls add routes, routes break), or along the old logistic curve (M1). Every map-dependent question reports months 0, 6, 12, 24, 36, 48, 60 and the ceiling. The per-seat fee (`seats.fee_rule` = least, a proposal) is in R2, G2 and F1-F6. Map value = R(t) x measured rebuild cost per route, shown in both regimes: scripted engine $0.00017 (Fargate; $0.0010 at Browserbase's price) and model-driven $0.126 (sim/rebuild-2026-10-26 in the proof run, spec §39). The S1-S8 and E1-E9 reproductions keep the red team's fixed 2,000 routes by design so they stay byte-identical to the archived runs; the re-run questions use R(t).

17 FIRM breaks, 2 FIRM depends, 20 FIRM holds, 38 UNDECIDED of 77 questions swept.

| id | question | verdict at defaults | status | settle first |
|---|---|---|---|---|
| M1 | Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling | depends on map growth (retention, discovery elasticity and breakage under the two-sided model; speed and shape under the logistic): routes at month 60 span 1,915 to 272,175,200 | UNDECIDED | measure `market.contributors` |
| R1 | Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | holds | UNDECIDED | measure `seats.honest_seats` |
| R2 | Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map | holds over months 0-60 (scripted rebuild, per-seat fee least): worst cost / prize 114x | UNDECIDED | measure `seats.honest_seats` |
| G1 | Two-sided growth: does the map grow exponentially, how fast, and what bounds it? | breaks at measured couplings: routes double every 38.3 months (months 12-36), against 12.84 for comparable networks; matching them needs month-1 retention near 59% (measured 8%) | UNDECIDED | measure `flywheel.web_zipf_s` |
| G2 | Per-seat fee as the map grows: attack cost / prize from month 0 to the ceiling, both regimes | holds at every map size: lowest attack cost / prize 1.5x over months 0-1,199 and the ceiling, both regimes, measured and comparable growth (per-seat fee least) | UNDECIDED | decide `seats.fee_rule` |
| Q1 | Does a native token secure anything a USDC bond does not? | breaks | UNDECIDED | measure `attack.p_detect` |
| Q2 | 'A token creates value out of nothing': how much can issuance fund before revenue? | depends on paid demand arriving by month 20 | UNDECIDED | decide `issuance.decay` |
| Q3 | Can locked, issued starter grants secure early routes? | breaks | FIRM breaks |  |
| Q4 | Bond = k x trailing 30-day UNB earnings, all in UNB | depends on contributors not repricing (they will) | FIRM breaks |  |
| Q5 | 'If they attack, it gets harder as they drive UNB up' | breaks | UNDECIDED | measure `seats.honest_seats` |
| Q6 | Cold start as the map grows: who earns what, and does any claim pay its gas? | breaks (from month 7 as the map grows) | UNDECIDED | measure `flywheel.web_zipf_s` |
| Q7 | USDC settlement plus a contribution ledger and a token trigger, vs UNB now | holds | FIRM holds |  |
| S0 | Do the red team's S1-S8 numbers reproduce? | holds | FIRM holds |  |
| S1 | Cold start, re-run at Draft 51's illustrative fee | depends on agents accepting a 100x higher fee (A10) | UNDECIDED | measure `market.agents` |
| S2 | Key-share seat capture under Draft 51 (seat needs a payer record) | breaks | FIRM breaks |  |
| S3 | Treasury unlock: faked milestone vs Draft 51 time vesting | holds | FIRM holds |  |
| S4 | Bounties and treasury match (Draft 50; retired by spec §80, see D1) | breaks (retired design) | FIRM breaks |  |
| S5 | Free-riding by fail-marking under the earned refund right | breaks | FIRM breaks |  |
| S6 | UNB falls 80%: pledge re-trigger under Draft 51 | breaks | FIRM breaks |  |
| S6b | Unbonding sell wall, after a crash and after a pump | breaks | UNDECIDED | decide `pool.depth_usd` |
| S7 | Sell pressure from 100M UNB vesting over 6-12 months (Draft 51 sizes) | depends on paid demand above ~$10k/month | FIRM depends |  |
| S8 | Listing priority race under Draft 51 | holds | FIRM holds |  |
| E0 | Do E1-E9 reproduce? | holds | not swept (slow) |  |
| E1 | Selection and breakage under Draft 51 (exploration only on gaps, verified complaints) | holds | FIRM holds |  |
| E3 | Fake failures to sink a competitor, under Draft 51 | breaks | FIRM breaks |  |
| E4 | Payers marking uses failed, under the earned refund right | breaks | FIRM breaks |  |
| E5 | Withholding holders under Draft 51 (moved off the ring) | holds | FIRM holds |  |
| E6 | Holding economics by split | holds | FIRM holds |  |
| E7 | Trial-credit farming with the $5 deposit | breaks | FIRM breaks |  |
| E9 | Review farm price at Draft 51's fee | breaks (paper understates by up to 2x) | FIRM breaks |  |
| P1 | How much of a fake fee does a self-payer get back, by split? | breaks | FIRM holds |  |
| P2 | Is the UNB locked by pledges material against the float? | breaks at launch | FIRM breaks |  |
| P3 | Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes | breaks | FIRM breaks |  |
| P4 | Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | UNDECIDED | decide `pool.depth_usd` |
| P5 | Can the company live on protocol revenue? (team $15k/month) | breaks | FIRM breaks |  |
| P6 | How deep must the pool be for a customer's $1,000 top-up? | holds | FIRM holds |  |
| P7 | Mapper economics: fetches a route needs to cover its upkeep | breaks | FIRM breaks |  |
| P8 | Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80% | holds | FIRM holds |  |
| P9 | Escrow nobody claims: how much sits there? | depends on the unclaimed-escrow rule (open) | UNDECIDED | measure `market.site_claim_rate` |
| P10 | Token research trigger: when would $25k/month from 25 outside payers arrive? | breaks | UNDECIDED | measure `demand.start_usd_month` |
| P11 | Partner allocation (0.5% of supply) value | holds | FIRM holds |  |
| P12 | Knob sweeps and price-path sims of 22-24 Oct | depends on porting formal/knobs (not done) | FIRM depends |  |
| N1 | Self-paid records satisfy every 'record' boundary | breaks | FIRM breaks |  |
| N2 | Splits without a holder share make failed lines free and leave keys unheld | holds | FIRM holds |  |
| N3 | Dump-then-buy: when does a borrowed dump make seat bonds free? | holds | UNDECIDED | measure `pool.panic_follow` |
| N4 | TWAP manipulation of dollar anchors | breaks | UNDECIDED | decide `pool.depth_usd` |
| Q8 | pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | breaks at $50,000 of seat stake; depends on honest seat stake >= $84,491 | UNDECIDED | measure `pos.honest_stake_usd` |
| Q9 | Map-copy value as the map grows, and the seat stake that makes copying it unprofitable | holds | UNDECIDED | measure `flywheel.routes_per_contributor_month` |
| Q10 | Rented stake: lending market and liquid staking | holds | UNDECIDED | measure `flywheel.routes_per_contributor_month` |
| Q11 | Insider capture: treasury, reserve and LP staking seats | breaks without the insider ban | UNDECIDED | measure `pos.honest_stake_usd` |
| Q12 | Withholding under an inactivity leak vs Draft 51 benching | holds (bench + leak) | FIRM holds |  |
| Q13 | Slow accumulation and dump-then-stake against pos_seats | breaks | UNDECIDED | measure `pool.panic_follow` |
| Q14 | Start small: security over 24 months when seat stake is only earned UNB | depends on agents: first month 1,000: 1, 10,000: 1, 100,000: 1 | UNDECIDED | measure `flywheel.routes_per_contributor_month` |
| X1 | Exit loss, not purchase cost, as the seat KPI | breaks | UNDECIDED | measure `seats.honest_seats` |
| X2 | Slow accumulation premium | breaks | UNDECIDED | measure `seats.honest_seats` |
| X3 | Issuance wash by role set | breaks | UNDECIDED | decide `issuance.per_paid_usd` |
| X4 | Grant farming: G x P(vest) - entry cost | breaks | FIRM breaks |  |
| F1 | The race: does seat stake grow as fast as the map value? | holds | UNDECIDED | decide `seats.fee_rule` |
| F2 | Weak point: early, hype peak or mature? | holds | UNDECIDED | decide `seats.fee_rule` |
| F3 | Crash: an 80% fall at the worst point, does the flywheel stall or recover? | holds | FIRM holds |  |
| F4 | Stalled flywheel (Helium case): contributors come, paid demand does not | holds | UNDECIDED | decide `seats.fee_rule` |
| F5 | Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | holds | UNDECIDED | decide `seats.fee_rule` |
| F6 | Which single lever moves CoC/PfC most? | holds | UNDECIDED | decide `seats.fee_rule` |
| H1 | Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)? | breaks | UNDECIDED | measure `market.zipf_s` |
| H2 | Proposal 1 (adopted, §47.2): what the holders' 5% costs contributors, the wash bound and the company | holds | FIRM holds |  |
| B1 | Proposal 2: capacity scaled by the bond's current dollar value | breaks | FIRM breaks |  |
| D1 | Bounties: does self-dealing, stiffing or a failed route move UNB it shouldn't? | holds | FIRM holds |  |
| V1 | Where one paid line goes, end to end | holds | FIRM holds |  |
| V2 | Does verifying pay? Pool yield on staked UNB | holds | FIRM holds |  |
| V3 | UNB demand from use: buys against sells | holds | UNDECIDED | measure `economy.topup_elasticity` |
| V4 | Does the burn batch cap bind? | holds | UNDECIDED | measure `economy.demand_mode` |
| V5 | Dormant stake under spec §91: who earns a route's pool | depends on the §91 decision: 17.2% of pools to dormant stake by month 24 | UNDECIDED | measure `economy.dormant_share_month` |
| V6 | Self-paid checks and wash use under stake-only bonds | holds | FIRM holds |  |
| V7 | Company revenue against $15k a month | breaks | UNDECIDED | measure `economy.price0_usd` |
| V8 | Unlock pressure at months 3 and 6 | breaks | UNDECIDED | measure `economy.liquidity_share` |
| V9 | Which loops drive the economy: cut each link and see | depends on demand growth and pool depth: the flywheels run on paid use, not on price | UNDECIDED | measure `economy.price0_usd` |
| V10 | Bounty stakes: what each side holds after a release | holds | FIRM holds |  |
| V11 | Bidding for stake: earlier stakers earn more, at what cost to later verification? | depends on pairing with the §91 lapse: without it, early multipliers cost later verifiers | not swept (slow) |  |
| V12 | Sniping a new route: does an early multiplier pay a wallet that stakes and never uses it? | breaks without the §91 lapse; with it, an early multiplier still needs a listing window | not swept (slow) |  |
| V13 | A Graph-style curve: are early exits paid from later deposits? | breaks and is rejected as a design; the ladder and vintage rules return stake at par | not swept (slow) |  |
| V16 | Earlier stake earns because entry is cheaper: a rising entry fee instead of a multiplier | depends on where the fee goes: burned works but halves backing; paid to incumbents breaks | not swept (slow) |  |
| V17 | Staking is bidding: a share price for each route, bought up | depends on the trade-off: a working market that pays builders upfront, at the cost of later verifiers and sniping | not swept (slow) |  |
| V14 | Psychology and FOMO: which conclusions survive real behaviour? | depends on behaviour inputs: the token's path does, paid use mostly does not | not swept (slow) |  |
| V15 | Defaults: does turning auto-staking on by default change who verifies? | depends on the opt-in rate (unmeasured): 2.4x the verifying nodes, 0.99x the stake | not swept (slow) |  |
| V18 | Optimising for the S-curve: paying the early primary indexer without costing growth | holds for the usage rule on earned stake: early indexers paid, growth kept, snipers not paid | not swept (slow) |  |
| V20 | Staking as a bidding auction for each route's pool | breaks for the S-curve goal: the auction rewards early capital and snipers, not the early indexer | not swept (slow) |  |
| V19 | Accelerating adoption: which levers pull the S-curve forward, and what each costs in security | holds with loops + steps + depth reaching $100k a month in month 28 | UNDECIDED | measure `growth.discovery_elasticity` |
| V21 | The coupled system: coverage, security and the token under each pool rule | breaks for §93 as adopted at network scale: it costs verifiers and security for a 1% gain in coverage; the lapse is what helps | not swept (slow) |  |
| V22 | Does a rising price get bountied sites indexed? | depends on the year-one price: a UNB bounty loses value while the price is below the start, so sites wait | not swept (slow) |  |
| V23 | Optimising for fast coverage, security and a steadily rising price | depends on adoption: with no selling and these levers the drawdown falls when use grows, and nothing saves the price when it doesn't | not swept (slow) |  |
| V24 | The FDRY airdrop and the 8% bounty budget | holds with two fixes: count route stake as held in FdryAirdrop, and pace the bounty budget | not swept (slow) |  |
| V25 | Market forces that put stake on routes before they are popular | holds for a usage curve on every stake at 4x or below: stake arrives before traffic and snipers aren't paid | not swept (slow) |  |

## Missed-anything pass

### (a) Results that changed between old drafts and Draft 51

| question | what | old | Draft 51 (calculator) |
|---|---|---|---|
| S1 | S1 network $/month at 1,000 agents | $2.00 | $200.00 |
| S2 | S2 cost of 1,000 seat ids | $6 (Draft 50) | $10.14 self-paid (paper says $206) |
| S3 | S3 cost to unlock a treasury third | $87 + $3.3k recycled | not possible (time only) |
| S5 | S5 copy the map | 2,000 routes free in ~2 h (2,500 sponsored ids) | 7,602 routes (month 60) for $3.85 in 2 epochs, one id |
| S6 | S6 days at half pay after -80% | ~60 (Draft 50) | 60 (unchanged rule) |
| S8 | S8 copier window | 24 h (daily reserve root) | 1 h (hourly), 0 if the node posts its own root |
| E1 | E1 picks to best | 96% | 99% |
| E3 | E3 free fake failures | ~1,220 fees/day to attacker | 0 unverified; 50/colluder/day verified |
| E4 | E4 careful cheater avoids | 18% (T=25%, no M1) | 18% shading, 95% padding |
| E7 | E7 farmer net/day at 1,000 ids | $12.17 | $9.43 |
| D1 | bounty farming (S4) | 100 matched bounties pay $500 for gas | self-dealing returns 90% of stake |

### (b) Verdicts that flip inside a plausible range

Each row: the knob, its default, the value where the question's threshold is crossed, and on which side it holds.

| question | knob | default | flips at | holds when knob is | range searched |
|---|---|---|---|---|---|
| Q1 Does a native token secure anything a USDC bond does not? | `shock.crash` | -0.8 | -0.09091 | above | -0.9 to 0 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `demand.arrival_month` | 6 | 21 | below | 0 to 36 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `demand.growth_month` | 0.25 | 0.09056 | above | 0 to 0.5 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `issuance.monthly0_unb` | 10000000 | 12,226,323 | below | 1e+06 to 5e+07 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `pool.depth_usd` | 100000 | 80,247 | above | 10000 to 1e+06 |
| Q3 Can locked, issued starter grants secure early routes? | `attack.never_paid_gain_usd` | 20 | 1 | below | 0.1 to 100 |
| Q4 Bond = k x trailing 30-day UNB earnings, all in UNB | `pledge.k_months` | 1.0 | 4.917 | above | 0.5 to 10 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.seat_bond_usd` | 10.0 | 24.49 | above | 1 to 200 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.honest_seats` | 200 | 490 | above | 20 to 2000 |
| Q6 Cold start as the map grows: who earns what, and does any claim pay its gas? | `market.agents` | 1000 | 3,071 | above | 100 to 1e+06 |
| S6b Unbonding sell wall, after a crash and after a pump | `pool.depth_usd` | 100000 | 452,488 | above | 10000 to 1e+07 |
| P1 How much of a fake fee does a self-payer get back, by split? | `fees.pool_fee` | 0.04 | 1.895e-15 | above | 0 to 0.05 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | `pool.depth_usd` | 100000 | 669,409 | above | 10000 to 1e+07 |
| N1 Self-paid records satisfy every 'record' boundary | `fees.fee_usd` | 0.01 | 0.0003 | below | 0.0001 to 0.1 |
| N3 Dump-then-buy: when does a borrowed dump make seat bonds free? | `pool.panic_follow` | 0.5 | 0.703 | below | 0 to 2 |
| N4 TWAP manipulation of dollar anchors | `pool.depth_usd` | 100000 | 343,484 | above | 10000 to 1e+07 |
| Q8 pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | `pos.honest_stake_usd` | 50000 | 84,491 | above | 10000 to 1e+08 |
| Q8 pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | `pos.unbond_epochs` | 30 | 329 | above | 0 to 365 |
| Q11 Insider capture: treasury, reserve and LP staking seats | `pos.honest_stake_usd` | 50000 | 3,640,434 | above | 10000 to 1e+09 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pool.panic_follow` | 0.5 | 0.4617 | below | 0 to 2 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 36,143 | below | 1000 to 1e+06 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 71,612 | above | 1000 to 1e+06 |
| X1 Exit loss, not purchase cost, as the seat KPI | `seats.fixed_bond_usd` | 50.0 | 100.3 | above | 10 to 5000 |
| X3 Issuance wash by role set | `issuance.per_paid_usd` | 1.0 | 0.1802 | below | 0 to 2 |
| H1 Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)? | `holding.cost_usd_route_month` | 0.003 | 0.0005397 | below | 0.0003 to 0.3 |
| H1 Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)? | `demand.start_usd_month` | 200 | 1,112 | above | 20 to 2000 |

### (c) Failure modes not covered by any earlier question

Found while building (registered as N1-N4 and in the Draft 51 re-runs):

- **N1 Self-paid records satisfy every 'record' boundary.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.
- **S5 Free-riding by fail-marking under the earned refund right.** Fresh ids get nothing free now. But one id with a self-paid record copies all 7,602 bodies of the month-60 map for $3.85 instead of $76.02 (95% avoided), padding with 22,806 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.
- **N2 Splits without a holder share make failed lines free and leave keys unheld.** Under 60/30/5/5 or 60/35/5 a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying the map's 7,602 bodies (month 60) by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor. Under the chosen split 55/30/5/5/5 holders take 5.00% of each line, so a failed line pays them and copying by padding costs $3.85 (H1).
- **N3 Dump-then-buy: when does a borrowed dump make seat bonds free?.** At $10k depth the dump pays for itself once others sell about a quarter as much as the attacker dumped; at $100k it costs about the loan interest. Thin launch pools plus any UNB lending market make seat bonds cheap or free; a bond is only as strong as the pool it is bought in.
- **N4 TWAP manipulation of dollar anchors.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $2,911 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.
- **Q4 Bond = k x trailing 30-day UNB earnings, all in UNB.** Only if contributors never reprice. With fees in UNB and no repricing the ratio never moves (1.00) and nothing is withheld (0 days). But the paper's answer to a crash is repricing, and once contributors restore their dollar income the trailing UNB earnings jump 5x, the bond is short again for 49 days at half pay, and bond/gain dips to 0.22 (dollar-anchored Draft 51: 60 days, 0.26). With USD-quoted buyers it is the same (49 days) and it is countercyclical in UNB: 5.0x the UNB is locked after the crash. k must be about 4.9 months of earnings (paper: 1) to keep the ratio above 1 through the crash, and a bigger k is short for longer.
- **S6b Unbonding sell wall, after a crash and after a pump.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.
- **P4 Is the rewards reserve big enough, and is selling it 'a small sale'?.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At a $172k FDV (a small launch) it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.
- **Q3 Can locked, issued starter grants secure early routes?.** No. To deter a $20.00 fraud on a never-paid route the grant must be worth at least $40.00 when it unlocks; any grant worth more than one extra identity is farmed. An identity with a record costs $0.04 when the record is self-paid (own routes, own 3 domains, own holders lose nothing, A16) and $0.24 when paid to others; only personhood ($5.04) leaves a window. A grant that never unlocks costs the attacker nothing to burn, so it secures nothing.

Found while modelling pos_seats (Q8-Q14) and the analysis run's questions (X1-X4):

- **Reading is free to slash.** Colluding holders who recombine a key privately sign nothing, so pos_seats' cost of corruption for copying is only the exit loss (carry, slippage, OTC spread), about 3% to 12% of the stake (Q8, X1). Slashing covers conflicting bodies and protocol releases, not the attack that pays.
- **Per-epoch resampling leaks every key.** If the same key is re-dealt to a fresh committee each epoch, an attacker with 20% of stake sees 83% of routes in a month (Q8). Resample per version, or re-key when a committee changes.
- **Symmetry at 3 of 5.** 50% of routes needs exactly 50% of stake; below that, capture falls fast (20% of stake: 6% of routes), so the attacker's cheapest profit per dollar is near 44% of stake, not 50% (Q9).
- **Insider blocks dwarf public stake.** Without an eligibility ban the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 99.0% of routes at month 24 against $50k of public stake; earned-only distribution still hands 99.8% to the founder as top contributor (Q11).
- **Security budget (Gans-Gandal).** The holders' share pays for $1,200 of honest stake at the pilot and $120,000 at 100,000 agents at a 10% cost of capital, while CoC/PfC >= 1.5 needs about 7.5x the map value, and the map grows: $9.71 / $6,991 at month 60 and $293,829 / $217,779,173 at the ceiling (scripted / model-driven rebuild cost) (Q9).
- **Leak alone hurts availability.** A withholder that stays on committees while leaking disrupts 16% of routes an epoch at 30% stake; bench at once and leak while benched (Q12).
- **Issuance per paid dollar is a wash subsidy.** Owning route, site and holders loses nothing, so any UNB minted per self-paid dollar is profit; earned-only release must count only attested unrelated payers (X3, Q14).

Found while modelling the token flywheel (F1-F6):

- **Earned-only stake starts at zero; the map does not.** Seat stake is earned per paid dollar, so CoC/PfC is 106.738 / 113.339 / 205.672 (slow / base / fast) at its lowest after month 12 and needs a 1x value band to hold 1.5 from month 12 (F1, F5). Launch needs another seat rule (Draft 51 record seats or bonds) until earned stake catches up.
- **Security in the middle is borrowed from momentum.** The base peak (120.56 (month 7)) comes while paid use grows and the speculative premium lifts price over the anchor; when growth slows the premium goes and the ratio falls (106.74 / 117.08 / 3499.85 at month 59, slow / base / fast) (F1, F2).
- **A faster flywheel is not safer late.** It saturates the agent market and splits a fixed, halving release among more contributors; pay falls under reservation, churn rises and leavers take their stake (F1). Stake should outlive the contributor: lock or vest staked UNB to route upkeep, not to the person.
- **The launch float dilutes the anchor.** UNB in circulation that nobody stakes (the pool's 100M) lowers price per UNB without adding stake; it ranks among the top levers (F6). Not in the brief's lever list.
- **Stake is UNB, the prize is dollars.** An 80% fall cuts CoC/PfC 80% the same day; the worst month to fall is 48 (months to recover, transient / permanent: 1 / 1), and even a recovered price leaves fewer contributors for good because growth compounds (F3).
- **The top lever is washable.** Top: launch float (not in brief) (washable: no). Fee level, the value band and issuance per paid dollar all act through measured paid use, which a self-payer owning route, site and holders produces for free (X3). The top lever that cannot be washed is launch float (not in brief), which today does not exist: reading signs nothing (Q8).
- **Map decay never binds at the default upkeep.** One contributor keeps 500 routes working, so even the 11% contributor loss of a permanent re-rating in month 12 leaves every route maintained (F3). At 50 routes per contributor 82% of routes go unmaintained without any crash, and the same re-rating costs 1% of agents instead of 5%. Needs a measured upkeep number.

The analysis run's proposed ids map as: q8 -> X1, q9 -> X2, q10 -> Q11, q11 -> Q10, q12 -> X3, q13 -> Q9, q14 -> Q4, q16 -> X4. q15 (countercyclical bid) is not modelled beyond Q4's locked-UNB column.

Found by sweeping split x fee x pool depth (48 combinations) over every fast question:

| question | default | combinations that flip it | knobs involved | example |
|---|---|---|---|---|
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | holds | 24 of 48 | fees.split, pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| S6b Unbonding sell wall, after a crash and after a pump | breaks | 16 of 48 | pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| P1 How much of a fake fee does a self-payer get back, by split? | holds | 12 of 48 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | 16 of 48 | pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| N1 Self-paid records satisfy every 'record' boundary | breaks | 12 of 48 | fees.fee_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N2 Splits without a holder share make failed lines free and leave keys unheld | holds | 24 of 48 | fees.split | fees.split=60/30/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N4 TWAP manipulation of dollar anchors | breaks | 16 of 48 | pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | breaks | 32 of 48 | pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| X1 Exit loss, not purchase cost, as the seat KPI | breaks | 16 of 48 | pool.depth_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| H2 Proposal 1 (adopted, §47.2): what the holders' 5% costs contributors, the wash bound and the company | holds | 24 of 48 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| V19 Accelerating adoption: which levers pull the S-curve forward, and what each costs in security | holds | 24 of 48 | fees.fee_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |

### (d) Paper claims the calculator contradicts or confirms

| section | the paper says | calculator | question | verdict |
|---|---|---|---|---|
| §15 Table (threats), row 'Grinding identities' | "Each now costs a record, about $0.20 of real fees at a cent a fetch and two epochs, so about $206 rather than $6." | Self-paid records cost $10.14 for the same 1,000 ids (one unsponsored write each, a month of three domains, carry on a $0.20 call deposit), so S2 is back at its Draft 50 price. | S2, N1 | contradicted |
| §10 'The numbers come from simulation (E4...)', §19, A23 | "a careful single wallet that stays just under 25% avoids about 17% of its fees ... while a payer holds the right it avoids at most 25% of the fees on its lines." | But one id with a self-paid record copies all 7,602 bodies of the month-60 map for $3.85 instead of $76.02 (95% avoided), padding with 22,806 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others. | S5, E4 | contradicted in meaning (bound true over own lines only) |
| §7 'Why these five rules', §10 | "2,500 sponsored identities a day could copy the whole map in about two hours (S5): a missing boundary." | Closed for fresh ids; one id with a self-paid record still copies the map for about $2 in 2 epochs. | S5 | partly contradicted (the hole moved, not closed) |
| §19 'Fake failures need real people'; Annex D | "in simulation each colluder is worth about 30 fees a day, about $0.30 at a cent a fetch" | E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each. | E9, E3 | understated (29 to 58) |
| §12 Onboarding, item 1 | "the reserve converts a small amount of UNB to fund it: a small sale by the reserve" | Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'. | P4 | contradicted at $100k depth |
| §12 'What holds UNB' | "What the design avoids is forced selling" | Dollar-anchored pledges withhold half of pay for about 60 days after -80% (S6) and release about 80% of locked UNB 30 epochs after a 5x pump (S6b): forced holding in a crash, a scheduled unlock at the top. | S6, S6b, Q4 | contradicted in part |
| §17/§18 cold start | "the illustrative fee is about $0.01, replacing $0.0001 (S1)" | $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. | S1, Q6 | holds as arithmetic; demand at 100x the fee is unmeasured (A10) |
| §9 'What the larger pledge is for' | "about $700k to $715k is locked" | $615,000 with every entry paying its floor on top ($560,000 listing, $55,000 holding). | P3 | holds |
| Annex D 'Funding development' | "the pool fee yields at most about $10k a month at $1M a month" | $9,000 at $1M with 80% of payouts cashed out; $10,000 if all are. | P5 | holds |
| §7 constitution (permanent) vs Annex D split forks | "every failed line pays the holders' share" | Under 60/30/5/5 or 60/35/5 the holders' share is zero, so the permanent rule pays nothing and E6 finds no holders. 55/30/5/5/5 (adopted, spec §47.2) pays them 5% of every failed line. | N2 | holds under 55/30/5/5/5; conflicts with the 60/30/5/5 and 60/35/5 forks |
| §9 'An entry short of its pledge keeps earning' | "a route earning steadily from nothing meets its pledge in about two months" | Pledge = 30 days of earnings, filled at half of each day's claim: 60 days. | Q4 | holds |
| Memory 26 Oct PoS proposal (not in the paper) | "key holders sampled by staked UNB, so capture needs a large share of all seat stake and security grows with the network" | Capital yes: the attacker must match the honest stake ($50,000 at default). Loss no: reading is not slashable, so it loses $5,918. CoC/PfC >= 1.5 needs 7.5x the map's rebuild value, which grows with the map: $9.71 / $6,991 at month 60, $293,829 / $217,779,173 at the ceiling (scripted / model-driven); the default $50,000 falls short from never (to month 1,200) / never (to month 1,200). For a static month-0 map earned-only stake first reaches it in month (1,000 agents: 1, 10,000 agents: 1, 100,000 agents: 1). | Q8, Q9, Q14 | true for capital, false for loss: reading is not slashable, and a fixed stake loses to a map that grows toward the indexable web |
| §13 ring placement | "a ring position is fixed at H(agentId), so an identity cannot be ground close to a route it wants" | ERC-8004 agentId is sequential registry counter (not chosen, not offline-grindable); register-and-discard still reads a chosen route in 217 registrations, $1.30 with paid writes (7676.07 / 10.36x the measured rebuild cost, scripted / model-driven). | R1 | partly contradicted: not offline, but online grinding is bounded only by write cost |
| Memory / spec §39 working figure (not in the paper) | "the map is worth about $100k to copy" | Rebuild cost bounds it and it is not one number: the map grows, so its value (scripted / model-driven) is $0.11 / $81.03 at month 0, $1.29 / $957.79 at month 60 and $46,270 / $34,294,075 at the indexable-web ceiling; $100k was a placeholder. | Q9 | contradicted as a fixed figure (placeholder; the measured value is a curve over time) |
| §12 Table 14 vs a stake-weighted seat rule | "treasury 30%, reserve 10%" | Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 99.0% of routes; even at month 0 the reserve and LP alone take 94.2%. | Q11 | needs an insider-eligibility ban before any stake-weighted seat |
| Memory 26 Oct (Lewis): the token flywheel populates the map (not in the paper) | "issuance draws contributors, contributors grow routes, routes draw paid use, use lifts UNB value and seat stake" | holds; holds. | F1-F6 | true for the map, false for security early: earned stake trails the map for years and the middle depends on momentum |
| Memory 26 Oct agreed direction (not yet in the paper) | "bought, locked UNB for key-share seats" | 200 seats at $10.00 cost $2,604 bought in one day from a $10k pool, $2,084 spread over 12 months (a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs $961.68 once the bond is sold back. | Q5, N3 | would not reach the $10k target at launch depth |

## The current economy (spec §68 to §91): line flow, pool yield, UNB demand, the burn cap, dormant stake, wash use, company revenue, unlocks, loops and bounties, V1-V10; bidding for stake (proposed), V11-V13 (calc/ECONOMY.md)

### V1. Where one paid line goes, end to end

**Question.** For a passed detail line, where does each unit go once the line split (R4.1), the entry / pool split (R6.25), the pool (R6.26) and withholding (R6.9) have all run, and does it add up for every price?

**Assumptions.**
- prices 1 to 2,000 and 9,000 to 11,000 smallest units; the builder's share of its route's stake 0, 0.5 and 1

**Metric.** lines in 4,000 prices whose parts differ from the price. **Pass threshold:** = 0.

**Result.** Every unit lands somewhere: 0 mismatches over 4,000 prices and every stake case. On a route whose builder holds all the stake and serves its own entry, a $0.01 line pays the builder 30.0% in USDC now and stakes 30.0% as UNB bought from the pool; 30% goes to the site's escrow, 5% to the platform and 5% to the burn. So about 30% of every paid dollar becomes a UNB buy that stays staked, six times the burn. When other wallets verify the route, the 16.5% pool moves to them pro rata, and half of what they collect is withheld too if they also list.

| number | value |
|---|---|
| builder now | 30.0% |
| withheld to stake | 30.0% |
| burn | 5% |

| a $0.01 line | route with stake, builder holds all of it | builder holds half the stake | no counted stake on the route |
|---|---|---|---|
| website escrow | 30.0% | 30.0% | 30.0% |
| platform | 5.0% | 5.0% | 5.0% |
| burn | 5.0% | 5.0% | 5.0% |
| server (other node) | 0.0% | 0.0% | 0.0% |
| builder paid now | 30.0% | 25.9% | 30.0% |
| builder withheld -> stake | 30.0% | 25.9% | 30.0% |
| other stakers' pool | 0.0% | 8.2% | 0.0% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V2. Does verifying pay? Pool yield on staked UNB

**Question.** What USDC yield does stake earn from route pools (R6.26), how does it move as stake, volume and price change, and does it stay above the return a verifier needs?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.unstake_month` = 0.02 (comparables (calc/COMPARABLES.md §8): stake is mostly passive; 3% of ATOM stakers redelegated in H1 2025 (Everstake); 94% of Cardano delegators never changed their first choice (arXiv 2607.11601); base unstaking about 1-3% a month before the yield response)
- `economy.sell_after_unstake` = 0.6 (comparables (calc/COMPARABLES.md §4): operators with dollar costs sell most liquid rewards: listed BTC miners sold >40% (Mar 2025) to ~70% (Apr 2025) of output, CleanSpark 553 of 568 BTC (Feb 2026); no source for FIL, HNT, GRT operators)
- `economy.float_sell_elasticity` = 0.05 (assumption: share of outside float sold per month for each 100% rise in price over the last 30 days (holders taking profit))
- `economy.lister_serves` = 0.8 (assumption: share of the serving share (R4.3) paid to the listing wallet's own nodes, so withheld (R6.9); 'often the contributor')
- `economy.verifier_lists` = 0.5 (assumption: share of verifiers' pool earnings collected by wallets that also list, so withheld (R6.9 applies to claims of a wallet that lists))

**Metric.** pool APR at month 12 less the hurdle. **Pass threshold:** >= 0.

**Result.** Pool yield is 12.5% at month 12 against a 4% hurdle. The pool is 16.5% of detail fees (30% of the 55% contributor share), paid in USDC to counted stake valued in UNB, so yield = fees x 0.165 x 365 / (stake x price). Three things pull it down: more stake (top-ups come while yield beats the hurdle, which is the balancing loop that holds it near the hurdle), a higher UNB price, and withholding, which keeps adding builder stake whether or not the yield is high. Volume pulls it up. At $1,000 of paid volume a day, $1M of stake earns 6%. Stake follows fees: in steady state the stake's dollar value is about pool fees x 365 / hurdle, so $1,000 a day carries about $1,505,625 of stake at a 4% hurdle.

| number | value |
|---|---|
| APR month 12 | 12.5% |
| hurdle | 4% |

| month | paid that month | staked UNB | price $ | pool APR |
|---|---|---|---|---|
| 6 | $311.34 | 2.24M | 0.00027 | 107.5% |
| 12 | $557.57 | 27.58M | 0.00035 | 12.5% |
| 24 | $1,097 | 70.50M | 0.00073 | 4.4% |
| 36 | $2,864 | 96.44M | 0.00141 | 4.4% |

| paid a day | $100k of stake | $1M | $10M |
|---|---|---|---|
| $100.00 | 6% | 1% | 0% |
| $1,000 | 60% | 6% | 1% |
| $10,000 | 602% | 60% | 6% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (20 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_post_unb_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.float_sell_elasticity`, `economy.fraud_forfeit_month`, `economy.growth_0_12`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V3. UNB demand from use: buys against sells

**Question.** How much USDC does use turn into UNB buys (withholding, the burn, top-ups), against the sells (unstaked UNB, insider unlocks, holders taking profit), and which way does the pool's price move?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.unstake_month` = 0.02 (comparables (calc/COMPARABLES.md §8): stake is mostly passive; 3% of ATOM stakers redelegated in H1 2025 (Everstake); 94% of Cardano delegators never changed their first choice (arXiv 2607.11601); base unstaking about 1-3% a month before the yield response)
- `economy.sell_after_unstake` = 0.6 (comparables (calc/COMPARABLES.md §4): operators with dollar costs sell most liquid rewards: listed BTC miners sold >40% (Mar 2025) to ~70% (Apr 2025) of output, CleanSpark 553 of 568 BTC (Feb 2026); no source for FIL, HNT, GRT operators)
- `economy.float_sell_elasticity` = 0.05 (assumption: share of outside float sold per month for each 100% rise in price over the last 30 days (holders taking profit))
- `economy.lister_serves` = 0.8 (assumption: share of the serving share (R4.3) paid to the listing wallet's own nodes, so withheld (R6.9); 'often the contributor')
- `economy.verifier_lists` = 0.5 (assumption: share of verifiers' pool earnings collected by wallets that also list, so withheld (R6.9 applies to claims of a wallet that lists))
- `economy.insider_sell_month` = 0.0 (Lewis, 5 Nov 2026: 'we dont sell at all', then '25% supply held 8% to bounties': Unbrowse never sells; the treasury and reserve (15% + 10%) are held and the team line (8%) funds bounties (system.bounty_budget_share). calc/COMPARABLES.md §7 keeps what selling would do)
- `economy.trade_tax_mode` = pool_fee (spec §97 (5 Nov 2026): the 4% trade tax (pool.trade_tax) is the pool's own fee, paid to Unbrowse, not on top; on_top and none stay only as V7 comparison rows)

**Metric.** net USDC into the pool at month 12 per paid dollar. **Pass threshold:** >= 0.

**Result.** At month 12 use puts $3,074 a month into UNB buys and takes $2,437 out, net 114% of paid volume. Use itself buys about 35% of every paid dollar (withholding about 30% when builders serve their own entries, the burn 5%); top-ups are outside money that the pool's yield draws in while it beats the hurdle, and early, while little is staked, they are the largest buy. Sells lag buys by the 30-epoch cooling, so a growing network buys ahead of its sells. The price path (1.4x the start by month 36 here) is a model on assumed demand and depth, not a forecast: it scales with demand growth over pool depth. Usage never reads the price, because payments are USDC (R0.6), so a falling price cannot stop paid use directly; it reaches use only through contributors' real pay (V9).

| number | value |
|---|---|
| net buy per paid $ (m12) | 114% |
| price m36 vs start | 1.4x |

| month | paid | withheld -> buy | burn buy | top-up buy | sells | price vs start |
|---|---|---|---|---|---|---|
| 6 | $311.34 | $84.25 | $15.57 | $204.58 | $738.69 | 0.27x |
| 12 | $557.57 | $144.44 | $27.88 | $2,902 | $2,437 | 0.35x |
| 24 | $1,097 | $282.44 | $54.87 | $1,885 | $2,048 | 0.73x |
| 36 | $2,864 | $738.64 | $143.20 | $5,038 | $5,302 | 1.41x |

| demand | paid, month 36 | price m12 | price m36 | staked m36, share of supply |
|---|---|---|---|---|
| comparables, central | $2,864 | 0.35x | 1.41x | 10% |
| comparables, low | $31.12 | 0.17x | 0.01x | 9% |
| comparables + a 5x step from month 18 | $15,488 | 0.35x | 4.29x | 12% |
| comparables, high | $2,257,710 | 0.86x | 2120.33x | 7% |
| old curve: flat 6 months, then +25% a month | $240,139 | 0.22x | 81.38x | 12% |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `economy.price0_usd` (unmeasured, default 0.001, measure): holds below 0.00442, breaks above; `economy.start_usd_month` (unmeasured, default 200, measure): breaks below 46, holds above; `economy.topup_elasticity` (measured, default 0.4, measure): breaks below 0.133, holds above.

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_post_unb_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.float_sell_elasticity`, `economy.fraud_forfeit_month`, `economy.growth_0_12`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.

Settle it first: measure `economy.topup_elasticity`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V4. Does the burn batch cap bind?

**Question.** R4.6 swaps at most fees.burn_batch_max_share of the pool's USDC an epoch. At what daily volume does burn pile up in the buffer, and does the modelled path reach it?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))

**Metric.** volume where the cap binds over the path's peak daily volume, less 1. **Pass threshold:** >= 0.

**Result.** The cap binds once a day's burn share exceeds 0.5% of the pool's USDC: at $1,005 of paid volume a day for a $10,050 pool (USDC side, 3% liquidity at the start price), since the burn is 5% of volume. The path peaks at $95.47 a day and the buffer's largest balance is $0.00. Above the line the buffer grows and burns next epoch (nothing is lost), and withholding's buys, which have no cap, then move the price more than the burn does. A thin pool is the case to watch.

| number | value |
|---|---|
| binds at | $1,005 a day |
| path peak | $95.47 a day |

| liquidity / market cap | pool USDC side | cap binds above (paid a day) |
|---|---|---|
| 1% | $3,350 | $335.00 |
| 3% | $10,050 | $1,005 |
| 10% | $33,500 | $3,350 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `economy.demand_mode` (unmeasured, default comparables, measure): breaks at calc; `economy.growth_24_36` (measured, default 0.08, measure): holds below 0.317, breaks above; `economy.start_usd_month` (unmeasured, default 200, measure): holds below 1,959, breaks above; `economy.step_x` (unmeasured, default 1, measure): holds below 9.79, breaks above.

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_post_unb_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.float_sell_elasticity`, `economy.fraud_forfeit_month`, `economy.growth_0_12`, `economy.growth_12_24`, `economy.growth_24_36`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.step_x`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.

Settle it first: measure `economy.demand_mode`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V5. Dormant stake under spec §91: who earns a route's pool

**Question.** Under §91 stake counts once checked and never lapses. How much of the pools goes to stake whose wallet stopped using or serving the route, and what would a lapse after L idle epochs change?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.unstake_month` = 0.02 (comparables (calc/COMPARABLES.md §8): stake is mostly passive; 3% of ATOM stakers redelegated in H1 2025 (Everstake); 94% of Cardano delegators never changed their first choice (arXiv 2607.11601); base unstaking about 1-3% a month before the yield response)
- `economy.sell_after_unstake` = 0.6 (comparables (calc/COMPARABLES.md §4): operators with dollar costs sell most liquid rewards: listed BTC miners sold >40% (Mar 2025) to ~70% (Apr 2025) of output, CleanSpark 553 of 568 BTC (Feb 2026); no source for FIL, HNT, GRT operators)
- `economy.float_sell_elasticity` = 0.05 (assumption: share of outside float sold per month for each 100% rise in price over the last 30 days (holders taking profit))
- `economy.lister_serves` = 0.8 (assumption: share of the serving share (R4.3) paid to the listing wallet's own nodes, so withheld (R6.9); 'often the contributor')
- `economy.verifier_lists` = 0.5 (assumption: share of verifiers' pool earnings collected by wallets that also list, so withheld (R6.9 applies to claims of a wallet that lists))
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)

**Metric.** share of all pool earnings paid to dormant stake by month 24. **Pass threshold:** < 25%.

**Result.** With 5% of active verifiers going idle each month, dormant stake has taken 17.2% of all pool earnings by month 24 under §91, and none under a lapse rule. It is the passive path §89 closed for delegation, reopened: a wallet checks once, stops using the route, and keeps its pro-rata share, diluting the frequent and recent users who keep checking. It also carries less risk: R6.31 reaches only stake that checked through the entry that cheated. The fix needs no timer loop in the node: count stake only if its wallet's last serve or check is within L epochs, read at claim time from one stored epoch per (route, wallet). OPEN for Lewis (formal/UnbRecent.lean, proposed).

| month | dormant share under §91 | with a 30-epoch lapse |
|---|---|---|
| 12 | 4.9% | 0.0% |
| 24 | 17.2% | 0.0% |
| 36 | 30.7% | 0.0% |

**Verdict at defaults: depends on the §91 decision: 17.2% of pools to dormant stake by month 24.**

**Status: UNDECIDED.** `economy.dormant_share_month` (unmeasured, default 0.05, measure): holds below 0.0808, breaks above.

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_post_unb_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.dormant_share_month`, `economy.float_sell_elasticity`, `economy.fraud_forfeit_month`, `economy.growth_0_12`, `economy.growth_12_24`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.step_x`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.

Settle it first: measure `economy.dormant_share_month`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V6. Self-paid checks and wash use under stake-only bonds

**Question.** With no entry bond (spec §85), can a wallet profit by paying its own route, or by paying a route to make its stake count, now that the pool pays stake?

**Metric.** most a self-payer gets back per dollar, owning the route, all its stake, the server, the site and the platform. **Pass threshold:** < 1.

**Result.** No. Owning the route, all of its stake and its serving node, a self-paid line returns 60.0%: the site's 30%, the platform's 5% and the burn's 5% leave. Owning everything but the burn still loses 5% a line (R6.28, UnbPool.wash_pool_never_free). A check bought to make stake count costs the full price and returns at most the pool's 16.5% of it, so a fake identity buys nothing a real payment doesn't. What §85 removed (a priced identity) was never what stopped wash use; the split is.

| self-payer owns | gets back | loses |
|---|---|---|
| route, all its stake, serves | 60.0% | 40.0% |
| route, no stake, another node serves | 38.5% | 61.5% |
| route, stake, server and site | 90.0% | 10.0% |
| everything but the burn | 95.0% | 5.0% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V7. Company revenue against $15k a month

**Question.** From the platform's 5% of detail lines and skill lines (R4.1, R4.9) and the 4% trade tax, which is the pool's own fee (§97), when does Unbrowse's revenue cover the team's $15k a month?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3 (owner-stated))
- `economy.trade_tax_mode` = pool_fee (spec §97 (5 Nov 2026): the 4% trade tax (pool.trade_tax) is the pool's own fee, paid to Unbrowse, not on top; on_top and none stay only as V7 comparison rows)
- `economy.outside_turnover_day` = 0.0 (assumption: outside UNB round-trip trading per day as a share of pool depth; earns the trade tax, no net price move)
- `economy.skill_share` = 0.0 (assumption: share of paid volume that is skill or execute lines (R4.9 90/5/5); none measured yet)

**Metric.** company revenue at month 24 over team cost, less 1. **Pass threshold:** >= 0.

**Result.** From the platform share alone, $15k a month needs $300,000 of paid detail volume a month. On the modelled path revenue is $229.38 at month 24. The trade tax adds 4% of the protocol's own swaps (withholding, the burn, top-ups, sells) plus any outside trading, which this model leaves at 0% of depth a day; the tax is the pool's own fee (§97; the other modes are comparison rows). The withholding buys are the steady source: about 30% of paid volume crosses the pool every epoch. No comparable network reached $300k a month of paid use inside 36 months without a product step (calc/COMPARABLES.md §9), and all agent micropayments over x402 ran about $0.2-0.4M a month raw in 2026, so the protocol's own share covers the team only at the scale of the whole category today.

| number | value |
|---|---|
| paid volume for $15k from the platform share | $300,000 a month |

| trade tax mode | month 12 | month 24 | month 36 | first month >= $15k |
|---|---|---|---|---|
| pool_fee | $253.20 | $229.38 | $602.09 | not by month 36 |
| on_top | $205.09 | $242.09 | $618.47 | not by month 36 |
| none | $27.83 | $54.53 | $141.56 | not by month 36 |

| demand | revenue m24 | revenue m36 | first month >= $15k |
|---|---|---|---|
| comparables, central | $229.38 | $602.09 | none |
| comparables, low | $25.10 | $11.28 | none |
| comparables + a 5x step from month 18 | $830.89 | $2,123 | none |
| comparables, high | $5,507 | $161,982 | 28 |
| old curve: flat 6 months, then +25% a month | $1,517 | $21,337 | 35 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** no single input flips it; all 23 dependent inputs at their worst ends together flip it to holds.

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_post_unb_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.float_sell_elasticity`, `economy.fraud_forfeit_month`, `economy.growth_0_12`, `economy.growth_12_24`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.outside_turnover_day`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.step_x`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.

Settle it first: measure `economy.price0_usd`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V8. Unlock pressure at months 3 and 6

**Question.** The team (8%) and the treasury's first tranche (5%) unlock at month 3, the second tranche (10%) at month 6 (R9.12). What does selling part of the month-3 unlock do to a pool of this depth, and how much use absorbs it?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.trade_tax_mode` = pool_fee (spec §97 (5 Nov 2026): the 4% trade tax (pool.trade_tax) is the pool's own fee, paid to Unbrowse, not on top; on_top and none stay only as V7 comparison rows)

**Metric.** price after 10% of the month-3 unlock is sold at once, as a share of the price before. **Pass threshold:** >= 50%.

**Result.** Selling 10% of the month-3 unlock (13M UNB) at once into a $10,050 pool would leave the price at 20% of where it was. Unbrowse sells none of it (Lewis, 5 Nov 2026: 'we dont sell at all. 33% supply always'), so this is what the commitment avoids; spread over months, each month's sells are absorbed only by that month's withholding and burn buys, about 35% of paid volume, so absorbing 1M UNB a month at the starting price needs about $2,857 of paid volume a month. The team's intended open-market buy of up to 7% (R9.4a) is not modelled. In the daily model, with no insider sells the price is 0.27x the start at month 6; selling 5% of unlocked UNB a month would take it to 0.08x: at comparable liquidity, unlock sells would outweigh every buy from use in the first year. Holders can't see a promise, so the commitment is worth making checkable (disclosed wallets, R11.6, or an on-chain lock).

| liquidity / market cap (pool USDC side) | sell 1% | 5% | 10% | 25% of the month-3 unlock |
|---|---|---|---|---|
| 1% ($3,350) | 53% | 12% | 4% | 1% |
| 3% ($10,050) | 79% | 38% | 20% | 6% |
| 10% ($33,500) | 93% | 71% | 53% | 27% |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `economy.liquidity_share` (measured, default 0.03, measure): breaks below 0.0899, holds above.

Unmeasured inputs it reads (180 swept): `economy.liquidity_share`.

Settle it first: measure `economy.liquidity_share`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V9. Which loops drive the economy: cut each link and see

**Question.** With every feedback link of ECONOMY.md switched on, which reinforcing loops (flywheels) and balancing loops move price, stake and paid use most at months 6, 12 and 24?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.demand_mode` = comparables (which demand curve the economy runs on: 'comparables' is the paid-use growth of comparable networks (calc/COMPARABLES.md §9, default), 'calc' is [demand] (flat, then +25% a month, which no comparable sustained past about 12 months))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.unstake_month` = 0.02 (comparables (calc/COMPARABLES.md §8): stake is mostly passive; 3% of ATOM stakers redelegated in H1 2025 (Everstake); 94% of Cardano delegators never changed their first choice (arXiv 2607.11601); base unstaking about 1-3% a month before the yield response)
- `economy.sell_after_unstake` = 0.6 (comparables (calc/COMPARABLES.md §4): operators with dollar costs sell most liquid rewards: listed BTC miners sold >40% (Mar 2025) to ~70% (Apr 2025) of output, CleanSpark 553 of 568 BTC (Feb 2026); no source for FIL, HNT, GRT operators)
- `economy.float_sell_elasticity` = 0.05 (assumption: share of outside float sold per month for each 100% rise in price over the last 30 days (holders taking profit))
- `economy.lister_serves` = 0.8 (assumption: share of the serving share (R4.3) paid to the listing wallet's own nodes, so withheld (R6.9); 'often the contributor')
- `economy.verifier_lists` = 0.5 (assumption: share of verifiers' pool earnings collected by wallets that also list, so withheld (R6.9 applies to claims of a wallet that lists))
- `economy.contributor_elasticity` = 0.5 (assumption: how paid use (through map growth) answers to contributors' real pay, the withheld half marked to market)
- holders post 1M UNB of bounties a month and 0.1% of stake is forfeited a month, so those loops are visible; Unbrowse sells none of its 33% (Lewis, 5 Nov 2026)

**Metric.** largest price change from cutting one reinforcing link at month 24. **Pass threshold:** reported.

**Result.** Cutting topup moves the month-24 price most (-84%). Withholding and yield-seeking top-ups are the two flywheels that matter: each turns paid use into UNB bought and staked. Which one dominates depends on economy.topup_elasticity (calibrated to ETH's 2-3 month catch-up, but unmeasured here): with no top-ups, cutting withholding moves the month-24 price -48%. The two substitute for each other: less withheld stake raises the yield and draws more top-ups. The burn is a sixth of withholding's size. Holders taking profit and the buyback valuation are the balancing loops (Unbrowse sells none of its 33%); unstaking on low yield rarely fires, because top-ups stop first. The token reaches use through one link only, contributors' real pay, so a price fall slows map growth gently rather than stopping paid use. There is no loop by which the price alone pulls in users.

| cut | loop | month 6: price / stake / paid | month 12 | month 24 |
|---|---|---|---|---|
| withhold_buy | R1 withholding buys UNB: claims -> 50% swapped to UNB and staked (R6.9) | -18% / -20% / 6.6% | -8% / 7% / 0.5% | -7% / 5% / -1.4% |
| burn | R2 burn buyback: 5% of every line swapped to UNB and burned (R4.6) | -8% / 1% / -0.4% | -6% / 5% / -0.1% | -6% / 6% / 0.1% |
| pool_compound | R3 builder's pool earnings are claims too, so half of them is withheld and staked again | -6% / -2% / -0.2% | -3% / 3% / 0.2% | -2% / 3% / 0.3% |
| topup | R4 yield draws stake: APR above the hurdle brings top-ups bought from the pool (R6.23, R6.35) | -49% / -61% / -2.1% | -83% / -69% / -11.8% | -84% / -42% / -6.2% |
| yield_unstake | B1 low yield sends stake out: APR below the hurdle raises unstaking, then selling (R6.24) | 0% / 0% / 0.0% | 0% / 0% / 0.0% | 0% / 0% / 0.0% |
| price_to_map | R5/B2 the token reaches use only here: withheld pay marked to market moves map growth | 2% / 0% / 6.6% | 2% / -0% / 0.5% | -0% / -1% / -1.4% |
| insider_sell | B3 unlocked team and treasury UNB sold into the pool (R9.12) | 0% / 0% / 0.0% | 0% / 0% / 0.0% | 0% / 0% / 0.0% |
| bounties | R6 bounty stakes lock UNB, burn 5% on release and leave 90% staked on routes (R8.9) | -39% / -76% / -1.6% | -47% / -31% / -6.3% | 3% / 6% / 10.0% |
| float_sell | B4 holders take profit: outside float sold into a rising price | 6% / -0% / 0.0% | 50% / -27% / 5.9% | 26% / -21% / -0.3% |
| anchor | B7 holders value UNB at a multiple of yearly buybacks and trade toward it (off unless economy.anchor_revert_month > 0) | 170% / -9% / 6.7% | 123% / -50% / 3.2% | 127% / -54% / 0.7% |

**Verdict at defaults: depends on demand growth and pool depth: the flywheels run on paid use, not on price.**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `economy.price0_usd`, `economy.skill_share`, `economy.lister_serves`, `economy.verifier_lists`, `economy.hurdle_apr`, `economy.topup_elasticity` ....

Unmeasured inputs it reads (180 swept): `economy.anchor_revert_month`, `economy.bounty_release_month`, `economy.buyback_multiple`, `economy.contributor_elasticity`, `economy.demand_mode`, `economy.float_sell_elasticity`, `economy.growth_0_12`, `economy.growth_12_24`, `economy.hurdle_apr`, `economy.liquidity_share`, `economy.lister_serves`, `economy.max_trade_share`, `economy.price0_usd`, `economy.sell_after_unstake`, `economy.skill_share`, `economy.start_usd_month`, `economy.step_x`, `economy.topup_elasticity`, `economy.unstake_month`, `economy.verifier_lists`, `psych.mode`.

Settle it first: measure `economy.price0_usd`.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V10. Bounty stakes: what each side holds after a release

**Question.** After a bounty stake of x UNB is released (R8.9), what share of the route's pool do the poster and the builder hold as the route's own withheld stake grows from its paid use?

**Assumptions.**
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))

**Metric.** self-dealer's UNB back per UNB staked (D1). **Pass threshold:** < 1.

**Result.** A released 1,000,000 UNB stake leaves 500,000 staked for the poster and 400,000 for the builder, burns 50,000 and pays the platform 50,000. The builder's withheld stake then grows with the route's use: on a route paid $10 a day the poster still holds about half the pool after a month, on one paid $1,000 a day the builder holds over 90% within a month. The poster's stake counts only after its own named call, which is the check R6.27 asks for. Bounty UNB is locked out of the float until released and then stays staked.

| route paid a day | poster's pool share, month 1 | month 6 | month 12 |
|---|---|---|---|
| $10.00 | 52% | 39% | 30% |
| $100.00 | 32% | 10% | 6% |
| $1,000 | 7% | 1% | 1% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: calc/economy.py, calc/ECONOMY.md; protocol/spec ch. 4, 6, 8, 9; protocol/params.toml

### V11. Bidding for stake: earlier stakers earn more, at what cost to later verification?

**Question.** If a route's pool paid earlier stake more per UNB (a ladder of rising prices fixed at entry, or a multiplier by the route's age), how much more would early stakers earn, and how many later frequent and recent users would still stake, with and without the §91 lapse fix?

**Assumptions.**
- `bid.multiplier` = 2.0 (proposal: weight per UNB in a route's first tranche (ladder) or at a route's listing (vintage), in multiples of 1x; comparables (calc/COMPARABLES.md §10): Curve veCRV boosts up to 2.5x; The Graph's steep curation curve drew bots within 10 s of a subgraph's publication and was flattened by GIP-0039 (Dec 2022), so 1.5-2x is the modest end)
- `bid.tranche_unb` = 250000 (proposal: UNB per ladder tranche; at $0.001 about $250, about a month of a $10-a-day route's withheld stake)
- `bid.decline` = 0.25 (proposal: weight lost per tranche until 1x (3x falls to 1x after 8 tranches, 2M UNB at the default tranche))
- `bid.vintage_days` = 180 (proposal: days over which the vintage multiplier falls from bid.multiplier to 1x after a route is listed)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- one route, 720 days, constant UNB price, 3 seeds; a user stakes bid.budget_usd if its own entry terms beat the hurdle; idle stake counts under §91 unless the lapse applies

**Metric.** verifiers on a $10-a-day route under vintage over pro rata, with no lapse, less 95%. **Pass threshold:** >= 0.

**Result.** Early stakers earn more under either rule: at 2x the first tenth of verifiers on a $10-a-day route earn 13.0% under vintage against 10.6% pro rata. Late stakers still earn about the hurdle, because they stake only while their own terms beat it. So the early multiplier is paid for by fewer later verifiers: -10% under vintage with idle stake counting, as early weight, much of it idle, takes the room later users would have filled. With the lapse, early multipliers cost no verifiers and idle weight is zero, so the extra goes to early stakers who keep using the route. A ladder priced in fixed UNB tranches does little on busy routes (early yield 1% over pro rata at $100 a day), because their stake passes the tranches within days; a multiplier by route age works the same on every route.

Route paid $10 a day, §91 as adopted (idle stake counts):

| rule | verifiers who staked (vs pro rata) | early 10% yield | late 10% yield | idle share of weight | Gini |
|---|---|---|---|---|---|
| pro rata (R6.26 now) | 345 (0%) | 10.6% | 3.9% | 39% | 0.48 |
| ladder (rising price, fixed at entry) | 337 (-2%) | 11.9% | 3.9% | 39% | 0.50 |
| vintage (multiplier by route age) | 310 (-10%) | 13.0% | 4.0% | 43% | 0.50 |

Route paid $10 a day, with the lapse (idle stake stops counting):

| rule | verifiers who staked (vs pro rata) | early 10% yield | late 10% yield | idle share of weight | Gini |
|---|---|---|---|---|---|
| pro rata (R6.26 now) | 354 (0%) | 9.3% | 6.3% | 0% | 0.52 |
| ladder (rising price, fixed at entry) | 354 (0%) | 10.3% | 6.2% | 0% | 0.54 |
| vintage (multiplier by route age) | 354 (0%) | 11.1% | 5.9% | 0% | 0.56 |

Route paid $100 a day, §91 as adopted:

| rule | verifiers who staked (vs pro rata) | early 10% yield | late 10% yield | idle share of weight | Gini |
|---|---|---|---|---|---|
| pro rata (R6.26 now) | 3431 (0%) | 10.2% | 4.0% | 37% | 0.48 |
| ladder (rising price, fixed at entry) | 3422 (-0%) | 10.4% | 4.0% | 37% | 0.48 |
| vintage (multiplier by route age) | 3058 (-11%) | 12.7% | 3.9% | 42% | 0.50 |

**Verdict at defaults: depends on pairing with the §91 lapse: without it, early multipliers cost later verifiers.**
Source: calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27

### V12. Sniping a new route: does an early multiplier pay a wallet that stakes and never uses it?

**Question.** A wallet stakes $2,000 of UNB on a route the day it is listed, makes its one check, and never uses the route again. What share of the route's pool does it take under each rule, with and without the lapse?

**Assumptions.**
- `bid.multiplier` = 2.0 (proposal: weight per UNB in a route's first tranche (ladder) or at a route's listing (vintage), in multiples of 1x; comparables (calc/COMPARABLES.md §10): Curve veCRV boosts up to 2.5x; The Graph's steep curation curve drew bots within 10 s of a subgraph's publication and was flattened by GIP-0039 (Dec 2022), so 1.5-2x is the modest end)
- `bid.tranche_unb` = 250000 (proposal: UNB per ladder tranche; at $0.001 about $250, about a month of a $10-a-day route's withheld stake)
- `bid.decline` = 0.25 (proposal: weight lost per tranche until 1x (3x falls to 1x after 8 tranches, 2M UNB at the default tranche))
- `bid.vintage_days` = 180 (proposal: days over which the vintage multiplier falls from bid.multiplier to 1x after a route is listed)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))

**Metric.** sniper's pool share under vintage with the lapse. **Pass threshold:** = 0.

**Result.** Under §91 as adopted, a wallet that stakes $2,000 at listing and never uses a $10-a-day route takes 27.0% of its pool pro rata, 35.9% with a vintage multiplier and 57.0% on a Graph-style curve: an early multiplier pays sniping, as bots on The Graph's new subgraphs showed (calc/COMPARABLES.md §10). With the lapse, idle stake counts nothing, so a sniper that walks away takes 0% under every rule. A sniper that pays one check per lapse window, a few cents a month, keeps counting: it takes 31.7% pro rata and 40.9% with the vintage multiplier. Against that, the multiplier needs a window at listing where every staker gets the same weight (a batch or random close, as Polkadot's candle auctions do) and a modest size, which is how The Graph's front-running ended (GIP-0039).

| rule | sniper's pool share (§91 now) | sniper's yield | with the lapse | with the lapse, sniper checks once a window |
|---|---|---|---|---|
| pro rata (R6.26 now) | 27.0% | 8% | 0.0% | 31.7% |
| ladder (rising price, fixed at entry) | 31.8% | 10% | 0.0% | 37.2% |
| vintage (multiplier by route age) | 35.9% | 11% | 0.0% | 40.9% |
| Graph-style curve, exits along it | 57.0% | 17% | 0.0% | 58.5% |

**Verdict at defaults: breaks without the §91 lapse; with it, an early multiplier still needs a listing window.**
Source: calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27

### V13. A Graph-style curve: are early exits paid from later deposits?

**Question.** If stake were bought along a curve and paid back along it on exit, as The Graph's curation was, what happens to the stakers who remain when the earliest 30% leave at once?

**Assumptions.**
- `bid.multiplier` = 2.0 (proposal: weight per UNB in a route's first tranche (ladder) or at a route's listing (vintage), in multiples of 1x; comparables (calc/COMPARABLES.md §10): Curve veCRV boosts up to 2.5x; The Graph's steep curation curve drew bots within 10 s of a subgraph's publication and was flattened by GIP-0039 (Dec 2022), so 1.5-2x is the modest end)
- `bid.tranche_unb` = 250000 (proposal: UNB per ladder tranche; at $0.001 about $250, about a month of a $10-a-day route's withheld stake)
- `bid.decline` = 0.25 (proposal: weight lost per tranche until 1x (3x falls to 1x after 8 tranches, 2M UNB at the default tranche))
- `bid.vintage_days` = 180 (proposal: days over which the vintage multiplier falls from bid.multiplier to 1x after a route is listed)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `bid.curve_a` = 1e-06 (slope of the comparison curve (curve_transfer): price per share = a x shares outstanding, in UNB)
- `bid.curve_tax` = 0.01 (The Graph's curation tax, 1% of GRT signalled (thegraph.com docs, curation; 2024), used by the curve_transfer comparison)

**Metric.** remaining stakers who can redeem less than they put in, after the run. **Pass threshold:** = 0.

**Result.** They lose. On a $100-a-day route, when the earliest 30% of verifiers leave on day 400 they take 42.8M UNB more than they staked, and 1067 of the stakers who stay can then redeem less than they put in. Under pro rata, and under the ladder or vintage rules, unstaking returns each wallet its own UNB, so nobody is underwater (0). A curve that pays exits from later deposits turns verifying into a race to leave first, which is why the proposal fixes weight at entry and returns stake at par (formal/UnbBid.lean, curve_exit_takes_from_late).

| number | value |
|---|---|
| underwater after the run | 1067 |

**Verdict at defaults: breaks and is rejected as a design; the ladder and vintage rules return stake at par.**
Source: calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27

### V16. Earlier stake earns because entry is cheaper: a rising entry fee instead of a multiplier

**Question.** If weight stayed one per UNB but entering a route cost a non-refundable fee per UNB that starts at zero and rises as stake fills in (Bittensor's registration burn, The Graph's curation tax), burned or paid to the stakers already there, how do early returns, verifiers, stake and snipers compare with the ladder?

**Assumptions.**
- `bid.multiplier` = 2.0 (proposal: weight per UNB in a route's first tranche (ladder) or at a route's listing (vintage), in multiples of 1x; comparables (calc/COMPARABLES.md §10): Curve veCRV boosts up to 2.5x; The Graph's steep curation curve drew bots within 10 s of a subgraph's publication and was flattened by GIP-0039 (Dec 2022), so 1.5-2x is the modest end)
- `bid.tranche_unb` = 250000 (proposal: UNB per ladder tranche; at $0.001 about $250, about a month of a $10-a-day route's withheld stake)
- `bid.decline` = 0.25 (proposal: weight lost per tranche until 1x (3x falls to 1x after 8 tranches, 2M UNB at the default tranche))
- `bid.vintage_days` = 180 (proposal: days over which the vintage multiplier falls from bid.multiplier to 1x after a route is listed)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `bid.fee_max` = 1.0 (proposal (entry is cheaper early): the highest entry fee, per UNB staked; 1.0 means a late staker pays one UNB of fee per UNB of stake, the cost a 2x ladder puts on it)
- `bid.fee_step` = 0.125 (proposal: rise in the entry fee per tranche of bid.tranche_unb (0 to 1.0 over 8 tranches at the defaults))

**Metric.** verifiers under the burned fee over pro rata on a $10-a-day route, less 95%. **Pass threshold:** >= 0.

**Result.** A rising entry fee rewards early stake the way a ladder does, through cost instead of weight: early verifiers earn 12.6% on what they paid in, against 10.6% pro rata. Where the fee goes decides the rest. Burned, it costs 12% of verifiers and halves the stake on the route (7.5M UNB against 14.8M), since late stakers' fees leave the bond; with withheld claims and bounty releases exempt, as the contract would have to, the builder's share of the pool rises to 15%. Every holder gains from the burn, but backing falls. Paid to the stakers already there, early returns reach 86%, almost all of it later stakers' fees rather than route use: returns that last only while new stakers keep arriving, the failure of V13. A sniper pays almost no fee at listing, so the fee pays sniping like any early edge, and the lapse alone doesn't stop one that checks once a window.

Route paid $10 a day, §91 as adopted:

| rule | verifiers (vs pro rata) | early 10% yield on cost | late 10% yield | builder's pool share | stake on the route | UNB burned or paid as fees |
|---|---|---|---|---|---|---|
| pro rata (R6.26 now) | 345 (0%) | 10.6% | 3.9% | 9% | 14.8M | 0.0M |
| ladder (rising price, fixed at entry) | 337 (-2%) | 11.9% | 3.9% | 9% | 14.5M | 0.0M |
| entry fee, burned (contract stake exempt) | 302 (-12%) | 12.6% | 3.9% | 15% | 7.5M | 7.1M |
| entry fee, paid to stakers already there | 302 (-12%) | 85.6% | 10.4% | 14% | 7.5M | 7.1M |

With the lapse:

| rule | verifiers (vs pro rata) | early 10% yield on cost | late 10% yield | builder's pool share | stake on the route | UNB burned or paid as fees |
|---|---|---|---|---|---|---|
| pro rata (R6.26 now) | 354 (0%) | 9.3% | 6.3% | 12% | 9.5M | 0.0M |
| ladder (rising price, fixed at entry) | 354 (0%) | 10.3% | 6.2% | 12% | 9.5M | 0.0M |
| entry fee, burned (contract stake exempt) | 354 (0%) | 10.4% | 5.3% | 19% | 5.6M | 8.4M |
| entry fee, paid to stakers already there | 354 (0%) | 75.7% | 46.7% | 19% | 5.6M | 8.4M |

| rule | sniper's pool share | with the lapse, checking once a window |
|---|---|---|
| pro rata (R6.26 now) | 27.0% | 31.7% |
| ladder (rising price, fixed at entry) | 31.8% | 37.2% |
| entry fee, burned (contract stake exempt) | 33.1% | 37.5% |
| entry fee, paid to stakers already there | 36.8% | 36.7% |

**Verdict at defaults: depends on where the fee goes: burned works but halves backing; paid to incumbents breaks.**
Source: calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27

### V17. Staking is bidding: a share price for each route, bought up

**Question.** If staking bought shares of a route's pool at a price that rises as shares are minted (collateral c per share locked as the slashable floor, the premium above it to the builder or burned), and holders exit by selling to bidders at the market price or redeeming the collateral, how do early returns, verifiers, the builder's reward, runs and snipers compare with pro rata?

**Assumptions.**
- `bid.multiplier` = 2.0 (proposal: weight per UNB in a route's first tranche (ladder) or at a route's listing (vintage), in multiples of 1x; comparables (calc/COMPARABLES.md §10): Curve veCRV boosts up to 2.5x; The Graph's steep curation curve drew bots within 10 s of a subgraph's publication and was flattened by GIP-0039 (Dec 2022), so 1.5-2x is the modest end)
- `bid.tranche_unb` = 250000 (proposal: UNB per ladder tranche; at $0.001 about $250, about a month of a $10-a-day route's withheld stake)
- `bid.decline` = 0.25 (proposal: weight lost per tranche until 1x (3x falls to 1x after 8 tranches, 2M UNB at the default tranche))
- `bid.vintage_days` = 180 (proposal: days over which the vintage multiplier falls from bid.multiplier to 1x after a route is listed)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `bid.share_collateral` = 1.0 (proposal (staking is bidding): UNB locked per route share, the slashable backing and the price floor; any holder may redeem a share for it)
- `bid.share_half` = 2000000 (proposal: shares outstanding at which a new share mints at twice the collateral (m(N) = c (1 + N / K)))
- bidders buy while the pool yield on the ask beats the hurdle; sellers wait a week for a bidder, then exit by the rule; returns include the share's value at the last price

**Metric.** verifiers on a $10-a-day route under route shares over pro rata, less 95%. **Pass threshold:** >= 0.

**Result.** It works as a market and pays early stakers most of all: on a $10-a-day route the earliest tenth return 74% a year, mostly the share price rising to 3.3x the collateral, against 11% pro rata. Bidders price a route's pool at about pool fees / hurdle, so on a $100-a-day route the premiums sum to 96M UNB ($95,671 at the start price), against $6,023 a year of pool fees: with the premium paid to the builder, the market pays a builder upfront for a route that earns. The costs: the rising price prices out later frequent and recent users (-22% verifiers at $10 a day, -32% at $100), late buyers carry the premium as market risk (-8% a year at $100 a day with par redemption), and a sniper buying cheap shares at listing takes more than under pro rata or the ladder. With the collateral as a floor no run leaves anyone short of their collateral, under either exit; selling back along the curve hands late buyers' premiums to earlier sellers, redeeming at par leaves them with the builder. Shares that trade between wallets are per-route revenue tokens, which is a product and token decision.

| route | rule | verifiers | early 10% return a year | late 10% return | share price (collateral 1) | premium | short of collateral after a run | sniper's pool share |
|---|---|---|---|---|---|---|---|---|
| $10 a day | pro rata (R6.26 now) | 345 | 11% | 4% | 1.00 | none | 0 | 26% |
| $10 a day | route shares, redeem collateral at par | 268 (-22%) | 74% | 10% | 3.30 | 7.6M UNB | 0 | 40% |
| $10 a day | route shares, sell back along the curve | 268 (-22%) | 89% | 10% | 3.30 | paid to earlier sellers | 0 | 40% |
| $100 a day | pro rata (R6.26 now) | 3431 | 10% | 4% | 1.00 | none | 0 | 5% |
| $100 a day | route shares, redeem collateral at par | 2342 (-32%) | 132% | -8% | 9.21 | 95.7M UNB | 0 | 13% |
| $100 a day | route shares, sell back along the curve | 2342 (-32%) | 159% | 10% | 9.21 | paid to earlier sellers | 0 | 13% |

**Verdict at defaults: depends on the trade-off: a working market that pays builders upfront, at the cost of later verifiers and sniping.**
Source: calc/stakebid.py; formal/UnbBid.lean (proposed); calc/COMPARABLES.md §10; protocol/spec R6.26, R6.27

### V14. Psychology and FOMO: which conclusions survive real behaviour?

**Question.** With FOMO buying, panic selling, speculative staking, the disposition effect, loss aversion on withheld UNB, defaults, fear after a slash, attention and market noise all on, how do price, stake and paid use differ from the rational model, and which behaviour moves them most?

**Assumptions.**
- `psych.fomo_buy` = 0.06 (researched 4 Nov 2026 (calc/PSYCH.md §1): retail active buying +0.003 log shares a day per 1 SD of past-week return (Kogan et al. JFE 2024), about 2.6% of holdings a day per 1.0 log return, times holders' value at 2-5x pool USDC; new users +0.91-1.1% per 1% BTC rise (BIS WP 1049, bis.org))
- `psych.fomo_hold_days` = 30 (assumption: days FOMO buyers hold before selling; 73-81% of retail app users lost money, median -48% (BIS WP 1049), consistent with short holds bought high)
- `psych.panic_sell` = 0.02 (researched 4 Nov 2026 (calc/PSYCH.md §2): retail barely sells after falls (past-week coefficient 0.001 on down days, and buys the same-day dip, Kogan et al. JFE 2024); in Terra and FTX whales sold while small holders bought (BIS Bulletin 69, 2022))
- `psych.capitulation` = 0.01 (assumption: share of long-term float sold a month per 1.0 of log fall; large holders lead runs (Liu, Makarov and Schoar, NBER w31160: two addresses pulled 375M UST on 7 May 2022))
- `psych.spec_weight` = 0.3 (assumption (calc/PSYCH.md §3): weight stakers give the recent price trend (tanh of the window's log return, a share a year) on top of the USDC yield; no study quantifies it; ETH entry queues swelled after the July 2025 rally (The Block) but peaked below the price peak (Everstake))
- `psych.disposition_ratio` = 1.2 (researched 4 Nov 2026 (calc/PSYCH.md §4): bitcoin gains realized over losses realized 1.09 (2013-21), 1.21 in 2017, 1.02 in 2018 (Schatzmann and Haslhofer, Digital Finance 2023, arxiv.org/abs/2010.12415); stocks 1.51 (Odean, JF 1998))
- `psych.loss_aversion` = 2.0 (researched 4 Nov 2026 (calc/PSYCH.md §5): lambda 1.955 (95% CI 1.82-2.10), meta-analysis of 607 estimates (Brown, Imai, Vieider and Camerer, JEL 2024); 2.25 (Tversky and Kahneman 1992, doi.org/10.1007/BF00122574))
- `psych.withheld_discount` = 0.35 (researched 4 Nov 2026 (calc/PSYCH.md §5): restricted-stock discounts average about 34% (Silber, FAJ 1991); locked tokens 60-70% off in secondary markets (The Block 2025, theblock.co/post/396371); withheld UNB is staked, unstakable after 30 epochs, so the lower end)
- `psych.optin_share` = 0.35 (inference (calc/PSYCH.md §6): share of paying nodes that turn auto-staking on when it is off by default; 401(k) opt-in participation 37% at 3-15 months (Madrian and Shea, QJE 2001, nber.org/papers/w7682); no exchange opt-in rate found)
- `psych.default_share` = 0.85 (researched 4 Nov 2026 (calc/PSYCH.md §6): 86% participation under 401(k) auto-enrolment (Madrian and Shea, QJE 2001, nber.org/papers/w7682))
- `psych.slash_rate_month` = 0.05 (assumption: chance a month of a visible forfeit that takes backers' stake (R6.31); none has happened)
- `psych.fear_hurdle_jump` = 0.5 (inference (calc/PSYCH.md §7): rise in the hurdle after a visible slash, as a multiple of the hurdle; outflows run about 5x the loss for low-severity DeFi exploits (Zouari, Alon and Shtudiner, Finance Research Letters 2026, 197 incidents))
- `psych.fear_half_life_days` = 180 (researched 4 Nov 2026 (calc/PSYCH.md §7): exploited protocols are 27.6 points of TVL below controls at day 7, 42.7 at day 90, and only 21.3% recover to 80% by day 180 (Zouari, Alon and Shtudiner, Finance Research Letters 2026, sciencedirect.com/science/article/pii/S1544612326014054))
- `psych.attention_elasticity` = 0.5 (inference (calc/PSYCH.md §8): node joins and map growth per 1.0 of 30-day log return; retail new users 0.9-1.1 per 1.0, building over 7 months (BIS WP 1049); developers +5% in 2022 despite a 70% fall (Electric Capital), so contributors sit between)
- `psych.daily_vol` = 0.07 (researched 4 Nov 2026 (calc/PSYCH.md §9): daily log-return SD of 18 tokens of $5-50M market cap, median 7.1% (IQR 5.7-11.5%), BTC 2.3%, Nov 2025-Nov 2026 (api.coingecko.com market_chart; survivorship bias))
- `economy.max_trade_share` = 0.02 (assumption: share of the pool's reserve a discretionary trader (top-ups, FOMO buyers, auto-stakers, sellers) puts through in a day, about 4% price impact in a constant-product pool; slippage tolerances of 0.5-3% are the DEX default range; withholding and the burn are contract swaps and are not limited by it)
- 10 seeds of market noise; median with the 10th to 90th percentile in brackets

**Metric.** median paid use at month 36 with behaviour on, over the rational model's, less 80%. **Pass threshold:** >= 0.

**Result.** Behaviour changes the token far more than it changes use. With every module on, the median worst drawdown is 98% and the price spreads widely across seeds, but paid use at month 36 is $2,702 against $2,864 in the rational model: use is paid in USDC, so behaviour reaches it only through contributors' felt pay and attention. The behaviour that moves the month-24 price most when cut is noise (107%). Speculative staking is the strongest loop: stakers add the price trend to the yield, so a rising price draws stake that raises it, and a falling one sends stake out. It is held in check only by how much buyers will push through a thin pool in a day (economy.max_trade_share). FOMO works on the way up: with a 5x step in paid use from month 18 the median peak is 3.93x the start with behaviour against 4.29x without, though it ends lower. The one behaviour that costs paid use is loss aversion on withheld UNB: contributors feel a withheld half below its cost twice over and knock a third off locked UNB, and cutting that module raises paid use at month 36 by 15%. Retail chases the past week and barely sells after falls (calc/PSYCH.md §1-2), so the busts come from unlocks, cooled stake and large holders, not from panic.

|  | rational | with behaviour |
|---|---|---|
| price m6 | 0.27x (0.27x to 0.27x) | 0.14x (0.09x to 0.22x) |
| price m12 | 0.35x (0.35x to 0.35x) | 0.14x (0.08x to 0.19x) |
| price m36 | 1.41x (1.41x to 1.41x) | 0.62x (0.41x to 1.05x) |
| worst drawdown | 77% (77% to 77%) | 98% (95% to 98%) |
| staked m36, share of supply | 10% (10% to 10%) | 10% (8% to 12%) |
| paid use, month 36 | $2,864 ($2,864 to $2,864) | $2,702 ($2,533 to $2,952) |
| contributors' real pay factor m36 | 1.18x (1.18x to 1.18x) | 1.10x (1.05x to 1.24x) |

| cut | behaviour | price m24 | stake m36 | paid use m36 |
|---|---|---|---|---|
| fomo | R7 FOMO: outside buyers chase the past week's rise and sell within a month | 18% | 1% | -2.4% |
| panic | B8 panic: recent buyers sell into the past week's fall, a few long holders capitulate | 12% | -14% | -1.2% |
| speculation | R8 speculative staking: stakers add the extrapolated price change to the yield | 34% | 58% | -2.3% |
| disposition | B9 disposition effect: stake in profit leaves faster than stake at a loss | -1% | 1% | -1.7% |
| loss_aversion | B10 loss aversion and a discount on withheld UNB: contributors feel a falling price twice | 15% | -2% | 14.7% |
| defaults | R9 defaults: nodes that keep auto-staking on stake on the routes they use | -1% | 3% | 0.3% |
| fear | B11 fear after a slash: the hurdle jumps and backers leave | 39% | -11% | -0.8% |
| attention | R10 attention: a rising price brings node joins and map growth | -5% | 0% | -5.9% |
| noise | market noise: the token moves with the market | 107% | -33% | -7.9% |

With a 5x step in paid use from month 18 (the upside case):

|  | rational | with behaviour |
|---|---|---|
| price m24 | 1.39x (1.39x to 1.39x) | 0.59x (0.40x to 0.89x) |
| price m36 | 4.29x (4.29x to 4.29x) | 3.72x (1.97x to 5.33x) |
| highest month-end price | 4.29x (4.29x to 4.29x) | 3.93x (3.33x to 5.33x) |
| worst drawdown | 77% (77% to 77%) | 98% (95% to 98%) |

**Verdict at defaults: depends on behaviour inputs: the token's path does, paid use mostly does not.**
Source: calc/economy.py (PSYCH_LINKS), calc/PSYCH.md, calc/params.toml [psych]

### V15. Defaults: does turning auto-staking on by default change who verifies?

**Question.** agent.auto_stake is 0 by default (R6.35), so a node stakes only if its owner opts in. If nodes kept it on by default, as people keep defaults, how many more paying nodes would verify the routes they use, how much UNB would they stake, and what does it do to price and drawdowns?

**Assumptions.**
- `psych.fomo_buy` = 0.06 (researched 4 Nov 2026 (calc/PSYCH.md §1): retail active buying +0.003 log shares a day per 1 SD of past-week return (Kogan et al. JFE 2024), about 2.6% of holdings a day per 1.0 log return, times holders' value at 2-5x pool USDC; new users +0.91-1.1% per 1% BTC rise (BIS WP 1049, bis.org))
- `psych.fomo_hold_days` = 30 (assumption: days FOMO buyers hold before selling; 73-81% of retail app users lost money, median -48% (BIS WP 1049), consistent with short holds bought high)
- `psych.panic_sell` = 0.02 (researched 4 Nov 2026 (calc/PSYCH.md §2): retail barely sells after falls (past-week coefficient 0.001 on down days, and buys the same-day dip, Kogan et al. JFE 2024); in Terra and FTX whales sold while small holders bought (BIS Bulletin 69, 2022))
- `psych.capitulation` = 0.01 (assumption: share of long-term float sold a month per 1.0 of log fall; large holders lead runs (Liu, Makarov and Schoar, NBER w31160: two addresses pulled 375M UST on 7 May 2022))
- `psych.spec_weight` = 0.3 (assumption (calc/PSYCH.md §3): weight stakers give the recent price trend (tanh of the window's log return, a share a year) on top of the USDC yield; no study quantifies it; ETH entry queues swelled after the July 2025 rally (The Block) but peaked below the price peak (Everstake))
- `psych.disposition_ratio` = 1.2 (researched 4 Nov 2026 (calc/PSYCH.md §4): bitcoin gains realized over losses realized 1.09 (2013-21), 1.21 in 2017, 1.02 in 2018 (Schatzmann and Haslhofer, Digital Finance 2023, arxiv.org/abs/2010.12415); stocks 1.51 (Odean, JF 1998))
- `psych.loss_aversion` = 2.0 (researched 4 Nov 2026 (calc/PSYCH.md §5): lambda 1.955 (95% CI 1.82-2.10), meta-analysis of 607 estimates (Brown, Imai, Vieider and Camerer, JEL 2024); 2.25 (Tversky and Kahneman 1992, doi.org/10.1007/BF00122574))
- `psych.withheld_discount` = 0.35 (researched 4 Nov 2026 (calc/PSYCH.md §5): restricted-stock discounts average about 34% (Silber, FAJ 1991); locked tokens 60-70% off in secondary markets (The Block 2025, theblock.co/post/396371); withheld UNB is staked, unstakable after 30 epochs, so the lower end)
- `psych.optin_share` = 0.35 (inference (calc/PSYCH.md §6): share of paying nodes that turn auto-staking on when it is off by default; 401(k) opt-in participation 37% at 3-15 months (Madrian and Shea, QJE 2001, nber.org/papers/w7682); no exchange opt-in rate found)
- `psych.default_share` = 0.85 (researched 4 Nov 2026 (calc/PSYCH.md §6): 86% participation under 401(k) auto-enrolment (Madrian and Shea, QJE 2001, nber.org/papers/w7682))
- `psych.slash_rate_month` = 0.05 (assumption: chance a month of a visible forfeit that takes backers' stake (R6.31); none has happened)
- `psych.fear_hurdle_jump` = 0.5 (inference (calc/PSYCH.md §7): rise in the hurdle after a visible slash, as a multiple of the hurdle; outflows run about 5x the loss for low-severity DeFi exploits (Zouari, Alon and Shtudiner, Finance Research Letters 2026, 197 incidents))
- `psych.fear_half_life_days` = 180 (researched 4 Nov 2026 (calc/PSYCH.md §7): exploited protocols are 27.6 points of TVL below controls at day 7, 42.7 at day 90, and only 21.3% recover to 80% by day 180 (Zouari, Alon and Shtudiner, Finance Research Letters 2026, sciencedirect.com/science/article/pii/S1544612326014054))
- `psych.attention_elasticity` = 0.5 (inference (calc/PSYCH.md §8): node joins and map growth per 1.0 of 30-day log return; retail new users 0.9-1.1 per 1.0, building over 7 months (BIS WP 1049); developers +5% in 2022 despite a 70% fall (Electric Capital), so contributors sit between)
- `psych.daily_vol` = 0.07 (researched 4 Nov 2026 (calc/PSYCH.md §9): daily log-return SD of 18 tokens of $5-50M market cap, median 7.1% (IQR 5.7-11.5%), BTC 2.3%, Nov 2025-Nov 2026 (api.coingecko.com market_chart; survivorship bias))
- `economy.max_trade_share` = 0.02 (assumption: share of the pool's reserve a discretionary trader (top-ups, FOMO buyers, auto-stakers, sellers) puts through in a day, about 4% price impact in a constant-product pool; slippage tolerances of 0.5-3% are the DEX default range; withholding and the burn are contract swaps and are not limited by it)
- `psych.node_budget_usd` = 20 (assumption: dollars of UNB an auto-staking node holds staked (agent.auto_stake))
- `psych.spend_per_payer_month` = 20 (assumption: paid USDC a month per paying node, to count payers from paid volume)

**Metric.** auto-staking nodes at month 36 with the default on over off. **Pass threshold:** reported.

**Result.** A default changes who verifies far more than how much is staked. With auto-staking on by default, 85% of paying nodes keep it on against 35% who opt in when it is off, so 2.4x as many nodes check and back the routes they use: the frequent and recent users §91 relies on. At $20 a node they add $2,238 of buying over 36 months, small next to the stake the yield draws, so total active verifier stake moves 0.99x and the price barely moves. Defaults spread stake across many more real users; they don't hold up the price. The cost is the one §74.1 named: owners hold stake they did not choose, which a fraud on a route they use can take (R6.31).

| auto-staking | auto-staking nodes m36 | UNB bought by them, 36 months | active verifier stake m36 | staked share | price m24 | worst drawdown |
|---|---|---|---|---|---|---|
| off (now): owners opt in | 47 | $920 | 56.9M | 10% | 0.21x | 98% |
| on by default: owners opt out | 115 | $2,238 | 56.4M | 10% | 0.21x | 97% |

**Verdict at defaults: depends on the opt-in rate (unmeasured): 2.4x the verifying nodes, 0.99x the stake.**
Source: calc/economy.py (PSYCH_LINKS), calc/PSYCH.md, calc/params.toml [psych]

### V18. Optimising for the S-curve: paying the early primary indexer without costing growth

**Question.** Adoption follows an S-curve. Which rule pays the indexer that builds a route on the flat start the most over the whole curve, whatever the curve's timing and steepness, while keeping verifiers in the steep middle, paying snipers nothing extra and paying nobody from later deposits?

**Assumptions.**
- `scurve.v_max_usd_day` = 100 (assumption: a route's paid use at the top of its S-curve, dollars a day)
- `scurve.inflection_month` = 18 (assumption: month of the S-curve's steepest growth; comparables stepped up 12-30 months in (calc/COMPARABLES.md §9: Akash's GPU step at month 29, The Graph's at about 15-18))
- `scurve.steepness` = 0.4 (assumption: logistic growth rate a month at the inflection; 0.4 is about +10% a month while use is far below the ceiling, as the comparables' first year (calc/COMPARABLES.md §9))
- `scurve.indexer_usd` = 500 (assumption: dollars of UNB a primary indexer (an Eden-sized partner) stakes on its route at listing, besides its withheld stake)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- 18 cases: inflection at month 6, 18 or 30, steepness 0.2, 0.4 or 0.8, routes topping out at $10 or $100 a day; the §91 lapse applies; a $2,000 sniper checks once a window
- the full search (calc/scurve.robust: 3 rules x 3 who x multipliers x scales) chose the last row

**Metric.** worst-case verifiers after the inflection under the recommended rule, over pro rata, less 95%. **Pass threshold:** >= 0.

**Result.** Tie the reward to where each route is on its own S-curve, and give it only to stake the builder earns. A multiplier of 12x on earned stake (withheld claims and bounty releases), fading by e for each $1,000 of the route's cumulative paid use, pays the primary indexer 1.77x pro rata's pool earnings at the median and 1.22x in the worst of 18 S-curve shapes, keeps at least 97% of verifiers and gives a sniper nothing extra. Opening the multiplier to all stakers pays snipers (+14 points); giving it to every builder scores higher here, but if any wallet may list the same route (PR #86 item 1) a sniper lists it too, so only earned stake is safe; a calendar clock misses the flat start when adoption is slow (1.01x for the same multiplier over 180 days); higher multipliers or a slower fade cost verifiers on steep curves. The pool is the smaller part of what an early indexer makes: its entry share on paid use is most of it, so the rule lifts its total income 1.11x; the rest of the S-curve payoff is being the reliable route clients keep picking (R5.17) and withheld UNB bought while the token is cheap. On chain it costs one cumulative-paid counter per route, and weight fixed at entry keeps the pool's single running sum.

| rule | indexer's pool earnings vs pro rata, median (worst) | indexer's total income, median | verifiers after the inflection, worst | sniper vs pro rata, worst | feasible |
|---|---|---|---|---|---|
| pro rata (R6.26 now) | 1.00x (1.00x) | 1.00x | 100% | +0.0 pts | yes |
| vintage 2x over 180 days, all stakers | 1.21x (1.05x) | 1.03x | 100% | +13.8 pts | no |
| vintage 6x over 180 days, builders | 1.92x (1.30x) | 1.13x | 96% | -0.5 pts | yes |
| ladder 6x, 250k tranches, builders | 1.91x (1.26x) | 1.13x | 96% | -0.4 pts | yes |
| vintage 6x over 180 days, earned stake | 1.01x (1.00x) | 1.00x | 100% | -0.0 pts | yes |
| usage 8x, fading per $1k paid, earned stake | 1.53x (1.15x) | 1.08x | 100% | -0.2 pts | yes |
| usage 12x, fading per $1k paid, earned stake | 1.77x (1.22x) | 1.11x | 97% | -0.3 pts | yes |
| spec §93 as adopted (protocol/params.toml) | 1.77x (1.22x) | 1.11x | 97% | -0.3 pts | yes |

**Verdict at defaults: holds for the usage rule on earned stake: early indexers paid, growth kept, snipers not paid.**
Source: calc/scurve.py (run, robust); deck memory 22 Oct 2026 (Ming Wu: early primary indexer KPI); calc/ECONOMY.md §6

### V20. Staking as a bidding auction for each route's pool

**Question.** If every UNB staked on a route, earned or bought, bid in a daily uniform-price auction for a fixed amount of the route's new pool weight, so weight is cheap while few bid and dear once many do, how would the early primary indexer, early and late verifiers, a patient sniper and a whale fare against pro rata and §93?

**Assumptions.**
- `scurve.v_max_usd_day` = 100 (assumption: a route's paid use at the top of its S-curve, dollars a day)
- `scurve.inflection_month` = 18 (assumption: month of the S-curve's steepest growth; comparables stepped up 12-30 months in (calc/COMPARABLES.md §9: Akash's GPU step at month 29, The Graph's at about 15-18))
- `scurve.steepness` = 0.4 (assumption: logistic growth rate a month at the inflection; 0.4 is about +10% a month while use is far below the ceiling, as the comparables' first year (calc/COMPARABLES.md §9))
- `scurve.indexer_usd` = 500 (assumption: dollars of UNB a primary indexer (an Eden-sized partner) stakes on its route at listing, besides its withheld stake)
- `bid.budget_usd` = 50 (assumption: dollars of UNB a frequent and recent user stakes on a route it uses when it decides to (agent.auto_stake is a budget, default 0))
- `bid.arrivals_per_usd` = 0.05 (assumption: users a day who consider staking on a route, per dollar a day the route is paid)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- the same 18 S-curve shapes x 2 route sizes as V18, the §91 lapse applies
- bids stay staked and come back at par with their weight on unstaking; no fee, no resale of weight
- voluntary bidders enter while the yield at the clearing price beats the hurdle; withheld stake, the indexer's $500 at listing, the sniper and the whale always bid
- patient sniper: $2,000 spread over the first 90 days, checking once a window; whale: $20,000 at the inflection, all on one day or spread over 90 days

**Metric.** the auction setting that pays the indexer most, its median pool earnings over pro rata's, less §93's. **Pass threshold:** >= 0.

**Result.** The flat start clears cheap, so stake that arrives early earns far more (1.6x to 21x pro rata for early verifiers). But it pays early capital, not the early builder: the indexer's withheld stake bids in the same batches as everyone's, small against verifiers' budgets early and at the high price late, so its pool earnings stay at 0.94x to 1.05x pro rata at the median (worst 0.51x), against 1.77x under §93. Late verifiers pay for it (down to 0.75x at the median and 0.49x at worst, against 0.74x at worst under §93), and a sniper who bids a little each day through the flat start takes up to +19 points more of the pool than under pro rata, where §93 gives it nothing extra. Its one real gain is against whales: a fixed issuance a day means nobody buys a pool at once ($20,000 on one day ends with 6% or less of the pool's earnings, against 76% pro rata), and spreading it over 90 days still gets 15% to 37%. Settings that make the auction harmless (a large daily issuance, a low reserve) make it pro rata.

| rule | indexer's pool earnings vs pro rata, median (worst) | early verifiers' earnings | late verifiers' earnings, median (worst) | patient sniper vs pro rata, worst | whale's pool share, one day / over 90 days (median) |
|---|---|---|---|---|---|
| pro rata (R6.26 now) | 1.00x (1.00x) | 1.00x | 1.00x (1.00x) | +0 pts | 76% / 74% |
| spec §93 as adopted | 1.77x (1.22x) | 0.70x | 0.95x (0.74x) | -0 pts | 69% / 67% |
| auction, $10 of weight a day, no reserve | 1.05x (0.74x) | 21.26x | 0.75x (0.49x) | +14 pts | 0% / 15% |
| auction, $10 a day, at most 12 weight per UNB | 1.04x (0.54x) | 17.39x | 0.83x (0.61x) | +17 pts | 0% / 15% |
| auction, $100 a day, at most 12 weight per UNB | 0.98x (0.51x) | 4.24x | 0.92x (0.67x) | +19 pts | 0% / 19% |
| auction, $100 a day, at most 2 weight per UNB | 0.94x (0.55x) | 1.64x | 1.06x (0.77x) | +10 pts | 1% / 37% |
| auction, $1,000 a day, at most 2 weight per UNB | 1.00x (0.99x) | 1.00x | 1.00x (1.00x) | +0 pts | 6% / 74% |

**Verdict at defaults: breaks for the S-curve goal: the auction rewards early capital and snipers, not the early indexer.**
Source: calc/scurve.py (run, robust); deck memory 22 Oct 2026 (Ming Wu: early primary indexer KPI); calc/ECONOMY.md §6; Lewis, 5 Nov 2026 ('make it a bidding auction market', 'dont use hybrid')

### V19. Accelerating adoption: which levers pull the S-curve forward, and what each costs in security

**Question.** On the two-sided growth model calibrated to prod telemetry, with contributors paid from fees only, which levers bring paid use to $10k and $100k a month soonest, and can each be pulled without opening an attack?

**Assumptions.**
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `accel.seed_sites` = 0 (top-demand sites seeded with routes at the start through bounty stakes (R8.1; the founder posts as an ordinary holder, R8.12); 0 = none)
- `accel.fleet_agents` = 0 (partner agents that don't churn (an Eden-sized primary indexer runs fleets of agents in VMs; 1,000 is the closed pilot's size, notes/pilot-plan.md); 0 = none)
- `accel.calls_mult` = 1.0 (calls per agent a month as a multiple of flywheel.calls_full (58, measured); above 1 if Unbrowse becomes the agent's default web tool)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- $0.01 a call (fees.fee_usd, a model input: the client suggests no price, spec §77); 48 months

**Metric.** months to $100k a month of paid use with loops + steps + 3x calls. **Pass threshold:** <= 36.

**Result.** Fix the loops first, then add steps. Today 92% of users leave each month, so nothing compounds: paid use is $75.80 a month at month 48. Retention and sharing change the growth rate (loops alone: $63,125 at month 48); seeding top sites with bounty stakes and partner fleets only lift the level ($844.92 alone), and referrals barely move while churn is high. Together, loops and steps with agents calling 3x as often reach $10k a month in month 12 and $100k in month 28: that is forcing the S-curve. None of these levers needs a new incentive that can be farmed: retention and default tools are product work, sharing is decided, bounty seeding and fleets run on rules already proved (self-dealing loses, paying yourself loses, the multiplier only on earned stake), and referrals stay safe if paid from the platform share. The accelerants to avoid are the ones the comparables show get farmed: faucets, airdrops, subsidised calls and FOMO.

| lever | paid m12 | paid m24 | paid m48 | month to $10k/mo | month to $100k/mo | growth a month, m12-48 |
|---|---|---|---|---|---|---|
| baseline (telemetry, 26 Oct 2026) | $58.10 | $65.70 | $75.80 | never | never | 0.7% |
| retention: churn 92% -> 30% a month | $176.67 | $368.73 | $1,295 | never | never | 5.7% |
| sharing by default: 21.7% -> 80% of learns | $80.60 | $172.35 | $782.96 | never | never | 6.5% |
| seed 10,000 top sites with bounty stakes | $365.52 | $449.97 | $582.50 | never | never | 1.3% |
| partner fleets: 1,000 agents that stay | $199.08 | $225.20 | $290.27 | never | never | 1.1% |
| referrals: 1.2% -> 5% a month | $60.79 | $69.91 | $83.01 | never | never | 0.9% |
| default web tool: 3x calls per agent | $180.07 | $257.80 | $404.29 | never | never | 2.3% |
| loops: retention + sharing | $293.28 | $2,174 | $63,125 | 33 | never | 16.1% |
| steps: seeding + fleets | $551.33 | $661.01 | $844.92 | never | never | 1.2% |
| loops + steps | $2,633 | $16,872 | $115,740 | 20 | 43 | 11.1% |
| loops + steps + 3x calls | $8,538 | $55,690 | $371,379 | 12 | 28 | 11.0% |
| the same with churn at 15% | $13,672 | $137,510 | $494,825 | 10 | 22 | 10.5% |

| lever | security |
|---|---|
| Retention and activation | product work; no protocol rule changes, so no new attack surface |
| Sharing by default | decided (spec §70.1); signed-in routes stay local, the detector runs before listing (R6.36), a leak forfeits the leaker's bond |
| Seeding top sites with bounty stakes | the founder posts as an ordinary holder, disclosed (R8.12, R11.13); only the poster's named call releases (R8.26); self-dealing loses at least 10% (Unb.bounty_self_dealing_loses); no reserve to drain. 10,000 sites at the 1,000-UNB minimum lock 10M UNB, 1% of supply |
| Partner fleets (primary indexers) | their calls are real USDC; paying your own routes always loses (V6, UnbPool.wash_pool_never_free); the S-curve multiplier only on earned stake (V18); picks read results, not stake (R5.21); watch concentration (R11.14) |
| Default web tool, more calls | serving budgets and rate limits (spec §82), agent keys under the wallet's caps |
| Referrals | fund them only from Unbrowse's platform share on the referred wallet's paid use (off chain): a self-referral then returns at most 5% while paying yourself loses at least 10% (§4.7), so it never pays |
| Not to use | token faucets, airdrops or subsidised calls (retired, spec §76; the one exception is the owner's capped USDC sign-up grant, spec §106; farmed: up to 66% of airdrops sold, incentive volume ran 10-100x real demand, COMPARABLES.md §9); FOMO marketing (V14: volatility, no gain in use); early multipliers open to all stakers (V12, V18: they pay snipers) |

**Verdict at defaults: holds with loops + steps + depth reaching $100k a month in month 28.**

**Status: UNDECIDED.** `flywheel.agent_market` (unmeasured, default 1,000,000, measure): breaks below 348,976, holds above; `flywheel.calls_full` (measured, default 58, measure): breaks below 28.2, holds above; `flywheel.route_decay` (unmeasured, default 0.05, measure): holds below 0.155, breaks above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 0.733, holds above; `growth.discovery_elasticity` (unmeasured, default 1, measure): breaks below 0.951, holds above.

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_speed`, `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.web_zipf_s`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.

Settle it first: measure `growth.discovery_elasticity`.
Source: calc/accelerate.py (growth core of headline.flywheel_path, fees only); calc/params.toml [growth] (prod telemetry), [accel]

### V21. The coupled system: coverage, security and the token under each pool rule

**Question.** Run coverage (V19), the token (V1-V10) and the route-pool rule (V18, V20) as one model with routes in demand-ranked cohorts, each with its own pool, so the rule's effect on builder pay, top-ups and held stake reaches coverage, price, locked supply and security. Which rule grows coverage fastest while staying secure, does locked supply raise the price, and which links matter most?

**Assumptions.**
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `accel.seed_sites` = 0 (top-demand sites seeded with routes at the start through bounty stakes (R8.1; the founder posts as an ordinary holder, R8.12); 0 = none)
- `accel.fleet_agents` = 0 (partner agents that don't churn (an Eden-sized primary indexer runs fleets of agents in VMs; 1,000 is the closed pilot's size, notes/pilot-plan.md); 0 = none)
- `accel.calls_mult` = 1.0 (calls per agent a month as a multiple of flywheel.calls_full (58, measured); above 1 if Unbrowse becomes the agent's default web tool)
- `system.retention_coverage` = 0.0 (assumption: share of monthly churn removed as coverage of demand rises from growth.coverage0 to full (agents who find their sites covered stay); 0 = no link, as V19. Settle by regressing week-4 retention on the share of an agent's calls a route answered)
- `system.seed_bounty_unb_site` = 1170 (notes/bounty-seeding-plan-2026-11-05.md as drafted: 13M UNB over 11,100 sites (bracketed amounts, Lewis's to set); 1,000 is the bounty minimum (R8.3))
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.insider_sell_month` = 0.0 (Lewis, 5 Nov 2026: 'we dont sell at all', then '25% supply held 8% to bounties': Unbrowse never sells; the treasury and reserve (15% + 10%) are held and the team line (8%) funds bounties (system.bounty_budget_share). calc/COMPARABLES.md §7 keeps what selling would do)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `psych.mode` = off (off = the deterministic mechanism V1-V13 report by default; on = behaviour modules run (calc/PSYCH.md), as V14 and V15 always do over 10 seeds; any question takes --set psych.mode=on)
- accelerated = V19's combination: churn 30% a month, 80% of learns shared, 10,000 seeded sites, 1,000 fleet agents, 3x calls; today's telemetry = the measured defaults
- routes in 60 demand-rank bins x month built; each cohort's pool splits by weight between the builder's earned stake, verifiers (active and idle) and posters (R6.26, §93)
- contributor pay is the builders' claims marked to market at the price; the depth worth building uses the builder's take on routes under 6 months old
- the loop table uses the accelerated case with behaviour on and system.retention_coverage = 0.5
- the §93 shape rows change protocol numbers only inside this run; simulations never set them

**Metric.** network-wide active verifiers' pool earnings under §93 as adopted over pro rata's, accelerated case, less 95%. **Pass threshold:** >= 0.

**Result.** No rule moves coverage much: on the accelerated path every rule lands within 1% of pro rata's paid use at month 48. Coverage comes from agents: cutting discovery (published sites drawing agents) takes 100% off paid use, and the coverage-to-retention link, if it is real, 11%; the depth worth building never binds (cutting the rule's route to it changes nothing), because shared learns, not paid builders, add most routes. §93 as adopted fails at network scale. Most of the verifier pool sits on the thousands of mid-ranked routes that never earn 693 USDC in total, where the builder's earned stake keeps nearly 12x weight for good. Network-wide, active verifiers keep 0.20x of pro rata's pool earnings and builders gain 1.07x; top-ups fall, and the price at month 12 is 0.81x pro rata's. Stake value per paid dollar ends at 0.69x (0.50x with behaviour on, 0.20x on today's telemetry). V18 tested only routes reaching $10 and $100 a day and missed this. The same shape at 4x fading every 20 USDC keeps builders at 1.03x, active verifiers at 0.61x, and lifts the price (1.06x at month 48) and stake per paid dollar (1.07x), because builders keep earned stake staked while verifiers' top-ups hold up. §93 does cut idle stake's share of the pool, from 39% to 7%, but the §91 lapse does that outright and is the strongest pool rule here: pro rata with the lapse pays active verifiers 1.40x, lifts stake per paid dollar 1.40x and the price 1.07x at month 48 (1.82x on today's telemetry), and a small §93 (2x, 100 USDC) on top keeps that (1.00x, 1.36x) while builders gain 1.05x. Locked supply doesn't set the price: cutting top-ups raises the locked share +1.4 points while the price falls 53%, and cutting withholding buys raises it +8.7 points while the price falls 97%. The price follows buying (withholding, top-ups, the burn) against selling (unstaked UNB, holders taking profit); Unbrowse sells none of its 33% (Lewis, 5 Nov 2026).

| case | rule | paid use, month 48 | coverage of demand, month 48 | builders' income | active verifiers' pool earnings | price, month 12 / 48 | locked share of supply, month 24 | stake value per paid dollar, month 48 | pool to idle stake, month 48 |
|---|---|---|---|---|---|---|---|---|---|
| accelerated | pro rata (R6.26 before §93) | 1.00x | 64% | 1.00x | 1.00x | 1.00x / 1.00x | +0.0 pts | 1.00x | 39% |
| accelerated | spec §93 as adopted (12x, 693 USDC) | 1.01x | 64% | 1.07x | 0.20x | 0.81x / 0.61x | +0.2 pts | 0.69x | 7% |
| accelerated | spec §93 with the §91 lapse | 1.01x | 64% | 1.08x | 0.27x | 0.81x / 0.64x | +0.3 pts | 0.73x | 0% |
| accelerated | pro rata with the §91 lapse | 1.00x | 64% | 1.03x | 1.40x | 1.00x / 1.07x | +0.0 pts | 1.40x | 0% |
| accelerated | auction (V20), $10 a day, cap 12 | 1.00x | 64% | 1.00x | 0.99x | 0.96x / 1.01x | -0.2 pts | 1.02x | 38% |
| accelerated | §93 shape at 4x, 20 USDC | 1.00x | 64% | 1.03x | 0.61x | 0.95x / 1.06x | +0.1 pts | 1.07x | 25% |
| accelerated | §93 shape at 2x, 100 USDC | 1.00x | 64% | 1.02x | 0.76x | 0.99x / 1.04x | +0.0 pts | 1.06x | 30% |
| accelerated | §93 shape at 2x, 100 USDC, with the lapse | 1.00x | 64% | 1.05x | 1.00x | 1.00x / 1.10x | +0.0 pts | 1.36x | 0% |
| accelerated, behaviour on | pro rata (R6.26 before §93) | 1.00x | 65% | 1.00x | 1.00x | 1.00x / 1.00x | +0.0 pts | 1.00x | 53% |
| accelerated, behaviour on | spec §93 as adopted (12x, 693 USDC) | 1.17x | 65% | 1.11x | 0.08x | 0.49x / 0.59x | -0.7 pts | 0.50x | 8% |
| accelerated, behaviour on | spec §93 with the §91 lapse | 1.16x | 65% | 1.12x | 0.09x | 0.49x / 0.83x | -0.6 pts | 0.74x | 0% |
| accelerated, behaviour on | pro rata with the §91 lapse | 1.00x | 65% | 1.04x | 1.61x | 1.07x / 1.03x | +0.1 pts | 1.29x | 0% |
| accelerated, behaviour on | auction (V20), $10 a day, cap 12 | 1.00x | 65% | 1.00x | 0.98x | 0.99x / 1.00x | -0.1 pts | 1.00x | 52% |
| accelerated, behaviour on | §93 shape at 4x, 20 USDC | 1.12x | 65% | 1.05x | 0.43x | 0.91x / 0.92x | -0.0 pts | 0.82x | 32% |
| accelerated, behaviour on | §93 shape at 2x, 100 USDC | 1.09x | 65% | 1.03x | 0.68x | 0.99x / 1.12x | -0.0 pts | 1.03x | 43% |
| accelerated, behaviour on | §93 shape at 2x, 100 USDC, with the lapse | 1.05x | 65% | 1.07x | 0.94x | 1.04x / 1.08x | +0.1 pts | 1.22x | 0% |
| today's telemetry | pro rata (R6.26 before §93) | 1.00x | 24% | 1.00x | 1.00x | 1.00x / 1.00x | +0.0 pts | 1.00x | 48% |
| today's telemetry | spec §93 as adopted (12x, 693 USDC) | 0.99x | 24% | 1.10x | 0.21x | 1.05x / 0.41x | -5.5 pts | 0.20x | 5% |
| today's telemetry | spec §93 with the §91 lapse | 0.99x | 24% | 1.11x | 0.25x | 1.05x / 0.42x | -4.9 pts | 0.22x | 0% |
| today's telemetry | pro rata with the §91 lapse | 1.04x | 24% | 1.02x | 1.48x | 1.00x / 1.82x | +1.2 pts | 1.95x | 0% |
| today's telemetry | auction (V20), $10 a day, cap 12 | 1.00x | 24% | 1.00x | 0.98x | 1.00x / 0.96x | -0.3 pts | 0.94x | 47% |
| today's telemetry | §93 shape at 4x, 20 USDC | 1.00x | 24% | 1.04x | 0.70x | 1.03x / 0.81x | -1.4 pts | 0.73x | 34% |
| today's telemetry | §93 shape at 2x, 100 USDC | 1.00x | 24% | 1.02x | 0.87x | 1.02x / 0.92x | -0.5 pts | 0.89x | 42% |
| today's telemetry | §93 shape at 2x, 100 USDC, with the lapse | 1.04x | 24% | 1.04x | 1.26x | 1.02x / 1.60x | +0.6 pts | 1.66x | 0% |

Which links matter (each cut in turn, §93, accelerated, behaviour on, coverage-to-retention 0.5):

| link cut | what it carries | paid use, month 24 / 48 | price, month 24 / 48 | locked share, month 48 |
|---|---|---|---|---|
| discovery | published sites draw agents through AI assistants, search and GitHub | -99% / -100% | -100% / -100% | +16.8 pts |
| withhold_buy | withheld claims buy UNB from the pool (R6.9) | -10% / -17% | -83% / -97% | +8.7 pts |
| topup | yield above the hurdle draws top-ups | -7% / -11% | -50% / -53% | +1.4 pts |
| fomo | FOMO buying and panic selling (psych) | -5% / -11% | -13% / +48% | +0.2 pts |
| attention | a rising price brings agents (psych) | -25% / -16% | -27% / -39% | +0.2 pts |
| coverage_retention | agents who find routes stay (needs system.retention_coverage > 0) | -29% / -11% | -35% / -17% | +0.9 pts |
| pay_to_contributors | contributor pay is what builders earn in the token model (off: contributor share x paid / contributors, as V19) | +0% / -6% | +1% / -9% | +0.0 pts |
| price_to_pay | contributors value withheld UNB at the price (off: at what it cost) | +1% / -5% | +2% / -9% | +0.0 pts |
| anchor | holders value UNB at a multiple of yearly buys | -2% / +1% | +12% / +5% | -0.6 pts |
| seed_bounty | seeded sites' bounty UNB locked, released as earned and poster stake | +1% / +0% | +1% / -2% | -0.1 pts |
| rule_to_frontier | the depth worth building uses the builder's take on young routes (off: the whole contributor share, as V19) | +0% / +0% | +0% / +0% | +0.0 pts |
| insider_sell | unlocked team and treasury UNB sold into the pool | +0% / +0% | +0% / +0% | +0.0 pts |
| price_to_bounty | builders value a bounty at the price (off: at the start price); system.bounty_mode = claimed | +0% / +0% | +0% / +0% | +0.0 pts |

**Verdict at defaults: breaks for §93 as adopted at network scale: it costs verifiers and security for a 1% gain in coverage; the lapse is what helps.**
Source: calc/system.py (run, loops); calc/accelerate.py (V19's levers); calc/scurve.py (V18, V20)

### V22. Does a rising price get bountied sites indexed?

**Question.** Bounties are paid in UNB, so a rising price makes each one worth more to a builder. If bountied sites wait for a builder, who takes one when the builder's part (40%, as stake) valued at the price beats the cost of indexing a hard site, how fast are they claimed on the price path the system produces, against a bounty whose dollar value holds at the start price, and against building them all at month 0 (V19)?

**Assumptions.**
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `accel.seed_sites` = 0 (top-demand sites seeded with routes at the start through bounty stakes (R8.1; the founder posts as an ordinary holder, R8.12); 0 = none)
- `accel.fleet_agents` = 0 (partner agents that don't churn (an Eden-sized primary indexer runs fleets of agents in VMs; 1,000 is the closed pilot's size, notes/pilot-plan.md); 0 = none)
- `accel.calls_mult` = 1.0 (calls per agent a month as a multiple of flywheel.calls_full (58, measured); above 1 if Unbrowse becomes the agent's default web tool)
- `system.retention_coverage` = 0.0 (assumption: share of monthly churn removed as coverage of demand rises from growth.coverage0 to full (agents who find their sites covered stay); 0 = no link, as V19. Settle by regressing week-4 retention on the share of an agent's calls a route answered)
- `system.seed_bounty_unb_site` = 1170 (notes/bounty-seeding-plan-2026-11-05.md as drafted: 13M UNB over 11,100 sites (bracketed amounts, Lewis's to set); 1,000 is the bounty minimum (R8.3))
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.insider_sell_month` = 0.0 (Lewis, 5 Nov 2026: 'we dont sell at all', then '25% supply held 8% to bounties': Unbrowse never sells; the treasury and reserve (15% + 10%) are held and the team line (8%) funds bounties (system.bounty_budget_share). calc/COMPARABLES.md §7 keeps what selling would do)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `psych.mode` = off (off = the deterministic mechanism V1-V13 report by default; on = behaviour modules run (calc/PSYCH.md), as V14 and V15 always do over 10 seeds; any question takes --set psych.mode=on)
- `system.bounty_cost_usd` = 20 (assumption: a builder's cost (time, tools, a browser box) to index one bountied site that agents couldn't learn themselves; relearning a known route costs $0.00017 scripted to $0.126 with a model driving (mapvalue.rebuild_*, measured 26 Oct 2026), a new hard site takes a person's time. Settle from the first bounties' claim times and the posted sizes)
- `system.bounty_claim_month` = 0.5 (assumption: most of the open bounties claimed in a month when a bounty pays far above its cost)
- system.bounty_mode = claimed; a bounty claimed in a month is built and released the next
- fixed = builders value the bounty at the start price, as a bounty sized in dollars would be
- the cost of indexing a bountied site is system.bounty_cost_usd ($20, unmeasured)

**Metric.** months until half of 10,000 bountied sites (10,000 UNB each) are claimed at the live price, accelerated case, less the months at a fixed dollar value. **Pass threshold:** <= 6.

**Result.** Yes, but late. The price falls before it rises: without seeding, the accelerated path's price is 0.68x the start at month 12 (holders mark it to the small buybacks of early use, and FOMO and panic swing it) and 114x at month 48. A bounty in UNB loses most of its dollar value in exactly the months the S-curve needs sites indexed, then becomes worth far more than the work once use has grown. With 10,000 sites at 10,000 UNB each, half are claimed by month 14 at the live price against month 8 if the bounty held its dollar value, and paid use at month 24 is 1.43x no seeding against 1.63x (building them all at month 0: 2.83x). On today's telemetry the price keeps falling and bounties go unclaimed (1.08x, 1.65x, 3.00x, 1.23x at month 24). The rising price comes from paid use, which comes after coverage, so it can't start the loop. To make bounties work early, size them in dollars (post enough UNB for the builder's part to beat the work at the price when posted) and fund few sites well, from UNB outside Unbrowse's 33% (it sells none and spends none: Lewis, 5 Nov 2026). The drafted plan (about 1,170 UNB a site) pays the builder $0.47 at the start price, below any plausible cost of indexing a hard site.

| case | bountied sites x UNB each (UNB locked) | all built at month 0: paid use at month 24 | live price: half claimed by | live price: paid use at month 24 | fixed dollar value: half claimed by | fixed: paid use at month 24 | builder's part, month 3 / 48 (live) |
|---|---|---|---|---|---|---|---|
| accelerated | 10,000 x 1,170 (12M) | 2.83x | month 32 | 1.07x | not by month 48 | 1.12x | $0.20 / $56 |
| accelerated | 10,000 x 10,000 (100M) | 2.83x | month 14 | 1.43x | month 8 | 1.63x | $1.71 / $542 |
| accelerated | 10,000 x 50,000 (500M) | 2.87x | month 8 | 1.82x | month 3 | 2.16x | $3.13 / $3,082 |
| accelerated | 1,000 x 50,000 (50M) | 1.20x | month 5 | 1.09x | month 3 | 1.12x | $7.53 / $2,402 |
| today's telemetry | 10,000 x 1,170 (12M) | 6.92x | not by month 48 | 1.08x | not by month 48 | 2.05x | $0.08 / $0 |
| today's telemetry | 10,000 x 10,000 (100M) | 6.95x | not by month 48 | 1.65x | month 8 | 5.43x | $0.65 / $0 |
| today's telemetry | 10,000 x 50,000 (500M) | 7.03x | month 44 | 3.00x | month 3 | 6.66x | $1.44 / $0 |
| today's telemetry | 1,000 x 50,000 (50M) | 1.54x | month 47 | 1.23x | month 3 | 1.52x | $2.97 / $0 |

**Verdict at defaults: depends on the year-one price: a UNB bounty loses value while the price is below the start, so sites wait.**
Source: calc/system.py (run, loops); calc/accelerate.py (V19's levers); calc/scurve.py (V18, V20); notes/bounty-seeding-plan-2026-11-05.md (amounts as drafted)

### V23. Optimising for fast coverage, security and a steadily rising price

**Question.** Unbrowse never sells or spends its 33% (Lewis, 5 Nov 2026). Over the levers left (pool rule, auto-staking, seeding from the team's launch buy, a platform-fee buyback, pool depth; calc/optimise.py), which setting grows coverage fastest while staying secure, and which gives the steadiest rising price with the least drawdown? Where does the drawdown that is left come from?

**Assumptions.**
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `accel.seed_sites` = 0 (top-demand sites seeded with routes at the start through bounty stakes (R8.1; the founder posts as an ordinary holder, R8.12); 0 = none)
- `accel.fleet_agents` = 0 (partner agents that don't churn (an Eden-sized primary indexer runs fleets of agents in VMs; 1,000 is the closed pilot's size, notes/pilot-plan.md); 0 = none)
- `accel.calls_mult` = 1.0 (calls per agent a month as a multiple of flywheel.calls_full (58, measured); above 1 if Unbrowse becomes the agent's default web tool)
- `system.retention_coverage` = 0.0 (assumption: share of monthly churn removed as coverage of demand rises from growth.coverage0 to full (agents who find their sites covered stay); 0 = no link, as V19. Settle by regressing week-4 retention on the share of an agent's calls a route answered)
- `system.seed_bounty_unb_site` = 1170 (notes/bounty-seeding-plan-2026-11-05.md as drafted: 13M UNB over 11,100 sites (bracketed amounts, Lewis's to set); 1,000 is the bounty minimum (R8.3))
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.insider_sell_month` = 0.0 (Lewis, 5 Nov 2026: 'we dont sell at all', then '25% supply held 8% to bounties': Unbrowse never sells; the treasury and reserve (15% + 10%) are held and the team line (8%) funds bounties (system.bounty_budget_share). calc/COMPARABLES.md §7 keeps what selling would do)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `psych.mode` = off (off = the deterministic mechanism V1-V13 report by default; on = behaviour modules run (calc/PSYCH.md), as V14 and V15 always do over 10 seeds; any question takes --set psych.mode=on)
- `system.auto_stake` = off (nodes auto-staking a budget on the routes they use (agent.auto_stake): off, opt-in (psych.optin_share), or on by default (psych.default_share) (V23))
- `system.seed_bounty_usd_site` = 0 (a founder seed bounty sized in dollars: UNB per site = this / (builder's net share x start price); 0 = use system.seed_bounty_unb_site (V23))
- `system.platform_buyback` = 0.0 (share of the platform fee Unbrowse spends buying UNB to hold: a company choice, not a protocol rule (V23))
- `economy.liquidity_share` = 0.03 (comparables (calc/COMPARABLES.md §6): DEX pool liquidity (both sides) as a share of market cap for small tokens, about 3% (launch convention 5-15%, median 10%; altcoin depth fell 30% in Q1 2025, Kaiko); the economy questions size the pool's USDC side as half of this times the starting market cap of the public allocation)
- `economy.anchor_revert_month` = 0.1 (assumption: share of the log gap to the buyback-multiple value that outside holders close a month; slow by default, since early tokens trade on expectations (PUMP stayed flat through $400M of buybacks; calc/COMPARABLES.md §5); 0 turns the anchor off)
- `psych.daily_vol` = 0.07 (researched 4 Nov 2026 (calc/PSYCH.md §9): daily log-return SD of 18 tokens of $5-50M market cap, median 7.1% (IQR 5.7-11.5%), BTC 2.3%, Nov 2025-Nov 2026 (api.coingecko.com market_chart; survivorship bias))
- the search (calc/optimise.search, 72 settings a product case, behaviour on, with and without market noise) chose the recommended row among secure settings on the coverage-drawdown front
- secure = stake value per paid dollar at month 48 and active verifiers' pool earnings at least pro rata's with today's defaults
- market noise is psych.daily_vol (7% a day, measured for small-cap tokens); 'calm' sets it to 0
- founder bounties come from the team's launch buy (R9.4a, up to 7%), not the 33%

**Metric.** the recommended setting's largest drawdown, accelerated case without market noise, below 70%. **Pass threshold:** <= 0.70.

**Result.** Not selling the 33% is the largest price decision, and it is made: against selling 5% of unlocked UNB a month, it cuts the largest drawdown from 91% to 72% and lifts month 48 from 53x to 150x the start. Coverage is a product problem: the levers here add about 5% to paid use at month 24, while retention, default sharing, calls per agent and activated inflow each move it several times over. Security needs the §91 lapse: §93 as adopted fails in every setting. The recommended setting is pro rata (or a small §93) with the lapse, nodes auto-staking by default, 1,000 founder bounties sized at $20 from the team's launch buy, and half the platform fee buying UNB. Without market noise it takes the largest drawdown to 57% and month 48 to 289x the start. What is left is a year-one trough at 0.44x the start: FOMO and panic (without them the drawdown is 42%) and holders marking the token to its buybacks before use has grown. Verifiers' top-ups and withholding hold the price up (cut top-ups: 87% drawdown). With market noise at 7% a day the largest drawdown is 87% recommended against 94%: no lever removes a small-cap token's volatility. On today's telemetry no lever helps (month 48 at 0.03x the start recommended, 0.00x today's settings): holders sell toward a few thousand dollars of buyback value. A steadily rising price needs paid use to grow into the launch valuation.

| setting (accelerated, behaviour on, no market noise) | paid use, month 24 vs today's settings | largest drawdown | price vs start, month 12 / 48 | stake value per paid dollar, month 48 | secure |
|---|---|---|---|---|---|
| if Unbrowse sold 5% of unlocked UNB a month (ruled out) | 0.90x | 91% | 0.17x / 53x | 22 | no |
| today's settings (§93 as adopted, no selling) | 1.00x | 72% | 0.41x / 150x | 24 | no |
| recommended | 1.05x | 57% | 0.59x / 289x | 87 | yes |
| recommended, but pool rule back to default (s93 as adopted) | 1.02x | 75% | 0.50x / 141x | 18 | no |
| recommended, but auto-staking back to default (off) | 1.04x | 61% | 0.53x / 259x | 85 | yes |
| recommended, but seeding back to default (none) | 0.99x | 62% | 0.80x / 294x | 82 | yes |
| recommended, but platform-fee buyback back to default (0.0) | 1.05x | 57% | 0.59x / 296x | 88 | yes |

Where the recommended setting's drawdown comes from (no market noise):

| cut | accelerated: trough / largest drawdown / month 48 | today's telemetry: trough / largest drawdown / month 48 |
|---|---|---|
| nothing cut | 0.44x / 57% / 289x | 0.008x / 99% / 0.03x |
| valuation anchor | 0.61x / 59% / 418x | 0.037x / 96% / 0.05x |
| FOMO and panic | 0.59x / 42% / 296x | 0.008x / 99% / 0.02x |
| top-ups | 0.13x / 87% / 97x | 0.003x / 100% / 0.00x |
| withholding buys | 0.33x / 67% / 20x | 0.015x / 98% / 0.04x |

**Verdict at defaults: depends on adoption: with no selling and these levers the drawdown falls when use grows, and nothing saves the price when it doesn't.**
Source: calc/system.py (run, loops); calc/accelerate.py (V19's levers); calc/scurve.py (V18, V20); calc/optimise.py (search, pareto, attribution); Lewis, 5 Nov 2026 ('we dont sell at all. 33% supply always')

### V24. The FDRY airdrop and the 8% bounty budget

**Question.** Unbrowse holds 25% of supply, spends 8% on bounties, and 7% goes to FDRY holders (unbrowse-ai/unbrowse-claim: 20% at launch, 80% over 12 monthly steps each 1.5x the last, a seller's unclaimed vesting burned). What do the airdrop's schedule and the bounty budget's pace do to the price path, coverage and security?

**Assumptions.**
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `accel.seed_sites` = 0 (top-demand sites seeded with routes at the start through bounty stakes (R8.1; the founder posts as an ordinary holder, R8.12); 0 = none)
- `accel.fleet_agents` = 0 (partner agents that don't churn (an Eden-sized primary indexer runs fleets of agents in VMs; 1,000 is the closed pilot's size, notes/pilot-plan.md); 0 = none)
- `accel.calls_mult` = 1.0 (calls per agent a month as a multiple of flywheel.calls_full (58, measured); above 1 if Unbrowse becomes the agent's default web tool)
- `system.retention_coverage` = 0.0 (assumption: share of monthly churn removed as coverage of demand rises from growth.coverage0 to full (agents who find their sites covered stay); 0 = no link, as V19. Settle by regressing week-4 retention on the share of an agent's calls a route answered)
- `system.seed_bounty_unb_site` = 1170 (notes/bounty-seeding-plan-2026-11-05.md as drafted: 13M UNB over 11,100 sites (bracketed amounts, Lewis's to set); 1,000 is the bounty minimum (R8.3))
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `economy.price0_usd` = 0.001 (starting UNB price: the token is live (spec §70.1 item 1) but no price is kept in the repo (addresses from env only); default the $1M FDV planning value of spec §20.3 (supply.launch_price))
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- `economy.insider_sell_month` = 0.0 (Lewis, 5 Nov 2026: 'we dont sell at all', then '25% supply held 8% to bounties': Unbrowse never sells; the treasury and reserve (15% + 10%) are held and the team line (8%) funds bounties (system.bounty_budget_share). calc/COMPARABLES.md §7 keeps what selling would do)
- `economy.dormant_share_month` = 0.05 (assumption, benchmarked (calc/COMPARABLES.md §8): share of active verifiers a month that stop using or serving a route but keep their stake; The Graph paid 15.2% of 2025 indexing rewards to indexers that added no value (thegraph.com/blog/rewards-eligibility-oracle), the nearest measured analogue)
- `psych.mode` = off (off = the deterministic mechanism V1-V13 report by default; on = behaviour modules run (calc/PSYCH.md), as V14 and V15 always do over 10 seeds; any question takes --set psych.mode=on)
- `system.airdrop_share` = 0.07 (unbrowse-ai/unbrowse-claim README and article: 70,000,000 UNB to 427 FDRY wallets (FdryAirdrop, under Argus review); Lewis, 5 Nov 2026: '7% supply airdrop to FDRY'. Taken from the float at the start (the team's launch buy, R9.4a, is the assumed source))
- `system.airdrop_sell_month` = 0.3 (assumption: share of airdrop wallets that would sell in a month with nothing to lose (after the last step); airdrop recipients commonly sell most of a drop within weeks. Settle from the 427 wallets' first months)
- `system.airdrop_deterrence` = 2.0 (assumption: how the hold rule deters selling before the last step: monthly sell share = airdrop_sell_month x (share claimable so far)^this; 0 = no deterrence; with 2, a wallet at month 6 (25% claimable) sells at 6% of the free rate)
- `system.airdrop_stake_share` = 0.0 (share of each airdrop claim its holder stakes on routes. 0 as deployed: FdryAirdrop's hold rule (balanceOf < received) treats a stake as a sale. Above 0 models a hold rule that counts route stake as held (V24))
- `system.bounty_budget_share` = 0.08 (Lewis, 5 Nov 2026: '25% supply held 8% to bounties'; read as the team line (8%, unlocked at month 3), posted as bounties by Unbrowse as an ordinary holder (R1.8, R8.12) at system.treasury_bounty_sites_month)
- `system.bounty_budget_pace` = 1.0 (most of the remaining bounty budget Unbrowse posts in a month (1 = no limit beyond system.treasury_bounty_sites_month) (V24))
- `system.bounty_usd_site` = 20 (dollars of builder's part a treasury bounty targets when posted (V23))
- accelerated product case, behaviour on, no market noise, the recommended pool and client settings of V23
- airdrop wallets sell at system.airdrop_sell_month once nothing is left to forfeit, and at that rate x (share claimable)^system.airdrop_deterrence before; a seller sells what it claimed and its unclaimed vesting burns
- the 8% is the team line, posted from month 3 as bounties sized at $20 of builder's part

**Metric.** bountied sites claimed by month 48 with the budget paced at 5% a month, over sites claimed posting as fast as possible, less 2. **Pass threshold:** >= 0.

**Result.** The airdrop's 1.5x steps unlock about 57% of the 70M UNB in months 10 to 12, so the hold rule keeps holders in until month 12 and then frees them at once, at the end of the year-one trough: the price is 0.97x the start at month 18 with the airdrop against 2.61x without, and 4.29x against 6.37x at month 24; sellers' forfeits burn 14M UNB, which helps later. The hold rule counts a route stake as a sale (FdryAirdrop: balanceOf < received), so for a year the 427 holders can't stake their UNB behind checks; counting route stake as held, with 35% staked, lifts month 18 to 1.23x. The 8% bounty budget posted as fast as $20 bounties allow is spent in the trough, when a $20 bounty costs the most UNB, and buys 605 claimed sites; paced at 5% of what's left a month it buys 8,982 for 66M UNB by month 48 and a shallower trough (62% largest drawdown against 68%). Bounties add little to paid use here (+3% at month 48), because agents drive coverage.

| setting | price vs start, month 6 / 12 / 18 / 24 / 48 | largest drawdown | paid use, month 48 | stake value per paid dollar, month 48 | bountied sites claimed | bounty UNB spent | airdrop burned |
|---|---|---|---|---|---|---|---|
| no airdrop, no bounty budget | 0.44 / 1.13 / 2.61 / 6.37 / 259 | 60% | $346,062 | 54 | 0 | 0M | 0.0M |
| FDRY airdrop as built (a stake counts as a sale) | 0.42 / 0.80 / 0.97 / 4.29 / 294 | 62% | $341,413 | 82 | 0 | 0M | 13.9M |
| airdrop, holders may stake 35% and it counts as held | 0.45 / 0.89 / 1.23 / 4.32 / 286 | 60% | $339,900 | 85 | 0 | 0M | 13.9M |
| airdrop + the 8% posted as fast as $20 bounties allow | 0.42 / 0.49 / 0.63 / 3.24 / 352 | 68% | $350,209 | 100 | 605 | 80M | 13.9M |
| airdrop + the 8% paced at 5% of what's left a month | 0.42 / 0.81 / 0.93 / 3.39 / 353 | 62% | $353,286 | 92 | 8,982 | 66M | 13.9M |
| both fixes: stake counts as held, bounties paced | 0.46 / 0.86 / 0.98 / 3.44 / 341 | 60% | $349,448 | 96 | 8,969 | 66M | 13.9M |

**Verdict at defaults: holds with two fixes: count route stake as held in FdryAirdrop, and pace the bounty budget.**
Source: calc/system.py (run, loops); calc/accelerate.py (V19's levers); calc/scurve.py (V18, V20); unbrowse-ai/unbrowse-claim (README, contracts/src/FdryAirdrop.sol: hold rule balanceOf < received); Lewis, 5 Nov 2026 ('25% supply held 8% to bounties. 7% supply airdrop to FDRY')

### V25. Market forces that put stake on routes before they are popular

**Question.** When nobody knows which routes will become popular, which rule for the weight a new stake gets draws stake onto routes before their growth, so they are secured while traffic rises, without paying stakers who spray every route or crowding out the verifiers who follow fees?

**Assumptions.**
- `curation.size_sigma` = 2.0 (assumption: lognormal spread of routes' top paid use; 2 puts the top 1% about 100x the median (agent demand over sites is Zipf-like, growth.coverage0 telemetry))
- `curation.signal_sigma` = 0.7 (assumption: noise (log scale) in what informed stakers know of a route's future size; their timing error is 3x this in months)
- `curation.informed_usd` = 200000 (assumption: dollars informed stakers would put to work across routes)
- `curation.horizon_months` = 24 (assumption: months informed stakers look ahead)
- `curation.median_usd_month` = 30 (assumption: median route's paid use at its top, dollars a month)
- `economy.hurdle_apr` = 0.04 (comparables (calc/COMPARABLES.md §1): real, fee-funded yields stakers accept: ETH validator APR 2.9% (Luganodes Oct 2025), 2.73% real (Coin Metrics 2025); GMX fee-funded 3%, 6-9% with multipliers; inflation-paid ATOM 16%, GRT 8-11% are not real yield)
- `economy.topup_elasticity` = 0.4 (comparables (calc/COMPARABLES.md §3): stake closes its yield gap in about 2-3 months (ETH: +4.4M ETH in the month after Shapella, CoinDesk/Glassnode May 2023; elasticity of stake to rewards 0.46-1.18, Beccuti et al. arXiv 2503.14385); 1 to 12 months as the range)
- 400 routes listed over two years; top paid use lognormal (median $30 a month, sigma 2); random timing and steepness
- informed stakers ($200k) see each route's size with log noise 0.7 (or 2.0, poor) and timing with 3x that in months; reactive verifiers top up on today's yield
- under-secured: stake below one month of the route's paid use while its paid use is between 10% and 90% of its top
- a spray sniper puts $100 on every route at listing; the hurdle is 4% a year

**Metric.** share of growth-phase paid use on under-secured routes under the 4x usage curve, below 15%. **Pass threshold:** <= 0.15.

**Result.** Pro rata can't do it: entering early buys nothing extra, so informed stakers wait for fees and stake follows use. 37% of paid use during routes' growth runs on routes with less stake than a month of their paid use. A price for weight that rises with the route's own paid use, for every stake (§93's curve without the earned-only limit), draws informed stake ahead of traffic: at 4x fading per $500 paid, the under-secured share falls to 9% (11% when stakers' foresight is poor), the top routes are secured early in 92% of their first growth months against 53%, informed stakers earn 17% of pools for their foresight and reactive verifiers keep 83%. A spray sniper earns 3.9% a year, about the 4% hurdle, because most routes it backs never grow; at 12x it earns 5.4%, so keep the multiplier at 4x or below. A bonding curve on stake also secures early but pays the sniper 19% and takes 45% of pools from those who follow. In the network model (V21's cases, system.py rule usage_all) the all-stake curve with the lapse leaves active verifiers, price and security at pro rata's or slightly above, where §93's earned-only version cut active verifiers to about a fifth.

| rule | growth-phase paid use under-secured (good / poor information) | stake per monthly paid dollar in growth (good) | top 5% of routes secured early (good) | pool to informed / reactive stakers (good) | spray sniper's yield a year |
|---|---|---|---|---|---|
| pro rata (weight = stake) | 37% / 37% | 6.0 | 53% | 0% / 100% | 3.6% |
| usage curve, every stake, 2x fading per $500 paid | 6% / 14% | 16.8 | 95% | 13% / 87% | 2.9% |
| usage curve, every stake, 4x fading per $500 paid | 9% / 11% | 14.1 | 92% | 17% / 83% | 3.9% |
| usage curve, every stake, 12x fading per $500 paid | 8% / 11% | 11.0 | 95% | 23% / 77% | 5.4% |
| stake curve (bonding, V17), K = $200 | 7% / 13% | 9.5 | 95% | 45% / 55% | 18.5% |
| stake curve (bonding, V17), K = $2,000 | 7% / 11% | 12.8 | 93% | 28% / 72% | 5.1% |

**Verdict at defaults: holds for a usage curve on every stake at 4x or below: stake arrives before traffic and snipers aren't paid.**
Source: calc/curation.py (run); calc/system.py rule usage_all (V21's network check)

## Map size over time: sites(t) toward the indexable web, M1

### M1. Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling

**Question.** How big is the map at months 0, 6, 12, 24, 36, 48, 60 and at the ceiling (the indexable web), how many routes does each honest seat position hold (k = 5R/N), and what is the map worth to a copier in each rebuild regime?

**Assumptions.**
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Ceiling = the indexable web, `map.ceiling_sites`: Netcraft active sites July 2026 (about 216.7M, derived from its active-sites table: Cloudflare 50,838,387 = 23.46%), swept from Common Crawl CC-MAIN-2026-21's 33.9M registered domains to Netcraft's 1,494,915,628 answering hostnames; Verisign DNIB Q2 2026 counts 401.6M registered domains.
- Month 0 = 512 registry hosts passing checks with 1.256 tools each (prod, 26 Oct 2026). GET unbrowse.ai/api/v1/sites' total (641-643) counts tools, not sites.
- Default growth (`map.growth` = network): G1's two-sided model at couplings measured in prod; its swept inputs (discovery elasticity, route breakage, agent market) and the old logistic curves (K / (1 + Q e^(-r t))^(1/shape), half the ceiling at `map.midpoint_months`) are compared below.
- Honest seat positions N(t) = seats.honest_seats x (sites(t) / sites0)^seats.holder_growth; k = 5 R / N.
- Rebuild cost per route measured on 35 live sites on 26 Oct 2026: scripted engine $0.00017 (Fargate price; $0.0010 at Browserbase's price), a model driving $0.126 (median of 26 cold tasks).

**Metric.** routes at month 60. **Pass threshold:** none (sizes the map for every other question).

**Result.** The map grows; 512 hosts is month 0 only. Under the default (network, the two-sided model fitted to prod telemetry, G1) routes go 643 -> 2,723 -> 4,317 -> 5,987 -> 6,668 -> 7,160 -> 7,602 at months 0 / 6 / 12 / 24 / 36 / 48 / 60, and 272,175,200 at the ceiling (216,700,000 sites, Netcraft active sites), which the measured loop never reaches (month 1,199: 9,901). Across the network model's swept couplings, routes at month 60 span 1,915 to 55,966; the old logistic curves give 2,202 to 272,175,200 (the old default, half the web in month 120: 417,722). The map's rebuild value follows R(t): $1.29 scripted / $957.79 model-driven at month 60 and $46,270 / $34,294,075 at the ceiling. Each honest position holds key shares for 16 routes at month 0 and 55 at month 60 (holder growth 0.5; at 0 it would be 190).

| number | value |
|---|---|
| routes, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | 643 / 2,723 / 4,317 / 5,987 / 6,668 / 7,160 / 7,602 / 272,175,200 |
| map value scripted, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | $0.11 / $0.46 / $0.73 / $1.02 / $1.13 / $1.22 / $1.29 / $46,270 |
| map value model-driven, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | $81.03 / $343.04 / $543.97 / $754.30 / $840.17 / $902.20 / $957.79 / $34,294,075 |
| routes per honest position k, month 0 / 60 / ceiling | 16 / 55 / 10,459 |
| routes at month 60, two-sided model's swept couplings | 1,915 to 55,966 |
| routes at month 60, every compared path | 1,915 to 272,175,200 |
| ceiling (sites) | 216,700,000 (sweep 33,900,000 to 1,494,915,628) |

| when | sites | routes R | honest positions N | routes per position k = 5R/N | map value, scripted ($0.00017) | scripted at Browserbase price ($0.0010) | map value, model-driven ($0.126) |
|---|---|---|---|---|---|---|---|
| month 0 | 512 | 643 | 200 | 16 | $0.11 | $0.64 | $81.03 |
| month 6 | 2,168 | 2,723 | 412 | 33 | $0.46 | $2.72 | $343.04 |
| month 12 | 3,437 | 4,317 | 518 | 42 | $0.73 | $4.32 | $543.97 |
| month 24 | 4,766 | 5,987 | 610 | 49 | $1.02 | $5.99 | $754.30 |
| month 36 | 5,309 | 6,668 | 644 | 52 | $1.13 | $6.67 | $840.17 |
| month 48 | 5,701 | 7,160 | 667 | 54 | $1.22 | $7.16 | $902.20 |
| month 60 | 6,052 | 7,602 | 688 | 55 | $1.29 | $7.60 | $957.79 |
| ceiling | 216,700,000 | 272,175,200 | 130,114 | 10,459 | $46,270 | $272,175 | $34,294,075 |

| growth | sites, month 0 | sites, month 6 | sites, month 12 | sites, month 24 | sites, month 36 | sites, month 48 | sites, month 60 | sites, month 1,199 |
|---|---|---|---|---|---|---|---|---|
| two-sided, measured couplings | 512 | 2,168 | 3,437 | 4,766 | 5,309 | 5,701 | 6,052 | 7,883 |
| two-sided, comparables' growth rate | 512 | 2,355 | 4,335 | 9,189 | 15,829 | 26,357 | 44,559 | 1,773,767 |
| two-sided, discovery elasticity 0.3 | 512 | 2,097 | 2,468 | 2,451 | 2,095 | 1,820 | 1,647 | 1,546 |
| two-sided, breakage 1% / month | 512 | 2,168 | 3,437 | 5,651 | 8,124 | 11,364 | 15,713 | 24,643,877 |
| two-sided, breakage 20% / month | 512 | 2,168 | 3,437 | 3,039 | 2,171 | 1,732 | 1,525 | 1,286 |
| two-sided, ceiling 33.9M | 512 | 2,172 | 3,471 | 5,003 | 5,757 | 6,355 | 6,915 | 10,008 |
| two-sided, ceiling 1.49B | 512 | 2,165 | 3,412 | 4,597 | 4,984 | 5,229 | 5,437 | 6,411 |
| logistic, half the web in month 24, shape 0.2 | 512 | 63,443 | 2,992,420 | 108,350,000 | 199,851,326 | 214,769,718 | 216,487,136 | 216,700,000 |
| logistic, half the web in month 24, shape 1 | 512 | 13,058 | 332,581 | 108,350,000 | 216,367,419 | 216,699,488 | 216,699,999 | 216,700,000 |
| logistic, half the web in month 24, shape 3 | 512 | 11,104 | 240,832 | 108,350,000 | 216,699,995 | 216,700,000 | 216,700,000 | 216,700,000 |
| logistic, half the web in month 120, shape 0.2 | 512 | 1,410 | 3,804 | 25,637 | 151,068 | 747,544 | 2,992,420 | 216,700,000 |
| logistic, half the web in month 120, shape 1 | 512 | 979 | 1,870 | 6,832 | 24,957 | 91,143 | 332,581 | 216,700,000 |
| logistic, half the web in month 120, shape 3 | 512 | 947 | 1,753 | 6,001 | 20,546 | 70,344 | 240,832 | 216,700,000 |
| logistic, half the web in month 600, shape 0.2 | 512 | 628 | 769 | 1,153 | 1,723 | 2,565 | 3,804 | 214,755,525 |
| logistic, half the web in month 600, shape 1 | 512 | 583 | 663 | 860 | 1,114 | 1,443 | 1,870 | 216,699,477 |
| logistic, half the web in month 600, shape 3 | 512 | 579 | 655 | 838 | 1,071 | 1,370 | 1,753 | 216,700,000 |

**Verdict at defaults: depends on map growth (retention, discovery elasticity and breakage under the two-sided model; speed and shape under the logistic): routes at month 60 span 1,915 to 272,175,200.**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.contributors`, `issuance.per_paid_usd`, `mapvalue.regime`, `map.sites0`, `map.routes_per_site`, `map.ceiling_sites` ....

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.

Settle it first: measure `market.contributors`.
Source: Lewis 26 Oct 2026; prod telemetry; netcraft.com, commoncrawl.org, Verisign DNIB; sim/rebuild-2026-10-26

## Two-sided growth fitted to prod telemetry (G1) and the per-seat fee as the map grows (G2)

### G1. Two-sided growth: does the map grow exponentially, how fast, and what bounds it?

**Question.** With growth feeding itself (published routes draw agents and paid calls, paid calls fund contributors and agents' learns add routes), at the couplings measured in prod on 26 Oct 2026, does the map grow exponentially, with what doubling time against comparable networks, and what stops it?

**Assumptions.**
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Each month: published sites draw new agents through discovery (AI assistants, search and GitHub index the site pages; inflow a0 x ((1 - phi) + phi x (S / S0)^eta), Bass's innovation term), agents bring agents (word of mouth q, Bass's imitation term) and churn; agents call, calls on uncovered sites become learns and a share of learns is published (more sites, the supply side fed by the demand side); calls on covered routes pay the fee; the fee split and earned UNB pay contributors, who add routes down to the demand rank where a route's paid use over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes break. Coverage of demand is the Zipf mass of the covered sites. Both cross-side effects (Rochet-Tirole 2003; Parker-Van Alstyne 2005) compound, so growth is exponential while the loop's gain beats breakage, then bends toward the agent market, breakage and the indexable web.
- Measured couplings (prod admin telemetry, people only, 26 Oct 2026, calc/data/telemetry-2026-10-26.json): MAU, activations a month, cohort churn, word of mouth, discovery share, learns per person, share rate, route coverage of calls, calls per person; registry hosts and tools per host. Swept, not measured: discovery elasticity eta (0.3-1), route breakage (1-20%/month), agent market, contributor capacity and pay response, Zipf exponent of demand.
- No registry time series exists: tool `version` is the engine build stamp, not a creation date, so the early rate is fitted from flows (inflow, churn, learns, shares), not from a count over time.
- Payments are off in the beta (0 paying people); paid use is calls x coverage x quality x fee at the Annex B fee, the use that would be paid once checkout is on.

**Metric.** doubling time of routes between months 12 and 36 (months). **Pass threshold:** <= 12.84 (median early doubling of 6 comparable networks, calc/growth.py).

**Result.** Not at today's retention. Each month: published sites draw new agents through discovery (AI assistants, search and GitHub index the site pages; inflow a0 x ((1 - phi) + phi x (S / S0)^eta), Bass's innovation term), agents bring agents (word of mouth q, Bass's imitation term) and churn; agents call, calls on uncovered sites become learns and a share of learns is published (more sites, the supply side fed by the demand side); calls on covered routes pay the fee; the fee split and earned UNB pay contributors, who add routes down to the demand rank where a route's paid use over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes break. Coverage of demand is the Zipf mass of the covered sites. Both cross-side effects (Rochet-Tirole 2003; Parker-Van Alstyne 2005) compound, so growth is exponential while the loop's gain beats breakage, then bends toward the agent market, breakage and the indexable web. Fitted to prod telemetry the loop doubles the map every 24.1 months near month 0 (range 8.3 to 42.2 months over every corner of the measured spreads of `growth.inflow_month`, `growth.churn_month`, `growth.referral_month`, `growth.discovery_share`, `growth.learns_agent_month`, `growth.share_rate`); routes go 643 -> 2,723 -> 4,317 -> 5,987 -> 7,602 at months 0 / 6 / 12 / 24 / 60 and double every 38.3 months over months 12-36. Months 0-6 are contributors filling the gap to the depth paid use pays for, not compounding. The loop's gain (2.9% a month) is about the same as breakage of unmaintained routes (3.4% a month at month 60), so the map stalls near 12,150 routes (month 339), 0.0045% of the indexable web. Comparable networks doubled every 12.8 months early (median of 6, 5.8 to 22.3) and slowed with age. The input that decides it is churn: 92% of a cohort is gone a month in (8% month-1 retention); at churn 0.41 (59% month-1 retention) the map doubles at the comparables' rate, reaches 55,966 routes at month 60 and 2,808,741 at its peak, bounded by the 1M agent market and breakage, still far below the ceiling. Daily active people grew faster, doubling every 0.83 months (95% CI 0.58 to 1.50, 14 days to 26 Oct), but new sign-ups fell 13.7% week on week: a launch ramp, not yet a loop.

| number | value |
|---|---|
| loop doubling near month 0 (measured couplings) | 24.1 months |
| loop doubling over the measured spreads | 8.3 to 42.2 months |
| routes doubling, months 12-36 / 12-24 / 24-36 | 38.3 / 25.4 / 77.2 months |
| routes month 0 / 6 / 12 / 24 / 36 / 48 / 60 | 643 / 2,723 / 4,317 / 5,987 / 6,668 / 7,160 / 7,602 |
| peak routes and month (to month 1,199) | 12,150 at month 339 |
| comparables' early doubling, median (range) | 12.84 (5.8 to 22.3) months |
| monthly churn that matches the comparables | 0.409 |
| routes at month 60 / peak at that churn | 55,966 / 2,808,741 |
| daily active people, doubling (95% CI) | 0.83 months (0.58 to 1.50), 14 days |
| loop gain vs breakage at month 60 | 2.9% vs 3.4% a month |

| network | early doubling (months) | late doubling (months) | source |
|---|---|---|---|
| npm packages | 7.6 | 32.8 | modulecounts CSV, web.archive.org/web/20210814222542/http://www.modulecounts.com/modulecounts.csv and the 20241218135359 snapshot |
| PyPI projects | 22.3 | 40.6 | modulecounts CSV (as above); pypi.org Wayback 20210101135103; live pypi.org 2026-10-26 |
| English Wikipedia articles | 11.2 | 289.9 | meta.wikimedia.org/wiki/Milestones; en.wikipedia.org/wiki/Wikipedia:Size_of_Wikipedia |
| OpenStreetMap nodes | 14.5 | 99.2 | blackadder.dev.openstreetmap.org/OSMStats/osmstats20250708.csv (linked from wiki.openstreetmap.org/wiki/Stats) |
| Hugging Face models | 5.8 | 16.2 | arXiv 2402.05160; web.archive.org/web/20240102004951/https://huggingface.co/models, .../20250601101536/..., .../20260601125936/... |
| ProgrammableWeb APIs | 16.9 | 32.3 | techcrunch.com/2008/11/03/let-a-thousand-web-apis-blossom; techcrunch.com/?p=495650; apinf-documentation.readthedocs.io (secondary) |
| OpenStreetMap users (reference, not in the median) | 5.7 | - | same CSV |

| scenario | month | sites | routes | agents | paid use / month | coverage of calls | routes shared by agents | routes added by contributors | routes broken |
|---|---|---|---|---|---|---|---|---|---|
| measured couplings | 0 | 512 | 643 | 240 | $7.24 | 5.8% | 54 | 380 | 0 |
| measured couplings | 6 | 2,168 | 2,723 | 338 | $35.61 | 20.3% | 75 | 209 | 0 |
| measured couplings | 12 | 3,437 | 4,317 | 549 | $60.34 | 22.3% | 123 | 128 | 23 |
| measured couplings | 24 | 4,766 | 5,987 | 787 | $68.90 | 23.8% | 176 | 74 | 175 |
| measured couplings | 36 | 5,309 | 6,668 | 880 | $74.62 | 24.2% | 197 | 66 | 218 |
| measured couplings | 48 | 5,701 | 7,160 | 944 | $80.02 | 24.6% | 211 | 68 | 241 |
| measured couplings | 60 | 6,052 | 7,602 | 1,001 | $85.14 | 24.8% | 224 | 71 | 259 |
| measured couplings | 120 | 7,486 | 9,402 | 1,233 | $106.52 | 25.7% | 276 | 83 | 334 |
| measured couplings | 240 | 9,129 | 11,467 | 1,500 | $131.49 | 26.6% | 335 | 96 | 421 |
| measured couplings | 1199 | 7,883 | 9,901 | 1,301 | $110.57 | 26.0% | 291 | 77 | 367 |
| comparable rate (churn 0.41) | 0 | 512 | 643 | 240 | $7.24 | 5.8% | 54 | 380 | 0 |
| comparable rate (churn 0.41) | 6 | 2,355 | 2,958 | 674 | $72.39 | 20.7% | 151 | 227 | 0 |
| comparable rate (churn 0.41) | 12 | 4,335 | 5,445 | 1,347 | $160.89 | 23.4% | 301 | 184 | 9 |
| comparable rate (churn 0.41) | 24 | 9,189 | 11,541 | 3,051 | $313.19 | 26.6% | 682 | 196 | 300 |
| comparable rate (churn 0.41) | 36 | 15,829 | 19,881 | 5,301 | $559.39 | 29.1% | 1,185 | 288 | 602 |
| comparable rate (churn 0.41) | 48 | 26,357 | 33,104 | 8,773 | $998.92 | 31.5% | 1,961 | 492 | 1,008 |
| comparable rate (churn 0.41) | 60 | 44,559 | 55,966 | 14,626 | $1,850 | 34.0% | 3,268 | 935 | 1,597 |
| comparable rate (churn 0.41) | 120 | 809,787 | 1,017,092 | 218,505 | $39,453 | 50.7% | 48,656 | 14,972 | 32,037 |
| comparable rate (churn 0.41) | 240 | 2,213,137 | 2,779,700 | 446,729 | $77,359 | 57.6% | 98,829 | 17,037 | 117,437 |
| comparable rate (churn 0.41) | 1199 | 1,773,767 | 2,227,851 | 393,089 | $64,266 | 56.0% | 87,140 | 10,715 | 97,856 |

| scenario | loop doubling near month 0 (months) | doubling, months 12-36 | routes month 60 | peak routes (to month 1,199) | routes month 1,199 | share of the ceiling at month 1,199 |
|---|---|---|---|---|---|---|
| measured (defaults) | 24.1 | 38.3 | 7,602 | 12,150 | 9,901 | 0.004% |
| churn 0.60 (month-1 retention 40%) | 15.6 | 20.5 | 17,648 | 527,187 | 527,187 | 0.194% |
| churn 0.41 (comparables' median) | 10.5 | 12.8 | 55,966 | 2,808,741 | 2,227,851 | 0.819% |
| churn 0.20 | 5.0 | 6.8 | 834,300 | 6,210,932 | 4,032,305 | 1.482% |
| discovery elasticity 0.3 (n log n-like) | 80.4 | no growth | 2,069 | 3,219 | 1,941 | 0.001% |
| route breakage 1% / month | 24.1 | 19.3 | 19,735 | 31,212,013 | 30,952,710 | 11.372% |
| route breakage 20% / month | 24.1 | no growth | 1,915 | 4,586 | 1,615 | 0.001% |
| agent market 10M | 24.1 | 38.2 | 7,610 | 12,228 | 9,946 | 0.004% |
| ceiling 33.9M sites (Common Crawl) | 24.1 | 32.9 | 8,686 | 17,798 | 12,570 | 0.030% |
| churn 0.20, breakage 1%, market 10M | 5.0 | 6.4 | 1,173,833 | 128,683,840 | 128,449,386 | 47.194% |
| old logistic curve, half the web in month 24 | - | 2.6 | 272,175,199 | 272,175,200 | 272,175,200 | 100.000% |
| old logistic curve, half the web in month 120 | - | 6.4 | 417,722 | 272,175,200 | 272,175,200 | 100.000% |
| old logistic curve, half the web in month 600 | - | 32.1 | 2,349 | 272,174,543 | 272,174,543 | 100.000% |

**Verdict at defaults: breaks at measured couplings: routes double every 38.3 months (months 12-36), against 12.84 for comparable networks; matching them needs month-1 retention near 59% (measured 8%).**

**Status: UNDECIDED.** `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): breaks below 128, holds above; `flywheel.speed` (unmeasured, default 1, measure): breaks below 1.75, holds above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 1.15, holds above.

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.

Settle it first: measure `flywheel.web_zipf_s`.
Source: Lewis 26 Oct 2026; prod telemetry; Bass 1969; Rochet-Tirole 2003; Parker-Van Alstyne 2005; Briscoe-Odlyzko-Tilly 2006; comparables in calc/growth.py

### G2. Per-seat fee as the map grows: attack cost / prize from month 0 to the ceiling, both regimes

**History.** per-seat fee, seats removed by spec §51.

**Question.** With the least per-seat fee (ceil(1.5 x rebuild / 3) less gas, proven least and tight) added to the ring attack, does an attacker's cost to read half the map stay at least 1.5x half its rebuild value at every month from 0 to the ceiling, scripted and model-driven, as the two-sided model grows the map?

**Assumptions.**
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- Map path: G1's two-sided model (measured couplings), and the same at the comparables' growth rate (churn set so routes double every 12.85 months); the ceiling row is the indexable web.
- Attack cost = positions for 50% of routes (R2: registrations plus kept seat records) + per-seat fees on the R/2 routes read: t x (fee + gas) each, fee = ceil(1.5 x rebuild / t) micro-dollars less gas, floor 0 (formal/UnbDesign.lean minFee_meets, minFee_least, branch analysis/design-variables-2026-10-26; the attacker pays for at least t seats per route, UnbSeats.attack_cost_ge_three_fees). Opt-in seats: the worst case for the defender; all-or-nothing seats would charge the attacker more.
- Prize = half the map's rebuild value, 0.5 x R x measured rebuild per route.
- Honest fee bill = 5 seats x (fee + gas) x key versions a month (routes shared + added + broken); compared with the holders' share of paid use. Who receives the fee is not set in the design note.

**Metric.** min over months 0..1,199, the ceiling and both rebuild regimes of (attack cost / half the map's rebuild value). **Pass threshold:** >= 1.5 (CoC/PfC margin).

**Result.** Yes, with the fee. Fees alone give attack cost / prize = t x (fee + gas) / rebuild = 105.9x scripted (fee $0.000: gas $0.006 a seat already exceeds 1.5 x $0.00017 / 3) and 1.5x model-driven (fee $0.057 + $0.006 gas = $0.063 a seat), at every map size, because the fee is charged per route read and the prize is per route. Registrations add a little on top, most at month 0. Lowest ratio over months 0-1,199 and the ceiling: measured couplings, scripted: 105.9x; measured couplings, model: 1.5x; comparable rate (churn 0.41), scripted: 105.9x; comparable rate (churn 0.41), model: 1.5x. Without the fee (Draft 51) the lowest is 0.043x scripted and 5.8e-05x model-driven: the model-driven map is unprotected from month 0. The fee is not free for honest holders: every seat pays it too, 5 seats per key version (new, shared and relearned routes). At month 60 that bill is $174.48 a month model-driven ($16.62 scripted, gas only) against the holders' 5% share of paid use, $4.26; at the comparables' growth rate $1,827 against $92.51. The security bound holds; who funds the honest side of it (the design note's 5% upkeep share, or paying the fee to the other holders) is open and decides whether the fee can be adopted.

| number | value |
|---|---|
| per-seat fee, scripted / model-driven | $0.000 / $0.057 (+ $0.006 gas) |
| fee-only attack cost / prize, scripted / model-driven | 105.9x / 1.5x |
| lowest ratio, measured couplings, scripted | 105.9x |
| lowest ratio, measured couplings, model | 1.5x |
| lowest ratio, comparable rate (churn 0.41), scripted | 105.9x |
| lowest ratio, comparable rate (churn 0.41), model | 1.5x |
| lowest ratio without the fee (Draft 51), scripted / model-driven | 0.043x / 5.8e-05x |
| honest fee bill at month 60, model-driven / scripted, vs holders' share of paid use | $174.48 / $16.62 vs $4.26 a month |

**measured couplings, scripted rebuild (fee $0.000 + gas $0.006 per seat)**

| when | sites | routes R | agents | paid use / month | honest positions N | k = 5R/N | prize (half the map) | attack cost | ratio | honest fee bill / month vs holders' share of paid use |
|---|---|---|---|---|---|---|---|---|---|---|
| month 0 | 512 | 643 | 240 | $7.24 | 200 | 16 | $0.05 | $7.32 | 134x | $13.01 vs $0.36 |
| month 6 | 2,168 | 2,723 | 338 | $35.61 | 412 | 33 | $0.23 | $27.65 | 119x | $8.52 vs $1.78 |
| month 12 | 3,437 | 4,317 | 549 | $60.34 | 518 | 42 | $0.37 | $42.81 | 117x | $8.23 vs $3.02 |
| month 24 | 4,766 | 5,987 | 787 | $68.90 | 610 | 49 | $0.51 | $58.54 | 115x | $12.74 vs $3.44 |
| month 36 | 5,309 | 6,668 | 880 | $74.62 | 644 | 52 | $0.57 | $64.93 | 115x | $14.44 vs $3.73 |
| month 48 | 5,701 | 7,160 | 944 | $80.02 | 667 | 54 | $0.61 | $69.54 | 114x | $15.59 vs $4.00 |
| month 60 | 6,052 | 7,602 | 1,001 | $85.14 | 688 | 55 | $0.65 | $73.67 | 114x | $16.62 vs $4.26 |
| ceiling | 216,700,000 | 272,175,200 | not reached by month 1,199 | not reached by month 1,199 | 130,114 | 10,459 | $23,135 | $2,450,571 | 106x | not reached by month 1,199 |

**measured couplings, model rebuild (fee $0.057 + gas $0.006 per seat)**

| when | sites | routes R | agents | paid use / month | honest positions N | k = 5R/N | prize (half the map) | attack cost | ratio | honest fee bill / month vs holders' share of paid use |
|---|---|---|---|---|---|---|---|---|---|---|
| month 0 | 512 | 643 | 240 | $7.24 | 200 | 16 | $40.51 | $62.30 | 1.54x | $136.60 vs $0.36 |
| month 6 | 2,168 | 2,723 | 338 | $35.61 | 412 | 33 | $171.52 | $260.43 | 1.52x | $89.46 vs $1.78 |
| month 12 | 3,437 | 4,317 | 549 | $60.34 | 518 | 42 | $271.98 | $411.94 | 1.51x | $86.38 vs $3.02 |
| month 24 | 4,766 | 5,987 | 787 | $68.90 | 610 | 49 | $377.15 | $570.39 | 1.51x | $133.78 vs $3.44 |
| month 36 | 5,309 | 6,668 | 880 | $74.62 | 644 | 52 | $420.09 | $635.05 | 1.51x | $151.60 vs $3.73 |
| month 48 | 5,701 | 7,160 | 944 | $80.02 | 667 | 54 | $451.10 | $681.75 | 1.51x | $163.74 vs $4.00 |
| month 60 | 6,052 | 7,602 | 1,001 | $85.14 | 688 | 55 | $478.89 | $723.60 | 1.51x | $174.48 vs $4.26 |
| ceiling | 216,700,000 | 272,175,200 | not reached by month 1,199 | not reached by month 1,199 | 130,114 | 10,459 | $17,147,038 | $25,721,551 | 1.5x | not reached by month 1,199 |

**comparable rate (churn 0.41), scripted rebuild (fee $0.000 + gas $0.006 per seat)**

| when | sites | routes R | agents | paid use / month | honest positions N | k = 5R/N | prize (half the map) | attack cost | ratio | honest fee bill / month vs holders' share of paid use |
|---|---|---|---|---|---|---|---|---|---|---|
| month 0 | 512 | 643 | 240 | $7.24 | 200 | 16 | $0.05 | $7.32 | 134x | $13.01 vs $0.36 |
| month 6 | 2,355 | 2,958 | 674 | $72.39 | 429 | 34 | $0.25 | $29.90 | 119x | $11.32 vs $3.62 |
| month 12 | 4,335 | 5,445 | 1,347 | $160.89 | 582 | 47 | $0.46 | $53.45 | 115x | $14.85 vs $8.04 |
| month 24 | 9,189 | 11,541 | 3,051 | $313.19 | 847 | 68 | $0.98 | $110.35 | 112x | $35.33 vs $15.66 |
| month 36 | 15,829 | 19,881 | 5,301 | $559.39 | 1,112 | 89 | $1.69 | $187.43 | 111x | $62.24 vs $27.97 |
| month 48 | 26,357 | 33,104 | 8,773 | $998.92 | 1,435 | 115 | $2.81 | $308.91 | 110x | $103.82 vs $49.95 |
| month 60 | 44,559 | 55,966 | 14,626 | $1,850 | 1,866 | 150 | $4.76 | $517.95 | 109x | $174.02 vs $92.51 |
| ceiling | 216,700,000 | 272,175,200 | not reached by month 1,199 | not reached by month 1,199 | 130,114 | 10,459 | $23,135 | $2,450,571 | 106x | not reached by month 1,199 |

**comparable rate (churn 0.41), model rebuild (fee $0.057 + gas $0.006 per seat)**

| when | sites | routes R | agents | paid use / month | honest positions N | k = 5R/N | prize (half the map) | attack cost | ratio | honest fee bill / month vs holders' share of paid use |
|---|---|---|---|---|---|---|---|---|---|---|
| month 0 | 512 | 643 | 240 | $7.24 | 200 | 16 | $40.51 | $62.30 | 1.54x | $136.60 vs $0.36 |
| month 6 | 2,355 | 2,958 | 674 | $72.39 | 429 | 34 | $186.36 | $282.81 | 1.52x | $118.90 vs $3.62 |
| month 12 | 4,335 | 5,445 | 1,347 | $160.89 | 582 | 47 | $343.00 | $518.96 | 1.51x | $155.95 vs $8.04 |
| month 24 | 9,189 | 11,541 | 3,051 | $313.19 | 847 | 68 | $727.11 | $1,097 | 1.51x | $371.00 vs $15.66 |
| month 36 | 15,829 | 19,881 | 5,301 | $559.39 | 1,112 | 89 | $1,252 | $1,887 | 1.51x | $653.54 vs $27.97 |
| month 48 | 26,357 | 33,104 | 8,773 | $998.92 | 1,435 | 115 | $2,086 | $3,139 | 1.51x | $1,090 vs $49.95 |
| month 60 | 44,559 | 55,966 | 14,626 | $1,850 | 1,866 | 150 | $3,526 | $5,303 | 1.5x | $1,827 vs $92.51 |
| ceiling | 216,700,000 | 272,175,200 | not reached by month 1,199 | not reached by month 1,199 | 130,114 | 10,459 | $17,147,038 | $25,721,551 | 1.5x | not reached by month 1,199 |

**Verdict at defaults: holds at every map size: lowest attack cost / prize 1.5x over months 0-1,199 and the ceiling, both regimes, measured and comparable growth (per-seat fee least).**

**Status: UNDECIDED.** `seats.fee_rule` (unmeasured, default least, decide): breaks at none.

Unmeasured inputs it reads (180 swept): `identity.capital_apr`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_model_usd`, `seats.fee_rule`, `seats.holder_growth`, `seats.honest_seats`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis 26 Oct 2026; notes/design-variables.md §6.1 and formal/UnbDesign.lean (design-variables branch)

## Lewis's questions, 26 Oct

### Q1. Does a native token secure anything a USDC bond does not?

**Question.** For each attack a bond is meant to stop, what does the attacker pay with the bond in USDC vs UNB, at today's price and after an 80% fall?

**Assumptions.**
- `attack.p_detect` = 0.5 (assumption: chance fraud is proven and the bond burned)
- `attack.attack_price_impact` = 0.1 (assumption: a public attack knocks 10% off UNB)
- `attack.route_income_usd` = 300 (assumption: red team S6 example entry, $300 a month)
- `attack.fraud_gain_months` = 1.0 (assumption: a fraud takes one month of the route's income)
- `attack.p_detect_seat` = 0.0 (§9: only provable fraud burns a pledge; reading or withholding through a seat is not provable fraud)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `seats.seat_bond_usd` = 10.0 (assumption: Lewis 26 Oct 'bought, locked UNB for key-share seats'; no amount set)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- A UNB bond posted before a crash is worth 20% until it refills from the withheld half (S6).
- An unhedged attacker also loses `attack_price_impact` on any UNB it still holds when the attack is public; with a lending market it can short and gain that instead.

**Metric.** attacker expected cost with a UNB bond after -80%, divided by the same with USDC (fraud row). **Pass threshold:** > 1 means UNB secures more.

**Result.** No. The only attack a bond can punish is provable fraud, and there the UNB bond costs the attacker $165.00 against $150.00 in USDC today (the extra is the attacker's own loss on the price drop its attack causes), $135.00 if it can short UNB, and $33.00 after an 80% fall (22% of USDC). Seat capture, withholding, self-payment and Sybil deposits burn nothing in either unit, so the unit does not matter there. A native token adds price risk to every honest bonder and secures less exactly when the price is low.

| number | value |
|---|---|
| UNB/USDC cost after -80% | 22% |
| UNB/USDC cost today, unhedged | 110% |
| UNB/USDC cost today, hedged | 90% |

| attack | bond | attacker gain | USDC | UNB today | UNB hedged | UNB after -80% | note |
|---|---|---|---|---|---|---|---|
| Fraud on a paid listing (credential in body, conflicting bodies) | $300.00 | $300.00 | $150.00 | $165.00 | $135.00 | $33.00 |  |
| Seat capture, bond variant (200 seats) | $2,000 | - | $16.67 | $216.67 | $-183.33 | $56.67 | not provable fraud, so nothing burns; cost is carry |
| Withholding as a holder | $0.10 | - | $0.00 | $0.01 | $-0.01 | $0.002 | breakage is not fraud (§9) |
| Self-payment on own route, site, holders | $0.00 | - | $0.00 | $0.00 | $0.00 | $0.00 | loss 0 (A16, wash_own_everything) |
| Sybil identity ($5 deposit) | $5.00 | - | $0.04 | $0.54 | $-0.46 | $0.14 | refundable; carry only |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** no single input flips it; all 2 dependent inputs at their worst ends together flip it to holds.

Unmeasured inputs it reads (180 swept): `attack.attack_price_impact`, `attack.p_detect`.

Settle it first: measure `attack.p_detect`.
Source: chat 26 Oct

### Q2. 'A token creates value out of nothing': how much can issuance fund before revenue?

**Question.** With issuance, how many dollars can earners be paid before paid demand exists, and how long until paid demand must arrive before holders' selling outruns it? Helium-style failure vs success.

**Assumptions.**
- `issuance.monthly0_unb` = 10000000 (assumption: 1% of supply a month at start (alternative schedule only))
- `issuance.decay` = 0.95 (assumption: monthly decay (alternative schedule only))
- `issuance.cap_unb` = 200000000 (assumption: 20% of supply (alternative schedule only))
- `issuance.seller_share` = 0.8 (assumption: earners sell 80% of issuance)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.unit` = usdc (spec §41 (27 Oct 2026), Draft 57: prices in dollars, paid in USDC; only the burn share, bond buys, onboarding sales and cash-outs cross the pool (alternatives unb, usd_quoted))
- Issuance is sold into the one UNB/USDC pool; nobody else brings dollars except paid demand. With fees.unit = usdc (spec §41) only the burn share of paid demand buys UNB.
- Draft 51's constitution forbids minting after launch (§7); this tests the proposal, not the paper.

**Metric.** lowest price in 36 months as a multiple of launch. **Pass threshold:** >= 0.2 (no 80% fall).

**Result.** Issuance moves dollars, it does not make them. Over 36 months sellers of new UNB raise $58,769, and that can never exceed the pool's USDC plus what buyers bring ($132,272): it is paid by the LP and by later buyers. In the Helium-style case (demand stays at $200.00/month) the price ends at 0.19x launch. With the default schedule, paid demand must start growing by month 20 or the price falls 80% before it arrives.

| number | value |
|---|---|
| deadline month for demand | 20 |
| raised by issuance | $58,769 |
| Helium-style final price | 0.19x |

| case | $ paid to issuance sellers | ceiling: pool USDC + buyers' $ | UNB minted | lowest price | price at 36 mo |
|---|---|---|---|---|---|
| default | $58,769 | $130,981 | 168M | 0.25x | 0.52x |
| Helium-style: demand stays at start | $56,521 | $100,346 | 168M | 0.19x | 0.19x |
| success: $2k/mo from month 3, +25%/mo | $191,828 | $705,461 | 168M | 0.35x | 26.38x |
| Draft 51: no issuance | $0.00 | $130,981 | 0M | 1.00x | 1.72x |

**Verdict at defaults: depends on paid demand arriving by month 20.**

**Status: UNDECIDED.** `demand.arrival_month` (unmeasured, default 6, measure): holds below 21, breaks above; `demand.growth_month` (unmeasured, default 0.25, measure): breaks below 0.0906, holds above; `issuance.decay` (unmeasured, default 0.95, decide): holds below 0.969, breaks above; `issuance.monthly0_unb` (unmeasured, default 10,000,000, decide): holds below 12,226,323, breaks above; `issuance.seller_share` (unmeasured, default 0.8, measure): holds below 0.978, breaks above; `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 80,247, holds above.

Unmeasured inputs it reads (180 swept): `demand.arrival_month`, `demand.growth_month`, `demand.start_usd_month`, `issuance.cap_unb`, `issuance.decay`, `issuance.monthly0_unb`, `issuance.seller_share`, `pool.depth_usd`.

Settle it first: decide `issuance.decay`.
Source: chat 26 Oct

### Q3. Can locked, issued starter grants secure early routes?

**History.** starter grants; no onboarding UNB since spec §70.1 and §76.

**Question.** Locked starter grants as day-1 bonds: attack cost and gain on never-paid routes, and grant farming by Sybils with and without a record requirement.

**Assumptions.**
- `attack.never_paid_gain_usd` = 20 (assumption: what fraud on a never-paid route is worth to its author)
- `attack.p_detect` = 0.5 (assumption: chance fraud is proven and the bond burned)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `identity.personhood_usd` = 5.0 (assumption: grey-market price of one verified person)
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `identity.sponsor_budget_day` = 50.0 (Annex B)
- A grant deters fraud only through what the attacker loses if it burns: its value when it would unlock. A grant that never unlocks deters nothing.
- A grant is farmed when its unlock value exceeds the cost of one more identity.

**Metric.** width of the grant window [deter, farm-proof] in dollars. **Pass threshold:** > 0 (some grant both deters and is not farmed).

**Result.** No. To deter a $20.00 fraud on a never-paid route the grant must be worth at least $40.00 when it unlocks; any grant worth more than one extra identity is farmed. An identity with a record costs $0.04 when the record is self-paid (own routes, own 3 domains, own holders lose nothing, A16) and $0.24 when paid to others; only personhood ($5.04) leaves a window. A grant that never unlocks costs the attacker nothing to burn, so it secures nothing.

| number | value |
|---|---|
| grant to deter | $40.00 |
| id cost, self-paid record | $0.04 |

| identity rule | cost of one more id | grant needed to deter | window exists | farm income at deter level, sponsored ids |
|---|---|---|---|---|
| none | $0.04 | $40.00 | no | $110,997/day |
| refund_self | $0.04 | $40.00 | no | $110,997/day |
| refund_paid | $0.24 | $40.00 | no | $110,441/day |
| personhood | $5.04 | $40.00 | no | $97,108/day |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (3 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `attack.never_paid_gain_usd`, `attack.p_detect`, `identity.capital_apr`.
Source: chat 26 Oct

### Q4. Bond = k x trailing 30-day UNB earnings, all in UNB

**History.** a sized bond; the bond is stake only since spec §85.

**Question.** Does a bond sized in UNB from trailing UNB earnings keep attack cost/gain above 1 across price paths, remove the S6 re-trigger, and lock more UNB in a crash when buyers are quoted in USD?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `pledge.withheld_share` = 0.5 (Annex B: 50% of each claim into a short pledge)
- `pledge.list_floor_usd` = 1.0 (Annex B P_list floor)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `attack.route_income_usd` = 300 (assumption: red team S6 example entry, $300 a month)
- `attack.fraud_gain_months` = 1.0 (assumption: a fraud takes one month of the route's income)
- Gain = one month of the route's income at current prices; ratio ignores detection odds (multiply by p_detect for expected cost).
- UNB-quoted fees are repriced to the price `reprice_days` ago (the paper's recovery mechanism).

**Metric.** lowest bond/gain ratio after a crash, proportional bond, contributors repricing. **Pass threshold:** >= 1.

**Result.** Only if contributors never reprice. With fees in UNB and no repricing the ratio never moves (1.00) and nothing is withheld (0 days). But the paper's answer to a crash is repricing, and once contributors restore their dollar income the trailing UNB earnings jump 5x, the bond is short again for 49 days at half pay, and bond/gain dips to 0.22 (dollar-anchored Draft 51: 60 days, 0.26). With USD-quoted buyers it is the same (49 days) and it is countercyclical in UNB: 5.0x the UNB is locked after the crash. k must be about 4.9 months of earnings (paper: 1) to keep the ratio above 1 through the crash, and a bigger k is short for longer.

| number | value |
|---|---|
| min ratio, proportional, repricing | 0.22 |
| days short, proportional, repricing | 49 |
| days short, Draft 51 rule | 60 |
| UNB locked after crash, USD quotes | 5.0x |

| price path | bond rule | fee quote | lowest bond/gain | days short (half withheld) | liquid pay, 60 days after move | UNB locked, end vs start |
|---|---|---|---|---|---|---|
| crash | usd_anchored | unb | 0.26 | 60 | 41% | 5.00x |
| crash | usd_anchored | usd_quoted | 0.22 | 49 | 60% | 5.00x |
| crash | unb_proportional | unb | 0.22 | 49 | 43% | 5.00x |
| crash | unb_proportional | usd_quoted | 0.22 | 49 | 60% | 5.00x |
| pump | usd_anchored | unb | 0.23 | 31 | 124% | 0.20x |
| pump | usd_anchored | usd_quoted | 1.00 | 0 | 100% | 0.20x |
| pump | unb_proportional | unb | 1.00 | 0 | 193% | 0.20x |
| pump | unb_proportional | usd_quoted | 1.00 | 0 | 100% | 0.20x |
| crash_recover | usd_anchored | unb | 0.23 | 91 | 41% | 1.00x |
| crash_recover | usd_anchored | usd_quoted | 0.22 | 49 | 60% | 1.00x |
| crash_recover | unb_proportional | unb | 0.22 | 49 | 43% | 1.00x |
| crash_recover | unb_proportional | usd_quoted | 0.22 | 49 | 60% | 1.00x |

**Verdict at defaults: depends on contributors not repricing (they will).**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `attack.fraud_gain_months`.
Source: chat 26 Oct

### Q5. 'If they attack, it gets harder as they drive UNB up'

**Question.** Cost to capture 3 of 5 key-share seats on 50% of routes when each seat needs a bond bought in the pool: pool depth $10k/$100k/$1M, fast vs slow, with and without lending, dump-then-buy, selling the bond back.

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.seat_bond_usd` = 10.0 (assumption: Lewis 26 Oct 'bought, locked UNB for key-share seats'; no amount set)
- `seats.target_route_share` = 0.5 (Lewis 26 Oct: 3 of 5 seats on 50% of routes)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `pool.twap_days` = 1.0 (assumption: TWAP window not set in paper)
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.max_borrow_share_of_pool` = 0.3 (assumption: lendable UNB as share of pool UNB)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- Seat bonds are dollar-pegged at the pool's TWAP (§9 converts every dollar anchor this way).
- Other holders sell into a rise and buy a dip, closing `revert_per_day` of the gap each day.
- Draft 51 itself has no seat bond: a seat needs a payer record, priced separately below.

**Metric.** capital to capture at launch depth ($10k), fast. **Pass threshold:** > $10,000 (Lewis's target).

**Result.** Only a little, and only if they rush. 200 seats at $10.00 cost $2,604 bought in one day from a $10k pool, $2,084 spread over 12 months (a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs $961.68 once the bond is sold back. With a lending market, dumping first then buying in the dip costs $94.00 (if others sell half as much into the dump). Reaching $10k at $10k depth needs a seat bond of about $24.49 with 200 honest seats, and then the honest seat-holders pay the same (about $10,000 for their 200 seats from that pool): a bond prices both sides alike. Draft 51's actual rule (a payer record per seat) costs $4.03 for all 200 seats when the record is self-paid, $41.53 if paid to others.

| number | value |
|---|---|
| seats needed | 200 |
| fast cost, $10k depth | $2,604 |
| net if sold back, $10k depth | $961.68 |
| bond per seat for $10k target | $24.49 |
| Draft 51 record seats, self-paid | $4.03 |

| pool depth / side | accumulation | capital paid | net cost if never proven and sold back | peak price |
|---|---|---|---|---|
| $10,000 | fast, 1 day | $2,604 | $961.68 | 1.51x |
| $10,000 | 1 month | $2,097 | $585.30 | 1.12x |
| $10,000 | 3 months | $2,088 | $522.16 | 1.04x |
| $10,000 | 12 months | $2,084 | $486.22 | 1.01x |
| $10,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $10,000 | dump then buy (borrowed) | $-89.64 | $94.00 | 0.86x |
| $100,000 | fast, 1 day | $2,126 | $239.08 | 1.04x |
| $100,000 | 1 month | $2,085 | $215.01 | 1.01x |
| $100,000 | 3 months | $2,084 | $206.21 | 1.00x |
| $100,000 | 12 months | $2,083 | $201.34 | 1.00x |
| $100,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $100,000 | dump then buy (borrowed) | $157.95 | $322.94 | 0.98x |
| $1,000,000 | fast, 1 day | $2,088 | $170.89 | 1.00x |
| $1,000,000 | 1 month | $2,083 | $168.62 | 1.00x |
| $1,000,000 | 3 months | $2,083 | $167.71 | 1.00x |
| $1,000,000 | 12 months | $2,083 | $167.20 | 1.00x |
| $1,000,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $1,000,000 | dump then buy (borrowed) | $193.63 | $357.13 | 1.00x |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `seats.honest_seats` (unmeasured, default 200, measure): breaks below 490, holds above; `seats.seat_bond_usd` (unmeasured, default 10, decide): breaks below 24.5, holds above.

Unmeasured inputs it reads (180 swept): `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `seats.honest_seats`.
Source: chat 26 Oct

### Q6. Cold start as the map grows: who earns what, and does any claim pay its gas?

**Question.** 1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01, on the map at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at the ceiling: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.

**Assumptions.**
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.holder_nodes` = 50 (assumption)
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf over R(t) routes, so the same demand spreads thinner as the map grows.
- The founder holds `founder_share` of the traffic; the other contributors split the rest equally.

**Metric.** share of routes whose monthly contributor income pays one claim (default agents and fee), on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** At the pilot (1,000 agents, $0.01 a fetch) the whole network takes $200.00 a month whatever the map's size: the founder $110.00, each other contributor $0.00, each holder node $0.20. On the month-0 map (643 routes) 100% of routes earn enough in a month to pay one $0.006 claim; on the month-60 map (7,602 routes, same demand) 18.0%: the same paid fetches spread over more routes. The map is not fixed: sites(t) grows from today's 512 registry hosts (month 0 only) toward the indexable web (216,700,000 sites, sourced range 33.9M to 1.49B) by the two-sided growth model fitted to prod telemetry (G1), or along the old logistic curve (`map.growth`). Routes R(t) = sites(t) x 1.256 routes per site (measured 1.137-1.59). At $0.0001 almost no route pays gas until 100,000 agents. Nobody but the founder earns a wage at any size tested below 100,000 agents at $0.01.

| number | value |
|---|---|
| network $/month | $200.00 |
| routes paying gas, month 0 | 100% |
| routes paying gas, month 60 | 18.0% |

| agents | fee | network $/mo | founder | each other contributor | each holder node | all sites (escrow) | top route, contributor | routes whose claim pays gas, month 0 | sites whose claim pays gas, month 0 |
|---|---|---|---|---|---|---|---|---|---|
| 1,000 | $0.0001 | $2.00 | $1.10 | $0.00 | $0.002 | $0.60 | $0.21 | 4% | 3% |
| 1,000 | $0.001 | $20.00 | $11.00 | $0.00 | $0.02 | $6.00 | $2.06 | 31% | 23% |
| 1,000 | $0.01 | $200.00 | $110.00 | $0.00 | $0.20 | $60.00 | $20.57 | 100% | 100% |
| 10,000 | $0.0001 | $20.00 | $11.00 | $0.00 | $0.02 | $6.00 | $2.06 | 31% | 23% |
| 10,000 | $0.001 | $200.00 | $110.00 | $0.00 | $0.20 | $60.00 | $20.57 | 100% | 100% |
| 10,000 | $0.01 | $2,000 | $1,100 | $0.00 | $2.00 | $600.00 | $205.73 | 100% | 100% |
| 100,000 | $0.0001 | $200.00 | $110.00 | $0.00 | $0.20 | $60.00 | $20.57 | 100% | 100% |
| 100,000 | $0.001 | $2,000 | $1,100 | $0.00 | $2.00 | $600.00 | $205.73 | 100% | 100% |
| 100,000 | $0.01 | $20,000 | $11,000 | $0.00 | $20.00 | $6,000 | $2,057 | 100% | 100% |

| agents (fee $0.01) | routes paying gas, month 0 (643 routes) | routes paying gas, month 6 (2,723 routes) | routes paying gas, month 12 (4,317 routes) | routes paying gas, month 24 (5,987 routes) | routes paying gas, month 36 (6,668 routes) | routes paying gas, month 48 (7,160 routes) | routes paying gas, month 60 (7,602 routes) | routes paying gas, ceiling (272,175,200 routes) |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 100.0% | 53.7% | 32.8% | 23.2% | 20.7% | 19.2% | 18.0% | 0.0% |
| 10,000 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |
| 100,000 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |

**Verdict at defaults: breaks (from month 7 as the map grows).**

**Status: UNDECIDED.** `flywheel.calls_full` (measured, default 58, measure): holds below 16.3, breaks above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): holds below 0.801, breaks above; `mapvalue.regime` (unmeasured, default scripted, measure): holds at model; `market.agents` (unmeasured, default 1,000, measure): breaks below 3,071, holds above; `market.routes_per_agent_month` (unmeasured, default 20, measure): breaks below 62, holds above; `market.zipf_s` (unmeasured, default 1.1, measure): holds below 0.795, breaks above.

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.routes_per_agent_month`, `market.zipf_s`.

Settle it first: measure `flywheel.web_zipf_s`.
Source: chat 26 Oct

### Q7. USDC settlement plus a contribution ledger and a token trigger, vs UNB now

**Question.** Settle in USDC, keep a contribution ledger, and launch the token only after $25k/month from 25 outside payers for 3 months; vs UNB now. Buyer dollar-cost volatility, earner pay after -80%, company revenue, trigger date.

**Assumptions.**
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Price paths: 200 seeded random walks with `vol_month` monthly volatility.
- Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case.

**Metric.** earner pay over 60 days after -80%, UNB now, as share of before. **Pass threshold:** < 80% (USDC wins: UNB now cannot match it).

**Result.** USDC wins on both user-facing numbers. Buyers' dollar cost per fetch varies by 64% (p90) with UNB-quoted fees and 0 in USDC; earners keep 41% of their pay in the 60 days after an 80% fall under UNB now vs 100% in USDC. UNB now earns the company only the pool fee ($3,050/mo at $25,000/mo paid); USDC earns $1,300/mo under split 55/30/5/5/5. From $200.00/mo growing 25%/mo the trigger is met in month 30.

| number | value |
|---|---|
| trigger month | 30 |
| earner pay after -80%, UNB now | 41% |

| design | buyer $ cost per fetch, p90 deviation | earner pay, 60 days after -80% | company protocol revenue at $25,000/mo paid |
|---|---|---|---|
| UNB now, UNB-quoted | 64.4% | 41% | $3,050/mo |
| UNB now, USD-quoted auto-swap | 4.0% | 60% | $3,050/mo |
| USDC + ledger | 0.0% | 100% | $1,300/mo |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `fees.reprice_days`.
Source: chat 26 Oct

## Red team S1-S8, reproduced and re-run

### S0. Do the red team's S1-S8 numbers reproduce?

**Question.** Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.

**Metric.** lines that differ. **Pass threshold:** 0.

**Result.** 117 lines recomputed, 0 differ from the recorded output (S2 uses the same seed 2026 and the same ring sampler; the rest are closed forms).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S1. Cold start, re-run at Draft 51's illustrative fee

**Question.** What does the network pay at pilot size now that the illustrative fee is $0.01 (Draft 50: $0.0001)?

**Assumptions.**
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** network $/month at the pilot. **Pass threshold:** no threshold in the paper; Draft 51 answers it with the hosted browser as the outer layer.

**Result.** $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. The fee change is a number in a paper, not demand: the same agents pay 100x more only if they still choose the route over the browser (A10). The retired $100k/month milestone would need 500,000 agents.

**Verdict at defaults: depends on agents accepting a 100x higher fee (A10).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.agents`, `market.routes_per_agent_month`.

Unmeasured inputs it reads (180 swept): `market.agents`, `market.routes_per_agent_month`.

Settle it first: measure `market.agents`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S2. Key-share seat capture under Draft 51 (seat needs a payer record)

**History.** key-share seats, removed by spec §51.

**Question.** With ring positions fixed at H(agentId) and a payer record per seat, what does taking 3 of 5 seats on most routes cost?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- A record's 20 paid lines on 3 sites can be paid to the attacker's own routes on its own 3 domains with its own holders, which loses nothing (A16, Lean wash_own_everything). Nothing in A23 or A25 excludes self-paid lines from a seat record.

**Metric.** cost of 1,000 seat identities with self-paid records. **Pass threshold:** > paper's $206.

**Result.** Draft 51 prices 1,000 seat identities at about $206 (20 real fees each). Self-paid records cost $10.14 for the same 1,000 ids (one unsponsored write each, a month of three domains, carry on a $0.20 call deposit), so S2 is back at its Draft 50 price. Records paid to others: $207.64. Capture shares are unchanged: positions are still uniform.

| honest seats | attacker ids | routes captured (S2) | cost, self-paid records | cost, records paid to others |
|---|---|---|---|---|
| 20 | 10 | 19% | $2.58 | $2.08 |
| 20 | 30 | 69% | $2.73 | $6.23 |
| 20 | 100 | 97% | $3.26 | $20.76 |
| 200 | 100 | 21% | $3.26 | $20.76 |
| 200 | 300 | 70% | $4.79 | $62.29 |
| 200 | 1,000 | 97% | $10.14 | $207.64 |
| 2,000 | 3,000 | 68% | $25.43 | $622.93 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `identity.capital_apr`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S3. Treasury unlock: faked milestone vs Draft 51 time vesting

**Question.** Can insiders still move the treasury's unlock by paying themselves?

**Assumptions.**
- `treasury.cliff_months` = 3 (spec §68 (29 Oct 2026): team and treasury tranche 1 unlock at month 3, tranche 2 at month 6; modelled as nothing before month 3 then linear to month 6 (exact from month 6; at months 3-5 between the step schedule's 130M and 230M))
- `treasury.linear_months` = 3 (spec §68 (29 Oct 2026): see treasury.cliff_months)
- `supply.treasury_share` = 0.23 (spec §68 (29 Oct 2026): Unbrowse's own locked lines, team 8% (locked 3 months) + treasury 5% (locked 3 months) + 10% (locked 6 months); modelled with treasury.cliff_months and linear_months)
- `supply.total_unb` = 1000000000 (§12 Table 14)

**Metric.** UNB unlocked by fake volume. **Pass threshold:** 0.

**Result.** Closed. Vesting reads only time (Lean `vest_ignores_volume`), so self-paid volume unlocks nothing. The $87 fake (S3) no longer buys anything.

| month | treasury vested (UNB) |
|---|---|
| 6 | 230M |
| 12 | 230M |
| 24 | 230M |
| 36 | 230M |
| 48 | 230M |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; Lean vest_ignores_volume (A24)

### S4. Bounties and treasury match (Draft 50; retired by spec §80, see D1)

**History.** the Draft 50 bounty match, replaced by spec §80 (D1).

**Question.** If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** attacker gain / cost, 100 bounties with $5 caps. **Pass threshold:** < 1.

**Result.** Yes, unchanged: 100 matched bounties with $5 caps cost $3.30 in gas and pay $500; the funder can still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 removed bounties from the rules; spec §80 (2 Nov 2026) replaced them with bounty stakes that pay nothing from a reserve or match, so this design is history (D1 checks the bounty rules).

**Verdict at defaults: breaks (retired design).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S5. Free-riding by fail-marking under the earned refund right

**History.** the earned refund right, replaced by the free-failure cap (spec §70.1), which decide.failed-fetch-always-free (12 Nov 2026) removed: no failed line is charged, counted or capped. Figures below describe the retired rule; under the current rule a payer that signs every fetch failed copies every body for nothing, unbounded on chain.

**Question.** Fresh ids now pay on fetch. Can a copier still take the map cheaply?

**Assumptions.**
- `refund51.max_fail_rate` = 0.25 (Annex B / A23)
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- The copier builds the refund right with self-paid lines (free, A16) and keeps padding with self-paid lines so its failure rate stays at 25% while every foreign line is marked failed.
- The map is R(t) routes (M1), not the red team's fixed 2,000; the result is shown at each checkpoint.

**Metric.** cost to copy the whole map (its largest size within 60 months) as a share of paying for it. **Pass threshold:** >= 75% (the paper's 25% bound).

**Result.** Fresh ids get nothing free now. But one id with a self-paid record copies all 7,602 bodies of the month-60 map for $3.85 instead of $76.02 (95% avoided), padding with 22,806 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.

| when | routes | copy cost by padding | paying for every body | avoided |
|---|---|---|---|---|
| month 0 | 643 | $0.34 | $6.43 | 94.7% |
| month 6 | 2,723 | $1.38 | $27.23 | 94.9% |
| month 12 | 4,317 | $2.19 | $43.17 | 94.9% |
| month 24 | 5,987 | $3.03 | $59.87 | 94.9% |
| month 36 | 6,668 | $3.39 | $66.68 | 94.9% |
| month 48 | 7,160 | $3.63 | $71.60 | 94.9% |
| month 60 | 7,602 | $3.85 | $76.02 | 94.9% |
| ceiling | 272,175,200 | $137,557 | $2,721,752 | 94.9% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (36 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `gas.lines_per_claim`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6. UNB falls 80%: pledge re-trigger under Draft 51

**History.** the pledge re-trigger; the bond is stake only since spec §85.

**Question.** Draft 51 kept the dollar-anchored scaled pledge. Does an 80% fall still put every entry short?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `pledge.withheld_share` = 0.5 (Annex B: 50% of each claim into a short pledge)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** contributor liquid pay in the 60 days after -80%, share of before. **Pass threshold:** >= 80%.

**Result.** Yes, unchanged from Draft 50: the requirement jumps 5x in UNB, the entry is short for 60 days and keeps 41% of its dollar pay over the next 60 days.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `fees.reprice_days`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6b. Unbonding sell wall, after a crash and after a pump

**Question.** Locked pledges release 30 epochs after they fall: what does that do to a thin pool?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))

**Metric.** further price fall from a crash exit wave at default depth. **Pass threshold:** < 25%.

**Result.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 452,488, holds above.

Unmeasured inputs it reads (180 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S7. Sell pressure from 100M UNB vesting over 6-12 months (Draft 51 sizes)

**Question.** Re-run S7 with 6 and 12 month vests (S7 used 9). A stress test of a block size, not a plan.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)

**Metric.** price after the vest, $100k depth, $2k/mo demand, 30% sold. **Pass threshold:** >= 0.8x.

**Result.** Vest length barely matters: what is sold is the same 100M UNB. At $2k/month of paid demand the price ends at 0.72x (12-month vest, 30% sold); at $50k/month it rises. Demand decides, not the vest.

| vest months | sold | paid demand/mo | price at end of vest |
|---|---|---|---|
| 6 | 30% | $2,000 | 0.66x |
| 6 | 30% | $50,000 | 3.16x |
| 6 | 70% | $2,000 | 0.38x |
| 6 | 70% | $50,000 | 1.73x |
| 9 | 30% | $2,000 | 0.69x |
| 9 | 30% | $50,000 | 4.90x |
| 9 | 70% | $2,000 | 0.41x |
| 9 | 70% | $50,000 | 2.63x |
| 12 | 30% | $2,000 | 0.72x |
| 12 | 30% | $50,000 | 6.80x |
| 12 | 70% | $2,000 | 0.43x |
| 12 | 70% | $50,000 | 3.56x |

**Verdict at defaults: depends on paid demand above ~$10k/month.**

**Status: FIRM depends.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; no such block is planned

### S8. Listing priority race under Draft 51

**Question.** Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** copier window when the contributor waits for the reserve root. **Pass threshold:** <= 1 hour.

**Result.** Mostly closed: posting its own root costs the contributor $0.006 from its first claim. A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration share outside gaps and no stake demotion, so a copy earns only on price.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### D1. Bounties: does self-dealing, stiffing or a failed route move UNB it shouldn't?

**Question.** Under spec §80 (adopted 2 Nov 2026), can a poster that builds its own bounty profit, can a poster keep its UNB by ignoring a builder, and does a failed route's stake stay conserved as it moves on?

**Assumptions.**
- `bounty.builder_share` = 0.5 (spec §80 item C, R8.9; owner 2 Nov 2026 (0.2 was the other option))
- `bounty.burn` = 0.05 (spec §80 item C, R8.9: share of the stake burned, taken from the builder's part; owner 2 Nov 2026)
- `bounty.platform` = 0.05 (spec §80 item C, R8.9: share of the stake to the platform, taken from the builder's part; owner 2 Nov 2026)
- `bounty.minimum_unb` = 1000 (spec §80 item A, R8.3: minimum bounty stake and posting unit; owner 2 Nov 2026)
- `bounty.respond_window_epochs` = 30 (spec §80 item E, R8.28: epochs to verify or decline a report; silence burns the whole stake; owner 2 Nov 2026)

**Metric.** self-dealer's UNB back per UNB staked, owning everything but the burn. **Pass threshold:** < 1.

**Result.** No. A poster that builds and verifies its own 20,000 UNB bounty gets back 18,000 UNB (90%); owning the platform too, 19,000 (95%): it always loses the burn, and no reserve, match or top-up pays it anything (Unb.bounty_self_dealing_loses). A poster that stays silent past 30 epochs loses all 20,000 UNB to the burn; a decline burns 0 (Unb.bounty_only_silence_burns), so the open weak point is a poster declining a working route for free, checked only by its public record of declines. After 4 releases on routes that each failed, 1,250 UNB is still staked for the poster and 1,875 has been burned; every release conserves the stake (Unb.bounty_rerelease_conserves).

| number | value |
|---|---|
| builder nets per release | 40% |
| self-dealer back | 90% |
| respond window | 30 epochs |

| builder share | stake | builder nets | burned | platform | left staked for the poster |
|---|---|---|---|---|---|
| 50% | 20,000 | 8,000 | 1,000 | 1,000 | 10,000 |
| 20% | 20,000 | 2,000 | 1,000 | 1,000 | 16,000 |

| release after k-1 failures | stake | builder nets | burned | platform | left |
|---|---|---|---|---|---|
| 1 | 20,000 | 8,000 | 1,000 | 1,000 | 10,000 |
| 2 | 10,000 | 4,000 | 500 | 500 | 5,000 |
| 3 | 5,000 | 2,000 | 250 | 250 | 2,500 |
| 4 | 2,500 | 1,000 | 125 | 125 | 1,250 |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: spec §80 (notes/unb-spec.md), protocol/spec/08-bounties.md R8.5, R8.9, R8.26 to R8.30; formal/UnbEconomy.lean §12

## Market Monte Carlo E1-E9, reproduced and re-run

### E0. Do E1-E9 reproduce?

**Question.** Run the vendored market Monte Carlo and compare each experiment's table with archive/sim/RESULTS.md.

**Metric.** experiments that differ. **Pass threshold:** 0.

**Result.** 9 of 9 experiments match the recorded tables exactly. Same seeds, same code.

| experiment | identical | first difference |
|---|---|---|
| e1 | True | - |
| e2 | True | - |
| e3 | True | - |
| e4 | True | - |
| e5 | True | - |
| e6 | True | - |
| e7 | True | - |
| e8 | True | - |
| e9 | True | - |

**Verdict at defaults: holds.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E1. Selection and breakage under Draft 51 (exploration only on gaps, verified complaints)

**Question.** Does reputation still pick the best route and drop a broken one within an epoch with eps = 0 outside gaps and failure reports counted only from verified persons?

**Assumptions.**
- 30% of honest payers verified; delta 0.5; six entries 97/93/90/85/75/60%.

**Metric.** hours until a broken popular entry loses 90% of its picks (worst of 12). **Pass threshold:** <= 24 (pilot gate).

**Result.** Yes. 99% of picks go to the best entry (E1 as written: 96%); the broken entry drops in a median 4 h, worst 8 h.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads: none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E3. Fake failures to sink a competitor, under Draft 51

**History.** reputation from failure reports; no ratings since spec §78.

**Question.** With verified complaints only, and failed lines paying the holders' 10% (refund right) or the full fee (fresh wallets), what can a rival still gain?

**Assumptions.**
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `identity.personhood_usd` = 5.0 (assumption: grey-market price of one verified person)
- Attacker owns the 93% entry; v = 30% of honest payers verified; 6 seeds x 10 days.

**Metric.** colluders' net gain per colluder per day, in fees. **Pass threshold:** <= 0.

**Result.** Unverified failures no longer move picks, and from fresh wallets they pay the victim. Verified colluders still work: 20 of them net 993 fees a day, 50 per colluder ($0.50 a day at $0.01); a $5.00 personhood pays back in 10 days.

| unverified failures/day | verified colluders | attacker wallets | best entry's picks | attacker gain (fees/day) | attack cost (fees/day) | net | victim's change |
|---|---|---|---|---|---|---|---|
| 2,400 | 0 | record | 97% | -9 | 240.0 | -249 | 2 |
| 2,400 | 0 | fresh | 97% | -9 | 2,400.0 | -2,409 | 1,442 |
| 0 | 10 | record | 65% | 384 | 1.0 | 383 | -418 |
| 0 | 20 | record | 9% | 995 | 2.0 | 993 | -1,211 |
| 0 | 40 | record | 0% | 1,180 | 4.0 | 1,176 | -1,340 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (1 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E4. Payers marking uses failed, under the earned refund right

**History.** the earned refund right, replaced by the free-failure cap (spec §70.1), which decide.failed-fetch-always-free (12 Nov 2026) removed: no failed line is charged, counted or capped. Figures below describe the retired rule; under the current rule a payer that signs every fetch failed copies every body for nothing, unbounded on chain.

**Question.** How many honest payers lose the right, and what can a cheater avoid?

**Assumptions.**
- `refund51.max_fail_rate` = 0.25 (Annex B / A23)
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))

**Metric.** share of fees a payer with the right can avoid. **Pass threshold:** <= 25% (Lean bound, A23).

**Result.** Fresh wallets get nothing free. Honest payers losing the right: 2.7% at 20 lines, 2.0% at 50, 1.0% at 500. Shading just under 25% avoids 18% (paper: about 17%). Padding with free self-paid lines avoids 95% of what it owes others: the bound holds on its own lines, not on others'.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md; Lean refund_avoidance_bounded

### E5. Withholding holders under Draft 51 (moved off the ring)

**History.** withholding holders, removed by spec §51.

**Question.** Does stepping withholders off the ring keep routes alive, and what does re-entry cost a seat attacker?

**Assumptions.**
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `seats.evict_max_epochs` = 32 (Annex B withholding holders)

**Metric.** routes dead on day 30, 30% withholding, EVICT rule. **Pass threshold:** 0%.

**Result.** Yes in simulation: the EVICT rows of E5 (the Draft 51 rule) keep 100% of routes alive even with 30% withholding or a targeted 3-of-5. A withholder is out for 1, 2, 4 up to 32 epochs; an attacker re-enters with fresh recorded ids (new random positions) for about $0.14 per 3 seats when records are self-paid, so eviction slows a seat attacker but does not price it out. E5 used true serve rates; the rule uses receipts, which a 3-withholder set does not produce (stated in RESULTS.md).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md (EVICT rows = Draft 51 rule)

### E6. Holding economics by split

**Question.** With no cost floor, which routes attract holders under each split?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))

**Metric.** fetches covered by holders at holder cost 0.01 fee units per route-day. **Pass threshold:** >= 90%.

**Result.** Under 60/30/10, 99% of fetches have holders at 0.01 fee units per route-day (E6). Under 60/30/5/5 or 60/35/5 the holder share is zero, so no route attracts a holder and threshold keys have nobody to hold them: those splits need a different holding design. Current split 55/30/5/5/5: 96%.

| split | holder cost / route-day (fee units) | routes held | fetches covered |
|---|---|---|---|
| 60/30/10 | 0.001 | 100% | 100% |
| 60/30/10 | 0.01 | 77% | 99% |
| 60/30/10 | 0.1 | 13% | 89% |
| 60/30/10 | 1.0 | 2% | 77% |
| 60/30/5/5 | 0.001 | 0% | 0% |
| 60/30/5/5 | 0.01 | 0% | 0% |
| 60/30/5/5 | 0.1 | 0% | 0% |
| 60/30/5/5 | 1.0 | 0% | 0% |
| 60/35/5 | 0.001 | 0% | 0% |
| 60/35/5 | 0.01 | 0% | 0% |
| 60/35/5 | 0.1 | 0% | 0% |
| 60/35/5 | 1.0 | 0% | 0% |
| 55/30/5/5/5 | 0.001 | 100% | 100% |
| 55/30/5/5/5 | 0.01 | 52% | 96% |
| 55/30/5/5/5 | 0.1 | 7% | 86% |
| 55/30/5/5/5 | 1.0 | 1% | 73% |
| 60/30/5/5+5h | 0.001 | 100% | 100% |
| 60/30/5/5+5h | 0.01 | 50% | 96% |
| 60/30/5/5+5h | 0.1 | 7% | 85% |
| 60/30/5/5+5h | 1.0 | 1% | 72% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E7. Trial-credit farming with the $5 deposit

**History.** trial credits, removed by spec §70.1 and §76.

**Question.** Does the $5 eligibility deposit stop a farmer crowding out newcomers?

**Assumptions.**
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)

**Metric.** farmer net per day at 1,000 ids/day. **Pass threshold:** <= 0.

**Result.** No. The deposit is refundable, so it costs the farmer only carry: $2.74 a day on $10,000 locked. It still nets $9.43 a day and only 18% of honest newcomers get credits.

| farmer ids/day | honest newcomers served | farmer collects | write cost | capital locked | carry/day | net/day |
|---|---|---|---|---|---|---|
| 0 | 100% | $0.00 | $0.00 | $0.00 | $0.00 | $0.00 |
| 50 | 100% | $5.00 | $0.30 | $500.00 | $0.14 | $4.56 |
| 200 | 67% | $13.25 | $1.20 | $2,000 | $0.55 | $11.50 |
| 1000 | 18% | $18.17 | $6.00 | $10,000 | $2.74 | $9.43 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `identity.capital_apr`.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E9. Review farm price at Draft 51's fee

**History.** review farms; no ratings since spec §78.

**Question.** What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)

**Assumptions.**
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))

**Metric.** fees per colluder per day (E9 range). **Pass threshold:** paper says about 30.

**Result.** E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each.

**Verdict at defaults: breaks (paper understates by up to 2x).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

## Past assumptions and questions

### P1. How much of a fake fee does a self-payer get back, by split?

**Question.** Lewis (16 Oct) argued fake volume loses ~17%. What does each split actually leave a self-payer who owns the route, the site and the holders?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))

**Metric.** loss per fake fee, owning everything, current split. **Pass threshold:** > 10% to call wash costly.

**Result.** Under 60/30/10 a party that owns route, site and holders loses nothing per fake fee (Lean `wash_own_everything`), only the pool round trip if it buys UNB (8.0%). The 17% figure needed a 4% pool fee each way, which Draft 51 does not have. 60/30/5/5 makes every fake fee lose at least 10% (burn and platform); 55/30/5/5/5, adopted 27 Oct 2026 (spec §47.2), keeps that 10% for route, site and holders, 5% (the burn) when the platform owns all three, and 60/30/5/5+5h gives 9.5% of each paid dollar (H2).

| split | self-payer owns | loss per fake fee | with pool round trip |
|---|---|---|---|
| 60/30/10 | route only | 40% | 48.0% |
| 60/30/10 | route + holders | 30% | 38.0% |
| 60/30/10 | route + site | 10% | 18.0% |
| 60/30/10 | route + site + holders | 0% | 8.0% |
| 60/30/5/5 | route only | 40% | 48.0% |
| 60/30/5/5 | route + holders | 40% | 48.0% |
| 60/30/5/5 | route + site | 10% | 18.0% |
| 60/30/5/5 | route + site + holders | 10% | 18.0% |
| 60/35/5 | route only | 40% | 48.0% |
| 60/35/5 | route + holders | 40% | 48.0% |
| 60/35/5 | route + site | 5% | 13.0% |
| 60/35/5 | route + site + holders | 5% | 13.0% |
| 55/30/5/5/5 | route only | 45% | 53.0% |
| 55/30/5/5/5 | route + holders | 40% | 48.0% |
| 55/30/5/5/5 | route + site | 15% | 23.0% |
| 55/30/5/5/5 | route + site + holders | 10% | 18.0% |
| 60/30/5/5+5h | route only | 43% | 50.9% |
| 60/30/5/5+5h | route + holders | 38% | 46.1% |
| 60/30/5/5+5h | route + site | 14% | 22.3% |
| 60/30/5/5+5h | route + site + holders | 10% | 17.5% |

**Verdict at defaults: breaks.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 16 Oct; unbrowse-economy-review-2026-10-22.md C5; Lean wash_* (A16)

### P2. Is the UNB locked by pledges material against the float?

**History.** the Draft 56 50% public pool; 67% since spec §68.

**Question.** Economy review C8: locked UNB vs the 50% public float, by monthly paid volume.

**Assumptions.**
- `supply.pool_share` = 0.5 (§12 Table 14 (public pool))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Every route carries its pledge floors ($1 listing + 5 x $0.10 holding), so floors grow with R(t) (M1), not with the red team's fixed 2,000 routes.

**Metric.** monthly paid volume at which pledges lock as much as the float, month 0. **Pass threshold:** <= $1M/month to matter at launch.

**Result.** At pilot volume on the month-0 map pledges lock about $1,084, 0.2% of a $500,000 float, and lock as much as the float only at about $831,726/month of paid fees. Floors are per route, so they grow with the map: the floors alone lock as much as the float (at the launch price) from never (to month 1,200).

| when | routes | locked / float at $200/month | at $25k/month | at $1M/month | paid $/month for locked = float |
|---|---|---|---|---|---|
| month 0 | 643 | 0.2% | 3.2% | 120.2% | $831,726 |
| month 6 | 2,723 | 0.8% | 3.8% | 120.8% | $826,526 |
| month 12 | 4,317 | 1.3% | 4.3% | 121.3% | $822,541 |
| month 24 | 5,987 | 1.8% | 4.8% | 121.8% | $818,366 |
| month 36 | 6,668 | 2.0% | 5.0% | 122.0% | $816,663 |
| month 48 | 7,160 | 2.2% | 5.1% | 122.1% | $815,433 |
| month 60 | 7,602 | 2.3% | 5.3% | 122.3% | $814,328 |
| ceiling | 272,175,200 | 81652.6% | 81655.6% | 81772.6% | floors alone exceed the float |

**Verdict at defaults: breaks at launch.**

**Status: FIRM breaks.** no swept input flips it (10 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.payback_months`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `map.growth`, `map.routes_per_site`, `map.sites0`.
Source: unbrowse-economy-review-2026-10-22.md C8; §9

### P3. Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes

**History.** pledges; the bond is stake only since spec §85.

**Question.** Recompute the paper's lock figure.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `pledge.k_months` = 1.0 (Annex B k = 1)

**Metric.** total locked. **Pass threshold:** $700k-$715k.

**Result.** $615,000 with every entry paying its floor on top ($560,000 listing, $55,000 holding). Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: §9, A18

### P4. Is the rewards reserve big enough, and is selling it 'a small sale'?

**Question.** Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price impact of selling the USDC part (gas sponsorship) into the pool.

**Assumptions.**
- `supply.reserve_share` = 0.1 (spec §68.2 item 1 (29 Oct 2026): minting and rewards, locked in the utility contract; also pays indexer seeding (replaces the 20% reserve and the 30% builders allocation))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `reserve.spend_usd_24m` = 51000 (§12: about $51k over 24 months)
- `reserve.sponsor_usdc_share` = 0.71 (§12: $50 of $70 a day is gas sponsorship paid in USDC (sold UNB))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** price fall from 24 months of sponsorship sales with no buyers. **Pass threshold:** < 10% to call it small.

**Result.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At a $172k FDV (a small launch) it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.

| launch FDV | reserve value | budgets as share | reserve after -80% |
|---|---|---|---|
| $172,000 | $17,200 | 297% | $3,440 |
| $1,000,000 | $100,000 | 51% | $20,000 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 669,409, holds above.

Unmeasured inputs it reads (180 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: §12; memory-index Unbrowse 798fb3b73449 23 Oct; claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P5. Can the company live on protocol revenue? (team $15k/month)

**Question.** Paid volume needed for the company to cover $15k/month from the pool fee, a platform share, or Lewis's flat 3%.

**Assumptions.**
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3 (owner-stated))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.unit` = usdc (spec §41 (27 Oct 2026), Draft 57: prices in dollars, paid in USDC; only the burn share, bond buys, onboarding sales and cash-outs cross the pool (alternatives unb, usd_quoted))

**Metric.** paid volume needed with the current split and pool fee. **Pass threshold:** <= $100k/month to fund the team early.

**Result.** Under the paper (55/30/5/5/5, 4.0% pool fee) the company keeps 5.20% of paid volume and needs $288,462/month of paid fees to cover $15,000; at $1M/month paid it keeps $52,000/month. Fees are paid in USDC (fees.unit = usdc, spec §41), so the pool fee and the flat fee earn only on the burn share's swap; bond buys, onboarding sales and cash-outs are not counted.

| split | company fee | company take of paid $ | paid $/month for $15k |
|---|---|---|---|
| 60/30/10 | 0.5% pool fee | 0.00% | never |
| 60/30/10 | flat 3% (Lewis 24 Oct) | 0.00% | never |
| 60/30/5/5 | 0.5% pool fee | 5.03% | $298,507 |
| 60/30/5/5 | flat 3% (Lewis 24 Oct) | 5.15% | $291,262 |
| 60/35/5 | 0.5% pool fee | 5.00% | $300,000 |
| 60/35/5 | flat 3% (Lewis 24 Oct) | 5.00% | $300,000 |
| 55/30/5/5/5 | 0.5% pool fee | 5.03% | $298,507 |
| 55/30/5/5/5 | flat 3% (Lewis 24 Oct) | 5.15% | $291,262 |
| 60/30/5/5+5h | 0.5% pool fee | 4.79% | $313,433 |
| 60/30/5/5+5h | flat 3% (Lewis 24 Oct) | 4.90% | $305,825 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 24 Oct; Annex D 'funding development'

### P6. How deep must the pool be for a customer's $1,000 top-up?

**Question.** Memory 24 Oct: below about $100k FDV a $1,000 top-up loses more than 2%. Check, and find the depth.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `fees.unit` = usdc (spec §41 (27 Oct 2026), Draft 57: prices in dollars, paid in USDC; only the burn share, bond buys, onboarding sales and cash-outs cross the pool (alternatives unb, usd_quoted))

**Metric.** loss on a $1,000 top-up at default depth. **Pass threshold:** <= 2%.

**Result.** Fees are paid in USDC (fees.unit = usdc, spec §41), so a top-up is a USDC deposit and loses nothing. Buying $1,000 of UNB, for a bond or the other side of a cash-out, loses 4.9% at $100,000 depth; 2% needs about $1,000,000,000 of USDC on each side. At thin launch liquidity ($5-10k) it loses 9-17%.

| pool depth / side | $1,000 UNB buy loss (impact + fee) |
|---|---|
| $10,000 | 12.4% |
| $50,000 | 5.8% |
| $100,000 | 4.9% |
| $500,000 | 4.2% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P7. Mapper economics: fetches a route needs to cover its upkeep

**Question.** Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.

**Assumptions.**
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)

**Metric.** share of routes covering upkeep at pilot demand, on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** 122 paid fetches per route per month (memory said about 112). At pilot demand 3.4% of the month-0 routes get there and 0.2% of the month-60 map's; at 100,000 agents 100.0% and 16.3%. A fixed demand spread over a growing map covers less of it.

| agents | routes covering upkeep, month 0 | routes covering upkeep, month 6 | routes covering upkeep, month 12 | routes covering upkeep, month 24 | routes covering upkeep, month 36 | routes covering upkeep, month 48 | routes covering upkeep, month 60 | routes covering upkeep, ceiling |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 3.4% | 0.7% | 0.4% | 0.3% | 0.3% | 0.3% | 0.2% | 0.0% |
| 10,000 | 28.3% | 6.0% | 3.7% | 2.6% | 2.3% | 2.1% | 2.0% | 0.0% |
| 100,000 | 100.0% | 48.5% | 29.7% | 21.0% | 18.7% | 17.4% | 16.3% | 0.0% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (38 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`, `market.routes_per_agent_month`, `market.upkeep_usd_route_month`, `market.zipf_s`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P8. Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80%

**Question.** Memory: a 5x pump raised customer dollar cost 400%; after -80% earners got 43% of target pay over 14 days.

**Assumptions.**
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** customer cost change on the pump day, UNB-quoted. **Pass threshold:** reproduces +400%.

**Result.** Pump: +400% on the day of the move with UNB-quoted fees, reproduced. Crash: with no withholding and repricing after 14 days earners get 20% of target over the first 14 days (memory: 43%, which implies gradual repricing; this model reprices in one step). Adding Draft 51's withheld half lowers it further (Q4, S6).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 22 Oct

### P9. Escrow nobody claims: how much sits there?

**Question.** If few domains claim their 30%, how much UNB piles up in site escrow, and who could take it?

**Assumptions.**
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)

**Metric.** share of all fees stuck in escrow. **Pass threshold:** Annex B: unclaimed escrow rule not set.

**Result.** With 5% of sites claiming, 28% of all fees sit in escrow: $7,125/month at $25,000. It is a lock nobody decided on; if it is ever swept to the treasury or reserve it is an insider transfer.

**Verdict at defaults: depends on the unclaimed-escrow rule (open).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.site_claim_rate`.

Unmeasured inputs it reads (180 swept): `market.site_claim_rate`.

Settle it first: measure `market.site_claim_rate`.
Source: Annex B (open); red team row 30

### P10. Token research trigger: when would $25k/month from 25 outside payers arrive?

**Question.** From the pilot's paid volume, at what growth does the token trigger fire within a year?

**Assumptions.**
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)

**Metric.** monthly growth needed to trigger in 12 months. **Pass threshold:** <= 25%/month (the 24 Oct planning case).

**Result.** From $200.00/month it takes 71% growth a month to hold $25,000 for 3 months by month 12. At $0.01 a fetch that is 125,000 agents fetching 20 routes a month.

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `demand.start_usd_month` (unmeasured, default 200, measure): breaks below 1,260-3,550, holds above.

Unmeasured inputs it reads (180 swept): `demand.start_usd_month`.

Settle it first: measure `demand.start_usd_month`.
Source: claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P11. Partner allocation (0.5% of supply) value

**History.** partner allocation, retired by spec §73.

**Question.** Memory 20-23 Oct: one partner may get 0.5% of supply. What is it worth at the planning values?

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)

**Metric.** dollar value at launch price. **Pass threshold:** disclosed.

**Result.** $5,000 at $0.001/UNB ($1M FDV); $860.00 at a $172k FDV. Annex D says it comes from the treasury, vests and is disclosed.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 20-24 Oct

### P12. Knob sweeps and price-path sims of 22-24 Oct

**Question.** Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?

**Metric.** reproduced. **Pass threshold:** yes.

**Result.** Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps.

**Verdict at defaults: depends on porting formal/knobs (not done).**

**Status: FIRM depends.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: memory-index Unbrowse 798fb3b73449 22-24 Oct; formal/knobs (untracked, another agent's work)

## New failure modes

### N1. Self-paid records satisfy every 'record' boundary

**Question.** Draft 51's boundaries (refund right, key-share seat) need a payer record of 20 paid lines on 3 sites over 2 epochs. What does a record cost if the lines are paid to yourself?

**Assumptions.**
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `refund51.min_sites` = 3 (Annex B / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `identity.domain_usd_year` = 10.0 (assumption: cost of one domain a year)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- Self-payment on an own route, own site and own holders loses 0 (A16, Lean wash_own_everything).
- A23 and A25 count lines on any 3 sites; only travelling reputation requires domains another wallet claimed.

**Metric.** cost of one record, self-paid, excluding the shared domains. **Pass threshold:** >= $0.20 (what the paper assumes).

**Result.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: calculator sweep, 26 Oct

### N2. Splits without a holder share make failed lines free and leave keys unheld

**History.** keys left unheld, seats removed by spec §51.

**Question.** 60/30/5/5 and 60/35/5 (Annex D) drop the holders' share (§38's 10%; 5% under 55/30/5/5/5, adopted in spec §47.2). What happens to rules that lean on it?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `refund51.max_fail_rate` = 0.25 (Annex B / A23)

**Metric.** holder share under the chosen split. **Pass threshold:** > 0.

**Result.** Under 60/30/5/5 or 60/35/5 a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying the map's 7,602 bodies (month 60) by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor. Under the chosen split 55/30/5/5/5 holders take 5.00% of each line, so a failed line pays them and copying by padding costs $3.85 (H1).

| split | holder share | a failed line pays | copy 7,602 bodies by padding | holders |
|---|---|---|---|---|
| 60/30/10 | 10% | $0.001 | $7.66 | yes |
| 60/30/5/5 | 0% | $0.00 | $0.05 | no holders (E6) |
| 60/35/5 | 0% | $0.00 | $0.05 | no holders (E6) |
| 55/30/5/5/5 | 5% | $0.0005 | $3.85 | yes |
| 60/30/5/5+5h | 5% | $0.000476 | $3.67 | yes |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: calculator, Annex D vs A23/§6

### N3. Dump-then-buy: when does a borrowed dump make seat bonds free?

**History.** seat bonds, removed by spec §51.

**Question.** With a lending market, an attacker dumps borrowed UNB, others follow, and it buys seat bonds in the dip. How much panic selling makes it profitable?

**Assumptions.**
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `seats.seat_bond_usd` = 10.0 (assumption: Lewis 26 Oct 'bought, locked UNB for key-share seats'; no amount set)
- `lending.borrow_apr` = 0.2 (assumption)

**Metric.** attacker net cost at launch depth $10k. **Pass threshold:** > 0.

**Result.** At $10k depth the dump pays for itself once others sell about a quarter as much as the attacker dumped; at $100k it costs about the loan interest. Thin launch pools plus any UNB lending market make seat bonds cheap or free; a bond is only as strong as the pool it is bought in.

| others' panic selling (x attacker dump) | net cost, $10k depth | net cost, $100k depth |
|---|---|---|
| 0% | $370.48 | $361.43 |
| 25% | $223.42 | $342.05 |
| 50% | $94.00 | $322.94 |
| 100% | $-122.30 | $285.51 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `pool.panic_follow` (unmeasured, default 0.5, measure): holds below 0.703, breaks above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.max_borrow_share_of_pool`, `pool.panic_follow`, `pool.revert_per_day`, `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `pool.panic_follow`.
Source: calculator, Q5 sweep

### N4. TWAP manipulation of dollar anchors

**History.** dollar anchors read by TWAP; none since spec §48 and §85.

**Question.** Every dollar anchor (pledges, credits, relayer pay) converts at the pool's own TWAP. What does it cost to double or halve the TWAP for one epoch?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))

**Metric.** round-trip cost to double TWAP for a day at default depth. **Pass threshold:** > $10,000.

**Result.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $2,911 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.

| depth | cost to double TWAP for one epoch, sold back |
|---|---|
| $10,000 | $291.14 |
| $100,000 | $2,911 |
| $1,000,000 | $29,114 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 343,484, holds above.

Unmeasured inputs it reads (180 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: Annex B 'Dollar anchors'; red team row 24

## Proof-of-stake key-holder seats (pos_seats), Q8-Q14

### Q8. pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes

**History.** pos_seats, removed by spec §51.

**Question.** Capital and net loss for an attacker to hold 3 of 5 seats on 50% of routes, as a function of total honest seat stake and attacker share (binomial and hypergeometric committee math); pos_seats vs fixed $50 bond vs Draft 51 record seats.

**Assumptions.**
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pos.attacker_share` = 0.5 (Lewis 26 Oct: attacker share of total seat stake to test (0.5 = 3 of 5 on 50% of routes))
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.activation_epochs` = 7 (Lewis 26 Oct brief: activation delay 7 epochs)
- `pos.unbond_epochs` = 30 (Lewis 26 Oct brief: unbonding 30 epochs (Annex B pledges use 30))
- `pos.operator_cap` = 0.02 (Lewis 26 Oct brief: cap per operator, 2% of total seat stake)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `seats.target_route_share` = 0.5 (Lewis 26 Oct: 3 of 5 seats on 50% of routes)
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `attack.attack_price_impact` = 0.1 (assumption: a public attack knocks 10% off UNB)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- Committee draw: an attacker with share p of seat stake holds >= 3 of 5 with P(Bin(5, p) >= 3); without replacement over equal operators at the 2% cap it is hypergeometric (shown; same answer at 50 operators).
- Net loss = trade loss (cheaper of a pool round trip and an OTC block at `pos.otc_spread`) + carry at `identity.capital_apr` over activation + hold + unbonding + the slash only if a fault is attributable.
- The pool round trip assumes no other traders (the pool returns to where it was): a lower bound on the attacker's loss. With others reverting the price (Q13, X1) the loss is larger.
- Casper FFG (Buterin, Griffith, arXiv 1710.09437): only provable, signed faults can be slashed; reading keys privately signs nothing.
- Buterin, Slasher (2014) and weak subjectivity (2014): stake punishes what is signed; unbonding exists so a fault found late can still be slashed.
- Gans and Halaburda (arXiv 2308.06568): an attack is cheap when the attacker can recover its capital afterwards.
- Seat income the attacker earns while holding is ignored (holders' share is $20/month network-wide at the pilot).

**Metric.** attacker's net loss (read keys, exit) for 3 of 5 on 50% of routes at the default honest seat stake. **Pass threshold:** >= $10,000 (Lewis's target, as a loss not a purchase).

**Result.** At 3 of 5 the committee math is symmetric: 50% of routes needs exactly 50% of seat stake, so the attacker must match the honest stake dollar for dollar ($50,000 at the default $50,000). Capital scales with the network; the fixed bond does not ($10,000 for 200 seats, whatever the network is worth) and record seats cost $4.03. But reading keys signs nothing, so nothing is slashed: the attacker's real cost is the exit loss, $5,918 at the default stake (11.8% of capital), against $1,029 with the $50 bond. A provable fault would cost $51,418. The $10k loss target is met only from about $84,491 of honest seat stake. Per-epoch resampling is worse than per-version: with 20% of stake an attacker reads 83% of routes in a month.

| number | value |
|---|---|
| attacker capital for 50% (default stake) | $50,000 |
| net loss, read and exit | $5,918 |
| net loss, signed fault | $51,418 |
| $50 bond net loss | $1,029 |
| Draft 51 record seats | $4.03 |
| honest stake for a $10k loss | $84,491 |

| attacker share of seat stake | routes captured (binomial) | operators at 2% cap | routes captured (hypergeometric) | routes read with per-epoch resampling over the hold |
|---|---|---|---|---|
| 10% | 0.9% | 5 of 50 | 0.5% | 23% |
| 20% | 5.8% | 10 of 50 | 4.8% | 83% |
| 30% | 16.3% | 15 of 50 | 15.2% | 100% |
| 40% | 31.7% | 20 of 50 | 31.0% | 100% |
| 50% | 50.0% | 25 of 50 | 50.0% | 100% |
| 60% | 68.3% | 30 of 50 | 69.0% | 100% |

| honest seat stake | pos: capital | pos: net loss, read and exit | pos: net loss, signed fault | $50 bond: capital | $50 bond: net loss | Draft 51 record seats |
|---|---|---|---|---|---|---|
| $10,000 | $10,000 | $1,048 | $10,148 | $10,000 | $1,029 | $4.03 |
| $50,000 | $50,000 | $5,918 | $51,418 | $10,000 | $1,029 | $4.03 |
| $100,000 | $100,000 | $11,836 | $102,836 | $10,000 | $1,029 | $4.03 |
| $1,000,000 | $1,000,000 | $118,356 | $1,028,356 | $10,000 | $1,029 | $4.03 |
| $10,000,000 | $10,000,000 | $1,183,562 | $10,283,562 | $10,000 | $1,029 | $4.03 |

**Verdict at defaults: breaks at $50,000 of seat stake; depends on honest seat stake >= $84,491.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 10.9, holds above; `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 84,491, holds above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct

### Q9. Map-copy value as the map grows, and the seat stake that makes copying it unprofitable

**History.** pos_seats, removed by spec §51.

**Question.** What is copying the whole map worth at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at the ceiling (its rebuild cost, scripted and model-driven; revenue a competitor could take shown for comparison), and what total honest seat stake gives CoC/PfC >= 1.5 at each point, today and after -80%?

**Assumptions.**
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `mapvalue.browser_step_ms` = 3404 (arXiv 2604.00694 (Apr 2026) Table 3 (§2/§16 [1]): mean browser-automation task 3,404 ms on 94 domains (a task, not a step))
- `mapvalue.replay_ms` = 950 (arXiv 2604.00694 (Apr 2026) Table 3 (§2/§16 [1]): mean learned-route call 950 ms on 94 domains)
- `mapvalue.hosted_calls_agent_month` = 1000 (assumption: hosted calls per agent a month)
- `fees.hosted_price_usd` = 0.001 (unbrowse.ai/pricing fetched 2026-10-26: 'After the beta: $10 per 10,000 verified calls')
- `mapvalue.competitor_share` = 0.25 (assumption: share of hosted revenue a competitor with a copied map takes)
- `mapvalue.horizon_months` = 12 (assumption: months of revenue a copy is worth before the map drifts)
- `mapvalue.margin` = 0.9 (memory 24 Oct unit economics: about $0.0009 contribution per $0.001 call (cost side estimated))
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- Map value = rebuild cost: R(t) x the measured cost to relearn a route (35 live sites, 26 Oct 2026): scripted engine $0.00017 (0 model calls, Fargate price; $0.0010 at Browserbase's), or $0.126 with a model driving. Nobody pays more to read a route than to learn it again. The sample leans to developer and reference sites; harder flows (logins, walls) are worth more and are not measured.
- PfC = map value x share of routes whose keys the attacker reads; the attacker picks its stake to minimise CoC/PfC (worst case over a 241-point grid). For a fixed stake, PfC and so 1 / (CoC/PfC) scale with R(t).
- CoC = exit loss (Q8); reading is not attributable, so no slash (p_detect 0).
- After -80% the honest stake's UNB is worth 20% and the pool's USDC side sqrt(0.2); minimum stake is shown in today's dollars (UNB x today's price) so the two columns compare.
- EigenLayer: cost of corruption must exceed profit from corruption, in dollars, per service.
- Durvasula and Roughgarden (arXiv 2407.21785): a margin (CoC >= (1 + g) PfC) bounds cascades; 1.5 used here.
- Budish (NBER w24717): security spend must scale with the one-off prize of attacking (flow vs stock).
- Ford and Bohme (arXiv 1910.08820): an attacker paid outside the system is not deterred by losses inside it.
- Gans and Gandal (NBER w26534): PoS costs the same as PoW, paid as the opportunity cost of locked capital, which fees or issuance must cover.

**Metric.** honest seat stake over the minimum for CoC/PfC >= 1.5 against the largest map within 60 months. **Pass threshold:** >= 1 (stake at or above the minimum at every month to 60).

**Result.** The prize grows with the map. Rebuilding costs $0.00017 a route with the scripted engine and $0.13 with a model driving (measured, 35 live sites), so the whole map is worth $0.11 / $81.03 (scripted / model) at month 0, $0.73 / $543.97 at month 12, $1.02 / $754.30 at 24, $1.22 / $902.20 at 48, $1.29 / $957.79 at 60 and $46,270 / $34,294,075 at the ceiling. The map is not fixed: sites(t) grows from today's 512 registry hosts (month 0 only) toward the indexable web (216,700,000 sites, sourced range 33.9M to 1.49B) by the two-sided growth model fitted to prod telemetry (G1), or along the old logistic curve (`map.growth`). Routes R(t) = sites(t) x 1.256 routes per site (measured 1.137-1.59). CoC/PfC >= 1.5 needs honest seat stake of about 7.5x the map value (about 5x that after -80%): $9.71 / $6,991 at month 60, $293,829 / $217,779,173 at the ceiling. The default $50,000 stays above it until never (to month 1,200) scripted and never (to month 1,200) model-driven: a fixed stake loses to a growing map, so seat stake has to grow with R(t). Upkeep at the assumed $0.67 a route a month would be $5,093 a month at month 60 (unmeasured). The 950 ms replay saves 2.45 s a call, which is what users pay for, not what copying costs. Revenue a competitor could take: $2,700 / $27,000 / $270,000 at 1k / 10k / 100k agents (25% of hosted contribution for 12 months). Seat income pays for only $1,200 of stake at the pilot and $120,000 at 100,000 agents.

| number | value |
|---|---|
| stake seat income pays for, pilot / 100,000 agents | $1,200 / $120,000 |
| map value scripted / model, month 0 | $0.11 / $81.03 |
| map value scripted / model, month 12 | $0.73 / $543.97 |
| map value scripted / model, month 24 | $1.02 / $754.30 |
| map value scripted / model, month 48 | $1.22 / $902.20 |
| map value scripted / model, month 60 | $1.29 / $957.79 |
| map value scripted / model, ceiling | $46,270 / $34,294,075 |
| min stake, month 60, scripted / model | $9.71 / $6,991 |
| min stake, ceiling, scripted / model | $293,829 / $217,779,173 |
| min stake / map value | 7.5x |
| default stake below 1.5 from, scripted / model | never (to month 1,200) / never (to month 1,200) |
| map value (b) 1k / 10k / 100k agents | $2,700 / $27,000 / $270,000 |

| when | routes R | map value, scripted | map value, model-driven | min honest stake, scripted | min honest stake, model-driven | min after -80% (scripted, today's $) | CoC/PfC at the default $50,000, scripted / model |
|---|---|---|---|---|---|---|---|
| month 0 | 643 | $0.11 | $81.03 | $1.00 | $607.35 | $5.00 | 1.08e+05 / 146 |
| month 6 | 2,723 | $0.46 | $343.04 | $3.48 | $2,551 | $17.39 | 2.55e+04 / 34.4 |
| month 12 | 4,317 | $0.73 | $543.97 | $5.51 | $4,020 | $27.57 | 1.61e+04 / 21.7 |
| month 24 | 5,987 | $1.02 | $754.30 | $7.65 | $5,539 | $38.23 | 1.16e+04 / 15.7 |
| month 36 | 6,668 | $1.13 | $840.17 | $8.52 | $6,154 | $42.59 | 1.04e+04 / 14.1 |
| month 48 | 7,160 | $1.22 | $902.20 | $9.15 | $6,596 | $45.73 | 9.7e+03 / 13.1 |
| month 60 | 7,602 | $1.29 | $957.79 | $9.71 | $6,991 | $48.55 | 9.14e+03 / 12.3 |
| ceiling | 272,175,200 | $46,270 | $34,294,075 | $293,829 | $217,779,173 | $1,469,145 | 0.255 / 0.000344 |

| map value | min honest seat stake, today | min, after -80% (today's $) | min, per-epoch resampling | stake / map value | first month the map is worth this, scripted / model |
|---|---|---|---|---|---|
| $1,000 | $7,290 | $35,099 | $48,002 | 7.3x | ceiling only / 70 |
| $10,000 | $63,503 | $317,517 | $426,711 | 6.4x | ceiling only / ceiling only |
| $100,000 | $635,034 | $3,175,172 | $4,267,112 | 6.4x | never / ceiling only |
| $1,000,000 | $6,350,344 | $31,751,720 | $42,671,125 | 6.4x | never / ceiling only |
| $10,000,000 | $63,503,439 | $317,517,197 | $426,711,250 | 6.4x | never / ceiling only |
| $100,000,000 | $635,034,394 | $3,175,171,969 | $4,267,112,498 | 6.4x | never / never |

| agents (fee $0.01) | stake the holders' 5% can pay for at 10% cost of capital (Gans-Gandal) |
|---|---|
| 1,000 | $1,200 |
| 10,000 | $12,000 |
| 100,000 | $120,000 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 884, breaks above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.routes_per_contributor_month`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q13; Lewis 26 Oct map-over-time correction

### Q10. Rented stake: lending market and liquid staking

**History.** pos_seats, removed by spec §51.

**Question.** With a UNB lending market, or a liquid-staking wrapper holding ~29% of seat stake (Lido reference), does the unbonding period plus activation delay make renting seats unprofitable?

**Assumptions.**
- `lending.available` = False (assumption: no UNB lending market at launch)
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.borrow_share_supply` = 0.05 (assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply'))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `pos.lst_share` = 0.29 (analog, not UNB: Lewis 26 Oct brief, liquid-staking wrapper share of seat stake (Lido about 28-30% of staked ETH))
- `pos.activation_epochs` = 7 (Lewis 26 Oct brief: activation delay 7 epochs)
- `pos.unbond_epochs` = 30 (Lewis 26 Oct brief: unbonding 30 epochs (Annex B pledges use 30))
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- A borrower keeps the loan through activation + hold + unbonding; it bears no price risk (the lender does) and nothing is slashed for reading.
- A liquid-staking token is liquid, so unbonding never binds its holders; the wrapper's operator holds the seats.
- Profit = R(t) x rebuild cost per route x share read: the profit grows with the map, the rent does not.
- Bonneau, 'Why buy when you can rent?' (FC 2016): rented stake has no long-term exposure.
- Chitra and Evans (arXiv 2006.11156): stake that can be lent or wrapped is not locked in effect.

**Metric.** rent cost / profit for 3 of 5 on 50% of routes at default stake, lending on, against the largest map within 60 months. **Pass threshold:** >= 1.5.

**Result.** No. Renting costs the borrow rate on the stake for 67.0 epochs (activation + hold + unbonding): $1,836 to hold 50% at $50,000 of honest stake, 2840.949x a $0.65 profit. Rent alone clears 1.5x even with no unbonding, because the measured map prize is small. Profit grows with the map while rent does not: rent / profit falls below 1.5 from never (to month 1,200) scripted, never (to month 1,200) model-driven. What limits renting is the size of the lending market ($50,000 lendable at 5% of supply), not the lock. A wrapper at 29% of seat stake holds 3 of 5 on 15% of routes by itself; whoever controls it needs only 42% of the rest of the stake for 50%, and its token holders never wait out unbonding.

| number | value |
|---|---|
| rent cost, default | $1,836 |
| rent / profit | 2840.949 |
| unbonding needed for 1.5x | 0 |
| routes a 29% wrapper holds | 15% |

| honest seat stake | stake to rent (50%) | lendable covers it | rent cost | rent / profit (largest map to month 60) | unbonding epochs needed for 1.5 |
|---|---|---|---|---|---|
| $10,000 | $10,000 | yes | $367.12 | 568.190 | 0 |
| $50,000 | $50,000 | yes | $1,836 | 2840.949 | 0 |
| $1,000,000 | $1,000,000 | no (lendable $50,000) | $36,712 | 56818.971 | 0 |

| when | rent / profit, scripted | rent / profit, model-driven | unbonding for 1.5, scripted | unbonding for 1.5, model-driven |
|---|---|---|---|---|
| month 0 | 3.36e+04 | 45.3 | 0 | 0 |
| month 6 | 7.93e+03 | 10.7 | 0 | 0 |
| month 12 | 5e+03 | 6.75 | 0 | 0 |
| month 24 | 3.61e+03 | 4.87 | 0 | 0 |
| month 36 | 3.24e+03 | 4.37 | 0 | 0 |
| month 48 | 3.02e+03 | 4.07 | 0 | 0 |
| month 60 | 2.84e+03 | 3.83 | 0 | 0 |
| ceiling | 0.0793 | 0.000107 | 1,230 | 938,763 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 323, breaks above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `issuance.per_paid_usd`, `lending.borrow_apr`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `pos.honest_stake_usd`.

Settle it first: measure `flywheel.routes_per_contributor_month`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q11

### Q11. Insider capture: treasury, reserve and LP staking seats

**History.** pos_seats, removed by spec §51.

**Question.** Share of routes the 30% treasury (after cliff), the reserve and the LP could capture if allowed to stake seats, under Draft 51 supply vs an earned-only fixed-cap halving release; with and without an insider ban.

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.treasury_share` = 0.23 (spec §68 (29 Oct 2026): Unbrowse's own locked lines, team 8% (locked 3 months) + treasury 5% (locked 3 months) + 10% (locked 6 months); modelled with treasury.cliff_months and linear_months)
- `supply.team_launch_buy_share` = 0.07 (spec §68.2 item 7 (29 Oct 2026): the team intends to buy up to 7% of supply on the open market at launch; not an allocation; team-held and liquid, so it counts as insider UNB)
- `supply.reserve_share` = 0.1 (spec §68.2 item 1 (29 Oct 2026): minting and rewards, locked in the utility contract; also pays indexer seeding (replaces the 20% reserve and the 30% builders allocation))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `treasury.cliff_months` = 3 (spec §68 (29 Oct 2026): team and treasury tranche 1 unlock at month 3, tranche 2 at month 6; modelled as nothing before month 3 then linear to month 6 (exact from month 6; at months 3-5 between the step schedule's 130M and 230M))
- `treasury.linear_months` = 3 (spec §68 (29 Oct 2026): see treasury.cliff_months)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pos.insider_ban` = False (Lewis 26 Oct brief: insider-eligibility ban on seats, off by default)
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Only vested UNB can stake ('bought or earned'). The LP's UNB is the pool's UNB side, which it can withdraw.
- Honest public stake is `pos.honest_stake_usd` at the launch price.
- Earned-only: each month releases issuance.per_paid_usd of UNB (at the launch price) per verified paid dollar, up to a halving budget; the rest burns. The founder, as top contributor, earns founder_share of the contributor 60% and stakes all of it.
- A ban binds wallets the chain can name (vesting contract, reserve, LP); UNB already paid out cannot be traced.

**Metric.** routes all company-controlled blocks capture at month 24, Draft 51 supply, no ban. **Pass threshold:** 0% (< 1%).

**Result.** Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 99.0% of routes; even at month 0 the reserve and LP alone take 94.2%. Earned-only does not fix it by itself: the founder earns 55% of every release as the top contributor and holds 3 of 5 on 99.8% of routes at month 24. A ban on named insider wallets takes both to 0, and leaves the seats to whatever little stake outsiders earn (Q14).

| number | value |
|---|---|
| company blocks, month 24 | 99.0% |
| all insiders, month 24 | 99.0% |
| founder under earned-only, month 24 | 99.8% |

| supply | month | insider ban | treasury alone | reserve alone | LP alone | company (treasury+reserve+LP) | all insiders |
|---|---|---|---|---|---|---|---|
| Draft 51 | 0 | no | 0.0% | 79.0% | 79.0% | 94.2% | 94.2% |
| Draft 51 | 0 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 12 | no | 95.7% | 79.0% | 79.0% | 99.0% | 99.0% |
| Draft 51 | 12 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 24 | no | 95.7% | 79.0% | 79.0% | 99.0% | 99.0% |
| Draft 51 | 24 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 48 | no | 95.7% | 79.0% | 79.0% | 99.0% | 99.0% |
| Draft 51 | 48 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| earned-only, 1,000 agents | 24 | no | - | - | - | 99.8% (founder) | 99.8% |
| earned-only, 1,000 agents | 24 | yes | - | - | - | 0.0% (founder) | 0.0% |
| earned-only, 100,000 agents | 24 | no | - | - | - | 99.8% (founder) | 99.8% |
| earned-only, 100,000 agents | 24 | yes | - | - | - | 0.0% (founder) | 0.0% |

**Verdict at defaults: breaks without the insider ban.**

**Status: UNDECIDED.** `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 3,640,434, holds above.

Unmeasured inputs it reads (180 swept): `pool.depth_usd`, `pos.honest_stake_usd`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q10

### Q12. Withholding under an inactivity leak vs Draft 51 benching

**History.** pos_seats, removed by spec §51.

**Question.** Routes disrupted and stake lost for withholders over 60 epochs under a graduated inactivity leak, vs Draft 51 benching (E5), at 10% and 30% withholding stake.

**Assumptions.**
- `pos.leak_half_epochs` = 30 (assumption: quadratic inactivity leak (Ethereum-style) that takes 50% of a withholder's stake in 30 epochs)
- `pos.eject_below` = 0.5 (assumption: a leaking holder is ejected at 50% of its starting stake (Ethereum ejects at 16 of 32 ETH))
- `seats.evict_max_epochs` = 32 (Annex B withholding holders)
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- Withholders never release a share. A route is disrupted in an epoch when >= 3 of its 5 holders withhold; the contributor re-deals it to a new committee the next epoch.
- Leak: quadratic in epochs inactive (Ethereum inactivity leak), 50% lost at `leak_half_epochs`; ejected at `eject_below`. Benching: out 1, 2, 4 ... 32 epochs per offence (Annex B), no stake lost; E5's simulation found 0% dead on day 30 under this rule because eviction happens within the epoch.
- Bench + leak: benched at once, and the leak runs while benched (inactive).

**Metric.** mean share of routes disrupted per epoch, bench + leak, 30% withholding. **Pass threshold:** <= 2%.

**Result.** A leak alone is worse for availability than Draft 51: withholders stay on committees while they leak, so with 30% of stake 16.3% of routes are disrupted every epoch until ejection at epoch 30 (mean 6.1%). Benching keeps routes up (mean 1.63%, E5: 0% dead on day 30) but costs the withholder nothing. Bench + leak keeps benching's availability (1.24%) and burns 50% of the withholders' stake ($10,714 at the default stake); re-entry needs fresh stake and a 7-epoch activation delay.

| number | value |
|---|---|
| disrupted, leak only, 30% | 6.1% |
| disrupted, bench + leak, 30% | 1.24% |
| withholder stake lost, bench + leak | 50% |

| withholding stake | rule | routes disrupted, epoch 0 | mean disrupted / epoch, 60 epochs | epochs with disruption | withholder stake lost | $ lost at default stake | ejected at epoch |
|---|---|---|---|---|---|---|---|
| 10% | Draft 51 benching (E5) | 0.9% | 0.09% | 6 | 0% | $0.00 | - |
| 10% | leak only | 0.9% | 0.29% | 30 | 50% | $2,778 | 30 |
| 10% | bench + leak | 0.9% | 0.06% | 5 | 50% | $2,778 | 30 |
| 30% | Draft 51 benching (E5) | 16.3% | 1.63% | 6 | 0% | $0.00 | - |
| 30% | leak only | 16.3% | 6.08% | 30 | 50% | $10,714 | 30 |
| 30% | bench + leak | 16.3% | 1.24% | 5 | 50% | $10,714 | 30 |

**Verdict at defaults: holds (bench + leak).**

**Status: FIRM holds.** no swept input flips it (2 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `pos.eject_below`, `pos.leak_half_epochs`.
Source: Lewis PoS brief, 26 Oct; reuses E5

### Q13. Slow accumulation and dump-then-stake against pos_seats

**History.** pos_seats, removed by spec §51.

**Question.** Buying the UNB for 50% of seat stake slowly (N3's pool model) or after a borrowed dump: does pos_seats price it better than the dollar-pegged bond did?

**Assumptions.**
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.borrow_share_supply` = 0.05 (assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply'))
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- Stake is a share of seat stake in UNB, so the attacker needs a fixed number of UNB (unlike a dollar-pegged bond, which needs fewer UNB as the price rises).
- Other traders close `pool.revert_per_day` of the gap to the launch price each day; held for `attack.hold_months`, then sold back into the pool.
- Dump-then-stake borrows lending.borrow_share_supply of supply (or the stake needed, if less), dumps it, others sell pool.panic_follow x as much, the attacker buys in the dip and buys the loan back at the end.

**Metric.** net cost of dump-then-stake for 50% at default stake and depth. **Pass threshold:** > 0.

**Result.** Buying $50,000 of stake from a $100,000 pool costs $104,167 in a day (2.08x spot) and $68,666 over 30 days (1.37x): patience removes most of the premium, as in N3. The net after selling back is $35,671. Dump-then-stake earns $658.78 at default depth (bond seats, N3: $322.94). pos_seats removes the dollar-peg discount but not the dip: with a lending market and panicky holders the stake is cheapest right after a crash the attacker starts.

| number | value |
|---|---|
| 1-day premium | 2.083 |
| 30-day premium | 1.373 |
| dump-then-stake net | $-658.78 |

| pool depth | days to buy | $ paid (net of dump proceeds) | paid / spot value | net cost after selling back |
|---|---|---|---|---|
| $10,000 | 1 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 30 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 90 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 360 | $75,381 | 1.508 | $67,014 |
| $10,000 | 1, dump first | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $100,000 | 1 | $104,167 | 2.083 | $68,663 |
| $100,000 | 30 | $68,666 | 1.373 | $35,671 |
| $100,000 | 90 | $57,824 | 1.156 | $25,254 |
| $100,000 | 360 | $53,476 | 1.070 | $21,013 |
| $100,000 | 1, dump first | $-7,612 | -0.152 | $-658.78 |
| $1,000,000 | 1 | $54,825 | 1.096 | $8,839 |
| $1,000,000 | 30 | $53,269 | 1.065 | $7,411 |
| $1,000,000 | 90 | $52,582 | 1.052 | $6,761 |
| $1,000,000 | 360 | $52,218 | 1.044 | $6,411 |
| $1,000,000 | 1, dump first | $1,738 | 0.035 | $6,777 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 1.7, holds above; `lending.borrow_apr` (unmeasured, default 0.2, measure): breaks below 0.355, holds above; `lending.borrow_share_supply` (unmeasured, default 0.05, measure): holds below 0.0366, breaks above; `pool.depth_usd` (unmeasured, default 100,000, decide): holds at 5,000; `pool.panic_follow` (unmeasured, default 0.5, measure): holds below 0.462, breaks above; `pos.honest_stake_usd` (unmeasured, default 50,000, measure): holds at 10,000.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.borrow_share_supply`, `pool.depth_usd`, `pool.panic_follow`, `pool.revert_per_day`, `pos.honest_stake_usd`.

Settle it first: measure `pool.panic_follow`.
Source: Lewis PoS brief; N3, Q5

### Q14. Start small: security over 24 months when seat stake is only earned UNB

**History.** pos_seats, removed by spec §51.

**Question.** Seat stake comes only from UNB earned under a fixed-cap halving schedule paid per verified paid dollar, at the Q6 demand (1k / 10k / 100k agents, fee $0.01), while the map grows. When does CoC/PfC first exceed 1.5?

**Assumptions.**
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Q6 demand is flat from month 0 (the pilot already has its agents). PfC = the month-t map's rebuild cost (Q9): R(t) x rebuild cost per route; a copier would not pay more than relearning the routes.
- Earned UNB is valued at the launch price (no market sells it); the founder's stake counts as honest here (Q11 shows it is the capture risk).
- Gans and Gandal (NBER w26534): PoS costs the same as PoW, paid as the opportunity cost of locked capital, which fees or issuance must cover.

**Metric.** CoC/PfC at month 24, 10,000 agents, launch price. **Pass threshold:** >= 1.5.

**Result.** First reaches 1.5 in month 1 at 1,000 agents, 1 at 10,000 agents, 1 at 100,000 agents. Paid at $1.00 of UNB per verified paid dollar, the release is 0.20M UNB a month at 1,000 agents (budget 10.4M; the rest burns), so earned seat stake after 24 months is $2,796 / $27,960 / $145,625 at 1k / 10k / 100k agents against a map whose rebuild cost has grown to $1.00 by month 24 (scripted; $754.30 model-driven). CoC/PfC at month 24 is 562.383 / 6311.642 / 34258.144; UNB price multiple needed for 1.5: met / met / met. Earned stake grows with paid volume; the prize grows with R(t). A full budget (every UNB the schedule allows, staked as above) is $145,625 of stake by month 24 at the launch price, enough for a map worth at most $22,932; and paying more UNB per paid dollar is washable without attested payers (X3).

| number | value |
|---|---|
| first month CoC/PfC >= 1.5 | 1,000 agents: 1, 10,000 agents: 1, 100,000 agents: 1 |
| full halving budget staked by month 24, launch price | $145,625 |
| largest map that budget secures at 1.5 | $22,932 |
| price multiple needed at month 24, 1k/10k/100k | met / met / met |

| agents | month | verified paid $/month | UNB released (cum.) | seat stake at launch price | map value at that month (scripted) | CoC/PfC | CoC/PfC after -80% | CoC/PfC, model-driven rebuild |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 6 | $200.00 | 1.20M | $699.00 | $0.41 | 339.162 | 67.725 | 0.458 |
| 1,000 | 12 | $200.00 | 2.40M | $1,398 | $0.69 | 406.229 | 80.986 | 0.548 |
| 1,000 | 24 | $200.00 | 4.80M | $2,796 | $1.00 | 562.383 | 111.748 | 0.759 |
| 10,000 | 6 | $2,000 | 12.00M | $6,990 | $0.41 | 3481.731 | 685.268 | 4.7 |
| 10,000 | 12 | $2,000 | 24.00M | $13,980 | $0.69 | 4290.016 | 829.045 | 5.79 |
| 10,000 | 24 | $2,000 | 48.00M | $27,960 | $1.00 | 6311.642 | 1172.777 | 8.52 |
| 100,000 | 6 | $20,000 | 62.50M | $36,406 | $0.41 | 20842.573 | 3780.987 | 28.1 |
| 100,000 | 12 | $20,000 | 125.00M | $72,812 | $0.69 | 24891.870 | 4892.034 | 33.6 |
| 100,000 | 24 | $20,000 | 250.00M | $145,625 | $1.00 | 34258.144 | 6851.629 | 46.2 |

**Verdict at defaults: depends on agents: first month 1,000: 1, 10,000: 1, 100,000: 1.**

**Status: UNDECIDED.** `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 12,154, breaks above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.routes_per_agent_month`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.routes_per_contributor_month`.
Source: Lewis PoS brief, 26 Oct

## Questions from the token-thesis analysis run, X1-X4

### X1. Exit loss, not purchase cost, as the seat KPI

**History.** the seat KPI, seats removed by spec §51.

**Question.** Attacker's net USD loss to hold 3 of 5 seats on 50% of routes for attack.hold_months, then exit (fixed $50 bond and pos_seats), against the $10k target.

**Assumptions.**
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `attack.p_detect_seat` = 0.0 (§9: only provable fraud burns a pledge; reading or withholding through a seat is not provable fraud)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- Capital comes back when the seat is released; only slippage, fees, carry and any slash are lost (Gans and Halaburda: an attack is cheap when the capital is recoverable).

**Metric.** exit loss, fixed $50 bond at default depth. **Pass threshold:** >= $10,000.

**Result.** Purchase cost overstates security. The $50 bond needs $11,574 up front but loses the attacker only $2,904 once it sells back (with other traders reverting 10% a day); pos_seats at the default stake loses $5,918 of $50,000. Report the loss, and judge it against the gain (Q9), not against $10k.

| design | others revert a day | capital paid | exit loss |
|---|---|---|---|
| $50 bond | 0% | $11,574 | $1,029 |
| $50 bond | 10% | $11,574 | $2,904 |
| $50 bond | 100% | $11,574 | $2,979 |
| pos_seats at $50,000 | - | $50,000 | $5,918 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): holds below 25,372, breaks above; `seats.honest_seats` (unmeasured, default 200, measure): breaks below 402, holds above.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pool.revert_per_day`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q8

### X2. Slow accumulation premium

**Question.** Cost over spot value when buying seat collateral over 1, 7, 30, 90 days.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)

**Metric.** paid / spot value at N = 30 days, default reversion. **Pass threshold:** >= 1.25, else drop the 'gets harder as they drive UNB up' claim.

**Result.** Spread over 30 days the attacker pays 1.045x spot for $10,000 of $50 bonds at $100,000 depth: the 'harder as they drive it up' effect is a one-day effect and disappears with patience.

| days | no other traders | others revert 10%/day | full reversion |
|---|---|---|---|
| 1 | 1.157 | 1.157 | 1.157 |
| 7 | 1.056 | 1.056 | 1.057 |
| 30 | 1.045 | 1.045 | 1.045 |
| 90 | 1.043 | 1.043 | 1.043 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** no single input flips it; all 4 dependent inputs at their worst ends together flip it to holds.

Unmeasured inputs it reads (180 swept): `pool.depth_usd`, `pool.revert_per_day`, `pool.twap_days`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q9

### X3. Issuance wash by role set

**Question.** Profit per $1 self-paid when issuance (or an earned-only release) pays per paid dollar, for role sets {route}, {route, site}, {route, site, holders}.

**Assumptions.**
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- Self-payment loses only the shares paid to roles the payer does not own (A16; Lean wash_* theorems).
- Draft 51 mints nothing (§7), so the wash pays only under paid_use issuance or Q14's earned-only release.

**Metric.** best profit per $1 self-paid at issuance.per_paid_usd, without attestation. **Pass threshold:** < 0.

**Result.** Owning route, site and holders, a self-payer loses nothing, so any issuance per paid dollar is profit: +0.820 per $1 at $1.00 of UNB per paid dollar. Draft 51 (no issuance) is safe. An earned-only release (Q14) is safe only if it counts dollars from attested unrelated payers.

| UNB issued per paid $ | {route} | {route, site} | {route, site, holders} |
|---|---|---|---|
| $0.00 | -0.450 | -0.150 | -0.100 |
| $0.05 | -0.480 | -0.180 | -0.130 |
| $0.10 | -0.430 | -0.130 | -0.080 |
| $0.50 | -0.030 | +0.270 | +0.320 |
| $1.00 | +0.470 | +0.770 | +0.820 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `issuance.per_paid_usd` (unmeasured, default 1, decide): holds below 0.18, breaks above.

Unmeasured inputs it reads (180 swept): `gas.lines_per_claim`, `issuance.per_paid_usd`.

Settle it first: decide `issuance.per_paid_usd`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q12

### X4. Grant farming: G x P(vest) - entry cost

**History.** grant farming; no grants since spec §70.1 and §76.

**Question.** Farmer profit per identity for a starter grant G, and the largest grant that is not farmed, by identity rule.

**Assumptions.**
- `grant.usd` = 20.0 (assumption: starter grant per identity (Q3 needs $40 to deter a $20 fraud))
- `grant.p_vest_farmer` = 0.9 (assumption: a farmer meets the vest condition (self-paid records satisfy it, N1))
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.personhood_usd` = 5.0 (assumption: grey-market price of one verified person)
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))

**Metric.** farmer profit per identity at grant.usd, self-paid record. **Pass threshold:** < 0.

**Result.** A $20.00 grant vesting for the farmer 90% of the time earns $17.96 per identity with a self-paid record. The largest safe grant is the entry cost over P(vest): cents without personhood, about $5.60 with it.

| identity rule | entry cost | farmer profit per id | largest safe grant |
|---|---|---|---|
| none | $0.04 | $17.96 | $0.05 |
| record, self-paid | $0.04 | $17.96 | $0.05 |
| record, paid to others | $0.24 | $17.76 | $0.27 |
| personhood | $5.04 | $12.96 | $5.60 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (3 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): `grant.p_vest_farmer`, `grant.usd`, `identity.capital_apr`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q16; Q3

## Dynamic token flywheel vs pos_seats security, F1-F6

### F1. The race: does seat stake grow as fast as the map value?

**History.** flywheel vs seat security, seats removed by spec §51; the current loops are V9.

**Question.** As the flywheel grows the map, does earned seat stake keep CoC/PfC >= 1.5? Ratio over 60 months, its minimum, first and last month below 1.5, for slow / base / fast flywheels.

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's registry (`map.sites0` hosts x `map.routes_per_site`, month 0 only) with 20 contributors and today's measured demand (MAU, inflow, churn, calls, learns and share rate from prod telemetry, 26 Oct 2026), and grows by the two-sided model (G1) toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf over that web) on mapped sites, starting at the measured 5.8%.
- Per-seat fee (`seats.fee_rule` = least, a proposal from the design-variables run): every seat pays ceil(1.5 x rebuild / 3) less gas per key version, so reading a route through seats costs at least 1.5x its rebuild cost (formal/UnbDesign.lean minFee_meets, branch analysis/design-variables-2026-10-26); that term is added to the stake's CoC/PfC at every month. `none` = Draft 51.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).
- Release = issuance.per_paid_usd / launch price UNB per verified paid dollar (Q14's rule), capped by the halving budget; the founder takes at most `founder_cap` of a release and, as an insider, does not stake (Q11 ban). Others stake earned.stake_share; a contributor who leaves takes its stake.
- Map value = routes x the measured rebuild cost per route (35 live sites, 26 Oct 2026; `mapvalue.regime`: scripted $0.00017 or model-driven $0.126): a copier pays no more than relearning the routes. CoC/PfC = Q9's worst case over attacker stake, read keys and exit, no slash; pool depth moves as sqrt(price).
- All paid use is from attested unrelated payers. Washed paid use would raise issuance and the anchor for free (X3).

**Metric.** lowest CoC/PfC after month 12, base flywheel, central path. **Pass threshold:** >= 1.5.

**Result.** Yes at the scripted rebuild cost: the map is worth only $0.11 at month 0 and $1.29 at month 59, so earned stake and per-seat fees stay ahead; CoC/PfC is 118.218 at month 12. It peaks at 120.56 in month 7, while paid use grows fast and momentum lifts price 9.9x over the anchor, then falls to 117.08 by month 59 as growth slows, the premium fades, the halving (month 48) halves new stake and churn takes stake out (0.3% of circulating UNB is staked at month 59). At maturity both sides scale with paid use, so the ratio tends to (staked share) x band x annual paid use / map value; speed changes when, not whether.  Over 40 price-shock seeds the base ratio at month 59 is 113.92 / 116.75 / 123.44 (p10 / p50 / p90); 0% of seeds end below 1.5. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 12 is 1.503. The ratio includes the per-seat fee (`seats.fee_rule` = least): t x (fee + gas) / rebuild = 105.9 scripted and 1.5 model-driven at every month, on top of the stake's CoC/PfC. Stake alone (Draft 51, no fee) gives a lowest after month 12 of 7.457 scripted and 0.003 model-driven.

| number | value |
|---|---|
| lowest CoC/PfC after month 12, slow / base / fast | 106.738 / 113.339 / 205.672 |
| peak CoC/PfC, base | 120.56 (month 7) |
| CoC/PfC at month 59, slow / base / fast | 106.74 / 117.08 / 3499.85 |
| staked share of circulating UNB, month 59 | 0.3% |
| lowest CoC/PfC after month 12, base, scripted / model-driven | 113.339 / 1.503 |

| flywheel | m12 | m24 | m36 | m48 | m59 | lowest (month) | lowest after m12 | first below 1.5 | last below 1.5 | months >= 1.5 | lowest after m12, 40 seeds p10/p50/p90 | m59, 40 seeds p10/p50/p90 | seeds below 1.5 at m59 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| slow | 108.20 | 106.94 | 106.78 | 106.76 | 106.74 | 106.738 (m59) | 106.738 | never | never | 60 of 60 | 106.337 / 106.458 / 106.615 | 106.50 / 106.71 / 107.21 | 0% |
| base | 118.22 | 113.34 | 114.22 | 115.70 | 117.08 | 109.287 (m0) | 113.339 | never | never | 60 of 60 | 109.789 / 111.278 / 112.592 | 113.92 / 116.75 / 123.44 | 0% |
| fast | 205.67 | 263.95 | 516.14 | 1778.42 | 3499.85 | 109.287 (m0) | 205.672 | never | never | 60 of 60 | 166.136 / 193.743 / 241.209 | 2340.06 / 3438.91 / 5923.84 | 0% |

| month | contributors | routes | demand covered | agents | paid $/month | price / launch | premium over anchor | staked / circulating | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 19 | 643 | 6% | 240 | $7.24 | 1.0x | 57.54 | 0.0% | $1.86 | $0.11 | 109.287 |
| 6 | 10 | 2,723 | 20% | 338 | $35.61 | 1.1x | 12.77 | 0.0% | $33.97 | $0.46 | 120.537 |
| 12 | 6 | 4,317 | 22% | 549 | $60.34 | 0.5x | 3.62 | 0.1% | $45.34 | $0.73 | 118.218 |
| 18 | 5 | 5,387 | 23% | 702 | $65.57 | 0.3x | 1.72 | 0.1% | $37.59 | $0.92 | 114.079 |
| 24 | 4 | 5,987 | 24% | 787 | $68.90 | 0.2x | 1.27 | 0.2% | $38.00 | $1.02 | 113.339 |
| 30 | 3 | 6,373 | 24% | 840 | $71.81 | 0.2x | 1.13 | 0.2% | $41.89 | $1.08 | 113.605 |
| 36 | 3 | 6,668 | 24% | 880 | $74.62 | 0.2x | 1.07 | 0.2% | $47.30 | $1.13 | 114.216 |
| 42 | 3 | 6,924 | 24% | 913 | $77.35 | 0.2x | 1.05 | 0.3% | $53.39 | $1.18 | 114.942 |
| 48 | 3 | 7,160 | 25% | 944 | $80.02 | 0.2x | 1.04 | 0.3% | $59.82 | $1.22 | 115.697 |
| 54 | 3 | 7,385 | 25% | 973 | $82.61 | 0.2x | 1.04 | 0.3% | $66.45 | $1.26 | 116.454 |
| 59 | 4 | 7,566 | 25% | 996 | $84.72 | 0.2x | 1.04 | 0.3% | $72.10 | $1.29 | 117.079 |

| assumption (unmeasured or swept) | lowest after m12 | highest | m59 | last below 1.5 | contributors m59 | agents m59 |
|---|---|---|---|---|---|---|
| `map.ceiling_sites` = 33,900,000 | 118.781 | 130.66 | 126.60 | never | 5 | 1,129 |
| `map.ceiling_sites` = 216,700,000 | 113.339 | 120.56 | 117.08 | never | 4 | 996 |
| `map.ceiling_sites` = 1,494,915,628 | 110.274 | 114.64 | 112.13 | never | 3 | 901 |
| `mapvalue.regime` = scripted | 113.339 | 120.56 | 117.08 | never | 4 | 996 |
| `mapvalue.regime` = model | 1.503 | 1.51 | 1.51 | never | 2 | 388 |
| `flywheel.agent_market` = 100,000 | 113.205 | 120.45 | 116.76 | never | 3 | 977 |
| `flywheel.agent_market` = 1,000,000 | 113.339 | 120.56 | 117.08 | never | 4 | 996 |
| `flywheel.agent_market` = 10,000,000 | 113.352 | 120.57 | 117.11 | never | 4 | 998 |
| `flywheel.contributor_pool` = 1,000 | 113.328 | 120.56 | 117.05 | never | 4 | 995 |
| `flywheel.contributor_pool` = 10,000 | 113.338 | 120.56 | 117.08 | never | 4 | 996 |
| `flywheel.contributor_pool` = 100,000 | 113.339 | 120.56 | 117.08 | never | 4 | 996 |
| `market.contributors` = 5 | 108.470 | 111.35 | 111.35 | never | 2 | 575 |
| `market.contributors` = 20 | 113.339 | 120.56 | 117.08 | never | 4 | 996 |
| `market.contributors` = 200 | 358.080 | 543.83 | 380.47 | never | 70 | 14,828 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 42 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`, `seats.fee_rule`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis flywheel brief, 26 Oct

### F2. Weak point: early, hype peak or mature?

**History.** flywheel vs seat security, seats removed by spec §51.

**Question.** Where in the flywheel curve is CoC/PfC lowest: early (before the speculative premium peaks), at the hype peak, while growing, or mature (paid use growing under 5% a month)?

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.

**Metric.** lowest CoC/PfC outside the early phase, base, central. **Pass threshold:** >= 1.5.

**Result.** The hype peak phase is the weakest (109.287 (m0)). There is no early phase: the premium peaks at once. The speculative premium peaks in month 0 (57.5x the anchor) with stake still small; at the hype peak the ratio is 109.287 (m0). The growth phase is the strongest: stake has accumulated and momentum still lifts price. Outside the early phase the low is 109.29 (hype peak, month 0). In a fast flywheel the mature phase is the second weak point (-): growth stops, the premium goes, the halving cuts new stake and churn removes it. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 0 is 1.503.

| flywheel | lowest early | lowest at hype peak (+-3 months) | lowest growing | lowest mature | premium peaks in month | weakest phase | strongest phase |
|---|---|---|---|---|---|---|---|
| slow | - | 107.030 (m1) | 108.101 (m4) | 106.738 (m59) | 0 | mature | hype peak |
| base | - | 109.287 (m0) | 119.009 (m4) | 113.339 (m24) | 0 | hype peak | growth |
| fast | - | 109.287 (m0) | 195.812 (m5) | - | 1 | hype peak | growth |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 28 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`, `seats.fee_rule`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis flywheel brief, 26 Oct

### F3. Crash: an 80% fall at the worst point, does the flywheel stall or recover?

**History.** flywheel vs seat security, seats removed by spec §51.

**Question.** Inject shock.crash (-80%) at the month where it does most damage: do contributors leave, does the map decay, and how many months until CoC/PfC is back?

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Transient: the fall hits the speculative premium, which mean-reverts at `hype_persist`. Permanent: the market re-rates the value band down by the same 80% for good (the stress case).

**Metric.** months until CoC/PfC is back to min(1.5, 90% of the no-crash path), transient crash at the worst month. **Pass threshold:** <= 12 months.

**Result.** An 80% fall at the worst point (month 48, searched months 3-48) is recovered in 1 months; earlier speculative falls recover CoC/PfC in 1 / 1 / 1 months (falls in month 12 / 24 / 36) but leave fewer contributors for good; a lasting re-rating stalls the flywheel. At month 48 CoC/PfC drops with the price at once (115.70 to 107.84) because stake is UNB and the prize is dollars. Contributors fall up to 4% below the no-crash path as pay drops under reservation, taking their stake with them (contributors back in 0 months to 90% of the path). The map does not decay (at most 68.9% of routes unmaintained: one contributor keeps 500); it is 1% smaller only because fewer routes are added, and agents dip 1%. CoC/PfC back in 1 months (ends at 114.28). If the market re-rates usage for good (band 20x to 4x), contributors fall 7% below the path, CoC/PfC ends at 108.05 (CoC/PfC back in 1 months); contributors end under half the no-crash path for a re-rating in month none. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 12 is 1.503.

| number | value |
|---|---|
| worst crash month | 48 |
| months to recover CoC/PfC, transient / permanent | 1 / 1 |
| contributors lost, transient / permanent | 4% / 7% |

| crash month | kind | CoC/PfC that month | no-crash CoC/PfC | contributors lost vs no-crash | routes lost | agents lost | months until contributors back to 90% | months until CoC/PfC back | CoC/PfC m59 | outcome |
|---|---|---|---|---|---|---|---|---|---|---|
| 12 | transient | 108.349 | 118.218 | 4% | 2% | 2% | 0 | 1 | 116.89 | recovers |
| 12 | permanent | 108.349 | 118.218 | 11% | 5% | 5% | never | 1 | 107.95 | lower path |
| 24 | transient | 107.373 | 113.339 | 4% | 1% | 1% | 0 | 1 | 116.89 | recovers |
| 24 | permanent | 107.373 | 113.339 | 10% | 4% | 3% | 0 | 1 | 107.99 | recovers |
| 36 | transient | 107.549 | 114.216 | 4% | 1% | 1% | 0 | 1 | 116.52 | recovers |
| 36 | permanent | 107.549 | 114.216 | 9% | 2% | 2% | 0 | 1 | 108.02 | recovers |
| 48 | transient | 107.845 | 115.697 | 4% | 1% | 1% | 0 | 1 | 114.28 | recovers |
| 48 | permanent | 107.845 | 115.697 | 7% | 1% | 1% | 0 | 1 | 108.05 | recovers |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: Lewis flywheel brief, 26 Oct

### F4. Stalled flywheel (Helium case): contributors come, paid demand does not

**History.** flywheel vs seat security, seats removed by spec §51.

**Question.** Paid demand stays at the pilot (agents do not grow). What happens to CoC/PfC, price and contributors under the earned-only rule, and under a Helium-style schedule that releases the budget whatever is paid?

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's registry (`map.sites0` hosts x `map.routes_per_site`, month 0 only) with 20 contributors and today's measured demand (MAU, inflow, churn, calls, learns and share rate from prod telemetry, 26 Oct 2026), and grows by the two-sided model (G1) toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf over that web) on mapped sites, starting at the measured 5.8%.
- Per-seat fee (`seats.fee_rule` = least, a proposal from the design-variables run): every seat pays ceil(1.5 x rebuild / 3) less gas per key version, so reading a route through seats costs at least 1.5x its rebuild cost (formal/UnbDesign.lean minFee_meets, branch analysis/design-variables-2026-10-26); that term is added to the stake's CoC/PfC at every month. `none` = Draft 51.
- Third case: the Helium schedule with a sticky speculative premium (`hype_persist` 0.98): holders keep paying the launch price for a while although usage is flat.

**Metric.** highest CoC/PfC in 60 months, Helium-style schedule, flat demand. **Pass threshold:** >= 1.5.

**Result.** Earned-only is Helium-proof and stalls instead: with paid use flat at $7.24 a month the release is 7k UNB a month, pay per contributor stays under reservation, contributors fall from 19 to 1, and CoC/PfC never passes 132.673. Under a Helium-style schedule the budget pays out anyway: contributors grow to 37 by month 7, the map grows to 5,100 routes (worth $0.87 to copy), but the anchor is still 20x a flat $86.90 a year spread over 663M UNB, so price falls to 0.0070x launch, stake to $263.06, CoC/PfC to 152.3252, and contributors leave (3 at month 59). With sticky hype the Helium story plays out: contributors reach 135 and routes 69,996, then the premium decays and CoC/PfC peaks at 41697.607. At the scripted rebuild cost that map is cheap enough for the stake to cover it. Priced model ($0.13 a route), the highest CoC/PfC is 1.530 earned-only, 28.778 Helium-style, 57.616 with sticky hype.

| case | month | contributors | routes | paid $/month | UNB released that month | price / launch | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|
| earned-only, flat demand | 0 | 19 | 643 | $7.24 | 0.01M | 1.000x | $1.86 | $0.11 | 109.287 |
| earned-only, flat demand | 6 | 10 | 2,767 | $25.40 | 0.03M | 0.520x | $15.73 | $0.47 | 112.558 |
| earned-only, flat demand | 12 | 6 | 4,090 | $25.97 | 0.03M | 0.139x | $7.22 | $0.70 | 107.956 |
| earned-only, flat demand | 24 | 2 | 3,847 | $20.00 | 0.02M | 0.048x | $3.24 | $0.65 | 106.871 |
| earned-only, flat demand | 36 | 2 | 3,280 | $18.81 | 0.02M | 0.044x | $3.17 | $0.56 | 107.017 |
| earned-only, flat demand | 59 | 1 | 2,862 | $18.71 | 0.02M | 0.044x | $3.76 | $0.49 | 107.425 |
| Helium-style schedule, flat demand | 0 | 19 | 643 | $7.24 | 10.42M | 1.000x | $2,682 | $0.11 | 5058.661 |
| Helium-style schedule, flat demand | 6 | 37 | 4,310 | $27.88 | 10.42M | 0.367x | $6,248 | $0.73 | 1883.837 |
| Helium-style schedule, flat demand | 12 | 30 | 8,830 | $31.79 | 10.42M | 0.082x | $2,149 | $1.50 | 400.720 |
| Helium-style schedule, flat demand | 24 | 13 | 13,502 | $26.23 | 10.42M | 0.017x | $624.24 | $2.30 | 161.247 |
| Helium-style schedule, flat demand | 36 | 6 | 11,819 | $22.04 | 10.42M | 0.010x | $421.18 | $2.01 | 148.463 |
| Helium-style schedule, flat demand | 59 | 3 | 6,739 | $19.88 | 5.21M | 0.007x | $263.06 | $1.15 | 152.325 |
| Helium-style, sticky hype | 0 | 19 | 643 | $7.24 | 10.42M | 1.000x | $2,682 | $0.11 | 5058.661 |
| Helium-style, sticky hype | 6 | 51 | 4,590 | $28.23 | 10.42M | 5.397x | $98,986 | $0.78 | 30070.812 |
| Helium-style, sticky hype | 12 | 97 | 13,304 | $34.05 | 10.42M | 3.255x | $107,741 | $2.26 | 11358.259 |
| Helium-style, sticky hype | 24 | 133 | 43,585 | $40.94 | 10.42M | 1.131x | $54,377 | $7.41 | 1839.394 |
| Helium-style, sticky hype | 36 | 88 | 68,884 | $36.14 | 10.42M | 0.294x | $14,874 | $11.71 | 393.026 |
| Helium-style, sticky hype | 59 | 16 | 42,452 | $24.58 | 5.21M | 0.038x | $1,506 | $7.22 | 148.894 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 33 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.halving_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.coverage0`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.share_rate`, `identity.capital_apr`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`, `seats.fee_rule`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis flywheel brief, 26 Oct; Helium (HNT) 2021-22: hotspots grew ~10x while data credits stayed small

### F5. Speed and price multiple needed for CoC/PfC >= 1.5 after month 12

**History.** flywheel vs seat security, seats removed by spec §51.

**Question.** Minimum flywheel speed (contributors a month, paid-use growth) and minimum value/usage band (price multiple) for CoC/PfC >= 1.5 at every month after month 12. Compare Q14 (UNB would need 9-23x the launch price).

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's registry (`map.sites0` hosts x `map.routes_per_site`, month 0 only) with 20 contributors and today's measured demand (MAU, inflow, churn, calls, learns and share rate from prod telemetry, 26 Oct 2026), and grows by the two-sided model (G1) toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf over that web) on mapped sites, starting at the measured 5.8%.
- Per-seat fee (`seats.fee_rule` = least, a proposal from the design-variables run): every seat pays ceil(1.5 x rebuild / 3) less gas per key version, so reading a route through seats costs at least 1.5x its rebuild cost (formal/UnbDesign.lean minFee_meets, branch analysis/design-variables-2026-10-26); that term is added to the stake's CoC/PfC at every month. `none` = Draft 51.

**Metric.** lowest CoC/PfC after month 12 at the top of Lewis's band (30x), base speed. **Pass threshold:** >= 1.5.

**Result.** Holding 1.5 from month 12 needs a value band of 1x or less (search floor) annual paid use at base speed (Lewis's KPI: 10-30x); that puts UNB at 0x the launch price in month 24, against Q14's met / met / met for a static map at 1k / 10k / 100k agents, because here the map grows while stake starts at zero. Speed alone: 0.25x or less (grid floor) at 20x, 0.25x or less (grid floor) at 30x; faster flywheels lift the early ratio with momentum but saturate the market and lose it at maturity (F1). Relaxing the start helps most: from month 24 the base flywheel needs 1x or less (search floor), from month 36 1x or less (search floor). Base speed means about -0.6 contributors added a month and paid use growing 9.8% a month over the first 24 months. Priced model ($0.13 a route), holding 1.5 from month 12 at base speed needs a band of 1x or less (search floor).

| number | value |
|---|---|
| band needed from month 12 / 24 / 36, base | 1x / 1x / 1x |
| price at month 24 with the month-12 band | 0x launch (Q14: met / met / met) |
| speed needed at 30x band, from month 12 / 24 / 36 | 0.25x or less (grid floor) / 0.25x or less (grid floor) / 0.25x or less (grid floor) |
| base: contributors a month, paid growth a month (m0-24) | -0.6, 9.8% |

| CoC/PfC >= 1.5 at every month | slow (0.5x): band needed | base (1x) | fast (2x) | 4x |
|---|---|---|---|---|
| after month 12 | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 1x-7x launch) |
| after month 24 | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 1x-7x launch) |
| after month 36 | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 0x-0x launch) | 1x (price 3x-7x launch) |

| CoC/PfC >= 1.5 at every month | value band | speed needed | contributors added a month (m0-24) | paid-use growth a month (m0-24) |
|---|---|---|---|---|
| after month 12 | 10x | 0.25x | -0.7 | -1.9% |
| after month 12 | 20x | 0.25x | -0.7 | -1.9% |
| after month 12 | 30x | 0.25x | -0.7 | -1.9% |
| after month 24 | 10x | 0.25x | -0.7 | -1.9% |
| after month 24 | 20x | 0.25x | -0.7 | -1.9% |
| after month 24 | 30x | 0.25x | -0.7 | -1.9% |
| after month 36 | 10x | 0.25x | -0.7 | -1.9% |
| after month 36 | 20x | 0.25x | -0.7 | -1.9% |
| after month 36 | 30x | 0.25x | -0.7 | -1.9% |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 41 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`, `seats.fee_rule`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis flywheel brief, 26 Oct; Q14

### F6. Which single lever moves CoC/PfC most?

**History.** flywheel vs seat security, seats removed by spec §51.

**Question.** Sensitivity ranking over stake share, fee, value/usage band, founder cap, resample policy, provable-fault detection and issuance per paid dollar; flag any lever washable without attested payers.

**Assumptions.**
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- `flywheel.value_band` = 20.0 (Lewis 26 Oct: KPI token value / annual paid use, band 10-30x (his target band; what the market pays is not measured))
- `flywheel.launch_float_unb` = 100000000 (assumption: UNB circulating at launch = the pool's UNB side ($100k / $0.001))
- `flywheel.hype_persist` = 0.85 (assumption: monthly persistence of the speculative premium (log price over the anchor))
- `flywheel.hype_gain` = 1.0 (assumption: momentum, log premium added per unit of log growth in paid use)
- `flywheel.noise_vol` = 0.15 (assumption: monthly log-price shock beyond anchor and momentum (questions use the noise-free path))
- `flywheel.contributor_speed` = 0.15 (assumption: most a contributor base can grow in a month by referral when pay is far above reservation)
- `flywheel.organic_contributors` = 2.0 (assumption: contributors a month who arrive without referral, at full attraction)
- `flywheel.entry_cost_usd` = 600.0 (assumption: one-off cost to start contributing (time to learn, a browser box))
- `flywheel.payback_months` = 6.0 (assumption: months a contributor allows to earn back the entry cost; reservation pay = entry / payback)
- `flywheel.elasticity` = 1.0 (assumption: elasticity of contributor attraction to pay / reservation pay)
- `flywheel.churn` = 0.05 (assumption: monthly churn at pay = reservation (doubles when pay collapses, 0 when far above))
- `flywheel.contributor_pool` = 100000 (assumption: people who could ever contribute; needs Lewis's number)
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a paid contributor adds a month (finding sites, checking routes); hi = one serial scripted worker's machine limit, 30.44 days / 35.8 s wall per kept route (unbrowse-papers-prop sim/rebuild-2026-10-26/README.md). Contributors add routes only down to the depth where expected paid use covers learn + gas + upkeep (headline.flywheel_path frontier))
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Provable-fault detection here is `pos.p_detect_read`: the chance a key read is attributed and slashed. Today it is 0 (reading signs nothing, Q8); it needs traitor-traceable key shares or canary routes, not yet designed.
- Washable: a lever that raises the ratio by raising measured paid use or issuance, which a self-payer owning route, site and holders can produce at no cost (X3).

**Metric.** best lowest CoC/PfC after month 12 any single lever reaches in its range, base, central. **Pass threshold:** >= 1.5.

**Result.** The top lever is launch float (not in brief) (swing 0.79 in log CoC/PfC); it is not washable. The top lever that cannot be washed is launch float (not in brief) (0.79). Default: lowest after month 12 113.339, after month 36 114.22. At least one lever in its range lifts the lowest ratio after month 12 to 1.5 (best 206.925). Fee level, the value band and issuance per paid dollar all act through measured paid use, so a self-payer inflates them for free unless only attested unrelated payers count (X3). Read detection is the only lever that changes the attack's price rather than the stake: at 50% attribution the slash alone is half the stake.

| number | value |
|---|---|
| top lever | launch float (not in brief) (washable: no) |
| top unwashable lever | launch float (not in brief) |
| best single-lever lowest after m12 | 206.925 |

| rank | lever | range | lowest after m12 (low / high) | lowest after m36 (low / high) | swing (log, larger column) | washable without attested payers |
|---|---|---|---|---|---|---|
| 1 | launch float (not in brief) | `flywheel.launch_float_unb` 10000000 to 300000000 | 206.925 / 108.296 | 239.85 / 108.53 | 0.79 | no |
| 2 | fee level | `fees.fee_usd` 0.001 to 0.05 | 106.223 / 164.539 | 106.23 / 188.47 | 0.57 | yes |
| 3 | issuance per paid dollar | `issuance.per_paid_usd` 0.25 to 4.0 | 107.631 / 143.865 | 107.84 / 148.72 | 0.32 | yes |
| 4 | provable-fault detection (reads attributable) | `pos.p_detect_read` 0.0 to 0.5 | 113.339 / 150.601 | 114.22 / 155.86 | 0.31 | no |
| 5 | contributor churn (not in brief) | `flywheel.churn` 0.02 to 0.1 | 128.204 / 108.342 | 137.83 / 108.70 | 0.24 | no |
| 6 | stake share | `earned.stake_share` 0.25 to 0.9 | 109.610 / 119.308 | 110.05 / 120.89 | 0.09 | no |
| 7 | value / usage band | `flywheel.value_band` 10.0 to 30.0 | 109.502 / 117.403 | 109.87 / 118.94 | 0.08 | yes |
| 8 | resample policy | `pos.resample` epoch to version | 106.992 / 113.339 | 107.12 / 114.22 | 0.06 | no |
| 9 | founder cap | `flywheel.founder_cap` 0.05 to 0.48 | 113.599 / 113.278 | 114.36 / 114.18 | 0.00 | no |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 43 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.fee_elasticity`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`, `seats.fee_rule`.

Settle it first: decide `seats.fee_rule`.
Source: Lewis flywheel brief, 26 Oct

## The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding (R1); ring seats as the map grows (R2)

### R1. Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids

**History.** ring seats, removed by spec §51.

**Question.** Seats are the 5 ring positions nearest a route and positions are H(agentId). With capture counted without replacement, holders shared by nearby routes, and ERC-8004's sequential agentId, what does reading one chosen route cost an attacker, against relearning it?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `identity.sponsored_writes` = 3 (Annex B)
- `identity.sponsor_budget_day` = 50.0 (Annex B)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- ERC-8004 (github.com/ethereum/ERCs ERCS/erc-8004.md, fetched 2026-10-26): 'agentId: The ERC-721 tokenId assigned incrementally by the registry'; register() returns it. So an id cannot be picked or ground offline, but the next id and its position are public before registering: register, keep the id only if its position lands among the target's 5 nearest, else abandon it. An abandoned id has no seat record, so it never sits on the ring.
- Each registration is one Arc write at `ring.register_usd`; a kept id's record is self-paid (A16), so it costs only the carry on its call deposit. The attacker's 3 domains for self-paid records are a fixed monthly cost shared by every route it targets and are left out of the per-route figure.
- Honest positions are uniform; the attacker targets one route at a time. Kept ids also hold seats on the routes next to the target (shared holders), a bonus not counted here.
- Relearning one route costs the measured rebuild per route in the chosen regime (`mapvalue.regime`: scripted $0.00017 or model-driven $0.126, 35 live sites, 26 Oct 2026); this per-route comparison does not depend on map size. The realised-share Monte Carlo uses the routes at the peak month, capped at 5,000: once each position holds many routes the spread is set by positions, not routes. R2 follows the ring as the map grows.

**Metric.** cost to read one chosen route by grinding / cost to relearn it. **Pass threshold:** >= 1.5 (CoC/PfC margin).

**Result.** Placement cannot be ground offline: ERC-8004 hands out agentId from a counter, so the paper's 'fixed at H(agentId)' holds against choosing an id. It does not stop register-and-discard: the next id's position is public, so reading one chosen route takes about 217 registrations at 200 honest positions (13H/12; Monte Carlo agrees), $1.30 with paid writes, 7676.1x the measured $0.00017 it costs to relearn a route (scripted rebuild). The other regime: 10.4x against $0.13 (model). Grinding pays on any route that costs more than $0.87 to relearn. If registration is gas-sponsored the writes are free to the attacker, up to about 38 chosen routes a day on the $50 sponsor budget. Capture odds are hypergeometric; at the S2 sizes they differ from the binomial by at most 2 points (20 honest, 10 attackers: 19.1% vs 21.0%). Shared holders widen what one ring gives: 200 attacker positions expect 50% of 5,000 routes but get 47.4% to 51.9% (p10-p90), 2.5x the spread of independent routes.

| number | value |
|---|---|
| ERC-8004 agentId | sequential registry counter (not chosen, not offline-grindable) |
| registrations to read one chosen route | 217 |
| cost to read one chosen route, paid writes | $1.30 |
| rebuild cost per route (measured), scripted / model-driven | $0.00017 / $0.13 |
| grind cost / rebuild, scripted / model-driven | 7676.07 / 10.36 |
| chosen routes a day if registration is sponsored | 38 |
| attacker positions for 50% (hypergeometric) | 200 |
| realised share at that count, p10-p90 | 47.4% - 51.9% |

| honest positions | attacker positions | expected share captured (hypergeometric) | binomial (old) | realised share on one ring, p10 / p50 / p90 (40 rings, 5,000 routes) | p10-p90 half-width if routes were independent |
|---|---|---|---|---|---|
| 20 | 10 | 19.1% | 21.0% | 11.6% / 19.8% / 32.2% | +/- 0.7% |
| 20 | 30 | 69.0% | 68.3% | 62.5% / 68.2% / 78.9% | +/- 0.8% |
| 200 | 100 | 20.8% | 21.0% | 18.2% / 21.4% / 23.1% | +/- 0.7% |
| 200 | 200 | 50.0% | 50.0% | 47.4% / 49.3% / 51.9% | +/- 0.9% |
| 200 | 300 | 68.3% | 68.3% | 65.0% / 68.1% / 70.8% | +/- 0.8% |
| 2,000 | 3,000 | 68.3% | 68.3% | 67.0% / 68.4% / 69.2% | +/- 0.8% |

| honest positions | registrations per chosen route (13H/12) | Monte Carlo (2,000 rings) | cost to read one chosen route | / rebuild cost per route | routes worth more to relearn than this are cheaper to steal |
|---|---|---|---|---|---|
| 20 | 22 | 22 | $0.13 | 793.71x | $0.09 |
| 200 | 217 | 212 | $1.30 | 7676.07x | $0.87 |
| 2,000 | 2,167 | 2,163 | $13.00 | 76499.60x | $8.67 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 4 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `identity.capital_apr`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds

### R2. Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map

**History.** ring seats, removed by spec §51.

**Question.** As the map grows from month 0 toward the indexable web, each honest ring position holds key shares for k = 5R/N routes. What does an attacker pay to hold 3 of 5 seats on half the routes (register attacker positions, each with a seat record), and is that still 1.5x half the map's rebuild value, scripted and model-driven?

**Assumptions.**
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund51.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (model input only: the client suggests no price since spec §77 (1 Nov 2026); kept at the old illustrative $0.01 (Draft 50 used $0.0001))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `seats.fee_rule` = least (proposal, not adopted (notes/design-variables.md §6.1 and formal/UnbDesign.lean minFee_meets / minFee_least on branch analysis/design-variables-2026-10-26): least = every seat pays, per key version, the least fee that makes t seats cost pos.coc_pfc_margin x the rebuild cost of the route's class, ceil(1.5 x rebuild / 3) micro-dollars, less the gas the seat's write already burns (floor 0): $0 scripted, $0.057 + $0.006 gas model-driven. none = Draft 51 (no per-seat fee))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `growth.agents0` = 240 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json; people, internal and bots excluded): MAU 240 (distinct users active in 30 days); lo = WAU 98)
- `growth.inflow_month` = 105 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26: 105 people whose first tool call succeeded (activated) in 30 days (18,960 visits, 196 sign-ups, 0 paid); lo = 44 in the 14 days to 2026-10-12 (memory-index obs 6afd453841bd) x 30/14; hi = 59 in the 14 days to 2026-10-26 x 30/14)
- `growth.churn_month` = 0.92 (calc/data/telemetry-2026-10-26.json, prod admin overview 2026-10-26 weekly sign-up cohorts: share of the 2026-10-05 cohort (37 people) active in week 3 = 8.1%, so about 92% gone a month in; lo = 1 - 18.7% (2026-10-12 cohort, 75 people, week 2); hi = 1 - 1.6% (2026-09-28 cohort, 61 people, week 4). Small cohorts; free beta, payments off)
- `growth.referral_month` = 0.012 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': 2 of 73 activated people who answered said a friend; scaled to all 105 activated = 2.9 a month, / MAU 240 = 0.012 new active people per active person a month (word of mouth); lo / hi = Poisson 95% interval on 2 (0.24 to 7.2) scaled the same way)
- `growth.discovery_share` = 0.735 (calc/data/telemetry-2026-10-26.json, prod admin funnel?days=30 2026-10-26, 'how did you hear': ai 62 + search 23 + github 15 of 136 answers = 73.5% arrive through channels that index published pages (the share of inflow that scales with the published map); activated people only: 54 of 73 (74.0%); hi = activated people in the 14 days to 2026-10-26, 33 of 40 (82.5%))
- `growth.discovery_elasticity` = 1.0 (assumption: eta, how discovery inflow scales with published sites, (S / S0)^eta. 1 = every published site draws agents at today's rate per site: the early exponential phase npm, PyPI, Wikipedia, OpenStreetMap, Hugging Face and ProgrammableWeb all showed (doubling 5.7-22.3 months, calc/growth.py); below 1 = later sites are long-tail and draw less, the diminishing value Briscoe, Odlyzko and Tilly argue (IEEE Spectrum 2006, n log n not n^2). Settle by regressing monthly activations on published sites once there are 6+ months of both)
- `growth.learns_agent_month` = 1.03 (calc/data/telemetry-2026-10-26.json, prod admin overview series learn.learned: 138 routes learned by people 2026-10-10 to 2026-10-26 (17 days) = 247 a month, / MAU 240 at the end; hi = / mean MAU over the window (173))
- `growth.share_rate` = 0.217 (calc/data/telemetry-2026-10-26.json, prod admin overview series share / learn.learned, 2026-10-10 to 2026-10-26: 30 of 138 learned routes published to the public registry; lo / hi = Wilson 95% interval. The registry holds 273 user-shared tools of 643)
- `growth.coverage0` = 0.058 (calc/data/telemetry-2026-10-26.json, prod admin overview runs.capabilities, 7 days to 2026-10-26: 71 of 1,219 people's runs called a learned or public registry route (1,131 were generic scrape or web search); hi = 88 of 1,219 counting built-in site tools (hn, github, reddit, skyscanner). The share of agents' calls a route answers at month 0)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.calls_full` = 58.0 (prod admin overview 2026-10-26: 13,899 verified tool calls by people in 30 days / MAU 240 = 58 calls per active person a month (a burst made 9,913 of them in the last 3 days); lo = 72 calls by 12 calling accounts in 14 days to 2026-10-12 (memory-index obs 6afd453841bd) = 12.9 a month. Free beta calls; at a price, calls x (fee_ref / fee)^fee_elasticity)
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites). Weak evidence: the top 15 domains by people's tasks in 30 days to 2026-10-26 fit s = 0.65 (log-log slope, se 0.03; one heavy account per domain can move it; calc/data/telemetry-2026-10-26.json))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.speed` = 1.0 (assumption: flywheel speed multiplier on contributor and agent growth (slow 0.5, fast 2))
- Map size over time (M1, G1): sites(t) grows from today's registry (`map.sites0` hosts, month 0 only) by the two-sided growth model toward the indexable web (`map.ceiling_sites`, sourced range 33.9M to 1.49B), or along the old logistic curve (`map.growth`). R(t) = sites(t) x `map.routes_per_site`; honest positions N(t) = `seats.honest_seats` x (sites(t) / sites0)^`seats.holder_growth`.
- Positions for half the routes: fewest attacker positions m with hypergeometric expected capture >= 50% against N(t) honest positions (`seats_needed`); each costs one registration write plus a kept seat record (R1's carry on a call deposit).
- Half the map's value = 0.5 x R(t) x measured rebuild cost per route. A bigger map raises the prize; more honest positions (`seats.holder_growth`) raise the attacker's cost.
- Per-seat fee (`seats.fee_rule` = least, proposal from the design-variables run, not in Draft 51): reading a route needs t = 3 seats and every seat pays ceil(1.5 x rebuild / 3) less gas, plus its gas, per key version, so the attacker also pays t x (fee + gas) per route read, R(t) / 2 routes (formal/UnbDesign.lean minFee_meets; UnbSeats.attack_cost_ge_three_fees). That term scales with R like the prize, so the ratio cannot fall below 1.5 as the map grows. `none` = Draft 51 (registration and records only).

**Metric.** min over months 0..60 of (cost of positions for 50% of routes / half the map's rebuild value). **Pass threshold:** >= 1.5 (CoC/PfC margin).

**Result.** k = 5R/N grows with the map: 16 routes per honest position at month 0, 42 at month 12, 55 at month 60 and 10,459 at the ceiling (holder growth 0.5). Holding 3 of 5 seats on half the routes takes 200 attacker positions at month 0 ($1.53) and 130,114 at the ceiling ($994.57). With the per-seat fee (`seats.fee_rule` = least: $0.000 scripted, $0.057 model-driven, plus $0.006 gas per seat) the attacker also pays t x (fee + gas) on every route it reads, which grows with R like the prize: cost / prize is 134x / 1.54x at month 0 and 106x / 1.5x at the ceiling (scripted / model-driven), below 1.5 from never (to month 1,200) scripted and never (to month 1,200) model-driven. Positions alone (Draft 51, no fee) give 28x / 0.0377x at month 0 and 0.043x / 5.8e-05x at the ceiling, below 1.5 from never (to month 1,200) scripted and month 0 model-driven: the prize grows with R, the positions' cost only with N.

| number | value |
|---|---|
| k = 5R/N, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | 16 / 33 / 42 / 49 / 52 / 54 / 55 / 10,459 |
| attacker positions for 50%, month 0 / 60 / ceiling | 200 / 688 / 130,114 |
| per-seat fee, scripted / model-driven (plus gas) | $0.000 / $0.057 (+ $0.006) |
| cost / half-map, scripted, month 0 / 60 / ceiling | 134x / 114x / 106x |
| cost / half-map, model-driven, month 0 / 60 / ceiling | 1.54x / 1.51x / 1.5x |
| below 1.5 from, scripted / model-driven | never (to month 1,200) / never (to month 1,200) |
| without the fee (Draft 51): below 1.5 from, scripted / model-driven | never (to month 1,200) / month 0 |

| when | routes R | honest positions N | k = 5R/N | attacker positions for 50% | cost of those positions | seat fees on R/2, scripted | half the map, scripted | cost / prize, scripted | seat fees on R/2, model-driven | half the map, model-driven | cost / prize, model-driven |
|---|---|---|---|---|---|---|---|---|---|---|---|
| month 0 | 643 | 200 | 16 | 200 | $1.53 | $5.79 | $0.05 | 134x | $60.77 | $40.51 | 1.54x |
| month 6 | 2,723 | 412 | 33 | 412 | $3.15 | $24.50 | $0.23 | 119x | $257.28 | $171.52 | 1.52x |
| month 12 | 4,317 | 518 | 42 | 518 | $3.96 | $38.85 | $0.37 | 117x | $407.98 | $271.98 | 1.51x |
| month 24 | 5,987 | 610 | 49 | 610 | $4.66 | $53.88 | $0.51 | 115x | $565.73 | $377.15 | 1.51x |
| month 36 | 6,668 | 644 | 52 | 644 | $4.92 | $60.01 | $0.57 | 115x | $630.13 | $420.09 | 1.51x |
| month 48 | 7,160 | 667 | 54 | 667 | $5.10 | $64.44 | $0.61 | 114x | $676.65 | $451.10 | 1.51x |
| month 60 | 7,602 | 688 | 55 | 688 | $5.26 | $68.41 | $0.65 | 114x | $718.34 | $478.89 | 1.51x |
| ceiling | 272,175,200 | 130,114 | 10,459 | 130,114 | $994.57 | $2,449,577 | $23,135 | 106x | $25,720,556 | $17,147,038 | 1.5x |

| per-seat fee | holder growth | k at month 60 | k at ceiling | cost / prize < 1.5 from, scripted | cost / prize < 1.5 from, model-driven | ceiling, scripted | ceiling, model-driven |
|---|---|---|---|---|---|---|---|
| least | 0 | 190 | 6,804,380 | never (to month 1,200) | never (to month 1,200) | 106x | 1.5x |
| least | 0.5 | 55 | 10,459 | never (to month 1,200) | never (to month 1,200) | 106x | 1.5x |
| least | 1 | 16 | 16 | never (to month 1,200) | never (to month 1,200) | 134x | 1.54x |
| none | 0 | 190 | 6,804,380 | month 305 (past the 60-month horizon) | month 0 | 6.61e-05x | 8.92e-08x |
| none | 0.5 | 55 | 10,459 | never (to month 1,200) | month 0 | 0.043x | 5.8e-05x |
| none | 1 | 16 | 16 | never (to month 1,200) | month 0 | 28x | 0.0377x |

**Verdict at defaults: holds over months 0-60 (scripted rebuild, per-seat fee least): worst cost / prize 114x.**

**Status: UNDECIDED.** no single input flips it; all 40 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (180 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.contributors`, `seats.fee_rule`, `seats.holder_growth`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: Lewis 26 Oct 2026: map size is a function of time; k = 5R/N

## Proposals of 27 Oct 2026 on Draft 58: holders paid on working routes (H1, H2); capacity tied to the bond's dollar value (B1)

### H1. Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)?

**History.** key holders paid on passed lines; seats removed by spec §51, the 5% is the serving share.

**Question.** Pay the holders that served a use 5% of each passed line, out of the contributor's 60%. At the default demand path and at low demand, which routes pay a holder more than it costs to hold them, and what share of fetches lands on held routes? Against 60/30/5/5 (no holder share) and 60/30/5/5 + a 5% holder price.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `holding.cost_usd_route_month` = 0.003 (assumption: one holder's cost to hold and serve one route a month = E6's holder cost, 0.01 fee units per route-day at the $0.01 fee x 30 days (archive/sim/market_mc.py E6; lo / hi = E6's 0.001 and 1.0 fee units). Bodies are about 100 KB a domain, so storage is a negligible part (0.0001 GB); the binding cost is serving and uptime, which nobody has measured)
- `holding.demand_low_usd_month` = 20.0 (assumption: the low-demand case, paid $ a month held flat (= demand.start_usd_month's lo end, growth 0))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `market.zipf_s` = 1.1 (assumption: E6)
- `seats.holders` = 5 (Annex B)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- A route is held when one holder's expected pay, holder share x the route's fees / 5 holders, covers holding.cost_usd_route_month (E6's rule; the 3 of 5 that serve a use split it, so over time each of 5 takes a fifth).
- Route traffic is Zipf(market.zipf_s) over R(t) routes, the split's own network path (G1).
- Three demand cases: the [demand] scenario ($200 a month from month 6, +25% a month), the paid use the network model itself produces (G1, from prod telemetry), and holding.demand_low_usd_month flat.
- Holder pay is in USDC (spec §41); failed lines are not counted here (N2, E4).

**Metric.** fetches on held routes, chosen split, [demand] path month 12. **Pass threshold:** >= 90% (E6's bar).

**Result.** Yes once paid demand reaches a few thousand dollars a month; not at today's or low demand. Under 60/30/5/5 holders get nothing and no key is held at any demand (E6, N2: 0%). Under 55/30/5/5/5, at the [demand] path's month 12 ($762.94 a month paid over 4,317 routes) 76.6% of fetches land on routes that pay a holder more than $0.003 a route-month (5.4% of routes); it crosses 90% at month 21 ($5,684 a month paid), and by month 36 ($161,559 a month) 100.0%. Mean holder pay is $0.001767 a route-month at month 12 (top route $1.22, median $0.000262), $0.02 at month 24. A holder position earns $0.07 a month at month 12 against $0.12 of holding cost if it held every route it is placed on, $0.91 against $0.15 at month 24. At the paid use the network model itself produces (G1, $60.34 a month at month 12) it is 52.6%, and at $20.00 a month flat 40.2% at month 12 and 39.0% at month 36: the long tail goes unheld. Holding cost is E6's assumption ($0.003 a route-month, UNMEASURED); 90% of fetches stay held up to $0.00054 a route-month at month 12 on the [demand] path, $0.000043 at G1's paid use. The holder-price variant pays holders 4.76% of each paid dollar and lands within a point of 55/30/5/5/5. E6's own market (1M fetches over 100k routes): 96.3% of fetches covered at 5%, 98.5% at the old 10%.

| number | value |
|---|---|
| fetches held, 55/30/5/5/5, [demand] month 12 / 36 | 76.6% / 100.0% |
| fetches held, 55/30/5/5/5, G1 paid use month 12 | 52.6% |
| fetches held, 55/30/5/5/5, low demand month 12 / 36 | 40.2% / 39.0% |
| holder position $/mo vs holding cost, [demand] month 12 | $0.07 vs $0.12 |
| fetches held under 60/30/5/5 | 0% |

| demand | month | split | routes R(t) | paid $/mo | holders' pool $/mo | per holder per route-month, mean | top route | median route | routes held | fetches on held routes | per holder position $/mo | its holding cost $/mo | holding cost that still covers 90% of fetches |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [demand] path | 6 | 55/30/5/5/5 | 2,723 | $200.00 | $10.00 | $0.000735 | $0.33 | $0.000118 | 2.6% | 67.1% | $0.02 | $0.10 | $0.000218 |
| [demand] path | 6 | 60/30/5/5+5h | 2,723 | $200.00 | $9.52 | $0.0007 | $0.31 | $0.000112 | 2.5% | 66.6% | $0.02 | $0.10 | $0.000208 |
| [demand] path | 12 | 55/30/5/5/5 | 4,317 | $762.94 | $38.15 | $0.001767 | $1.22 | $0.000262 | 5.4% | 76.6% | $0.07 | $0.12 | $0.00054 |
| [demand] path | 12 | 60/30/5/5+5h | 4,321 | $762.94 | $36.33 | $0.001682 | $1.16 | $0.000249 | 5.2% | 76.2% | $0.07 | $0.13 | $0.000513 |
| [demand] path | 24 | 55/30/5/5/5 | 5,987 | $11,102 | $555.11 | $0.02 | $17.36 | $0.002605 | 44.0% | 94.4% | $0.91 | $0.15 | $0.005796 |
| [demand] path | 24 | 60/30/5/5+5h | 6,018 | $11,102 | $528.68 | $0.02 | $16.53 | $0.002465 | 41.8% | 94.0% | $0.86 | $0.15 | $0.005493 |
| [demand] path | 36 | 55/30/5/5/5 | 6,668 | $161,559 | $8,078 | $0.24 | $250.92 | $0.03 | 100.0% | 100.0% | $12.54 | $0.16 | $0.08 |
| [demand] path | 36 | 60/30/5/5+5h | 6,733 | $161,559 | $7,693 | $0.23 | $238.82 | $0.03 | 100.0% | 100.0% | $11.89 | $0.16 | $0.07 |
| network model (G1) | 6 | 55/30/5/5/5 | 2,723 | $35.61 | $1.78 | $0.000131 | $0.06 | $0.000021 | 0.5% | 48.4% | $0.004327 | $0.10 | $0.000039 |
| network model (G1) | 6 | 60/30/5/5+5h | 2,723 | $35.62 | $1.70 | $0.000125 | $0.06 | $0.00002 | 0.5% | 48.4% | $0.004121 | $0.10 | $0.000037 |
| network model (G1) | 12 | 55/30/5/5/5 | 4,317 | $60.34 | $3.02 | $0.00014 | $0.10 | $0.000021 | 0.5% | 52.6% | $0.005822 | $0.12 | $0.000043 |
| network model (G1) | 12 | 60/30/5/5+5h | 4,321 | $60.52 | $2.88 | $0.000133 | $0.09 | $0.00002 | 0.5% | 52.1% | $0.005559 | $0.13 | $0.000041 |
| network model (G1) | 24 | 55/30/5/5/5 | 5,987 | $68.90 | $3.44 | $0.000115 | $0.11 | $0.000016 | 0.4% | 52.4% | $0.005645 | $0.15 | $0.000036 |
| network model (G1) | 24 | 60/30/5/5+5h | 6,018 | $69.49 | $3.31 | $0.00011 | $0.10 | $0.000015 | 0.4% | 51.9% | $0.005409 | $0.15 | $0.000034 |
| network model (G1) | 36 | 55/30/5/5/5 | 6,668 | $74.62 | $3.73 | $0.000112 | $0.12 | $0.000015 | 0.4% | 52.9% | $0.005793 | $0.16 | $0.000035 |
| network model (G1) | 36 | 60/30/5/5+5h | 6,733 | $75.63 | $3.60 | $0.000107 | $0.11 | $0.000015 | 0.4% | 52.4% | $0.005565 | $0.16 | $0.000034 |
| low demand | 6 | 55/30/5/5/5 | 2,723 | $20.00 | $1.00 | $0.000073 | $0.03 | $0.000012 | 0.3% | 41.5% | $0.00243 | $0.10 | $0.000022 |
| low demand | 6 | 60/30/5/5+5h | 2,723 | $20.00 | $0.95 | $0.00007 | $0.03 | $0.000011 | 0.3% | 41.5% | $0.002314 | $0.10 | $0.000021 |
| low demand | 12 | 55/30/5/5/5 | 4,317 | $20.00 | $1.00 | $0.000046 | $0.03 | $0.000007 | 0.2% | 40.2% | $0.00193 | $0.12 | $0.000014 |
| low demand | 12 | 60/30/5/5+5h | 4,321 | $20.00 | $0.95 | $0.000044 | $0.03 | $0.000007 | 0.2% | 40.2% | $0.001837 | $0.13 | $0.000013 |
| low demand | 24 | 55/30/5/5/5 | 5,987 | $20.00 | $1.00 | $0.000033 | $0.03 | $0.000005 | 0.1% | 39.3% | $0.001639 | $0.15 | $0.00001 |
| low demand | 24 | 60/30/5/5+5h | 6,018 | $20.00 | $0.95 | $0.000032 | $0.03 | $0.000004 | 0.1% | 39.3% | $0.001557 | $0.15 | $0.00001 |
| low demand | 36 | 55/30/5/5/5 | 6,668 | $20.00 | $1.00 | $0.00003 | $0.03 | $0.000004 | 0.1% | 39.0% | $0.001553 | $0.16 | $0.000009 |
| low demand | 36 | 60/30/5/5+5h | 6,733 | $20.00 | $0.95 | $0.000028 | $0.03 | $0.000004 | 0.1% | 39.0% | $0.001472 | $0.16 | $0.000009 |

| split | holder share of a paid $ | E6 fetches covered, cost 0.001 | 0.01 (E6 default) | 0.1 | 1.0 fee units / route-day |
|---|---|---|---|---|---|
| 60/30/5/5 | 0.00% | 0.0% | 0.0% | 0.0% | 0.0% |
| 55/30/5/5/5 | 5.00% | 100.0% | 96.3% | 85.7% | 72.6% |
| 60/30/5/5+5h | 4.76% | 100.0% | 96.1% | 85.5% | 72.3% |
| 60/30/10 | 10.00% | 100.0% | 98.5% | 89.2% | 76.9% |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `demand.start_usd_month` (unmeasured, default 200, measure): breaks below 1,112, holds above; `holding.cost_usd_route_month` (unmeasured, default 0.003, measure): holds below 0.00054, breaks above; `market.zipf_s` (unmeasured, default 1.1, measure): breaks below 1.37, holds above.

Unmeasured inputs it reads (180 swept): `demand.arrival_month`, `demand.growth_month`, `demand.start_usd_month`, `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `holding.cost_usd_route_month`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`, `market.zipf_s`.

Settle it first: measure `market.zipf_s`.
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58

### H2. Proposal 1 (adopted, §47.2): what the holders' 5% costs contributors, the wash bound and the company

**History.** key holders paid on passed lines; seats removed by spec §51.

**Question.** Under 55/30/5/5/5 (and 60/30/5/5 + a holder price): contributor pay, whether a route's contributor pay still covers relearning it (measured rebuild $0.00017 scripted, $0.126 model-driven), the self-payment loss for each ownership case, and the company's take.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `fees.unit` = usdc (spec §41 (27 Oct 2026), Draft 57: prices in dollars, paid in USDC; only the burn share, bond buys, onboarding sales and cash-outs cross the pool (alternatives unb, usd_quoted))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `market.zipf_s` = 1.1 (assumption: E6)
- `holding.demand_low_usd_month` = 20.0 (assumption: the low-demand case, paid $ a month held flat (= demand.start_usd_month's lo end, growth 0))
- `demand.start_usd_month` = 200 (paid USDC in month 0: the red team's 1,000 agents x 20 routes x $0.01 (demand.start_usd_month); comparables started at $0.5k-10k a month with a product already in use (calc/COMPARABLES.md §9: Akash $915 in month 1); the pilot measures it)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Self-payment pays USDC to itself, so only the shares it does not own are lost (spec §41.4: no pool fee each way since §41).
- Owning the holders of one's own route means holding 3 of 5 seats on it: ring placement (R1) or record seats, not free.
- Relearn coverage: a route's contributor pay a month covers one relearn at the measured rebuild cost; the network column compares all contributor pay with R(t) x route_decay x rebuild.

**Metric.** self-payment loss owning route, site, holders and platform (the burn per paid $), chosen split. **Pass threshold:** >= 5% (wash_never_free / wash_bound at b = 5%).

**Result.** The contributor's share falls from 60% to 55% of each paid dollar (-8.3%; the holder-price variant -4.8% at the same buyer price). Relearning still pays where demand is: at the [demand] path's month 12 the routes whose contributor pay covers one model-driven relearn ($0.126) a month carry 79.6% of fetches under 60/30/5/5 and 78.9% under 55/30/5/5/5, and all contributor pay is 17x / 15x the map's expected relearn bill; at $20.00 a month 44.0% / 42.9% (0.4x / 0.4x). Scripted relearns ($0.00017) are covered almost everywhere under either split; the claim's gas ($0.006) binds first (Q6). The slower contributor pay trims G1's map at month 60 from 7,910 to 7,602 routes. Wash: the burn stays 5%, so owning everything still loses exactly 5% and owning route, site and holders 10%, as before; owning the holders now recovers 5 points more (route only loses 45%, route + site 15%, against 40% and 10% when the holders are someone else's). The holder-price variant, with the burn on the fee only, loses 4.76% of each paid dollar owning everything: under the 5% bound unless the burn also applies to the holder price. Company take is unchanged at 5.35% of paid volume (5.10% under the holder-price variant, per buyer dollar).

| number | value |
|---|---|
| contributor share | 60% -> 55% (-8.3%) |
| wash loss, own everything | 5% -> 5% |
| wash loss, own route + site + holders | 10% -> 10% |
| wash loss, own route + site | 10% -> 15% |
| company take | 5.35% -> 5.35% |
| routes at month 60 (G1) | 7,910 -> 7,602 |

| self-payer owns | loss per fake $, 60/30/5/5 | loss per fake $, 55/30/5/5/5 | loss per fake $, 60/30/5/5+5h |
|---|---|---|---|
| route only | 40.00% | 45.00% | 42.86% |
| route + holders | 40.00% | 40.00% | 38.10% |
| route + site | 10.00% | 15.00% | 14.29% |
| route + site + holders | 10.00% | 10.00% | 9.52% |
| everything (incl. platform) | 5.00% | 5.00% | 4.76% |

| split | contributor share of a paid $ | change vs 60/30/5/5 | company take of paid $ (unit usdc) | routes at month 60 (G1) | contributors at month 60 (G1) | G1 paid use, month 60 |
|---|---|---|---|---|---|---|
| 60/30/5/5 | 60.00% | 0.0% | 5.35% | 7,910 | 3.8 | $89.48 |
| 55/30/5/5/5 | 55.00% | -8.3% | 5.35% | 7,602 | 3.5 | $85.14 |
| 60/30/5/5+5h | 57.14% | -4.8% | 5.10% | 7,734 | 3.7 | $86.99 |

| demand | month | 60/30/5/5 scripted: fetches on routes paying a relearn a month / network pay over relearn bill | 60/30/5/5 model: fetches on routes paying a relearn a month / network pay over relearn bill | 55/30/5/5/5 scripted: fetches on routes paying a relearn a month / network pay over relearn bill | 55/30/5/5/5 model: fetches on routes paying a relearn a month / network pay over relearn bill |
|---|---|---|---|---|---|
| [demand] path | 12 | 100.0% / 12,449.5x | 79.6% / 16.8x | 100.0% / 11,434.9x | 78.9% / 15.4x |
| [demand] path | 36 | 100.0% / 1,672,346.6x | 100.0% / 2,256.3x | 100.0% / 1,567,750.0x | 100.0% / 2,115.2x |
| network model (G1) | 12 | 100.0% / 991.3x | 56.3% / 1.3x | 100.0% / 904.3x | 55.3% / 1.2x |
| network model (G1) | 36 | 100.0% / 796.9x | 56.8% / 1.1x | 100.0% / 724.1x | 55.7% / 1.0x |
| low demand | 12 | 100.0% / 326.4x | 44.0% / 0.4x | 100.0% / 299.8x | 42.9% / 0.4x |
| low demand | 36 | 97.6% / 207.0x | 42.7% / 0.3x | 97.2% / 194.1x | 41.6% / 0.3x |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58; formal/UnbEconomy.lean wash_never_free, wash_bound

### B1. Proposal 2: capacity scaled by the bond's current dollar value

**History.** capacity scaled by a bond price; no bond price since spec §85.

**Question.** Scale a wallet's capacity ($2 a day + 0.2 x clean fees) by min(1, bond's current $ value / bond's network price); after a fall it shrinks until the wallet tops up from the withheld half of its USDC claims. What does an honest saturated wallet lose, and for how long, on the crash, pump and random price paths? Does the cut undo Q1's crash discount for an attacker?

**Assumptions.**
- `capacity.bond_scale` = earned (adopted, spec §47.3 (27 Oct 2026): earned part scaled by the bond's value now vs at posting (equal to the model's ratio while the network bond price is held at its reference); was none (Draft 58). none = Draft 58, capacity ignores the bond; whole = ($2 + 0.2 x clean fees) x min(1, bond $ value / bond network price); earned = $2 + 0.2 x clean fees x min(1, ...) (the $2 base unscaled, so a zero-stake start can still fill its bond))
- `capacity.base_usd_day` = 2.0 (spec §33.2 / Annex B (proposed): paid calls up to $2 a day in fees)
- `capacity.clean_share` = 0.2 (spec §33.2 / Annex B (proposed): plus 0.2 x clean fees (fees from unlinked payers, on passed uses, vested with no fraud); with 14-epoch vesting a saturated wallet reaches $8.5 / $73 / $619 a day at days 30 / 60 / 90 (spec: about $8 / $73 / $619))
- `capacity.vest_epochs` = 14 (spec §33.2: claims vest 14 epochs (1 epoch = 1 day))
- `capacity.bond_usd` = 10.0 (spec §33.2: entry bond reference / start price B_0 = $10 (floor $2), dollar-anchored, converted to UNB at the pool TWAP when posted)
- `capacity.bond_floor_usd` = 2.0 (spec §33.2: bond price floor F = $2)
- `capacity.bond_alpha` = 0.125 (spec §33.2: price reaction alpha = 0.125 a day against the 30-epoch mean join rate (at least 20))
- `capacity.organic_joins_day` = 20 (spec §33.3: the bond-price simulation's 20 organic joins a day (an assumption of that simulation, not a count))
- `capacity.wave_joins` = 1000 (spec §33.3 row '+1,000 agents in one day' (next day's price about $73))
- `pledge.withheld_share` = 0.5 (Annex B: 50% of each claim into a short pledge)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `fees.split` = 55/30/5/5/5 (spec §47.2, adopted 27 Oct 2026 (settles D-holders): route detail fees 55% contributor / 30% website escrow / 5% burn / 5% platform / 5% the node that served the use (§51); a failed line from a payer with the refund right pays nobody, and its serving share is burned (§51.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Honest wallet saturated: its demand equals its capacity at the move; capacity growth from new clean fees during the recovery is ignored (conservative).
- The bond is full at $10 (spec §33.2 start price) when the price moves; it tops up daily with half of each USDC claim (the contributor share of fees served, 55% under §47.2) swapped through the pool at the 4% fee; a bond above its price is not released (assumption: the spec says nothing).
- Draft 58 baseline ('none'): capacity ignores the bond; the wallet still tops up while short.
- Attacker: identity's bond posted before the fall, not topped up; at risk = bond + unvested USDC (14 epochs of claims; forfeited for provable fraud, spec §33.2, §41.1).

**Metric.** attacker capacity per $ of bond after shock.crash / before, $10-bonded fresh wallet, chosen rule. **Pass threshold:** <= 1 (a fall gives no discount).

**Result.** The whole-capacity rule undoes the crash discount; the cost lands on new honest wallets. Draft 58: a $10-bonded fresh wallet keeps $2 a day after an 80% fall while its bond is worth $2, so capacity per bond dollar rises 5x (Q1's 22%, seen per unit of capacity). Scaling the whole capacity brings it back to 1.00x; exempting the $2 base leaves it at 5x for fresh wallets, which is the attacker's cheapest identity. For a working wallet the fall barely matters either way: since §41 most of what it forfeits is unvested USDC ($343.24 at day 60 against a $10 bond), so its capacity per dollar at risk moves only 1.02x under Draft 58, and scaling its whole capacity over-corrects: capacity per dollar at risk falls to 0.20x of before. Honest cost of 'whole': a fresh $2/day wallet loses 16.1 capacity-days over 32 days to refill (half of $1.10 a day buys back $8); a day-60 wallet ($73/day) refills in 2 day(s). Over a year of random prices (vol 60%/month) a fresh wallet loses 7 capacity-days on average, p90 15. The pump costs nothing. 'Earned' costs fresh wallets 0 capacity-days. Two traps: under the zero-stake start (bond $0 until the first payouts) 'whole' gives a new wallet zero capacity, so it can never earn its bond, and needs the $2 base exempt or a posted start; and against the network price a join wave cuts every bonded wallet: +1,000 joins in a day lifts the price to about $72.50 and it is back near $10 only after 25 days; fresh wallets lose 12.1 capacity-days, day-60 wallets 3.7. If joins need no posted bond the wave costs about $6.00 of writes. Scaling against the price the bond was posted at, not the current network price, removes the wave effect and keeps the crash one. Sizing the bond from earnings (Q4) does not help: with fees in dollars it is short 49 days after the same fall and bond / gain drops to 22%, the same as the dollar-anchored rule.

| number | value |
|---|---|
| fresh wallet capacity per bond $ after -80% / before: none, whole, earned | 5.00x, 1.00x, 5.00x |
| fresh wallet, whole: capacity-days lost / days to refill after -80% | 16.1 / 32 |
| day-60 wallet, whole: days to refill | 2 |
| join wave: bond price next day / days back to $10 | $72.50 / 25 |

| honest wallet | capacity | rule | crash -80% at day 30 (150 days): capacity-days lost / days below 99% / days bond short | crash, recovers day 90 | pump +400% | GBM, 200 paths x 365 days, vol 60%/month: mean / p90 capacity-days lost, mean days short |
|---|---|---|---|---|---|---|
| fresh, $2/day | $2.00/day | none | 0.0 d / 0 d / 16 d | 0.0 d / 0 d / 16 d | 0.0 d / 0 d / 0 d | 0.0 d / 0.0 d / 50 d |
| fresh, $2/day | $2.00/day | whole | 16.1 d / 32 d / 32 d | 16.1 d / 32 d / 32 d | 0.0 d / 0 d / 0 d | 7.2 d / 14.7 d / 56 d |
| fresh, $2/day | $2.00/day | earned | 0.0 d / 0 d / 16 d | 0.0 d / 0 d / 16 d | 0.0 d / 0 d / 0 d | 0.0 d / 0.0 d / 50 d |
| day 30 | $8.48/day | none | 0.0 d / 0 d / 4 d | 0.0 d / 0 d / 4 d | 0.0 d / 0 d / 0 d | 0.0 d / 0.0 d / 14 d |
| day 30 | $8.48/day | whole | 4.4 d / 8 d / 8 d | 4.4 d / 8 d / 8 d | 0.0 d / 0 d / 0 d | 1.0 d / 1.7 d / 15 d |
| day 30 | $8.48/day | earned | 2.4 d / 6 d / 6 d | 2.4 d / 6 d / 6 d | 0.0 d / 0 d / 0 d | 0.7 d / 1.3 d / 15 d |
| day 60 | $73.14/day | none | 0.0 d / 0 d / 1 d | 0.0 d / 0 d / 1 d | 0.0 d / 0 d / 0 d | 0.0 d / 0.0 d / 3 d |
| day 60 | $73.14/day | whole | 1.2 d / 2 d / 2 d | 1.2 d / 2 d / 2 d | 0.0 d / 0 d / 0 d | 0.2 d / 0.4 d / 3 d |
| day 60 | $73.14/day | earned | 1.1 d / 2 d / 2 d | 1.1 d / 2 d / 2 d | 0.0 d / 0 d / 0 d | 0.2 d / 0.4 d / 3 d |
| day 90 | $618.74/day | none | 0.0 d / 0 d / 1 d | 0.0 d / 0 d / 1 d | 0.0 d / 0 d / 0 d | 0.0 d / 0.0 d / 2 d |
| day 90 | $618.74/day | whole | 0.8 d / 1 d / 1 d | 0.8 d / 1 d / 1 d | 0.0 d / 0 d / 0 d | 0.1 d / 0.2 d / 2 d |
| day 90 | $618.74/day | earned | 0.8 d / 1 d / 1 d | 0.8 d / 1 d / 1 d | 0.0 d / 0 d / 0 d | 0.1 d / 0.2 d / 2 d |

| wallet | rule | capacity $/day before | after -80% | unvested USDC at risk | capacity per bond $, before | after | after / before | capacity per $ at risk (bond + unvested), before | after | after / before |
|---|---|---|---|---|---|---|---|---|---|---|
| fresh, $10 bond posted | none | $2.00 | $2.00 | $0.00 | 0.2 | 1 | 5.00x | 0.2 | 1 | 5.00x |
| fresh, $10 bond posted | whole | $2.00 | $0.40 | $0.00 | 0.2 | 0.2 | 1.00x | 0.2 | 0.2 | 1.00x |
| fresh, $10 bond posted | earned | $2.00 | $2.00 | $0.00 | 0.2 | 1 | 5.00x | 0.2 | 1 | 5.00x |
| day 30 (saturated) | none | $8.48 | $8.48 | $41.58 | 0.848 | 4.24 | 5.00x | 0.164 | 0.195 | 1.18x |
| day 30 (saturated) | whole | $8.48 | $1.70 | $41.58 | 0.848 | 0.848 | 1.00x | 0.164 | 0.0389 | 0.24x |
| day 30 (saturated) | earned | $8.48 | $3.30 | $41.58 | 0.848 | 1.65 | 1.94x | 0.164 | 0.0756 | 0.46x |
| day 60 (saturated) | none | $73.14 | $73.14 | $343.24 | 7.31 | 36.6 | 5.00x | 0.207 | 0.212 | 1.02x |
| day 60 (saturated) | whole | $73.14 | $14.63 | $343.24 | 7.31 | 7.31 | 1.00x | 0.207 | 0.0424 | 0.20x |
| day 60 (saturated) | earned | $73.14 | $16.23 | $343.24 | 7.31 | 8.11 | 1.11x | 0.207 | 0.047 | 0.23x |
| day 90 (saturated) | none | $618.74 | $618.74 | $2,910 | 61.9 | 309 | 5.00x | 0.212 | 0.213 | 1.00x |
| day 90 (saturated) | whole | $618.74 | $123.75 | $2,910 | 61.9 | 61.9 | 1.00x | 0.212 | 0.0425 | 0.20x |
| day 90 (saturated) | earned | $618.74 | $125.35 | $2,910 | 61.9 | 62.7 | 1.01x | 0.212 | 0.043 | 0.20x |

| honest wallet ($10 bond) | capacity | rule | capacity-days lost in 60 days after +1,000 joins on day 0 | days below 99% | pay withheld into the bond |
|---|---|---|---|---|---|
| fresh, $2/day | $2.00/day | whole | 12.1 | 20 | $4.88 |
| fresh, $2/day | $2.00/day | earned | 0.0 | 0 | $9.35 |
| day 30 | $8.48/day | whole | 9.1 | 15 | $13.79 |
| day 30 | $8.48/day | earned | 5.9 | 13 | $16.53 |
| day 60 | $73.14/day | whole | 3.7 | 6 | $46.92 |
| day 60 | $73.14/day | earned | 3.4 | 6 | $52.48 |
| day 90 | $618.74/day | whole | 1.4 | 2 | $106.29 |
| day 90 | $618.74/day | earned | 1.4 | 2 | $108.20 |

| Q4 bond rule (fees in dollars, crash -80%) | lowest bond / one month's gain | days short (half withheld) | UNB locked, end vs start |
|---|---|---|---|
| usd_anchored | 22% | 49 | 5.0x |
| unb_proportional | 22% | 49 | 5.0x |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (180 swept): none.
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58; calc Q1, Q4
