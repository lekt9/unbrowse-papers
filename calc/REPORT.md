# Unbrowse economy calculator: report

Generated 2026-10-26 from commit b999eaf with `python3 -I calc all`. Defaults are Whitepaper Draft 51 (calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.

## Verdicts

Status comes from the UNDECIDED pass (calc/undecided.py): every input in params.toml marked UNMEASURED, and every MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' verdict that is the scenario the Metric line names (Q4: contributors reprice, so FIRM breaks). E*/S* reproductions are swept over params.toml inputs only; market_mc.py internals are not swept.

Map size is a function of time (Lewis, 26 Oct 2026): sites(t) grows from today's 641 indexed sites (month 0 only) toward the indexable web (`map.ceiling_sites`, Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames) along a curve whose speed and shape are unmeasured and swept, or along the token flywheel (M1). Every map-dependent question reports months 0, 12, 24, 48, 60 and the ceiling. Map value = R(t) x measured rebuild cost per route, shown in both regimes: scripted engine $0.00017 (Fargate; $0.0010 at Browserbase's price) and model-driven $0.126 (sim/rebuild-2026-10-26 in the proof run, spec §39). The S1-S8 and E1-E9 reproductions keep the red team's fixed 2,000 routes by design so they stay byte-identical to the archived runs; the re-run questions use R(t).

20 FIRM breaks, 2 FIRM depends, 10 FIRM holds, 28 UNDECIDED of 60 questions swept.

| id | question | verdict at defaults | status | settle first |
|---|---|---|---|---|
| M1 | Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling | depends on map growth, which is not measured (`map.midpoint_months`, `map.shape`, `map.growth`): routes at month 60 span 3,412 to 344,553,000 | UNDECIDED | measure `map.routes_per_site` |
| Q1 | Does a native token secure anything a USDC bond does not? | breaks | UNDECIDED | measure `attack.p_detect` |
| Q2 | 'A token creates value out of nothing': how much can issuance fund before revenue? | depends on paid demand arriving by month 29 | UNDECIDED | decide `issuance.monthly0_unb` |
| Q3 | Can locked, issued starter grants secure early routes? | breaks | FIRM breaks |  |
| Q4 | Bond = k x trailing 30-day UNB earnings, all in UNB | depends on contributors not repricing (they will) | FIRM breaks |  |
| Q5 | 'If they attack, it gets harder as they drive UNB up' | breaks | UNDECIDED | measure `seats.honest_seats` |
| Q6 | Cold start as the map grows: who earns what, and does any claim pay its gas? | breaks (from month 11 as the map grows) | FIRM breaks |  |
| Q7 | USDC settlement plus a contribution ledger and a token trigger, vs UNB now | holds | FIRM holds |  |
| S0 | Do the red team's S1-S8 numbers reproduce? | holds | FIRM holds |  |
| S1 | Cold start, re-run at Draft 51's illustrative fee | depends on agents accepting a 100x higher fee (A10) | UNDECIDED | measure `market.agents` |
| S2 | Key-share seat capture under Draft 51 (seat needs a payer record) | breaks | FIRM breaks |  |
| S3 | Treasury unlock: faked milestone vs Draft 51 time vesting | holds | FIRM holds |  |
| S4 | Bounties and treasury match (now an Annex D proposal) | breaks (if adopted) | FIRM breaks |  |
| S5 | Free-riding by fail-marking under the earned refund right | breaks | FIRM breaks |  |
| S6 | UNB falls 80%: pledge re-trigger under Draft 51 | breaks | FIRM breaks |  |
| S6b | Unbonding sell wall, after a crash and after a pump | breaks | UNDECIDED | decide `pool.depth_usd` |
| S7 | FDRY airdrop sell pressure with Draft 51's 6-12 month vest | depends on paid demand above ~$10k/month | FIRM depends |  |
| S8 | Listing priority race under Draft 51 | holds | FIRM holds |  |
| E0 | Do E1-E9 reproduce? | holds | not swept (slow) |  |
| E1 | Selection and breakage under Draft 51 (exploration only on gaps, verified complaints) | holds | FIRM holds |  |
| E3 | Fake failures to sink a competitor, under Draft 51 | breaks | FIRM breaks |  |
| E4 | Payers marking uses failed, under the earned refund right | breaks | FIRM breaks |  |
| E5 | Withholding holders under Draft 51 (moved off the ring) | holds | FIRM holds |  |
| E6 | Holding economics by split | breaks | FIRM breaks |  |
| E7 | Trial-credit farming with the $5 deposit | breaks | FIRM breaks |  |
| E9 | Review farm price at Draft 51's fee | breaks (paper understates by up to 2x) | FIRM breaks |  |
| P1 | How much of a fake fee does a self-payer get back, by split? | breaks | FIRM holds |  |
| P2 | Is the UNB locked by pledges material against the float? | breaks at launch; pledge floors alone match the float from month 55 | FIRM breaks |  |
| P3 | Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes | breaks | FIRM breaks |  |
| P4 | Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | UNDECIDED | decide `pool.depth_usd` |
| P5 | Can the company live on protocol revenue? (team $15k/month) | breaks | UNDECIDED | measure `market.earner_sell_share` |
| P6 | How deep must the pool be for a customer's $1,000 top-up? | breaks | FIRM breaks |  |
| P7 | Mapper economics: fetches a route needs to cover its upkeep | breaks | FIRM breaks |  |
| P8 | Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80% | holds | FIRM holds |  |
| P9 | Escrow nobody claims: how much sits there? | depends on the unclaimed-escrow rule (open) | UNDECIDED | measure `market.site_claim_rate` |
| P10 | Token research trigger: when would $25k/month from 25 outside payers arrive? | breaks | FIRM breaks |  |
| P11 | Partner allocation (0.5% of supply) value | holds | FIRM holds |  |
| P12 | Knob sweeps and price-path sims of 22-24 Oct | depends on porting formal/knobs (not done) | FIRM depends |  |
| N1 | Self-paid records satisfy every 'record' boundary | breaks | FIRM breaks |  |
| N2 | Splits without a holder share make failed lines free and leave keys unheld | breaks | FIRM breaks |  |
| N3 | Dump-then-buy: when does a borrowed dump make seat bonds free? | holds | UNDECIDED | measure `pool.panic_follow` |
| N4 | TWAP manipulation of dollar anchors | breaks | UNDECIDED | decide `pool.depth_usd` |
| Q8 | pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | breaks at $50,000 of seat stake; depends on honest seat stake >= $84,491 | UNDECIDED | measure `pos.honest_stake_usd` |
| Q9 | Map-copy value as the map grows, and the seat stake that makes copying it unprofitable | holds | UNDECIDED | measure `map.midpoint_months` |
| Q10 | Rented stake: lending market and liquid staking | holds | UNDECIDED | measure `map.midpoint_months` |
| Q11 | Insider capture: treasury, FDRY, reserve and LP staking seats | breaks without the insider ban | UNDECIDED | measure `pos.honest_stake_usd` |
| Q12 | Withholding under an inactivity leak vs Draft 51 benching | holds (bench + leak) | FIRM holds |  |
| Q13 | Slow accumulation and dump-then-stake against pos_seats | breaks | UNDECIDED | measure `pool.panic_follow` |
| Q14 | Start small: security over 24 months when seat stake is only earned UNB | depends on agents: first month 1,000: 1, 10,000: 1, 100,000: 1 | UNDECIDED | measure `map.midpoint_months` |
| X1 | Exit loss, not purchase cost, as the seat KPI | breaks | UNDECIDED | measure `seats.honest_seats` |
| X2 | Slow accumulation premium | breaks | UNDECIDED | measure `seats.honest_seats` |
| X3 | Issuance wash by role set | breaks | UNDECIDED | decide `issuance.per_paid_usd` |
| X4 | Grant farming: G x P(vest) - entry cost | breaks | FIRM breaks |  |
| F1 | The race: does seat stake grow as fast as the map value? | holds | UNDECIDED | measure `mapvalue.regime` |
| F2 | Weak point: early, hype peak or mature? | holds | UNDECIDED | measure `flywheel.web_zipf_s` |
| F3 | Crash: an 80% fall at the worst point, does the flywheel stall or recover? | holds | UNDECIDED | measure `market.agents` |
| F4 | Stalled flywheel (Helium case): contributors come, paid demand does not | holds | UNDECIDED | decide `pool.depth_usd` |
| F5 | Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | holds | UNDECIDED | decide `pool.depth_usd` |
| F6 | Which single lever moves CoC/PfC most? | holds | UNDECIDED | decide `pool.depth_usd` |
| R1 | Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | holds | UNDECIDED | measure `seats.honest_seats` |
| R2 | Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map | breaks over months 0-60 (scripted rebuild): worst cost / prize 0.732x | UNDECIDED | measure `seats.holder_growth` |

## Missed-anything pass

### (a) Results that changed between old drafts and Draft 51

| question | what | old | Draft 51 (calculator) |
|---|---|---|---|
| S1 | S1 network $/month at 1,000 agents | $2.00 | $200.00 |
| S2 | S2 cost of 1,000 seat ids | $6 (Draft 50) | $10.14 self-paid (paper says $206) |
| S3 | S3 cost to unlock a treasury third | $87 + $3.3k recycled | not possible (time only) |
| S5 | S5 copy the map | 2,000 routes free in ~2 h (2,500 sponsored ids) | 591,575 routes (month 60) for $3.20 in 2 epochs, one id |
| S6 | S6 days at half pay after -80% | ~60 (Draft 50) | 60 (unchanged rule) |
| S8 | S8 copier window | 24 h (daily reserve root) | 1 h (hourly), 0 if the node posts its own root |
| E1 | E1 picks to best | 96% | 99% |
| E3 | E3 free fake failures | ~1,220 fees/day to attacker | 0 unverified; 50/colluder/day verified |
| E4 | E4 careful cheater avoids | 18% (T=25%, no M1) | 18% shading, 100% padding |
| E7 | E7 farmer net/day at 1,000 ids | $12.17 | $9.43 |

### (b) Verdicts that flip inside a plausible range

Each row: the knob, its default, the value where the question's threshold is crossed, and on which side it holds.

