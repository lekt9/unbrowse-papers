# A hosted Unbrowse can be a business on the top few thousand sites. Only a network can be a drop-in browser for the whole internet.

For Samuel Chong · 24 Oct 2026 (v3: adds the company side of the network, the drop-in browser argument, and the company's exact take) · prepared for Lewis Tham, Unbrowse · Draft, internal. Model: `explainers/model/unit_econ.py` (every input labelled; sources at the end).

## Short answers

**Why a network at all?** Unbrowse is meant to replace the browser, not sit beside it. An agent goes to any site it would have browsed, signed-in ones included, and gets an API call instead of clicks. That promise breaks on every site with no route. A hosted company only maps sites that pay back (about **4,000 at $0.001**), so **38% of agent calls** still go back to clicking. A network maps sites as agents browse them, so the misses fall to **~1.5%** (modelled). The drop-in experience depends on the network (§1).

**What does Unbrowse earn on a network call?** **5% of the fee** (the platform share, decided 24 Oct, paid in UNB), plus the **4% pool fee** on the UNB bought for that call, since the founder provides the pool. About **9% of fees**: **$0.00009 a call at $0.001, $0.000009 at $0.0001** (§3).

**What does a network call cost Unbrowse?** **About $0.** The agent that needed the site maps it in its own browser, during a task it was doing anyway. The caller's own node makes the call from its own machine. Proxies, browsers and any checks are paid by operators from their 60% share. So the company is **profitable per call from the first call, with no coverage capex**: no $10,000 to map the first 10,000 sites, no $0.28 a route a month to secure them.

**When does the company break even overall?** When its take covers what still costs money: team, infrastructure, audit and legal, about **$28,000 a month**. That is **~$311,000 a month of fees: 311M calls at $0.001, 3.1B at $0.0001**, the same whether the network covers 10,000 sites or a million. Hosted is cheaper on the head: **34M calls** at $0.001. Hosted loses at internet scale: covering 1M sites takes **563M calls at $0.001 and 13.7B at $0.0001**, and **$24–31M** of losses first (§2).

**Does UNB create the demand?** No. Our 22 Oct simulations found paid usage drives everything; token settings did not move it (§6). A USDC bond does most of the security job. The token's own jobs are **ownership** (contributors and the team own part of what they build) and **funding the network before fees can pay anyone**: the 20% rewards reserve pays newcomers' joining costs, and the 30% treasury unlocks only as strangers pay.

**What is true today:** revenue **$0**, card payments off, contracts on **Arc** (Circle's chain, gas in USDC) built and tested, **not deployed**.

## 1. Why the product needs this: a drop-in browser, not an API marketplace

The developer adds Unbrowse once. Their agent keeps doing what it did: go to a site, find a thing, fill a form. Where a route exists, the click path becomes one API call, often behind the user's own sign-in, with cookies kept on their machine. There is nothing to choose, list or integrate. That only works if coverage is near-total and fresh. Each miss falls back to slow clicking, and an agent that sometimes works fast and sometimes crawls is not a replacement for the browser.

The web gives no shortcut. **Only 37 of 726** reachable top-1,000 sites run their own MCP server (1 Oct 2026), and **59.5% of 425 sites** surveyed have no official API at all (85% have none that covers the agent's task). An API marketplace (RapidAPI, the Apify Store, MCP registries) covers what someone chose to list, and makes the developer search, pick, sign up, integrate and pay per provider. A hosted Unbrowse behaves like a marketplace by economics: it maps the sites that pay back and leaves the rest.

| | API marketplace | Hosted Unbrowse | Unbrowse network |
|---|---|---|---|
| Coverage | What a provider chose to list and maintain | Sites that pay back: ~4,000 at $0.001, 166 at $0.0001 (31M calls a month) | Every site an agent has browsed |
| Who does the work | Each provider builds and runs its own API | Unbrowse maps, serves and checks every route | The agent that met the site, during its own task; the caller's node serves |
| What the developer does | Search, choose, sign up, integrate, pay per provider | Nothing after install | Nothing after install |
| On a miss | No listing: write a scraper or give up | Back to clicking: **38% of calls** | Agent browses once; that visit maps the route: **~1.5% of calls** |
| Signed-in sites | Rarely: the provider would need your account | Route shared, sign-in stays local | Same |

*Network miss rate is modelled: 20% of routes break a month, each break costs a browser visit to remap, 42 of 100 remaps replay first time, Zipf demand over 1M sites at 31M calls. It falls as volume grows (0.15% at 311M).*

## 2. Low price, high volume: what each path needs at internet scale

| | Hosted, 10k sites, $0.001 | Hosted, 10k sites, $0.0001 | Hosted, 1M sites, $0.001 | Hosted, 1M sites, $0.0001 | **Network, any coverage** |
|---|---|---|---|---|---|
| Company cost of one call, before team | $0.00024 | $0.000069 | $0.00095 (95% of price) | $0.000098 (98%) | **~$0** |
| Mapping + securing routes, a month | $4,814 | $4,814 | $481,375 | $481,375 | **$0** |
| First-learn capex | $10,000 | $10,000 | $1,000,000 | $1,000,000 | **$0** |
| Sites covered at a profit (31M calls) | 4,045 | 166 | all, at a loss until break-even | all, at a loss | every site agents browse |
| Share of calls back to the browser | 38% | 60% | ~0% | ~0% | ~1.5% at 31M, 0.15% at 311M |
| **Company break-even, paid calls a month** | **34M** | **833M** | **563M** | **13.7B** | **311M at $0.001; 3.1B at $0.0001** |
| Cash burned first (from 10k calls, +25% a month) | $1.0M, 37 months | $1.5M, 51 months | $24M, 50 months | $31M, 64 months | **$1.2M, 47 months ($0.001); $1.5M, 57 months ($0.0001)** |

*Hosted rows include card fees, serving, the free tier and the cost of securing routes with nothing at stake (§4). Hosted 1M-site rows assume all sites are mapped from month one. The hosted price floor, below which no volume ever breaks even, is ~$0.00006 a call.*

Read across: on the head of the web at today's price, **hosted breaks even sooner (34M vs 311M calls)** because it keeps ~90% of each call and the network company keeps ~9%. The cash burned first is about the same (~$1.0M vs ~$1.2M), because in both it is mostly payroll. What changes with coverage and price is only the hosted column: covering a million sites costs it $481k a month and $24–31M of losses; at $0.0001 the network company needs 4× fewer calls than a hosted company covering the same million sites. Hosted works for the head. Only a network covers the whole internet at near-zero price.

![Break-even paid calls per month by price](model/breakeven.png)

*Hosted company: paid calls a month needed to break even, by price and team cost, before security costs (log axes). Orange: all real usage today.*

## 3. The company's take on a network call, exactly

| Source of company income | Rate | Per call at $0.001 | Per call at $0.0001 | Status |
|---|---|---|---|---|
| Platform share of each detail fee | 5% | $0.00005 | $0.000005 | decided 24 Oct; whitepaper Draft 50. Paid in UNB: cash only once sold through the pool |
| Pool fee on the UNB bought for the call (founder is the LP) | 4%, 3% at 20K daily agents | $0.00004 | $0.000004 | decided 24 Oct; assumes payers buy UNB with dollars once per call; cash-outs and speculation not counted |
| **Total** | **~9% of fees (8% after 20K DAU)** | **$0.00009** | **$0.000009** | |
| 30% treasury (team and investors) | thirds unlock at $100k, $1M, $10M a month of paid fees from unlinked, audited payers, 12-month cliff | — | — | a UNB asset with no price yet; not counted as cash |
| Operating routes or nodes itself | as any operator | — | — | not counted |

There is **no per-call cash fee in dollars**: the platform share arrives in UNB and must be sold to pay salaries. Unbrowse writes the code, holds no admin keys and runs no service on the network's path (Draft 50).

**Fixed costs that remain.** Team $25,000 a month (assumption; tested $0–60k). Website, docs, keys and search $500 (measured $194–505 after the 14 Oct cuts). Contract audit (~$40k, no quote) and Singapore legal opinion (~$20k, no quote) spread over 24 months: $2,500. Sponsored first writes, lent partner bonds and trial credits: $0 to the company, paid from the 20% rewards reserve minted at launch, for at most 24 months ($50 a day gas budget; $1,500 a month if the company fronts it). **Total ~$28,000 a month.**

| Break-even, paid calls a month ($28k fixed) | At $0.001 | At $0.0001 |
|---|---|---|
| **5% platform share + 4% pool fee (decided)** | **311M** | **3.1B** |
| 5% + 3% pool fee (after 20K daily agents) | 350M | 3.5B |
| 2% platform share + 4% pool fee | 467M | 4.7B |
| 5% platform share, no pool income | 560M | 5.6B |
| 2% platform share, no pool income | 1.4B | 14B |
| Pool fee only, no platform share | 700M | 7.0B |

At $0.0001: team $0 → $60k moves break-even 0.33B → 7.0B; half the pool fee lost to a launch loan, or half of payers already holding UNB, → 4.0B. At the treasury milestones, the take is **$9k a month at $100k of fees** (short of $28k), **$90k at $1M** and **$900k at $10M**. Between first fee and ~$311k a month, the team is funded by what the company holds, which is the treasury's job.

## 4. Securing routes: the cost a hosted company carries alone

A route can be wrong without failing. The caller's check on every call catches a broken route (a broken call is not charged). It does not catch plausible but wrong data, or a route that shows checkers the right data and callers the wrong data. That takes a proper re-run: load the site in a browser, from an IP the site treats as a real user, and have a model compare. One re-run costs about **$0.035** ($0.025 model tokens, $0.006 residential proxy, $0.004 browser box; range $0.0035–$0.45).

A cheat stops paying when what it earns before a check catches it is less than what it loses when caught. If one check catches a cheat half the time (assumption, tested 20–90%), checks a month = earnings ÷ (0.5 × amount at stake).

| Regime | At stake when caught | Checks per route a month | Security cost |
|---|---|---|---|
| **(a) Hosted, nothing at stake.** Company verifies alone | One week of unpaid earnings | **8, on every route** | **$0.28 per route a month, flat**: $0.00009 a call at 31M calls (9% of $0.001; 90% of $0.0001; 9× the price at 1M sites) |
| (a′) Hosted, USDC pledge + holdback | 3.25 months of earnings, ≥ $10 | ≤ 0.6 | ≤ 0.4% of fees |
| **(b) Network, staked** (22 Oct call: 3-month pledge, 25% holdback, $10 floor) | same, in UNB | **≤ 0.6**, near 0 on small routes | **≤ 1.3% of fees**, paid by operators; $0.000005 a call at $0.001 |
| (b′) Network, 24 Oct design ($10 entry bond + 14-day vesting) | $10 + 2 weeks of earnings | up to 4.3 on popular routes | ≤ 1.3% of fees |

![Security cost per route by route size](model/security.png)

*Monthly security cost of one route against its fees. With nothing at stake (red) every route costs $0.28, so small routes cost more to secure than they earn. With a stake, cost scales with what there is to steal.*

This is what shrinks the hosted long tail: a site must carry **534 paid calls a month** to be worth keeping (225 before security), so at 31M calls the company covers **4,045 sites, not 9,615**. **Limits:** all check counts rest on one assumed catch rate, and the check cost on assumed minutes, megabytes and tokens; at the worst of every range (a) costs $67 a route a month. Routes behind a sign-in, or that change state, cannot be re-run by third parties in any regime: they rest on the caller's check and the stake. The 60/30/5/5 split has no line paying verifiers: up to 1.3% of fees would come from the mapper's 60% or the platform's 5%.

## 5. Who carries which cost, and who would cheat

| Cost | Hosted company | Network (Draft 50, 24 Oct decisions) |
|---|---|---|
| First learn of a site | Unbrowse's cloud browser, ~$1 a site, up front | The agent that needed the site, during its own task; it earns 60% of later fees |
| Relearning after a site changes | Unbrowse | Whoever wants the calls back; a broken entry loses its calls to a working one |
| Serving each call | Unbrowse servers and proxies | The caller's own node, from its own machine |
| Securing routes | Unbrowse, $0.28 a route a month | Operators from fees, ≤ 1.3%; fraud burns the bond and unvested earnings |
| Paying the site | Nothing | 30% of each fee, held for the site until it claims |
| The team | Payroll, from a ~90% margin | 5% platform share + pool fee, and the treasury as paid volume arrives |

| Party | Would… | What stops it | Could a USDC bond do it? |
|---|---|---|---|
| Mappers | Publish junk or plausible-but-wrong routes | Paid only on calls that pass; provable fraud burns the bond and all unvested earnings on every route of that agent | **Yes** |
| Sybil farms | Spin up thousands of agents for newcomer perks | Entry bond priced by join rate (avg $41 each at +1,000 joins a day) | **Yes** |
| Callers | Fake failures to sink a rival (sim: 240 a day take the best route from 96% to 2% of picks) | Not fixed by any stake: payers post none. Fix: count failures only from verified people (spec §29.1) | Neither |
| Insiders | Wash calls to hit treasury milestones | Only paid volume from unlinked, audited payers counts; paying yourself on your own domain loses 10% (burn + platform) | Not needed |
| The team | Keep a markup instead of letting price fall | Price is a free market; the team earns a share of volume, and its treasury unlocks only on strangers' payments | **No**: needs an asset that gains with network volume |
| Contributors | Rent their work, leave for a better-paying network | Earned, vested UNB for routes that get paid use | **No**: USDC pays for work; it cannot give a share |

A UNB bond is weaker than USDC in a crash: bonds are fixed in UNB, so an 80% fall cuts their deterrent by 80% (open item C7).

## 6. What the token does, what it does not, and what can go wrong

**It does not create demand.** On 22 Oct we ran three simulations of the economy (2,700, 57,600 and 172,800 settings; the first over 200 simulated years). Paid usage grew 11–12× in every token setting. In the best setting, price added 0.5 points to a 9.5% chance of a lasting lift. The biggest lever was not a token setting: when each mapped site unlocks more paying use, the odds rose to 15.5% and usage to 21×. Settling in UNB failed the stable-price check (customer cost swung up to 280%); the best passing setting settled in USDC.

**Jobs that need a token:** contributors owning part of the network they build; a team paid by network volume at near-cost prices instead of by markup; funding the network before fees can pay anyone (reserve-paid first writes, partner bonds and trial credits, so joining costs newcomers and the company no cash). **Jobs a USDC bond does as well or better:** fraud deterrence, Sybil pricing, paying sites.

**Network risks.** The company's zero cost per call is only true if operators show up. Early fees are near zero, so early operator income is near zero too. The reserve bridges the cost of joining (sponsored writes, lent bonds, trial credits), not income: it never matches earnings, and it ends within 24 months. Mappers carry little extra cost because they map during their own tasks, but separate pay for holding and serving routes was removed on 24 Oct and is still open (§18). If too few nodes serve, agents fall back to the browser and the drop-in promise fails the same way it does for a hosted company. The team's burn before break-even is not removed: it is moved onto the treasury.

## 7. What is true today

- Revenue **$0**. Card payments off. 14 days to 12 Oct: 8,291 visitors, 90 signups, 44 first successful calls, 0 paid; all real users ~150 calls a month.
- Settlement contract built and tested (47 tests pass), **not deployed**, not audited.
- 24 Oct decisions: split **60% mapper / 30% site / 5% burned / 5% platform**; pool fee 4% → 3% at 20K daily agents; FDRY airdrop dropped, its 10% moved into the rewards reserve (now 20%); one entry bond per agent; token Thu 29 Oct, product Tue 3 Nov. Open: whether the team's 30% is a usage-unlocked treasury or a locked dev-wallet buy.
- Nothing here is a price or return forecast for UNB.

## Sources

| Number | Value | Kind | Source, date |
|---|---|---|---|
| Hosted price | $0.001 per verified call; 500 free a month | measured | unbrowse.ai/pricing; fact sheet §1, 22 Oct |
| Revenue, funnel, usage | $0; 8,291 → 90 → 44 → 0 paid; ~150 calls/month | measured | prod admin API, 14 days to 12 Oct |
| Sites with own MCP; no official API | 37 of 726 (1 Oct); 59.5% of 425 (85% not covering the task) | survey | whitepaper D49 §1; fact sheet (two metrics, one survey) |
| Split, platform share, pool fee, reserve 20%, unlinked-payer unlock | 60/30/5/5; 5%; 4% → 3% (22 Oct checklist said a new 2% LP; Draft 50 says 3%); ≤ 24 months | decision | Steve 24 Oct 02:03 SGT, Lewis approved; whitepaper Draft 50 (commit 28a4ce3) |
| Company income sources; no service on path; fees settle in UNB | platform share, pool fee, treasury, own routes | design | whitepaper Draft 50 |
| Treasury | 30%; thirds at $100k / $1M / $10M a month paid fees, 12-month cliff | design | whitepaper Draft 50; fact sheet |
| Pool turnover, LP share | 1.0 (0.5–1.9); 100% (50% under a draft launch loan) | assumption | this model; legal research 22 Oct (unverified) |
| Infrastructure | $1.1–1.3k/month; $194–505 after cuts | measured | wrangler + Codegraff, 9 and 14 Oct |
| Audit, legal | $40k, $20k one-off | assumption | no quotes in hand |
| Browser box; proxy; LLM prices | $0.08–0.23/h; $2–8/GB; $0.25–3 / $1.50–15 per M tokens | measured; external | Codegraff 1 Oct; 2026 price checks; list prices |
| Check minutes, MB, tokens, catch rate, payout lag | 3 min; 3 MB; 20k/1k; 50%; 1 week | assumption | this model |
| Pledge, holdback; entry bond, vesting | 3 months, 25%; $10, 14 epochs | decision; proposal | 22 Oct call; staking one-pager 24 Oct |
| Replay first time | 42 of 100 sites | test | whitepaper §16 |
| Learn cost, relearn rate, team, free mix, demand curve | $1; 20%/month; $25k; 20:1; Zipf | assumption | this model |
| Fake-failure attack | 240/day: 96% → 2% of picks | sim | spec §29 |
| Simulations | 2,700 / 57,600 / 172,800 settings | sim | launch checklist, 22 Oct call |
| Arc; contract status | gas in USDC; 47 tests, not deployed | design; measured | whitepaper Draft 50; docs-align 24 Oct |
