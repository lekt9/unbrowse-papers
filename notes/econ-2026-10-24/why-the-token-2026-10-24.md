# A hosted Unbrowse can be a business on the top few thousand sites. Only a network can be a drop-in browser for the whole internet.

For Samuel Chong · v4.5 · 24 Oct 2026 (v4 counted every company income source in the economy paper, Draft 38; v4.1 counts the undecided relayer margin as $0; v4.2 adds price and market, §7; v4.3 applies two decisions by Lewis, 24 Oct: the flat 3% on all UNB trading volume is company revenue, and survival cost is $15k a month for a team of 3, replacing $28k; plus FDRY's first 12 months as the volume reference; v4.4 is a drift sweep against the 24 Oct ledger: the share-vs-price chart and its figures are redrawn at $15k, the per-route pledge and $5 deposit wording is gone, and the launch-date conflict is flagged; v4.5 cites whitepaper Draft 55, which replaced Draft 54 after the bot-challenge disclosure was merged into it) · prepared for Lewis Tham, Unbrowse · Draft, internal. Model: `explainers/model/unit_econ.py` (every input labelled; sources at the end). Changes from v3 and v4: `explainers/v4-changes.md`.

## Your questions, answered

**Why a network at all?** Unbrowse is meant to replace the browser, not sit beside it. An agent goes to any site it would have browsed, signed-in ones included, and gets an API call instead of clicks. That promise breaks on every site with no route. A hosted company only maps sites that pay back (about **2,200 at $0.001**), so **43% of agent calls** still go back to clicking. A network maps sites as agents browse them, so the misses fall to **~2.9%** (modelled). The drop-in experience depends on the network (§1).

**What does Unbrowse earn on the network?** Revenue is **fetch fees plus trading fees**, all paid in UNB (§3):

- **5% platform share** of every fee: detail fees, skill calls and opt-in execute prices. **5.5% of detail fees** with skill calls at 10% on top.
- **A flat 3% on all UNB trading volume** (Lewis, 24 Oct). This is company **revenue**, the revenue model, not side income and not a token mechanic. The volume is whatever the network causes (payers buying UNB, earners cashing out, websites selling escrow, entry bonds: ~1.3× the fees, so **3.9 points of fees**) plus ordinary trading on top. FDRY's first 12 months are the reference: **$10.99M traded, 3% = $330k a year = $27.5k a month**, 41% of it in the launch month (§7). The papers say something different: a pool fee of 4% (3% from 20,000 daily agents) pro rata to the liquidity Unbrowse supplies (5.1% of fees at 100% of the liquidity, 1.5% at 30%). **Open item for Lewis, not resolved here** (§3).
- **Its own routes.** Unbrowse is a node too: **60% of every detail fee** (90% of skill calls) on entries it published. At launch nearly every paid fetch lands on the founder's 633 pre-launch sites. This is the largest share of every early dollar: **34 points of fees at 50% of fetches, 62 at 90%**. It dilutes as others map.
- **Relayer margin: open, counted as $0.** Relayers get gas plus "a margin"; size undecided (0–10% tested). Relaying is open to anyone, so competition pushes it toward gas; Unbrowse earns it only if it runs relays.
- **Treasury** (30%): runway, not revenue, and it unlocks too late to fund the burn (below).

Total from fetches and the trading they cause: **~9% of fees at launch without its own routes, 43–71% with them; ~16% at 10% own routes** (v3 said 9%). Outside trading (FDRY-style) comes on top and is shown separately (§7).

**Do agents pay per call?** No, **per fetch**. Route details are cached and reused across tasks while they work, with no expiry. An agent pays again only for a route it has never used, or when a site change breaks its copy. So the network's revenue unit is a **paid fetch**, and one fetch may serve many uses. At an assumed **5 uses per fetch** (not measured; range 1–20), every break-even below in fetches is **5× that in agent uses**. v3's "calls" were really fetches.

**What does a network fetch cost Unbrowse?** **About $0.** Mapping, serving, proxies and browsers are paid by the nodes that do them. Two small exceptions: keeping its own routes fresh (**~$427 a month** for 633 sites plus a node), and fronting Arc gas in USDC if it relays (reimbursed in UNB).

**What should a fetch cost?** The detail fee stays a free market in dollars (Lewis, 16 Oct). The **suggested default is $0.01 a fetch**: 0.2c a use at 5 uses, inside the 0.06–1.6c that one scraped page costs today, and equal to the median x402 listing and Cloudflare's pay-per-crawl example. At 1c, every 10× price cut needs ~10× the market share for the same profit. Unbrowse should win on access, not price (§7).

**When does the company break even?** Costs are **$15,000 a month** all-in, a team of 3 (Lewis, 24 Oct, replacing the ~$28,000 of v4.2). Without its own routes: **$158k a month of fees: 15.8M paid fetches at the suggested $0.01, 158M at $0.001, 1.6B at $0.0001** (v3's 9% rule on the same costs: 167M / 1.7B at the two lower prices). Fetch fees alone (the 5.5% platform share) cover $15k at **27M paid fetches a month at $0.01**; the trading they cause brings it to 16M. On the papers' pool fee instead of the flat 3% (open): 14M at 100% of the liquidity, 22M at 30%. If half of all paid fetches land on its routes: **3.4M / 34M / 341M**. In agent uses at 5 per fetch: **79M / 790M / 7.9B** without its own routes. Hosted needs **19.8M calls** at $0.001 on the head, but **549M and 13.4B**, plus **$23–30M** of losses, to cover a million sites (§2).

**Who pays the ~$0.4–0.7M burned first?** ($0.43M at $0.01, $0.58M at $0.001, $0.73M at $0.0001.) Not the treasury. Its first third unlocks only after **12 months** and **3 months of $100k a month of fees** from unlinked payers. On our growth path, that lands in **month 33 at $0.01, 44 at $0.001, 54 at $0.0001**, about when break-even arrives anyway (34 / 44 / 54). The burn before break-even needs equity or other funding. v3 said the treasury funds it. That was wrong. Outside trading at FDRY's volume would shrink it to about $0.02M (§7), but nothing says UNB will trade that much.

**Does UNB create the demand?** No. Our 22 Oct simulations found paid usage drives everything, and token settings did not move it (§6). A USDC bond does most of the security job. The token's own jobs are **ownership** (contributors and the team own part of what they build) and **funding onboarding before fees can**: the 20% reserve pays newcomers' joining costs, ~$51k over 24 months.

**What is still open?** Nobody is paid to **hold and serve** route details (the holders' 10% was removed; §14 says it is open). The split has **no verifier line**. Claim gas can eat small fees. The team plans to launch **without counsel**. Details in §6.

**What is true today:** revenue **$0**, card payments off, contracts on **Arc** (Circle's chain, gas in USDC) built and tested, **not deployed**.

## 1. Why the product needs this: a drop-in browser, not an API marketplace

The developer adds Unbrowse once. Their agent keeps doing what it did: go to a site, find a thing, fill a form. Where a route exists, the click path becomes one API call, often behind the user's own sign-in, with cookies kept on their machine. There is nothing to choose, list or integrate. That only works if coverage is near-total and fresh. Each miss falls back to slow clicking, and an agent that sometimes works fast and sometimes crawls is not a replacement for the browser.

The web gives no shortcut. **Only 37 of 726** reachable top-1,000 sites run their own MCP server (1 Oct 2026), and **59.5% of 425 sites** surveyed have no official API at all (85% have none that covers the agent's task). An API marketplace (RapidAPI, the Apify Store, MCP registries) covers what someone chose to list. It makes the developer search, pick, sign up, integrate and pay per provider. By its economics, a hosted Unbrowse behaves like a marketplace: it maps the sites that pay back and leaves the rest.

| | API marketplace | Hosted Unbrowse | Unbrowse network |
|---|---|---|---|
| Coverage | What a provider chose to list and maintain | Sites that pay back: ~2,200 at $0.001, 89 at $0.0001 (16.7M calls a month) | Every site an agent has browsed |
| Who does the work | Each provider builds and runs its own API | Unbrowse maps, serves and checks every route | The agent that met the site, during its own task; the caller's node serves |
| What the developer does | Search, choose, sign up, integrate, pay per provider | Nothing after install | Nothing after install |
| On a miss | No listing: write a scraper or give up | Back to clicking: **43% of calls** | Agent browses once; that visit maps the route: **~2.9% of calls** |
| Signed-in sites | Rarely: the provider would need your account | Route shared, sign-in stays local | Same |

*Network miss rate is modelled: 20% of routes break a month, each break costs a browser visit to remap, 42 of 100 remaps replay first time, Zipf demand over 1M sites at 16.7M agent uses a month. It falls as volume grows (0.06% at break-even).*

## 2. Low price, high volume: what each path needs at internet scale

| | Hosted, 10k sites, $0.001 | Hosted, 10k sites, $0.0001 | Hosted, 1M sites, $0.001 | Hosted, 1M sites, $0.0001 | **Network, any coverage** |
|---|---|---|---|---|---|
| What is charged | per call | per call | per call | per call | **per detail fetch** (a cached route is reused free) |
| Company cost of one paid unit, before team | $0.00034 | $0.000073 | $0.00098 (98% of price) | $0.000099 (99%) | **~$0** |
| Mapping + securing routes, a month | $4,814 | $4,814 | $481,375 | $481,375 | **$0** (~$127 to keep its own 633 sites fresh) |
| First-learn capex | $10,000 | $10,000 | $1,000,000 | $1,000,000 | **$0** |
| Share of calls back to the browser | 43% | 65% | ~0% | ~0% | ~2.9% at 16.7M uses, falling with volume |
| **Company break-even, a month** | **19.8M calls** | **481M calls** | **549M calls** | **13.4B calls** | **15.8M fetches at $0.01 (79M uses); 158M at $0.001 (790M uses); 1.6B at $0.0001 (7.9B uses)**, no own routes |
| Cash burned first (from 10k a month, +25% a month) | $0.54M, 35 months | $0.80M, 49 months | $23M, 49 months | $30M, 64 months | **$0.43M, 34 months ($0.01); $0.58M, 44 months ($0.001); $0.73M, 54 months ($0.0001)** |

*Hosted rows include card fees, serving, the free tier and the cost of securing routes with nothing at stake (§4). Hosted 1M-site rows assume all sites are mapped from month one. The hosted price floor, below which no volume ever breaks even, is ~$0.00006 a call. Costs are $15k a month for the network and $13k (team $12k + $1k infrastructure) plus mapping for hosted. Network burn with its own routes diluting from 90% to 10% of fetches: $0.35M, 29 months ($0.01); $0.52M, 40 months ($0.001); $0.68M, 51 months ($0.0001). The $0.01 column holds fetches equal, so it earns 10× the fees of $0.001: price matters only if volume does not fall with it (§7).*

Read across: on the head of the web at today's price, **hosted breaks even sooner** because it keeps ~90% of each call and the network company keeps ~9–16% of each fetch. Reuse widens the gap in uses: a $0.001 fetch used 5 times costs the agent $0.0002 a use, 5× less than hosted. At the suggested $0.01 a use costs $0.002: 2× hosted's call, still inside what the market pays (§7). The cash burned first is about the same (~$0.54M vs ~$0.58M), because in both it is mostly payroll. What changes with coverage and price is only the hosted column: covering a million sites costs it $481k a month and $23–30M of losses. Hosted works for the head. Only a network covers the whole internet at near-zero price.

![Break-even paid calls per month by price](model/breakeven.png)

*Hosted company: paid calls a month needed to break even, by price and team cost, before security costs (log axes). Orange: all real usage today.*

## 3. The company's take on the network, exactly

Revenue is fetch fees plus trading fees. **Trading fees are company revenue at a flat 3% of all UNB trading volume** (Lewis, 24 Oct), not scaled by Unbrowse's share of the liquidity. The papers' pool fee is a different mechanism (4%, 3% from 20K daily agents, pro rata to the liquidity Unbrowse supplies, less the fee it pays when it sells its own UNB). **The two disagree; this is an open item for Lewis.** Everything below uses the flat 3%; the paper's version is shown as a sensitivity.

| Source | Rate | % of detail fees: no own routes | % of detail fees: 10% own routes | Notes |
|---|---|---|---|---|
| **Fetch fees** | | | | |
| Platform share | 5% of detail fees, skill calls and execute prices (60/30/5/5; 90/5/5) | 5.5 | 5.5 | Decided 24 Oct. Skill calls assumed 10% of detail fees (0–50%); execute prices 0 at launch |
| Own routes, as a node | 60% of detail fees, 90% of skill calls, on its entries | 0 | 6.9 (62 at 90% of fetches; 34.5 at 50%) | Founder's 633 pre-launch sites; dilutes as others map; upkeep ~$427 a month is inside the $15k |
| Relayer margin | Gas + "a margin", open | **0 (not counted)** | 0 | Competes toward gas; only if Unbrowse relays. 10% = +0.06 ($0.001) |
| **Trading fees, 3% flat** | | | | |
| Payers buying UNB | 3% of the volume | 2.6 | 2.6 | 80% of fees paid with bought UNB (50–100%) |
| Earners cashing out | 3% | 1.0 | 0.9 | Half of contributors' and authors' UNB sold (20–90%) |
| Websites selling escrow | 3% | 0.2 | 0.2 | 20% of site escrow claimed and sold (0–60%) |
| **Total** | | **9.4** (fetch 5.5 + trading 3.9) | **16.2** (fetch 12.4 + trading 3.8) | 43.3 at 50% own routes; 70.5 at 90%. v3: 9.0 |
| Entry bonds | 3% of bond buys | $180 a month at 20 joins a day × $10 | | $10 bond = $0.30 of fee per agent. Partner wave of 4,500 agents: ~$2.6k once |
| Reserve selling UNB for gas sponsorship | 3% | $45 a month | | $50 a day of gas |
| Outside trading (not caused by fetches) | 3% of all other UNB volume | **scenario, not in the take**: $30k per $1M traded | | FDRY's first 12 months: $10.99M = $330k a year, $27.5k a month on average, $134k in the launch month (§7) |
| Treasury, 30% | thirds at $100k / $1M / $10M a month of fees, 12-month cliff | not revenue | | Runway after unlock (below) |
| Subscription | open decision (§14) | not modelled | | Monthly UNB plan for a daily fetch allowance |

*The flat rule has no liquidity share and no fee paid when it sells its own UNB, so the old launch and mature columns are gone: the second column is 10% own routes, the mature mix. The papers' reading (4% × 100% of the liquidity, or × 30%) gives 10.6% and 6.9% of fees with no own routes; break-even in the table below. The liquidity should still be locked for a published period.*

![Company income by source](model/take.png)

*Company income per $1 of detail fees, by source, at $0.001 a fetch. The green bar is income from its own routes: biggest at launch, and it shrinks as others map. The relayer margin is counted as zero, so it has no bar. The top rows show v3 and the papers' pool-fee reading for comparison.*

**Everything arrives in UNB.** It is cash only once sold through the pool, at whatever UNB is worth then. The company's income is exposed to UNB's price, and selling it takes depth the pool may not have. Holding UNB pays nothing.

**Fixed costs: $15,000 a month, all-in** (Lewis, 24 Oct: survival cost for a team of 3; replacing the $28,000, of which the team was $25,000, that every earlier version used). Modelled as a team line of $12,000, website, docs, keys and search $500 (measured $194–505 after the 14 Oct cuts), and contract audit (~$40k, no quote) plus Singapore legal opinion (~$20k, no quote) spread over 24 months: $2,500. Keeping its own routes fresh (relearning 633 sites at 20% a month × $1, plus a node to hold them, since holding is unpaid: ~$427) comes out of the team line, so the total stays $15,000. Onboarding (sponsored writes $50 a day, trial credits $20 a day, partner bonds lent ≤ 30% of the reserve; **~$51k over 24 months**) is paid by the reserve, not the company.

| Break-even, a month ($15k fixed) | Take | Fees | Fetches at $0.01 (suggested default) | Fetches at $0.001 | Fetches at $0.0001 |
|---|---|---|---|---|---|
| v3 (5% + 4% on per-call buys) | 9.0% | $167k | — | 167M (read as calls) | 1.7B |
| **No own routes (fetch + 3% trading fees)** | **9.4%** | **$158k** | **15.8M** | **158M** | **1.6B** |
| Fetch fees only (no trading fees), no own routes | 5.5% | $273k | 27M | 273M | 2.7B |
| 10% own routes (mature mix) | 16.2% | $91k | 9.1M | 91M | 915M |
| 50% own routes | 43.3% | $34k | 3.4M | 34M | 341M |
| 90% own routes (launch) | 70.5% | $21k | 2.1M | 21M | 210M |
| Papers' pool fee, 4% × 100% of liquidity, no own routes (open) | 10.6% | $138k | 14M | 138M | 1.4B |
| Papers' pool fee, 4% × 30% of liquidity, no own routes (open) | 6.9% | $217k | 22M | 217M | 2.2B |

*Agent uses = 5× fetches (assumption): 79M / 790M / 7.9B uses on the bold row.*

**Months and burn first** (from 10k paid fetches a month, +25% a month): **no own routes: 34 months, $0.43M ($0.01); 44, $0.58M ($0.001); 54, $0.73M ($0.0001)**. Own routes diluting 90% → 10%, halving every 12 months: 29, $0.35M; 40, $0.52M; 51, $0.68M. Slower, every 36 months: 26, $0.31M; 37, $0.48M; 48, $0.64M. Papers' pool fee × 30% of the liquidity (open): 35, $0.45M; 45, $0.61M; 56, $0.76M. v3's rule on $15k: 44, $0.59M ($0.001); 54, $750k ($0.0001). **Own routes take the biggest slice of every early dollar, but early dollars are tiny.** They cut the burn by only $0.06–0.12M against no own routes, unless the company stays the main mapper as volume grows.

| Sensitivity, no own routes (base 158M / 1.6B fetches; at $0.01 divide the $0.001 column by 10) | At $0.001 | At $0.0001 |
|---|---|---|
| Papers' pool fee 4% × 100% / × 30% of liquidity (open item, not the flat 3%) | 138M / 217M | 1.4B / 2.2B |
| Papers' pool fee, launchpad keeps half the LP fee | 187M | 1.9B |
| 90% of fetches on own routes | 21M | 210M |
| Skill calls 0% / 50% of detail fees | 174M / 115M | 1.7B / 1.1B |
| Payers buy 50% / 100% of their UNB | 177M / 148M | 1.8B / 1.5B |
| Earners sell 20% / 90% | 169M / 145M | 1.7B / 1.5B |
| Entry bonds: 1,000 joins a day at $10 | 64M | 637M |
| Holders paid the platform's 5% (open gap) | 383M | 3.8B |
| Verifiers paid 1.3% from the platform's 5% | 186M | 1.9B |
| Team line $0 / $60k (all-in $3k / $63k) | 30M / 671M | 297M / 6.7B |
| No legal opinion (team plan; a stated risk) | 149M | 1.5B |
| Reuse 1 / 20 uses per fetch | fetches unchanged; uses 158M / 3.2B | uses 1.6B / 32B |

**The treasury is runway, not revenue.** Its first third, 100M UNB, unlocks after a 12-month cliff and 3 months of $100k a month of paid fees from unlinked, audited payers. On the +25% path that is **month 33 at $0.01, 44 at $0.001 and 54 at $0.0001**, about when break-even comes anyway. It then funds **6.7, 67 or 667 months** of $15k burn at a fully diluted value of $1M, $10M or $100M, before price impact. It is shared with investors, and selling it moves the price. At the milestones the take is **$9.4k a month at $100k of fees**, **$94k at $1M** and **$936k at $10M** (no own routes).

## 4. Securing routes: the cost a hosted company carries alone

A route can be wrong without failing. The caller's check on every call catches a broken route (a broken call is not charged). It does not catch plausible but wrong data, or a route that shows checkers the right data and callers the wrong data. Catching those takes a proper re-run: load the site in a browser, from an IP the site treats as a real user, and have a model compare. One re-run costs about **$0.035** ($0.025 model tokens, $0.006 residential proxy, $0.004 browser box; range $0.0035–$0.45).

A cheat stops paying when what it earns before a check catches it is less than what it loses when caught. If one check catches a cheat half the time (assumption, tested 20–90%), checks a month = earnings ÷ (0.5 × amount at stake).

| Regime | At stake when caught | Checks per route a month | Security cost |
|---|---|---|---|
| **(a) Hosted, nothing at stake.** Company verifies alone | One week of unpaid earnings | **8, on every route** | **$0.28 per route a month, flat**: $0.00017 a call at 16.7M calls (17% of $0.001; 167% of $0.0001) |
| (a′) Hosted, USDC bond + holdback | 3.25 months of earnings, ≥ $10 | ≤ 0.6 | ≤ 0.4% of fees |
| **(b) Network, staked** (22 Oct design with per-route pledges, since removed: 3-month stake, 25% holdback, $10 floor) | same, in UNB | **≤ 0.6**, near 0 on small routes | **≤ 1.3% of fees**, if anyone paid for it |
| (b′) Network, current design ($10 entry bond + 14-day vesting; per-route pledges replaced by one bond per agent) | $10 + 2 weeks of earnings | up to 4.3 on popular routes | ≤ 1.3% of fees |

![Security cost per route by route size](model/security.png)

*Monthly security cost of one route against its fees. With nothing at stake (red) every route costs $0.28, so small routes cost more to secure than they earn. With a stake, cost scales with what there is to steal.*

This is what shrinks the hosted long tail. A site must carry **534 paid calls a month** to be worth keeping (225 before security), so at 16.7M calls the company covers **2,168 sites, not 5,155**. **Limits:** all check counts rest on one assumed catch rate, and the check cost on assumed minutes, megabytes and tokens; at the worst of every range (a) costs $67 a route a month. Routes behind a sign-in, or that change state, cannot be re-run by third parties in any regime: they rest on the caller's check and the stake. **Draft 38 has no verifiers** (verifier budget $0): wrong but well-formed data is caught only by callers' checks and ratings. Paying for checks would take up to 1.3% of fees from the contributor's 60% or the platform's 5%.

## 5. Who carries which cost, and who would cheat

| Cost | Hosted company | Network (economy Draft 42) |
|---|---|---|
| First learn of a site | Unbrowse's cloud browser, ~$1 a site, up front | The agent that needed the site, during its own task; it earns 60% of later fetches |
| Relearning after a site changes | Unbrowse | Whoever wants the fetches back; a broken entry loses them to a working one |
| Holding and serving route details | Unbrowse servers | Bonded nodes that choose to hold, **unpaid in Draft 38 (open)** |
| On-chain writes | none | Writer pays a write fee in UNB; relayer fronts USDC gas and is repaid gas plus a margin (size open; counted as $0 for the company) |
| Securing routes | Unbrowse, $0.28 a route a month | Nobody paid; fraud burns the bond and unvested earnings |
| Paying the site | Nothing | 30% of each fee, held for the site until it claims |
| The team | Payroll, from a ~90% margin | 5% platform share, 3% of all UNB trading volume, own routes; equity until break-even; treasury after |

| Party | Would… | What stops it | Could a USDC bond do it? |
|---|---|---|---|
| Mappers | Publish junk or plausible-but-wrong routes | Paid only on fetches that pass; provable fraud burns the bond and all unvested earnings on every route of that agent | **Yes** |
| Sybil farms | Spin up thousands of agents for newcomer perks | Entry bond priced by join rate (avg $41 each at +1,000 joins a day) | **Yes** |
| Callers | Fake failures to sink a rival (sim: 240 a day take the best route from 96% to 2% of picks) | Not fixed by any stake: payers post none. Fix: count failures only from verified people | Neither |
| Insiders | Wash fetches to hit treasury milestones | Only paid volume from unlinked, audited payers counts. The platform washing its own routes on its own site loses only the 5% burn, so its own fetches must not count | Not needed |
| The team | Keep a markup instead of letting price fall | Price is a free market; the team earns a share of volume, and its treasury unlocks only on strangers' payments | **No**: needs an asset that gains with network volume |
| Contributors | Rent their work, leave for a better-paying network | Earned, vested UNB for routes that get paid use | **No**: USDC pays for work; it cannot give a share |

A UNB bond is weaker than USDC in a crash: bonds are fixed in UNB, so an 80% fall cuts their deterrent by 80% (open item C7).

## 6. What the token does, what it does not, and what can go wrong

**It does not create demand.** On 22 Oct we ran three simulations of the economy (2,700, 57,600 and 172,800 settings; the first over 200 simulated years). Paid usage grew 11–12× in every token setting. In the best setting, price added 0.5 points to a 9.5% chance of a lasting lift. The biggest lever was not a token setting: when each mapped site unlocks more paying use, the odds rose to 15.5% and usage to 21×. Settling in UNB failed the stable-price check (customer cost swung up to 280%); the best passing setting settled in USDC.

**Jobs that need a token:** contributors owning part of the network they build; a team paid by network volume at near-cost prices instead of by markup; funding onboarding before fees can pay anyone. **Jobs a USDC bond does as well or better:** fraud deterrence, Sybil pricing, paying sites.

**The company's income depends on things that dilute.** Trading fees scale with token volume, which nothing guarantees; under the papers' pool-fee reading they would also scale with Unbrowse's share of the liquidity and shrink as others add liquidity. Own-route income scales with staying the main mapper and shrinks as the network succeeds. What lasts is the 5% platform share: **5.5 of the 9.4–16.2 points** of income. All of it is paid in UNB and exposed to UNB's price. An unlocked founder pool is the first thing buyers check, so the liquidity should be locked. Whether the 633 pre-launch routes belong to the company or to the founder's own node is not stated, and it decides whose income they are.

**Open design gaps found against the paper:**

- **Holding is unpaid.** The holders' 10% was removed in Draft 38 and "how holding is paid is open" (§14). If too few nodes hold a route, the agent falls back to the browser, and the drop-in promise fails the same way it does for a hosted company. Whether to pay holders from the platform's 5% is open; it would more than double break-even (158M → 383M fetches at $0.001). Paying them 10% of the contributor's 60% costs the company little without its own routes (158M → 161M); with half the fetches on its own routes, 34M → 39M.
- **No verifier line.** Paying for checks costs up to 1.3% of fees: 158M → 186M if it comes from the platform share.
- **Claim gas against tiny fees.** At $0.006 a write and $0.0001 a fetch, one unbatched claim costs as much as 60 fetches pay. Claims must batch about 1,000 receipt lines, or gas takes 6% of fees or more. A company relayer fronts ~$9.5k a month of USDC gas at the $0.0001 break-even, reimbursed in UNB. The margin on top of that gas is undecided and counted as $0: relaying is open to anyone, so a margin competes toward plain gas, and the company keeps it only if it runs relays.
- **Node capacity.** Each bonded agent starts at $2 a day of fees, doubling about every 8 days on a clean record. It does not bind on this growth path, but the company's own-route income can't exceed it early on.
- **Relayer margin.** Lewis's 19 Oct decision says relayers get gas plus "a margin", with no number. Keep it, lower it, or set it to zero: Lewis to decide. Counted as $0 here.

**Network risks.** The company's zero cost per fetch is only true if operators show up. Early fees are near zero, so early operator income is near zero too. The reserve bridges the cost of joining, not income, and ends within 24 months. **Arc:** Circle runs the validators (a permissioned set at launch); USDC, and so gas, can be frozen, blocklisted or paused by its issuer; payments are public. **Legal:** a launchpad launch is a public sale, and the paper requires a Singapore opinion on the pool fee, burn, platform share, card purchases, bonds and the team's 30%. The team plans to go without counsel for now: a stated risk. The team's burn before break-even is not removed: it needs equity.

## 7. Price and market (added 24 Oct)

**Suggested default: $0.01 a detail fetch.** The price stays a free market in dollars (Lewis, 16 Oct); 1c is what the client suggests, not a protocol floor. Reused 5 times it costs the agent **0.2c a use**: inside the 0.06–1.6c that one scraped page costs today, and equal to the median x402 listing (n = 27,803) and Cloudflare's pay-per-crawl example. Open supply will pull it down, so the default is a ceiling. 0.1c stays shown as the low case.

<img src="benchmarks/pricing-benchmarks.png" style="width:55%; display:block; margin:2pt auto 0">

**Price against share.** Web-scraping spend is **$1.17B a year** (2026, +18% a year); rivals charge **~0.15c a request**. Year-3 profit at 1% / 5% / 20% of the market: **$4.4M / $22.9M / $92.3M at $0.01**; $0.3M / $2.1M / $9.1M at $0.001; −$0.1M / $0.1M / $0.7M at $0.0001 (chart, left). The same run across all three markets (`market-share/markets-vs-price-15k.png`, mostly unverified sizes): browser agents / agent web access ($166M, +45% a year) $0.2M / $1.9M / $8.2M at $0.01; the machine-payment fee pool (~$0.9M a year) loses in every cell; combined ($1.34B) $4.9M / $25.0M / $100.7M. The chart is redrawn at $15k a month (`market-share/share-vs-price-15k.png`; it replaces the v4.2 chart at $28k). **Every 10× price cut needs ~10× the share for the same profit.** Near-zero cost per fetch is a moat, not a reason to price low. Win on access: the same price, on the sites rivals can't reach (signed in, no API, the long tail).

**Trading fee: company revenue (Lewis, 24 Oct).** The company takes a flat 3% of all UNB trading volume, staking buys included. This is the revenue model, not side income and not a token mechanic. The papers' version is the pool fee pro rata to the liquidity Unbrowse supplies: **an open item for Lewis, not resolved here** (§3). **Reference: FDRY.** In its first 12 months (Jun 2025–May 2026, all 20 Meteora pools) FDRY traded **$10.99M**: **3% = $330k a year = $27.5k a month**. The launch month alone was **$4.46M (41%)**; the other 11 months ran $0.08–2.02M. This replaces the earlier last-180-days figure ($891k, $27k a month), taken after the launch burst. Costs are **$15k a month**, so FDRY's average month would pay the bills 1.8 times over, but only the launch month did it by itself, and nothing says UNB will trade that much.

On the 1c, +25%-a-month path with own routes diluting, cash to raise is **$0.35M** with no outside trading, **$0.02M** at FDRY's first-year volume and **$0** at 10× (chart below). In the first 12 months, revenue splits into fetch fees **$2.6k**, trading fees on the volume our own fetches cause **$2.9k**, and outside trading at FDRY's volume **$330k**. In year 3 (months 24–35) it is fetch fees **$244k** and trading fees **$44k** against $180k of cost. Staking: 20 joins a day × $10 is **~$180 a month** to us; covering $15k a month from staking alone needs **~$500k a month** of staking buys.

<img src="profit-view/trading-fees-first12-v2.png" style="width:92%; display:block; margin:2pt auto 0">

*Left: revenue by source at FDRY-level outside trading (launch month off chart). Right: cash position at 1c, $15k a month, 25% a month growth. The old $28k chart `profit-view/trading-fees-first12.png` is kept for the record, replaced by this one.*

<img src="market-share/share-vs-price-15k.png" style="width:55%; display:block; margin:2pt auto 0">

*Year-3 profit by price and share (take ~23%: own routes diluting 90% → 10%, 3% of trading). $15k costs, redrawn 24 Oct.*

**Launch volume at 1c**, anchored on real sellers (`benchmarks/profit-by-when-v2-15k.png`; the $28k chart `profit-by-when-v2.png` is kept for the record, replaced by the $15k one). At $15k a month, **High** (start at the #1 x402 seller, 1.24M fetches; Exa's 22% a month) breaks even in **month 4, $0.01M raised** (was month 8, $0.10M), and needs no raise at FDRY's volume. **Mid** and **Low** (x402 data sellers; Apify's 6–9% a month) **never** break even in 6 years: cash is **−$0.64M and −$0.89M** at month 60 and **−$0.72M and −$1.06M** at month 72, still falling; at FDRY's first-year volume the raise by month 72 is $0.39M and $0.73M, at 10× it is $0. High at 0.1c: month 18, $0.18M (was 22, $0.46M). Break-even with own routes diluted to 10%: **~$91k of fees = 9.1M fetches at 1c**, about 1/14 of all x402 volume today (v4.2: 21M, 1/6).

<img src="benchmarks/profit-by-when-v2-15k.png" style="width:78%; display:block; margin:2pt auto 0">

*Top: revenue by source at FDRY-level outside trading. Bottom: cash with no outside trading, FDRY's first-year volume, and 10×.*

**Failure mode: The Graph.** GRT −64% in a year; query fees ~$446k a year against ~$8M of indexing rewards, falling from $66k to $19k a month: token-funded supply without paid demand. Our 24 Oct demand sim agrees: the token can't create demand alone (best: integrator grant + USDC site opt-in).

**Customers are not scarce. Payment is off.** Browserbase >$3M revenue, Exa ~$10M ARR, Apify $13.3M (2024). Unbrowse has 0 payers: card payments are off ("Free while we're in beta"). Turning them on comes before any token.

## 8. What is true today

- Revenue **$0**. Card payments off. 14 days to 12 Oct: 8,291 visitors, 90 signups, 44 first successful calls, 0 paid; all real users ~150 calls a month.
- Settlement contract built and tested (47 tests pass), **not deployed**, not audited.
- 24 Oct decisions, applied in v4.3: trading fee is company revenue (a flat 3% of all UNB volume); survival cost is $15k a month for a team of 3. Earlier 24 Oct decisions (economy Draft 38, protocol Draft 50): detail fees **60% contributor / 30% site / 5% burned / 5% platform**; skill calls and execute prices 90/5/5 (to be confirmed); pool fee 4% → 3% at 20K daily agents; reserve 20%; one entry bond per agent; no holder payout; token Thu 29 Oct, product Tue 3 Nov (24 Oct decision). Open: the launch date (Mon 26 Oct still appears in the plans for the product launch: unresolved, not picked here), holder pay, the team's 30%, subscription, relayer margin (0–10%, not decided; counted as $0), counsel, and the trading fee: the papers' pool fee (4% → 3% × the liquidity Unbrowse supplies) against Lewis's flat 3% of all volume.
- Nothing here is a price or return forecast for UNB.

## Sources

| Number | Value | Kind | Source, date |
|---|---|---|---|
| Hosted price | $0.001 per verified call; 500 free a month | measured | unbrowse.ai/pricing; fact sheet §1, 22 Oct |
| Revenue, funnel, usage | $0; 8,291 → 90 → 44 → 0 paid; ~150 calls/month | measured | prod admin API, 14 days to 12 Oct |
| Sites with own MCP; no official API | 37 of 726 (1 Oct); 59.5% of 425 (85% not covering the task) | survey | whitepaper Draft 55 §1; fact sheet |
| Splits, platform share, pool fee, reserve, unlinked-payer unlock, no holder payout | 60/30/5/5; 90/5/5; 4% → 3%; 20%; ≤ 24 months | decision | Steve 24 Oct, Lewis approved; economy Draft 42 §1, §2, §12, §14; whitepaper Draft 55 |
| The papers' pool fee: LP income "only in proportion to the liquidity it supplies"; liquidity locked. **Conflicts with Lewis's flat 3%: open** | all pool volume: buys, cash-outs, bonds, trading | design | economy Draft 42 Table 6, §14 "Lock the liquidity", Commercial model |
| Founder as node; 633 pre-launch sites | earns as contributor on own entries | design; measured | economy Draft 42 Table 6, §13, §14; registry 22 Oct |
| Per-fetch fee, cache without expiry | repeat demand from new routes and site changes | design | economy Draft 42 Commercial model, §1; whitepaper Draft 55 |
| Relayer margin; gas per write | "a margin" over gas at TWAP, size not decided (Lewis, 19 Oct); 0% counted, 10% only as a test; ~$0.006 | open; measured | economy Draft 42 §9, §10, §14 |
| Entry bond; reserve budgets | $10 start, $2 floor; $50 + $20 a day, ~$51k over 24 months | proposal; design | economy Draft 42 §9, §10 |
| Treasury | 30%; thirds at $100k / $1M / $10M a month, 3 months each, 12-month cliff | design | economy Draft 42 §13 |
| Reuse, skill mix, buy and sell shares, site claims, own-route share, writes per fetch, dilution speed | 5; 10%; 80%; 50%; 20%; 0–90%; 1/1,000; 12–36 months | assumption | this model |
| Infrastructure | $1.1–1.3k/month; $194–505 after cuts | measured | wrangler + Codegraff, 9 and 14 Oct |
| Audit, legal | $40k, $20k one-off; team plans no counsel for now | assumption; decision | no quotes; economy Draft 42 §14 |
| Browser box; proxy; LLM prices | $0.08–0.23/h; $2–8/GB; $0.25–3 / $1.50–15 per M tokens | measured; external | Codegraff 1 Oct; 2026 price checks |
| Check minutes, MB, tokens, catch rate, payout lag | 3 min; 3 MB; 20k/1k; 50%; 1 week | assumption | this model |
| Replay first time | 42 of 100 sites | test | whitepaper §16 |
| Learn cost, relearn rate, free mix, demand curve | $1; 20%/month; 20:1; Zipf | assumption | this model |
| Survival cost | $15,000 a month all-in, team of 3 (team line $12,000; replaces $28k) | decision | Lewis 24 Oct |
| Fake-failure attack | 240/day: 96% → 2% of picks | sim | spec §29 |
| Simulations | 2,700 / 57,600 / 172,800 settings | sim | launch checklist, 22 Oct call |
| Suggested fetch price; 16 comparables; launch scenarios | $0.01; 0.00002–0.14 $/request; at $15k High month 4 / Mid, Low never in 6 years | external; model | `explainers/benchmarks/benchmarks.md` (32 sources, accessed 24 Oct) |
| Market size, rival price, share grid | $1.17B/yr, +18%/yr; ~0.15c/request | external; model | Business Research Co.; `explainers/market-share/share.py 15000` (`share-15k.json`) |
| Trading fee; FDRY volume | 3% of all volume, flat, company revenue; FDRY first 12 months (Jun 2025–May 2026, 20 pools) $10.99M = $330k a year; launch month $4.46M | decision; measured | Lewis 24 Oct; GeckoTerminal, `explainers/profit-view/fdry-first12.md`, `profit_v2.py`, `econ15.py` |
| The Graph fees and rewards; demand mechanisms | $446k/yr vs ~$8M/yr; grant + opt-in best | external, not re-checked; sim | 24 Oct research; `sim/demand-mechanisms-2026-10-24.md` |
| Arc; contract status | Circle validators, USDC freezable, payments public; 47 tests, not deployed | design; measured | economy Draft 42 §14; docs-align 24 Oct |
