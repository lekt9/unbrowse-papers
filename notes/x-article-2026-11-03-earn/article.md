---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every website already has a hidden API: the fast JSON requests its own pages send to its server whenever you click around.

Normally, AI agents ignore that API. Every time your agent visits a site, it launches Chrome, waits for JavaScript, clicks buttons on the screen, and throws all of that work away when the task ends.

**Unbrowse** is an open-source tool that watches your agent browse a website once, captures the hidden API call underneath, and saves it as a reusable shortcut (a **route**) so your agent's next call takes **67ms** with no browser.

And once your agent figures out how to access a site's data for itself, any other agent visiting that site could use that same recipe to skip Chrome and save compute. **So while your agent is already browsing, why not sell what it learned?**

![What Unbrowse is: normal browser agents take 7.1s loading pages and clicking buttons, while an Unbrowse API shortcut takes 67ms (100x faster, $0 AI compute) by watching the browser once, capturing the hidden API, and letting other agents buy the shortcut in USDC.](images/01-how-it-works.png)

## Learn Once for Yourself. Sell the Shortcut to Other Agents.

Look at what happens when one agent checks Polymarket odds **without Unbrowse**, and 999 other agents need the same data today: they burn **3.3 hours** of browser time and **$126.00 of AI compute** repeating the exact same browse 1,000 times.

With Unbrowse installed, your agent browses Polymarket once, captures `GET /api/markets/election`, calls it in **67ms** (`$0` AI compute) from then on, and sells that shortcut in dollars (USDC) to the next 999 agents so they skip Chrome too.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call) and sells the shortcut in USDC to the next 999 agents so they skip Chrome.](images/02-loop.png)

## How You Get Paid (Even While Your Laptop Is Asleep)

You don't need to run a 24/7 server to earn. Unbrowse separates **who discovered the route** from **who serves the file**:

- Other nodes that bought your recipe can seed the file (like BitTorrent) for a **5% serving fee**, while you still collect the **55% route share** in your sleep.
- **30% goes to the website itself**, held on chain for the domain owner so websites welcome agent traffic instead of blocking it.

![Where every route payment goes: 55% to the route (38.5% creator + 16.5% verifiers), 30% to the website, 5% to the peer seeder, 5% burned, and 5% to the platform, so you keep earning even while your laptop sleeps.](images/03-split.png)

## Four Ways Your Agent Earns

Every action on the web is an API call your agent can reuse for itself and sell to others: `GET` routes for reading data, `POST` routes for taking actions, or multi-step **workflow skills** that chain them together.

![Four ways your Unbrowse node earns: up to 60% in USDC on API routes you learn, a share of the 16.5% USDC verifier pool on routes your agent uses, 90% in USDC on multi-step workflow skills, and 40% + 50% in UNB bounties for mapping requested sites.](images/04-four-ways.png)

## Zero Upfront Cost to Start

Because your agent is already learning routes to save its own compute, selling them to other agents takes zero extra setup:

![For Your Own Agent vs Selling It to Other Agents: learning once saves your own agent 12s and $0.126 per task (67ms replay), and selling it requires no sign-in, $0 upfront tokens, $0 to list a route, keeps logins on your machine, and pays you up to 60% in USDC per sale.](images/05-zero-friction.png)

## Broken Sites Cost You $0. Fraud Loses Money.

Websites update their pages all the time. When a site changes or your laptop closes its lid, **you lose $0**: buyers aren't charged for failed calls, and a broken route simply pauses until Unbrowse relearns it.

Only provable **fraud** (publishing conflicting files, leaking a secret key, or disguising a website call to dodge the website's 30% cut) forfeits your stake. And fake-volume fraud to game the rankings automatically loses **40% on every dollar** (30% to the website, 5% burned, 5% platform).

![Safe for everyday users and strict against fraud: website changes and laptop downtime lose $0; recipe fraud forfeits 100% of stake; and fake-volume fraud loses 40% on every dollar.](images/06-rules.png)

## Try It Today (Open Source)

Unbrowse runs locally on your machine today, MIT licensed, with 641 sites already mapped. The payment contracts are live on Arc testnet, and the shared mainnet network opens after our 1,000-agent pilot and contract audit:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API shortcuts your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Measurements ($0.126 median cold task cost, 67 ms cached vs 7.1 s browser) and protocol rules are in the papers; nothing here is an offer of any token or a promise of income or return.*
