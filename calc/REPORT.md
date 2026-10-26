# Unbrowse economy calculator: report

Generated 2026-10-26 from commit a6ec6ef with `python3 -I calc all`. Defaults are Whitepaper Draft 51 (calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.

## Verdicts

Status comes from the UNDECIDED pass (calc/undecided.py): every input in params.toml marked UNMEASURED, and every MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' verdict that is the scenario the Metric line names (Q4: contributors reprice, so FIRM breaks). E*/S* reproductions are swept over params.toml inputs only; market_mc.py internals are not swept.

19 FIRM breaks, 2 FIRM depends, 12 FIRM holds, 25 UNDECIDED of 58 questions swept.

| id | question | verdict at defaults | status | settle first |
|---|---|---|---|---|
| Q1 | Does a native token secure anything a USDC bond does not? | breaks | UNDECIDED | measure `attack.p_detect` |
| Q2 | 'A token creates value out of nothing': how much can issuance fund before revenue? | depends on paid demand arriving by month 25 | UNDECIDED | decide `issuance.monthly0_unb` |
| Q3 | Can locked, issued starter grants secure early routes? | breaks | FIRM breaks |  |
| Q4 | Bond = k x trailing 30-day UNB earnings, all in UNB | depends on contributors not repricing (they will) | FIRM breaks |  |
| Q5 | 'If they attack, it gets harder as they drive UNB up' | breaks | UNDECIDED | measure `seats.honest_seats` |
| Q6 | Cold start at 641 sites: who earns what, and does any claim pay its gas? | holds | UNDECIDED | measure `market.zipf_s` |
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
| E6 | Holding economics by split | holds | FIRM holds |  |
| E7 | Trial-credit farming with the $5 deposit | breaks | FIRM breaks |  |
| E9 | Review farm price at Draft 51's fee | breaks (paper understates by up to 2x) | FIRM breaks |  |
| P1 | How much of a fake fee does a self-payer get back, by split? | breaks | FIRM breaks |  |
| P2 | Is the UNB locked by pledges material against the float? | breaks | FIRM breaks |  |
| P3 | Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes | holds | FIRM holds |  |
| P4 | Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | UNDECIDED | decide `pool.depth_usd` |
| P5 | Can the company live on protocol revenue? (team $15k/month) | breaks | FIRM breaks |  |
| P6 | How deep must the pool be for a customer's $1,000 top-up? | holds | UNDECIDED | decide `pool.depth_usd` |
| P7 | Mapper economics: fetches a route needs to cover its upkeep | breaks | FIRM breaks |  |
| P8 | Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80% | holds | FIRM holds |  |
| P9 | Escrow nobody claims: how much sits there? | depends on the unclaimed-escrow rule (open) | UNDECIDED | measure `market.site_claim_rate` |
| P10 | Token research trigger: when would $25k/month from 25 outside payers arrive? | breaks | FIRM breaks |  |
| P11 | Partner allocation (0.5% of supply) value | holds | FIRM holds |  |
| P12 | Knob sweeps and price-path sims of 22-24 Oct | depends on porting formal/knobs (not done) | FIRM depends |  |
| N1 | Self-paid records satisfy every 'record' boundary | breaks | FIRM breaks |  |
| N2 | Splits without a holder share make failed lines free and leave keys unheld | holds | FIRM holds |  |
| N3 | Dump-then-buy: when does a borrowed dump make seat bonds free? | breaks | UNDECIDED | measure `lending.max_borrow_share_of_pool` |
| N4 | TWAP manipulation of dollar anchors | breaks | FIRM breaks |  |
| Q8 | pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | breaks at $50,000 of seat stake; depends on honest seat stake >= $93,950 | UNDECIDED | measure `pos.honest_stake_usd` |
| Q9 | Map-copy value, and the seat stake that makes copying it unprofitable | holds | UNDECIDED | measure `pos.honest_stake_usd` |
| Q10 | Rented stake: lending market and liquid staking | holds | UNDECIDED | measure `lending.borrow_apr` |
| Q11 | Insider capture: treasury, FDRY, reserve and LP staking seats | breaks without the insider ban | UNDECIDED | measure `pos.honest_stake_usd` |
| Q12 | Withholding under an inactivity leak vs Draft 51 benching | holds (bench + leak) | FIRM holds |  |
| Q13 | Slow accumulation and dump-then-stake against pos_seats | breaks | UNDECIDED | measure `pos.honest_stake_usd` |
| Q14 | Start small: security over 24 months when seat stake is only earned UNB | depends on agents: first month 1,000: never, 10,000: 8, 100,000: 2 | UNDECIDED | measure `market.routes_per_agent_month` |
| X1 | Exit loss, not purchase cost, as the seat KPI | breaks | UNDECIDED | measure `seats.honest_seats` |
| X2 | Slow accumulation premium | breaks | UNDECIDED | measure `seats.honest_seats` |
| X3 | Issuance wash by role set | breaks | FIRM breaks |  |
| X4 | Grant farming: G x P(vest) - entry cost | breaks | FIRM breaks |  |
| F1 | The race: does seat stake grow as fast as the map value? | breaks below 1.5 from month 0 (lowest after month 12 0.535); last below in month 16 | UNDECIDED | measure `flywheel.agent_speed` |
| F2 | Weak point: early, hype peak or mature? | breaks early (lowest 0.009); after that the low is 2.00 (hype peak) | UNDECIDED | measure `flywheel.hype_persist` |
| F3 | Crash: an 80% fall at the worst point, does the flywheel stall or recover? | breaks after a fall in month 3: CoC/PfC back in 14 months; a permanent re-rating ends at 5.97 | UNDECIDED | measure `flywheel.hype_persist` |
| F4 | Stalled flywheel (Helium case): contributors come, paid demand does not | breaks at every stage, highest CoC/PfC 0.019 earned-only, 0.630 Helium-style, 0.803 with sticky hype | UNDECIDED | measure `mapvalue.llm_usd_attempt` |
| F5 | Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | breaks at Lewis's 10-30x band: 68x needed from month 12, 4x from month 24; a flywheel 1.4142x the base speed suffices at 30x | UNDECIDED | measure `flywheel.hype_persist` |
| F6 | Which single lever moves CoC/PfC most? | holds | UNDECIDED | measure `flywheel.web_zipf_s` |
| R1 | Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | holds | UNDECIDED | measure `seats.honest_seats` |

## Missed-anything pass

### (a) Results that changed between old drafts and Draft 51

| question | what | old | Draft 51 (calculator) |
|---|---|---|---|
| S1 | S1 network $/month at 1,000 agents | $2.00 | $200.00 |
| S2 | S2 cost of 1,000 seat ids | $6 (Draft 50) | $10.14 self-paid (paper says $206) |
| S3 | S3 cost to unlock a treasury third | $87 + $3.3k recycled | not possible (time only) |
| S5 | S5 copy 2,000 routes | free in ~2 h (2,500 sponsored ids) | $2.02 in 2 epochs, one id |
| S6 | S6 days at half pay after -80% | ~60 (Draft 50) | 60 (unchanged rule) |
| S8 | S8 copier window | 24 h (daily reserve root) | 1 h (hourly), 0 if the node posts its own root |
| E1 | E1 picks to best | 96% | 99% |
| E3 | E3 free fake failures | ~1,220 fees/day to attacker | 0 unverified; 50/colluder/day verified |
| E4 | E4 careful cheater avoids | 18% (T=25%, no M1) | 17% shading, 90% padding |
| E7 | E7 farmer net/day at 1,000 ids | $12.17 | $9.43 |

### (b) Verdicts that flip inside a plausible range

Each row: the knob, its default, the value where the question's threshold is crossed, and on which side it holds.

| question | knob | default | flips at | holds when knob is | range searched |
|---|---|---|---|---|---|
| Q1 Does a native token secure anything a USDC bond does not? | `shock.crash` | -0.8 | -0.09091 | above | -0.9 to 0 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `demand.arrival_month` | 6 | 26 | below | 0 to 36 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `demand.growth_month` | 0.25 | 0.004315 | above | 0 to 0.5 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `issuance.monthly0_unb` | 10000000 | 15,001,321 | below | 1e+06 to 5e+07 |
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | `pool.depth_usd` | 100000 | 62,218 | above | 10000 to 1e+06 |
| Q3 Can locked, issued starter grants secure early routes? | `attack.never_paid_gain_usd` | 20 | 1 | below | 0.1 to 100 |
| Q4 Bond = k x trailing 30-day UNB earnings, all in UNB | `pledge.k_months` | 1.0 | 4.917 | above | 0.5 to 10 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.seat_bond_usd` | 10.0 | 24.94 | above | 1 to 200 |
| Q5 'If they attack, it gets harder as they drive UNB up' | `seats.honest_seats` | 200 | 499 | above | 20 to 2000 |
| Q6 Cold start at 641 sites: who earns what, and does any claim pay its gas? | `fees.fee_usd` | 0.01 | 0.002655 | above | 1e-05 to 0.05 |
| Q6 Cold start at 641 sites: who earns what, and does any claim pay its gas? | `market.agents` | 1000 | 266 | above | 100 to 1e+06 |
| S6b Unbonding sell wall, after a crash and after a pump | `pool.depth_usd` | 100000 | 452,488 | above | 10000 to 1e+07 |
| P1 How much of a fake fee does a self-payer get back, by split? | `fees.pool_fee` | 0.005 | 0.05 | above | 0 to 0.05 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | `pool.depth_usd` | 100000 | 669,409 | above | 10000 to 1e+07 |
| P6 How deep must the pool be for a customer's $1,000 top-up? | `pool.depth_usd` | 100000 | 65,007 | above | 5000 to 1e+06 |
| N1 Self-paid records satisfy every 'record' boundary | `fees.fee_usd` | 0.01 | 0.0003 | below | 0.0001 to 0.1 |
| N3 Dump-then-buy: when does a borrowed dump make seat bonds free? | `pool.panic_follow` | 0.5 | 0.1273 | below | 0 to 2 |
| N4 TWAP manipulation of dollar anchors | `pool.depth_usd` | 100000 | 2,818,419 | above | 10000 to 1e+07 |
| Q8 pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | `pos.honest_stake_usd` | 50000 | 93,950 | above | 10000 to 1e+08 |
| Q9 Map-copy value, and the seat stake that makes copying it unprofitable | `pos.honest_stake_usd` | 50000 | 10,093 | above | 10000 to 1e+08 |
| Q9 Map-copy value, and the seat stake that makes copying it unprofitable | `mapvalue.attempts_per_route` | 2.38 | 13.08 | below | 1 to 50 |
| Q10 Rented stake: lending market and liquid staking | `lending.borrow_apr` | 0.2 | 0.03172 | above | 0.02 to 1 |
| Q11 Insider capture: treasury, FDRY, reserve and LP staking seats | `pos.honest_stake_usd` | 50000 | 2,539,838 | above | 10000 to 1e+09 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pool.panic_follow` | 0.5 | 0.07568 | below | 0 to 2 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 4,045 | below | 1000 to 1e+06 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | `pos.honest_stake_usd` | 50000 | 89,239 | above | 1000 to 1e+06 |
| Q14 Start small: security over 24 months when seat stake is only earned UNB | `issuance.per_paid_usd` | 1.0 | 0.3198 | above | 0.1 to 100 |
| X1 Exit loss, not purchase cost, as the seat KPI | `seats.fixed_bond_usd` | 50.0 | 108.2 | above | 10 to 5000 |
| X3 Issuance wash by role set | `issuance.per_paid_usd` | 1.0 | 0.01018 | below | 0 to 2 |
| F2 Weak point: early, hype peak or mature? | `earned.stake_share` | 0.5 | 0.3817 | above | 0.1 to 1 |
| F5 Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | `earned.stake_share` | 0.5 | 0.9819 | above | 0.1 to 1 |
| R1 Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | `seats.honest_seats` | 200 | 88 | above | 20 to 2000 |
| R1 Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | `ring.register_usd` | 0.006 | 0.002614 | above | 0.0005 to 0.05 |

### (c) Failure modes not covered by any earlier question

Found while building (registered as N1-N4 and in the Draft 51 re-runs):

- **N1 Self-paid records satisfy every 'record' boundary.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.
- **S5 Free-riding by fail-marking under the earned refund right.** Fresh ids get nothing free now. But one id with a self-paid record copies all 2,000 bodies for $2.02 instead of $20.00 (90% avoided), padding with 6,000 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.
- **N2 Splits without a holder share make failed lines free and leave keys unheld.** Under either fork a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying 2,000 bodies by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor.
- **N3 Dump-then-buy: when does a borrowed dump make seat bonds free?.** At $10k depth the dump pays for itself once others sell about a quarter as much as the attacker dumped; at $100k it costs about the loan interest. Thin launch pools plus any UNB lending market make seat bonds cheap or free; a bond is only as strong as the pool it is bought in.
- **N4 TWAP manipulation of dollar anchors.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $354.81 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.
- **Q4 Bond = k x trailing 30-day UNB earnings, all in UNB.** Only if contributors never reprice. With fees in UNB and no repricing the ratio never moves (1.00) and nothing is withheld (0 days). But the paper's answer to a crash is repricing, and once contributors restore their dollar income the trailing UNB earnings jump 5x, the bond is short again for 49 days at half pay, and bond/gain dips to 0.22 (dollar-anchored Draft 51: 60 days, 0.26). With USD-quoted buyers it is the same (49 days) and it is countercyclical in UNB: 5.0x the UNB is locked after the crash. k must be about 4.9 months of earnings (paper: 1) to keep the ratio above 1 through the crash, and a bigger k is short for longer.
- **S6b Unbonding sell wall, after a crash and after a pump.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.
- **P4 Is the rewards reserve big enough, and is selling it 'a small sale'?.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At an FDRY-like $172k FDV it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.
- **Q3 Can locked, issued starter grants secure early routes?.** No. To deter a $20.00 fraud on a never-paid route the grant must be worth at least $40.00 when it unlocks; any grant worth more than one extra identity is farmed. An identity with a record costs $0.04 when the record is self-paid (own routes, own 3 domains, own holders lose nothing, A16) and $0.24 when paid to others; only personhood ($5.04) leaves a window. A grant that never unlocks costs the attacker nothing to burn, so it secures nothing.

Found while modelling pos_seats (Q8-Q14) and the analysis run's questions (X1-X4):

- **Reading is free to slash.** Colluding holders who recombine a key privately sign nothing, so pos_seats' cost of corruption for copying is only the exit loss (carry, slippage, OTC spread), about 3% to 12% of the stake (Q8, X1). Slashing covers conflicting bodies and protocol releases, not the attack that pays.
- **Per-epoch resampling leaks every key.** If the same key is re-dealt to a fresh committee each epoch, an attacker with 20% of stake sees 83% of routes in a month (Q8). Resample per version, or re-key when a committee changes.
- **Symmetry at 3 of 5.** 50% of routes needs exactly 50% of stake; below that, capture falls fast (20% of stake: 6% of routes), so the attacker's cheapest profit per dollar is near 44% of stake, not 50% (Q9).
- **Insider blocks dwarf public stake.** Without an eligibility ban the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 97.7% of routes at month 24 against $50k of public stake; earned-only distribution still hands 99.4% to the founder as top contributor (Q11).
- **Security budget (Gans-Gandal).** The holders' 10% pays for $2,400 of honest stake at the pilot and $240,000 at 100,000 agents at a 10% cost of capital, while CoC/PfC >= 1.5 needs 6.4x (large maps) to 25.2x the map value ($10,092 at the measured $388.12 rebuild cost) (Q9).
- **Leak alone hurts availability.** A withholder that stays on committees while leaking disrupts 16% of routes an epoch at 30% stake; bench at once and leak while benched (Q12).
- **Issuance per paid dollar is a wash subsidy.** Owning route, site and holders loses nothing, so any UNB minted per self-paid dollar is profit; earned-only release must count only attested unrelated payers (X3, Q14).

Found while modelling the token flywheel (F1-F6):

- **Earned-only stake starts at zero; the map does not.** Seat stake is earned per paid dollar, so CoC/PfC is 0.105 / 0.535 / 5.888 (slow / base / fast) at its lowest after month 12 and needs a 68x value band to hold 1.5 from month 12 (F1, F5). Launch needs another seat rule (Draft 51 record seats or bonds) until earned stake catches up.
- **Security in the middle is borrowed from momentum.** The base peak (44.61 (month 39)) comes while paid use grows and the speculative premium lifts price over the anchor; when growth slows the premium goes and the ratio falls (15.18 / 18.65 / 5.89 at month 59, slow / base / fast) (F1, F2).
- **A faster flywheel is not safer late.** It saturates the agent market and splits a fixed, halving release among more contributors; pay falls under reservation, churn rises and leavers take their stake (F1). Stake should outlive the contributor: lock or vest staked UNB to route upkeep, not to the person.
- **The launch float dilutes the anchor.** UNB in circulation that nobody stakes (the pool's 100M) lowers price per UNB without adding stake; it ranks among the top levers (F6). Not in the brief's lever list.
- **Stake is UNB, the prize is dollars.** An 80% fall cuts CoC/PfC 80% the same day; the worst month to fall is 3 (months to recover, transient / permanent: 14 / 22), and even a recovered price leaves fewer contributors for good because growth compounds (F3).
- **The top lever is washable.** Top: fee level (washable: yes). Fee level, the value band and issuance per paid dollar all act through measured paid use, which a self-payer owning route, site and holders produces for free (X3). The top lever that cannot be washed is provable-fault detection (reads attributable), which today does not exist: reading signs nothing (Q8).
- **Map decay never binds at the default upkeep.** One contributor keeps 500 routes working, so even the 65% contributor loss of a permanent re-rating in month 12 leaves every route maintained (F3). At 50 routes per contributor 64% of routes go unmaintained without any crash, and the same re-rating costs 14% of agents instead of 8%. Needs a measured upkeep number.

The analysis run's proposed ids map as: q8 -> X1, q9 -> X2, q10 -> Q11, q11 -> Q10, q12 -> X3, q13 -> Q9, q14 -> Q4, q16 -> X4. q15 (countercyclical bid) is not modelled beyond Q4's locked-UNB column.

Found by sweeping split x fee x pool depth (36 combinations) over every fast question:

| question | default | combinations that flip it | knobs involved | example |
|---|---|---|---|---|
| Q2 'A token creates value out of nothing': how much can issuance fund before revenue? | holds | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| Q6 Cold start at 641 sites: who earns what, and does any claim pay its gas? | holds | 18 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| S6b Unbonding sell wall, after a crash and after a pump | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| P1 How much of a fake fee does a self-payer get back, by split? | breaks | 12 of 36 | fees.split | fees.split=60/30/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=1000000 |
| P6 How deep must the pool be for a customer's $1,000 top-up? | holds | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N1 Self-paid records satisfy every 'record' boundary | breaks | 9 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| N2 Splits without a holder share make failed lines free and leave keys unheld | holds | 24 of 36 | fees.split | fees.split=60/30/5/5, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| Q13 Slow accumulation and dump-then-stake against pos_seats | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| Q14 Start small: security over 24 months when seat stake is only earned UNB | holds | 18 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| X1 Exit loss, not purchase cost, as the seat KPI | breaks | 12 of 36 | pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| F1 The race: does seat stake grow as fast as the map value? | breaks | 9 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.05, pool.depth_usd=10000 |
| F2 Weak point: early, hype peak or mature? | holds | 18 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| F3 Crash: an 80% fall at the worst point, does the flywheel stall or recover? | breaks | 9 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.05, pool.depth_usd=10000 |
| F4 Stalled flywheel (Helium case): contributors come, paid demand does not | breaks | 1 of 36 | fees.fee_usd, fees.split, pool.depth_usd | fees.split=60/30/10, fees.fee_usd=0.05, pool.depth_usd=10000 |
| F5 Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | breaks | 9 of 36 | fees.fee_usd | fees.split=60/30/10, fees.fee_usd=0.05, pool.depth_usd=10000 |

### (d) Paper claims the calculator contradicts or confirms

| section | the paper says | calculator | question | verdict |
|---|---|---|---|---|
| §15 Table (threats), row 'Grinding identities' | "Each now costs a record, about $0.20 of real fees at a cent a fetch and two epochs, so about $206 rather than $6." | Self-paid records cost $10.14 for the same 1,000 ids (one unsponsored write each, a month of three domains, carry on a $0.20 call deposit), so S2 is back at its Draft 50 price. | S2, N1 | contradicted |
| §10 'The numbers come from simulation (E4...)', §19, A23 | "a careful single wallet that stays just under 25% avoids about 17% of its fees ... while a payer holds the right it avoids at most 25% of the fees on its lines." | But one id with a self-paid record copies all 2,000 bodies for $2.02 instead of $20.00 (90% avoided), padding with 6,000 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others. | S5, E4 | contradicted in meaning (bound true over own lines only) |
| §7 'Why these five rules', §10 | "2,500 sponsored identities a day could copy the whole map in about two hours (S5): a missing boundary." | Closed for fresh ids; one id with a self-paid record still copies the map for about $2 in 2 epochs. | S5 | partly contradicted (the hole moved, not closed) |
| §19 'Fake failures need real people'; Annex D | "in simulation each colluder is worth about 30 fees a day, about $0.30 at a cent a fetch" | E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each. | E9, E3 | understated (29 to 58) |
| §12 Onboarding, item 1 | "the reserve converts a small amount of UNB to fund it: a small sale by the reserve" | Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'. | P4 | contradicted at $100k depth |
| §12 'What holds UNB' | "What the design avoids is forced selling" | Dollar-anchored pledges withhold half of pay for about 60 days after -80% (S6) and release about 80% of locked UNB 30 epochs after a 5x pump (S6b): forced holding in a crash, a scheduled unlock at the top. | S6, S6b, Q4 | contradicted in part |
| §17/§18 cold start | "the illustrative fee is about $0.01, replacing $0.0001 (S1)" | $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. | S1, Q6 | holds as arithmetic; demand at 100x the fee is unmeasured (A10) |
| §9 'What the larger pledge is for' | "about $700k to $715k is locked" | $715,000 with every entry paying its floor on top ($610,000 listing, $105,000 holding). | P3 | holds |
| Annex D 'Funding development' | "the pool fee yields at most about $10k a month at $1M a month" | $9,000 at $1M with 80% of payouts cashed out; $10,000 if all are. | P5 | holds |
| §7 constitution (permanent) vs Annex D split forks | "every failed line pays the holders' share" | Under 60/30/5/5 or 60/35/5 the holders' share is zero, so the permanent rule pays nothing and E6 finds no holders. | N2 | conflicts with the Annex D forks |
| §9 'An entry short of its pledge keeps earning' | "a route earning steadily from nothing meets its pledge in about two months" | Pledge = 30 days of earnings, filled at half of each day's claim: 60 days. | Q4 | holds |
| Annex B Supply; §12 Table 14 | "10% FDRY airdrop (vested 6 to 12 months)" | Memory-index records the airdrop dropped on 24 Oct (FDRY 10% to the rewards reserve). The paper still has it; S7 shows its sell pressure is set by paid demand, not vest length. | S7 | drift between paper and decision log |
| Memory 26 Oct PoS proposal (not in the paper) | "key holders sampled by staked UNB, so capture needs a large share of all seat stake and security grows with the network" | Capital yes: the attacker must match the honest stake ($50,000 at default). Loss no: reading is not slashable, so it loses $1,671. CoC/PfC >= 1.5 needs $10,092 against the map's rebuild cost ($388.12); earned-only stake first reaches it in month (1,000 agents: never (24 mo), 10,000 agents: 8, 100,000 agents: 2). | Q8, Q9, Q14 | true for capital, false for loss: reading is not slashable; earned stake covers the measured rebuild-cost prize only from 10k agents |
| §13 ring placement | "a ring position is fixed at H(agentId), so an identity cannot be ground close to a route it wants" | ERC-8004 agentId is sequential registry counter (not chosen, not offline-grindable); register-and-discard still reads a chosen route in 217 registrations, $1.30 with paid writes (3.43x the measured rebuild cost). | R1 | partly contradicted: not offline, but online grinding is bounded only by write cost |
| Memory / spec §33 working figure (not in the paper) | "the map is worth about $100k to copy" | Rebuild cost bounds it: $388.12 for the live map (measured inputs), $682.73 a month upkeep; $100k was a placeholder. | Q9 | contradicted (placeholder, 258x the measured rebuild cost) |
| §12 Table 14 vs a stake-weighted seat rule | "treasury 30%, reserve 10%, FDRY 10%" | Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 97.7% of routes; even at month 0 the reserve and LP alone take 94.2%. | Q11 | needs an insider-eligibility ban before any stake-weighted seat |
| Memory 26 Oct (Lewis): the token flywheel populates the map (not in the paper) | "issuance draws contributors, contributors grow routes, routes draw paid use, use lifts UNB value and seat stake" | breaks below 1.5 from month 0 (lowest after month 12 0.535); last below in month 16; breaks at Lewis's 10-30x band: 68x needed from month 12, 4x from month 24; a flywheel 1.4142x the base speed suffices at 30x. | F1-F6 | true for the map, false for security early: earned stake trails the map until month 17 and the middle depends on momentum |
| Memory 26 Oct agreed direction (not yet in the paper) | "bought, locked UNB for key-share seats" | 200 seats at $10.00 cost $2,513 bought in one day from a $10k pool, $2,011 spread over 12 months (a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs $820.23 once the bond is sold back. | Q5, N3 | would not reach the $10k target at launch depth |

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
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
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

Unmeasured inputs it reads (82 swept): `attack.attack_price_impact`, `attack.p_detect`.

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

**Result.** Issuance moves dollars, it does not make them. Over 36 months sellers of new UNB raise $88,781, and that can never exceed the pool's USDC plus what buyers bring ($745,435): it is paid by the LP and by later buyers. In the Helium-style case (demand stays at $200.00/month) the price ends at 0.20x launch. With the default schedule, paid demand must start growing by month 25 or the price falls 80% before it arrives.

| number | value |
|---|---|
| deadline month for demand | 25 |
| raised by issuance | $88,781 |
| Helium-style final price | 0.20x |

| case | $ paid to issuance sellers | ceiling: pool USDC + buyers' $ | UNB minted | lowest price | price at 36 mo |
|---|---|---|---|---|---|
| default | $88,781 | $742,208 | 168M | 0.30x | 5.27x |
| Helium-style: demand stays at start | $58,367 | $107,164 | 168M | 0.20x | 0.20x |
| success: $2k/mo from month 3, +25%/mo | $1,629,152 | $12,650,706 | 168M | 0.50x | 206.23x |
| Draft 51: no issuance | $0.00 | $742,208 | 0M | 1.00x | 11.31x |

**Verdict at defaults: depends on paid demand arriving by month 25.**

**Status: UNDECIDED.** `demand.arrival_month` (unmeasured, default 6, measure): holds below 26, breaks above; `demand.growth_month` (unmeasured, default 0.25, measure): breaks below 0.00431, holds above; `issuance.monthly0_unb` (unmeasured, default 10,000,000, decide): holds below 15,001,321, breaks above; `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 62,218, holds above.

Unmeasured inputs it reads (82 swept): `demand.arrival_month`, `demand.growth_month`, `demand.start_usd_month`, `issuance.cap_unb`, `issuance.decay`, `issuance.monthly0_unb`, `issuance.seller_share`, `market.earner_sell_share`, `market.site_claim_rate`, `pool.depth_usd`.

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

Unmeasured inputs it reads (82 swept): `attack.never_paid_gain_usd`, `attack.p_detect`, `identity.capital_apr`.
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

Unmeasured inputs it reads (82 swept): `attack.fraud_gain_months`.
Source: chat 26 Oct

### Q5. 'If they attack, it gets harder as they drive UNB up'

**Question.** Cost to capture 3 of 5 key-share seats on 50% of routes when each seat needs a bond bought in the pool: pool depth $10k/$100k/$1M, fast vs slow, with and without lending, dump-then-buy, selling the bond back.

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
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
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- Seat bonds are dollar-pegged at the pool's TWAP (§9 converts every dollar anchor this way).
- Other holders sell into a rise and buy a dip, closing `revert_per_day` of the gap each day.
- Draft 51 itself has no seat bond: a seat needs a payer record, priced separately below.

**Metric.** capital to capture at launch depth ($10k), fast. **Pass threshold:** > $10,000 (Lewis's target).

**Result.** Only a little, and only if they rush. 200 seats at $10.00 cost $2,513 bought in one day from a $10k pool, $2,011 spread over 12 months (a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs $820.23 once the bond is sold back. With a lending market, dumping first then buying in the dip earns the attacker $193.70 (if others sell half as much into the dump). Reaching $10k at $10k depth needs a seat bond of about $24.94 with 200 honest seats, and then the honest seat-holders pay the same (about $10,000 for their 200 seats from that pool): a bond prices both sides alike. Draft 51's actual rule (a payer record per seat) costs $4.03 for all 200 seats when the record is self-paid, $41.53 if paid to others.

| number | value |
|---|---|
| seats needed | 200 |
| fast cost, $10k depth | $2,513 |
| net if sold back, $10k depth | $820.23 |
| bond per seat for $10k target | $24.94 |
| Draft 51 record seats, self-paid | $4.03 |

| pool depth / side | accumulation | capital paid | net cost if never proven and sold back | peak price |
|---|---|---|---|---|
| $10,000 | fast, 1 day | $2,513 | $820.23 | 1.51x |
| $10,000 | 1 month | $2,023 | $465.00 | 1.12x |
| $10,000 | 3 months | $2,014 | $400.84 | 1.04x |
| $10,000 | 12 months | $2,011 | $364.22 | 1.01x |
| $10,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $10,000 | dump then buy (borrowed) | $-216.11 | $-193.70 | 0.85x |
| $100,000 | fast, 1 day | $2,051 | $96.86 | 1.04x |
| $100,000 | 1 month | $2,011 | $74.83 | 1.01x |
| $100,000 | 3 months | $2,010 | $65.79 | 1.00x |
| $100,000 | 12 months | $2,010 | $60.77 | 1.00x |
| $100,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $100,000 | dump then buy (borrowed) | $16.01 | $36.25 | 0.98x |
| $1,000,000 | fast, 1 day | $2,014 | $27.73 | 1.00x |
| $1,000,000 | 1 month | $2,010 | $25.66 | 1.00x |
| $1,000,000 | 3 months | $2,010 | $24.72 | 1.00x |
| $1,000,000 | 12 months | $2,010 | $24.20 | 1.00x |
| $1,000,000 | fast, borrowed | $34.43 | $34.43 | 1.00x |
| $1,000,000 | dump then buy (borrowed) | $50.48 | $70.55 | 1.00x |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `seats.honest_seats` (unmeasured, default 200, measure): breaks below 499, holds above; `seats.seat_bond_usd` (unmeasured, default 10, decide): breaks below 24.9, holds above.

Unmeasured inputs it reads (82 swept): `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `seats.honest_seats`.
Source: chat 26 Oct

### Q6. Cold start at 641 sites: who earns what, and does any claim pay its gas?

**Question.** 641 sites, 1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.

**Assumptions.**
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641)
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.holder_nodes` = 50 (assumption)
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf.
- The founder holds `founder_share` of the traffic; the other contributors split the rest equally.

**Metric.** share of routes whose monthly contributor income pays one claim (default agents and fee). **Pass threshold:** >= 50%.

**Result.** At the pilot (1,000 agents, $0.01 a fetch) the whole network takes $200.00 a month: the founder $120.00, each other contributor $0.00, each holder node $0.40. 100% of routes earn enough in a month to pay one $0.006 claim. At $0.0001 almost none do until 100,000 agents. Nobody but the founder earns a wage at any size tested below 100,000 agents at $0.01.

| number | value |
|---|---|
| network $/month | $200.00 |
| routes paying gas | 100% |

| agents | fee | network $/mo | founder | each other contributor | each holder node | all sites (escrow) | top route, contributor | routes whose claim pays gas | sites whose claim pays gas |
|---|---|---|---|---|---|---|---|---|---|
| 1,000 | $0.0001 | $2.00 | $1.20 | $0.00 | $0.004 | $0.60 | $0.21 | 2% | 2% |
| 1,000 | $0.001 | $20.00 | $12.00 | $0.00 | $0.04 | $6.00 | $2.15 | 21% | 18% |
| 1,000 | $0.01 | $200.00 | $120.00 | $0.00 | $0.40 | $60.00 | $21.50 | 100% | 100% |
| 10,000 | $0.0001 | $20.00 | $12.00 | $0.00 | $0.04 | $6.00 | $2.15 | 21% | 18% |
| 10,000 | $0.001 | $200.00 | $120.00 | $0.00 | $0.40 | $60.00 | $21.50 | 100% | 100% |
| 10,000 | $0.01 | $2,000 | $1,200 | $0.00 | $4.00 | $600.00 | $214.97 | 100% | 100% |
| 100,000 | $0.0001 | $200.00 | $120.00 | $0.00 | $0.40 | $60.00 | $21.50 | 100% | 100% |
| 100,000 | $0.001 | $2,000 | $1,200 | $0.00 | $4.00 | $600.00 | $214.97 | 100% | 100% |
| 100,000 | $0.01 | $20,000 | $12,000 | $0.00 | $40.00 | $6,000 | $2,150 | 100% | 100% |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `market.agents` (unmeasured, default 1,000, measure): breaks below 266, holds above; `market.routes_per_agent_month` (unmeasured, default 20, measure): breaks below 6, holds above; `market.zipf_s` (unmeasured, default 1.1, measure): holds below 1.42, breaks above.

Unmeasured inputs it reads (82 swept): `market.agents`, `market.routes_per_agent_month`, `market.routes_per_site`, `market.zipf_s`.

Settle it first: measure `market.zipf_s`.
Source: chat 26 Oct

### Q7. USDC settlement plus a contribution ledger and a token trigger, vs UNB now

**Question.** Settle in USDC, keep a contribution ledger, and launch the token only after $25k/month from 25 outside payers for 3 months; vs UNB now. Buyer dollar-cost volatility, earner pay after -80%, company revenue, trigger date.

**Assumptions.**
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Price paths: 200 seeded random walks with `vol_month` monthly volatility.
- Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case.

**Metric.** earner pay over 60 days after -80%, UNB now, as share of before. **Pass threshold:** < 80% (USDC wins: UNB now cannot match it).

**Result.** USDC wins on both user-facing numbers. Buyers' dollar cost per fetch varies by 62% (p90) with UNB-quoted fees and 0 in USDC; earners keep 41% of their pay in the 60 days after an 80% fall under UNB now vs 100% in USDC. UNB now earns the company only the pool fee ($225.00/mo at $25,000/mo paid); USDC earns $0.00/mo under split 60/30/10. From $200.00/mo growing 25%/mo the trigger is met in month 30.

| number | value |
|---|---|
| trigger month | 30 |
| earner pay after -80%, UNB now | 41% |

| design | buyer $ cost per fetch, p90 deviation | earner pay, 60 days after -80% | company protocol revenue at $25,000/mo paid |
|---|---|---|---|
| UNB now, UNB-quoted | 62.1% | 41% | $225.00/mo |
| UNB now, USD-quoted auto-swap | 0.5% | 60% | $225.00/mo |
| USDC + ledger | 0.0% | 100% | $0.00/mo |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `fees.reprice_days`.
Source: chat 26 Oct

## Red team S1-S8, reproduced and re-run

### S0. Do the red team's S1-S8 numbers reproduce?

**Question.** Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.

**Metric.** lines that differ. **Pass threshold:** 0.

**Result.** 117 lines recomputed, 0 differ from the recorded output (S2 uses the same seed 2026 and the same ring sampler; the rest are closed forms).

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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

Unmeasured inputs it reads (82 swept): `market.agents`, `market.routes_per_agent_month`.

Settle it first: measure `market.agents`.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S2. Key-share seat capture under Draft 51 (seat needs a payer record)

**Question.** With ring positions fixed at H(agentId) and a payer record per seat, what does taking 3 of 5 seats on most routes cost?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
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

Unmeasured inputs it reads (82 swept): `identity.capital_apr`.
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

Unmeasured inputs it reads (82 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; Lean vest_ignores_volume (A24)

### S4. Bounties and treasury match (now an Annex D proposal)

**Question.** If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** attacker gain / cost, 100 bounties with $5 caps. **Pass threshold:** < 1.

**Result.** Yes, unchanged: 100 matched bounties with $5 caps cost $3.30 in gas and pay $500; the funder can still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 removed bounties from the rules, so this binds only if the proposal is adopted.

**Verdict at defaults: breaks (if adopted).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S5. Free-riding by fail-marking under the earned refund right

**Question.** Fresh ids now pay on fetch. Can a copier still take the map cheaply?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (Annex B / A23)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- The copier builds the refund right with self-paid lines (free, A16) and keeps padding with self-paid lines so its failure rate stays at 25% while every foreign line is marked failed.

**Metric.** cost to copy 2,000 route bodies as a share of paying for them. **Pass threshold:** >= 75% (the paper's 25% bound).

**Result.** Fresh ids get nothing free now. But one id with a self-paid record copies all 2,000 bodies for $2.02 instead of $20.00 (90% avoided), padding with 6,000 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `gas.lines_per_claim`.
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

Unmeasured inputs it reads (82 swept): `fees.reprice_days`.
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

Unmeasured inputs it reads (82 swept): `pool.depth_usd`.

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

Unmeasured inputs it reads (82 swept): none.
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; memory 24 Oct says the airdrop was dropped, the paper still has it

### S8. Listing priority race under Draft 51

**Question.** Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** copier window when the contributor waits for the reserve root. **Pass threshold:** <= 1 hour.

**Result.** Mostly closed: posting its own root costs the contributor $0.006 from its first claim. A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration share outside gaps and no stake demotion, so a copy earns only on price.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** share of fees a payer with the right can avoid. **Pass threshold:** <= 25% (Lean bound, A23).

**Result.** Fresh wallets get nothing free. Honest payers losing the right: 2.7% at 20 lines, 2.0% at 50, 1.0% at 500. Shading just under 25% avoids 17% (paper: about 17%). Padding with free self-paid lines avoids 90% of what it owes others: the bound holds on its own lines, not on others'.

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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

Unmeasured inputs it reads (82 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md (EVICT rows = Draft 51 rule)

### E6. Holding economics by split

**Question.** With no cost floor, which routes attract holders under each split?

**Assumptions.**
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** fetches covered by holders at holder cost 0.01 fee units per route-day. **Pass threshold:** >= 90%.

**Result.** Under 60/30/10, 99% of fetches have holders at 0.01 fee units per route-day (E6). Under 60/30/5/5 or 60/35/5 the holder share is zero, so no route attracts a holder and threshold keys have nobody to hold them: those splits need a different holding design. Current split 60/30/10: 99%.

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

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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

Unmeasured inputs it reads (82 swept): `identity.capital_apr`.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E9. Review farm price at Draft 51's fee

**Question.** What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)

**Assumptions.**
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))

**Metric.** fees per colluder per day (E9 range). **Pass threshold:** paper says about 30.

**Result.** E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each.

**Verdict at defaults: breaks (paper understates by up to 2x).**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

## Past assumptions and questions

### P1. How much of a fake fee does a self-payer get back, by split?

**Question.** Lewis (16 Oct) argued fake volume loses ~17%. What does each split actually leave a self-payer who owns the route, the site and the holders?

**Assumptions.**
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)

**Metric.** loss per fake fee, owning everything, current split. **Pass threshold:** > 10% to call wash costly.

**Result.** Under 60/30/10 a party that owns route, site and holders loses nothing per fake fee (Lean `wash_own_everything`), only the pool round trip if it buys UNB (1.0%). The 17% figure needed a 4% pool fee each way, which Draft 51 does not have. 60/30/5/5 makes every fake fee lose at least 10% (burn and platform), the only split here where washing always costs.

| split | self-payer owns | loss per fake fee | with pool round trip |
|---|---|---|---|
| 60/30/10 | route only | 40% | 41.0% |
| 60/30/10 | route + holders | 30% | 31.0% |
| 60/30/10 | route + site | 10% | 11.0% |
| 60/30/10 | route + site + holders | 0% | 1.0% |
| 60/30/5/5 | route only | 40% | 41.0% |
| 60/30/5/5 | route + holders | 40% | 41.0% |
| 60/30/5/5 | route + site | 10% | 11.0% |
| 60/30/5/5 | route + site + holders | 10% | 11.0% |
| 60/35/5 | route only | 40% | 41.0% |
| 60/35/5 | route + holders | 40% | 41.0% |
| 60/35/5 | route + site | 5% | 6.0% |
| 60/35/5 | route + site + holders | 5% | 6.0% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
Source: memory-index Unbrowse 798fb3b73449 16 Oct; unbrowse-economy-review-2026-10-22.md C5; Lean wash_* (A16)

### P2. Is the UNB locked by pledges material against the float?

**Question.** Economy review C8: locked UNB vs the 50% public float, by monthly paid volume.

**Assumptions.**
- `supply.pool_share` = 0.5 (§12 Table 14 (public pool))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** monthly paid volume at which pledges lock as much as the float. **Pass threshold:** <= $1M/month to matter at launch.

**Result.** At pilot volume pledges lock about $3,140, 0.6% of a $500,000 float. They lock as much as the float only at about $710,000/month of paid fees.

| paid $/month | locked (floors + 1 month of earnings) | share of float |
|---|---|---|
| $200.00 | $3,140 | 0.6% |
| $25,000 | $20,500 | 4.1% |
| $100,000 | $73,000 | 14.6% |
| $1,000,000 | $703,000 | 140.6% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
Source: unbrowse-economy-review-2026-10-22.md C8; §9

### P3. Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes

**Question.** Recompute the paper's lock figure.

**Assumptions.**
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `pledge.k_months` = 1.0 (Annex B k = 1)

**Metric.** total locked. **Pass threshold:** $700k-$715k.

**Result.** $715,000 with every entry paying its floor on top ($610,000 listing, $105,000 holding). Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
Source: §9, A18

### P4. Is the rewards reserve big enough, and is selling it 'a small sale'?

**Question.** Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price impact of selling the USDC part (gas sponsorship) into the pool.

**Assumptions.**
- `supply.reserve_share` = 0.1 (§12 Table 14)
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
| $172,000 | $17,200 | 297% | $3,440 |
| $1,000,000 | $100,000 | 51% | $20,000 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 669,409, holds above.

Unmeasured inputs it reads (82 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: §12; memory-index Unbrowse 798fb3b73449 23 Oct; claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P5. Can the company live on protocol revenue? (team $15k/month)

**Question.** Paid volume needed for the company to cover $15k/month from the pool fee, a platform share, or Lewis's flat 3%.

**Assumptions.**
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3 (owner-stated))
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** paid volume needed with the current split and pool fee. **Pass threshold:** <= $100k/month to fund the team early.

**Result.** Under the paper (60/30/10, 0.5% pool fee) the company keeps 0.90% of paid volume and needs $1,666,667/month of paid fees to cover $15,000. Annex D's 'at most about $10k a month at $1M' checks out ($9,000). A 5% platform share cuts the need to about $300k/month.

| split | company fee | company take of paid $ | paid $/month for $15k |
|---|---|---|---|
| 60/30/10 | 0.5% pool fee | 0.90% | $1,666,667 |
| 60/30/10 | flat 3% (Lewis 24 Oct) | 5.40% | $277,778 |
| 60/30/5/5 | 0.5% pool fee | 5.90% | $254,237 |
| 60/30/5/5 | flat 3% (Lewis 24 Oct) | 10.40% | $144,231 |
| 60/35/5 | 0.5% pool fee | 5.90% | $254,237 |
| 60/35/5 | flat 3% (Lewis 24 Oct) | 10.40% | $144,231 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `market.earner_sell_share`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct; Annex D 'funding development'

### P6. How deep must the pool be for a customer's $1,000 top-up?

**Question.** Memory 24 Oct: below about $100k FDV a $1,000 top-up loses more than 2%. Check, and find the depth.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)

**Metric.** loss on a $1,000 top-up at default depth. **Pass threshold:** <= 2%.

**Result.** A $1,000 top-up loses 1.5% at $100,000 depth; 2% needs about $65,007 of USDC on each side. At Argus-style launch liquidity ($5-10k) it loses 9-17%.

| pool depth / side | top-up loss (impact + fee) |
|---|---|
| $10,000 | 9.5% |
| $50,000 | 2.4% |
| $100,000 | 1.5% |
| $500,000 | 0.7% |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): breaks below 65,007, holds above.

Unmeasured inputs it reads (82 swept): `pool.depth_usd`.

Settle it first: decide `pool.depth_usd`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P7. Mapper economics: fetches a route needs to cover its upkeep

**Question.** Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.

**Assumptions.**
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)

**Metric.** share of routes covering upkeep at the pilot. **Pass threshold:** >= 50%.

**Result.** 112 paid fetches per route per month (memory said about 112). At the pilot 2.3% of routes get there; at 100,000 agents 100.0%.

| agents | routes covering upkeep |
|---|---|
| 1,000 | 2.3% |
| 10,000 | 18.5% |
| 100,000 | 100.0% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (4 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `market.routes_per_agent_month`, `market.routes_per_site`, `market.upkeep_usd_route_month`, `market.zipf_s`.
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

Unmeasured inputs it reads (82 swept): none.
Source: memory-index Unbrowse 798fb3b73449 22 Oct

### P9. Escrow nobody claims: how much sits there?

**Question.** If few domains claim their 30%, how much UNB piles up in site escrow, and who could take it?

**Assumptions.**
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)

**Metric.** share of all fees stuck in escrow. **Pass threshold:** Annex B: unclaimed escrow rule not set.

**Result.** With 5% of sites claiming, 28% of all fees sit in escrow: $7,125/month at $25,000. It is a lock nobody decided on; if it is ever swept to the treasury or reserve it is an insider transfer.

**Verdict at defaults: depends on the unclaimed-escrow rule (open).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.site_claim_rate`.

Unmeasured inputs it reads (82 swept): `market.site_claim_rate`.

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

Unmeasured inputs it reads (82 swept): `demand.start_usd_month`.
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

Unmeasured inputs it reads (82 swept): none.
Source: memory-index Unbrowse 798fb3b73449 20-24 Oct

### P12. Knob sweeps and price-path sims of 22-24 Oct

**Question.** Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?

**Metric.** reproduced. **Pass threshold:** yes.

**Result.** Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps.

**Verdict at defaults: depends on porting formal/knobs (not done).**

**Status: FIRM depends.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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

Unmeasured inputs it reads (82 swept): none.
Source: calculator sweep, 26 Oct

### N2. Splits without a holder share make failed lines free and leave keys unheld

**Question.** 60/30/5/5 and 60/35/5 (Annex D) drop the holders' 10%. What happens to rules that lean on it?

**Assumptions.**
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `refund.max_fail_rate` = 0.25 (Annex B / A23)

**Metric.** holder share under the chosen split. **Pass threshold:** > 0.

**Result.** Under either fork a failed line pays nothing (the constitution's 'every failed line pays the holders' share' becomes zero), copying 2,000 bodies by padding costs only gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and the refund right's floor.

| split | holder share | a failed line pays | copy 2,000 bodies by padding | holders |
|---|---|---|---|---|
| 60/30/10 | 10% | $0.001 | $2.02 | yes |
| 60/30/5/5 | 0% | $0.00 | $0.02 | no holders (E6) |
| 60/35/5 | 0% | $0.00 | $0.02 | no holders (E6) |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): none.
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
| 0% | $75.40 | $74.54 |
| 25% | $-67.97 | $55.26 |
| 50% | $-193.70 | $36.25 |
| 100% | $-402.82 | $-0.94 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 6.81, holds above; `lending.max_borrow_share_of_pool` (unmeasured, default 0.3, measure): holds below 0.112, breaks above; `pool.panic_follow` (unmeasured, default 0.5, measure): holds below 0.127, breaks above; `seats.honest_seats` (unmeasured, default 200, measure): holds below 41, breaks above; `seats.seat_bond_usd` (unmeasured, default 10, decide): holds below 2.04, breaks above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.max_borrow_share_of_pool`, `pool.panic_follow`, `pool.revert_per_day`, `seats.honest_seats`, `seats.seat_bond_usd`.

Settle it first: measure `lending.max_borrow_share_of_pool`.
Source: calculator, Q5 sweep

### N4. TWAP manipulation of dollar anchors

**Question.** Every dollar anchor (pledges, credits, relayer pay) converts at the pool's own TWAP. What does it cost to double or halve the TWAP for one epoch?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)

**Metric.** round-trip cost to double TWAP for a day at default depth. **Pass threshold:** > $10,000.

**Result.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $354.81 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.

| depth | cost to double TWAP for one epoch, sold back |
|---|---|
| $10,000 | $35.48 |
| $100,000 | $354.81 |
| $1,000,000 | $3,548 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `pool.depth_usd`.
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
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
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

**Result.** At 3 of 5 the committee math is symmetric: 50% of routes needs exactly 50% of seat stake, so the attacker must match the honest stake dollar for dollar ($50,000 at the default $50,000). Capital scales with the network; the fixed bond does not ($10,000 for 200 seats, whatever the network is worth) and record seats cost $4.03. But reading keys signs nothing, so nothing is slashed: the attacker's real cost is the exit loss, $1,671 at the default stake (3.3% of capital), against $270.24 with the $50 bond. A provable fault would cost $47,171. The $10k loss target is met only from about $93,950 of honest seat stake. Per-epoch resampling is worse than per-version: with 20% of stake an attacker reads 83% of routes in a month.

| number | value |
|---|---|
| attacker capital for 50% (default stake) | $50,000 |
| net loss, read and exit | $1,671 |
| net loss, signed fault | $47,171 |
| $50 bond net loss | $270.24 |
| Draft 51 record seats | $4.03 |
| honest stake for a $10k loss | $93,950 |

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
| $10,000 | $10,000 | $289.42 | $9,389 | $10,000 | $270.24 | $4.03 |
| $50,000 | $50,000 | $1,671 | $47,171 | $10,000 | $270.24 | $4.03 |
| $100,000 | $100,000 | $11,836 | $102,836 | $10,000 | $270.24 | $4.03 |
| $1,000,000 | $1,000,000 | $118,356 | $1,028,356 | $10,000 | $270.24 | $4.03 |
| $10,000,000 | $10,000,000 | $1,183,562 | $10,283,562 | $10,000 | $270.24 | $4.03 |

**Verdict at defaults: breaks at $50,000 of seat stake; depends on honest seat stake >= $93,950.**

**Status: UNDECIDED.** `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 93,950, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct

### Q9. Map-copy value, and the seat stake that makes copying it unprofitable

**Question.** What is copying the whole map worth (bounded by its rebuild cost; revenue a competitor could take shown for comparison), and for map values $1k to $1M what total honest seat stake gives CoC/PfC >= 1.5, today and after -80%?

**Assumptions.**
- `mapvalue.learn_session_s` = 41.4 (unbrowse6/docs/eval/sites100-prod-latest.json (prod, 2026-09-23): 181 cold learn sessions over 100 sites, 1.150 browser hours, 41.4 s per site attempt; lo = local engine median 14.0 s x 2 sessions; hi = 56.4 s mean wall of 48 agent learning runs (docs/eval/agent-*.md))
- `mapvalue.browser_step_ms` = 3404 (arXiv 2604.00694 (Apr 2026) Table 3 (§2/§16 [1]): mean browser-automation task 3,404 ms on 94 domains (a task, not a step))
- `mapvalue.replay_ms` = 950 (arXiv 2604.00694 (Apr 2026) Table 3 (§2/§16 [1]): mean learned-route call 950 ms on 94 domains)
- `mapvalue.llm_usd_attempt` = 0.159 (unbrowse6/docs/eval/agent-2026-09-2*.md (2026-09-23/24): 48 Claude Code (sonnet) runs that opened a browser and were passively learned, costUsd mean $0.159, median $0.134 (whole task); lo = $0, the 100-site eval's scripted learn uses no model; hi = $0.53, arXiv 2604.00694 Table 5 upper estimate at Opus prices)
- `mapvalue.browser_usd_hour` = 0.09 (developers.cloudflare.com/browser-rendering/pricing (updated 2026-04-21, fetched 2026-10-26): $0.09 per browser hour after 10 free; lo = unbrowse6 costs.ts default $0.06 (marked estimated); hi = sweep bound)
- `mapvalue.attempts_per_route` = 2.38 (unbrowse6/docs/eval/sites100-prod-latest.json (2026-09-23): 100 sites tried, 42 kept (warm_ok); lo = arXiv 2604.00694 Table 4, 18 of 20 unseen domains published; hi = sweep bound for flows harder than a search box (not measured))
- `mapvalue.hosted_calls_agent_month` = 1000 (assumption: hosted calls per agent a month)
- `fees.hosted_price_usd` = 0.001 (unbrowse.ai/pricing fetched 2026-10-26: 'After the beta: $10 per 10,000 verified calls')
- `mapvalue.competitor_share` = 0.25 (assumption: share of hosted revenue a competitor with a copied map takes)
- `mapvalue.horizon_months` = 12 (assumption: months of revenue a copy is worth before the map drifts)
- `mapvalue.margin` = 0.9 (memory 24 Oct unit economics: about $0.0009 contribution per $0.001 call (cost side estimated))
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- Map value = rebuild cost: routes x attempts per kept route x (model cost + browser time) of an attempt, all measured (sites100 prod eval, agent eval, Cloudflare price). Nobody pays more to read a route than to learn it again; the measurement is on search-box flows, so routes that are harder to learn are worth more (unmeasured).
- PfC = map value x share of routes whose keys the attacker reads; the attacker picks its stake to minimise CoC/PfC (worst case over a 241-point grid), so the answer is not tied to the 50% target.
- CoC = exit loss (Q8); reading is not attributable, so no slash (p_detect 0).
- After -80% the honest stake's UNB is worth 20% and the pool's USDC side sqrt(0.2); minimum stake is shown in today's dollars (UNB x today's price) so the two columns compare.
- EigenLayer: cost of corruption must exceed profit from corruption, in dollars, per service.
- Durvasula and Roughgarden (arXiv 2407.21785): a margin (CoC >= (1 + g) PfC) bounds cascades; 1.5 used here.
- Budish (NBER w24717): security spend must scale with the one-off prize of attacking (flow vs stock).
- Ford and Bohme (arXiv 1910.08820): an attacker paid outside the system is not deterred by losses inside it.
- Gans and Gandal (NBER w26534): PoS costs the same as PoW, paid as the opportunity cost of locked capital, which fees or issuance must cover.

**Metric.** honest seat stake over the minimum for CoC/PfC >= 1.5 against the map's rebuild cost, today. **Pass threshold:** >= 1 (stake at or above the minimum).

**Result.** (a) Rebuild, the prize's ceiling: relearning 1,019 routes (641 live sites x 1.59 measured routes each) at 2.38 attempts per kept route, 41.4 s of browser and $0.16 of model per attempt (measured) is $0.38 a route, $388.12 once (27.9 browser hours), plus $682.73/month upkeep; the 950 ms replay saves 2.45 s a call, which is what users pay for, not what copying costs. (b) Revenue a competitor could take: $2,700 / $27,000 / $270,000 at 1k / 10k / 100k agents (25% of hosted contribution for 12 months). For CoC/PfC >= 1.5 the honest seat stake must be about 26.0x the map value today and about 5x that after -80% ($10,092 for the default $388.12); the default $50,000 gives 8.24. Seat income pays for only $2,400 of stake at the pilot and $240,000 at 100,000 agents.

| number | value |
|---|---|
| map value (a) replacement, one-off | $388.12 |
| map value (a) upkeep a month | $682.73 |
| map value (b) 1k / 10k / 100k agents | $2,700 / $27,000 / $270,000 |
| min stake at default map value, today | $10,092 |
| min stake, after -80% | $49,215 |
| CoC/PfC at default stake | 8.245 (attacker best at 44% of stake) |

| map value | min honest seat stake, today | min, after -80% (today's $) | min, per-epoch resampling | stake / map value |
|---|---|---|---|---|
| $1,000 | $25,167 | $116,385 | $162,015 | 25.2x |
| $3,000 | $66,342 | $264,706 | $373,109 | 22.1x |
| $10,000 | $151,396 | $523,432 | $688,516 | 15.1x |
| $30,000 | $270,416 | $952,552 | $1,280,134 | 9.0x |
| $100,000 | $635,034 | $3,175,172 | $4,267,112 | 6.4x |
| $300,000 | $1,905,103 | $9,525,516 | $12,801,337 | 6.4x |
| $1,000,000 | $6,350,344 | $31,751,720 | $42,671,125 | 6.4x |

| agents (fee $0.01) | stake the holders' 10% can pay for at 10% cost of capital (Gans-Gandal) |
|---|---|
| 1,000 | $2,400 |
| 10,000 | $24,000 |
| 100,000 | $240,000 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 10,093, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `identity.capital_apr`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.routes_per_site`, `pool.depth_usd`, `pos.honest_stake_usd`, `pos.otc_spread`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q13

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
- `mapvalue.attempts_per_route` = 2.38 (unbrowse6/docs/eval/sites100-prod-latest.json (2026-09-23): 100 sites tried, 42 kept (warm_ok); lo = arXiv 2604.00694 Table 4, 18 of 20 unseen domains published; hi = sweep bound for flows harder than a search box (not measured))
- `mapvalue.llm_usd_attempt` = 0.159 (unbrowse6/docs/eval/agent-2026-09-2*.md (2026-09-23/24): 48 Claude Code (sonnet) runs that opened a browser and were passively learned, costUsd mean $0.159, median $0.134 (whole task); lo = $0, the 100-site eval's scripted learn uses no model; hi = $0.53, arXiv 2604.00694 Table 5 upper estimate at Opus prices)
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- A borrower keeps the loan through activation + hold + unbonding; it bears no price risk (the lender does) and nothing is slashed for reading.
- A liquid-staking token is liquid, so unbonding never binds its holders; the wrapper's operator holds the seats.
- Bonneau, 'Why buy when you can rent?' (FC 2016): rented stake has no long-term exposure.
- Chitra and Evans (arXiv 2006.11156): stake that can be lent or wrapped is not locked in effect.

**Metric.** rent cost / profit for 3 of 5 on 50% of routes at default stake, lending on. **Pass threshold:** >= 1.5.

**Result.** No. Renting costs the borrow rate on the stake for 67.0 epochs (activation + hold + unbonding): $1,836 to hold 50% at $50,000 of honest stake, 9.459x a $194.06 profit. Rent alone clears 1.5x even with no unbonding, because the measured map prize is small. What limits renting is the size of the lending market ($50,000 lendable at 5% of supply), not the lock. A wrapper at 29% of seat stake holds 3 of 5 on 15% of routes by itself; whoever controls it needs only 42% of the rest of the stake for 50%, and its token holders never wait out unbonding.

| number | value |
|---|---|
| rent cost, default | $1,836 |
| rent / profit | 9.459 |
| unbonding needed for 1.5x | 0 |
| routes a 29% wrapper holds | 15% |

| honest seat stake | stake to rent (50%) | lendable covers it | rent cost | rent / profit | unbonding epochs needed for 1.5 |
|---|---|---|---|---|---|
| $10,000 | $10,000 | yes | $367.12 | 1.892 | 16 |
| $50,000 | $50,000 | yes | $1,836 | 9.459 | 0 |
| $1,000,000 | $1,000,000 | no (lendable $50,000) | $36,712 | 189.180 | 0 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `lending.borrow_apr` (unmeasured, default 0.2, measure): breaks below 0.0317, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `lending.borrow_apr`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.routes_per_site`, `pos.honest_stake_usd`.

Settle it first: measure `lending.borrow_apr`.
Source: Lewis PoS brief, 26 Oct; ANALYSIS q11

### Q11. Insider capture: treasury, FDRY, reserve and LP staking seats

**Question.** Share of routes the 30% treasury (after cliff), FDRY 10%, the reserve and the LP could capture if allowed to stake seats, under Draft 51 supply vs an earned-only fixed-cap halving release; with and without an insider ban.

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.treasury_share` = 0.3 (§12 Table 14)
- `supply.fdry_share` = 0.1 (§12 Table 14 (memory 24 Oct says moved to reserve; paper still airdrop))
- `supply.reserve_share` = 0.1 (§12 Table 14)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- Only vested UNB can stake ('bought or earned'); FDRY vests linearly from month 6 to 12 and is counted as one block (worst case: it moved to the reserve, memory 24 Oct, or its holders coordinate). The LP's UNB is the pool's UNB side, which it can withdraw.
- Honest public stake is `pos.honest_stake_usd` at the launch price.
- Earned-only: each month releases issuance.per_paid_usd of UNB (at the launch price) per verified paid dollar, up to a halving budget; the rest burns. The founder, as top contributor, earns founder_share of the contributor 60% and stakes all of it.
- A ban binds wallets the chain can name (vesting contract, reserve, LP); UNB already paid out cannot be traced.

**Metric.** routes all company-controlled blocks capture at month 24, Draft 51 supply, no ban. **Pass threshold:** 0% (< 1%).

**Result.** Under Draft 51 supply any one insider block outweighs $50,000 of public stake (50M UNB): at month 24 the company's blocks (vested treasury, reserve, LP) hold 3 of 5 on 97.7% of routes; even at month 0 the reserve and LP alone take 94.2%. Earned-only does not fix it by itself: the founder earns 60% of every release as the top contributor and holds 3 of 5 on 99.4% of routes at month 24. A ban on named insider wallets takes both to 0, and leaves the seats to whatever little stake outsiders earn (Q14).

| number | value |
|---|---|
| company blocks, month 24 | 97.7% |
| all insiders, month 24 | 98.8% |
| founder under earned-only, month 24 | 99.4% |

| supply | month | insider ban | treasury alone | FDRY alone | reserve alone | LP alone | company (treasury+reserve+LP) | all insiders |
|---|---|---|---|---|---|---|---|---|
| Draft 51 | 0 | no | 0.0% | 0.0% | 79.0% | 79.0% | 94.2% | 94.2% |
| Draft 51 | 0 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 12 | no | 0.0% | 79.0% | 79.0% | 79.0% | 94.2% | 97.7% |
| Draft 51 | 12 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 24 | no | 79.0% | 79.0% | 79.0% | 79.0% | 97.7% | 98.8% |
| Draft 51 | 24 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Draft 51 | 48 | no | 97.7% | 79.0% | 79.0% | 79.0% | 99.3% | 99.6% |
| Draft 51 | 48 | yes | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| earned-only, 1,000 agents | 24 | no | - | - | - | - | 99.4% (founder) | 99.4% |
| earned-only, 1,000 agents | 24 | yes | - | - | - | - | 0.0% (founder) | 0.0% |
| earned-only, 100,000 agents | 24 | no | - | - | - | - | 99.4% (founder) | 99.4% |
| earned-only, 100,000 agents | 24 | yes | - | - | - | - | 0.0% (founder) | 0.0% |

**Verdict at defaults: breaks without the insider ban.**

**Status: UNDECIDED.** `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 2,539,838, holds above.

Unmeasured inputs it reads (82 swept): `pool.depth_usd`, `pos.honest_stake_usd`.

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

Unmeasured inputs it reads (82 swept): `pos.eject_below`, `pos.leak_half_epochs`.
Source: Lewis PoS brief, 26 Oct; reuses E5

### Q13. Slow accumulation and dump-then-stake against pos_seats

**Question.** Buying the UNB for 50% of seat stake slowly (N3's pool model) or after a borrowed dump: does pos_seats price it better than the dollar-pegged bond did?

**Assumptions.**
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.borrow_share_supply` = 0.05 (assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply'))
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public)
- Stake is a share of seat stake in UNB, so the attacker needs a fixed number of UNB (unlike a dollar-pegged bond, which needs fewer UNB as the price rises).
- Other traders close `pool.revert_per_day` of the gap to the launch price each day; held for `attack.hold_months`, then sold back into the pool.
- Dump-then-stake borrows lending.borrow_share_supply of supply (or the stake needed, if less), dumps it, others sell pool.panic_follow x as much, the attacker buys in the dip and buys the loan back at the end.

**Metric.** net cost of dump-then-stake for 50% at default stake and depth. **Pass threshold:** > 0.

**Result.** Buying $50,000 of stake from a $100,000 pool costs $100,503 in a day (2.01x spot) and $66,250 over 30 days (1.33x): patience removes most of the premium, as in N3. The net after selling back is $32,455. Dump-then-stake earns $8,543 at default depth (bond seats, N3: $36.25). pos_seats removes the dollar-peg discount but not the dip: with a lending market and panicky holders the stake is cheapest right after a crash the attacker starts.

| number | value |
|---|---|
| 1-day premium | 2.010 |
| 30-day premium | 1.325 |
| dump-then-stake net | $-8,543 |

| pool depth | days to buy | $ paid (net of dump proceeds) | paid / spot value | net cost after selling back |
|---|---|---|---|---|
| $10,000 | 1 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 30 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 90 | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $10,000 | 360 | $72,730 | 1.455 | $64,312 |
| $10,000 | 1, dump first | unbounded (drains the pool) | - | unbounded (drains the pool) |
| $100,000 | 1 | $100,503 | 2.010 | $64,150 |
| $100,000 | 30 | $66,250 | 1.325 | $32,455 |
| $100,000 | 90 | $55,790 | 1.116 | $22,427 |
| $100,000 | 360 | $51,594 | 1.032 | $18,342 |
| $100,000 | 1, dump first | $-10,131 | -0.203 | $-8,543 |
| $1,000,000 | 1 | $52,896 | 1.058 | $5,313 |
| $1,000,000 | 30 | $51,395 | 1.028 | $3,944 |
| $1,000,000 | 90 | $50,733 | 1.015 | $3,320 |
| $1,000,000 | 360 | $50,381 | 1.008 | $2,984 |
| $1,000,000 | 1, dump first | $-1,754 | -0.035 | $-391.49 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 11.4, holds above; `lending.borrow_share_supply` (unmeasured, default 0.05, measure): holds below 0.0275, breaks above; `pool.depth_usd` (unmeasured, default 100,000, decide): holds below 32,885, breaks above; `pool.panic_follow` (unmeasured, default 0.5, measure): holds below 0.0757, breaks above; `pos.honest_stake_usd` (unmeasured, default 50,000, measure): breaks below 89,239, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `lending.borrow_apr`, `lending.borrow_share_supply`, `pool.depth_usd`, `pool.panic_follow`, `pool.revert_per_day`, `pos.honest_stake_usd`.

Settle it first: measure `pos.honest_stake_usd`.
Source: Lewis PoS brief; N3, Q5

### Q14. Start small: security over 24 months when seat stake is only earned UNB

**Question.** Seat stake comes only from UNB earned under a fixed-cap halving schedule paid per verified paid dollar, at the Q6 demand (1k / 10k / 100k agents, fee $0.01). When does CoC/PfC first exceed 1.5?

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
- Q6 demand is flat from month 0 (the pilot already has its agents). PfC = the map's rebuild cost (Q9), the same at every size: a copier would not pay more than relearning the routes.
- Earned UNB is valued at the launch price (no market sells it); the founder's stake counts as honest here (Q11 shows it is the capture risk).
- Gans and Gandal (NBER w26534): PoS costs the same as PoW, paid as the opportunity cost of locked capital, which fees or issuance must cover.

**Metric.** CoC/PfC at month 24, 10,000 agents, launch price. **Pass threshold:** >= 1.5.

**Result.** First reaches 1.5 in month 8 at 10,000 agents, 2 at 100,000 agents; never within 24 months at 1,000 agents. Paid at $1.00 of UNB per verified paid dollar, the release is 0.20M UNB a month at 1,000 agents (budget 10.4M; the rest burns), so earned seat stake after 24 months is $3,156 / $31,560 / $164,375 at 1k / 10k / 100k agents against a map whose rebuild cost is $388.12 at every size. CoC/PfC at month 24 is 0.463 / 4.924 / 44.546; UNB price multiple needed for 1.5: 3.2x / met / met. Earned stake grows with paid volume while the prize is capped by rebuild cost, so size helps. A full budget (every UNB the schedule allows, staked as above) is $164,375 of stake by month 24 at the launch price, enough for a map worth at most $11,526; and paying more UNB per paid dollar is washable without attested payers (X3).

| number | value |
|---|---|
| first month CoC/PfC >= 1.5 | 1,000 agents: never (24 mo), 10,000 agents: 8, 100,000 agents: 2 |
| full halving budget staked by month 24, launch price | $164,375 |
| largest map that budget secures at 1.5 | $11,526 |
| price multiple needed at month 24, 1k/10k/100k | 3.2x / met / met |

| agents | month | verified paid $/month | UNB released (cum.) | seat stake at launch price | map value (PfC) | CoC/PfC | CoC/PfC after -80% |
|---|---|---|---|---|---|---|---|
| 1,000 | 6 | $200.00 | 1.20M | $789.00 | $388.12 | 0.115 | 0.023 |
| 1,000 | 12 | $200.00 | 2.40M | $1,578 | $388.12 | 0.231 | 0.046 |
| 1,000 | 24 | $200.00 | 4.80M | $3,156 | $388.12 | 0.463 | 0.092 |
| 10,000 | 6 | $2,000 | 12.00M | $7,890 | $388.12 | 1.168 | 0.232 |
| 10,000 | 12 | $2,000 | 24.00M | $15,780 | $388.12 | 2.372 | 0.466 |
| 10,000 | 24 | $2,000 | 48.00M | $31,560 | $388.12 | 4.924 | 0.946 |
| 100,000 | 6 | $20,000 | 62.50M | $41,094 | $388.12 | 6.589 | 1.242 |
| 100,000 | 12 | $20,000 | 125.00M | $82,187 | $388.12 | 15.312 | 2.602 |
| 100,000 | 24 | $20,000 | 250.00M | $164,375 | $388.12 | 44.546 | 5.910 |

**Verdict at defaults: depends on agents: first month 1,000: never, 10,000: 8, 100,000: 2.**

**Status: UNDECIDED.** `issuance.per_paid_usd` (unmeasured, default 1, decide): breaks below 0.32, holds above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.524, breaks above; `market.routes_per_agent_month` (unmeasured, default 20, measure): breaks below 7, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.routes_per_agent_month`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `market.routes_per_agent_month`.
Source: Lewis PoS brief, 26 Oct

## Questions from the token-thesis analysis run, X1-X4

### X1. Exit loss, not purchase cost, as the seat KPI

**Question.** Attacker's net USD loss to hold 3 of 5 seats on 50% of routes for attack.hold_months, then exit (fixed $50 bond and pos_seats), against the $10k target.

**Assumptions.**
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- `attack.p_detect_seat` = 0.0 (§9: only provable fraud burns a pledge; reading or withholding through a seat is not provable fraud)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- Capital comes back when the seat is released; only slippage, fees, carry and any slash are lost (Gans and Halaburda: an attack is cheap when the capital is recoverable).

**Metric.** exit loss, fixed $50 bond at default depth. **Pass threshold:** >= $10,000.

**Result.** Purchase cost overstates security. The $50 bond needs $11,167 up front but loses the attacker only $2,204 once it sells back (with other traders reverting 10% a day); pos_seats at the default stake loses $1,671 of $50,000. Report the loss, and judge it against the gain (Q9), not against $10k.

| design | others revert a day | capital paid | exit loss |
|---|---|---|---|
| $50 bond | 0% | $11,167 | $270.24 |
| $50 bond | 10% | $11,167 | $2,204 |
| $50 bond | 100% | $11,167 | $2,282 |
| pos_seats at $50,000 | - | $50,000 | $1,671 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** `pool.depth_usd` (unmeasured, default 100,000, decide): holds below 23,859, breaks above; `seats.honest_seats` (unmeasured, default 200, measure): breaks below 433, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `identity.capital_apr`, `pool.depth_usd`, `pool.revert_per_day`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q8

### X2. Slow accumulation premium

**Question.** Cost over spot value when buying seat collateral over 1, 7, 30, 90 days.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))

**Metric.** paid / spot value at N = 30 days, default reversion. **Pass threshold:** >= 1.25, else drop the 'gets harder as they drive UNB up' claim.

**Result.** Spread over 30 days the attacker pays 1.008x spot for $10,000 of $50 bonds at $100,000 depth: the 'harder as they drive it up' effect is a one-day effect and disappears with patience.

| days | no other traders | others revert 10%/day | full reversion |
|---|---|---|---|
| 1 | 1.117 | 1.117 | 1.117 |
| 7 | 1.019 | 1.019 | 1.020 |
| 30 | 1.008 | 1.008 | 1.008 |
| 90 | 1.006 | 1.006 | 1.006 |

**Verdict at defaults: breaks.**

**Status: UNDECIDED.** no single input flips it; all 4 dependent inputs at their worst ends together flip it to holds.

Unmeasured inputs it reads (82 swept): `pool.depth_usd`, `pool.revert_per_day`, `pool.twap_days`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q9

### X3. Issuance wash by role set

**Question.** Profit per $1 self-paid when issuance (or an earned-only release) pays per paid dollar, for role sets {route}, {route, site}, {route, site, holders}.

**Assumptions.**
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- Self-payment loses only the shares paid to roles the payer does not own (A16; Lean wash_* theorems).
- Draft 51 mints nothing (§7), so the wash pays only under paid_use issuance or Q14's earned-only release.

**Metric.** best profit per $1 self-paid at issuance.per_paid_usd, without attestation. **Pass threshold:** < 0.

**Result.** Owning route, site and holders, a self-payer loses nothing, so any issuance per paid dollar is profit: +0.990 per $1 at $1.00 of UNB per paid dollar. Draft 51 (no issuance) is safe. An earned-only release (Q14) is safe only if it counts dollars from attested unrelated payers.

| UNB issued per paid $ | {route} | {route, site} | {route, site, holders} |
|---|---|---|---|
| $0.00 | -0.400 | -0.100 | -0.000 |
| $0.05 | -0.360 | -0.060 | +0.040 |
| $0.10 | -0.310 | -0.010 | +0.090 |
| $0.50 | +0.090 | +0.390 | +0.490 |
| $1.00 | +0.590 | +0.890 | +0.990 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (2 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (82 swept): `gas.lines_per_claim`, `issuance.per_paid_usd`.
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

Unmeasured inputs it reads (82 swept): `grant.p_vest_farmer`, `grant.usd`, `identity.capital_apr`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Starts from the pilot (641 sites, 2,000 routes, 20 contributors, 1,000 agents) only as initial state; coverage is whatever the flywheel builds. Coverage = share of agent demand (Zipf s = 0.9 over the reachable web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).
- Release = issuance.per_paid_usd / launch price UNB per verified paid dollar (Q14's rule), capped by the halving budget; the founder takes at most `founder_cap` of a release and, as an insider, does not stake (Q11 ban). Others stake earned.stake_share; a contributor who leaves takes its stake.
- Map value = routes x Q9's measured rebuild cost per route: a copier pays no more than relearning the routes (26 Oct correction; was the larger of that and a competitor's revenue). CoC/PfC = Q9's worst case over attacker stake, read keys and exit, no slash; pool depth moves as sqrt(price).
- All paid use is from attested unrelated payers. Washed paid use would raise issuance and the anchor for free (X3).

**Metric.** lowest CoC/PfC after month 12, base flywheel, central path. **Pass threshold:** >= 1.5.

**Result.** No, not throughout. The race is lost early, won in the middle and drifts back at maturity. Seat stake starts at zero (earned-only) while the map is already worth $388.19, so CoC/PfC is 0.535 at month 12 and first reaches 1.5 only in month 17. It peaks at 44.61 in month 39, while paid use grows fast and momentum lifts price 2.5x over the anchor, then falls to 18.65 by month 59 as growth slows, the premium fades, the halving (month 48) halves new stake and churn takes stake out (19.9% of circulating UNB is staked at month 59). At maturity both sides scale with paid use, so the ratio tends to (staked share) x band x annual paid use / map value; speed changes when, not whether. A fast flywheel is worse late (5.89 at month 59, pay per contributor $35.70 a month against $100.00 reservation): it saturates the agent market, splits a fixed release among more contributors, and churn drains their stake. Over 40 price-shock seeds the base ratio at month 59 is 13.12 / 17.93 / 29.00 (p10 / p50 / p90); 0% of seeds end below 1.5.

| number | value |
|---|---|
| lowest CoC/PfC after month 12, slow / base / fast | 0.105 / 0.535 / 5.888 |
| peak CoC/PfC, base | 44.61 (month 39) |
| CoC/PfC at month 59, slow / base / fast | 15.18 / 18.65 / 5.89 |
| staked share of circulating UNB, month 59 | 19.9% |

| flywheel | m12 | m24 | m36 | m48 | m59 | lowest (month) | lowest after m12 | first below 1.5 | last below 1.5 | months >= 1.5 | lowest after m12, 40 seeds p10/p50/p90 | m59, 40 seeds p10/p50/p90 | seeds below 1.5 at m59 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| slow | 0.10 | 0.46 | 1.70 | 6.57 | 15.18 | 0.009 (m0) | 0.105 | 0 | 34 | 25 of 60 | 0.063 / 0.097 / 0.139 | 8.63 / 14.21 / 28.97 | 0% |
| base | 0.54 | 7.41 | 43.59 | 36.67 | 18.65 | 0.009 (m0) | 0.535 | 0 | 16 | 43 of 60 | 0.320 / 0.494 / 0.752 | 13.12 / 17.93 / 29.00 | 0% |
| fast | 9.42 | 102.14 | 21.87 | 9.45 | 5.89 | 0.009 (m0) | 5.888 | 0 | 7 | 52 of 60 | 3.900 / 4.968 / 7.289 | 4.13 / 5.70 / 9.42 | 0% |

| month | contributors | routes | demand covered | agents | paid $/month | price / launch | premium over anchor | staked / circulating | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 19 | 1,019 | 33% | 1,000 | $196.39 | 1.0x | 2.13 | 0.1% | $60.39 | $388.19 | 0.009 |
| 6 | 16 | 3,006 | 40% | 2,305 | $550.54 | 3.4x | 2.67 | 0.7% | $2,303 | $1,145 | 0.114 |
| 12 | 28 | 5,366 | 44% | 5,295 | $1,395 | 8.5x | 2.76 | 2.1% | $19,096 | $2,044 | 0.535 |
| 18 | 60 | 9,981 | 49% | 12,070 | $3,520 | 19.1x | 2.78 | 5.4% | $126,265 | $3,802 | 1.998 |
| 24 | 135 | 20,220 | 54% | 27,101 | $8,829 | 36.6x | 2.78 | 11.7% | $687,205 | $7,701 | 7.413 |
| 30 | 303 | 43,193 | 61% | 59,095 | $21,588 | 63.3x | 2.72 | 17.7% | $2,502,710 | $16,452 | 30.104 |
| 36 | 647 | 92,330 | 68% | 122,109 | $49,817 | 108.5x | 2.59 | 20.9% | $6,490,405 | $35,167 | 43.594 |
| 42 | 1,331 | 190,733 | 75% | 230,527 | $104,166 | 170.3x | 2.37 | 22.7% | $13,435,294 | $72,647 | 43.684 |
| 48 | 2,606 | 370,678 | 82% | 382,414 | $189,273 | 232.7x | 2.08 | 23.2% | $21,915,902 | $141,185 | 36.666 |
| 54 | 4,206 | 639,482 | 89% | 547,054 | $291,310 | 281.7x | 1.76 | 21.5% | $26,408,745 | $243,568 | 25.611 |
| 59 | 5,861 | 896,299 | 93% | 664,938 | $370,244 | 293.5x | 1.53 | 19.9% | $26,952,117 | $341,385 | 18.648 |

| assumption (needs Lewis's number) | lowest after m12 | highest | m59 | last below 1.5 | contributors m59 | agents m59 |
|---|---|---|---|---|---|---|
| `flywheel.reachable_sites` = 10,000 | 1.777 | 1179.52 | 1089.99 | 11 | 7,345 | 758,085 |
| `flywheel.reachable_sites` = 100,000 | 0.911 | 127.79 | 118.90 | 14 | 7,229 | 751,349 |
| `flywheel.reachable_sites` = 1,000,000 | 0.535 | 44.61 | 18.65 | 16 | 5,861 | 664,938 |
| `flywheel.agent_market` = 100,000 | 0.441 | 7.11 | 1.65 | 18 | 1,243 | 70,764 |
| `flywheel.agent_market` = 1,000,000 | 0.535 | 44.61 | 18.65 | 16 | 5,861 | 664,938 |
| `flywheel.agent_market` = 10,000,000 | 0.546 | 115.97 | 115.97 | 16 | 9,597 | 2,646,075 |
| `flywheel.contributor_pool` = 1,000 | 0.537 | 59.95 | 43.07 | 16 | 894 | 613,567 |
| `flywheel.contributor_pool` = 10,000 | 0.536 | 45.74 | 21.58 | 16 | 4,025 | 657,202 |
| `flywheel.contributor_pool` = 100,000 | 0.535 | 44.61 | 18.65 | 16 | 5,861 | 664,938 |
| `market.contributors` = 5 | 0.786 | 51.94 | 20.18 | 15 | 5,403 | 655,321 |
| `market.contributors` = 20 | 0.535 | 44.61 | 18.65 | 16 | 5,861 | 664,938 |
| `market.contributors` = 200 | 0.169 | 23.75 | 13.67 | 21 | 7,944 | 701,887 |

**Verdict at defaults: breaks below 1.5 from month 0 (lowest after month 12 0.535); last below in month 16.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 7.29, holds above; `flywheel.agent_speed` (unmeasured, default 0.15, measure): breaks below 0.198, holds above; `flywheel.calls_full` (unmeasured, default 60, measure): breaks below 112, holds above; `flywheel.launch_float_unb` (unmeasured, default 100,000,000, decide): holds below 21,729,602, breaks above; `flywheel.reachable_sites` (unmeasured, default 1,000,000, measure): holds below 16,253, breaks above; `flywheel.speed` (unmeasured, default 1, measure): breaks below 1.35, holds above; `issuance.per_paid_usd` (unmeasured, default 1, decide): breaks below 3.7, holds above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.0561, breaks above; `market.agents` (unmeasured, default 1,000, measure): breaks below 1,886, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.agent_speed`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.

**Metric.** lowest CoC/PfC outside the early phase, base, central. **Pass threshold:** >= 1.5.

**Result.** Early, by far. Seat stake is earned from zero while the map already has value: the base ratio is 0.009 in month 0. The speculative premium peaks in month 21 (2.8x the anchor), but stake is still small then, so the hype peak is not safe either (1.998 (m18)). The growth phase is the strongest: stake has accumulated and momentum still lifts price. Outside the early phase the low is 2.00 (hype peak, month 18). In a fast flywheel the mature phase is the second weak point (5.888 (m59)): growth stops, the premium goes, the halving cuts new stake and churn removes it.

| flywheel | lowest early | lowest at hype peak (+-3 months) | lowest growing | lowest mature | premium peaks in month | weakest phase | strongest phase |
|---|---|---|---|---|---|---|---|
| slow | - | 0.009 (m0) | 0.039 (m5) | - | 1 | hype peak | growth |
| base | 0.009 (m0) | 1.998 (m18) | 9.580 (m25) | 18.648 (m59) | 21 | early | growth |
| fast | 0.009 (m0) | 15.269 (m13) | 27.753 (m34) | 5.888 (m59) | 16 | early | growth |

**Verdict at defaults: breaks early (lowest 0.009); after that the low is 2.00 (hype peak).**

**Status: UNDECIDED.** `earned.stake_share` (unmeasured, default 0.5, measure): breaks below 0.382, holds above; `flywheel.agent_market` (unmeasured, default 1,000,000, measure): breaks below 840,975, holds above; `flywheel.agent_speed` (unmeasured, default 0.15, measure): breaks below 0.14, holds above; `flywheel.calls_full` (unmeasured, default 60, measure): breaks below 57.3, holds above; `flywheel.churn` (unmeasured, default 0.05, measure): breaks below 0.0337, holds above; `flywheel.contributor_speed` (unmeasured, default 0.15, measure): breaks below 0.133, holds above; `flywheel.elasticity` (unmeasured, default 1, measure): breaks below 0.89, holds above; `flywheel.entry_cost_usd` (unmeasured, default 600, measure): breaks below 371, holds above; `flywheel.hype_gain` (unmeasured, default 1, measure): breaks below 0.939, holds above; `flywheel.hype_persist` (unmeasured, default 0.85, measure): breaks below 0.844, holds above; `flywheel.launch_float_unb` (unmeasured, default 100,000,000, decide): holds below 105,164,428, breaks above; `flywheel.organic_contributors` (unmeasured, default 2, measure): holds below 3.33, breaks above; `flywheel.payback_months` (unmeasured, default 6, measure): holds below 9.7, breaks above; `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 22.8, breaks above; `flywheel.speed` (unmeasured, default 1, measure): breaks below 0.981, holds above; `flywheel.value_band` (unmeasured, default 20, measure): breaks below 19, holds above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 0.888, holds above; `identity.capital_apr` (unmeasured, default 0.1, measure): breaks below 0.0593, holds above; `issuance.per_paid_usd` (unmeasured, default 1, decide): breaks below 0.689, holds above; `mapvalue.attempts_per_route` (measured, default 2.38, measure): holds below 3.17, breaks above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.212, breaks above; `market.agents` (unmeasured, default 1,000, measure): breaks below 954, holds above; `market.contributors` (unmeasured, default 20, measure): holds below 25, breaks above; `market.routes_per_site` (measured, default 1.59, measure): breaks below 1.32, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.hype_persist`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Transient: the fall hits the speculative premium, which mean-reverts at `hype_persist`. Permanent: the market re-rates the value band down by the same 80% for good (the stress case).

**Metric.** months until CoC/PfC is back to min(1.5, 90% of the no-crash path), transient crash at the worst month. **Pass threshold:** <= 12 months.

**Result.** An 80% fall at the worst point (month 3, searched months 3-48) is recovered in 14 months; earlier speculative falls recover CoC/PfC in 8 / 1 / 1 months (falls in month 12 / 24 / 36) but leave fewer contributors for good; a lasting re-rating stalls the flywheel. At month 3 CoC/PfC drops with the price at once (0.04 to 0.01) because stake is UNB and the prize is dollars. Contributors fall up to 22% below the no-crash path as pay drops under reservation, taking their stake with them (contributors back in 49 months to 90% of the path). The map does not decay (at most 0.0% of routes unmaintained: one contributor keeps 500); it is 16% smaller only because fewer routes are added, and agents dip 1%. CoC/PfC back in 14 months (ends at 20.02). If the market re-rates usage for good (band 20x to 4x), contributors fall 67% below the path, CoC/PfC ends at 5.97 (CoC/PfC back in 22 months); contributors end under half the no-crash path for a re-rating in month 3, 12, 24, 36. Earlier crashes recover faster in months but from a ratio that was never safe.

| number | value |
|---|---|
| worst crash month | 3 |
| months to recover CoC/PfC, transient / permanent | 14 / 22 |
| contributors lost, transient / permanent | 22% / 67% |

| crash month | kind | CoC/PfC that month | no-crash CoC/PfC | contributors lost vs no-crash | routes lost | agents lost | months until contributors back to 90% | months until CoC/PfC back | CoC/PfC m59 | outcome |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | transient | 0.009 | 0.044 | 22% | 16% | 1% | 49 | 14 | 20.02 | recovers |
| 3 | permanent | 0.009 | 0.044 | 67% | 57% | 9% | never | 22 | 5.97 | stalls |
| 12 | transient | 0.106 | 0.535 | 23% | 19% | 2% | never | 8 | 20.65 | lower path |
| 12 | permanent | 0.106 | 0.535 | 65% | 52% | 8% | never | 13 | 5.56 | stalls |
| 24 | transient | 1.145 | 7.413 | 15% | 12% | 1% | 34 | 1 | 19.80 | recovers |
| 24 | permanent | 1.145 | 7.413 | 60% | 41% | 5% | never | 2 | 4.62 | stalls |
| 36 | transient | 6.357 | 43.594 | 17% | 11% | 1% | never | 1 | 18.87 | lower path |
| 36 | permanent | 6.357 | 43.594 | 53% | 29% | 3% | never | 1 | 3.98 | stalls |
| 48 | transient | 7.333 | 36.666 | 22% | 8% | 0% | never | 1 | 14.07 | lower path |
| 48 | permanent | 7.333 | 36.666 | 39% | 12% | 1% | never | 1 | 3.52 | lower path |

**Verdict at defaults: breaks after a fall in month 3: CoC/PfC back in 14 months; a permanent re-rating ends at 5.97.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 5.18, holds above; `flywheel.agent_speed` (unmeasured, default 0.15, measure): breaks below 0.182, holds above; `flywheel.calls_full` (unmeasured, default 60, measure): breaks below 96, holds above; `flywheel.hype_gain` (unmeasured, default 1, measure): breaks below 1.86, holds above; `flywheel.hype_persist` (unmeasured, default 0.85, measure): holds below 0.811, breaks above; `flywheel.launch_float_unb` (unmeasured, default 100,000,000, decide): holds below 32,757,613, breaks above; `flywheel.reachable_sites` (unmeasured, default 1,000,000, measure): holds below 38,613, breaks above; `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 2.86, breaks above; `flywheel.speed` (unmeasured, default 1, measure): breaks below 1.23, holds above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 1.08, holds above; `identity.capital_apr` (unmeasured, default 0.1, measure): breaks below 0.287, holds above; `issuance.per_paid_usd` (unmeasured, default 1, decide): breaks below 2.73, holds above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.072, breaks above; `market.agents` (unmeasured, default 1,000, measure): breaks below 1,618, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.organic_contributors`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `pool.depth_usd`.

Settle it first: measure `flywheel.hype_persist`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Starts from the pilot (641 sites, 2,000 routes, 20 contributors, 1,000 agents) only as initial state; coverage is whatever the flywheel builds. Coverage = share of agent demand (Zipf s = 0.9 over the reachable web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).
- Third case: the Helium schedule with a sticky speculative premium (`hype_persist` 0.98): holders keep paying the launch price for a while although usage is flat.

**Metric.** highest CoC/PfC in 60 months, Helium-style schedule, flat demand. **Pass threshold:** >= 1.5.

**Result.** Earned-only is Helium-proof and stalls instead: with paid use flat at $196.39 a month the release is 196k UNB a month, pay per contributor stays under reservation, contributors fall from 19 to 9, and CoC/PfC never passes 0.019. Under a Helium-style schedule the budget pays out anyway: contributors grow to 40 by month 15, the map grows to 10,985 routes (worth $4,184 to copy), but the anchor is still 20x a flat $2,357 a year spread over 663M UNB, so price falls to 0.1202x launch, stake to $7,113, CoC/PfC to 0.0462, and contributors leave (19 at month 59). With sticky hype the Helium story plays out: contributors reach 63 and routes 42,326, then the premium decays and CoC/PfC peaks at 0.803. Issuance without demand builds a map nobody can secure.

| case | month | contributors | routes | paid $/month | UNB released that month | price / launch | seat stake | map value | CoC/PfC |
|---|---|---|---|---|---|---|---|---|---|
| earned-only, flat demand | 0 | 19 | 1,019 | $196.39 | 0.20M | 1.000x | $60.39 | $388.19 | 0.009 |
| earned-only, flat demand | 6 | 13 | 2,922 | $237.66 | 0.24M | 0.839x | $326.58 | $1,113 | 0.017 |
| earned-only, flat demand | 12 | 10 | 4,295 | $253.88 | 0.25M | 0.719x | $469.26 | $1,636 | 0.016 |
| earned-only, flat demand | 24 | 9 | 6,400 | $271.35 | 0.27M | 0.648x | $684.15 | $2,438 | 0.016 |
| earned-only, flat demand | 36 | 9 | 7,539 | $278.72 | 0.28M | 0.623x | $854.01 | $2,871 | 0.017 |
| earned-only, flat demand | 59 | 9 | 8,537 | $284.40 | 0.28M | 0.591x | $1,091 | $3,252 | 0.019 |
| Helium-style schedule, flat demand | 0 | 19 | 1,019 | $196.39 | 10.42M | 1.000x | $3,203 | $388.19 | 0.470 |
| Helium-style schedule, flat demand | 6 | 34 | 4,139 | $252.30 | 10.42M | 0.568x | $11,498 | $1,577 | 0.425 |
| Helium-style schedule, flat demand | 12 | 40 | 8,591 | $284.69 | 10.42M | 0.377x | $12,340 | $3,272 | 0.222 |
| Helium-style schedule, flat demand | 24 | 38 | 18,053 | $320.15 | 10.42M | 0.232x | $11,569 | $6,876 | 0.100 |
| Helium-style schedule, flat demand | 36 | 32 | 24,524 | $335.56 | 10.42M | 0.171x | $10,417 | $9,341 | 0.066 |
| Helium-style schedule, flat demand | 59 | 19 | 23,810 | $334.05 | 5.21M | 0.120x | $7,113 | $9,069 | 0.046 |
| Helium-style, sticky hype | 0 | 19 | 1,019 | $196.39 | 10.42M | 1.000x | $3,203 | $388.19 | 0.470 |
| Helium-style, sticky hype | 6 | 37 | 4,217 | $253.10 | 10.42M | 0.949x | $19,525 | $1,606 | 0.716 |
| Helium-style, sticky hype | 12 | 52 | 9,442 | $289.06 | 10.42M | 0.806x | $27,634 | $3,596 | 0.464 |
| Helium-style, sticky hype | 24 | 63 | 23,459 | $333.29 | 10.42M | 0.554x | $29,519 | $8,935 | 0.205 |
| Helium-style, sticky hype | 36 | 58 | 37,220 | $357.32 | 10.42M | 0.385x | $24,718 | $14,176 | 0.108 |
| Helium-style, sticky hype | 59 | 31 | 39,023 | $359.85 | 5.21M | 0.213x | $12,829 | $14,863 | 0.052 |

**Verdict at defaults: breaks at every stage, highest CoC/PfC 0.019 earned-only, 0.630 Helium-style, 0.803 with sticky hype.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 5.84, holds above; `earned.halving_months` (unmeasured, default 48, decide): holds below 18, breaks above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.0662, breaks above; `market.agents` (unmeasured, default 1,000, measure): breaks below 7,108, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.halving_months`, `earned.stake_share`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `mapvalue.llm_usd_attempt`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Starts from the pilot (641 sites, 2,000 routes, 20 contributors, 1,000 agents) only as initial state; coverage is whatever the flywheel builds. Coverage = share of agent demand (Zipf s = 0.9 over the reachable web) on mapped sites.
- Anchor price = value band x annualised paid use / circulating UNB (launch float + every release). Price starts at the launch price; the premium over the anchor decays at `hype_persist` a month and gains `hype_gain` x log growth of paid use (momentum).

**Metric.** lowest CoC/PfC after month 12 at the top of Lewis's band (30x), base speed. **Pass threshold:** >= 1.5.

**Result.** Holding 1.5 from month 12 needs a value band of 68x annual paid use at base speed (Lewis's KPI: 10-30x); that puts UNB at 129x the launch price in month 24, against Q14's 3.2x / met / met for a static map at 1k / 10k / 100k agents, because here the map grows while stake starts at zero. Speed alone: 1.4142x at 20x, 1.4142x at 30x; faster flywheels lift the early ratio with momentum but saturate the market and lose it at maturity (F1). Relaxing the start helps most: from month 24 the base flywheel needs 4x, from month 36 1x. Base speed means about 4.8 contributors added a month and paid use growing 17.2% a month over the first 24 months.

| number | value |
|---|---|
| band needed from month 12 / 24 / 36, base | 68x / 4x / 1x |
| price at month 24 with the month-12 band | 129x launch (Q14: 3.2x / met / met) |
| speed needed at 30x band, from month 12 / 24 / 36 | 1.4142x / 0.7071x / 0.5x |
| base: contributors a month, paid growth a month (m0-24) | 4.8, 17.2% |

| CoC/PfC >= 1.5 at every month | slow (0.5x): band needed | base (1x) | fast (2x) | 4x |
|---|---|---|---|---|
| after month 12 | 436x (price 37x-840x launch) | 68x (price 25x-1,099x launch) | 5x (price 23x-201x launch) | 7x (price 71x-1,295x launch) |
| after month 24 | 70x (price 20x-125x launch) | 4x (price 7x-50x launch) | 5x (price 64x-201x launch) | 7x (price 71x-388x launch) |
| after month 36 | 18x (price 10x-29x launch) | 1x (price 5x-11x launch) | 5x (price 64x-149x launch) | 7x (price 71x-116x launch) |

| CoC/PfC >= 1.5 at every month | value band | speed needed | contributors added a month (m0-24) | paid-use growth a month (m0-24) |
|---|---|---|---|---|
| after month 12 | 10x | 2x | 100.1 | 31.3% |
| after month 12 | 20x | 1.4142x | 22.0 | 23.7% |
| after month 12 | 30x | 1.4142x | 25.4 | 23.8% |
| after month 24 | 10x | 1x | 3.5 | 17.0% |
| after month 24 | 20x | 1x | 4.8 | 17.2% |
| after month 24 | 30x | 0.7071x | 1.4 | 12.5% |
| after month 36 | 10x | 0.7071x | 0.6 | 12.3% |
| after month 36 | 20x | 0.5x | 0.1 | 9.1% |
| after month 36 | 30x | 0.5x | 0.2 | 9.1% |

**Verdict at defaults: breaks at Lewis's 10-30x band: 68x needed from month 12, 4x from month 24; a flywheel 1.4142x the base speed suffices at 30x.**

**Status: UNDECIDED.** `attack.hold_months` (unmeasured, default 1, measure): breaks below 4.48, holds above; `flywheel.agent_speed` (unmeasured, default 0.15, measure): breaks below 0.182, holds above; `flywheel.calls_full` (unmeasured, default 60, measure): breaks below 90.8, holds above; `flywheel.hype_gain` (unmeasured, default 1, measure): breaks below 1.77, holds above; `flywheel.hype_persist` (unmeasured, default 0.85, measure): breaks below 0.947, holds above; `flywheel.launch_float_unb` (unmeasured, default 100,000,000, decide): holds below 37,976,452, breaks above; `flywheel.reachable_sites` (unmeasured, default 1,000,000, measure): holds below 53,300, breaks above; `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): holds below 3.76, breaks above; `flywheel.speed` (unmeasured, default 1, measure): breaks below 1.23, holds above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 1.05, holds above; `identity.capital_apr` (unmeasured, default 0.1, measure): breaks below 0.256, holds above; `issuance.per_paid_usd` (unmeasured, default 1, decide): breaks below 2.32, holds above; `mapvalue.attempts_per_route` (measured, default 2.38, measure): holds below 1.19, breaks above; `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.0793, breaks above; `market.agents` (unmeasured, default 1,000, measure): breaks below 1,525, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.hype_persist`.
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
- `flywheel.reachable_sites` = 1000000 (assumption: the reachable web; brief sweeps 10k / 100k / 1M; needs Lewis's number)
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
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `pos.resample` = version (Lewis 26 Oct brief: committees resampled each epoch or each version (alternative epoch))
- `pos.p_detect_read` = 0.0 (Lewis 26 Oct brief: colluding holders recombining keys privately is not attributable)
- `pos.p_detect_fault` = 0.9 (assumption: chance an attributable fault (conflicting signed bodies, release without a covered voucher) is caught and slashed)
- `pos.otc_spread` = 0.1 (assumption: round-trip loss buying and selling a block larger than the pool from holders (5% each side))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- Lewis gave no contributor counts, agent market or map size: `flywheel.agent_market`, `flywheel.contributor_pool`, `flywheel.reachable_sites` and the contributor response are assumptions that need his numbers; F1 sweeps them.
- Provable-fault detection here is `pos.p_detect_read`: the chance a key read is attributed and slashed. Today it is 0 (reading signs nothing, Q8); it needs traitor-traceable key shares or canary routes, not yet designed.
- Washable: a lever that raises the ratio by raising measured paid use or issuance, which a self-payer owning route, site and holders can produce at no cost (X3).

**Metric.** best lowest CoC/PfC after month 12 any single lever reaches in its range, base, central. **Pass threshold:** >= 1.5.

**Result.** The top lever is fee level (swing 3.35 in log CoC/PfC); it is washable without attested payers. The top lever that cannot be washed is provable-fault detection (reads attributable) (2.91). Default: lowest after month 12 0.535, after month 36 18.65. At least one lever in its range lifts the lowest ratio after month 12 to 1.5 (best 9.860). Fee level, the value band and issuance per paid dollar all act through measured paid use, so a self-payer inflates them for free unless only attested unrelated payers count (X3). Read detection is the only lever that changes the attack's price rather than the stake: at 50% attribution the slash alone is half the stake.

| number | value |
|---|---|
| top lever | fee level (washable: yes) |
| top unwashable lever | provable-fault detection (reads attributable) |
| best single-lever lowest after m12 | 9.860 |

| rank | lever | range | lowest after m12 (low / high) | lowest after m36 (low / high) | swing (log, larger column) | washable without attested payers |
|---|---|---|---|---|---|---|
| 1 | fee level | `fees.fee_usd` 0.001 to 0.05 | 0.071 / 2.016 | 10.09 / 33.80 | 3.35 | yes |
| 2 | provable-fault detection (reads attributable) | `pos.p_detect_read` 0.0 to 0.5 | 0.535 / 9.860 | 18.65 / 97.43 | 2.91 | no |
| 3 | issuance per paid dollar | `issuance.per_paid_usd` 0.25 to 4.0 | 0.149 / 1.584 | 23.13 / 15.80 | 2.36 | yes |
| 4 | launch float (not in brief) | `flywheel.launch_float_unb` 10000000 to 300000000 | 2.159 / 0.223 | 18.46 / 15.96 | 2.27 | no |
| 5 | resample policy | `pos.resample` epoch to version | 0.079 / 0.535 | 2.78 / 18.65 | 1.91 | no |
| 6 | stake share | `earned.stake_share` 0.25 to 0.9 | 0.266 / 0.973 | 9.32 / 33.57 | 1.30 | no |
| 7 | value / usage band | `flywheel.value_band` 10.0 to 30.0 | 0.299 / 0.753 | 11.00 / 26.08 | 0.92 | yes |
| 8 | founder cap | `flywheel.founder_cap` 0.05 to 0.48 | 0.574 / 0.487 | 18.46 / 18.97 | 0.16 | no |
| 9 | contributor churn (not in brief) | `flywheel.churn` 0.02 to 0.1 | 0.522 / 0.560 | 19.59 / 18.28 | 0.07 | no |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `flywheel.agent_speed` (unmeasured, default 0.15, measure): breaks below 0.0666, holds above; `flywheel.calls_full` (unmeasured, default 60, measure): breaks below 20.4, holds above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): breaks below 0.677, holds above; `market.agents` (unmeasured, default 1,000, measure): breaks below 337, holds above.

Unmeasured inputs it reads (82 swept): `attack.hold_months`, `earned.stake_share`, `flywheel.agent_market`, `flywheel.agent_speed`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.hype_gain`, `flywheel.hype_persist`, `flywheel.launch_float_unb`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.reachable_sites`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.value_band`, `flywheel.web_zipf_s`, `identity.capital_apr`, `issuance.per_paid_usd`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `market.agents`, `market.contributors`, `market.routes_per_site`, `market.site_claim_rate`, `pool.depth_usd`, `pos.otc_spread`.

Settle it first: measure `flywheel.web_zipf_s`.
Source: Lewis flywheel brief, 26 Oct

## The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding, R1

### R1. Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids

**Question.** Seats are the 5 ring positions nearest a route and positions are H(agentId). With capture counted without replacement, holders shared by nearby routes, and ERC-8004's sequential agentId, what does reading one chosen route cost an attacker, against relearning it?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept))
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `identity.sponsored_writes` = 3 (Annex B)
- `identity.sponsor_budget_day` = 50.0 (Annex B)
- `mapvalue.attempts_per_route` = 2.38 (unbrowse6/docs/eval/sites100-prod-latest.json (2026-09-23): 100 sites tried, 42 kept (warm_ok); lo = arXiv 2604.00694 Table 4, 18 of 20 unseen domains published; hi = sweep bound for flows harder than a search box (not measured))
- `mapvalue.llm_usd_attempt` = 0.159 (unbrowse6/docs/eval/agent-2026-09-2*.md (2026-09-23/24): 48 Claude Code (sonnet) runs that opened a browser and were passively learned, costUsd mean $0.159, median $0.134 (whole task); lo = $0, the 100-site eval's scripted learn uses no model; hi = $0.53, arXiv 2604.00694 Table 5 upper estimate at Opus prices)
- `mapvalue.learn_session_s` = 41.4 (unbrowse6/docs/eval/sites100-prod-latest.json (prod, 2026-09-23): 181 cold learn sessions over 100 sites, 1.150 browser hours, 41.4 s per site attempt; lo = local engine median 14.0 s x 2 sessions; hi = 56.4 s mean wall of 48 agent learning runs (docs/eval/agent-*.md))
- `mapvalue.browser_usd_hour` = 0.09 (developers.cloudflare.com/browser-rendering/pricing (updated 2026-04-21, fetched 2026-10-26): $0.09 per browser hour after 10 free; lo = unbrowse6 costs.ts default $0.06 (marked estimated); hi = sweep bound)
- `market.sites` = 641 (GET unbrowse.ai/api/v1/sites 2026-10-26: total 641 (browser 349, form 240, openapi 30, opensearch 22))
- `market.routes_per_site` = 1.59 (GET unbrowse.ai/api/v1/sites 2026-10-26: 318 tools on the 200 sites the endpoint lists (it lists 200 of 641); lo = 759/641 if every unlisted site has 1 tool, hi = red team S1's 2,000 routes / 641)
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- ERC-8004 (github.com/ethereum/ERCs ERCS/erc-8004.md, fetched 2026-10-26): 'agentId: The ERC-721 tokenId assigned incrementally by the registry'; register() returns it. So an id cannot be picked or ground offline, but the next id and its position are public before registering: register, keep the id only if its position lands among the target's 5 nearest, else abandon it. An abandoned id has no seat record, so it never sits on the ring.
- Each registration is one Arc write at `ring.register_usd`; a kept id's record is self-paid (A16), so it costs only the carry on its call deposit. The attacker's 3 domains for self-paid records are a fixed monthly cost shared by every route it targets and are left out of the per-route figure.
- Honest positions are uniform; the attacker targets one route at a time. Kept ids also hold seats on the routes next to the target (shared holders), a bonus not counted here.

**Metric.** cost to read one chosen route by grinding / cost to relearn it. **Pass threshold:** >= 1.5 (CoC/PfC margin).

**Result.** Placement cannot be ground offline: ERC-8004 hands out agentId from a counter, so the paper's 'fixed at H(agentId)' holds against choosing an id. It does not stop register-and-discard: the next id's position is public, so reading one chosen route takes about 217 registrations at 200 honest positions (13H/12; Monte Carlo agrees), $1.30 with paid writes, 3.4x the measured $0.38 it costs to relearn a route. So grinding does not pay on the measured (search-box) routes, and does pay on any route that costs more than $0.87 to relearn (hard flows: unmeasured). If registration is gas-sponsored the writes are free to the attacker, up to about 38 chosen routes a day on the $50 sponsor budget. Capture odds are hypergeometric; at the S2 sizes they differ from the binomial by at most 2 points (20 honest, 10 attackers: 19.1% vs 21.0%). Shared holders widen what one ring gives: 200 attacker positions expect 50% of 1,019 routes but get 47.9% to 55.6% (p10-p90), about twice the spread of independent routes.

| number | value |
|---|---|
| ERC-8004 agentId | sequential registry counter (not chosen, not offline-grindable) |
| registrations to read one chosen route | 217 |
| cost to read one chosen route, paid writes | $1.30 |
| rebuild cost per route (measured) | $0.38 |
| grind cost / rebuild | 3.43 |
| chosen routes a day if registration is sponsored | 38 |
| attacker positions for 50% (hypergeometric) | 200 |
| realised share at that count, p10-p90 | 47.9% - 55.6% |

| honest positions | attacker positions | expected share captured (hypergeometric) | binomial (old) | realised share on one ring, p10 / p50 / p90 (40 rings, 1,019 routes) | p10-p90 half-width if routes were independent |
|---|---|---|---|---|---|
| 20 | 10 | 19.1% | 21.0% | 8.6% / 18.2% / 29.1% | +/- 1.6% |
| 20 | 30 | 69.0% | 68.3% | 60.2% / 68.7% / 75.1% | +/- 1.9% |
| 200 | 100 | 20.8% | 21.0% | 16.7% / 20.4% / 23.7% | +/- 1.6% |
| 200 | 200 | 50.0% | 50.0% | 47.9% / 50.3% / 55.6% | +/- 2.0% |
| 200 | 300 | 68.3% | 68.3% | 65.3% / 68.7% / 71.7% | +/- 1.9% |
| 2,000 | 3,000 | 68.3% | 68.3% | 65.9% / 67.7% / 69.5% | +/- 1.9% |

| honest positions | registrations per chosen route (13H/12) | Monte Carlo (2,000 rings) | cost to read one chosen route | / rebuild cost per route | routes worth more to relearn than this are cheaper to steal |
|---|---|---|---|---|---|
| 20 | 22 | 22 | $0.13 | 0.35x | $0.09 |
| 200 | 217 | 212 | $1.30 | 3.43x | $0.87 |
| 2,000 | 2,167 | 2,163 | $13.00 | 34.14x | $8.67 |

**Verdict at defaults: holds.**

**Status: UNDECIDED.** `mapvalue.llm_usd_attempt` (measured, default 0.159, measure): holds below 0.364, breaks above; `seats.honest_seats` (unmeasured, default 200, measure): breaks below 88, holds above.

Unmeasured inputs it reads (82 swept): `identity.capital_apr`, `mapvalue.attempts_per_route`, `mapvalue.browser_usd_hour`, `mapvalue.learn_session_s`, `mapvalue.llm_usd_attempt`, `seats.honest_seats`.

Settle it first: measure `seats.honest_seats`.
Source: Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds
