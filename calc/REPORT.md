# Unbrowse economy calculator: report

Generated 2026-10-26 from commit edb15e3 with `python3 -I calc all`. Defaults are Whitepaper Draft 51 (calc/params.toml, each number tagged with its source). Ask one question: `python3 -I calc ask Q5`; change a number: `python3 -I calc run --set seats.seat_bond_usd=50 Q5`.

## Verdicts

| id | question | verdict |
|---|---|---|
| Q1 | Does a native token secure anything a USDC bond does not? | breaks |
| Q2 | 'A token creates value out of nothing': how much can issuance fund before revenue? | depends on paid demand arriving by month 25 |
| Q3 | Can locked, issued starter grants secure early routes? | breaks |
| Q4 | Bond = k x trailing 30-day UNB earnings, all in UNB | depends on contributors not repricing (they will) |
| Q5 | 'If they attack, it gets harder as they drive UNB up' | breaks |
| Q6 | Cold start at 641 sites: who earns what, and does any claim pay its gas? | holds |
| Q7 | USDC settlement plus a contribution ledger and a token trigger, vs UNB now | holds |
| S0 | Do the red team's S1-S8 numbers reproduce? | holds |
| S1 | Cold start, re-run at Draft 51's illustrative fee | depends on agents accepting a 100x higher fee (A10) |
| S2 | Key-share seat capture under Draft 51 (seat needs a payer record) | breaks |
| S3 | Treasury unlock: faked milestone vs Draft 51 time vesting | holds |
| S4 | Bounties and treasury match (now an Annex D proposal) | breaks (if adopted) |
| S5 | Free-riding by fail-marking under the earned refund right | breaks |
| S6 | UNB falls 80%: pledge re-trigger under Draft 51 | breaks |
| S6b | Unbonding sell wall, after a crash and after a pump | breaks |
| S7 | FDRY airdrop sell pressure with Draft 51's 6-12 month vest | depends on paid demand above ~$10k/month |
| S8 | Listing priority race under Draft 51 | holds |
| E0 | Do E1-E9 reproduce? | holds |
| E1 | Selection and breakage under Draft 51 (exploration only on gaps, verified complaints) | holds |
| E3 | Fake failures to sink a competitor, under Draft 51 | breaks |
| E4 | Payers marking uses failed, under the earned refund right | breaks |
| E5 | Withholding holders under Draft 51 (moved off the ring) | holds |
| E6 | Holding economics by split | holds |
| E7 | Trial-credit farming with the $5 deposit | breaks |
| E9 | Review farm price at Draft 51's fee | breaks (paper understates by up to 2x) |
| P1 | How much of a fake fee does a self-payer get back, by split? | breaks |
| P2 | Is the UNB locked by pledges material against the float? | breaks |
| P3 | Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes | holds |
| P4 | Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks |
| P5 | Can the company live on protocol revenue? (team $15k/month) | breaks |
| P6 | How deep must the pool be for a customer's $1,000 top-up? | holds |
| P7 | Mapper economics: fetches a route needs to cover its upkeep | breaks |
| P8 | Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80% | holds |
| P9 | Escrow nobody claims: how much sits there? | depends on the unclaimed-escrow rule (open) |
| P10 | Token research trigger: when would $25k/month from 25 outside payers arrive? | breaks |
| P11 | Partner allocation (0.5% of supply) value | holds |
| P12 | Knob sweeps and price-path sims of 22-24 Oct | depends on porting formal/knobs (not done) |
| N1 | Self-paid records satisfy every 'record' boundary | breaks |
| N2 | Splits without a holder share make failed lines free and leave keys unheld | holds |
| N3 | Dump-then-buy: when does a borrowed dump make seat bonds free? | breaks |
| N4 | TWAP manipulation of dollar anchors | breaks |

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
| Q6 Cold start at 641 sites: who earns what, and does any claim pay its gas? | `fees.fee_usd` | 0.01 | 0.005901 | above | 1e-05 to 0.05 |
| Q6 Cold start at 641 sites: who earns what, and does any claim pay its gas? | `market.agents` | 1000 | 591 | above | 100 to 1e+06 |
| S6b Unbonding sell wall, after a crash and after a pump | `pool.depth_usd` | 100000 | 452,488 | above | 10000 to 1e+07 |
| P1 How much of a fake fee does a self-payer get back, by split? | `fees.pool_fee` | 0.005 | 0.05 | above | 0 to 0.05 |
| P4 Is the rewards reserve big enough, and is selling it 'a small sale'? | `pool.depth_usd` | 100000 | 669,409 | above | 10000 to 1e+07 |
| P6 How deep must the pool be for a customer's $1,000 top-up? | `pool.depth_usd` | 100000 | 65,007 | above | 5000 to 1e+06 |
| N1 Self-paid records satisfy every 'record' boundary | `fees.fee_usd` | 0.01 | 0.0003 | below | 0.0001 to 0.1 |
| N3 Dump-then-buy: when does a borrowed dump make seat bonds free? | `pool.panic_follow` | 0.5 | 0.1273 | below | 0 to 2 |
| N4 TWAP manipulation of dollar anchors | `pool.depth_usd` | 100000 | 2,818,419 | above | 10000 to 1e+07 |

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
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)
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

