# Unbrowse economy calculator: report

> **Current protocol, with history kept apart.** Defaults are `protocol/params.toml` and the protocol spec through §91 (4 Nov 2026; whitepaper Draft 63). The verdicts table below covers the current questions only. Questions that model rules the spec has retired (seats, key shares and the ring, §51; the earned refund right, §70.1 item 2; the sponsor and trial credits, §76; per-route pledges and the bond price, §85; delegation, §89; earned release, R9.14) are listed under "Historical questions" and run at the values they were built on (calc/historical.toml, calc/retired.py). Drift audit: calc/DRIFT-2026-11-04.md.

Generated 2026-11-04 from commit 4ffcbdb with `python3 -I calc all`. Ask one question: `python3 -I calc ask P5`; change a number: `python3 -I calc run --set pool.company_lp_share=1 P5`.

## Verdicts

Status comes from the UNDECIDED pass (calc/undecided.py), run over the current questions: every input in params.toml marked UNMEASURED, and every MEASURED input with a spread, is swept across its stated range one at a time, then all together at their worst ends. FIRM = no swept input flips the verdict. UNDECIDED = some input flips it; the row names the one to settle first (measure = a fact about the world, decide = a design value nobody has set). Where every input is in calc/INPUTS.md. Holds/breaks in the status is the question's Metric against its threshold; for a 'depends' verdict that is the scenario the Metric line names. Historical questions (including the E*/S* reproductions) are not swept.

Map size is a function of time (Lewis, 26 Oct 2026): sites(t) grows from today's 512 registry hosts (month 0 only; the API's 641-643 counts tools) toward the indexable web (`map.ceiling_sites`, Netcraft active sites July 2026, swept from Common Crawl's 33.9M registered domains to Netcraft's 1.49B hostnames) by the two-sided growth model fitted to prod telemetry (G1: published sites draw agents, agents' learns and paid calls add routes, routes break), or along the old logistic curve (M1). Every map-dependent question reports months 0, 6, 12, 24, 36, 48, 60 and the ceiling. Map value = R(t) x measured rebuild cost per route, shown in both regimes: scripted engine $0.00017 (Fargate; $0.0010 at Browserbase's price) and model-driven $0.126 (sim/rebuild-2026-10-26 in the proof run, spec §39). The S1-S8 and E1-E9 reproductions keep the red team's fixed 2,000 routes by design so they stay byte-identical to the archived runs; the re-run questions use R(t).

2 FIRM breaks, 4 FIRM holds, 4 UNDECIDED of 10 questions swept.

| id | question | verdict at defaults | status | settle first |
|---|---|---|---|---|
| M1 | Map size over time: sites, routes and map value from month 0 to the ceiling | depends on map growth (retention, discovery elasticity and breakage under the two-sided model; speed and shape under the logistic): routes at month 60 span 1,818 to 272,175,200 | UNDECIDED | measure `market.contributors` |
| G1 | Two-sided growth: does the map grow exponentially, how fast, and what bounds it? | breaks at measured couplings: routes double every 43.7 months (months 12-36), against 12.84 for comparable networks; matching them needs month-1 retention near 68% (measured 8%) | UNDECIDED | measure `flywheel.routes_per_contributor_month` |
| Q6 | Cold start as the map grows: who earns what, and does any claim pay its gas? | breaks (from month 7 as the map grows) | UNDECIDED | measure `flywheel.web_zipf_s` |
| P1 | How much of a fake fee does a self-payer get back, by split? | holds | FIRM holds |  |
| P5 | Can the company live on protocol revenue? (team $15k/month) | breaks | FIRM breaks |  |
| P6 | How deep must the pool be for a customer's $1,000 top-up? | holds | FIRM holds |  |
| P7 | Mapper economics: fetches a route needs to cover its upkeep | breaks | FIRM breaks |  |
| P9 | Escrow nobody claims: how much sits there? | depends on the unclaimed-escrow rule (open) | UNDECIDED | measure `market.site_claim_rate` |
| H2 | Spec §47.2 split (55/30/5/5/5): what the serving node's 5% costs contributors, the wash bound and the company | holds | FIRM holds |  |
| D1 | Bounties: does self-dealing, stiffing or a failed route move UNB it shouldn't? | holds | FIRM holds |  |

At defaults, 4 of 10 current questions break and 4 hold; the rest depend.

## Historical questions

These model rules the spec has retired. They run at the values they were built on (calc/historical.toml, calc/retired.py) and are kept as the record of why each rule went; they are not swept and not counted above.

| id | question | verdict (historical values) | retired by |
|---|---|---|---|
| R1 | Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| R2 | Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map | holds over months 0-60 (scripted rebuild, per-seat fee least): worst cost / prize 114x | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| G2 | Per-seat fee as the map grows: attack cost / prize from month 0 to the ceiling, both regimes | holds at every map size: lowest attack cost / prize 1.5x over months 0-1,199 and the ceiling, both regimes, measured and comparable growth (per-seat fee least) | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the per-seat fee priced seat reads) |
| Q1 | Does a native token secure anything a USDC bond does not? | breaks | spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q2 | 'A token creates value out of nothing': how much can issuance fund before revenue? | depends on paid demand arriving by month 20 | R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar (issuance is a counterfactual) |
| Q3 | Can locked, issued starter grants secure early routes? | breaks | spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB; R9.23 removed the deposit |
| Q4 | Bond = k x trailing 30-day UNB earnings, all in UNB | depends on contributors not repricing (they will) | spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| Q5 | 'If they attack, it gets harder as they drive UNB up' | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| Q7 | USDC settlement plus a contribution ledger and a token trigger, vs UNB now | holds | spec §70.1 item 1 (31 Oct 2026): the token is live on Arc mainnet, so a USDC-first launch with a token trigger is moot |
| S0 | Do the red team's S1-S8 numbers reproduce? | holds | reproduction of the archived Draft 50 red team, kept byte-identical |
| S1 | Cold start, re-run at Draft 51's illustrative fee | depends on agents accepting a 100x higher fee (A10) | reproduction of the archived Draft 50 red team, kept byte-identical; spec §77 (1 Nov 2026): the client suggests no price, the cold start at today's rules is Q6 |
| S2 | Key-share seat capture under Draft 51 (seat needs a payer record) | breaks | reproduction of the archived Draft 50 red team, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| S3 | Treasury unlock: faked milestone vs Draft 51 time vesting | holds | reproduction of the archived Draft 50 red team, kept byte-identical; spec §68 (R9.12): the team and treasury lines unlock by 3- and 6-month locks |
| S4 | Bounties and treasury match (Draft 50; retired by spec §80, see D1) | breaks (retired design) | reproduction of the archived Draft 50 red team, kept byte-identical; spec §80 retired the Draft 50 bounty and match (D1 checks the current bounty) |
| S5 | Free-riding by fail-marking under the earned refund right | breaks | reproduction of the archived Draft 50 red team, kept byte-identical; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right |
| S6 | UNB falls 80%: pledge re-trigger under Draft 51 | breaks | reproduction of the archived Draft 50 red team, kept byte-identical; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| S6b | Unbonding sell wall, after a crash and after a pump | breaks | reproduction of the archived Draft 50 red team, kept byte-identical; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| S7 | Sell pressure from 100M UNB vesting over 6-12 months (Draft 51 sizes) | depends on paid demand above ~$10k/month | reproduction of the archived Draft 50 red team, kept byte-identical; spec §68 (R9.3, R9.12) replaced the Draft 51 allocation and vesting |
| S8 | Listing priority race under Draft 51 | holds | reproduction of the archived Draft 50 red team, kept byte-identical; listing order is set by the first root posted (R2.19, R2.20) |
| E0 | Do E1-E9 reproduce? | holds | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical |
| E1 | Selection and breakage under Draft 51 (exploration only on gaps, verified complaints) | holds | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; ranking is spec §47.1 and §61 (R5.x) |
| E3 | Fake failures to sink a competitor, under Draft 51 | breaks | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §78 (1 Nov 2026): no ratings |
| E4 | Payers marking uses failed, under the earned refund right | breaks | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right |
| E5 | Withholding holders under Draft 51 (moved off the ring) | holds | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| E6 | Holding economics by split | holds | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the 5% is the serving share, R4.3) |
| E7 | Trial-credit farming with the $5 deposit | breaks | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB |
| E9 | Review farm price at Draft 51's fee | breaks (paper understates by up to 2x) | reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §78 (1 Nov 2026): no ratings |
| P2 | Is the UNB locked by pledges material against the float? | breaks at launch | spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| P3 | Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes | breaks | spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| P4 | Is the rewards reserve big enough, and is selling it 'a small sale'? | breaks | spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB; R9.14: the reserve sells nothing for gas |
| P8 | Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80% | holds | spec §41 (27 Oct 2026; R0.6): payments are in USDC, so no fee is quoted in UNB |
| P10 | Token research trigger: when would $25k/month from 25 outside payers arrive? | breaks | spec §70.1 item 1 (31 Oct 2026): the token is live, so the token-research trigger is moot |
| P11 | Partner allocation (0.5% of supply) value | holds | spec §68 (R9.3): the genesis allocation has no partner line; spec §73 retired partner bonds (R9.24) |
| P12 | Knob sweeps and price-path sims of 22-24 Oct | depends on porting formal/knobs (not done) | the 22-24 Oct knob sweeps were never ported and describe Draft 51 knobs |
| N1 | Self-paid records satisfy every 'record' boundary | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right |
| N2 | Splits without a holder share make failed lines free and leave keys unheld | holds | spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right (a failed line within the cap pays nobody, R4.22); spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| N3 | Dump-then-buy: when does a borrowed dump make seat bonds free? | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero |
| N4 | TWAP manipulation of dollar anchors | breaks | R0.6 and R6.2 (spec §48.1, §85): no rule reads a price feed or a time-weighted price |
| Q8 | pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes | breaks at $50,000 of seat stake; depends on honest seat stake >= $84,491 | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q9 | Map-copy value as the map grows, and the seat stake that makes copying it unprofitable | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q10 | Rented stake: lending market and liquid staking | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §89 (4 Nov 2026): no delegation, so no liquid-staking wrapper |
| Q11 | Insider capture: treasury, reserve and LP staking seats | breaks without the insider ban | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q12 | Withholding under an inactivity leak vs Draft 51 benching | holds (bench + leak) | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q13 | Slow accumulation and dump-then-stake against pos_seats | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| Q14 | Start small: security over 24 months when seat stake is only earned UNB | depends on agents: first month 1,000: 1, 10,000: 1, 100,000: 1 | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| X1 | Exit loss, not purchase cost, as the seat KPI | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| X2 | Slow accumulation premium | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats |
| X3 | Issuance wash by role set | breaks | R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| X4 | Grant farming: G x P(vest) - entry cost | breaks | spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB |
| F1 | The race: does seat stake grow as fast as the map value? | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| F2 | Weak point: early, hype peak or mature? | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| F3 | Crash: an 80% fall at the worst point, does the flywheel stall or recover? | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| F4 | Stalled flywheel (Helium case): contributors come, paid demand does not | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| F5 | Speed and price multiple needed for CoC/PfC >= 1.5 after month 12 | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| F6 | Which single lever moves CoC/PfC most? | holds | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar |
| H1 | Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)? | breaks | spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the 5% is the serving share, R4.3; H2 checks it) |
| B1 | Proposal 2: capacity scaled by the bond's current dollar value | breaks | spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero; R6.12: capacity never reads stake |

## Missed-anything pass

Sections (a), (c) and (d) compare old drafts (Draft 50 to 58) and the rules the spec has since retired; they are the record of what those runs found, not findings about the current protocol. (b) and the sweep run over the current questions only.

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
| Q6 Cold start as the map grows: who earns what, and does any claim pay its gas? | `fees.fee_usd` | 0.01 | 0.03911 | above | 1e-05 to 0.05 |
| Q6 Cold start as the map grows: who earns what, and does any claim pay its gas? | `market.agents` | 1000 | 2,760 | above | 100 to 1e+06 |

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
| Q6 Cold start as the map grows: who earns what, and does any claim pay its gas? | breaks | 12 of 48 | fees.fee_usd | fees.split=55/30/5/5/5, fees.fee_usd=0.05, pool.depth_usd=10000 |
| P1 How much of a fake fee does a self-payer get back, by split? | holds | 24 of 48 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |
| H2 Spec §47.2 split (55/30/5/5/5): what the serving node's 5% costs contributors, the wash bound and the company | holds | 24 of 48 | fees.split | fees.split=60/30/10, fees.fee_usd=0.0001, pool.depth_usd=10000 |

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