| question | knob | default | flips at | holds when knob is | range searched |
|---|---|---|---|---|---|
| Q1 Does a native token secure anything a USDC bond does not? | `shock.crash` | -0.8 | -0.09091 | above | -0.9 to 0 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `demand.arrival_month` | 6 | 30 | below | 0 to 36 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `issuance.monthly0_unb` | 10000000 | 15,573,957 | below | 1e+06 to 5e+07 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `pool.depth_usd` | 100000 | 59,544 | above | 10000 to 1e+06 |
| Q3 Can locked, issued starter grants secure early routes? | `attack.never_paid_gain_usd` | 20 | 1 | below | 0.1 to 100 |
| Q4 Bond = k x trailing 30-day UNB earnings, all in UNB | `pledge.k_months` | 1.0 | 4.917 | above | 0.5 to 10 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.seat_bond_usd` | 10.0 | 24.49 | above | 1 to 200 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.honest_seats` | 200 | 490 | above | 20 to 2000 |
| Q6 Cold start as the map grows: who earns what, and does any claim pay its gas? | `market.agents` | 1000 | 413,728 | above | 100 to 1e+06 |
| S6b Unbonding sell wall, after a crash and after a pump | `pool.depth_usd` | 100000 | 452,488 | above | 10000 to 1e+07 |
| P1 How much of a fake fee does a self-payer get back, by split? | `fees.pool_fee` | 0.04 | 1.895e-15 | above | 0 to 0.05 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | `pool.depth_usd` | 100000 | 669,409 | above | 10000 to 1e+07 |
| P5 Can the company live on protocol revenue? (team $15k/month) | `fees.pool_fee` | 0.04 | 0.02556 | above | 0.001 to 0.05 |
| N1 Self-paid records satisfy every 'record' boundary | `fees.fee_usd` | 0.01 | 0.0003 | below | 0.0001 to 0.1 |
| N3 Dump-then-buy: when does a borrowed dump make seat bonds free? | `pool.panic_follow` | 0.5 | 0.703 | below | 0 to 2 |
| N4 TWAP manipulation of dollar anchors | `pool.depth_usd` | 100000 | 343,484 | above | 10000 to 1e+07 |
| Q8 pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | `pos.honest_stake_usd` | 50000 | 84,491 | above | 10000 to 1e+08 |
| Q8 pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | `pos.unbond_epochs` | 30 | 329 | above | 0 to 365 |
| Q9 Map-copy value as the map grows, and the seat stake that makes copying it unprofitable | `map.midpoint_months` | 120 | 71 | above | 12 to 600 |
| Q11 Insider capture: treasury, FDRY, reserve and LP staking seats | `pos.honest_stake_usd` | 50000 | 3,386,451 | above | 10000 to 1e+09 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pool.panic_follow` | 0.5 | 0.4617 | below | 0 to 2 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 36,143 | below | 1000 to 1e+06 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 71,612 | above | 1000 to 1e+06 |
| X1 Exit loss, not purchase cost, as the seat KPI | `seats.fixed_bond_usd` | 50.0 | 100.3 | above | 10 to 5000 |
| X3 Issuance wash by role set | `issuance.per_paid_usd` | 1.0 | 0.1802 | below | 0 to 2 |

### (c) Failure modes not covered by any earlier question

Found while building (registered as N1-N4 and in the Draft 51 re-runs):

- **N1 Self-paid records satisfy every 'record' boundary.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.
- **S5 Free-riding by fail-marking under the earned refund right.** Fresh ids get nothing free now. But one id with a self-paid record copies all 591,575 bodies of the month-60 map for $3.20 instead of $5,916 (100% avoided), padding with 1,774,725 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.
- **N2 Splits without a holder share make failed lines free and leave keys unheld.** Under either fork a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying the map's 591,575 bodies (month 60) by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor.
- **N3 Dump-then-buy: when does a borrowed dump make seat bonds free?.** At $10k depth the dump pays for itself once others sell about a quarter as much as the attacker dumped; at $100k it costs about the loan interest. Thin launch pools plus any UNB lending market make seat bonds cheap or free; a bond is only as strong as the pool it is bought in.
- **N4 TWAP manipulation of dollar anchors.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $2,911 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.
- **Q4 Bond = k x trailing 30-day UNB earnings, all in UNB.** Only if contributors never reprice. With fees in UNB and no repricing the ratio never moves (1.00) and nothing is withheld (0 days). But the paper's answer to a crash is repricing, and once contributors restore their dollar income the trailing UNB earnings jump 5x, the bond is short again for 49 days at half pay, and bond/gain dips to 0.22 (dollar-anchored Draft 51: 60 days, 0.26). With USD-quoted buyers it is the same (49 days) and it is countercyclical in UNB: 5.0x the UNB is locked after the crash. k must be about 4.9 months of earnings (paper: 1) to keep the ratio above 1 through the crash, and a bigger k is short for longer.
- **S6b Unbonding sell wall, after a crash and after a pump.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.
- **P4 Is the rewards reserve big enough, and is selling it 'a small sale'?.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At an FDRY-like $172k FDV it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.
- **Q3 Can locked, issued starter grants secure early routes?.** No. To deter a $20.00 fraud on a never-paid route the grant must be worth at least $40.00 when it unlocks; any grant worth more than one extra identity is farmed. An identity with a record costs $0.04 when the record is self-paid (own routes, own 3 domains, own holders lose nothing, A16) and $0.24 when paid to others; only personhood ($5.04) leaves a window. A grant that never unlocks costs the attacker nothing to burn, so it secures nothing.

Found while modelling pos_seats (Q8-Q14) and the analysis run's questions (X1-X4):

- **Reading is free to slash.** Colluding holders who recombine a key privately sign nothing, so pos_seats' cost of corruption for copying is only the exit loss (carry, slippage, OTC spread), about 3% to 12% of the stake (Q8, X1). Slashing covers conflicting bodies and protocol releases, not the attack that pays.
- **Per-epoch resampling leaks every key.** If the same key is re-dealt to a fresh committee each epoch, an attacker with 20% of stake sees 83% of routes in a month (Q8). Resample per version, or re-key when a committee changes.
- **Symmetry at 3 of 5.** 50% of routes needs exactly 50% of stake; below that, capture falls fast (20% of stake: 6% of routes), so the attacker's cheapest profit per dollar is near 44% of stake, not 50% (Q9).
- **Insider blocks dwarf public stake.** Without an eligibility ban the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 98.8% of routes at month 24 against $50k of public stake; earned-only distribution still hands 100.0% to the founder as top contributor (Q11).
- **Security budget (Gans-Gandal).** The holders' 10% pays for $2,400 of honest stake at the pilot and $240,000 at 100,000 agents at a 10% cost of capital, while CoC/PfC >= 1.5 needs about 7.5x the map value, and the map grows: $753.36 / $473,345 at month 60 and $371,965 / $275,691,787 at the ceiling (scripted / model-driven rebuild cost) (Q9).
- **Leak alone hurts availability.** A withholder that stays on committees while leaking disrupts 16% of routes an epoch at 30% stake; bench at once and leak while benched (Q12).
- **Issuance per paid dollar is a wash subsidy.** Owning route, site and holders loses nothing, so any UNB minted per self-paid dollar is profit; earned-only release must count only attested unrelated payers (X3, Q14).

Found while modelling the token flywheel (F1-F6):

- **Earned-only stake starts at zero; the map does not.** Seat stake is earned per paid dollar, so CoC/PfC is 195.776 / 1080.308 / 612.891 (slow / base / fast) at its lowest after month 12 and needs a 1x value band to hold 1.5 from month 12 (F1, F5). Launch needs another seat rule (Draft 51 record seats or bonds) until earned stake catches up.
- **Security in the middle is borrowed from momentum.** The base peak (45633.64 (month 37)) comes while paid use grows and the speculative premium lifts price over the anchor; when growth slows the premium goes and the ratio falls (20663.82 / 10415.97 / 612.89 at month 59, slow / base / fast) (F1, F2).
- **A faster flywheel is not safer late.** It saturates the agent market and splits a fixed, halving release among more contributors; pay falls under reservation, churn rises and leavers take their stake (F1). Stake should outlive the contributor: lock or vest staked UNB to route upkeep, not to the person.
- **The launch float dilutes the anchor.** UNB in circulation that nobody stakes (the pool's 100M) lowers price per UNB without adding stake; it ranks among the top levers (F6). Not in the brief's lever list.
- **Stake is UNB, the prize is dollars.** An 80% fall cuts CoC/PfC 80% the same day; the worst month to fall is 48 (months to recover, transient / permanent: 1 / 1), and even a recovered price leaves fewer contributors for good because growth compounds (F3).
- **The top lever is washable.** Top: fee level (washable: yes). Fee level, the value band and issuance per paid dollar all act through measured paid use, which a self-payer owning route, site and holders produces for free (X3). The top lever that cannot be washed is launch float (not in brief), which today does not exist: reading signs nothing (Q8).
- **Map decay never binds at the default upkeep.** One contributor keeps 500 routes working, so even the 69% contributor loss of a permanent re-rating in month 12 leaves every route maintained (F3). At 50 routes per contributor 77% of routes go unmaintained without any crash, and the same re-rating costs 15% of agents instead of 11%. Needs a measured upkeep number.

The analysis run's proposed ids map as: q8 -> X1, q9 -> X2, q10 -> Q11, q11 -> Q10, q12 -> X3, q13 -> Q9, q14 -> Q4, q16 -> X4. q15 (countercyclical bid) is not modelled beyond Q4's locked-UNB column.

Found by sweeping split x fee x pool depth (36 combinations) over every fast question:

| question | default | combinations that flip it | knobs involved | example |
|---|---|---|---|---|
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | holds | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| S6b Unbonding sell wall, after a crash and after a pump | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| P1 How much of a fake fee does a self-payer get back, by split? | holds | 12 of 36 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| P5 Can the company live on protocol revenue? (team $15k/month) | holds | 12 of 36 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N1 Self-paid records satisfy every 'record' boundary | breaks | 9 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N2 Splits without a holder share make failed lines free and leave keys unheld | breaks | 12 of 36 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N4 TWAP manipulation of dollar anchors | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | breaks | 24 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| X1 Exit loss, not purchase cost, as the seat KPI | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |

### (d) Paper claims the calculator contradicts or confirms

| section | the paper says | calculator | question | verdict |
|---|---|---|---|---|
| §15 Table (threats), row 'Grinding identities' | "Each now costs a record, about $0.20 of real fees at a cent a fetch and two epochs, so about $206 rather than $6." | Self-paid records cost $10.14 for the same 1,000 ids (one unsponsored write each, a month of three domains, carry on a $0.20 call deposit), so S2 is back at its Draft 50 price. | S2, N1 | contradicted |
| §10 'The numbers come from simulation (E4...)', §19, A23 | "a careful single wallet that stays just under 25% avoids about 17% of its fees ... while a payer holds the right it avoids at most 25% of the fees on its lines." | But one id with a self-paid record copies all 591,575 bodies of the month-60 map for $3.20 instead of $5,916 (100% avoided), padding with 1,774,725 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others. | S5, E4 | contradicted in meaning (bound true over own lines only) |
| §7 'Why these five rules', §10 | "2,500 sponsored identities a day could copy the whole map in about two hours (S5): a missing boundary." | Closed for fresh ids; one id with a self-paid record still copies the map for about $2 in 2 epochs. | S5 | partly contradicted (the hole moved, not closed) |
| §19 'Fake failures need real people'; Annex D | "in simulation each colluder is worth about 30 fees a day, about $0.30 at a cent a fetch" | E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each. | E9, E3 | understated (29 to 58) |
| §12 Onboarding, item 1 | "the reserve converts a small amount of UNB to fund it: a small sale by the reserve" | Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'. | P4 | contradicted at $100k depth |
| §12 'What holds UNB' | "What the design avoids is forced selling" | Dollar-anchored pledges withhold half of pay for about 60 days after -80% (S6) and release about 80% of locked UNB 30 epochs after a 5x pump (S6b): forced holding in a crash, a scheduled unlock at the top. | S6, S6b, Q4 | contradicted in part |
| §17/§18 cold start | "the illustrative fee is about $0.01, replacing $0.0001 (S1)" | $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. | S1, Q6 | holds as arithmetic; demand at 100x the fee is unmeasured (A10) |
| §9 'What the larger pledge is for' | "about $700k to $715k is locked" | $615,000 with every entry paying its floor on top ($610,000 listing, $5,000 holding). | P3 | holds |
| Annex D 'Funding development' | "the pool fee yields at most about $10k a month at $1M a month" | $9,000 at $1M with 80% of payouts cashed out; $10,000 if all are. | P5 | holds |
| §7 constitution (permanent) vs Annex D split forks | "every failed line pays the holders' share" | Under 60/30/5/5 or 60/35/5 the holders' share is zero, so the permanent rule pays nothing and E6 finds no holders. | N2 | conflicts with the Annex D forks |
| §9 'An entry short of its pledge keeps earning' | "a route earning steadily from nothing meets its pledge in about two months" | Pledge = 30 days of earnings, filled at half of each day's claim: 60 days. | Q4 | holds |
| Annex B Supply; §12 Table 14 | "10% FDRY airdrop (vested 6 to 12 months)" | Memory-index records the airdrop dropped on 24 Oct (FDRY 10% to the rewards reserve). The paper still has it; S7 shows its sell pressure is set by paid demand, not vest length. | S7 | drift between paper and decision log |
| Memory 26 Oct PoS proposal (not in the paper) | "key holders sampled by staked UNB, so capture needs a large share of all seat stake and security grows with the network" | Capital yes: the attacker must match the honest stake ($50,000 at default). Loss no: reading is not slashable, so it loses $5,918. CoC/PfC >= 1.5 needs 7.5x the map's rebuild value, which grows with the map: $753.36 / $473,345 at month 60, $371,965 / $275,691,787 at the ceiling (scripted / model-driven); the default $50,000 falls short from month 103 (past the 60-month horizon) / month 39. For a static month-0 map earned-only stake first reaches it in month (1,000 agents: 1, 10,000 agents: 1, 100,000 agents: 1). | Q8, Q9, Q14 | true for capital, false for loss: reading is not slashable, and a fixed stake loses to a map that grows toward the indexable web |
| §13 ring placement | "a ring position is fixed at H(agentId), so an identity cannot be ground close to a route it wants" | ERC-8004 agentId is sequential registry counter (not chosen, not offline-grindable); register-and-discard still reads a chosen route in 217 registrations, $1.30 with paid writes (7676.07 / 10.36x the measured rebuild cost, scripted / model-driven). | R1 | partly contradicted: not offline, but online grinding is bounded only by write cost |
| Memory / spec §39 working figure (not in the paper) | "the map is worth about $100k to copy" | Rebuild cost bounds it and it is not one number: the map grows, so its value (scripted / model-driven) is $0.17 / $128.42 at month 0, $100.57 / $74,538 at month 60 and $58,574 / $43,413,678 at the indexable-web ceiling; $100k was a placeholder. | Q9 | contradicted as a fixed figure (placeholder; the measured value is a curve over time) |
| §12 Table 14 vs a stake-weighted seat rule | "treasury 30%, reserve 10%, FDRY 10%" | Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 98.8% of routes; even at month 0 the reserve and LP alone take 97.7%. | Q11 | needs an insider-eligibility ban before any stake-weighted seat |
| Memory 26 Oct (Lewis): the token flywheel populates the map (not in the paper) | "issuance draws contributors, contributors grow routes, routes draw paid use, use lifts UNB value and seat stake" | holds; holds. | F1-F6 | true for the map, false for security early: earned stake trails the map for years and the middle depends on momentum |
| Memory 26 Oct agreed direction (not yet in the paper) | "bought, locked UNB for key-share seats" | 200 seats at $10.00 cost $2,604 bought in one day from a $10k pool, $2,084 spread over 12 months (a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs $961.68 once the bond is sold back. | Q5, N3 | would not reach the $10k target at launch depth |

## Map size over time: sites(t) toward the indexable web, M1

### M1. Map size over time: sites, routes, routes per holder and map value from month 0 to the ceiling

**Question.** How big is the map at months 0, 12, 24, 48, 60 and at the ceiling (the indexable web), how many routes does each honest seat position hold (k = 5R/N), and what is the map worth to a copier in each rebuild regime?

**Assumptions.**
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Ceiling = the indexable web, `map.ceiling_sites`: Netcraft active sites July 2026 (about 216.7M, derived from its active-sites table: Cloudflare 50,838,387 = 23.46%), swept from Common Crawl CC-MAIN-2026-21's 33.9M registered domains to Netcraft's 1,494,915,628 answering hostnames; Verisign DNIB Q2 2026 counts 401.6M registered domains.
- sites(t) = K / (1 + Q e^(-r t))^(1/shape), Q = (K / sites0)^shape - 1, r chosen so sites(midpoint) = K / 2. shape 1 is the logistic. Speed and shape are search intervals, not estimates.
- Honest seat positions N(t) = seats.honest_seats x (sites(t) / sites0)^seats.holder_growth; k = 5 R / N.
- Rebuild cost per route measured on 35 live sites on 26 Oct 2026: scripted engine $0.00017 (Fargate price; $0.0010 at Browserbase's price), a model driving $0.126 (median of 26 cold tasks).

**Metric.** routes at month 60. **Pass threshold:** none (sizes the map for every other question).

**Result.** The map grows; 641 sites is month 0 only. At the default curve (half the web in month 120, shape 1) routes go 1,019 -> 3,640 -> 13,003 -> 165,824 -> 591,575 at months 0 / 12 / 24 / 48 / 60, and 344,553,000 at the ceiling (216,700,000 sites, Netcraft active sites). The speed is not measured: at month 60 the swept curves give 3,412 to 344,553,000 routes; the flywheel, which ties growth to agents' paid use, gives 598,179. The map's rebuild value follows R(t): $100.57 scripted / $74,538 model-driven at month 60 and $58,574 / $43,413,678 at the ceiling. Each honest position holds key shares for 25 routes at month 0 and 614 at month 60 (holder growth 0.5; at 0 it would be 14,789).

| number | value |
|---|---|
| routes at month 0 / 12 / 24 / 48 / 60 / ceiling | 1,019 / 3,640 / 13,003 / 165,824 / 591,575 / 344,553,000 |
| map value scripted, month 0 / 12 / 24 / 48 / 60 / ceiling | $0.17 / $0.62 / $2.21 / $28.19 / $100.57 / $58,574 |
| map value model-driven, month 0 / 12 / 24 / 48 / 60 / ceiling | $128.42 / $458.69 / $1,638 / $20,894 / $74,538 / $43,413,678 |
| routes per honest position k, month 0 / 60 / ceiling | 25 / 614 / 14,815 |
| routes at month 60 across swept curves | 3,412 to 344,553,000 |
| ceiling (sites) | 216,700,000 (sweep 33,900,000 to 1,494,915,628) |

| when | sites | routes R | honest positions N | routes per position k = 5R/N | map value, scripted ($0.00017) | scripted at Browserbase price ($0.0010) | map value, model-driven ($0.126) |
|---|---|---|---|---|---|---|---|
| month 0 | 641 | 1,019 | 200 | 25 | $0.17 | $1.02 | $128.42 |
| month 12 | 2,290 | 3,640 | 378 | 48 | $0.62 | $3.64 | $458.69 |
| month 24 | 8,178 | 13,003 | 714 | 91 | $2.21 | $13.00 | $1,638 |
| month 48 | 104,292 | 165,824 | 2,551 | 325 | $28.19 | $165.82 | $20,894 |
| month 60 | 372,060 | 591,575 | 4,818 | 614 | $100.57 | $591.58 | $74,538 |
| ceiling | 216,700,000 | 344,553,000 | 116,287 | 14,815 | $58,574 | $344,553 | $43,413,678 |

| months to half the ceiling | shape | sites, month 0 | sites, month 12 | sites, month 24 | sites, month 48 | sites, month 60 |
|---|---|---|---|---|---|---|
| 24 | 0.2 | 641 | 3,208,257 | 108,350,000 | 214,673,985 | 216,471,024 |
| 24 | 1 | 641 | 372,060 | 108,350,000 | 216,699,359 | 216,699,999 |
| 24 | 3 | 641 | 269,469 | 108,350,000 | 216,700,000 | 216,700,000 |
| 60 | 0.2 | 641 | 30,153 | 824,978 | 47,200,788 | 108,350,000 |
| 60 | 1 | 641 | 8,178 | 104,292 | 15,750,253 | 108,350,000 |
| 60 | 3 | 641 | 7,183 | 80,497 | 10,108,450 | 108,350,000 |
| 120 | 0.2 | 641 | 4,619 | 30,153 | 824,978 | 3,208,257 |
| 120 | 1 | 641 | 2,290 | 8,178 | 104,292 | 372,060 |
| 120 | 3 | 641 | 2,146 | 7,183 | 80,497 | 269,469 |
| 240 | 0.2 | 641 | 1,739 | 4,619 | 30,153 | 73,426 |
| 240 | 1 | 641 | 1,211 | 2,290 | 8,178 | 15,455 |
| 240 | 3 | 641 | 1,173 | 2,146 | 7,183 | 13,143 |
| 600 | 0.2 | 641 | 958 | 1,426 | 3,133 | 4,619 |
| 600 | 1 | 641 | 827 | 1,067 | 1,775 | 2,290 |
| 600 | 3 | 641 | 816 | 1,039 | 1,685 | 2,146 |
| token flywheel | - | 641 | 2,887 | 8,091 | 137,248 | 376,213 |
| 120, ceiling 33.9M | 1 | 641 | 1,902 | 5,642 | 49,609 | 146,774 |
| 120, ceiling 1,494.9M | 1 | 641 | 2,777 | 12,034 | 225,889 | 978,257 |

**Verdict at defaults: depends on map growth, which is not measured (`map.midpoint_months`, `map.shape`, `map.growth`): routes at month 60 span 3,412 to 344,553,000.**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `map.routes_per_site`, `map.ceiling_sites`, `map.midpoint_months`, `map.shape`, `map.growth`.

Unmeasured inputs it reads (85 swept): `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`.

Settle it first: measure `map.routes_per_site`.
Source: Lewis 26 Oct 2026; netcraft.com, commoncrawl.org, Verisign DNIB; sim/rebuild-2026-10-26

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

Unmeasured inputs it reads (85 swept): `attack.attack_price_impact`, `attack.p_detect`.

Settle it first: measure `attack.p_detect`.
Source: chat 26 Oct

### Q2. 'A token creates value out of nothing': how much can issuance fund before revenue?

**Question.** With issuance, how many dollars can earners be paid before paid demand exists, and how long until paid demand must arrive before holders' selling outruns it? Helium-style failure vs success.

**Assumptions.**
- `issuance.monthly0_unb` = 10000000 (assumption: 1% of supply a month at start (alternative schedule only))
- `issuance.decay` = 0.95 (assumption: monthly decay (alternative schedule only))
- `issuance.cap_unb` = 200000000 (assumption: 20% of supply (alternative schedule only))
- `issuance.seller_share` = 0.8 (assumption: earners sell 80% of issuance)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Issuance is sold into the one UNB/USDC pool; nobody else brings dollars except paid demand.
- Draft 51's constitution forbids minting after launch (§7); this tests the proposal, not the paper.

**Metric.** lowest price in 36 months as a multiple of launch. **Pass threshold:** >= 0.2 (no 80% fall).

**Result.** Issuance moves dollars, it does not make them. Over 36 months sellers of new UNB raise $88,333, and that can never exceed the pool's USDC plus what buyers bring ($745,435): it is paid by the LP and by later buyers. In the Helium-style case (demand stays at $200.00/month) the price ends at 0.21x launch. With the default schedule, paid demand must start growing by month 29 or the price falls 80% before it arrives.

| number | value |
|---|---|
| deadline month for demand | 29 |
| raised by issuance | $88,333 |
| Helium-style final price | 0.21x |

| case | $ paid to issuance sellers | ceiling: pool USDC + buyers' $ | UNB minted | lowest price | price at 36 mo |
|---|---|---|---|---|---|
| default | $88,333 | $719,617 | 168M | 0.31x | 5.59x |
| Helium-style: demand stays at start | $57,486 | $106,912 | 168M | 0.21x | 0.21x |
| success: $2k/mo from month 3, +25%/mo | $1,732,292 | $12,209,224 | 168M | 0.51x | 229.93x |
| Draft 51: no issuance | $0.00 | $719,617 | 0M | 1.00x | 11.64x |

**Verdict at defaults: depends on paid demand arriving by month 29.**

**Status: UNDECIDED.** `demand.arrival_month` (unmeasured, default 6, measure): holds below 30, breaks above; `issuance.monthly0_unb` (unmeasured, default 10,000,000, decide): holds below 15,573,957, breaks above; `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 59,544, holds above.