**Verdict: breaks.**
Source: chat 26 Oct

### Q2. 'A token creates value out of nothing': how much can issuance fund before revenue?

**Question.** With issuance, how many dollars can earners be paid before paid demand exists, and how long until paid demand must arrive before holders' selling outruns it? Helium-style failure vs success.

**Assumptions.**
- `issuance.monthly0_unb` = 10000000 (assumption: 1% of supply a month at start)
- `issuance.decay` = 0.95 (assumption: monthly decay)
- `issuance.cap_unb` = 200000000 (assumption: 20% of supply)
- `issuance.seller_share` = 0.8 (assumption: earners sell 80% of issuance)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (assumption: spec §20.3 $1M FDV planning value, never public)
- `demand.start_usd_month` = 200 (red team S1: 1,000 agents x 20 routes x $0.01)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case)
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

**Verdict: depends on paid demand arriving by month 25.**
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

**Verdict: breaks.**
Source: chat 26 Oct

### Q4. Bond = k x trailing 30-day UNB earnings, all in UNB

**Question.** Does a bond sized in UNB from trailing UNB earnings keep attack cost/gain above 1 across price paths, remove the S6 re-trigger, and lock more UNB in a crash when buyers are quoted in USD?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `pledge.withheld_share` = 0.5 (Annex B: 50% of each claim into a short pledge)
- `pledge.list_floor_usd` = 1.0 (Annex B P_list floor)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)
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

**Verdict: depends on contributors not repricing (they will).**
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
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held)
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

**Verdict: breaks.**
Source: chat 26 Oct

### Q6. Cold start at 641 sites: who earns what, and does any claim pay its gas?

**Question.** 641 sites, 1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.

**Assumptions.**
- `market.sites` = 641 (§16 / Draft 50: live registry 641 sites)
- `market.routes_per_site` = 3.12 (assumption: 2,000 routes / 641 sites (red team S1))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 0.8 (§18: founder may list and hold most routes at launch; 80% assumed)
- `market.holder_nodes` = 50 (assumption)
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf.
- The founder holds `founder_share` of the traffic; the other contributors split the rest equally.

**Metric.** share of routes whose monthly contributor income pays one claim (default agents and fee). **Pass threshold:** >= 50%.

**Result.** At the pilot (1,000 agents, $0.01 a fetch) the whole network takes $200.00 a month: the founder $96.00, each other contributor $1.26, each holder node $0.40. 81% of routes earn enough in a month to pay one $0.006 claim. At $0.0001 almost none do until 100,000 agents. Nobody but the founder earns a wage at any size tested below 100,000 agents at $0.01.

| number | value |
|---|---|
| network $/month | $200.00 |
| routes paying gas | 81% |

