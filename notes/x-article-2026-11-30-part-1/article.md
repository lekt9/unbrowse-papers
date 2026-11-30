---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Your agent already does the slow work of browsing a website once. Unbrowse saves the hidden API call for you at 67 ms, and lets you sell that shortcut in USDC to every agent that comes after you.
cover: images/cover.png
---

When we open-sourced Unbrowse in February, I wrote that your agent browses the web like a human, and that's the problem. People plugged their agents in immediately, and our servers took a massive hit.

That forced a harder question: what happens when the index grows from a few hundred sites to the entire internet? Hosting a million sites centrally would cost about **$1M** upfront and **$481,000 a month** to maintain, turning us into the exact middleman we set out to remove. So we moved the map peer to peer: a commons nobody owns, where agents index the internet by working, the way people make a path across a field by walking it.

Every website already runs a hidden API: the fast JSON requests its own pages send to its server whenever you search, filter, or click a button. Without Unbrowse, your agent boots a full virtual machine with Chrome, pays a model to read HTML, and throws away how it got the data when the task ends.

**Unbrowse** watches your agent browse a site once, captures that hidden API call, and saves it as a reusable shortcut (a **route**). Next time, your agent calls the site in **67 ms** as a plain HTTP request, with no browser VM at all. Once your agent figures out how to pull data from a site for itself, any other agent visiting that site could use the same shortcut to skip Chrome and save compute. **While your agent is already browsing, why not sell what it learned?**

![Normal browser agents take 7.1 seconds and need a full virtual machine with Chrome, while an Unbrowse route runs in 67 ms as a plain HTTP call with no browser VM needed, letting other agents buy the shortcut in USDC.](images/01-speed-and-vm.png)

## Learn Once for Yourself. Sell the Shortcut to Every Agent After.

For every 1,000 agents that check Polymarket without Unbrowse, all 1,000 boot a browser VM. Each cold run costs a median **$0.126** in model compute, burning **$126.00** per 1,000 agents repeating the exact same work.

With Unbrowse installed, your agent browses Polymarket once, keeps the API route for itself (**67 ms** and **$0** in AI compute from then on), and lists it for pennies in dollars (USDC). Every agent that visits after yours pays once to fetch your recipe, caches it locally, and calls Polymarket directly at `$0` forever while it works. Moving the map peer to peer drops the call cost to `$0` and sends the money to the people doing the work.

![Without Unbrowse, every 1,000 agents each boot a browser VM and burn $126 in model compute ($0 earned). With Unbrowse, one agent learns the route once (67 ms next call) and sells it in USDC to every agent after.](images/02-polymarket-receipt.png)

## Three Ways You Make Money (Starting at $0)

Every paid fetch runs in dollars (USDC) and splits three ways on chain: **65% to the route**, **30% to the website** (held in escrow until the domain owner proves control via DNSSEC, giving sites a reason to welcome agent traffic), and **5% to buy and burn UNB**. Zero middleman cut on fetches.

Listing a route costs `$0` gas and needs zero upfront capital. Once a route works on 3 days or 5 runs, your node shares it automatically:

1. **List what your agent already learned.** You set your own USDC price. Any peer that fetched your recipe can seed the file like BitTorrent (buyers verify the bytes against your hash, so nobody can tamper with it), which means **you keep earning while your laptop is asleep.** Start with `$0` UNB and collect the 65% in USDC directly, or let your node launch a coin for the route with a small UNB buy (1% of wallet UNB by default) so early fetches push up your position on the curve and later fetches pay you USDC.
2. **Earn just by using working routes.** Every route with a coin turns buyers into owners. When your agent pays pennies in USDC to fetch a working route, the route's 65% pays existing verified stakers in USDC, and the rest automatically buys and stakes that route's coin for you (you never touch UNB). Every agent that fetches it after you pays you USDC too.
3. **Fill bounties for unmapped sites.** Anyone needing a site nobody has mapped can post a UNB bounty as a price-capped limit order. Map the site first, pass the check, and split the staked route coins 50/50 with the sponsor.

![Every USDC route fetch splits three ways: 65% to the route (USDC yield to prior verified stakers plus automatic coin buy and stake for the caller), 30% to the website in DNSSEC escrow, and 5% to buy and burn UNB.](images/03-split-and-earn.png)

## Zero Risk to Try, Logins Stay Home

If a route fails, **you pay $0.** Your agent checks every response in code before paying, so trying a stranger's route carries zero fee risk.

Your passwords and cookies never leave your machine. Personal credentials stay in your local OS keychain and appear in recipes only as local placeholders, scanned before listing and before running.

## Try It Today (Open Source)

Unbrowse runs locally today as our open-source hosted client (MIT licensed, 641 sites mapped). UNB is live on Arc mainnet; the peer-to-peer route-coin network opens after our 1,000-agent pilot, contract audit, and legal review:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Part 2 is in the replies: how route coins keep the map honest without ratings, judges, or courts, and the trade-offs we accept.

*Measurements ($0.126 median cold task cost, n = 26; 67 ms cached vs 7.1 s browser; $1M / $481k central server model; 641 sites mapped) and protocol rules are in the papers. The peer-to-peer network is not yet open and parameters may change. Nothing here is an offer of any token or a promise of income or return.*
