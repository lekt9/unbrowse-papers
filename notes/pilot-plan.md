# Closed pilot: 1,000 agents on Arc testnet (draft, 2026-10-19)

From the advisor meeting (spec §18): build the network first and don't announce it. This plan turns that into a test of what the papers say is not yet measured (whitepaper §16, "The economy is unevaluated"). All numbers here are proposals for the owner to set.

## Why a pilot, and why now

- Every economic claim in the papers is design, except the arithmetic proved in `formal/`. The pilot is where the rest gets measured.
- Agents game whatever they are scored on (spec §18, item 4). Better they do it on a testnet, with a bounty, than on mainnet with real money. The lean design (spec §27) leans on reputation, so the pilot's main question is whether ratings weighted by each payer's record pick good routes and resist bought ratings.

## Setup

- **Chain:** Arc testnet. The Phase 1 Settlement contract of the lean design (spec §27): deposits, vouchers and receipts, direct claims, entry bonds and relayed writes.
- **Token:** a test token with no value, handed out freely. Free *real* UNB is not an allowed use of the reserve (§14), and no UNB exists yet (update, 24 Oct 2026: the token launch is planned for Thursday 29 October 2026 and the product launch for Tuesday 3 November 2026; the early-partner mining-partnership pilot with Eden comes before both).
- **Agents:** the ~1,000 agents we have access to. Each runs a node: most in light mode, plus as many full nodes run by independent operators as we can recruit. There is no activation rule any more (spec §23), so the pilot measures how concentrated listings and holdings end up on their own.
- **Registry seed:** the hosted registry's 633 sites (22 Oct 2026), re-published by pilot nodes.
- **Our own test sites:** a few sites we control, so we can change their APIs on a schedule and know the truth (churn, breakage, a state-changing endpoint).
- **No announcement.** Participants agree not to discuss the token publicly.

## Phases (8 weeks proposed)

1. **Weeks 1–2, bootstrap.** Nodes learn, publish, hold and serve. Prices fixed and tiny. Check that direct claims pay out exactly the passed lines payers signed, and never twice.
2. **Weeks 3–6, market.** Contributors set their own prices. We move the test pool's price on purpose (up and down) to watch repricing.
3. **Weeks 7–8, adversarial.** The exploit bounty doubles. We push scheduled API changes on our test sites, plant known faults, and run rating farms of our own to see what they buy.

The exploit bounty runs the whole time.

## What we measure

| # | Measure | How | Feeds |
|---|---|---|---|
| 1 | Cost per working route learned by nodes | Against the hosted indexer on the same requests | Whitepaper §16; cost claims (the sourced token figure is 889 vs 181,256 tokens, n=70) |
| 2 | First-call success for paying callers | Before and after nodes cover a site | Coverage claims |
| 3 | Calls rescued by fallback | Share of calls where the next-best entry answered | Selection design |
| 4 | Decay of a broken popular entry | Time from a scheduled API change on a test site to the entry losing its calls | Build gate 6 ("within one epoch") |
| 5 | Payer failure rates | Distribution of payers' reported failure rates against the truth on our test sites; how many payers contributors refuse | §27.3: no protocol cap |
| 6 | Fault detection | Planted bad, poisoned, mislabelled and wrong-but-well-formed routes: how fast ratings sink them and how many calls they take first | §27.7 honest costs |
| 7 | Bought ratings | What our own rating farms cost per point of rank, and how far the payer-record weighting discounts them | §27.4 self-payment |
| 8 | Repricing speed | Lag between a test-pool price move and contributors' UNB prices following | §17 stability claim |
| 9 | Entry bond | One bond per agent (start $10, floor $2, reaction 0.125, fraud = 10 joins); the bond price through join waves (Eden's 4,500 agents); whether $2 a day starting capacity plus 0.2 × clean vested fees starves honest newcomers; how often payers are wrongly linked; how much fraud the 14-epoch vest catches; relayer margins in practice | §31 bond rule, relayer margin |
| 10 | Copying and off-protocol trading | Canary routes on our own test sites: each is published as several entries, each sold to a single buyer, so a call arriving at the site through an entry nobody paid for names who passed it on | "Dark tokens" risk (§18, item 3) |
| 11 | Concentration | Share of listings, holdings and earnings by operator; any coordinated rating rings | Launch judgement |
| 11b | Onboarding | Sponsored setups used, partner bonds lent and recalled, trial credits spent, and how many newcomers go on to earn or pay; test the §26.2 values ($0.10 credits, 14-epoch recall) | §25 and §31 budgets and recall window |
| 11c | Holder availability | Latency of the 3-of-5 fetch, how often hedged requests fire, how fast unreliable holders are rated down and replaced | §27.2 |
| 12 | Holding economics | With no holder share since 24 Oct 2026: whether anyone holds unpaid, which routes attract no holders, and what holders would need to be paid | §31 open item |

A leaderboard of contributors and earnings runs throughout (advisor's recommendation 2), from real pilot data.

## Exploit bounty

- **Pay:** real money for reproducible exploits of the protocol's economics or contracts, graded by impact.
- **Targets:** self-payment and wash trading (including by running a route's holders), bought and ring ratings, claiming a receipt twice or claiming a failed line, payers reporting everything failed, many identities and split agents (check a wave of fake agents pays the rising bond and gains no capacity per bond dollar, spec §31), fake failure reports to take over a rival's routes (sim E3, spec §29.1), fraud on one route of many (must forfeit everything unvested), farming onboarding credits, grinding key-share placement, copying the map in bulk.
- **Rules of engagement:** attack the protocol only: our contracts, nodes, scoring and test sites. Never third-party websites, other people's accounts or outside infrastructure. Agents run with network access limited to the testnet, our test sites and an allow-list of public sites for ordinary tasks. Breaking scope ends participation.
- **Every finding is fixed and re-tested before launch,** and added to `formal/` where it can be stated as a theorem.

## Go / no-go for mainnet (proposed)

- No open critical or high exploit; every bounty finding fixed and re-tested.
- At least 95% of planted faults sink out of the top picks within one epoch.
- A broken popular entry loses at least 90% of its calls within one epoch of the API change.
- Bought ratings cost more than the rank they buy is worth to a contributor.
- Nodes learn working routes at lower cost than the hosted indexer.
- Listings and holdings spread across independent operators, reported as the largest operator's share. There is no contract threshold, so this is a launch judgement for the owner.
- Audit and the Singapore legal opinion done (Phase 1 steps 13–14).

## Outputs

- A pilot report. Every number comes with the command that re-runs it, and negative results sit next to the wins.
- Its numbers replace "unevaluated" in whitepaper §16 and arXiv §7.
- Parameter choices (entry bond: start, floor, reaction speed, fraud weight; capacity base and growth; vesting window; the newcomer share, how ratings weight the payer's record, the onboarding values) set from the data.

## Open decisions for the owner

- Whose 1,000 agents, and their owners' consent and terms.
- Bounty budget and grading.
- Duration, and the list of sites for ordinary tasks.
- Whether pilot contributors get anything at launch. If so, it must come from a disclosed allocation, and the reserve can't be used for it.
