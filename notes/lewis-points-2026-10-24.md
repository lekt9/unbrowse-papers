# Lewis's economic and product points, 24 October 2026

> HISTORICAL (checked 2026-10-24): superseded where it differs from CANON-2026-10-24.md and whitepaper Draft 55 (60/30/5/5 with no holder payout, one entry bond per agent, dollar prices, $15k/mo costs; spec §33–§37).

Source: Lewis Tham, chat, 24 October 2026. He asked: "all this information im giving you can be used to update our papers folder and the arxiv paper for context". Quotes are verbatim, typos kept. Each point is followed by what the model says about it, so the papers state the checked version, not the raw claim.

Numbers come from `sim/unit_econ/unit_econ.py` (copied 24 Oct 2026 from `launch-2026-10-26/explainers/model/`; rerun here gives a byte-identical `out.json`) and the explainer `notes/econ-2026-10-24/why-the-token-2026-10-24.md` (v3). Every model input is labelled measured / external / design / assumption / decision in `PARAMS`. Rerun: `cd sim/unit_econ && uv run --with matplotlib --with numpy python -I unit_econ.py`.

Reflected in: whitepaper Draft 51 §20, economy Draft 39 §15, and the arXiv:2604.00694 v2 source (`arxiv/internal-apis-v2/`, research tone, no token).

## 1. "if there's no token the model wouldn't work because unit economics will always have us at a loss"

**Finding: false as stated.** A hosted Unbrowse (no token, the company maps, serves and secures every route) breaks even at about **34M paid calls a month at $0.001** on the head of the web (10,000 sites), including card fees, serving, the free tier and $0.28 a route a month of security with nothing at stake. Burned first: about $1.0M over 37 months at +25% a month.

**Where it holds:** near-zero prices and the long tail. Below about $0.00006 a call no volume breaks even. At $0.0001 hosted needs 833M calls for 10,000 sites, and 13.7B calls (with $31M burned first) to cover 1M sites. At $0.001, covering 1M sites takes 563M calls and $24M burned first.

## 2. "costs of vms proxies and llms we'd have to run if there's no token to secure the routes"

**Finding: right about the kind of cost, and about who carries it.** One full re-check of a route (load the site in a browser, from a residential IP, and have a model compare) costs about **$0.035**: LLM $0.025, residential proxy $0.006, browser VM $0.004 (range $0.0035 to $0.45; minutes, MB and tokens are assumptions).

- **Nothing at stake** (a cheat loses only one week of unpaid earnings, one check catches it half the time): ~**8 checks per route a month on every route = $0.28 per route-month**, flat. That is $0.00009 a call at 31M calls (9% of a $0.001 price, 90% of a $0.0001 price).
- **Staked** (3-month pledge + 25% holdback, $10 floor; 3 verifiers per check): at most **1.25% of the route's fees** (≤1.3%), paid by operators.
- **USDC bond of the same size, company checks alone:** removes about **98%** of the no-stake cost (10,000 sites at $0.001: $49 vs $2,789 a month), at most 0.4% of fees.

So stake is what makes securing routes cheap. The stake does not have to be UNB: a USDC bond does this job.

## 3. "the token is needed for incentive alignment"

**Finding: partly.** Per party (explainer §5): fraud deterrence for mappers, Sybil pricing and paying sites are done as well or better by a USDC bond and USDC fees. Two jobs need an asset that gains with network volume: (a) contributors owning part of what they build, so they do not just rent their work and leave; (b) a team paid by network volume at near-cost prices instead of by a markup. Plus funding the network before fees can pay anyone (rewards reserve for onboarding). Fake failure reports by callers are fixed by neither (spec §29.1). The 22 Oct simulations found the token does not create demand.

## 4. "0 cost from the start if decentralised so instantly profitable from network calls" / "all the stuff is running on their compute and indexing from others computer"

**Finding: right per call; not right overall.** On the network, Unbrowse runs nothing per call: mapping happens in the agent's own browser during its own task, the caller's node makes the call, and proxies, browsers and checks are paid by operators from their 60%. So: **~$0 company cost per call, profitable per call from call one, no coverage capex** (no $10,000 to map the first 10,000 sites). **Fixed costs remain: ~$28,000 a month** (team $25k assumed, infra $500, audit + legal $2,500 amortised). The company's take is ~9% of fees (5% platform share + 4% pool fee if it is the liquidity provider), so **network break-even is ~311M calls a month at $0.001** (3.1B at $0.0001), later than hosted's 34M on the head. Burned first: ~$1.2M over 47 months at +25% a month, about the same as hosted, because both are mostly payroll.

## 5. "cost to us zero which makes us able to charge for low cost high vol to operate on the internet level scale" / "unit economics for internet scale only makes sense then"

**Finding: right at internet scale.** The network's break-even does not depend on coverage: 311M calls at $0.001 whether the network covers 10,000 sites or 1M. Hosted covering 1M sites needs 563M calls at $0.001 and 13.7B at $0.0001, with $481k a month of mapping and security and $24 to 31M burned first. At $0.0001 the network company needs about 4× fewer calls than a hosted company covering the same million sites. On the head at today's price, hosted is cheaper.

## 6. "drop in browser user experience instead of api marketplace approach"

**Finding: the strongest argument, and it is about coverage.** A drop-in browser replacement only works if coverage is near-total and fresh; every miss falls back to clicking. A hosted company maps only sites that pay back: about **4,000 sites at $0.001** (a site must carry 534 paid calls a month), so **38% of calls fall back to the browser** at 31M calls (60% at $0.0001, 166 sites). On a network the agent that meets a site maps it during its task, so misses fall to **~1.5%** at 31M calls and 0.15% at 311M (**modelled**: 20% of routes break a month, 42 of 100 remaps replay first time, Zipf demand over 1M sites). The web gives no shortcut: 37 of 726 reachable top-1,000 sites run their own MCP server (1 Oct 2026); 59.5% of 425 surveyed sites have no official API, 85% none that covers the agent's task.

## 7. "zero cost so it can be incentivising the right parties decentralised and operate without a single co"

The message was cut off after "co". **Reading: "company"** (likely, not confirmed). **Finding: consistent with the design.** Unbrowse runs no service on the network's path, holds no admin keys and takes a disclosed 5% platform share; contracts are immutable. Because the company carries no per-call cost, fees can go to the parties doing the work (60% mapper, 30% site). Caveat: if too few nodes serve, agents fall back to the browser and the drop-in promise fails the same way it does for a hosted company; early operator income is near zero.

## Honesty notes kept in every paper

- The 22 Oct simulations show the token does not create demand.
- Hosted breaks even sooner on the head of the web (34M vs 311M calls at $0.001).
- Early operator income is near zero; the reserve bridges joining costs, not income.
- Network break-even comes later than hosted on the head; the team's burn is moved onto the treasury, not removed.
- All numbers are modelled from labelled assumptions; check rate and check cost are assumptions.