## Map size over time: sites(t) toward the indexable web, M1

### M1. Map size over time: sites, routes and map value from month 0 to the ceiling

**Question.** How big is the map at months 0, 6, 12, 24, 36, 48, 60 and at the ceiling (the indexable web), and what is it worth to a copier in each rebuild regime? Contributors are paid from fees only: nothing is released per paid dollar (R9.1, R9.14).

**Assumptions.**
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
- Ceiling = the indexable web, `map.ceiling_sites`: Netcraft active sites July 2026 (about 216.7M, derived from its active-sites table: Cloudflare 50,838,387 = 23.46%), swept from Common Crawl CC-MAIN-2026-21's 33.9M registered domains to Netcraft's 1,494,915,628 answering hostnames; Verisign DNIB Q2 2026 counts 401.6M registered domains.
- Month 0 = 512 registry hosts passing checks with 1.256 tools each (prod, 26 Oct 2026). GET unbrowse.ai/api/v1/sites' total (641-643) counts tools, not sites.
- Default growth (`map.growth` = network): G1's two-sided model at couplings measured in prod; its swept inputs (discovery elasticity, route breakage, agent market) and the old logistic curves (K / (1 + Q e^(-r t))^(1/shape), half the ceiling at `map.midpoint_months`) are compared below.
- Contributors are paid from fees only (`flywheel.release_rule` = none, R9.1 and R9.14); routes per seat position are gone with the seats (spec §51).
- Rebuild cost per route measured on 35 live sites on 26 Oct 2026: scripted engine $0.00017 (Fargate price; $0.0010 at Browserbase's price), a model driving $0.126 (median of 26 cold tasks).

**Metric.** routes at month 60. **Pass threshold:** none (sizes the map for every other question).

**Result.** The map grows; 512 hosts is month 0 only. Under the default (network, the two-sided model fitted to prod telemetry, G1) routes go 643 -> 2,716 -> 4,261 -> 5,703 -> 6,234 -> 6,609 -> 6,937 at months 0 / 6 / 12 / 24 / 36 / 48 / 60, and 272,175,200 at the ceiling (216,700,000 sites, Netcraft active sites), which the measured loop never reaches (month 1,199: 9,899). Across the network model's swept couplings, routes at month 60 span 1,818 to 54,692; the old logistic curves give 2,202 to 272,175,200 (the old default, half the web in month 120: 417,722). The map's rebuild value follows R(t): $1.18 scripted / $874.06 model-driven at month 60 and $46,270 / $34,294,075 at the ceiling.

| number | value |
|---|---|
| routes, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | 643 / 2,716 / 4,261 / 5,703 / 6,234 / 6,609 / 6,937 / 272,175,200 |
| map value scripted, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | $0.11 / $0.46 / $0.72 / $0.97 / $1.06 / $1.12 / $1.18 / $46,270 |
| map value model-driven, month 0 / month 6 / month 12 / month 24 / month 36 / month 48 / month 60 / ceiling | $81.03 / $342.18 / $536.86 / $718.61 / $785.49 / $832.69 / $874.06 / $34,294,075 |
| routes at month 60, two-sided model's swept couplings | 1,818 to 54,692 |
| routes at month 60, every compared path | 1,818 to 272,175,200 |
| ceiling (sites) | 216,700,000 (sweep 33,900,000 to 1,494,915,628) |

| when | sites | routes R | map value, scripted ($0.00017) | scripted at Browserbase price ($0.0010) | map value, model-driven ($0.126) |
|---|---|---|---|---|---|
| month 0 | 512 | 643 | $0.11 | $0.64 | $81.03 |
| month 6 | 2,162 | 2,716 | $0.46 | $2.72 | $342.18 |
| month 12 | 3,392 | 4,261 | $0.72 | $4.26 | $536.86 |
| month 24 | 4,541 | 5,703 | $0.97 | $5.70 | $718.61 |
| month 36 | 4,963 | 6,234 | $1.06 | $6.23 | $785.49 |
| month 48 | 5,262 | 6,609 | $1.12 | $6.61 | $832.69 |
| month 60 | 5,523 | 6,937 | $1.18 | $6.94 | $874.06 |
| ceiling | 216,700,000 | 272,175,200 | $46,270 | $272,175 | $34,294,075 |

| growth | sites, month 0 | sites, month 6 | sites, month 12 | sites, month 24 | sites, month 36 | sites, month 48 | sites, month 60 | sites, month 1,199 |
|---|---|---|---|---|---|---|---|---|
| two-sided, measured couplings | 512 | 2,162 | 3,392 | 4,541 | 4,963 | 5,262 | 5,523 | 7,882 |
| two-sided, comparables' growth rate | 512 | 2,379 | 4,377 | 9,021 | 15,979 | 26,840 | 43,545 | 2,398,168 |
| two-sided, discovery elasticity 0.3 | 512 | 1,945 | 2,133 | 2,226 | 1,960 | 1,736 | 1,593 | 1,546 |
| two-sided, breakage 1% / month | 512 | 2,162 | 3,397 | 5,469 | 7,756 | 10,701 | 14,549 | 23,818,430 |
| two-sided, breakage 20% / month | 512 | 2,162 | 3,373 | 2,793 | 1,994 | 1,620 | 1,447 | 1,286 |
| two-sided, ceiling 33.9M | 512 | 2,163 | 3,402 | 4,639 | 5,189 | 5,617 | 6,004 | 10,003 |
| two-sided, ceiling 1.49B | 512 | 2,162 | 3,385 | 4,459 | 4,774 | 4,964 | 5,124 | 6,410 |
| logistic, half the web in month 24, shape 0.2 | 512 | 63,443 | 2,992,420 | 108,350,000 | 199,851,326 | 214,769,718 | 216,487,136 | 216,700,000 |
| logistic, half the web in month 24, shape 1 | 512 | 13,058 | 332,581 | 108,350,000 | 216,367,419 | 216,699,488 | 216,699,999 | 216,700,000 |
| logistic, half the web in month 24, shape 3 | 512 | 11,104 | 240,832 | 108,350,000 | 216,699,995 | 216,700,000 | 216,700,000 | 216,700,000 |
| logistic, half the web in month 120, shape 0.2 | 512 | 1,410 | 3,804 | 25,637 | 151,068 | 747,544 | 2,992,420 | 216,700,000 |
| logistic, half the web in month 120, shape 1 | 512 | 979 | 1,870 | 6,832 | 24,957 | 91,143 | 332,581 | 216,700,000 |
| logistic, half the web in month 120, shape 3 | 512 | 947 | 1,753 | 6,001 | 20,546 | 70,344 | 240,832 | 216,700,000 |
| logistic, half the web in month 600, shape 0.2 | 512 | 628 | 769 | 1,153 | 1,723 | 2,565 | 3,804 | 214,755,525 |
| logistic, half the web in month 600, shape 1 | 512 | 583 | 663 | 860 | 1,114 | 1,443 | 1,870 | 216,699,477 |
| logistic, half the web in month 600, shape 3 | 512 | 579 | 655 | 838 | 1,071 | 1,370 | 1,753 | 216,700,000 |

**Verdict at defaults: depends on map growth (retention, discovery elasticity and breakage under the two-sided model; speed and shape under the logistic): routes at month 60 span 1,818 to 272,175,200.**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.contributors`, `mapvalue.regime`, `map.sites0`, `map.routes_per_site`, `map.ceiling_sites`, `map.growth` ....

Unmeasured inputs it reads (77 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.

Settle it first: measure `market.contributors`.
Source: Lewis 26 Oct 2026; prod telemetry; netcraft.com, commoncrawl.org, Verisign DNIB; sim/rebuild-2026-10-26

## Two-sided growth fitted to prod telemetry (G1)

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
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Each month: published sites draw new agents through discovery (AI assistants, search and GitHub index the site pages; inflow a0 x ((1 - phi) + phi x (S / S0)^eta), Bass's innovation term), agents bring agents (word of mouth q, Bass's imitation term) and churn; agents call, calls on uncovered sites become learns and a share of learns is published (more sites, the supply side fed by the demand side); calls on covered routes pay the fee; the fee split pays contributors (no UNB is released per paid dollar, R9.1 and R9.14), who add routes down to the demand rank where a route's paid use over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes break. Coverage of demand is the Zipf mass of the covered sites. Both cross-side effects (Rochet-Tirole 2003; Parker-Van Alstyne 2005) compound, so growth is exponential while the loop's gain beats breakage, then bends toward the agent market, breakage and the indexable web.
- Measured couplings (prod admin telemetry, people only, 26 Oct 2026, calc/data/telemetry-2026-10-26.json): MAU, activations a month, cohort churn, word of mouth, discovery share, learns per person, share rate, route coverage of calls, calls per person; registry hosts and tools per host. Swept, not measured: discovery elasticity eta (0.3-1), route breakage (1-20%/month), agent market, contributor capacity and pay response, Zipf exponent of demand.
- No registry time series exists: tool `version` is the engine build stamp, not a creation date, so the early rate is fitted from flows (inflow, churn, learns, shares), not from a count over time.
- Payments are off in the beta (0 paying people); paid use is calls x coverage x quality x fee at the Annex B fee, the use that would be paid once checkout is on.

**Metric.** doubling time of routes between months 12 and 36 (months). **Pass threshold:** <= 12.84 (median early doubling of 6 comparable networks, calc/growth.py).

**Result.** Not at today's retention. Each month: published sites draw new agents through discovery (AI assistants, search and GitHub index the site pages; inflow a0 x ((1 - phi) + phi x (S / S0)^eta), Bass's innovation term), agents bring agents (word of mouth q, Bass's imitation term) and churn; agents call, calls on uncovered sites become learns and a share of learns is published (more sites, the supply side fed by the demand side); calls on covered routes pay the fee; the fee split pays contributors (no UNB is released per paid dollar, R9.1 and R9.14), who add routes down to the demand rank where a route's paid use over the payback period covers its learn, gas and upkeep, at most their capacity; unmaintained routes break. Coverage of demand is the Zipf mass of the covered sites. Both cross-side effects (Rochet-Tirole 2003; Parker-Van Alstyne 2005) compound, so growth is exponential while the loop's gain beats breakage, then bends toward the agent market, breakage and the indexable web. Fitted to prod telemetry the loop doubles the map every 24.1 months near month 0 (range 8.3 to 42.2 months over every corner of the measured spreads of `growth.inflow_month`, `growth.churn_month`, `growth.referral_month`, `growth.discovery_share`, `growth.learns_agent_month`, `growth.share_rate`); routes go 643 -> 2,716 -> 4,261 -> 5,703 -> 6,937 at months 0 / 6 / 12 / 24 / 60 and double every 43.7 months over months 12-36. Months 0-6 are contributors filling the gap to the depth paid use pays for, not compounding. The loop's gain (2.9% a month) is about the same as breakage of unmaintained routes (3.5% a month at month 60), so the map stalls near 9,899 routes (month 1199), 0.0036% of the indexable web. Comparable networks doubled every 12.8 months early (median of 6, 5.8 to 22.3) and slowed with age. The input that decides it is churn: 92% of a cohort is gone a month in (8% month-1 retention); at churn 0.32 (68% month-1 retention) the map doubles at the comparables' rate, reaches 54,692 routes at month 60 and 3,012,099 at its peak, bounded by the 1M agent market and breakage, still far below the ceiling. Daily active people grew faster, doubling every 0.83 months (95% CI 0.58 to 1.50, 14 days to 26 Oct), but new sign-ups fell 13.7% week on week: a launch ramp, not yet a loop.

| number | value |
|---|---|
| loop doubling near month 0 (measured couplings) | 24.1 months |
| loop doubling over the measured spreads | 8.3 to 42.2 months |
| routes doubling, months 12-36 / 12-24 / 24-36 | 43.7 / 28.5 / 93.5 months |
| routes month 0 / 6 / 12 / 24 / 36 / 48 / 60 | 643 / 2,716 / 4,261 / 5,703 / 6,234 / 6,609 / 6,937 |
| peak routes and month (to month 1,199) | 9,899 at month 1199 |
| comparables' early doubling, median (range) | 12.84 (5.8 to 22.3) months |
| monthly churn that matches the comparables | 0.319 |
| routes at month 60 / peak at that churn | 54,692 / 3,012,099 |
| daily active people, doubling (95% CI) | 0.83 months (0.58 to 1.50), 14 days |
| loop gain vs breakage at month 60 | 2.9% vs 3.5% a month |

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
| measured couplings | 6 | 2,162 | 2,716 | 337 | $35.54 | 20.3% | 75 | 204 | 0 |
| measured couplings | 12 | 3,392 | 4,261 | 544 | $58.26 | 22.3% | 122 | 119 | 32 |
| measured couplings | 24 | 4,541 | 5,703 | 753 | $64.32 | 23.6% | 168 | 64 | 173 |
| measured couplings | 36 | 4,963 | 6,234 | 825 | $68.58 | 23.9% | 185 | 57 | 208 |
| measured couplings | 48 | 5,262 | 6,609 | 874 | $72.59 | 24.2% | 195 | 58 | 225 |
| measured couplings | 60 | 5,523 | 6,937 | 917 | $76.29 | 24.4% | 205 | 60 | 239 |
| measured couplings | 120 | 6,501 | 8,165 | 1,076 | $90.34 | 25.1% | 240 | 67 | 292 |
| measured couplings | 240 | 7,424 | 9,324 | 1,226 | $103.80 | 25.7% | 274 | 73 | 342 |
| measured couplings | 1199 | 7,882 | 9,899 | 1,301 | $110.55 | 26.0% | 291 | 77 | 367 |
| comparable rate (churn 0.32) | 0 | 512 | 643 | 240 | $7.24 | 5.8% | 54 | 380 | 0 |
| comparable rate (churn 0.32) | 6 | 2,379 | 2,988 | 794 | $85.48 | 20.7% | 177 | 208 | 0 |
| comparable rate (churn 0.32) | 12 | 4,377 | 5,497 | 1,657 | $175.48 | 23.4% | 370 | 137 | 71 |
| comparable rate (churn 0.32) | 24 | 9,021 | 11,330 | 3,730 | $345.65 | 26.6% | 834 | 129 | 373 |
| comparable rate (churn 0.32) | 36 | 15,979 | 20,070 | 6,671 | $634.15 | 29.1% | 1,491 | 178 | 748 |
| comparable rate (churn 0.32) | 48 | 26,840 | 33,711 | 11,222 | $1,113 | 31.6% | 2,508 | 255 | 1,334 |
| comparable rate (churn 0.32) | 60 | 43,545 | 54,692 | 18,174 | $1,889 | 33.9% | 4,061 | 364 | 2,248 |
| comparable rate (churn 0.32) | 120 | 337,693 | 424,142 | 129,155 | $17,040 | 45.1% | 28,823 | 2,067 | 18,587 |
| comparable rate (churn 0.32) | 240 | 1,961,900 | 2,464,146 | 477,613 | $79,424 | 56.8% | 105,785 | 12,306 | 107,653 |
| comparable rate (churn 0.32) | 1199 | 2,398,168 | 3,012,099 | 529,076 | $90,135 | 58.2% | 116,945 | 14,853 | 131,798 |

| scenario | loop doubling near month 0 (months) | doubling, months 12-36 | routes month 60 | peak routes (to month 1,199) | routes month 1,199 | share of the ceiling at month 1,199 |
|---|---|---|---|---|---|---|
| measured (defaults) | 24.1 | 43.7 | 6,937 | 9,899 | 9,899 | 0.004% |
| churn 0.60 (month-1 retention 40%) | 15.6 | 24.3 | 13,795 | 488,103 | 488,103 | 0.179% |
| churn 0.32 (comparables' median) | 8.1 | 12.8 | 54,692 | 3,012,099 | 3,012,099 | 1.107% |
| churn 0.20 | 5.0 | 9.3 | 167,545 | 4,032,305 | 4,032,305 | 1.482% |
| discovery elasticity 0.3 (n log n-like) | 80.4 | no growth | 2,001 | 2,855 | 1,941 | 0.001% |
| route breakage 1% / month | 24.1 | 20.2 | 18,273 | 30,166,032 | 29,915,948 | 10.991% |
| route breakage 20% / month | 24.1 | no growth | 1,818 | 4,398 | 1,615 | 0.001% |
| agent market 10M | 24.1 | 43.7 | 6,944 | 9,944 | 9,944 | 0.004% |
| ceiling 33.9M sites (Common Crawl) | 24.1 | 39.4 | 7,541 | 12,564 | 12,564 | 0.030% |
| churn 0.20, breakage 1%, market 10M | 5.0 | 7.5 | 440,949 | 128,449,371 | 128,449,371 | 47.194% |
| old logistic curve, half the web in month 24 | - | 2.6 | 272,175,199 | 272,175,200 | 272,175,200 | 100.000% |
| old logistic curve, half the web in month 120 | - | 6.4 | 417,722 | 272,175,200 | 272,175,200 | 100.000% |
| old logistic curve, half the web in month 600 | - | 32.1 | 2,349 | 272,174,543 | 272,174,543 | 100.000% |

**Verdict at defaults: breaks at measured couplings: routes double every 43.7 months (months 12-36), against 12.84 for comparable networks; matching them needs month-1 retention near 68% (measured 8%).**

**Status: UNDECIDED.** `flywheel.routes_per_contributor_month` (unmeasured, default 20, measure): breaks below 418, holds above.

Unmeasured inputs it reads (77 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `map.ceiling_sites`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`.

Settle it first: measure `flywheel.routes_per_contributor_month`.
Source: Lewis 26 Oct 2026; prod telemetry; Bass 1969; Rochet-Tirole 2003; Parker-Van Alstyne 2005; Briscoe-Odlyzko-Tilly 2006; comparables in calc/growth.py

## Two-sided growth fitted to prod telemetry (G1) and the per-seat fee as the map grows (G2) (historical)

### G2. Per-seat fee as the map grows: attack cost / prize from month 0 to the ceiling, both regimes

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the per-seat fee priced seat reads). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis 26 Oct 2026; notes/design-variables.md §6.1 and formal/UnbDesign.lean (design-variables branch)

