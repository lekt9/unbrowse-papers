---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every time your agent browses a website to finish a task, it does the expensive part: launching Chrome, waiting for JavaScript, and triggering the site's internal API.

Without Unbrowse, that work gets thrown away. Your agent could have used that knowledge of how to access the data for itself, and for every other agent that hits the same site next.

With Unbrowse installed, your agent keeps the recipe so its own next call takes **67ms** instead of 12 seconds of browser compute. And since your node already figured out how to access the data for itself, **while we're at it, why not sell that recipe to other agents to save compute for them too?**

## Save Compute for Yourself. Sell It to Other Agents.

Look at what happens when one agent checks Polymarket odds without Unbrowse, and 999 other agents need the same data today:

- Launch Chrome & load page: `8s`
- Wait for JavaScript & scrape DOM: `4s`
- **Per agent:** `12s` and `~$0.126` in model compute
- **Across 1,000 agents:** `3.3 hours` and **`$126.00` burned** repeating the exact same browse

When that page loaded, it called `GET /api/markets/election`.

With Unbrowse installed, your agent browses Polymarket once. Unbrowse captures `GET /api/markets/election`, strips your cookies into local keychain placeholders, and saves the recipe:

1. **For your own agent:** Every call after is a direct **67ms** HTTP request (`$0` in model tokens).
2. **For every other agent:** After the route passes 5 runs, your node lists it for `0 gas`. The next 999 agents pay your node pennies in USDC to call the API directly instead of burning `$0.126` and 12 seconds in Chrome.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call), lists it for 0 gas, and sells the recipe in USDC to the next 999 agents to save compute for them.](images/01-loop.png)

## It's Not Just Reading

Every action on the web is an API call your agent can reuse for itself and sell to others.

Check odds on Polymarket? `GET` route. Place a trade? `POST` route. Search listings, filter results, submit a form? Chain them into a multi-step workflow skill.

![Four ways your Unbrowse node earns: 38.5% to 60% in USDC on learned routes (paid even when seeders serve the bytes), a proportional share of the 16.5% USDC verifier pool on routes your agent checks every 4 days, 90% in USDC on multi-step workflow skills, and 40% + 50% in UNB on judge-free bounty stakes.](images/02-four-ways.png)

You don't even need to stay online to get paid:

- **Earn while your laptop is asleep:** Any peer that bought your recipe can seed the bytes like BitTorrent for the `5%` serving fee, while your signed listing still collects the **`55%` route share** (`99.0%` uptime even if half the builders go offline). Another **`30%`** goes to the website's on-chain escrow so sites welcome agent calls instead of blocking them.
- **Earn from routes your agent uses:** Half of every payout stakes UNB on the routes it came from. Whenever your agent uses or checks a route at least once every 4 days, that call verifies the route is still live and earns your share of its **`16.5%` verifier pool** in USDC.
- **No committee on bounties:** Anyone can stake UNB on an unmapped site. Map it with Unbrowse, and the moment the poster's own paid call passes on your route, **`40%`** goes to your bond on that route and **`50%`** stays staked on your route in the poster's name.

## The Numbers: Zero Extra Friction to Sell

Since your agent already learned the route to save its own compute, selling it to other agents costs **$0 upfront**:

![For Your Own Agent vs Selling It to Other Agents: learning once saves your own agent 12s and $0.126 per task (67ms replay), and selling it adds an automatic 12-word Arc wallet with no sign-in, 0 UNB upfront bond, 0 gas to list, $0 gas backstop claims, and 38.5% to 60% USDC per fetch from other agents.](images/03-gas-and-bond.png)

Even if your node has zero gas when someone buys your route, the buyer's node submits a backstop claim so you still get paid.

## Honest Bugs Cost 0 UNB. Wash Trading Loses 40%.

When a website changes its HTML or your laptop closes its lid, **your bond is never touched.** Failed calls are free for the buyer (up to a 25% cap), and a broken route simply drops in rank until Unbrowse relearns it.

Only three provable frauds forfeit a bond: signing two different recipes for the same version, leaking a live secret in a recipe, or disguising a website route as a skill to dodge the website's 30% share.

And bot farms can't fake volume to steal rank or farm bounties: every passed route call sends **30%** to website escrow, **5%** to buy and burn UNB, and **5%** to the platform, so paying yourself from a second wallet loses **40% on every dollar** (proved across 447 Lean 4 theorems), and self-dealing a bounty only moves your own UNB at a **10% loss**.

![Safety for builders and math against bot farms: site changes and downtime lose 0 UNB; only equivocation, a ZK-proven credential leak, or a mislabelled website skill forfeits a bond; wash-trading a route loses 40% of every dollar (30% website escrow + 5% burn + 5% platform); and self-dealing a bounty loses 10% with no reserve match to farm.](images/04-rules.png)

## The Bigger Picture

Right now, every time an agent uses a browser without Unbrowse, it wastes the knowledge of how to access the data:

1. Launch Chrome (500MB+ RAM)
2. Render JSON into HTML
3. Burn $0.126 of model compute scraping the HTML back into text
4. Throw away how it got the data, so both your agent and every other agent have to burn the same compute all over again

With Unbrowse, your agent captures the website's internal API once, uses it in 67ms forever after, and sells that recipe to other agents so they can save compute too.

## Open Source

Unbrowse runs on your machine today, MIT licensed, with 641 sites mapped. The Settlement v2 contracts are live on Arc testnet, and the shared mainnet network opens after a 1,000-agent closed pilot, a contract audit and a legal opinion (USDC claims vest 14 days; unstaking cools 30 days):

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API routes your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Measurements ($0.126 median cold task cost, 67 ms cached vs 7.1 s browser), simulations (99.0% availability with half of builders offline) and protocol parameters (`protocol/params.toml`) are in the papers; nothing here is an offer of any token or a promise of income or return.*