Unmeasured inputs it reads (85 swept): `demand.arrival_month`, `demand.growth_month`, `demand.start_usd_month`, `issuance.cap_unb`, `issuance.decay`, `issuance.monthly0_unb`, `issuance.seller_share`, `market.earner_sell_share`, `market.site_claim_rate`, `pool.depth_usd`.

Settle it first: decide `issuance.monthly0_unb`.
Source: chat 26 Oct

### Q3. Can locked, issued starter grants secure early routes?

**Question.** Locked starter grants as day-1 bonds: attack cost and gain on never-paid routes, and grant farming by Sybils with and without a record requirement.

**Assumptions.**
- `attack.never_paid_gain_usd` = 20 (assumption: what fraud on a never-paid route is worth to its author)
- `attack.p_detect` = 0.5 (assumption: chance fraud is proven and the bond burned)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `refund.min_lines` = 20 (Annex B refund right / A23)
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

Unmeasured inputs it reads (85 swept): `attack.never_paid_gain_usd`, `attack.p_detect`, `identity.capital_apr`.
Source: chat 26 Oct

### Q4. Bond = k x trailing 30-day UNB earnings, all in UNB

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

Unmeasured inputs it reads (85 swept): `attack.fraud_gain_months`.
Source: chat 26 Oct

### Q5. 'If they attack, it gets harder as they drive UNB up'

**Question.** Cost to capture 3 of 5 key-share seats on 50% of routes when each seat needs a bond bought in the pool: pool depth $10k/$100k/$1M, fast vs slow, with and without lending, dump-then-buy, selling the bond back.

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.seat_bond_usd` = 10.0 (assumption: Lewis 26 Oct 'bought, locked UNB for key-share seats'; no amount set)
- `seats.target_route_share` = 0.5 (Lewis 26 Oct: 3 of 5 seats on 50% of routes)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `seats.honest_seats`.
Source: chat 26 Oct

### Q6. Cold start as the map grows: who earns what, and does any claim pay its gas?

**Question.** 1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01, on the map at months 0 / 12 / 24 / 48 / 60 and at the ceiling: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.

**Assumptions.**
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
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
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf over R(t) routes, so the same demand spreads thinner as the map grows.
- The founder holds `founder_share` of the traffic; the other contributors split the rest equally.

**Metric.** share of routes whose monthly contributor income pays one claim (default agents and fee), on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** At the pilot (1,000 agents, $0.01 a fetch) the whole network takes $200.00 a month whatever the map's size: the founder $120.00, each other contributor $0.00, each holder node $0.00. On the month-0 map (1,019 routes) 100% of routes earn enough in a month to pay one $0.006 claim; on the month-60 map (591,575 routes, same demand) 0.2%: the same paid fetches spread over more routes. The map is not fixed: sites(t) grows from today's 641 indexed sites (month 0 only) toward the indexable web (216,700,000 sites, sourced range 33.9M to 1.49B); speed (`map.midpoint_months`) and shape (`map.shape`) are unmeasured and swept, or growth follows the token flywheel (`map.growth`). Routes R(t) = sites(t) x 1.59 routes per site (measured 1.18-3.12). At $0.0001 almost no route pays gas until 100,000 agents. Nobody but the founder earns a wage at any size tested below 100,000 agents at $0.01.

| number | value |
|---|---|
| network $/month | $200.00 |
| routes paying gas, month 0 | 100% |
| routes paying gas, month 60 | 0.2% |

| agents | fee | network $/mo | founder | each other contributor | each holder node | all sites (escrow) | top route, contributor | routes whose claim pays gas, month 0 | sites whose claim pays gas, month 0 |
|---|---|---|---|---|---|---|---|---|---|
| 1,000 | $0.0001 | $2.00 | $1.20 | $0.00 | $0.00 | $0.60 | $0.21 | 2% | 2% |
| 1,000 | $0.001 | $20.00 | $12.00 | $0.00 | $0.00 | $6.00 | $2.15 | 21% | 18% |
| 1,000 | $0.01 | $200.00 | $120.00 | $0.00 | $0.00 | $60.00 | $21.50 | 100% | 100% |
| 10,000 | $0.0001 | $20.00 | $12.00 | $0.00 | $0.00 | $6.00 | $2.15 | 21% | 18% |
| 10,000 | $0.001 | $200.00 | $120.00 | $0.00 | $0.00 | $60.00 | $21.50 | 100% | 100% |
| 10,000 | $0.01 | $2,000 | $1,200 | $0.00 | $0.00 | $600.00 | $214.97 | 100% | 100% |
| 100,000 | $0.0001 | $200.00 | $120.00 | $0.00 | $0.00 | $60.00 | $21.50 | 100% | 100% |
| 100,000 | $0.001 | $2,000 | $1,200 | $0.00 | $0.00 | $600.00 | $214.97 | 100% | 100% |
| 100,000 | $0.01 | $20,000 | $12,000 | $0.00 | $0.00 | $6,000 | $2,150 | 100% | 100% |

| agents (fee $0.01) | routes paying gas, month 0 (1,019 routes) | routes paying gas, month 12 (3,640 routes) | routes paying gas, month 24 (13,003 routes) | routes paying gas, month 48 (165,824 routes) | routes paying gas, month 60 (591,575 routes) | routes paying gas, ceiling (344,553,000 routes) |
|---|---|---|---|---|---|---|
| 1,000 | 100.0% | 42.6% | 11.1% | 0.8% | 0.2% | 0.0% |
| 10,000 | 100.0% | 100.0% | 89.9% | 6.3% | 1.7% | 0.0% |
| 100,000 | 100.0% | 100.0% | 100.0% | 51.2% | 13.8% | 0.0% |

**Verdict at defaults: breaks (from month 11 as the map grows).**

**Status: FIRM breaks.** no swept input flips it (8 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `market.agents`, `market.routes_per_agent_month`, `market.zipf_s`.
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
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Price paths: 200 seeded random walks with `vol_month` monthly volatility.
- Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case.

**Metric.** earner pay over 60 days after -80%, UNB now, as share of before. **Pass threshold:** < 80% (USDC wins: UNB now cannot match it).

**Result.** USDC wins on both user-facing numbers. Buyers' dollar cost per fetch varies by 64% (p90) with UNB-quoted fees and 0 in USDC; earners keep 41% of their pay in the 60 days after an 80% fall under UNB now vs 100% in USDC. UNB now earns the company only the pool fee ($4,400/mo at $25,000/mo paid); USDC earns $1,250/mo under split 60/30/5/5. From $200.00/mo growing 25%/mo the trigger is met in month 30.

| number | value |
|---|---|
| trigger month | 30 |
| earner pay after -80%, UNB now | 41% |

| design | buyer $ cost per fetch, p90 deviation | earner pay, 60 days after -80% | company protocol revenue at $25,000/mo paid |
|---|---|---|---|
| UNB now, UNB-quoted | 64.4% | 41% | $4,400/mo |
| UNB now, USD-quoted auto-swap | 4.0% | 60% | $4,400/mo |
| USDC + ledger | 0.0% | 100% | $1,250/mo |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `fees.reprice_days`.
Source: chat 26 Oct

## Red team S1-S8, reproduced and re-run

### S0. Do the red team's S1-S8 numbers reproduce?

**Question.** Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.

**Metric.** lines that differ. **Pass threshold:** 0.

**Result.** 117 lines recomputed, 0 differ from the recorded output (S2 uses the same seed 2026 and the same ring sampler; the rest are closed forms).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S1. Cold start, re-run at Draft 51's illustrative fee

**Question.** What does the network pay at pilot size now that the illustrative fee is $0.01 (Draft 50: $0.0001)?

**Assumptions.**
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** network $/month at the pilot. **Pass threshold:** no threshold in the paper; Draft 51 answers it with the hosted browser as the outer layer.

**Result.** $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. The fee change is a number in a paper, not demand: the same agents pay 100x more only if they still choose the route over the browser (A10). The retired $100k/month milestone would need 500,000 agents.

**Verdict at defaults: depends on agents accepting a 100x higher fee (A10).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.agents`, `market.routes_per_agent_month`.