## Cold start under the current rules (Q6)

### Q6. Cold start as the map grows: who earns what, and does any claim pay its gas?

**Question.** 1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01, on the map at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at the ceiling: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.

**Assumptions.**
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `market.contributors` = 20 (assumption: founder plus ~19 early contributors)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.server_nodes` = 50 (assumption: nodes sharing the serving share (fees.server, R4.3, R7.6); often the contributor's own node)
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf over R(t) routes, so the same demand spreads thinner as the map grows.
- The founder holds `founder_share` of the traffic; the other contributors split the rest equally.

**Metric.** share of routes whose monthly contributor income pays one claim (default agents and fee), on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** At the pilot (1,000 agents, $0.01 a fetch) the whole network takes $200.00 a month whatever the map's size: the founder $110.00, each other contributor $0.00, each serving node $0.20. On the month-0 map (643 routes) 100% of routes earn enough in a month to pay one $0.006 claim; on the month-60 map (6,937 routes, same demand) 19.9%: the same paid fetches spread over more routes. The map is not fixed: sites(t) grows from today's 512 registry hosts (month 0 only) toward the indexable web (216,700,000 sites, sourced range 33.9M to 1.49B) by the two-sided growth model fitted to prod telemetry (G1), or along the old logistic curve (`map.growth`). Routes R(t) = sites(t) x 1.256 routes per site (measured 1.137-1.59). At $0.0001 almost no route pays gas until 100,000 agents. Nobody but the founder earns a wage at any size tested below 100,000 agents at $0.01.

| number | value |
|---|---|
| network $/month | $200.00 |
| routes paying gas, month 0 | 100% |
| routes paying gas, month 60 | 19.9% |

| agents | fee | network $/mo | founder | each other contributor | each serving node | all sites (escrow) | top route, contributor | routes whose claim pays gas, month 0 | sites whose claim pays gas, month 0 |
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

| agents (fee $0.01) | routes paying gas, month 0 (643 routes) | routes paying gas, month 6 (2,716 routes) | routes paying gas, month 12 (4,261 routes) | routes paying gas, month 24 (5,703 routes) | routes paying gas, month 36 (6,234 routes) | routes paying gas, month 48 (6,609 routes) | routes paying gas, month 60 (6,937 routes) | routes paying gas, ceiling (272,175,200 routes) |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 100.0% | 53.8% | 33.3% | 24.4% | 22.2% | 20.9% | 19.9% | 0.0% |
| 10,000 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |
| 100,000 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |

**Verdict at defaults: breaks (from month 7 as the map grows).**

**Status: UNDECIDED.** `flywheel.calls_full` (measured, default 58, measure): holds below 22.3, breaks above; `flywheel.payback_months` (unmeasured, default 6, measure): holds below 2.29, breaks above; `flywheel.web_zipf_s` (unmeasured, default 0.9, measure): holds below 0.805, breaks above; `growth.discovery_elasticity` (unmeasured, default 1, measure): holds below 0.323, breaks above; `mapvalue.regime` (unmeasured, default scripted, measure): holds at model; `market.agents` (unmeasured, default 1,000, measure): breaks below 2,760, holds above; `market.routes_per_agent_month` (unmeasured, default 20, measure): breaks below 56, holds above; `market.zipf_s` (unmeasured, default 1.1, measure): holds below 0.83, breaks above.

Unmeasured inputs it reads (77 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.agents`, `market.contributors`, `market.routes_per_agent_month`, `market.zipf_s`.

Settle it first: measure `flywheel.web_zipf_s`.
Source: chat 26 Oct

## Lewis's questions, 26 Oct (historical)

### Q1. Does a native token secure anything a USDC bond does not?

**Historical.** retired by spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
Source: chat 26 Oct

### Q2. 'A token creates value out of nothing': how much can issuance fund before revenue?

**Historical.** retired by R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar (issuance is a counterfactual). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** With issuance, how many dollars can earners be paid before paid demand exists, and how long until paid demand must arrive before holders' selling outruns it? Helium-style failure vs success.

