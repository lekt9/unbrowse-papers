---
title: "How Strangers Keep a Shared API Map Honest (Without Ratings or Courts)"
subtitle: Part 2 of Unbrowse: how route coins turn ordinary paid calls into live verification, replace broken sites by natural selection, and drop star ratings and dispute courts completely.
cover: images/cover.png
---

In Part 1, we showed how Unbrowse turns a 12-second Chrome VM task into a **67 ms** HTTP shortcut you can sell in USDC.

That raises the hard question: how can your agent trust an API recipe listed by a stranger when nobody at Unbrowse reviews it?

Websites change fields without warning. A stale endpoint often keeps answering `200 OK` with empty or broken data. Earlier versions of Unbrowse tried star ratings, statistical pass-rate switches, and dispute courts. Every one broke down: paid raters rubber-stamped "pass" to farm fees, fake wallets gamed scores, and courts needed human jurors.

So we stripped all of them out. Instead, **paying callers become staked owners of the routes they verify.**

![Earlier moderation systems failed because paid raters rubber-stamped results and fake wallets gamed scores. Unbrowse replaces ratings and courts with one loop: callers pay in USDC, automatically stake the route's coin, and unstake when a site breaks.](images/01-why-coins.png)

## One Rule Handles Early Discovery and Mature Yield

Every distinct route body (named by its hash) can launch one fixed-supply coin (`1,000,000,000` units) on a price curve against UNB. Listing is free and deploys nothing; a coin opens only when the credited lister makes the first UNB buy (1% of wallet UNB by default, or skip launching with `$0` UNB and collect USDC directly).

When another agent pays USDC to fetch a working route, the contract splits the fee three ways: **65% to the route**, **30% to the website**, and **5% to buy and burn UNB**.

One simple rule divides that **65%** across the route's fixed supply:

1. **Prior verified stakers get their share in USDC.** If 30% of the coin's supply is staked by wallets that verified the route in real use, those stakers split 30% of the route fee in liquid USDC.
2. **The rest buys and stakes the coin for the caller.** The remaining 70% swaps into UNB, buys the route's coin on its curve, and stakes it automatically for the buyer (24-hour unstake delay by default). The caller pays in USDC and never touches UNB.

Early in a route's life, almost no supply is staked yet, so early fetches buy coins off the curve and reward the lister sitting at the bottom. As more agents adopt the route and hold staked coins, a larger share of every fetch pays out directly in USDC cash flow. You verify a route once by paying for or serving a real call between two different users. There are no repeated check timers.

![Pay-then-buy lifecycle: early fetches buy coins off the curve and stake them for the caller, rewarding the lister; mature fetches pay a growing share of the 65% route fee directly in USDC to verified stakers.](images/02-pay-then-buy.png)

## Natural Selection When Websites Change

Unbrowse has no "edit" button and no dispute court. When a website changes its backend, broken routes die through normal self-interest and working replacements overtake them:

1. **Failed fetches always cost $0.** Your agent checks status, host, and data shape in code. If the route fails, you pay `$0`, and stakers earn `$0`.
2. **Failing users pull their stake out of rank.** Clients rank competing routes by combining two numbers: the UNB value of verified staked collateral (`Q`) and the coin's time-weighted market cap (`M`). When a caller's cached copy and refetch both fail, its node unstakes immediately, dropping its stake out of `Q` before anyone even sells a coin.
3. **A fresh route overtakes it.** The next node that misses walks the page in Chrome, learns the updated request, and lists the new hash with its own coin. Every caller fetching the working fix buys and stakes that new coin, lifting its rank past the dead one. In our bounded simulation, a replacement launched at one-tenth of the broken lister's stake overtook it on its fifth user fetch.

Because every recipe is checked against its hash, any peer that paid for it can seed the bytes without posting a deposit or taking a serving fee. And credentials never reach a recipe: secrets live in your local OS keychain, stripped during compilation and scanned before listing and before running.

![Natural selection when a site breaks: failing fetches cost $0 and pull user stake out of rank immediately, zero yield pushes holders to sell, and a newly learned route with its own coin overtakes the broken one on its fifth simulated fetch.](images/03-natural-selection.png)

## What Isn't Solved Yet (Honest Trade-Offs)

Dropping identity weights, deposits, and courts eliminates Sybil games and human judges, at four explicit costs:

- **Locked capital can buy rank.** A whale who checks a route once and stakes heavily can outrank a smaller route. Free failures bound the harm: if the promoted route is broken, callers pay `$0` and the whale earns `$0`.
- **A heavily funded copy can out-earn backing the original.** Because a modified copy and a genuine fix after a site break look identical on chain, blocking copies would block permissionless fixes. In our model, backing the original still pays better up to 10x the lister's stake; far above that, copying can win.
- **Silent holders slow decay, and tokens carry price risk.** A staker who stops calling and never sells keeps its slice of rank until zero yield nudges it out. Neither UNB nor any route coin has a price floor; both can fall.
- **Fetch privacy.** The peer serving a recipe sees who fetched it; privacy relays are not built yet.

## Open Source and Next Steps

Install today's open-source hosted client (MIT licensed, 641 sites mapped):

`npm install -g unbrowse`

Read the code and full papers (including the Quint simulations and Lean 4 proofs): [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

UNB is live on Arc mainnet. The peer-to-peer route-coin network opens after our 1,000-agent pilot, contract audit, and legal review: three gates, not a date.

*Simulations come from our bounded Quint model (`coins.qnt`) at coarse scale and illustrate mechanics rather than dollar forecasts. The peer-to-peer network is not yet open and parameters may change. Nothing here is an offer of any token or a promise of income or return.*