Unmeasured inputs it reads (85 swept): `market.agents`, `market.routes_per_agent_month`.

Settle it first: measure `market.agents`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S2. Key-share seat capture under Draft 51 (seat needs a payer record)

**Question.** With ring positions fixed at H(agentId) and a payer record per seat, what does taking 3 of 5 seats on most routes cost?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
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

Unmeasured inputs it reads (85 swept): `identity.capital_apr`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S3. Treasury unlock: faked milestone vs Draft 51 time vesting

**Question.** Can insiders still move the treasury's unlock by paying themselves?

**Assumptions.**
- `treasury.cliff_months` = 12 (A24)
- `treasury.linear_months` = 36 (A24)
- `supply.treasury_share` = 0.3 (§12 Table 14)
- `supply.total_unb` = 1000000000 (§12 Table 14)

**Metric.** UNB unlocked by fake volume. **Pass threshold:** 0.

**Result.** Closed. Vesting reads only time (Lean `vest_ignores_volume`), so self-paid volume unlocks nothing. The $87 fake (S3) no longer buys anything.

| month | treasury vested (UNB) |
|---|---|
| 6 | 0M |
| 12 | 0M |
| 24 | 100M |
| 36 | 200M |
| 48 | 300M |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; Lean vest_ignores_volume (A24)

### S4. Bounties and treasury match (now an Annex D proposal)

**Question.** If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** attacker gain / cost, 100 bounties with $5 caps. **Pass threshold:** < 1.

**Result.** Yes, unchanged: 100 matched bounties with $5 caps cost $3.30 in gas and pay $500; the funder can still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 removed bounties from the rules, so this binds only if the proposal is adopted.

**Verdict at defaults: breaks (if adopted).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S5. Free-riding by fail-marking under the earned refund right

**Question.** Fresh ids now pay on fetch. Can a copier still take the map cheaply?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (Annex B / A23)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- The copier builds the refund right with self-paid lines (free, A16) and keeps padding with self-paid lines so its failure rate stays at 25% while every foreign line is marked failed.
- The map is R(t) routes (M1), not the red team's fixed 2,000; the result is shown at each checkpoint.

**Metric.** cost to copy the whole map (its largest size within 60 months) as a share of paying for it. **Pass threshold:** >= 75% (the paper's 25% bound).

**Result.** Fresh ids get nothing free now. But one id with a self-paid record copies all 591,575 bodies of the month-60 map for $3.20 instead of $5,916 (100% avoided), padding with 1,774,725 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.

| when | routes | copy cost by padding | paying for every body | avoided |
|---|---|---|---|---|
| month 0 | 1,019 | $0.02 | $10.19 | 99.8% |
| month 12 | 3,640 | $0.04 | $36.40 | 99.9% |
| month 24 | 13,003 | $0.07 | $130.03 | 99.9% |
| month 48 | 165,824 | $0.90 | $1,658 | 99.9% |
| month 60 | 591,575 | $3.20 | $5,916 | 99.9% |
| ceiling | 344,553,000 | $1,861 | $3,445,530 | 99.9% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (6 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `gas.lines_per_claim`, `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6. UNB falls 80%: pledge re-trigger under Draft 51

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

Unmeasured inputs it reads (85 swept): `fees.reprice_days`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6b. Unbonding sell wall, after a crash and after a pump

**Question.** Locked pledges release 30 epochs after they fall: what does that do to a thin pool?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))

**Metric.** further price fall from a crash exit wave at default depth. **Pass threshold:** < 25%.

**Result.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 452,488, holds above.

Unmeasured inputs it reads (85 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S7. FDRY airdrop sell pressure with Draft 51's 6-12 month vest

**Question.** Re-run S7 with the paper's 6 and 12 month vests (S7 used 9).

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; memory 24 Oct says the airdrop was dropped, the paper still has it

### S8. Listing priority race under Draft 51

**Question.** Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** copier window when the contributor waits for the reserve root. **Pass threshold:** <= 1 hour.

**Result.** Mostly closed: posting its own root costs the contributor $0.006 from its first claim. A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration share outside gaps and no stake demotion, so a copy earns only on price.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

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

**Question.** With verified complaints only, and failed lines paying the holders' 10% (refund right) or the full fee (fresh wallets), what can a rival still gain?

**Assumptions.**
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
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

**Question.** How many honest payers lose the right, and what can a cheater avoid?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (Annex B / A23)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))

**Metric.** share of fees a payer with the right can avoid. **Pass threshold:** <= 25% (Lean bound, A23).

**Result.** Fresh wallets get nothing free. Honest payers losing the right: 2.7% at 20 lines, 2.0% at 50, 1.0% at 500. Shading just under 25% avoids 18% (paper: about 17%). Padding with free self-paid lines avoids 100% of what it owes others: the bound holds on its own lines, not on others'.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md; Lean refund_avoidance_bounded

### E5. Withholding holders under Draft 51 (moved off the ring)

**Question.** Does stepping withholders off the ring keep routes alive, and what does re-entry cost a seat attacker?

**Assumptions.**
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `seats.evict_max_epochs` = 32 (Annex B withholding holders)

**Metric.** routes dead on day 30, 30% withholding, EVICT rule. **Pass threshold:** 0%.

**Result.** Yes in simulation: the EVICT rows of E5 (the Draft 51 rule) keep 100% of routes alive even with 30% withholding or a targeted 3-of-5. A withholder is out for 1, 2, 4 up to 32 epochs; an attacker re-enters with fresh recorded ids (new random positions) for about $0.14 per 3 seats when records are self-paid, so eviction slows a seat attacker but does not price it out. E5 used true serve rates; the rule uses receipts, which a 3-withholder set does not produce (stated in RESULTS.md).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md (EVICT rows = Draft 51 rule)

### E6. Holding economics by split

**Question.** With no cost floor, which routes attract holders under each split?

**Assumptions.**
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))

**Metric.** fetches covered by holders at holder cost 0.01 fee units per route-day. **Pass threshold:** >= 90%.

**Result.** Under 60/30/10, 99% of fetches have holders at 0.01 fee units per route-day (E6). Under 60/30/5/5 or 60/35/5 the holder share is zero, so no route attracts a holder and threshold keys have nobody to hold them: those splits need a different holding design. Current split 60/30/5/5: 0%.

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

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E7. Trial-credit farming with the $5 deposit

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

Unmeasured inputs it reads (85 swept): `identity.capital_apr`.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E9. Review farm price at Draft 51's fee

**Question.** What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)

**Assumptions.**
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))

**Metric.** fees per colluder per day (E9 range). **Pass threshold:** paper says about 30.

**Result.** E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each.

**Verdict at defaults: breaks (paper understates by up to 2x).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

## Past assumptions and questions

### P1. How much of a fake fee does a self-payer get back, by split?

**Question.** Lewis (16 Oct) argued fake volume loses ~17%. What does each split actually leave a self-payer who owns the route, the site and the holders?

**Assumptions.**
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))

**Metric.** loss per fake fee, owning everything, current split. **Pass threshold:** > 10% to call wash costly.

**Result.** Under 60/30/10 a party that owns route, site and holders loses nothing per fake fee (Lean `wash_own_everything`), only the pool round trip if it buys UNB (8.0%). The 17% figure needed a 4% pool fee each way, which Draft 51 does not have. 60/30/5/5 makes every fake fee lose at least 10% (burn and platform), the only split here where washing always costs.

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

**Verdict at defaults: breaks.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: memory-index Unbrowse 798fb3b73449 16 Oct; unbrowse-economy-review-2026-10-22.md C5; Lean wash_* (A16)

### P2. Is the UNB locked by pledges material against the float?

**Question.** Economy review C8: locked UNB vs the 50% public float, by monthly paid volume.

**Assumptions.**
- `supply.pool_share` = 0.5 (§12 Table 14 (public pool))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Every route carries its pledge floors ($1 listing + 5 x $0.10 holding), so floors grow with R(t) (M1), not with the red team's fixed 2,000 routes.

**Metric.** monthly paid volume at which pledges lock as much as the float, month 0. **Pass threshold:** <= $1M/month to matter at launch.

**Result.** At pilot volume on the month-0 map pledges lock about $1,648, 0.3% of a $500,000 float, and lock as much as the float only at about $830,786/month of paid fees. Floors are per route, so they grow with the map: the floors alone lock as much as the float (at the launch price) from month 55.

| when | routes | locked / float at $200/month | at $25k/month | at $1M/month | paid $/month for locked = float |
|---|---|---|---|---|---|
| month 0 | 1,019 | 0.3% | 3.3% | 120.3% | $830,786 |
| month 12 | 3,640 | 1.1% | 4.1% | 121.1% | $824,233 |
| month 24 | 13,003 | 3.9% | 6.9% | 123.9% | $800,826 |
| month 48 | 165,824 | 49.8% | 52.7% | 169.7% | $418,773 |
| month 60 | 591,575 | 177.5% | 180.5% | 297.5% | floors alone exceed the float |
| ceiling | 344,553,000 | 103365.9% | 103368.9% | 103485.9% | floors alone exceed the float |

**Verdict at defaults: breaks at launch; pledge floors alone match the float from month 55.**

**Status: FIRM breaks.** no swept input flips it (5 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`.
Source: unbrowse-economy-review-2026-10-22.md C8; §9

### P3. Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes

**Question.** Recompute the paper's lock figure.

**Assumptions.**
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `pledge.k_months` = 1.0 (Annex B k = 1)

**Metric.** total locked. **Pass threshold:** $700k-$715k.

**Result.** $615,000 with every entry paying its floor on top ($610,000 listing, $5,000 holding). Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: §9, A18

### P4. Is the rewards reserve big enough, and is selling it 'a small sale'?

**Question.** Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price impact of selling the USDC part (gas sponsorship) into the pool.

**Assumptions.**
- `supply.reserve_share` = 0.2 (Annex B Draft 56: 20% rewards reserve (24 Oct 2026))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `reserve.spend_usd_24m` = 51000 (§12: about $51k over 24 months)
- `reserve.sponsor_usdc_share` = 0.71 (§12: $50 of $70 a day is gas sponsorship paid in USDC (sold UNB))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** price fall from 24 months of sponsorship sales with no buyers. **Pass threshold:** < 10% to call it small.

**Result.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At an FDRY-like $172k FDV it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.

| launch FDV | reserve value | budgets as share | reserve after -80% |
|---|---|---|---|
| $172,000 | $34,400 | 148% | $6,880 |
| $1,000,000 | $200,000 | 26% | $40,000 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 669,409, holds above.

Unmeasured inputs it reads (85 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: §12; memory-index Unbrowse 798fb3b73449 23 Oct; claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P5. Can the company live on protocol revenue? (team $15k/month)

**Question.** Paid volume needed for the company to cover $15k/month from the pool fee, a platform share, or Lewis's flat 3%.

**Assumptions.**
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3 (owner-stated))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))

**Metric.** paid volume needed with the current split and pool fee. **Pass threshold:** <= $100k/month to fund the team early.

**Result.** Under the paper (60/30/5/5, 4.0% pool fee) the company keeps 17.60% of paid volume and needs $85,227/month of paid fees to cover $15,000. Annex D's 'at most about $10k a month at $1M' checks out ($176,000). A 5% platform share cuts the need to about $300k/month.

| split | company fee | company take of paid $ | paid $/month for $15k |
|---|---|---|---|
| 60/30/10 | 0.5% pool fee | 0.90% | $1,666,667 |
| 60/30/10 | flat 3% (Lewis 24 Oct) | 5.40% | $277,778 |
| 60/30/5/5 | 0.5% pool fee | 5.90% | $254,237 |
| 60/30/5/5 | flat 3% (Lewis 24 Oct) | 10.40% | $144,231 |
| 60/35/5 | 0.5% pool fee | 5.90% | $254,237 |
| 60/35/5 | flat 3% (Lewis 24 Oct) | 10.40% | $144,231 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `market.earner_sell_share` (unmeasured, default 0.8, measure): breaks below 0.429, holds above.

Unmeasured inputs it reads (85 swept): `market.earner_sell_share`.

Settle it first: measure `market.earner_sell_share`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct; Annex D 'funding development'

### P6. How deep must the pool be for a customer's $1,000 top-up?

**Question.** Memory 24 Oct: below about $100k FDV a $1,000 top-up loses more than 2%. Check, and find the depth.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))

**Metric.** loss on a $1,000 top-up at default depth. **Pass threshold:** <= 2%.

**Result.** A $1,000 top-up loses 4.9% at $100,000 depth; 2% needs about $1,000,000,000 of USDC on each side. At Argus-style launch liquidity ($5-10k) it loses 9-17%.

