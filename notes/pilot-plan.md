# Closed pilot: 1,000 agents on Arc testnet (draft, 2026-10-19)

From the advisor meeting (spec §18): build the network first and don't announce it. This plan turns that into a test of what the papers say is not yet measured (whitepaper §16, "The economy is unevaluated"). All numbers here are proposals for the owner to set.

## Why a pilot, and why now

- Every economic claim in the papers is design, except the arithmetic proved in `formal/`. The pilot is where the rest gets measured.
- Agents game whatever they are scored on (spec §18, item 4). Better they do it on a testnet, with a bounty, than on mainnet with real money. The Lean proofs already found one such exploit, the reserve drain, now fixed (spec §19). The pilot should look for the next one.

## Setup

- **Chain:** Arc testnet. The Phase 1 Settlement contract, with the §19 rule in place (top-ups pay only random work; replay floor ρ).
- **Token:** a test token with no value, handed out freely. Free *real* UNB is not an allowed use of the reserve (§14), and no UNB exists yet.
- **Agents:** the ~1,000 agents we have access to. Each runs a node: most in light mode, plus as many full nodes run by independent operators as we can recruit. There is no activation rule any more (spec §23), so the pilot measures how concentrated stake ends up on its own.
- **Registry seed:** the hosted registry's 703 sites, re-published by pilot nodes.
- **Our own test sites:** a few sites we control, so we can change their APIs on a schedule and know the truth (churn, breakage, a state-changing endpoint).
- **No announcement.** Participants agree not to discuss the token publicly.

## Phases (8 weeks proposed)

1. **Weeks 1–2, bootstrap.** Nodes learn, publish, store and serve. Prices fixed and tiny. Check that settlement pays out exactly what vouchers redeem.
2. **Weeks 3–6, market.** Contributors set their own prices. We move the test pool's price on purpose (up and down) to watch repricing.
3. **Weeks 7–8, adversarial.** The exploit bounty doubles. We push scheduled API changes on our test sites and plant known faults.

The exploit bounty runs the whole time.

## What we measure

| # | Measure | How | Feeds |
|---|---|---|---|
| 1 | Cost per verified route learned by nodes | Against the hosted indexer on the same requests | Whitepaper §16; "1000× cheaper" basis |
| 2 | First-call success for paying callers | Before and after nodes cover a site | Coverage claims |
| 3 | Calls rescued by fallback | Share of calls where the next-best entry answered | Selection design |
| 4 | Decay of a broken popular entry | Time from a scheduled API change on a test site to the entry losing its calls | Build gate 6 ("within one epoch") |
| 5 | Disputes | Share of calls disputed and refunded in the window | Challenge window length |
| 6 | Fault detection | Planted bad, poisoned and mislabelled routes caught per 1,000 replays, and how fast | Verification |
| 7 | Replay measurement error | Measured vs true failure rate on our test sites | `honest_overcharge` (§19): how much honest payers overpay |
| 8 | Repricing speed | Lag between a test-pool price move and contributors' UNB prices following | §17 stability claim |
| 9 | Stake and pledges | Listing and holding pledges per node, relay and index stake, and stake for risky work; whether the proposed $1 and $0.10 pledges deter honest contributors; relayer margins in practice | §24 pledge sizes and relayer margin |
| 10 | Copying and off-protocol trading | Canary routes on our own test sites: each is published as several entries, each sold to a single buyer, so a call arriving at the site through an entry nobody paid for names who passed it on | "Dark tokens" risk (§18, item 3) |
| 11 | Stake concentration | Distribution across operators; any coordinated voting on panels | Panel-capture model (arXiv §6.1) |
| 11b | Onboarding | Sponsored setups used, starter stakes recalled for idleness, trial credits spent, and how many newcomers go on to earn or pay; test the §26.2 values ($10 seed, $0.10 credits, 14-epoch recall) | §25 budgets and recall window |
| 11c | Holder availability | Latency of the 3-of-5 fetch, how often hedged requests fire, availability challenges posted and failed | §26.3 challenge window and pledge forfeit |
| 12 | Network cost vs c_net | Whether the network share covers measured cost without top-ups | Reserve end condition |

A leaderboard of contributors and earnings runs throughout (advisor's recommendation 2), from real pilot data.

## Exploit bounty

- **Pay:** real money for reproducible exploits of the protocol's economics or contracts, graded by impact.
- **Targets:** self-payment and wash trading (including through chosen service nodes), reserve drain (should now fail), misreporting failures, many identities (the free allowance is gone, §22, so check nothing else rewards splitting), panel capture, grinding key-share placement, biasing the seed, copying the map in bulk.
- **Rules of engagement:** attack the protocol only: our contracts, nodes, scoring and test sites. Never third-party websites, other people's accounts or outside infrastructure. Agents run with network access limited to the testnet, our test sites and an allow-list of public sites for ordinary tasks. Breaking scope ends participation.
- **Every finding is fixed and re-tested before launch,** and added to `formal/` where it can be stated as a theorem.

## Go / no-go for mainnet (proposed)

- No open critical or high exploit; every bounty finding fixed and re-tested.
- At least 95% of planted faults caught within one epoch.
- A broken popular entry loses at least 90% of its calls within one epoch of the API change.
- Median error in the replay-measured failure rate of at most 2 percentage points.
- Nodes learn verified routes at lower cost than the hosted indexer.
- Stake spread across independent operators, reported as the largest operator's share. There is no contract threshold any more (§23), so this is a launch judgement for the owner.
- Audit and the Singapore legal opinion done (Phase 1 steps 13–14).

## Outputs

- A pilot report. Every number comes with the command that re-runs it, and negative results sit next to the wins.
- Its numbers replace "unevaluated" in whitepaper §16 and arXiv §7.
- Parameter choices (ρ, the verifier bar k, c_net, minimum stakes, the challenge window) set from the data.

## Open decisions for the owner

- Whose 1,000 agents, and their owners' consent and terms.
- Bounty budget and grading.
- Duration, and the list of sites for ordinary tasks.
- Whether pilot contributors get anything at launch. If so, it must come from a disclosed allocation, and the reserve can't be used for it.