**Assumptions.**
- `issuance.monthly0_unb` = 10000000 (assumption: 1% of supply a month at start (alternative schedule only))
- `issuance.decay` = 0.95 (assumption: monthly decay (alternative schedule only))
- `issuance.cap_unb` = 200000000 (assumption: 20% of supply (alternative schedule only))
- `issuance.seller_share` = 0.8 (assumption: earners sell 80% of issuance)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.unit` = usdc (R0.6 and R9.27 (spec §41, 27 Oct 2026): prices and payments in USDC; the protocol swaps through the pool only stake top-ups, the withheld share of claims and the burn share (alternatives unb, usd_quoted are history))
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
Source: chat 26 Oct

### Q3. Can locked, issued starter grants secure early routes?

**Historical.** retired by spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB; R9.23 removed the deposit. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Locked starter grants as day-1 bonds: attack cost and gain on never-paid routes, and grant farming by Sybils with and without a record requirement.

**Assumptions.**
- `attack.never_paid_gain_usd` = 20 (assumption: what fraud on a never-paid route is worth to its author)
- `attack.p_detect` = 0.5 (assumption: chance fraud is proven and the bond burned)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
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
Source: chat 26 Oct

### Q4. Bond = k x trailing 30-day UNB earnings, all in UNB

**Historical.** retired by spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Does a bond sized in UNB from trailing UNB earnings keep attack cost/gain above 1 across price paths, remove the S6 re-trigger, and lock more UNB in a crash when buyers are quoted in USD?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `bond.withheld_share` = 0.5 (protocol bond.withheld_share, R6.9 (spec §38.3, §85): 50% of every USDC claim of a listing wallet is withheld, swapped for UNB through the pool and staked on the claim's routes; no target, no cap)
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
Source: chat 26 Oct

### Q5. 'If they attack, it gets harder as they drive UNB up'

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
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
Source: chat 26 Oct

### Q7. USDC settlement plus a contribution ledger and a token trigger, vs UNB now

**Historical.** retired by spec §70.1 item 1 (31 Oct 2026): the token is live on Arc mainnet, so a USDC-first launch with a token trigger is moot. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Settle in USDC, keep a contribution ledger, and launch the token only after $25k/month from 25 outside payers for 3 months; vs UNB now. Buyer dollar-cost volatility, earner pay after -80%, company revenue, trigger date.

**Assumptions.**
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- Price paths: 200 seeded random walks with `vol_month` monthly volatility.
- Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case.

**Metric.** earner pay over 60 days after -80%, UNB now, as share of before. **Pass threshold:** < 80% (USDC wins: UNB now cannot match it).

**Result.** USDC wins on both user-facing numbers. Buyers' dollar cost per fetch varies by 64% (p90) with UNB-quoted fees and 0 in USDC; earners keep 41% of their pay in the 60 days after an 80% fall under UNB now vs 100% in USDC. UNB now earns the company only the pool fee ($4,850/mo at $25,000/mo paid); USDC earns $1,350/mo under split 55/30/5/5/5. From $200.00/mo growing 25%/mo the trigger is met in month 30.

| number | value |
|---|---|
| trigger month | 30 |
| earner pay after -80%, UNB now | 41% |

| design | buyer $ cost per fetch, p90 deviation | earner pay, 60 days after -80% | company protocol revenue at $25,000/mo paid |
|---|---|---|---|
| UNB now, UNB-quoted | 64.4% | 41% | $4,850/mo |
| UNB now, USD-quoted auto-swap | 4.0% | 60% | $4,850/mo |
| USDC + ledger | 0.0% | 100% | $1,350/mo |

**Verdict at defaults: holds.**
Source: chat 26 Oct

## Bounties as stakes, spec §80, §84, §88, §90 (D1)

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

Unmeasured inputs it reads (77 swept): none.
Source: spec §80 (notes/unb-spec.md), protocol/spec/08-bounties.md R8.5, R8.9, R8.26 to R8.30; formal/UnbEconomy.lean §12

## Red team S1-S8, reproduced and re-run (historical)

### S0. Do the red team's S1-S8 numbers reproduce?

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.

**Metric.** lines that differ. **Pass threshold:** 0.

**Result.** 117 lines recomputed, 0 differ from the recorded output (S2 uses the same seed 2026 and the same ring sampler; the rest are closed forms).

**Verdict at defaults: holds.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S1. Cold start, re-run at Draft 51's illustrative fee

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §77 (1 Nov 2026): the client suggests no price, the cold start at today's rules is Q6. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** What does the network pay at pilot size now that the illustrative fee is $0.01 (Draft 50: $0.0001)?

**Assumptions.**
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** network $/month at the pilot. **Pass threshold:** no threshold in the paper; Draft 51 answers it with the hosted browser as the outer layer.

**Result.** $2.00/month at $0.0001 becomes $200.00/month at $0.01: 100x, still not a wage for anyone but the founder. The fee change is a number in a paper, not demand: the same agents pay 100x more only if they still choose the route over the browser (A10). The retired $100k/month milestone would need 500,000 agents.

**Verdict at defaults: depends on agents accepting a 100x higher fee (A10).**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S2. Key-share seat capture under Draft 51 (seat needs a payer record)

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** With ring positions fixed at H(agentId) and a payer record per seat, what does taking 3 of 5 seats on most routes cost?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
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
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S3. Treasury unlock: faked milestone vs Draft 51 time vesting

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §68 (R9.12): the team and treasury lines unlock by 3- and 6-month locks. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Can insiders still move the treasury's unlock by paying themselves?

**Assumptions.**
- `treasury.cliff_months` = 3 (spec §68 (29 Oct 2026): team and treasury tranche 1 unlock at month 3, tranche 2 at month 6; modelled as nothing before month 3 then linear to month 6 (exact from month 6; at months 3-5 between the step schedule's 130M and 230M))
- `treasury.linear_months` = 3 (spec §68 (29 Oct 2026): see treasury.cliff_months)
- `supply.treasury_share` = 0.23 (protocol allocation.team + treasury_1 + treasury_2, R9.3 and R9.12 (spec §68, 29 Oct 2026): Unbrowse's own locked lines, team 8% (locked 3 months) + treasury 5% (locked 3 months) + 10% (locked 6 months); modelled with treasury.cliff_months and linear_months)
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)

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
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; Lean vest_ignores_volume (A24)

### S4. Bounties and treasury match (Draft 50; retired by spec §80, see D1)

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §80 retired the Draft 50 bounty and match (D1 checks the current bounty). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** attacker gain / cost, 100 bounties with $5 caps. **Pass threshold:** < 1.

**Result.** Yes, unchanged: 100 matched bounties with $5 caps cost $3.30 in gas and pay $500; the funder can still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 removed bounties from the rules; spec §80 (2 Nov 2026) replaced them with bounty stakes that pay nothing from a reserve or match, so this design is history (D1 checks the bounty rules).

**Verdict at defaults: breaks (retired design).**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S5. Free-riding by fail-marking under the earned refund right

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Fresh ids now pay on fetch. Can a copier still take the map cheaply?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (protocol refund.max_fail_rate, R4.20 (spec §70.1 item 2): rho; failed lines within rho x max(n, N) over refund.window are free, beyond it pay as passed lines (R4.22))
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6. UNB falls 80%: pledge re-trigger under Draft 51

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Draft 51 kept the dollar-anchored scaled pledge. Does an 80% fall still put every entry short?

**Assumptions.**
- `pledge.k_months` = 1.0 (Annex B k = 1)
- `bond.withheld_share` = 0.5 (protocol bond.withheld_share, R6.9 (spec §38.3, §85): 50% of every USDC claim of a listing wallet is withheld, swapped for UNB through the pool and staked on the claim's routes; no target, no cap)
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** contributor liquid pay in the 60 days after -80%, share of before. **Pass threshold:** >= 80%.

**Result.** Yes, unchanged from Draft 50: the requirement jumps 5x in UNB, the entry is short for 60 days and keeps 41% of its dollar pay over the next 60 days.

**Verdict at defaults: breaks.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S6b. Unbonding sell wall, after a crash and after a pump

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Locked pledges release 30 epochs after they fall: what does that do to a thin pool?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))

**Metric.** further price fall from a crash exit wave at default depth. **Pass threshold:** < 25%.

**Result.** After -80% and half the contributors leaving, $70,000 unlocks into a $100,000 pool: a further 65% fall if sold at once. New: after a 5x pump, dollar-anchored pledges need a fifth of the UNB, so $2,800,000 of UNB is released 30 epochs later into a pool about $223,607 deep: a 99% fall if sold. The pledge rule sells the top.

**Verdict at defaults: breaks.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

### S7. Sell pressure from 100M UNB vesting over 6-12 months (Draft 51 sizes)

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; spec §68 (R9.3, R9.12) replaced the Draft 51 allocation and vesting. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Re-run S7 with 6 and 12 month vests (S7 used 9). A stress test of a block size, not a plan.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)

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
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py; no such block is planned

### S8. Listing priority race under Draft 51

**Historical.** retired by reproduction of the archived Draft 50 red team, kept byte-identical; listing order is set by the first root posted (R2.19, R2.20). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?

**Assumptions.**
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))

**Metric.** copier window when the contributor waits for the reserve root. **Pass threshold:** <= 1 hour.

**Result.** Mostly closed: posting its own root costs the contributor $0.006 from its first claim. A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration share outside gaps and no stake demotion, so a copy earns only on price.

**Verdict at defaults: holds.**
Source: archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py

## Market Monte Carlo E1-E9, reproduced and re-run (historical)

### E0. Do E1-E9 reproduce?

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; ranking is spec §47.1 and §61 (R5.x). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Does reputation still pick the best route and drop a broken one within an epoch with eps = 0 outside gaps and failure reports counted only from verified persons?

**Assumptions.**
- 30% of honest payers verified; delta 0.5; six entries 97/93/90/85/75/60%.

**Metric.** hours until a broken popular entry loses 90% of its picks (worst of 12). **Pass threshold:** <= 24 (pilot gate).

**Result.** Yes. 99% of picks go to the best entry (E1 as written: 96%); the broken entry drops in a median 4 h, worst 8 h.

**Verdict at defaults: holds.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E3. Fake failures to sink a competitor, under Draft 51

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §78 (1 Nov 2026): no ratings. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** With verified complaints only, and failed lines paying the holders' 10% (refund right) or the full fee (fresh wallets), what can a rival still gain?

**Assumptions.**
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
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
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E4. Payers marking uses failed, under the earned refund right

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** How many honest payers lose the right, and what can a cheater avoid?

**Assumptions.**
- `refund.max_fail_rate` = 0.25 (protocol refund.max_fail_rate, R4.20 (spec §70.1 item 2): rho; failed lines within rho x max(n, N) over refund.window are free, beyond it pay as passed lines (R4.22))
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))

**Metric.** share of fees a payer with the right can avoid. **Pass threshold:** <= 25% (Lean bound, A23).

**Result.** Fresh wallets get nothing free. Honest payers losing the right: 2.7% at 20 lines, 2.0% at 50, 1.0% at 500. Shading just under 25% avoids 18% (paper: about 17%). Padding with free self-paid lines avoids 95% of what it owes others: the bound holds on its own lines, not on others'.

**Verdict at defaults: breaks.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md; Lean refund_avoidance_bounded

### E5. Withholding holders under Draft 51 (moved off the ring)

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Does stepping withholders off the ring keep routes alive, and what does re-entry cost a seat attacker?

**Assumptions.**
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `seats.evict_max_epochs` = 32 (Annex B withholding holders)

**Metric.** routes dead on day 30, 30% withholding, EVICT rule. **Pass threshold:** 0%.

**Result.** Yes in simulation: the EVICT rows of E5 (the Draft 51 rule) keep 100% of routes alive even with 30% withholding or a targeted 3-of-5. A withholder is out for 1, 2, 4 up to 32 epochs; an attacker re-enters with fresh recorded ids (new random positions) for about $0.14 per 3 seats when records are self-paid, so eviction slows a seat attacker but does not price it out. E5 used true serve rates; the rule uses receipts, which a 3-withholder set does not produce (stated in RESULTS.md).

**Verdict at defaults: holds.**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md (EVICT rows = Draft 51 rule)

### E6. Holding economics by split

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the 5% is the serving share, R4.3). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** With no cost floor, which routes attract holders under each split?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))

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
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E7. Trial-credit farming with the $5 deposit

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

### E9. Review farm price at Draft 51's fee

**Historical.** retired by reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical; spec §78 (1 Nov 2026): no ratings. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)

**Assumptions.**
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))

**Metric.** fees per colluder per day (E9 range). **Pass threshold:** paper says about 30.

**Result.** E9 gives 29 to 58 fees per colluder per day ($0.29 to $0.58 at $0.01): the paper quotes the low end. At v = 30% verified, 10 colluders take half the picks, about 58 fees each.

**Verdict at defaults: breaks (paper understates by up to 2x).**
Source: archive/sim/market_mc.py, archive/sim/RESULTS.md

## Past questions re-run under the current rules

### P1. How much of a fake fee does a self-payer get back, by split?

**Question.** Lewis (16 Oct) argued fake volume loses ~17%. What does each split actually leave a self-payer who owns the route, the site and the serving node?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `fees.unit` = usdc (R0.6 and R9.27 (spec §41, 27 Oct 2026): prices and payments in USDC; the protocol swaps through the pool only stake top-ups, the withheld share of claims and the burn share (alternatives unb, usd_quoted are history))
- `route_pool.entry_share` = 0.7 (protocol route_pool.entry_share (proposed), R6.25 (spec §71.1 item 3): share of a claimed paying line's contributor share paid to the serving entry's wallet; the rest goes to the route's pool, paid to counted stake (all to the entry when no counted stake is on the route))

**Metric.** loss per fake fee, owning route, site and serving node, no other counted stake, current split. **Pass threshold:** >= 10% (the burn and the platform share).

**Result.** Under 55/30/5/5/5 (R4.1) a party that owns the route, the site and the node that served the line loses 10.0% of each fake fee: the burn and the platform share, which it never owns (Lean `wash_never_free`). Payments are USDC and never touch the pool (R0.6, R9.27), so there is no pool round trip; Lewis's 'about 17%' needed a 4.0% pool fee each way, shown in the last column for the historical UNB-quoted units. Under 60/30/10 (Draft 51) owning route, site and holders lost nothing (Lean `wash_own_everything`). Owning the route alone loses 45% under 55/30/5/5/5 (site 30%, server 5%, burn 5%, platform 5%). The table assumes no other wallet has counted stake on the route, so the entry takes the whole contributor share (R6.25); with others' counted stake the route-pool part, 30% of it, goes to them and the self-payer loses 16.5% more (a self-paid line is never a check, R6.27).

| split | self-payer owns | loss per fake fee (USDC) | with a pool round trip (historical units) |
|---|---|---|---|
| 60/30/10 | route only | 40% | 48.0% |
| 60/30/10 | route + server | 30% | 38.0% |
| 60/30/10 | route + site | 10% | 18.0% |
| 60/30/10 | route + site + server | 0% | 8.0% |
| 60/30/5/5 | route only | 40% | 48.0% |
| 60/30/5/5 | route + server | 40% | 48.0% |
| 60/30/5/5 | route + site | 10% | 18.0% |
| 60/30/5/5 | route + site + server | 10% | 18.0% |
| 60/35/5 | route only | 40% | 48.0% |
| 60/35/5 | route + server | 40% | 48.0% |
| 60/35/5 | route + site | 5% | 13.0% |
| 60/35/5 | route + site + server | 5% | 13.0% |
| 55/30/5/5/5 | route only | 45% | 53.0% |
| 55/30/5/5/5 | route + server | 40% | 48.0% |
| 55/30/5/5/5 | route + site | 15% | 23.0% |
| 55/30/5/5/5 | route + site + server | 10% | 18.0% |
| 60/30/5/5+5h | route only | 43% | 50.9% |
| 60/30/5/5+5h | route + server | 38% | 46.1% |
| 60/30/5/5+5h | route + site | 14% | 22.3% |
| 60/30/5/5+5h | route + site + server | 10% | 17.5% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (77 swept): none.
Source: memory-index Unbrowse 798fb3b73449 16 Oct; unbrowse-economy-review-2026-10-22.md C5; Lean wash_* (A16); R4.1, R9.27, R9.30

### P5. Can the company live on protocol revenue? (team $15k/month)

**Question.** Paid volume needed for the company to cover $15k/month from the platform share of fees and the 4% trade tax on the swaps the protocol makes, and from the pool fee if Unbrowse is a liquidity provider.

**Assumptions.**
- `market.team_cost_month` = 15000 (memory 24 Oct: team of 3 (owner-stated))
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `fees.company_flat_fee` = 0.04 (protocol pool.trade_tax (proposed), R9.28a (spec §68.2 item 6, 29 Oct 2026): 4% trade tax on every UNB trade, to Unbrowse (pool.trade_tax_to); owner confirmed 4% on 4 Nov 2026; whether it is the pool fee or on top of it is OPEN (§68.4): calc models it on top)
- `pool.company_lp_share` = 0.0 (share of the pool's fee (pool.fee) that reaches Unbrowse as a liquidity provider. 0: the pool's fee goes to its LPs (R9.28) and Unbrowse adds its own LP only later, when and how large OPEN (protocol pool.own_lp, R9.4); 1 = Unbrowse is the whole pool's LP)
- `bond.withheld_share` = 0.5 (protocol bond.withheld_share, R6.9 (spec §38.3, §85): 50% of every USDC claim of a listing wallet is withheld, swapped for UNB through the pool and staked on the claim's routes; no target, no cap)
- `route_pool.entry_share` = 0.7 (protocol route_pool.entry_share (proposed), R6.25 (spec §71.1 item 3): share of a claimed paying line's contributor share paid to the serving entry's wallet; the rest goes to the route's pool, paid to counted stake (all to the entry when no counted stake is on the route))
- `market.earner_sell_share` = 0.8 (assumption: red team S7)
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.unit` = usdc (R0.6 and R9.27 (spec §41, 27 Oct 2026): prices and payments in USDC; the protocol swaps through the pool only stake top-ups, the withheld share of claims and the burn share (alternatives unb, usd_quoted are history))
- Payments are USDC (R0.6). The protocol swaps through the pool only the burn share, the withheld half of listing wallets' claims and stake top-ups (R9.27); the withheld half is counted on the entry's part of the contributor share (R6.9, R6.25), not on server-share claims or route-pool collections, and top-ups and cash-outs are not counted.
- The trade tax (pool.trade_tax, proposed, R9.28a) is modelled on top of the pool's fee; whether it is the pool's fee or on top is OPEN (§68.4). The pool's fee goes to its LPs (R9.28); Unbrowse's own LP is OPEN (pool.own_lp), so pool.company_lp_share is 0 at the defaults and swept.