| pool depth / side | top-up loss (impact + fee) |
|---|---|
| $10,000 | 12.4% |
| $50,000 | 5.8% |
| $100,000 | 4.9% |
| $500,000 | 4.2% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `pool.depth_usd`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P7. Mapper economics: fetches a route needs to cover its upkeep

**Question.** Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.

**Assumptions.**
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)

**Metric.** share of routes covering upkeep at pilot demand, on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** 112 paid fetches per route per month (memory said about 112). At pilot demand 2.3% of the month-0 routes get there and 0.0% of the month-60 map's; at 100,000 agents 100.0% and 0.2%. A fixed demand spread over a growing map covers less of it.

| agents | routes covering upkeep, month 0 | routes covering upkeep, month 12 | routes covering upkeep, month 24 | routes covering upkeep, month 48 | routes covering upkeep, month 60 | routes covering upkeep, ceiling |
|---|---|---|---|---|---|---|
| 1,000 | 2.3% | 0.6% | 0.1% | 0.0% | 0.0% | 0.0% |
| 10,000 | 18.5% | 4.8% | 1.2% | 0.1% | 0.0% | 0.0% |
| 100,000 | 100.0% | 38.6% | 10.0% | 0.7% | 0.2% | 0.0% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (8 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `market.routes_per_agent_month`, `market.upkeep_usd_route_month`, `market.zipf_s`.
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

Unmeasured inputs it reads (85 swept): none.
Source: memory-index Unbrowse 798fb3b73449 22 Oct

### P9. Escrow nobody claims: how much sits there?

**Question.** If few domains claim their 30%, how much UNB piles up in site escrow, and who could take it?

**Assumptions.**
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)

**Metric.** share of all fees stuck in escrow. **Pass threshold:** Annex B: unclaimed escrow rule not set.

**Result.** With 5% of sites claiming, 28% of all fees sit in escrow: $7,125/month at $25,000. It is a lock nobody decided on; if it is ever swept to the treasury or reserve it is an insider transfer.

**Verdict at defaults: depends on the unclaimed-escrow rule (open).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.site_claim_rate`.

Unmeasured inputs it reads (85 swept): `market.site_claim_rate`.

Settle it first: measure `market.site_claim_rate`.
Source: Annex B (open); red team row 30

### P10. Token research trigger: when would $25k/month from 25 outside payers arrive?

**Question.** From the pilot's paid volume, at what growth does the token trigger fire within a year?

**Assumptions.**
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)

**Metric.** monthly growth needed to trigger in 12 months. **Pass threshold:** <= 25%/month (the 24 Oct planning case).

**Result.** From $200.00/month it takes 71% growth a month to hold $25,000 for 3 months by month 12. At $0.01 a fetch that is 125,000 agents fetching 20 routes a month.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (85 swept): `demand.start_usd_month`.
Source: claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P11. Partner allocation (0.5% of supply) value

**Question.** Memory 20-23 Oct: one partner may get 0.5% of supply. What is it worth at the planning values?

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)

**Metric.** dollar value at launch price. **Pass threshold:** disclosed.

**Result.** $5,000 at $0.001/UNB ($1M FDV); $860.00 at a $172k FDV. Annex D says it comes from the treasury, vests and is disclosed.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: memory-index Unbrowse 798fb3b73449 20-24 Oct

### P12. Knob sweeps and price-path sims of 22-24 Oct

**Question.** Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?

**Metric.** reproduced. **Pass threshold:** yes.

**Result.** Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps.

**Verdict at defaults: depends on porting formal/knobs (not done).**

**Status: FIRM depends.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: memory-index Unbrowse 798fb3b73449 22-24 Oct; formal/knobs (untracked, another agent's work)

## New failure modes

### N1. Self-paid records satisfy every 'record' boundary

**Question.** Draft 51's boundaries (refund right, key-share seat) need a payer record of 20 paid lines on 3 sites over 2 epochs. What does a record cost if the lines are paid to yourself?

**Assumptions.**
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `refund.min_sites` = 3 (Annex B / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `identity.domain_usd_year` = 10.0 (assumption: cost of one domain a year)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- Self-payment on an own route, own site and own holders loses 0 (A16, Lean wash_own_everything).
- A23 and A25 count lines on any 3 sites; only travelling reputation requires domains another wallet claimed.

**Metric.** cost of one record, self-paid, excluding the shared domains. **Pass threshold:** >= $0.20 (what the paper assumes).

**Result.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: calculator sweep, 26 Oct

### N2. Splits without a holder share make failed lines free and leave keys unheld

**Question.** 60/30/5/5 and 60/35/5 (Annex D) drop the holders' 10%. What happens to rules that lean on it?

**Assumptions.**
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `refund.max_fail_rate` = 0.25 (Annex B / A23)

**Metric.** holder share under the chosen split. **Pass threshold:** > 0.

**Result.** Under either fork a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying the map's 591,575 bodies (month 60) by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor.

| split | holder share | a failed line pays | copy 591,575 bodies by padding | holders |
|---|---|---|---|---|
| 60/30/10 | 10% | $0.001 | $594.78 | yes |
| 60/30/5/5 | 0% | $0.00 | $3.20 | no holders (E6) |
| 60/35/5 | 0% | $0.00 | $3.20 | no holders (E6) |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (85 swept): none.
Source: calculator, Annex D vs A23/§6

### N3. Dump-then-buy: when does a borrowed dump make seat bonds free?

**Question.** With a lending market, an attacker dumps borrowed UNB, others follow, and it buys seat bonds in the dip. How much panic selling makes it profitable?

**Assumptions.**
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.max_borrow_share_of_pool`, `pool.panic_follow`, `pool.revert_per_day`, `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `pool.panic_follow`.
Source: calculator, Q5 sweep

### N4. TWAP manipulation of dollar anchors

**Question.** Every dollar anchor (pledges, credits, relayer pay) converts at the pool's own TWAP. What does it cost to double or halve the TWAP for one epoch?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: Annex B 'Dollar anchors'; red team row 24

## Proof-of-stake key-holder seats (pos_seats), Q8-Q14

### Q8. pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes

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
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `attack.attack_price_impact` = 0.1 (assumption: a public attack knocks 10% off UNB)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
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

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct

### Q9. Map-copy value as the map grows, and the seat stake that makes copying it unprofitable

**Question.** What is copying the whole map worth at months 0 / 12 / 24 / 48 / 60 and at the ceiling (its rebuild cost, scripted and model-driven; revenue a competitor could take shown for comparison), and what total honest seat stake gives CoC/PfC >= 1.5 at each point, today and after -80%?

**Assumptions.**
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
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

**Result.** The prize grows with the map. Rebuilding costs $0.00017 a route with the scripted engine and $0.13 with a model driving (measured, 35 live sites), so the whole map is worth $0.17 / $128.42 (scripted / model) at month 0, $0.62 / $458.69 at month 12, $2.21 / $1,638 at 24, $28.19 / $20,894 at 48, $100.57 / $74,538 at 60 and $58,574 / $43,413,678 at the ceiling. The map is not fixed: sites(t) grows from today's 641 indexed sites (month 0 only) toward the indexable web (216,700,000 sites, sourced range 33.9M to 1.49B); speed (`map.midpoint_months`) and shape (`map.shape`) are unmeasured and swept, or growth follows the token flywheel (`map.growth`). Routes R(t) = sites(t) x 1.59 routes per site (measured 1.18-3.12). CoC/PfC >= 1.5 needs honest seat stake of about 7.5x the map value (about 5x that after -80%): $753.36 / $473,345 at month 60, $371,965 / $275,691,787 at the ceiling. The default $50,000 stays above it until month 103 (past the 60-month horizon) scripted and month 39 model-driven: a fixed stake loses to a growing map, so seat stake has to grow with R(t). Upkeep at the assumed $0.67 a route a month would be $396,355 a month at month 60 (unmeasured). The 950 ms replay saves 2.45 s a call, which is what users pay for, not what copying costs. Revenue a competitor could take: $2,700 / $27,000 / $270,000 at 1k / 10k / 100k agents (25% of hosted contribution for 12 months). Seat income pays for only $0.00 of stake at the pilot and $0.00 at 100,000 agents.

| number | value |
|---|---|
| map value scripted / model, month 0 | $0.17 / $128.42 |
| map value scripted / model, month 12 | $0.62 / $458.69 |
| map value scripted / model, month 24 | $2.21 / $1,638 |
| map value scripted / model, month 48 | $28.19 / $20,894 |
| map value scripted / model, month 60 | $100.57 / $74,538 |
| map value scripted / model, ceiling | $58,574 / $43,413,678 |
| min stake, month 60, scripted / model | $753.36 / $473,345 |
| min stake, ceiling, scripted / model | $371,965 / $275,691,787 |
| min stake / map value | 7.5x |
| default stake below 1.5 from, scripted / model | month 103 (past the 60-month horizon) / month 39 |
| map value (b) 1k / 10k / 100k agents | $2,700 / $27,000 / $270,000 |

| when | routes R | map value, scripted | map value, model-driven | min honest stake, scripted | min honest stake, model-driven | min after -80% (scripted, today's $) | CoC/PfC at the default $50,000, scripted / model |
|---|---|---|---|---|---|---|---|
| month 0 | 1,019 | $0.17 | $128.42 | $1.30 | $961.17 | $6.51 | 6.82e+04 / 92 |
| month 12 | 3,640 | $0.62 | $458.69 | $4.65 | $3,398 | $23.25 | 1.91e+04 / 25.7 |
| month 24 | 13,003 | $2.21 | $1,638 | $16.61 | $11,713 | $83.04 | 5.34e+03 / 7.21 |
| month 48 | 165,824 | $28.19 | $20,894 | $211.65 | $132,683 | $1,057 | 419 / 0.565 |
| month 60 | 591,575 | $100.57 | $74,538 | $753.36 | $473,345 | $3,752 | 117 / 0.158 |
| ceiling | 344,553,000 | $58,574 | $43,413,678 | $371,965 | $275,691,787 | $1,859,826 | 0.202 / 0.000272 |

| map value | min honest seat stake, today | min, after -80% (today's $) | min, per-epoch resampling | stake / map value | first month the map is worth this, scripted / model |
|---|---|---|---|---|---|
| $1,000 | $7,290 | $35,099 | $48,002 | 7.3x | 82 / 20 |
| $10,000 | $63,503 | $317,517 | $426,711 | 6.4x | 106 / 42 |
| $100,000 | $635,034 | $3,175,172 | $4,267,112 | 6.4x | never / 63 |
| $1,000,000 | $6,350,344 | $31,751,720 | $42,671,125 | 6.4x | never / 85 |
| $10,000,000 | $63,503,439 | $317,517,197 | $426,711,250 | 6.4x | never / 109 |
| $100,000,000 | $635,034,394 | $3,175,171,969 | $4,267,112,498 | 6.4x | never / never |

| agents (fee $0.01) | stake the holders' 10% can pay for at 10% cost of capital (Gans-Gandal) |
|---|---|
| 1,000 | $0.00 |
| 10,000 | $0.00 |
| 100,000 | $0.00 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `map.midpoint_months` (unmeasured, default 120, measure): breaks below 71, holds above; `mapvalue.regime` (unmeasured, default scripted, measure): breaks at model.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `identity.capital_apr`, `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `map.midpoint_months`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q13; Lewis 26 Oct map-over-time correction

### Q10. Rented stake: lending market and liquid staking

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
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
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

**Result.** No. Renting costs the borrow rate on the stake for 67.0 epochs (activation + hold + unbonding): $1,836 to hold 50% at $50,000 of honest stake, 36.505x a $50.28 profit. Rent alone clears 1.5x even with no unbonding, because the measured map prize is small. Profit grows with the map while rent does not: rent / profit falls below 1.5 from month 91 (past the 60-month horizon) scripted, month 28 model-driven. What limits renting is the size of the lending market ($50,000 lendable at 5% of supply), not the lock. A wrapper at 29% of seat stake holds 3 of 5 on 15% of routes by itself; whoever controls it needs only 42% of the rest of the stake for 50%, and its token holders never wait out unbonding.

| number | value |
|---|---|
| rent cost, default | $1,836 |
| rent / profit | 36.505 |
| unbonding needed for 1.5x | 0 |
| routes a 29% wrapper holds | 15% |

| honest seat stake | stake to rent (50%) | lendable covers it | rent cost | rent / profit (largest map to month 60) | unbonding epochs needed for 1.5 |
|---|---|---|---|---|---|
| $10,000 | $10,000 | yes | $367.12 | 7.301 | 0 |
| $50,000 | $50,000 | yes | $1,836 | 36.505 | 0 |
| $1,000,000 | $1,000,000 | no (lendable $50,000) | $36,712 | 730.101 | 0 |