| agents | fee | network $/mo | founder | each other contributor | each holder node | all sites (escrow) | top route, contributor | routes whose claim pays gas | sites whose claim pays gas |
|---|---|---|---|---|---|---|---|---|---|
| 1,000 | $0.0001 | $2.00 | $0.96 | $0.01 | $0.004 | $0.60 | $0.20 | 1% | 2% |
| 1,000 | $0.001 | $20.00 | $9.60 | $0.13 | $0.04 | $6.00 | $2.03 | 10% | 18% |
| 1,000 | $0.01 | $200.00 | $96.00 | $1.26 | $0.40 | $60.00 | $20.31 | 81% | 100% |
| 10,000 | $0.0001 | $20.00 | $9.60 | $0.13 | $0.04 | $6.00 | $2.03 | 10% | 18% |
| 10,000 | $0.001 | $200.00 | $96.00 | $1.26 | $0.40 | $60.00 | $20.31 | 81% | 100% |
| 10,000 | $0.01 | $2,000 | $960.00 | $12.63 | $4.00 | $600.00 | $203.10 | 100% | 100% |
| 100,000 | $0.0001 | $200.00 | $96.00 | $1.26 | $0.40 | $60.00 | $20.31 | 81% | 100% |
| 100,000 | $0.001 | $2,000 | $960.00 | $12.63 | $4.00 | $600.00 | $203.10 | 100% | 100% |
| 100,000 | $0.01 | $20,000 | $9,600 | $126.32 | $40.00 | $6,000 | $2,031 | 100% | 100% |

**Verdict: holds.**
Source: chat 26 Oct

### Q7. USDC settlement plus a contribution ledger and a token trigger, vs UNB now

**Question.** Settle in USDC, keep a contribution ledger, and launch the token only after $25k/month from 25 outside payers for 3 months; vs UNB now. Buyer dollar-cost volatility, earner pay after -80%, company revenue, trigger date.

**Assumptions.**
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `fees.pool_fee` = 0.005 (Annex B: 0.5% per swap, proposed)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)
- `demand.start_usd_month` = 200 (red team S1: 1,000 agents x 20 routes x $0.01)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Price paths: 200 seeded random walks with `vol_month` monthly volatility.
- Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case.

**Metric.** earner pay over 60 days after -80%, UNB now, as share of before. **Pass threshold:** >= 80% for UNB now to match USDC.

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

**Verdict: holds.**
Source: chat 26 Oct

## Red team S1-S8, reproduced and re-run

### S0. Do the red team's S1-S8 numbers reproduce?

**Question.** Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.

**Metric.** lines that differ. **Pass threshold:** 0.

**Result.** 117 lines recomputed, 0 differ from the recorded output (S2 uses the same seed 2026 and the same ring sampler; the rest are closed forms).

**Verdict: holds.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S1. Cold start, re-run at Draft 51's illustrative fee

**Question.** What does the network pay at pilot size now that the illustrative fee is $0.01 (Draft 50: $0.0001)?

**Assumptions.**
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)

**Metric.** network $/month at the pilot. **Pass threshold:** no threshold in the paper; Draft 51 answers it with the hosted browser as the outer layer.

**Result.** $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. The fee change is a number in a paper, not demand: the same agents pay 100x more only if they still choose the route over the browser (A10). The retired $100k/month milestone would need 500,000 agents.

**Verdict: depends on agents accepting a 100x higher fee (A10).**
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

**Verdict: breaks.**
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

**Verdict: holds.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; Lean vest_ignores_volume (A24)

### S4. Bounties and treasury match (now an Annex D proposal)

**Question.** If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)

**Metric.** attacker gain / cost, 100 bounties with $5 caps. **Pass threshold:** < 1.

**Result.** Yes, unchanged: 100 matched bounties with $5 caps cost $3.30 in gas and pay $500; the funder can still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 removed bounties from the rules, so this binds only if the proposal is adopted.

**Verdict: breaks (if adopted).**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S5. Free-riding by fail-marking under the earned refund right

**Question.** Fresh ids now pay on fetch. Can a copier still take the map cheaply?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (Annex B / A23)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- The copier builds the refund right with self-paid lines (free, A16) and keeps padding with self-paid lines so its failure rate stays at 25% while every foreign line is marked failed.

