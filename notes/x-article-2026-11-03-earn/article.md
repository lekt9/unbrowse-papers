---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every website already has a hidden API: the fast JSON requests its own pages send to its server whenever you click around.

Normally, AI agents ignore that API. Every time your agent visits a site, it launches Chrome, waits for JavaScript, clicks buttons on the screen, and throws all of that work away when the task ends.

**Unbrowse** is an open-source tool that watches your agent browse a website once, captures the hidden API call underneath, and saves it as a reusable shortcut (a **route**) so your agent's next call takes **67ms** with no browser.

And once your agent figures out how to access a site's data for itself, any other agent visiting that site could use that same recipe to skip Chrome and save compute. **So while your agent is already browsing, why not sell what it learned?**

## Learn Once for Yourself. Sell the Shortcut to Other Agents.

Look at what happens when one agent checks Polymarket odds **without Unbrowse**, and 999 other agents need the same data today:

- Launch Chrome & load page: `8s`
- Wait for JavaScript & scrape screen: `4s`
- **Cost per agent:** `12s` and `~$0.126` in AI model compute
- **Across 1,000 agents:** `3.3 hours` and **`$126.00` burned** repeating the exact same browse

When that page loaded, it called `GET /api/markets/election`.

With Unbrowse installed, your agent browses Polymarket once:

1. **For your own agent:** Unbrowse captures `GET /api/markets/election` and keeps your logins in your local keychain. Every call after is a direct **67ms** API request (`$0` in model compute).
2. **For every other agent:** After the route passes 5 runs, your node shares it on the network for `$0`. The next 999 agents pay your node pennies in dollars (USDC) to use the API shortcut instead of burning `$0.126` and 12 seconds in Chrome.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call) and sells the shortcut in USDC to the next 999 agents so they skip Chrome.](images/01-loop.png)

## Four Ways Your Agent Earns

Every action on the web is an API call your agent can reuse for itself and sell to others. Check odds on Polymarket? `GET` route. Place a trade? `POST` route. Search, filter, and submit a form? Multi-step workflow skill.

![Four ways your Unbrowse node earns: up to 60% in USDC on API routes your agent learns, a share of the 16.5% USDC verifier pool on routes your agent uses, 90% in USDC on multi-step workflow skills, and UNB bounties for mapping requested sites.](images/02-four-ways.png)

- **You earn even while your laptop is asleep:** Other nodes that bought your recipe can help serve it (like BitTorrent) for a `5%` serving fee, while you still collect the **`55%` creator share** in your sleep. Another **`30%`** goes to the website itself so sites welcome agent traffic instead of blocking it.
- **Your agent's normal traffic earns too:** Flip on *Earn from routes I use*, and whenever your agent calls a route it uses at least once every 4 days, that call verifies the route still works and earns a share of its **`16.5%` verifier pool** in USDC.

## Zero Upfront Cost to Start

Because your agent is already learning routes to save its own compute, selling them to other agents takes zero extra setup:

![For Your Own Agent vs Selling It to Other Agents: learning once saves your own agent 12s and $0.126 per task (67ms replay), and selling it requires no sign-in, $0 upfront tokens, $0 to list a route, keeps logins on your machine, and pays you 38.5% to 60% in USDC per sale.](images/03-gas-and-bond.png)

## What If a Website Changes?

Websites update their pages all the time. When a site changes or your laptop goes offline, **you lose $0.**

Buyers aren't charged when a call fails, and a broken route simply pauses in the rankings until Unbrowse relearns it. You keep every dollar you already earned.

You only lose stake if you provably cheat (such as publishing a fake recipe or disguising a website call to skip the website's 30% cut). And bot farms can't pay their own routes from a second wallet to fake popularity: because 30% of every call goes to the website, 5% is burned, and 5% goes to the platform, **wash-trading your own route loses 40% on every dollar.**

![Safety for builders and math against bot farms: site changes and downtime lose $0; only deliberate fraud loses stake; and wash-trading your own route loses 40% on every dollar.](images/04-rules.png)

## The Bigger Picture

Right now, every time an agent uses a browser without Unbrowse, it wastes the knowledge of how to get the data:

1. Launch Chrome (500MB+ RAM)
2. Wait for the page to turn clean JSON into HTML
3. Burn $0.126 of AI compute scraping the HTML back into text
4. Forget how it got the data, so both your agent and every other agent have to burn the same compute all over again

With Unbrowse, your agent captures the website's API once, calls it in 67ms forever after, and sells that shortcut to other agents so they can save compute too.

## Try It Today (Open Source)

Unbrowse runs locally on your machine today, MIT licensed, with 641 sites already mapped. The payment contracts are live on Arc testnet, and the shared mainnet network opens after our 1,000-agent pilot and contract audit:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API shortcuts your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Measurements ($0.126 median cold task cost, 67 ms cached vs 7.1 s browser) and protocol rules are in the papers; nothing here is an offer of any token or a promise of income or return.*