| when | rent / profit, scripted | rent / profit, model-driven | unbonding for 1.5, scripted | unbonding for 1.5, model-driven |
|---|---|---|---|---|
| month 0 | 2.12e+04 | 28.6 | 0 | 0 |
| month 12 | 5.93e+03 | 8 | 0 | 0 |
| month 24 | 1.66e+03 | 2.24 | 0 | 8 |
| month 48 | 130 | 0.176 | 0 | 535 |
| month 60 | 36.5 | 0.0493 | 0 | 2,003 |
| ceiling | 0.0627 | 8.46e-05 | 1,566 | 1,188,412 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `map.midpoint_months` (unmeasured, default 120, measure): breaks below 80, holds above; `mapvalue.regime` (unmeasured, default scripted, measure): breaks at model.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `lending.borrow_apr`, `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `pos.honest_stake_usd`.

Settle it first: measure `map.midpoint_months`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q11

### Q11. Insider capture: treasury, FDRY, reserve and LP staking seats

**Question.** Share of routes the 30% treasury (after cliff), FDRY 10%, the reserve and the LP could capture if allowed to stake seats, under Draft 51 supply vs an earned-only fixed-cap halving release; with and without an insider ban.

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.treasury_share` = 0.3 (§12 Table 14)
- `supply.fdry_share` = 0.0 (Annex B Draft 56: FDRY 10% folded into the rewards reserve, no airdrop (24 Oct 2026))
- `supply.reserve_share` = 0.2 (Annex B Draft 56: 20% rewards reserve (24 Oct 2026))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `treasury.cliff_months` = 12 (A24)
- `treasury.linear_months` = 36 (A24)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pos.insider_ban` = False (Lewis 26 Oct brief: insider-eligibility ban on seats, off by default)
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- Only vested UNB can stake ('bought or earned'); FDRY vests linearly from month 6 to 12 and is counted as one block (worst case: it moved to the reserve, memory 24 Oct, or its holders coordinate). The LP's UNB is the pool's UNB side, which it can withdraw.
- Honest public stake is `pos.honest_stake_usd` at the launch price.
- Earned-only: each month releases issuance.per_paid_usd of UNB (at the launch price) per verified paid dollar, up to a halving budget; the rest burns. The founder, as top contributor, earns founder_share of the contributor 60% and stakes all of it.
- A ban binds wallets the chain can name (vesting contract, reserve, LP); UNB already paid out cannot be traced.

**Metric.** routes all company-controlled blocks capture at month 24, Draft 51 supply, no ban. **Pass threshold:** 0% (< 1%).

**Result.** Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 98.8% of routes; even at month 0 the reserve and LP alone take 97.7%. Earned-only does not fix it by itself: the founder earns 60% of every release as the top contributor and holds 3 of 5 on 100.0% of routes at month 24. A ban on named insider wallets takes both to 0, and leaves the seats to whatever little stake outsiders earn (Q14).

| number | value |
|---|---|
| company blocks, month 24 | 98.8% |
| all insiders, month 24 | 98.8% |
| founder under earned-only, month 24 | 100.0% |

| supply | month | insider ban | treasury alone | FDRY alone | reserve alone | LP alone | company (treasury+reserve+LP) | all insiders |
|---|---|---|---|---|---|---|---|---|
| Draft 51 | 0 | no | 0.0% | 0.0% | 94.2% | 79.0% | 97.7% | 97.7% |
| Draft 51 | 0 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 12 | no | 0.0% | 0.0% | 94.2% | 79.0% | 97.7% | 97.7% |
| Draft 51 | 12 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 24 | no | 79.0% | 0.0% | 94.2% | 79.0% | 98.8% | 98.8% |
| Draft 51 | 24 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 48 | no | 97.7% | 0.0% | 94.2% | 79.0% | 99.6% | 99.6% |
| Draft 51 | 48 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| earned-only, 1,000 agents | 24 | no | - | - | - | - | 100.0% (founder) | 100.0% |
| earned-only, 1,000 agents | 24 | yes | - | - | - | - | 0.0% (founder) | 0.0% |
| earned-only, 100,000 agents | 24 | no | - | - | - | - | 100.0% (founder) | 100.0% |
| earned-only, 100,000 agents | 24 | yes | - | - | - | - | 0.0% (founder) | 0.0% |

**Verdict at defaults: breaks without the insider ban.**

**Status: UNDECIDED.** `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 3,386,451, holds above.

Unmeasured inputs it reads (85 swept): `pool.depth_usd`, `pos.honest_stake_usd`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q10

### Q12. Withholding under an inactivity leak vs Draft 51 benching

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

Unmeasured inputs it reads (85 swept): `pos.eject_below`, `pos.leak_half_epochs`.
Source: Lewis PoS brief, 26 Oct; reuses E5

### Q13. Slow accumulation and dump-then-stake against pos_seats

**Question.** Buying the UNB for 50% of seat stake slowly (N3's pool model) or after a borrowed dump: does pos_seats price it better than the dollar-pegged bond did?

**Assumptions.**
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.borrow_share_supply`, `pool.depth_usd`, `pool.panic_follow`, `pool.revert_per_day`, `pos.honest_stake_usd`.

Settle it first: measure `pool.panic_follow`.
Source: Lewis PoS brief; N3, Q5

### Q14. Start small: security over 24 months when seat stake is only earned UNB

**Question.** Seat stake comes only from UNB earned under a fixed-cap halving schedule paid per verified paid dollar, at the Q6 demand (1k / 10k / 100k agents, fee $0.01), while the map grows. When does CoC/PfC first exceed 1.5?

**Assumptions.**
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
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

**Result.** First reaches 1.5 in month 1 at 1,000 agents, 1 at 10,000 agents, 1 at 100,000 agents. Paid at $1.00 of UNB per verified paid dollar, the release is 0.20M UNB a month at 1,000 agents (budget 10.4M; the rest burns), so earned seat stake after 24 months is $2,916 / $29,160 / $151,875 at 1k / 10k / 100k agents against a map whose rebuild cost has grown to $1.99 by month 24 (scripted; $1,638 model-driven). CoC/PfC at month 24 is 296.384 / 3344.765 / 18045.327; UNB price multiple needed for 1.5: met / met / met. Earned stake grows with paid volume; the prize grows with R(t). A full budget (every UNB the schedule allows, staked as above) is $151,875 of stake by month 24 at the launch price, enough for a map worth at most $23,916; and paying more UNB per paid dollar is washable without attested payers (X3).

| number | value |
|---|---|
| first month CoC/PfC >= 1.5 | 1,000 agents: 1, 10,000 agents: 1, 100,000 agents: 1 |
| full halving budget staked by month 24, launch price | $151,875 |
| largest map that budget secures at 1.5 | $23,916 |
| price multiple needed at month 24, 1k/10k/100k | met / met / met |

| agents | month | verified paid $/month | UNB released (cum.) | seat stake at launch price | map value at that month (scripted) | CoC/PfC | CoC/PfC after -80% | CoC/PfC, model-driven rebuild |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 6 | $200.00 | 1.20M | $729.00 | $0.29 | 495.623 | 98.960 | 0.669 |
| 1,000 | 12 | $200.00 | 2.40M | $1,458 | $0.56 | 526.073 | 104.864 | 0.71 |
| 1,000 | 24 | $200.00 | 4.80M | $2,916 | $1.99 | 296.384 | 58.876 | 0.4 |
| 10,000 | 6 | $2,000 | 12.00M | $7,290 | $0.29 | 5093.779 | 1001.844 | 6.87 |
| 10,000 | 12 | $2,000 | 24.00M | $14,580 | $0.56 | 5569.815 | 1074.571 | 7.51 |
| 10,000 | 24 | $2,000 | 48.00M | $29,160 | $1.99 | 3344.765 | 619.287 | 4.51 |
| 100,000 | 6 | $20,000 | 62.50M | $37,969 | $0.29 | 30453.846 | 5542.152 | 41.1 |
| 100,000 | 12 | $20,000 | 125.00M | $75,937 | $0.56 | 32227.314 | 6379.384 | 43.5 |
| 100,000 | 24 | $20,000 | 250.00M | $151,875 | $1.99 | 18045.327 | 3609.065 | 24.3 |

**Verdict at defaults: depends on agents: first month 1,000: 1, 10,000: 1, 100,000: 1.**

**Status: UNDECIDED.** `map.midpoint_months` (unmeasured, default 120, measure): breaks below 29, holds above.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.stake_share`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.routes_per_agent_month`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `map.midpoint_months`.
Source: Lewis PoS brief, 26 Oct

## Questions from the token-thesis analysis run, X1-X4

### X1. Exit loss, not purchase cost, as the seat KPI

**Question.** Attacker's net USD loss to hold 3 of 5 seats on 50% of routes for attack.hold_months, then exit (fixed $50 bond and pos_seats), against the $10k target.

**Assumptions.**
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pool.revert_per_day`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q8

### X2. Slow accumulation premium

**Question.** Cost over spot value when buying seat collateral over 1, 7, 30, 90 days.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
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

Unmeasured inputs it reads (85 swept): `pool.depth_usd`, `pool.revert_per_day`, `pool.twap_days`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q9

### X3. Issuance wash by role set

**Question.** Profit per $1 self-paid when issuance (or an earned-only release) pays per paid dollar, for role sets {route}, {route, site}, {route, site, holders}.

**Assumptions.**
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.pool_fee` = 0.04 (Annex B Draft 56: 4% per trade, 3% at 20,000 daily active agents (16 and 24 Oct 2026))
- Self-payment loses only the shares paid to roles the payer does not own (A16; Lean wash_* theorems).
- Draft 51 mints nothing (§7), so the wash pays only under paid_use issuance or Q14's earned-only release.

**Metric.** best profit per $1 self-paid at issuance.per_paid_usd, without attestation. **Pass threshold:** < 0.

**Result.** Owning route, site and holders, a self-payer loses nothing, so any issuance per paid dollar is profit: +0.820 per $1 at $1.00 of UNB per paid dollar. Draft 51 (no issuance) is safe. An earned-only release (Q14) is safe only if it counts dollars from attested unrelated payers.

| UNB issued per paid $ | {route} | {route, site} | {route, site, holders} |
|---|---|---|---|
| $0.00 | -0.400 | -0.100 | -0.100 |
| $0.05 | -0.430 | -0.130 | -0.130 |
| $0.10 | -0.380 | -0.080 | -0.080 |
| $0.50 | +0.020 | +0.320 | +0.320 |
| $1.00 | +0.520 | +0.820 | +0.820 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `issuance.per_paid_usd` (unmeasured, default 1, decide): holds below 0.18, breaks above.

Unmeasured inputs it reads (85 swept): `gas.lines_per_claim`, `issuance.per_paid_usd`.

Settle it first: decide `issuance.per_paid_usd`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q12

### X4. Grant farming: G x P(vest) - entry cost

**Question.** Farmer profit per identity for a starter grant G, and the largest grant that is not farmed, by identity rule.

**Assumptions.**
- `grant.usd` = 20.0 (assumption: starter grant per identity (Q3 needs $40 to deter a $20 fraud))
- `grant.p_vest_farmer` = 0.9 (assumption: a farmer meets the vest condition (self-paid records satisfy it, N1))
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.personhood_usd` = 5.0 (assumption: grey-market price of one verified person)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))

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

Unmeasured inputs it reads (85 swept): `grant.p_vest_farmer`, `grant.usd`, `identity.capital_apr`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q16; Q3

## Dynamic token flywheel vs pos_seats security, F1-F6

