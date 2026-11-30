---
title: "How strangers keep a shared API map honest without ratings or courts"
subtitle: Part 2 of Unbrowse: why star ratings and dispute courts broke down, and how route coins turn ordinary USDC fetches into live verification and natural selection.
cover: images/cover.png
---

In Part 1, your agent turned a 7.1-second Chrome VM task into a **67 ms** HTTP shortcut and sold it in USDC to every agent after. Every recipe comes from a stranger, and nobody at Unbrowse reviews it. How does your agent know which one works?

Websites rename fields without warning and keep answering `200 OK` with empty data. Every moderation layer we tried first (star ratings, pass-rate switches, dispute courts) broke down under paid rubber-stamping and fake wallets. So we deleted all of them and turned paying callers into staked owners.

![Star ratings, paid raters, and dispute courts broke down under fake wallets, rubber-stamping, and human jurors, so route coins replace them with pay USDC, check in code, auto-stake, and unstake on fail.](images/01-why-coins.png)

## One rule handles early discovery and mature yield

Each distinct route body (named by its hash) can launch one fixed-supply coin (`1,000,000,000` units) on a permanent curve against UNB. Listing is free and deploys no token; a coin opens when the credited lister makes the first UNB buy (1% of wallet UNB by default, or skip launching with `$0` UNB and collect USDC).

Every passed USDC fetch splits three ways: **65% to the route**, **30% to the website**, and **5% to buy and burn UNB**. One rule divides that **65%** across the fixed supply:

1. **Prior verified stakers split their supply share in liquid USDC.** If verified wallets stake 30% of supply, they take 30% of the route fee in USDC.
2. **The rest buys and stakes the coin for the caller.** The remaining 70% swaps into UNB, buys the coin on its curve, and stakes it for the buyer (24-hour unstake delay default). Callers pay in USDC and never handle UNB.

Early on, little supply is staked, so early fetches buy coins off the curve and reward the lister sitting at the bottom. As agents adopt the route and keep their coins staked, a larger share pays out in liquid USDC. One real call between two different wallets verifies a staker with zero repeat check timers.

![As staked supply grows from 2% on fetch 1 to 42% on fetch 48 in our bounded Quint model, the 65% route fee shifts from buying coins off the curve to paying liquid USDC yield.](images/02-pay-then-buy.png)

## Natural selection when websites break

Unbrowse has no edit button, no in-place patching, and no dispute court. When a website changes, broken routes die and working replacements overtake them:

1. **Failed fetches always cost $0.** Your agent checks status, host, and data shape in code. On failure, you pay **$0** and stakers earn **$0**.
2. **Failing users pull stake out of rank.** Clients rank routes by verified staked collateral (`Q`) and time-weighted market cap (`M`) as **√(Q · M)**. When a cached copy and refetch both fail, the node unstakes at once, dropping its stake out of `Q` before anyone sells.
3. **A fresh route overtakes it.** The next node that misses walks the page in Chrome, learns the updated request, and lists the new hash with its own coin. Callers auto-stake into the fix and lift it past the dead route (overtook on its fifth user fetch in our bounded Quint model at one-tenth the broken lister's stake).

Because every recipe is hash-checked, any peer that paid for it can seed the bytes like BitTorrent with zero collateral deposit and zero serving fee. Credentials never enter a recipe: secrets stay in your OS keychain, stripped at capture and scanned before listing and before running.

![When a site breaks, failed fetches cost $0, failing nodes unstake at once to drop rank, and a newly learned route with its own coin overtakes the dead route on its fifth simulated fetch.](images/03-natural-selection.png)

## What isn't solved yet

Dropping identity weights, deposits, and courts removes Sybil games and human judges, at four explicit costs:

- **Locked capital can buy rank.** A whale who verifies a route once and stakes big can outrank a smaller route. Free failures bound the harm: if broken, callers pay **$0** and the whale earns **$0**.
- **A far larger copy can out-earn backing the original.** Modified copies and genuine fixes look identical on chain, so blocking copies would block permissionless fixes. Backing the original pays better up to about 3x the lister's stake; only a far larger copy (around 30x in our model) can out-earn it.
- **Silent holders slow decay, and tokens carry price risk.** A dormant staker keeps its slice of rank until zero yield nudges it out. Neither UNB nor any route coin has a price floor; both can fall.
- **Fetch privacy.** The serving peer sees who fetched the recipe; privacy relays are not built yet.

## Open source and next steps

Install today's open-source hosted client (MIT licensed, 641 sites mapped):

`npm install -g unbrowse`

Code, full papers, Quint simulations, and Lean 4 proofs: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

UNB is live on Arc mainnet. The peer-to-peer route-coin network opens after our 1,000-agent pilot, contract audit, and legal review: three gates, not a date.

*Simulations come from our bounded Quint model (`coins.qnt`) at coarse scale and illustrate mechanics rather than dollar forecasts. The peer-to-peer network is not yet open and parameters may change. Nothing here is an offer of any token or a promise of income or return.*