**Metric.** cost to copy 2,000 route bodies as a share of paying for them. **Pass threshold:** >= 75% (the paper's 25% bound).

**Result.** Fresh ids get nothing free now. But one id with a self-paid record copies all 2,000 bodies for $2.02 instead of $20.00 (90% avoided), padding with 6,000 free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound (Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.

**Verdict: breaks.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6. UNB falls 80%: pledge re-trigger under Draft 51

**Question.** Draft 51 kept the dollar-anchored scaled pledge. Does an 80% fall still put every entry short?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `pledge.withheld_share` = 0.5 (Annex B: 50% of each claim into a short pledge)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)

**Metric.** contributor liquid pay in the 60 days after -80%, share of before. **Pass threshold:** >= 80%.

**Result.** Yes, unchanged from Draft 50: the requirement jumps 5x in UNB, the entry is short for 60 days and keeps 41% of its dollar pay over the next 60 days.

**Verdict: breaks.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6b. Unbonding sell wall, after a crash and after a pump

**Question.** Locked pledges release 30 epochs after they fall: what does that do to a thin pool?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))

**Metric.** further price fall from a crash exit wave at default depth. **Pass threshold:** < 25%.

**Result.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.

**Verdict: breaks.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S7. FDRY airdrop sell pressure with Draft 51's 6-12 month vest

**Question.** Re-run S7 with the paper's 6 and 12 month vests (S7 used 9).

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (assumption: spec §20.3 $1M FDV planning value, never public)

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

**Verdict: depends on paid demand above ~$10k/month.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; memory 24 Oct says the airdrop was dropped, the paper still has it

### S8. Listing priority race under Draft 51

**Question.** Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)

**Metric.** copier window when the contributor waits for the reserve root. **Pass threshold:** <= 1 hour.

**Result.** Mostly closed: posting its own root costs the contributor $0.006 from its first claim. A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration share outside gaps and no stake demotion, so a copy earns only on price.

**Verdict: holds.**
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

**Verdict: holds.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E1. Selection and breakage under Draft 51 (exploration only on gaps, verified complaints)

**Question.** Does reputation still pick the best route and drop a broken one within an epoch with eps = 0 outside gaps and failure reports counted only from verified persons?

**Assumptions.**
- 30% of honest payers verified; delta 0.5; six entries 97/93/90/85/75/60%.

**Metric.** hours until a broken popular entry loses 90% of its picks (worst of 12). **Pass threshold:** <= 24 (pilot gate).

**Result.** Yes. 99% of picks go to the best entry (E1 as written: 96%); the broken entry drops in a median 4 h, worst 8 h.

**Verdict: holds.**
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

**Verdict: breaks.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E4. Payers marking uses failed, under the earned refund right

**Question.** How many honest payers lose the right, and what can a cheater avoid?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (Annex B / A23)
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** share of fees a payer with the right can avoid. **Pass threshold:** <= 25% (Lean bound, A23).

**Result.** Fresh wallets get nothing free. Honest payers losing the right: 2.7% at 20 lines, 2.0% at 50, 1.0% at 500. Shading just under 25% avoids 17% (paper: about 17%). Padding with free self-paid lines avoids 90% of what it owes others: the bound holds on its own lines, not on others'.

**Verdict: breaks.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md; Lean refund_avoidance_bounded

### E5. Withholding holders under Draft 51 (moved off the ring)

**Question.** Does stepping withholders off the ring keep routes alive, and what does re-entry cost a seat attacker?

**Assumptions.**
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `seats.evict_max_epochs` = 32 (Annex B withholding holders)

**Metric.** routes dead on day 30, 30% withholding, EVICT rule. **Pass threshold:** 0%.

**Result.** Yes in simulation: the EVICT rows of E5 (the Draft 51 rule) keep 100% of routes alive even with 30% withholding or a targeted 3-of-5. A withholder is out for 1, 2, 4 up to 32 epochs; an attacker re-enters with fresh recorded ids (new random positions) for about $0.14 per 3 seats when records are self-paid, so eviction slows a seat attacker but does not price it out. E5 used true serve rates; the rule uses receipts, which a 3-withholder set does not produce (stated in RESULTS.md).

**Verdict: holds.**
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

**Verdict: holds.**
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

**Verdict: breaks.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E9. Review farm price at Draft 51's fee

**Question.** What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)