### F1. The race: does seat stake grow as fast as the map value?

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's indexed sites (`map.sites0` x `map.routes_per_site`, month 0 only) with the pilot's 20 contributors and 1,000 agents, and the flywheel grows it toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf s = 0.9 over that web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).
- Release = issuance.per_paid_usd / launch price UNB per verified paid dollar (Q14's rule), capped by the halving budget; the founder takes at most `founder_cap` of a release and, as an insider, does not stake (Q11 ban). Others stake earned.stake_share; a contributor who leaves takes its stake.
- Map value = routes x the measured rebuild cost per route (35 live sites, 26 Oct 2026; `mapvalue.regime`: scripted $0.00017 or model-driven $0.126): a copier pays no more than relearning the routes. CoC/PfC = Q9's worst case over attacker stake, read keys and exit, no slash; pool depth moves as sqrt(price).
- All paid use is from attested unrelated payers. Washed paid use would raise issuance and the anchor for free (X3).

**Metric.** lowest CoC/PfC after month 12, base flywheel, central path. **Pass threshold:** >= 1.5.

**Result.** Yes at the scripted rebuild cost: the map is worth only $0.17 at month 0 and $101.69 at month 59, so earned stake stays ahead; CoC/PfC is 1080.308 at month 12. It peaks at 45633.64 in month 37, while paid use grows fast and momentum lifts price 2.3x over the anchor, then falls to 10415.97 by month 59 as growth slows, the premium fades, the halving (month 48) halves new stake and churn takes stake out (13.9% of circulating UNB is staked at month 59). At maturity both sides scale with paid use, so the ratio tends to (staked share) x band x annual paid use / map value; speed changes when, not whether. A fast flywheel is worse late (612.89 at month 59, pay per contributor $31.08 a month against $100.00 reservation): it saturates the agent market, splits a fixed release among more contributors, and churn drains their stake. Over 40 price-shock seeds the base ratio at month 59 is 7069.09 / 9820.30 / 15986.59 (p10 / p50 / p90); 0% of seeds end below 1.5. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 12 is 1.458, below 1.5 in months 0-12.

| number | value |
|---|---|
| lowest CoC/PfC after month 12, slow / base / fast | 195.776 / 1080.308 / 612.891 |
| peak CoC/PfC, base | 45633.64 (month 37) |
| CoC/PfC at month 59, slow / base / fast | 20663.82 / 10415.97 / 612.89 |
| staked share of circulating UNB, month 59 | 13.9% |
| lowest CoC/PfC after month 12, base, scripted / model-driven | 1080.308 / 1.458 |

| flywheel | m12 | m24 | m36 | m48 | m59 | lowest (month) | lowest after m12 | first below 1.5 | last below 1.5 | months >= 1.5 | lowest after m12, 40 seeds p10/p50/p90 | m59, 40 seeds p10/p50/p90 | seeds below 1.5 at m59 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| slow | 195.78 | 875.93 | 3742.29 | 12576.50 | 20663.82 | 30.342 (m0) | 195.776 | never | never | 60 of 60 | 118.358 / 180.424 / 260.133 | 14178.70 / 19637.83 / 32353.24 | 0% |
| base | 1080.31 | 14815.57 | 45495.52 | 28601.21 | 10415.97 | 30.342 (m0) | 1080.308 | never | never | 60 of 60 | 647.150 / 996.209 / 1546.442 | 7069.09 / 9820.30 / 15986.59 | 0% |
| fast | 19839.35 | 75205.78 | 8555.39 | 1760.81 | 612.89 | 30.342 (m0) | 612.891 | never | never | 60 of 60 | 408.119 / 583.073 / 926.598 | 408.12 / 590.77 / 977.77 | 0% |

| month | contributors | routes | demand covered | agents | paid $/month | price / launch | premium over anchor | staked / circulating | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 19 | 1,019 | 17% | 1,000 | $102.26 | 1.0x | 4.08 | 0.0% | $26.33 | $0.17 | 30.342 |
| 6 | 13 | 2,905 | 21% | 2,298 | $284.09 | 2.3x | 3.39 | 0.3% | $627.21 | $0.49 | 253.914 |
| 12 | 17 | 4,590 | 22% | 5,243 | $700.97 | 4.8x | 2.96 | 0.8% | $4,190 | $0.78 | 1080.308 |
| 18 | 33 | 7,296 | 24% | 11,785 | $1,701 | 10.2x | 2.78 | 2.2% | $25,305 | $1.24 | 4209.814 |
| 24 | 71 | 12,865 | 26% | 25,708 | $4,065 | 20.3x | 2.68 | 5.4% | $140,590 | $2.19 | 14815.567 |
| 30 | 159 | 25,126 | 29% | 53,065 | $9,306 | 33.7x | 2.57 | 10.7% | $614,197 | $4.27 | 33964.611 |
| 36 | 343 | 52,161 | 33% | 100,018 | $19,562 | 47.9x | 2.37 | 15.3% | $1,707,920 | $8.87 | 45495.523 |
| 42 | 691 | 108,707 | 36% | 166,126 | $36,123 | 61.7x | 2.10 | 17.5% | $3,190,503 | $18.48 | 40779.768 |
| 48 | 1,275 | 218,224 | 40% | 239,765 | $57,477 | 70.9x | 1.81 | 18.0% | $4,492,024 | $37.10 | 28601.208 |
| 54 | 1,818 | 397,503 | 43% | 306,377 | $79,712 | 77.7x | 1.56 | 15.7% | $4,676,225 | $67.58 | 16345.588 |
| 59 | 2,297 | 598,179 | 46% | 350,930 | $96,449 | 79.0x | 1.40 | 13.9% | $4,484,209 | $101.69 | 10415.968 |

| assumption (unmeasured or swept) | lowest after m12 | highest | m59 | last below 1.5 | contributors m59 | agents m59 |
|---|---|---|---|---|---|---|
| `map.ceiling_sites` = 33,900,000 | 1603.216 | 56608.70 | 14044.38 | never | 3,225 | 441,003 |
| `map.ceiling_sites` = 216,700,000 | 1080.308 | 45633.64 | 10415.97 | never | 2,297 | 350,930 |
| `map.ceiling_sites` = 1,494,915,628 | 719.981 | 35371.77 | 7815.75 | never | 1,602 | 276,365 |
| `mapvalue.regime` = scripted | 1080.308 | 45633.64 | 10415.97 | never | 2,297 | 350,930 |
| `mapvalue.regime` = model | 1.458 | 61.57 | 14.05 | 12 | 2,297 | 350,930 |
| `flywheel.agent_market` = 100,000 | 742.953 | 5090.64 | 1925.47 | never | 325 | 31,563 |
| `flywheel.agent_market` = 1,000,000 | 1080.308 | 45633.64 | 10415.97 | never | 2,297 | 350,930 |
| `flywheel.agent_market` = 10,000,000 | 1124.987 | 109067.79 | 83793.31 | never | 5,251 | 2,007,088 |
| `flywheel.contributor_pool` = 1,000 | 1081.953 | 50338.78 | 20474.39 | never | 735 | 329,588 |
| `flywheel.contributor_pool` = 10,000 | 1080.458 | 46049.33 | 11446.57 | never | 1,950 | 348,183 |
| `flywheel.contributor_pool` = 100,000 | 1080.308 | 45633.64 | 10415.97 | never | 2,297 | 350,930 |
| `market.contributors` = 5 | 1648.466 | 52580.92 | 11446.87 | never | 2,155 | 344,912 |
| `market.contributors` = 20 | 1080.308 | 45633.64 | 10415.97 | never | 2,297 | 350,930 |
| `market.contributors` = 200 | 330.404 | 22577.87 | 6586.71 | never | 3,051 | 379,309 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `mapvalue.regime` (unmeasured, default scripted, measure): breaks at model.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `mapvalue.regime`.
Source: Lewis flywheel brief, 26 Oct

### F2. Weak point: early, hype peak or mature?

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.

**Metric.** lowest CoC/PfC outside the early phase, base, central. **Pass threshold:** >= 1.5.

**Result.** The hype peak phase is the weakest (30.342 (m0)). There is no early phase: the premium peaks at once. The speculative premium peaks in month 0 (4.1x the anchor) with stake still small; at the hype peak the ratio is 30.342 (m0). The growth phase is the strongest: stake has accumulated and momentum still lifts price. Outside the early phase the low is 30.34 (hype peak, month 0). In a fast flywheel the mature phase is the second weak point (612.891 (m59)): growth stops, the premium goes, the halving cuts new stake and churn removes it. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 0 is 0.041, below 1.5 in months 0-12.

| flywheel | lowest early | lowest at hype peak (+-3 months) | lowest growing | lowest mature | premium peaks in month | weakest phase | strongest phase |
|---|---|---|---|---|---|---|---|
| slow | - | 30.342 (m0) | 79.615 (m4) | - | 0 | hype peak | growth |
| base | - | 30.342 (m0) | 151.793 (m4) | 10415.968 (m59) | 0 | hype peak | growth |
| fast | 30.342 (m0) | 8773.934 (m10) | 8555.391 (m36) | 612.891 (m59) | 13 | early | growth |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 0.629, holds above; `mapvalue.regime` (unmeasured, default scripted, measure): breaks at model.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.web_zipf_s`.
Source: Lewis flywheel brief, 26 Oct

### F3. Crash: an 80% fall at the worst point, does the flywheel stall or recover?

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Transient: the fall hits the speculative premium, which mean-reverts at `hype_persist`. Permanent: the market re-rates the value band down by the same 80% for good (the stress case).

**Metric.** months until CoC/PfC is back to min(1.5, 90% of the no-crash path), transient crash at the worst month. **Pass threshold:** <= 12 months.

**Result.** An 80% fall at the worst point (month 48, searched months 3-48) is recovered in 1 months; earlier speculative falls recover CoC/PfC in 1 / 1 / 1 months (falls in month 12 / 24 / 36) but leave fewer contributors for good; a lasting re-rating stalls the flywheel. At month 48 CoC/PfC drops with the price at once (28601.21 to 5720.24) because stake is UNB and the prize is dollars. Contributors fall up to 24% below the no-crash path as pay drops under reservation, taking their stake with them (contributors not back within the 60 months to 90% of the path). The map does not decay (at most 0.0% of routes unmaintained: one contributor keeps 500); it is 12% smaller only because fewer routes are added, and agents dip 1%. CoC/PfC back in 1 months (ends at 7926.53). If the market re-rates usage for good (band 20x to 4x), contributors fall 42% below the path, CoC/PfC ends at 1958.80 (CoC/PfC back in 1 months); contributors end under half the no-crash path for a re-rating in month 12, 24, 36. Priced model ($0.13 a route instead of $0.00017), the lowest ratio after month 12 is 1.458, below 1.5 in months 0-12.

| number | value |
|---|---|
| worst crash month | 48 |
| months to recover CoC/PfC, transient / permanent | 1 / 1 |
| contributors lost, transient / permanent | 24% / 42% |

| crash month | kind | CoC/PfC that month | no-crash CoC/PfC | contributors lost vs no-crash | routes lost | agents lost | months until contributors back to 90% | months until CoC/PfC back | CoC/PfC m59 | outcome |
|---|---|---|---|---|---|---|---|---|---|---|
| 12 | transient | 215.110 | 1080.308 | 25% | 19% | 2% | 47 | 1 | 11929.88 | recovers |
| 12 | permanent | 215.110 | 1080.308 | 69% | 63% | 11% | never | 1 | 3682.98 | stalls |
| 24 | transient | 2725.791 | 14815.567 | 18% | 16% | 2% | never | 1 | 11761.62 | lower path |
| 24 | permanent | 2725.791 | 14815.567 | 64% | 54% | 8% | never | 1 | 2994.56 | stalls |
| 36 | transient | 9099.105 | 45495.523 | 20% | 16% | 2% | never | 1 | 11065.80 | lower path |
| 36 | permanent | 9099.105 | 45495.523 | 58% | 40% | 4% | never | 1 | 2389.80 | stalls |
| 48 | transient | 5720.242 | 28601.208 | 24% | 12% | 1% | never | 1 | 7926.53 | lower path |
| 48 | permanent | 5720.242 | 28601.208 | 42% | 16% | 1% | never | 1 | 1958.80 | lower path |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 3 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (85 swept): `flywheel.web_zipf_s`, `mapvalue.regime`, `market.agents`.

Settle it first: measure `market.agents`.
Source: Lewis flywheel brief, 26 Oct

### F4. Stalled flywheel (Helium case): contributors come, paid demand does not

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's indexed sites (`map.sites0` x `map.routes_per_site`, month 0 only) with the pilot's 20 contributors and 1,000 agents, and the flywheel grows it toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf s = 0.9 over that web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).
- Third case: the Helium schedule with a sticky speculative premium (`hype_persist` 0.98): holders keep paying the launch price for a while although usage is flat.

**Metric.** highest CoC/PfC in 60 months, Helium-style schedule, flat demand. **Pass threshold:** >= 1.5.

**Result.** Earned-only is Helium-proof and stalls instead: with paid use flat at $102.26 a month the release is 102k UNB a month, pay per contributor stays under reservation, contributors fall from 19 to 5, and CoC/PfC never passes 41.809. Under a Helium-style schedule the budget pays out anyway: contributors grow to 33 by month 9, the map grows to 6,007 routes (worth $1.02 to copy), but the anchor is still 20x a flat $1,227 a year spread over 663M UNB, so price falls to 0.0583x launch, stake to $1,690, CoC/PfC to 132.5766, and contributors leave (11 at month 59). With sticky hype the Helium story plays out: contributors reach 56 and routes 35,259, then the premium decays and CoC/PfC peaks at 5171.056. At the scripted rebuild cost that map is cheap enough for the stake to cover it. Priced model ($0.13 a route), the highest CoC/PfC is 0.056 earned-only, 5.020 Helium-style, 6.977 with sticky hype.

| case | month | contributors | routes | paid $/month | UNB released that month | price / launch | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|
| earned-only, flat demand | 0 | 19 | 1,019 | $102.26 | 0.10M | 1.000x | $26.33 | $0.17 | 30.342 |
| earned-only, flat demand | 6 | 11 | 2,862 | $123.31 | 0.12M | 0.559x | $89.40 | $0.49 | 36.700 |
| earned-only, flat demand | 12 | 8 | 4,017 | $130.71 | 0.13M | 0.409x | $102.95 | $0.68 | 30.113 |
| earned-only, flat demand | 24 | 5 | 5,157 | $136.33 | 0.14M | 0.335x | $121.12 | $0.88 | 27.602 |
| earned-only, flat demand | 36 | 5 | 5,375 | $137.27 | 0.14M | 0.318x | $132.14 | $0.91 | 28.895 |
| earned-only, flat demand | 59 | 5 | 5,434 | $137.52 | 0.14M | 0.306x | $141.23 | $0.92 | 30.552 |
| Helium-style schedule, flat demand | 0 | 19 | 1,019 | $102.26 | 10.42M | 1.000x | $2,682 | $0.17 | 3125.024 |
| Helium-style schedule, flat demand | 6 | 32 | 4,073 | $131.02 | 10.42M | 0.376x | $6,142 | $0.69 | 1846.823 |
| Helium-style schedule, flat demand | 12 | 32 | 7,968 | $146.45 | 10.42M | 0.211x | $5,239 | $1.35 | 810.471 |
| Helium-style schedule, flat demand | 24 | 25 | 14,913 | $161.83 | 10.42M | 0.118x | $4,056 | $2.54 | 335.862 |
| Helium-style schedule, flat demand | 36 | 20 | 17,672 | $166.16 | 10.42M | 0.084x | $3,269 | $3.00 | 227.891 |
| Helium-style schedule, flat demand | 59 | 11 | 15,412 | $162.66 | 5.21M | 0.058x | $1,690 | $2.62 | 132.577 |
| Helium-style, sticky hype | 0 | 19 | 1,019 | $102.26 | 10.42M | 1.000x | $2,682 | $0.17 | 3125.024 |
| Helium-style, sticky hype | 6 | 37 | 4,210 | $131.76 | 10.42M | 0.880x | $14,860 | $0.72 | 4439.122 |
| Helium-style, sticky hype | 12 | 49 | 9,316 | $150.19 | 10.42M | 0.697x | $18,974 | $1.58 | 2646.683 |
| Helium-style, sticky hype | 24 | 55 | 22,257 | $172.17 | 10.42M | 0.425x | $16,629 | $3.78 | 984.213 |
| Helium-style, sticky hype | 36 | 46 | 33,113 | $182.84 | 10.42M | 0.266x | $11,521 | $5.63 | 451.220 |
| Helium-style, sticky hype | 59 | 21 | 30,894 | $180.95 | 5.21M | 0.128x | $3,902 | $5.25 | 155.343 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 24 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.halving_months`, `earned.stake_share`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.payback_months`, `flywheel.routes_per_contributor_month`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `map.ceiling_sites`, `map.routes_per_site`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: decide `pool.depth_usd`.
Source: Lewis flywheel brief, 26 Oct; Helium (HNT) 2021-22: hotspots grew ~10x while data credits stayed small

### F5. Speed and price multiple needed for CoC/PfC >= 1.5 after month 12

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- The map is not fixed. It starts from today's indexed sites (`map.sites0` x `map.routes_per_site`, month 0 only) with the pilot's 20 contributors and 1,000 agents, and the flywheel grows it toward the indexable web (`map.ceiling_sites`: Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames). Coverage = share of agent demand (Zipf s = 0.9 over that web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).

**Metric.** lowest CoC/PfC after month 12 at the top of Lewis's band (30x), base speed. **Pass threshold:** >= 1.5.

**Result.** Holding 1.5 from month 12 needs a value band of 1x or less (search floor) annual paid use at base speed (Lewis's KPI: 10-30x); that puts UNB at 1x the launch price in month 24, against Q14's met / met / met for a static map at 1k / 10k / 100k agents, because here the map grows while stake starts at zero. Speed alone: 0.25x or less (grid floor) at 20x, 0.25x or less (grid floor) at 30x; faster flywheels lift the early ratio with momentum but saturate the market and lose it at maturity (F1). Relaxing the start helps most: from month 24 the base flywheel needs 1x or less (search floor), from month 36 1x or less (search floor). Base speed means about 2.2 contributors added a month and paid use growing 16.6% a month over the first 24 months. Priced model ($0.13 a route), holding 1.5 from month 12 at base speed needs a band of 21x.

| number | value |
|---|---|
| band needed from month 12 / 24 / 36, base | 1x / 1x / 1x |
| price at month 24 with the month-12 band | 1x launch (Q14: met / met / met) |
| speed needed at 30x band, from month 12 / 24 / 36 | 0.25x or less (grid floor) / 0.25x or less (grid floor) / 0.25x or less (grid floor) |
| base: contributors a month, paid growth a month (m0-24) | 2.2, 16.6% |

| CoC/PfC >= 1.5 at every month | slow (0.5x): band needed | base (1x) | fast (2x) | 4x |
|---|---|---|---|---|
| after month 12 | 1x (price 0x-1x launch) | 1x (price 0x-2x launch) | 1x (price 3x-8x launch) | 1x (price 3x-48x launch) |
| after month 24 | 1x (price 0x-1x launch) | 1x (price 1x-2x launch) | 1x (price 3x-8x launch) | 1x (price 3x-13x launch) |
| after month 36 | 1x (price 0x-1x launch) | 1x (price 2x-2x launch) | 1x (price 3x-5x launch) | 1x (price 3x-6x launch) |

| CoC/PfC >= 1.5 at every month | value band | speed needed | contributors added a month (m0-24) | paid-use growth a month (m0-24) |
|---|---|---|---|---|
| after month 12 | 10x | 0.25x | -0.6 | 4.9% |
| after month 12 | 20x | 0.25x | -0.6 | 4.9% |
| after month 12 | 30x | 0.25x | -0.6 | 4.9% |
| after month 24 | 10x | 0.25x | -0.6 | 4.9% |
| after month 24 | 20x | 0.25x | -0.6 | 4.9% |
| after month 24 | 30x | 0.25x | -0.6 | 4.9% |
| after month 36 | 10x | 0.25x | -0.6 | 4.9% |
| after month 36 | 20x | 0.25x | -0.6 | 4.9% |
| after month 36 | 30x | 0.25x | -0.6 | 4.9% |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 31 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: decide `pool.depth_usd`.
Source: Lewis flywheel brief, 26 Oct; Q14

### F6. Which single lever moves CoC/PfC most?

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
- `flywheel.routes_per_contributor_month` = 20.0 (assumption: routes a contributor adds a month before the long tail thins)
- `flywheel.maintain_per_contributor` = 500.0 (assumption: routes one contributor keeps working)
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no drift rate measured, memory 2026-10-24))
- `flywheel.web_zipf_s` = 0.9 (assumption: Zipf exponent of agent demand over sites (coverage of demand, not of sites))
- `flywheel.quality` = 0.897 (unbrowse6/docs/eval/registry-sample-latest.json (2026-09-26): 166 of 185 sampled routes with a fresh input answered unseen inputs (sample includes generic read_page tools retired 2026-09-28); lo = 166 of 200 counting the 15 with no fresh input)
- `flywheel.agent_market` = 1000000 (assumption: agents that would use Unbrowse at full coverage; needs Lewis's number)
- `flywheel.agent_speed` = 0.15 (assumption: logistic monthly adoption rate of agents toward market x coverage x quality)
- `flywheel.calls_full` = 60.0 (assumption: paid calls per agent a month at full coverage (about 20 at launch coverage, S1))
- `flywheel.fee_elasticity` = 0.5 (assumption: calls per agent scale as (fee_ref / fee)^0.5)
- `flywheel.founder_cap` = 0.1 (Lewis 26 Oct flywheel brief: cap on the founder's share of each release (Q11 uncapped: 48%); tests 5 / 10 / 20%)
- `flywheel.founder_in_seats` = False (Q11: insiders banned from seats; the founder's earned UNB does not stake)
- `flywheel.release_rule` = paid (Lewis 26 Oct: released only per verified paid dollar (alternative schedule = Helium-style, budget released regardless))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/5/5 (Annex B Draft 56: 60/30/5/5, decided 24 Oct 2026 (60/30/10 = Draft 51, 60/35/5 = old fork))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Lewis gave no contributor counts or agent market: `flywheel.agent_market`, `flywheel.contributor_pool` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Provable-fault detection here is `pos.p_detect_read`: the chance a key read is attributed and slashed. Today it is 0 (reading signs nothing, Q8); it needs traitor-traceable key shares or canary routes, not yet designed.
- Washable: a lever that raises the ratio by raising measured paid use or issuance, which a self-payer owning route, site and holders can produce at no cost (X3).

**Metric.** best lowest CoC/PfC after month 12 any single lever reaches in its range, base, central. **Pass threshold:** >= 1.5.

**Result.** The top lever is fee level (swing 3.51 in log CoC/PfC); it is washable without attested payers. The top lever that cannot be washed is launch float (not in brief) (2.56). Default: lowest after month 12 1080.308, after month 36 10415.97. At least one lever in its range lifts the lowest ratio after month 12 to 1.5 (best 6437.907). Fee level, the value band and issuance per paid dollar all act through measured paid use, so a self-payer inflates them for free unless only attested unrelated payers count (X3). Read detection is the only lever that changes the attack's price rather than the stake: at 50% attribution the slash alone is half the stake.

| number | value |
|---|---|
| top lever | fee level (washable: yes) |
| top unwashable lever | launch float (not in brief) |
| best single-lever lowest after m12 | 6437.907 |

| rank | lever | range | lowest after m12 (low / high) | lowest after m36 (low / high) | swing (log, larger column) | washable without attested payers |
|---|---|---|---|---|---|---|
| 1 | fee level | `fees.fee_usd` 0.001 to 0.05 | 131.885 / 4412.671 | 7014.74 / 14287.82 | 3.51 | yes |
| 2 | issuance per paid dollar | `issuance.per_paid_usd` 0.25 to 4.0 | 281.348 / 3656.016 | 14392.73 / 7814.43 | 2.56 | yes |
| 3 | launch float (not in brief) | `flywheel.launch_float_unb` 10000000 to 300000000 | 5607.937 / 431.779 | 8174.89 / 9653.70 | 2.56 | no |
| 4 | resample policy | `pos.resample` epoch to version | 159.798 / 1080.308 | 1550.11 / 10415.97 | 1.91 | no |
| 5 | provable-fault detection (reads attributable) | `pos.p_detect_read` 0.0 to 0.5 | 1080.308 / 6437.907 | 10415.97 / 54418.61 | 1.78 | no |
| 6 | stake share | `earned.stake_share` 0.25 to 0.9 | 537.999 / 1957.244 | 5207.98 / 18748.74 | 1.29 | no |
| 7 | value / usage band | `flywheel.value_band` 10.0 to 30.0 | 595.202 / 1530.311 | 6742.90 / 13509.13 | 0.94 | yes |
| 8 | founder cap | `flywheel.founder_cap` 0.05 to 0.48 | 1182.238 / 919.618 | 10261.05 / 10581.86 | 0.25 | no |
| 9 | contributor churn (not in brief) | `flywheel.churn` 0.02 to 0.1 | 1089.843 / 1079.649 | 10766.28 / 10035.23 | 0.07 | no |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** no single input flips it; all 33 dependent inputs at their worst ends together flip it to breaks.

Unmeasured inputs it reads (85 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.fee_elasticity`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `map.ceiling_sites`, `map.routes_per_site`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: decide `pool.depth_usd`.
Source: Lewis flywheel brief, 26 Oct

## The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding (R1); ring seats as the map grows (R2)

### R1. Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids

**Question.** Seats are the 5 ring positions nearest a route and positions are H(agentId). With capture counted without replacement, holders shared by nearby routes, and ERC-8004's sequential agentId, what does reading one chosen route cost an attacker, against relearning it?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `identity.sponsored_writes` = 3 (Annex B)
- `identity.sponsor_budget_day` = 50.0 (Annex B)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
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

Unmeasured inputs it reads (85 swept): `identity.capital_apr`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds

### R2. Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map

**Question.** As the map grows from month 0 toward the indexable web, each honest ring position holds key shares for k = 5R/N routes. What does an attacker pay to hold 3 of 5 seats on half the routes (register attacker positions, each with a seat record), and is that still 1.5x half the map's rebuild value, scripted and model-driven?

**Assumptions.**
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `map.sites0` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22); the month-0 starting value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641 (was market.routes_per_site))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption: month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption: Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = logistic (assumption: logistic = the curve above; flywheel = routes from the token flywheel (headline.flywheel_path, central path), where contributors paid out of agents' paid use add routes toward the same ceiling)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Map size over time (M1): sites(t) grows from today's indexed count (`map.sites0`, month 0 only) toward the indexable web (`map.ceiling_sites`, sourced range 33.9M to 1.49B); speed and shape unmeasured and swept, or tied to the token flywheel (`map.growth`). R(t) = sites(t) x `map.routes_per_site`; honest positions N(t) = `seats.honest_seats` x (sites(t) / sites0)^`seats.holder_growth`.
- Positions for half the routes: fewest attacker positions m with hypergeometric expected capture >= 50% against N(t) honest positions (`seats_needed`); each costs one registration write plus a kept seat record (R1's carry on a call deposit).
- Half the map's value = 0.5 x R(t) x measured rebuild cost per route. A bigger map raises the prize; more honest positions (`seats.holder_growth`) raise the attacker's cost.

**Metric.** min over months 0..60 of (cost of positions for 50% of routes / half the map's rebuild value). **Pass threshold:** >= 1.5 (CoC/PfC margin).

**Result.** k = 5R/N grows with the map: 25 routes per honest position at month 0, 48 at month 12, 614 at month 60 and 14,815 at the ceiling (holder growth 0.5). Holding 3 of 5 seats on half the routes takes 200 attacker positions at month 0 ($1.53) and 116,287 at the ceiling ($888.88). Against half the map's rebuild value that is 17.6x / 0.0238x at month 0 and 0.0304x / 4.09e-05x at the ceiling (scripted / model-driven). It falls below 1.5 from month 47 scripted and month 0 model-driven: the prize grows with R, the cost only with N.

| number | value |
|---|---|
| k = 5R/N, month 0 / 12 / 24 / 48 / 60 / ceiling | 25 / 48 / 91 / 325 / 614 / 14,815 |
| attacker positions for 50%, month 0 / 60 / ceiling | 200 / 4,818 / 116,287 |
| cost / half-map, scripted, month 0 / 60 / ceiling | 17.6x / 0.732x / 0.0304x |
| cost / half-map, model-driven, month 0 / 60 / ceiling | 0.0238x / 0.000988x / 4.09e-05x |
| below 1.5 from, scripted / model-driven | month 47 / month 0 |

| when | routes R | honest positions N | k = 5R/N | attacker positions for 50% | cost of those positions | half the map, scripted | cost / prize, scripted | half the map, model-driven | cost / prize, model-driven |
|---|---|---|---|---|---|---|---|---|---|
| month 0 | 1,019 | 200 | 25 | 200 | $1.53 | $0.09 | 17.6x | $64.21 | 0.0238x |
| month 12 | 3,640 | 378 | 48 | 378 | $2.89 | $0.31 | 9.34x | $229.35 | 0.0126x |
| month 24 | 13,003 | 714 | 91 | 714 | $5.46 | $1.11 | 4.94x | $819.18 | 0.00666x |
| month 48 | 165,824 | 2,551 | 325 | 2,551 | $19.50 | $14.10 | 1.38x | $10,447 | 0.00187x |
| month 60 | 591,575 | 4,818 | 614 | 4,818 | $36.83 | $50.28 | 0.732x | $37,269 | 0.000988x |
| ceiling | 344,553,000 | 116,287 | 14,815 | 116,287 | $888.88 | $29,287 | 0.0304x | $21,706,839 | 4.09e-05x |

| holder growth | k at month 60 | k at ceiling | cost / prize < 1.5 from, scripted | cost / prize < 1.5 from, model-driven |
|---|---|---|---|---|
| 0 | 14,789 | 8,613,825 | month 24 | month 0 |
| 0.5 | 614 | 14,815 | month 47 | month 0 |
| 1 | 25 | 25 | never (to month 1,200) | month 0 |

**Verdict at defaults: breaks over months 0-60 (scripted rebuild): worst cost / prize 0.732x.**

**Status: UNDECIDED.** `map.midpoint_months` (unmeasured, default 120, measure): breaks below 155, holds above; `seats.holder_growth` (unmeasured, default 0.5, measure): breaks below 0.613, holds above; `seats.honest_seats` (unmeasured, default 200, measure): breaks below 410, holds above.

Unmeasured inputs it reads (85 swept): `identity.capital_apr`, `map.ceiling_sites`, `map.growth`, `map.midpoint_months`, `map.routes_per_site`, `map.shape`, `mapvalue.rebuild_scripted_usd`, `mapvalue.regime`, `seats.holder_growth`, `seats.honest_seats`.

Settle it first: measure `seats.holder_growth`.
Source: Lewis 26 Oct 2026: map size is a function of time; k = 5R/N