**Metric.** paid volume needed with the current split, trade tax and LP share. **Pass threshold:** <= $100k/month to fund the team early.

**Result.** Under 55/30/5/5/5 the company keeps 5.97% of paid volume: the platform's 5% of every detail fee (R4.1), plus the 4% trade tax on the burn share and the withheld half of the entry's claims, which are swapped for UNB (R6.9, R9.27), 0.97%. It needs $251,256/month of paid fees to cover $15,000; at $1M/month paid it keeps $59,700/month. The pool's own 4% fee goes to its liquidity providers (R9.28), not the company, unless Unbrowse adds its own LP (OPEN); as the pool's only LP it would keep 6.94%. Before this re-run the calculator counted the whole pool fee as the company's and swapped only the burn share.

| split | company income | company take of paid $ | paid $/month for $15k |
|---|---|---|---|
| 60/30/10 | platform share only | 0.00% | never |
| 60/30/10 | + 4% trade tax on protocol swaps | 0.84% | $1,785,714 |
| 60/30/10 | + Unbrowse the pool's only LP | 1.68% | $892,857 |
| 60/30/5/5 | platform share only | 5.00% | $300,000 |
| 60/30/5/5 | + 4% trade tax on protocol swaps | 6.04% | $248,344 |
| 60/30/5/5 | + Unbrowse the pool's only LP | 7.08% | $211,864 |
| 60/35/5 | platform share only | 5.00% | $300,000 |
| 60/35/5 | + 4% trade tax on protocol swaps | 5.84% | $256,849 |
| 60/35/5 | + Unbrowse the pool's only LP | 6.68% | $224,551 |
| 55/30/5/5/5 | platform share only | 5.00% | $300,000 |
| 55/30/5/5/5 | + 4% trade tax on protocol swaps | 5.97% | $251,256 |
| 55/30/5/5/5 | + Unbrowse the pool's only LP | 6.94% | $216,138 |
| 60/30/5/5+5h | platform share only | 4.76% | $315,000 |
| 60/30/5/5+5h | + 4% trade tax on protocol swaps | 5.75% | $260,762 |
| 60/30/5/5+5h | + Unbrowse the pool's only LP | 6.74% | $222,458 |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (1 unmeasured input move the number, none the verdict).

Unmeasured inputs it reads (77 swept): `pool.company_lp_share`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct; Annex D 'funding development'; R4.1, R6.9, R6.25, R9.27, R9.28, R9.28a

### P6. How deep must the pool be for a customer's $1,000 top-up?

**Question.** Memory 24 Oct: below about $100k FDV a $1,000 top-up loses more than 2%. Check, and find the depth.

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `fees.unit` = usdc (R0.6 and R9.27 (spec §41, 27 Oct 2026): prices and payments in USDC; the protocol swaps through the pool only stake top-ups, the withheld share of claims and the burn share (alternatives unb, usd_quoted are history))

**Metric.** loss on a $1,000 top-up at default depth. **Pass threshold:** <= 2%.

**Result.** Fees are paid in USDC (R0.6), so a deposit top-up is USDC and loses nothing. Buying $1,000 of UNB through the pool, for a stake top-up (R6.23) or the withheld half of a claim (R6.9), loses 4.9% at $100,000 depth; no depth gets it under 2%, since the pool's own fee is 4.0% (R9.28). At thin liquidity ($5-10k a side) it loses 12.4% to 19.5%.

| pool depth / side | $1,000 UNB buy loss (impact + fee) |
|---|---|
| $10,000 | 12.4% |
| $50,000 | 5.8% |
| $100,000 | 4.9% |
| $500,000 | 4.2% |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (77 swept): none.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P7. Mapper economics: fetches a route needs to cover its upkeep

**Question.** Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.