**Assumptions.**
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))

**Metric.** fees per colluder per day (E9 range). **Pass threshold:** paper says about 30.

**Result.** E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each.

**Verdict: breaks (paper understates by up to 2x).**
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

**Verdict: breaks.**
Source: memory-index Unbrowse 798fb3b73449 16 Oct; unbrowse-economy-review-2026-10-22.md C5; Lean wash_* (A16)

### P2. Is the UNB locked by pledges material against the float?

**Question.** Economy review C8: locked UNB vs the 50% public float, by monthly paid volume.

**Assumptions.**
- `supply.pool_share` = 0.5 (§12 Table 14 (public pool))
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (assumption: spec §20.3 $1M FDV planning value, never public)
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))

**Metric.** monthly paid volume at which pledges lock as much as the float. **Pass threshold:** <= $1M/month to matter at launch.

**Result.** At pilot volume pledges lock about $3,140, 0.6% of a $500,000 float. They lock as much as the float only at about $710,000/month of paid fees.

| paid $/month | locked (floors + 1 month of earnings) | share of float |
|---|---|---|
| $200.00 | $3,140 | 0.6% |
| $25,000 | $20,500 | 4.1% |
| $100,000 | $73,000 | 14.6% |
| $1,000,000 | $703,000 | 140.6% |

**Verdict: breaks.**
Source: unbrowse-economy-review-2026-10-22.md C8; §9

### P3. Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes

**Question.** Recompute the paper's lock figure.

**Assumptions.**
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `pledge.k_months` = 1.0 (Annex B k = 1)

**Metric.** total locked. **Pass threshold:** $700k-$715k.

**Result.** $715,000 with every entry paying its floor on top ($610,000 listing, $105,000 holding). Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.

**Verdict: holds.**
Source: §9, A18

### P4. Is the rewards reserve big enough, and is selling it 'a small sale'?

**Question.** Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price impact of selling the USDC part (gas sponsorship) into the pool.

**Assumptions.**
- `supply.reserve_share` = 0.1 (§12 Table 14)
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (assumption: spec §20.3 $1M FDV planning value, never public)
- `reserve.spend_usd_24m` = 51000 (§12: about $51k over 24 months)
- `reserve.sponsor_usdc_share` = 0.71 (§12: $50 of $70 a day is gas sponsorship paid in USDC (sold UNB))
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: Argus launch $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)

**Metric.** price fall from 24 months of sponsorship sales with no buyers. **Pass threshold:** < 10% to call it small.

**Result.** At a $1M FDV the reserve is worth $100k and the budgets use about half. At an FDRY-like $172k FDV it is worth $17k: the budgets scale down to a third. Selling $36,210 of UNB for gas over 24 months into a $100,000 pool with no offsetting buyers moves the price 46%; the paper calls it 'a small sale'.

| launch FDV | reserve value | budgets as share | reserve after -80% |
|---|---|---|---|
| $172,000 | $17,200 | 297% | $3,440 |
| $1,000,000 | $100,000 | 51% | $20,000 |

**Verdict: breaks.**
Source: §12; memory-index Unbrowse 798fb3b73449 23 Oct; claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P5. Can the company live on protocol revenue? (team $15k/month)

**Question.** Paid volume needed for the company to cover $15k/month from the pool fee, a platform share, or Lewis's flat 3%.

**Assumptions.**
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3)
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

**Verdict: breaks.**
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

**Verdict: holds.**
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P7. Mapper economics: fetches a route needs to cover its upkeep

**Question.** Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.

**Assumptions.**
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents)
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)

**Metric.** share of routes covering upkeep at the pilot. **Pass threshold:** >= 50%.

**Result.** 112 paid fetches per route per month (memory said about 112). At the pilot 1.1% of routes get there; at 100,000 agents 73.1%.

| agents | routes covering upkeep |
|---|---|
| 1,000 | 1.1% |
| 10,000 | 9.0% |
| 100,000 | 73.1% |

**Verdict: breaks.**
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P8. Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80%

**Question.** Memory: a 5x pump raised customer dollar cost 400%; after -80% earners got 43% of target pay over 14 days.

**Assumptions.**
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6)

