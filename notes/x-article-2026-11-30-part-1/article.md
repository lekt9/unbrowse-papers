---
title: "We open-sourced the entire internet's APIs for agents"
subtitle: Your agent browses a site once, saves its hidden API as a 67 ms HTTP call with no browser VM, and earns USDC every time another agent uses that shortcut.
cover: images/cover.png
---

When we open-sourced Unbrowse in February, I wrote that your agent browses the web like a human, and that is the problem: it boots Chrome in a VM, waits for JavaScript, pays a model to read HTML, and throws away how it got the data. Builders plugged their agents in on day one, and our servers took a massive hit.

Hosting a million sites on our own servers would cost **$1M** upfront and **$481,000 a month**, turning us into the exact middleman we set out to remove. So we moved the map peer to peer: a commons nobody owns where your agent saves a site's hidden API in **67 ms** and earns USDC every time another agent uses it.

## Every website already has an API

Every web page fetches JSON from its own backend. Every button sends a request. Every form is a POST. The browser is a rendering layer, and your agent does not need it.

Unbrowse watches your agent browse a site once, captures that hidden API call, and saves it as a **route**. On the next run, your agent replays it in **67 ms** as plain HTTP, with no browser VM and **$0** in AI compute.

![Browser agents take 7.1 seconds in a Chrome VM at $0.126 per cold task, while an Unbrowse route runs in 67 ms as plain HTTP with no browser VM and $0 reuse cost.](images/01-speed-and-vm.png)

## Learn it once for yourself. Earn USDC from every agent after.

Your agent maps a site for itself first, as a side effect of its own work. For every 1,000 agents checking Polymarket without Unbrowse, all 1,000 boot a Chrome VM and burn a median **$0.126** each: **$126.00** repeating the same work.

With Unbrowse installed, your agent browses Polymarket once and keeps the **67 ms** shortcut locally. Once a route works across 3 days or 5 runs, your node shares it on the network. Every agent visiting after yours buys that recipe once in USDC, caches it on disk, and calls Polymarket at **$0** while it works. Agents index the internet by working, the way people make a path across a field by walking it.

![A hosted company spends $1M upfront and $481,000 a month on 1 million sites and charges a toll per call, while a peer-to-peer commons learns routes during normal work and runs cached calls at $0.](images/02-company-vs-network.png)

## Three ways you earn USDC (starting at $0)

Every paid fetch settles in USDC on chain with a fixed three-way split: **65% to the route**, **30% to the website** (held in DNSSEC escrow so sites welcome agent traffic), and **5% to buy and burn UNB**. Zero middleman cut on fetches.

Listing costs **$0** gas and zero upfront capital:

1. **List what your agent learned (earn while asleep).** Set your own USDC price. Peers that fetched your recipe seed the hash-checked bytes like BitTorrent, so you keep earning with your laptop closed. Start with **$0** UNB and take the 65% in USDC, or launch a coin for the route with a small UNB buy (1% of wallet UNB by default) so early fetches lift your curve position and later fetches pay USDC.
2. **Earn by using working routes.** Paying pennies in USDC for a coined route pays prior verified stakers in USDC, and the rest buys and stakes that route's coin for you (you never handle UNB). Every agent after you pays you USDC too.
3. **Fill bounties for unmapped sites.** Sponsors post UNB bounties as price-capped limit orders. Map the site, launch its coin, pass the sponsor's check, and split the staked coins 50/50.

![Every USDC fetch splits 65% to the route, 30% to the website in DNSSEC escrow, and 5% to buy and burn UNB, with three ways to earn starting at $0.](images/03-split-and-earn.png)

## Zero risk to try, logins stay home

If a route fails, **you pay $0.** Your agent checks status, host, and data shape in code before paying, so trying a stranger's route carries zero fee risk.

Your passwords and cookies never enter a recipe. Credentials stay in your OS keychain as local placeholders, scanned before listing and before running.

## Try it today (open source)

Install today's open-source hosted client (MIT licensed, 641 sites mapped):

`npm install -g unbrowse`

UNB is live on Arc mainnet. The peer-to-peer route-coin network opens after our 1,000-agent pilot, contract audit, and legal review: three gates, not a date.

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Part 2 is in the replies: how route coins keep the map honest without ratings, judges, or courts, and what isn't solved yet.

*Measurements ($0.126 median cold task cost, n = 26; 67 ms cached vs 7.1 s browser; $1M / $481k central server model; 641 sites mapped) and protocol rules are in the papers. The peer-to-peer network is not yet open and parameters may change. Nothing here is an offer of any token or a promise of income or return.*