**Assumptions.**
- `market.upkeep_usd_route_month` = 0.67 (memory 24 Oct mapper economics (the price-path sim assumed it; no drift rate measured, memory 2026-10-24))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `market.agents` = 1000 (Annex E: about 1,000 pilot agents (a plan, not a count))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.zipf_s` = 1.1 (assumption: E6)
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- The mapper keeps the whole contributor share (R4.1): no other wallet has counted stake on its routes, so the route-pool part goes to the entry too (R6.25); with others' counted stake its entry keeps route_pool.entry_share of it and needs proportionally more fetches.

**Metric.** share of routes covering upkeep at pilot demand, on the largest map within 60 months. **Pass threshold:** >= 50%.

**Result.** 122 paid fetches per route per month (memory said about 112). At pilot demand 3.4% of the month-0 routes get there and 0.3% of the month-60 map's; at 100,000 agents 100.0% and 18.0%. A fixed demand spread over a growing map covers less of it.

| agents | routes covering upkeep, month 0 | routes covering upkeep, month 6 | routes covering upkeep, month 12 | routes covering upkeep, month 24 | routes covering upkeep, month 36 | routes covering upkeep, month 48 | routes covering upkeep, month 60 | routes covering upkeep, ceiling |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 3.4% | 0.7% | 0.4% | 0.3% | 0.3% | 0.3% | 0.3% | 0.0% |
| 10,000 | 28.3% | 6.0% | 3.7% | 2.7% | 2.5% | 2.3% | 2.2% | 0.0% |
| 100,000 | 100.0% | 48.7% | 30.1% | 22.1% | 20.1% | 18.9% | 18.0% | 0.0% |

**Verdict at defaults: breaks.**

**Status: FIRM breaks.** no swept input flips it (33 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (77 swept): `flywheel.agent_market`, `flywheel.calls_full`, `flywheel.churn`, `flywheel.contributor_pool`, `flywheel.contributor_speed`, `flywheel.elasticity`, `flywheel.entry_cost_usd`, `flywheel.maintain_per_contributor`, `flywheel.organic_contributors`, `flywheel.payback_months`, `flywheel.quality`, `flywheel.route_decay`, `flywheel.routes_per_contributor_month`, `flywheel.speed`, `flywheel.web_zipf_s`, `growth.agents0`, `growth.churn_month`, `growth.coverage0`, `growth.discovery_elasticity`, `growth.discovery_share`, `growth.inflow_month`, `growth.learns_agent_month`, `growth.referral_month`, `growth.share_rate`, `map.ceiling_sites`, `map.growth`, `map.routes_per_site`, `map.sites0`, `mapvalue.regime`, `market.contributors`, `market.routes_per_agent_month`, `market.upkeep_usd_route_month`, `market.zipf_s`.
Source: memory-index Unbrowse 798fb3b73449 24 Oct

### P9. Escrow nobody claims: how much sits there?

**Question.** If few domains claim their 30%, how much USDC piles up in site escrow, and who could take it?

**Assumptions.**
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim their escrow (DNSSEC, R4.14, or HTTP witnesses, R4.15, spec §81); what happens to escrow never claimed is OPEN (protocol escrow.unclaimed))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
- A site's 30% is held in escrow until the domain is proven (DNSSEC, R4.14, or HTTP witnesses, R4.15) and released after escrow.wait (14 epochs); what happens to escrow never claimed is OPEN (protocol escrow.unclaimed). Paid use per month is G1's two-sided path.

**Metric.** share of all fees stuck in escrow. **Pass threshold:** protocol escrow.unclaimed: OPEN (owner).

**Result.** With 5% of sites claiming, 28% of all fees sit in escrow: on G1's paid-use path $16.60/month at month 12 ($58.26 paid) and $21.74/month at month 60 ($76.29 paid). Fees are USDC (R0.6), so escrow is USDC, not UNB. It is a lock nobody decided on (escrow.unclaimed is OPEN); if it is ever swept to the treasury or reserve it is an insider transfer.

**Verdict at defaults: depends on the unclaimed-escrow rule (open).**

**Status: UNDECIDED.** the question's own verdict is conditional; it reads `market.site_claim_rate`.

Unmeasured inputs it reads (77 swept): `market.site_claim_rate`.

Settle it first: measure `market.site_claim_rate`.
Source: protocol escrow.unclaimed (OPEN), escrow.wait (spec §83); R4.14, R4.15; red team row 30

## Past assumptions and questions (historical)

### P2. Is the UNB locked by pledges material against the float?

**Historical.** retired by spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Economy review C8: locked UNB vs the public float (supply.pool_share), by monthly paid volume.

**Assumptions.**
- `supply.pool_share` = 0.67 (protocol allocation.public_pool (proposed), R9.3 (spec §68.2 item 5, 29 Oct 2026): the public launch pool is the rest of supply, in UNB's existing public UNB-USDC pool (R9.4))
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Every route carries its pledge floors ($1 listing + 5 x $0.10 holding), so floors grow with R(t) (M1), not with the red team's fixed 2,000 routes.

**Metric.** monthly paid volume at which pledges lock as much as the float, month 0. **Pass threshold:** <= $1M/month to matter at launch.

**Result.** At pilot volume on the month-0 map pledges lock about $1,084, 0.2% of a $670,000 float, and lock as much as the float only at about $1,115,059/month of paid fees. Floors are per route, so they grow with the map: the floors alone lock as much as the float (at the launch price) from never (to month 1,200).

| when | routes | locked / float at $200/month | at $25k/month | at $1M/month | paid $/month for locked = float |
|---|---|---|---|---|---|
| month 0 | 643 | 0.2% | 2.4% | 89.7% | $1,115,059 |
| month 6 | 2,723 | 0.6% | 2.8% | 90.2% | $1,109,859 |
| month 12 | 4,317 | 1.0% | 3.2% | 90.5% | $1,105,874 |
| month 24 | 5,987 | 1.4% | 3.6% | 90.9% | $1,101,699 |
| month 36 | 6,668 | 1.5% | 3.7% | 91.0% | $1,099,997 |
| month 48 | 7,160 | 1.6% | 3.8% | 91.2% | $1,098,767 |
| month 60 | 7,602 | 1.7% | 3.9% | 91.3% | $1,097,662 |
| ceiling | 272,175,200 | 60934.8% | 60937.0% | 61024.3% | floors alone exceed the float |

**Verdict at defaults: breaks at launch.**
Source: unbrowse-economy-review-2026-10-22.md C8; §9

### P3. Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes

**Historical.** retired by spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Recompute the paper's lock figure.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `pledge.k_months` = 1.0 (Annex B k = 1)

**Metric.** total locked. **Pass threshold:** $700k-$715k.

**Result.** $615,000 with every entry paying its floor on top ($560,000 listing, $55,000 holding). Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.

**Verdict at defaults: breaks.**
Source: §9, A18

### P4. Is the rewards reserve big enough, and is selling it 'a small sale'?

**Historical.** retired by spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB; R9.14: the reserve sells nothing for gas. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price impact of selling the USDC part (gas sponsorship) into the pool.

**Assumptions.**
- `supply.reserve_share` = 0.1 (protocol allocation.reserve, R9.3 and R9.14 (spec §68.2 item 1, §80, §89): rewards reserve, locked in the utility contract; it releases UNB only for the listing roots it posts (R2.20), pays no bounty, reward or match and never stakes; its remaining job is OPEN (owner))
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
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
Source: §12; memory-index Unbrowse 798fb3b73449 23 Oct; claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P8. Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80%

**Historical.** retired by spec §41 (27 Oct 2026; R0.6): payments are in USDC, so no fee is quoted in UNB. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Memory: a 5x pump raised customer dollar cost 400%; after -80% earners got 43% of target pay over 14 days.

**Assumptions.**
- `fees.reprice_days` = 14 (assumption: contributors reprice UNB fees within ~2 weeks of a move (settlement sim 22 Oct used 14 days))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))

**Metric.** customer cost change on the pump day, UNB-quoted. **Pass threshold:** reproduces +400%.

**Result.** Pump: +400% on the day of the move with UNB-quoted fees, reproduced. Crash: with no withholding and repricing after 14 days earners get 20% of target over the first 14 days (memory: 43%, which implies gradual repricing; this model reprices in one step). Adding Draft 51's withheld half lowers it further (Q4, S6).

**Verdict at defaults: holds.**
Source: memory-index Unbrowse 798fb3b73449 22 Oct

### P10. Token research trigger: when would $25k/month from 25 outside payers arrive?

**Historical.** retired by spec §70.1 item 1 (31 Oct 2026): the token is live, so the token-research trigger is moot. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** From the pilot's paid volume, at what growth does the token trigger fire within a year?

**Assumptions.**
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `trigger.usd_month` = 25000 (TOKEN-RESEARCH 26 Oct: >= $25k/month USDC fees)
- `trigger.months` = 3 (TOKEN-RESEARCH 26 Oct: 3 consecutive months)

**Metric.** monthly growth needed to trigger in 12 months. **Pass threshold:** <= 25%/month (the 24 Oct planning case).

**Result.** From $200.00/month it takes 71% growth a month to hold $25,000 for 3 months by month 12. At $0.01 a fetch that is 125,000 agents fetching 20 routes a month.

**Verdict at defaults: breaks.**
Source: claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)

### P11. Partner allocation (0.5% of supply) value

**Historical.** retired by spec §68 (R9.3): the genesis allocation has no partner line; spec §73 retired partner bonds (R9.24). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Memory 20-23 Oct: one partner may get 0.5% of supply. What is it worth at the planning values?

**Assumptions.**
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)

**Metric.** dollar value at launch price. **Pass threshold:** disclosed.

**Result.** $5,000 at $0.001/UNB ($1M FDV); $860.00 at a $172k FDV. Annex D says it comes from the treasury, vests and is disclosed.

**Verdict at defaults: holds.**
Source: memory-index Unbrowse 798fb3b73449 20-24 Oct

### P12. Knob sweeps and price-path sims of 22-24 Oct

**Historical.** retired by the 22-24 Oct knob sweeps were never ported and describe Draft 51 knobs. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?

**Metric.** reproduced. **Pass threshold:** yes.

**Result.** Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps.

**Verdict at defaults: depends on porting formal/knobs (not done).**
Source: memory-index Unbrowse 798fb3b73449 22-24 Oct; formal/knobs (untracked, another agent's work)

## New failure modes (historical)

### N1. Self-paid records satisfy every 'record' boundary

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Draft 51's boundaries (refund right, key-share seat) need a payer record of 20 paid lines on 3 sites over 2 epochs. What does a record cost if the lines are paid to yourself?

**Assumptions.**
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `refund.min_sites` = 3 (Annex B / A23)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `identity.domain_usd_year` = 10.0 (assumption: cost of one domain a year)
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- Self-payment on an own route, own site and own holders loses 0 (A16, Lean wash_own_everything).
- A23 and A25 count lines on any 3 sites; only travelling reputation requires domains another wallet claimed.

**Metric.** cost of one record, self-paid, excluding the shared domains. **Pass threshold:** >= $0.20 (what the paper assumes).

**Result.** $0.006 per record (one write) plus $30.00/year for 3 domains shared by every identity, against $0.20 if the 20 lines are paid to others. Fix: count only lines on domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require lines paid to at least 3 distinct contributors.

**Verdict at defaults: breaks.**
Source: calculator sweep, 26 Oct

### N2. Splits without a holder share make failed lines free and leave keys unheld

**Historical.** retired by spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right (a failed line within the cap pays nobody, R4.22); spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** 60/30/5/5 and 60/35/5 (Annex D) drop the holders' share (§38's 10%; 5% under 55/30/5/5/5, adopted in spec §47.2). What happens to rules that lean on it?

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `refund.max_fail_rate` = 0.25 (protocol refund.max_fail_rate, R4.20 (spec §70.1 item 2): rho; failed lines within rho x max(n, N) over refund.window are free, beyond it pay as passed lines (R4.22))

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
Source: calculator, Annex D vs A23/§6

### N3. Dump-then-buy: when does a borrowed dump make seat bonds free?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
Source: calculator, Q5 sweep

### N4. TWAP manipulation of dollar anchors

**Historical.** retired by R0.6 and R6.2 (spec §48.1, §85): no rule reads a price feed or a time-weighted price. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Every dollar anchor (pledges, credits, relayer pay) converts at the pool's own TWAP. What does it cost to double or halve the TWAP for one epoch?

**Assumptions.**
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)

**Metric.** round-trip cost to double TWAP for a day at default depth. **Pass threshold:** > $10,000.

**Result.** Doubling the price takes buying 41% of the pool's USDC; held for an epoch and sold back it costs $2,911 at $100,000 depth (fees only, if nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement and doubles what a dollar of relayer pay buys in UNB.

| depth | cost to double TWAP for one epoch, sold back |
|---|---|
| $10,000 | $291.14 |
| $100,000 | $2,911 |
| $1,000,000 | $29,114 |

**Verdict at defaults: breaks.**
Source: Annex B 'Dollar anchors'; red team row 24

## Proof-of-stake key-holder seats (pos_seats), Q8-Q14 (historical)

### Q8. pos_seats capture cost: capital and net loss for 3 of 5 on 50% of routes

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `identity.capital_apr` = 0.1 (assumption: attacker's cost of capital)
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `attack.attack_price_impact` = 0.1 (assumption: a public attack knocks 10% off UNB)
- `seats.target_cost_usd` = 10000 (Lewis 26 Oct: capture must cost > $10k at launch depth)
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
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
Source: Lewis PoS brief, 26 Oct

### Q9. Map-copy value as the map grows, and the seat stake that makes copying it unprofitable

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** What is copying the whole map worth at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at the ceiling (its rebuild cost, scripted and model-driven; revenue a competitor could take shown for comparison), and what total honest seat stake gives CoC/PfC >= 1.5 at each point, today and after -80%?

**Assumptions.**
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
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
Source: Lewis PoS brief, 26 Oct; ANALYSIS q13; Lewis 26 Oct map-over-time correction

### Q10. Rented stake: lending market and liquid staking

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; spec §89 (4 Nov 2026): no delegation, so no liquid-staking wrapper. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** With a UNB lending market, or a liquid-staking wrapper holding ~29% of seat stake (Lido reference), does the unbonding period plus activation delay make renting seats unprofitable?

**Assumptions.**
- `lending.available` = False (assumption: no UNB lending market at launch)
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.borrow_share_supply` = 0.05 (assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply'))
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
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
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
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
Source: Lewis PoS brief, 26 Oct; ANALYSIS q11

### Q11. Insider capture: treasury, reserve and LP staking seats

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Share of routes the 30% treasury (after cliff), the reserve and the LP could capture if allowed to stake seats, under Draft 51 supply vs an earned-only fixed-cap halving release; with and without an insider ban.

**Assumptions.**
- `supply.total_unb` = 1000000000 (protocol supply.total, R9.1 (spec §7, §70.1 item 1): minted once at genesis on Arc mainnet)
- `supply.treasury_share` = 0.23 (protocol allocation.team + treasury_1 + treasury_2, R9.3 and R9.12 (spec §68, 29 Oct 2026): Unbrowse's own locked lines, team 8% (locked 3 months) + treasury 5% (locked 3 months) + 10% (locked 6 months); modelled with treasury.cliff_months and linear_months)
- `supply.team_launch_buy_share` = 0.07 (protocol allocation.team_launch_buy_max, R9.4a (spec §68.2 item 7, 29 Oct 2026): the team intends to buy up to 7% of supply on the open market at launch; not an allocation; team-held and liquid, so it counts as insider UNB)
- `supply.reserve_share` = 0.1 (protocol allocation.reserve, R9.3 and R9.14 (spec §68.2 item 1, §80, §89): rewards reserve, locked in the utility contract; it releases UNB only for the listing roots it posts (R2.20), pays no bounty, reward or match and never stakes; its remaining job is OPEN (owner))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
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
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis PoS brief, 26 Oct; ANALYSIS q10

### Q12. Withholding under an inactivity leak vs Draft 51 benching

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
Source: Lewis PoS brief, 26 Oct; reuses E5

### Q13. Slow accumulation and dump-then-stake against pos_seats

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Buying the UNB for 50% of seat stake slowly (N3's pool model) or after a borrowed dump: does pos_seats price it better than the dollar-pegged bond did?

**Assumptions.**
- `pos.honest_stake_usd` = 50000 (assumption: honest UNB staked in seats, $ at spot (5% of the $1M planning FDV); slider)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `pool.panic_follow` = 0.5 (assumption: UNB others sell per UNB the attacker dumps)
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `lending.borrow_apr` = 0.2 (assumption)
- `lending.borrow_share_supply` = 0.05 (assumption: share of all UNB a lending market can lend (Lewis 26 Oct: 'borrow share of supply'))
- `attack.hold_months` = 1.0 (assumption: how long a captured seat set is held (attacker's choice))
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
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
Source: Lewis PoS brief; N3, Q5

### Q14. Start small: security over 24 months when seat stake is only earned UNB

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Seat stake comes only from UNB earned under a fixed-cap halving schedule paid per verified paid dollar, at the Q6 demand (1k / 10k / 100k agents, fee $0.01), while the map grows. When does CoC/PfC first exceed 1.5?

**Assumptions.**
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `market.routes_per_agent_month` = 20 (assumption: red team S1)
- `market.founder_share` = 1.0 (memory-index Unbrowse obs 049867a34d81 (Lewis, 2026-10-14): every pre-launch registry route is Lewis's own work, ported to his node; Draft 51 §18 says 'most', calc used 80% before 26 Oct)
- `market.site_claim_rate` = 0.05 (assumption: share of domains that claim their escrow (DNSSEC, R4.14, or HTTP witnesses, R4.15, spec §81); what happens to escrow never claimed is OPEN (protocol escrow.unclaimed))
- `pos.coc_pfc_margin` = 1.5 (Lewis 26 Oct brief: Durvasula-Roughgarden margin, cost of corruption / profit from corruption >= 1.5)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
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
Source: Lewis PoS brief, 26 Oct

## Questions from the token-thesis analysis run, X1-X4 (historical)

### X1. Exit loss, not purchase cost, as the seat KPI

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Attacker's net USD loss to hold 3 of 5 seats on 50% of routes for attack.hold_months, then exit (fixed $50 bond and pos_seats), against the $10k target.

**Assumptions.**
- `seats.fixed_bond_usd` = 50.0 (Lewis 26 Oct PoS brief: the fixed $50 seat bond to compare against)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `pool.depth_usd` = 100000 (assumption: red team S6b/S7 low case; memory: launch partner $5-10k, settlement sim $500k)
- `pool.revert_per_day` = 0.1 (assumption: share of a price gap other traders close per day)
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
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
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q8

### X2. Slow accumulation premium

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q9

### X3. Issuance wash by role set

**Historical.** retired by R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Profit per $1 self-paid when issuance (or an earned-only release) pays per paid dollar, for role sets {route}, {route, site}, {route, site, holders}.

**Assumptions.**
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `gas.write_usd` = 0.006 (§12: about $0.006 per write observed on Arc (paper's observation, not re-measured here))
- `gas.lines_per_claim` = 10000 (assumption: red team S3 batch size (attacker's choice))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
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
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q12

### X4. Grant farming: G x P(vest) - entry cost

**Historical.** retired by spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Farmer profit per identity for a starter grant G, and the largest grant that is not farmed, by identity rule.

**Assumptions.**
- `grant.usd` = 20.0 (assumption: starter grant per identity (Q3 needs $40 to deter a $20 fraud))
- `grant.p_vest_farmer` = 0.9 (assumption: a farmer meets the vest condition (self-paid records satisfy it, N1))
- `pledge.deposit_usd` = 5.0 (§12: $5 eligibility deposit for trial credits)
- `identity.personhood_usd` = 5.0 (assumption: grey-market price of one verified person)
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))

**Metric.** farmer profit per identity at grant.usd, self-paid record. **Pass threshold:** < 0.

**Result.** A $20.00 grant vesting for the farmer 90% of the time earns $17.96 per identity with a self-paid record. The largest safe grant is the entry cost over P(vest): cents without personhood, about $5.60 with it.

| identity rule | entry cost | farmer profit per id | largest safe grant |
|---|---|---|---|
| none | $0.04 | $17.96 | $0.05 |
| record, self-paid | $0.04 | $17.96 | $0.05 |
| record, paid to others | $0.24 | $17.76 | $0.27 |
| personhood | $5.04 | $12.96 | $5.60 |

**Verdict at defaults: breaks.**
Source: ANALYSIS.md, unbrowse-token-thesis-2026-10-26 q16; Q3

## Dynamic token flywheel vs pos_seats security, F1-F6 (historical)

### F1. The race: does seat stake grow as fast as the map value?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct

### F2. Weak point: early, hype peak or mature?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct

### F3. Crash: an 80% fall at the worst point, does the flywheel stall or recover?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct

### F4. Stalled flywheel (Helium case): contributors come, paid demand does not

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct; Helium (HNT) 2021-22: hotspots grew ~10x while data credits stayed small

### F5. Speed and price multiple needed for CoC/PfC >= 1.5 after month 12

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct; Q14

### F6. Which single lever moves CoC/PfC most?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats; R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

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
- `flywheel.release_rule` = none (R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve releases UNB only for the listing roots it posts, paying no bounty, reward or match, so contributors are paid from fees only. paid (Lewis 26 Oct: earned-only release per verified paid dollar) and schedule (Helium-style) are history; historical questions keep paid (calc/retired.py PIN))
- `earned.cap_unb` = 1000000000 (Lewis 26 Oct brief: earned-only fixed cap (same total as Table 14))
- `earned.halving_months` = 48 (assumption: Bitcoin-style halving every 4 years; first period releases half the cap)
- `earned.stake_share` = 0.5 (assumption: share of earned UNB earners stake in seats (founder stakes all of its own))
- `issuance.per_paid_usd` = 1.0 (assumption: paid_use / earned release mints $1 of UNB per $1 paid)
- `supply.launch_price` = 0.001 (spec §20.3: $1M FDV planning value, never public. The token is live (spec §70.1 item 1) in an existing public pool whose price nobody has recorded here; a planning value, not a market price)
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis flywheel brief, 26 Oct

## The seat ring corrected: hypergeometric odds, shared holders, ERC-8004 grinding (R1); ring seats as the map grows (R2) (historical)

### R1. Ring seats corrected: hypergeometric odds, shared holders, grinding through ERC-8004 ids

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Seats are the 5 ring positions nearest a route and positions are H(agentId). With capture counted without replacement, holders shared by nearby routes, and ERC-8004's sequential agentId, what does reading one chosen route cost an attacker, against relearning it?

**Assumptions.**
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `seats.holders` = 5 (Annex B)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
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
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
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
Source: Lewis 26 Oct: seats are the 5 nearest ring positions; check how ERC-8004 assigns agentIds

### R2. Ring seats as the map grows: positions per route k = 5R/N, and buying half the ring against half the map

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** As the map grows from month 0 toward the indexable web, each honest ring position holds key shares for k = 5R/N routes. What does an attacker pay to hold 3 of 5 seats on half the routes (register attacker positions, each with a seat record), and is that still 1.5x half the map's rebuild value, scripted and model-driven?

**Assumptions.**
- `seats.threshold` = 3 (Annex B key threshold 3 of 5)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `refund.min_lines` = 20 (protocol refund.min_lines (proposed), R4.20 (spec §70.1 item 2): N, the floor of the free-failure cap rho x max(n, N))
- `fees.fee_usd` = 0.01 (model input only: protocol fees.suggested_detail is OPEN and the client suggests no price (R3.33, spec §77, 1 Nov 2026); the old suggested $0.01 (§41), which core uses until the owner decides; the only floor is fees.smallest_unit (Draft 50 used $0.0001))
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
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- `seats.honest_seats` = 200 (assumption: red team S2 mid case (pilot has named runners; 20 and 2000 also swept); honest seat positions at month 0)
- `seats.holder_growth` = 0.5 (assumption: honest seat positions grow as (sites(t) / sites at month 0)^holder_growth; 0 = the holder count never grows (each holder's routes k = 5R/N grow with the map), 1 = holders grow in step with the map (k fixed); a search interval, not an estimate)
- `seats.holders` = 5 (Annex B)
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
Source: Lewis 26 Oct 2026: map size is a function of time; k = 5R/N

## The serving node's 5%, spec §47.2 and R4.3 (H2)

### H2. Spec §47.2 split (55/30/5/5/5): what the serving node's 5% costs contributors, the wash bound and the company

**Question.** Under 55/30/5/5/5 (and 60/30/5/5 + a holder price): the 5% paid to the node that served a passed line (R4.3; first proposed for seat holders, spec §51 moved it to the server), contributor pay, whether a route's contributor pay still covers relearning it (measured rebuild $0.00017 scripted, $0.126 model-driven), the self-payment loss for each ownership case, and the company's take.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `fees.company_flat_fee` = 0.04 (protocol pool.trade_tax (proposed), R9.28a (spec §68.2 item 6, 29 Oct 2026): 4% trade tax on every UNB trade, to Unbrowse (pool.trade_tax_to); owner confirmed 4% on 4 Nov 2026; whether it is the pool fee or on top of it is OPEN (§68.4): calc models it on top)
- `fees.unit` = usdc (R0.6 and R9.27 (spec §41, 27 Oct 2026): prices and payments in USDC; the protocol swaps through the pool only stake top-ups, the withheld share of claims and the burn share (alternatives unb, usd_quoted are history))
- `pool.company_lp_share` = 0.0 (share of the pool's fee (pool.fee) that reaches Unbrowse as a liquidity provider. 0: the pool's fee goes to its LPs (R9.28) and Unbrowse adds its own LP only later, when and how large OPEN (protocol pool.own_lp, R9.4); 1 = Unbrowse is the whole pool's LP)
- `bond.withheld_share` = 0.5 (protocol bond.withheld_share, R6.9 (spec §38.3, §85): 50% of every USDC claim of a listing wallet is withheld, swapped for UNB through the pool and staked on the claim's routes; no target, no cap)
- `route_pool.entry_share` = 0.7 (protocol route_pool.entry_share (proposed), R6.25 (spec §71.1 item 3): share of a claimed paying line's contributor share paid to the serving entry's wallet; the rest goes to the route's pool, paid to counted stake (all to the entry when no counted stake is on the route))
- `flywheel.route_decay` = 0.05 (assumption: share of unmaintained routes that break each month (no route drift rate measured, memory 2026-10-24). Analog, not routes: Fetterly, Manasse, Najork, Wiener (WWW 2003, 151M pages crawled weekly for 11 weeks): 88% of URLs still there after about 10 weeks, about 5.4% a month gone; 3% of pages a week changed in large part)
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `market.zipf_s` = 1.1 (assumption: E6)
- `holding.demand_low_usd_month` = 20.0 (assumption: the low-demand case, paid $ a month held flat (= demand.start_usd_month's lo end, growth 0))
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
- `demand.arrival_month` = 6 (assumption: month paid demand starts growing)
- `demand.growth_month` = 0.25 (memory 24 Oct: +25%/month case (a scenario, not a measurement))
- `map.sites0` = 512 (prod admin overview 2026-10-26 (calc/data/telemetry-2026-10-26.json): 512 public registry hosts still passing checks (investor.coverage.registry); lo = 438 hosts with live, non-failing tools in GET unbrowse.ai/api/v1/sites?catalog=1&limit=5000 (418 apps); hi = 570 domains covered (registry hosts + domains with a user-learned route). The API's total (641 at 12:43 UTC, 643 at 15:23 UTC) counts tools, not sites (unbrowse6 src/lib/unbrowse/http.ts: total = registry summaries, one per tool). Month-0 value of sites(t) only, never the map size)
- `map.routes_per_site` = 1.256 (643 registry tools / 512 registry hosts (prod admin overview 2026-10-26, calc/data/telemetry-2026-10-26.json); lo = 498 live tools / 438 hosts (public catalog, same day); hi = 318 tools on the 200 sites GET unbrowse.ai/api/v1/sites lists (newest first))
- `map.ceiling_sites` = 216700000 (the indexable web. v = Netcraft active sites, July 2026: about 216.7M, derived from netcraft.com/blog/july-2026-web-server-survey (published 2026-07-27, fetched 2026-10-26), whose active-sites table gives Cloudflare 50,838,387 = 23.46% (nginx 31,304,892 = 14.45% gives the same 216.6M); lo = Common Crawl CC-MAIN-2026-21 (commoncrawl.org/blog/may-2026-crawl-archive-now-available, 2026-05-25): 33.9M registered domains (41.4M hosts) in one 2.16B-page crawl; hi = Netcraft July 2026 all hostnames that answered: 1,494,915,628 sites (305,348,459 domains; includes parked and placeholder hosts). Cross-check: Verisign Domain Name Industry Brief Q2 2026, 401.6M domain registrations (DN Journal 2026-07-24 quoting it; investor.verisign.com returned 403 to fetch))
- `map.midpoint_months` = 120 (assumption (growth = logistic only): month the map reaches half the ceiling; search interval 1 to 50 years, not an estimate; settle by measuring indexed sites a month as the network runs)
- `map.shape` = 1.0 (assumption (growth = logistic only): Richards shape; 1 = logistic, 0.2 = front-loaded (fast early, slow to fill), 3 = late and steep; search interval, not an estimate)
- `map.growth` = network (network = the two-sided model ([growth], headline.flywheel_path run for growth.horizon_months on its noise-free path): growth feeds itself through published sites drawing agents, agents' shared learns, and paid calls funding contributors; logistic = the exogenous curve above (the 26 Oct default Lewis called too slow and not mechanistic))
- `mapvalue.rebuild_scripted_usd` = 0.00017 (sim/rebuild-2026-10-26/dollars.json + README.md (notes/unb-spec.md §39, was §33 at commit f7840df): merged engine (unbrowse34 CLI on unbrowse-core, contingency/core-merge db3ad68), one learn attempt on each of 35 public eval sites, 26 of 35 kept a route that replayed real data with the browser off, 0 model calls; 12.33 CPU-s and 35.8 s wall per kept route (failures included); AWS Fargate us-east-1 $0.000011244/vCPU-s + $0.000001235/GB-s (fetched 2026-10-26) = $0.000174 per kept route; hi = $0.000994, the whole unit's wall time billed at Browserbase's $0.10/browser-hour (Startup overage, fetched 2026-10-26))
- `mapvalue.rebuild_model_usd` = 0.126 (sim/rebuild-2026-10-26/agent_eval_run.jsonl + README.md: Claude Code headless (sonnet) driving the Unbrowse MCP on a cold task, total_cost_usd median $0.12585, n = 26 (cold-1, cold-2), min $0.0505, max $0.2517, from unbrowse6/docs/eval/agent-2026-09-23*.md; the cost if a model learns each route (per task; keep rate for model-driven learning not measured))
- `mapvalue.regime` = scripted (assumption: which regime prices the copy. A copier picks the cheaper one that works: scripted kept 26 of 35 easy (developer / reference) sites; what share of the whole web a script learns, and what the rest costs, is not measured. Questions show both side by side; the UNDECIDED pass sweeps both)
- Self-payment pays USDC to itself, so only the shares it does not own are lost (spec §41.4: no pool fee each way since §41).
- Owning the server means serving the line from one's own node, which a contributor does by default (R7.1): free.
- Company take: models.fees.company_revenue as in P5 (platform share, trade tax on the swaps the protocol makes, the pool fee only as far as Unbrowse is an LP).
- Relearn coverage: a route's contributor pay a month covers one relearn at the measured rebuild cost; the network column compares all contributor pay with R(t) x route_decay x rebuild.

**Metric.** self-payment loss owning route, site, server and platform (the burn per paid $), chosen split. **Pass threshold:** >= 5% (wash_never_free / wash_bound at b = 5%).

**Result.** The contributor's share falls from 60% to 55% of each paid dollar (-8.3%; the holder-price variant -4.8% at the same buyer price). Relearning still pays where demand is: at the [demand] path's month 12 the routes whose contributor pay covers one model-driven relearn ($0.126) a month carry 79.6% of fetches under 60/30/5/5 and 79.0% under 55/30/5/5/5, and all contributor pay is 17x / 16x the map's expected relearn bill; at $20.00 a month 44.0% / 42.9% (0.4x / 0.4x). Scripted relearns ($0.00017) are covered almost everywhere under either split; the claim's gas ($0.006) binds first (Q6). The slower contributor pay trims G1's map at month 60 from 7,165 to 6,937 routes. Wash: the burn stays 5%, so owning everything still loses exactly 5% and owning route, site and server 10%, as before; a self-payer that serves its own line recovers the serving 5% (route only loses 45%, route + site 15%, against 40% and 10% when another node served). The holder-price variant, with the burn on the fee only, loses 4.76% of each paid dollar owning everything: under the 5% bound unless the burn also applies to the holder price. Company take is 6.04% under 60/30/5/5 and 5.97% under 55/30/5/5/5 of paid volume (5.75% under the holder-price variant, per buyer dollar).

| number | value |
|---|---|
| contributor share | 60% -> 55% (-8.3%) |
| wash loss, own everything | 5% -> 5% |
| wash loss, own route + site + server | 10% -> 10% |
| wash loss, own route + site | 10% -> 15% |
| company take | 6.04% -> 5.97% |
| routes at month 60 (G1) | 7,165 -> 6,937 |

| self-payer owns | loss per fake $, 60/30/5/5 | loss per fake $, 55/30/5/5/5 | loss per fake $, 60/30/5/5+5h |
|---|---|---|---|
| route only | 40.00% | 45.00% | 42.86% |
| route + server | 40.00% | 40.00% | 38.10% |
| route + site | 10.00% | 15.00% | 14.29% |
| route + site + server | 10.00% | 10.00% | 9.52% |
| everything (incl. platform) | 5.00% | 5.00% | 4.76% |

| split | contributor share of a paid $ | change vs 60/30/5/5 | company take of paid $ (unit usdc) | routes at month 60 (G1) | contributors at month 60 (G1) | G1 paid use, month 60 |
|---|---|---|---|---|---|---|
| 60/30/5/5 | 60.00% | 0.0% | 6.04% | 7,165 | 3.2 | $79.45 |
| 55/30/5/5/5 | 55.00% | -8.3% | 5.97% | 6,937 | 3.0 | $76.29 |
| 60/30/5/5+5h | 57.14% | -4.8% | 5.75% | 7,035 | 3.1 | $77.64 |

| demand | month | 60/30/5/5 scripted: fetches on routes paying a relearn a month / network pay over relearn bill | 60/30/5/5 model: fetches on routes paying a relearn a month / network pay over relearn bill | 55/30/5/5/5 scripted: fetches on routes paying a relearn a month / network pay over relearn bill | 55/30/5/5/5 model: fetches on routes paying a relearn a month / network pay over relearn bill |
|---|---|---|---|---|---|
| [demand] path | 12 | 100.0% / 12,626.3x | 79.6% / 17.0x | 100.0% / 11,586.2x | 79.0% / 15.6x |
| [demand] path | 36 | 100.0% / 1,798,297.7x | 100.0% / 2,426.3x | 100.0% / 1,676,898.0x | 100.0% / 2,262.5x |
| network model (G1) | 12 | 100.0% / 967.6x | 56.0% / 1.3x | 100.0% / 884.8x | 55.3% / 1.2x |
| network model (G1) | 36 | 100.0% / 782.4x | 56.2% / 1.1x | 100.0% / 711.8x | 55.0% / 1.0x |
| low demand | 12 | 100.0% / 331.0x | 44.0% / 0.4x | 100.0% / 303.7x | 42.9% / 0.4x |
| low demand | 36 | 98.1% / 222.6x | 42.9% / 0.3x | 97.6% / 207.6x | 41.8% / 0.3x |

**Verdict at defaults: holds.**

**Status: FIRM holds.** no swept input flips it (0 unmeasured inputs move the number, none the verdict).

Unmeasured inputs it reads (77 swept): none.
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58; formal/UnbEconomy.lean wash_never_free, wash_bound

## Proposals of 27 Oct 2026 on Draft 58: holders paid on working routes (H1, H2); capacity tied to the bond's dollar value (B1) (historical)

### H1. Proposal 1 (adopted, §47.2): do keys get held when holders are paid 5% on passed lines (55/30/5/5/5)?

**Historical.** retired by spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats (the 5% is the serving share, R4.3; H2 checks it). Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Pay the holders that served a use 5% of each passed line, out of the contributor's 60%. At the default demand path and at low demand, which routes pay a holder more than it costs to hold them, and what share of fetches lands on held routes? Against 60/30/5/5 (no holder share) and 60/30/5/5 + a 5% holder price.

**Assumptions.**
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
- `holding.cost_usd_route_month` = 0.003 (assumption: one holder's cost to hold and serve one route a month = E6's holder cost, 0.01 fee units per route-day at the $0.01 fee x 30 days (archive/sim/market_mc.py E6; lo / hi = E6's 0.001 and 1.0 fee units). Bodies are about 100 KB a domain, so storage is a negligible part (0.0001 GB); the binding cost is serving and uptime, which nobody has measured)
- `holding.demand_low_usd_month` = 20.0 (assumption: the low-demand case, paid $ a month held flat (= demand.start_usd_month's lo end, growth 0))
- `demand.start_usd_month` = 200 (red team S1 arithmetic on assumptions: 1,000 agents x 20 routes x $0.01)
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
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58

### B1. Proposal 2: capacity scaled by the bond's current dollar value

**Historical.** retired by spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero; R6.12: capacity never reads stake. Runs at the values it was built on (calc/historical.toml, calc/retired.py); not swept, not counted with the current verdicts.

**Question.** Scale a wallet's capacity ($2 a day + 0.2 x clean fees) by min(1, bond's current $ value / bond's network price); after a fall it shrinks until the wallet tops up from the withheld half of its USDC claims. What does an honest saturated wallet lose, and for how long, on the crash, pump and random price paths? Does the cut undo Q1's crash discount for an attacker?

**Assumptions.**
- `capacity.bond_scale` = earned (adopted, spec §47.3 (27 Oct 2026): earned part scaled by the bond's value now vs at posting (equal to the model's ratio while the network bond price is held at its reference); was none (Draft 58). none = Draft 58, capacity ignores the bond; whole = ($2 + 0.2 x clean fees) x min(1, bond $ value / bond network price); earned = $2 + 0.2 x clean fees x min(1, ...) (the $2 base unscaled, so a zero-stake start can still fill its bond))
- `capacity.base_usd_day` = 2.0 (protocol capacity.base (proposed), R6.12 (spec §33.2): fees a day any listing wallet may earn)
- `capacity.clean_share` = 0.2 (protocol capacity.clean_share (proposed), R6.12 (spec §33.2): plus 0.2 x clean fees (fees from unlinked payers, on passed uses, vested with no fraud); with 14-epoch vesting a saturated wallet reaches $8.5 / $73 / $619 a day at days 30 / 60 / 90 (spec: about $8 / $73 / $619))
- `capacity.vest_epochs` = 14 (protocol claims.vest (proposed), R6.14 (spec §33.2): claims vest 14 epochs (1 epoch = 1 day))
- `capacity.bond_usd` = 10.0 (spec §33.2: entry bond reference / start price B_0 = $10 (floor $2), dollar-anchored, converted to UNB at the pool TWAP when posted)
- `capacity.bond_floor_usd` = 2.0 (spec §33.2: bond price floor F = $2)
- `capacity.bond_alpha` = 0.125 (spec §33.2: price reaction alpha = 0.125 a day against the 30-epoch mean join rate (at least 20))
- `capacity.organic_joins_day` = 20 (spec §33.3: the bond-price simulation's 20 organic joins a day (an assumption of that simulation, not a count))
- `capacity.wave_joins` = 1000 (spec §33.3 row '+1,000 agents in one day' (next day's price about $73))
- `bond.withheld_share` = 0.5 (protocol bond.withheld_share, R6.9 (spec §38.3, §85): 50% of every USDC claim of a listing wallet is withheld, swapped for UNB through the pool and staked on the claim's routes; no target, no cap)
- `fees.pool_fee` = 0.04 (protocol pool.fee, R9.28 (spec §33, §72.2): the public UNB-USDC pool's own fee per swap, paid to its liquidity providers, not set by the protocol)
- `shock.crash` = -0.8 (Lewis 26 Oct, red team S6 (stress size))
- `shock.pump` = 4.0 (Lewis 26 Oct: +5x means price x5 (= +400%))
- `shock.vol_month` = 0.6 (assumption: monthly volatility of a new small-cap token)
- `ring.register_usd` = 0.006 (§12: one sponsored-or-paid write on Arc, about $0.006 (an ERC-8004 register() is one write))
- `fees.split` = 55/30/5/5/5 (protocol fees.contributor / website / server / burn / platform, R4.1 and R4.3 (spec §47.2, §51.1 item 2): route detail fees 55% contributor / 30% website escrow / 5% the node that served the line / 5% burn / 5% platform (the tuple here is contributor / website / server / burn / platform); the contributor share is split again by route_pool.entry_share (R6.25); a failed line within the free-failure cap pays nobody, beyond it pays as a passed line (R4.20, R4.22, spec §70.1 item 2). Alternatives kept for comparison: 60/30/5/5 (Draft 56-58, decided 24 Oct 2026), 60/30/10 (Draft 51), 60/35/5 (old fork), 60/30/5/5+5h (holder price on top))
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
Source: Lewis 27 Oct 2026 brief; spec §33.2, §41, §42, §47.2 (55/30/5/5/5 adopted 27 Oct 2026); whitepaper Draft 58; calc Q1, Q4