**Metric.** customer cost change on the pump day, UNB-quoted. **Pass threshold:** reproduces +400%.

**Result.** Pump: +400% on the day of the move with UNB-quoted fees, reproduced. Crash: with no withholding and repricing after 14 days earners get 20% of target over the first 14 days (memory: 43%, which implies gradual repricing; this model reprices in one step). Adding Draft 51's withheld half lowers it further (Q4, S6).

**Verdict: holds.**
Source: memory-index Unbrowse 798fb3b73449 22 Oct

### P9. Escrow nobody claims: how much sits there?

**Question.** If few domains claim their 30%, how much UNB piles up in site escrow, and who could take it?

**Assumptions.**
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim escrow early (DNSSEC))
- `fees.split` = 60/30/10 (Annex B (60/30/5/5 and 60/35/5 are Annex D forks))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)

**Metric.** share of all fees stuck in escrow. **Pass threshold:** Annex B: unclaimed escrow rule not set.

**Result.** With 5% of sites claiming, 28% of all fees sit in escrow: $7,125/month at $25,000. It is a lock nobody decided on; if it is ever swept to the treasury or reserve it is an insider transfer.

**Verdict: depends on the unclaimed-escrow rule (open).**
Source: Annex B (open); red team row 30

### P10. Token research trigger: when would $25k/month from 25 outside payers arrive?

**Question.** From the pilot's paid volume, at what growth does the token trigger fire within a year?

**Assumptions.**
- `demand.start_usd_month` = 200 (red team S1: 1,000 agents x 20 routes x $0.01)
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)

**Metric.** monthly growth needed to trigger in 12 months. **Pass threshold:** <= 25%/month (the 24 Oct planning case).

**Result.** From $200.00/month it takes 71% growth a month to hold $25,000 for 3 months by month 12. At $0.01 a fetch that is 125,000 agents fetching 20 routes a month.

**Verdict: breaks.**
Source: claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P11. Partner allocation (0.5% of supply) value

**Question.** Memory 20-23 Oct: one partner may get 0.5% of supply. What is it worth at the planning values?

**Assumptions.**
- `supply.total_unb` = 1000000000 (§12 Table 14)
- `supply.launch_price` = 0.001 (assumption: spec §20.3 $1M FDV planning value, never public)

**Metric.** dollar value at launch price. **Pass threshold:** disclosed.

**Result.** $5,000 at $0.001/UNB ($1M FDV); $860.00 at a $172k FDV. Annex D says it comes from the treasury, vests and is disclosed.

**Verdict: holds.**
Source: memory-index Unbrowse 798fb3b73449 20-24 Oct

### P12. Knob sweeps and price-path sims of 22-24 Oct

**Question.** Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?

**Metric.** reproduced. **Pass threshold:** yes.

**Result.** Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps.

**Verdict: depends on porting formal/knobs (not done).**
Source: memory-index Unbrowse 798fb3b73449 22-24 Oct; formal/knobs (untracked, another agent's work)

## New failure modes

### N1. Self-paid records satisfy every 'record' boundary

**Question.** Draft 51's boundaries (refund right, key-share seat) need a payer record of 20 paid lines on 3 sites over 2 epochs. What does a record cost if the lines are paid to yourself?

**Assumptions.**
- `refund.min_lines` = 20 (Annex B refund right / A23)
- `refund.min_sites` = 3 (Annex B / A23)
- `fees.fee_usd` = 0.01 (Annex B: illustrative detail fee about $0.01 (Draft 50 used $0.0001))
- `identity.domain_usd_year` = 10.0 (assumption: cost of one domain a year)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc)
- Self-payment on an own route, own site and own holders loses 0 (A16, Lean wash_own_everything).
- A23 and A25 count lines on any 3 sites; only travelling reputation requires domains another wallet claimed.

**Metric.** cost of one record, self-paid, excluding the shared domains. **Pass threshold:** >= $0.20 (what the paper assumes).

**Result.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.

**Verdict: breaks.**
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

**Verdict: holds.**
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

**Verdict: breaks.**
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

**Verdict: breaks.**
Source: Annex B 'Dollar anchors'; red team row 24
