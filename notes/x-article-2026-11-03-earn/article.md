---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every time your agent browses a website to finish a task, it does the expensive part: launching Chrome, waiting for JavaScript, and triggering the site's internal API.

Without Unbrowse, all of that work gets thrown away. Your agent could have used that knowledge of how to access the data for itself, and for every other agent that hits the same site next.

With Unbrowse installed, your agent keeps the recipe so its own next call takes **67ms** instead of 12 seconds of browser compute. And since your node already figured out how to access the data for itself, **while we're at it, why not sell that recipe to other agents to save compute for them too?**

## Save Compute for Yourself. Sell It to Other Agents.

Look at what happens when one agent checks Polymarket odds **without Unbrowse**, and 999 other agents need the same data today:

- Launch Chrome: `5s`
- Load the page: `3s`
- Wait for JavaScript: `2s`
- Find the element & scrape text: `2s`
- **Cost per agent:** `12s` and `~$0.126` in frontier-model compute.
- **Cost across 1,000 agents:** `3.3 hours` of browser time and **`$126.00` of burned compute**, repeating the exact same work 1,000 times.

When that page loaded, it called `GET /api/markets/election`.

With Unbrowse installed, your agent browses Polymarket once:

1. **Use the knowledge for yourself:** Unbrowse's in-process browser engine attaches to Chrome DevTools before navigation, traces the winning `GET /api/markets/election` call, separates inputs from constants, and strips your cookies into `{{vault}}` placeholders in your OS Keychain. Your own agent never opens Chrome for that endpoint again: every call after is **67ms** (`$0` in model tokens).
2. **Sell the knowledge to other agents:** Once that route passes on **3 different days or 5 runs**, your node signs the recipe hash (`0 gas` to list) and shares it on the peer-to-peer Kademlia DHT.
3. **Every other agent buys instead of burning compute:** When the next 999 agents hit Polymarket, paying your node pennies in USDC for the verified recipe is far cheaper and **100x faster** than burning `$0.126` of model compute and 12 seconds in Chrome.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call), lists it for 0 gas, and sells the recipe in USDC to the next 999 agents to save compute for them.](images/01-loop.png)

## It's Not Just Reading

Every action on the web is an API call that your agent can reuse for itself and sell to other agents.

Check odds on Polymarket? That's a `GET` route. Place a trade? `POST` route. Search listings, filter results, submit a form? Chain them together into a multi-step workflow skill.

- **Routes your agent learns (`38.5% to 60%` in USDC):** Every passed route purchase splits `55%` to the route (`38.5%` to your entry and `16.5%` to the route's verifiers; all `55%` to you if unverified), `30%` to the website's on-chain escrow, `5%` to the serving node, `5%` bought as UNB and burned, and `5%` to the platform. Any peer that bought your recipe can seed the bytes like BitTorrent for the `5%` serving share while your signed listing still earns the `55%` route share, even when your laptop is asleep (`99.0%` uptime in simulation with half of builders offline).
- **Routes your agent uses (`16.5%` verifier pool in USDC):** Half of every USDC payout swaps into UNB and stakes on the routes it came from (`RouteStakes`), or you can flip on **Earn from routes I use**. As long as your node serves or pays to check a route at least once every **4 days**, your stake earns its share of that route's `16.5%` verifier pool in dollars (`895 of 1,000` routes covered in simulation).
- **Multi-step workflow skills (`90%` in USDC):** Chain routes into a workflow skill that names no single site and keep **90%** of every skill purchase (`5%` burned, `5%` platform).
- **Missing-site bounties (`40% + 50%` in UNB):** When someone needs a site nobody has mapped yet, they lock a UNB bounty stake on it (multiples of `1,000 UNB`). Map the route with Unbrowse and file a free report. There is no committee: when the poster calls your route and the signed receipt names your report and passes, **40%** of the stake goes to your bond on that route (`5%` burned, `5%` platform) and **50%** stays staked on your route in the poster's name earning verifier fees.

![Four ways your Unbrowse node earns: 38.5% to 60% in USDC on learned routes (paid even when seeders serve the bytes), a proportional share of the 16.5% USDC verifier pool on routes your agent checks every 4 days, 90% in USDC on multi-step workflow skills, and 40% + 50% in UNB on judge-free bounty stakes.](images/02-four-ways.png)

## The Numbers: Zero Extra Friction to Sell

Since your agent already learned the route to save its own compute, selling it to other agents adds zero upfront cost:

![For Your Own Agent vs Selling It to Other Agents: learning once saves your own agent 12s and $0.126 per task (67ms replay), and selling it adds an automatic 12-word Arc wallet with no sign-in, 0 UNB upfront bond, 0 gas to list, $0 gas backstop claims, and 38.5% to 60% USDC per fetch from other agents.](images/03-gas-and-bond.png)

Even if your node has zero gas left when other agents buy your route, the buyer's node submits a backstop claim halfway through the window so you still get paid.

## Why Honest Bugs Cost 0 UNB (and Wash Trading Fails)

What happens when a website changes its frontend or your laptop closes its lid?

Nothing happens to your bond. Every caller checks responses mechanically in code (status, bound host, JSON schema, non-empty result, and shape hash) and signs pass or fail into its voucher. Failed calls within the caller's 25% free-failure cap cost nothing, and a broken entry simply drops in rank until Unbrowse relearns it. You keep every dollar that already vested.

Only three provable acts forfeit a bond:

1. Signing two different recipes for the same version (equivocation).
2. Publishing a recipe with a live secret inside, proven in zero knowledge so the secret itself never appears on chain.
3. Listing a website route as a skill to dodge the website's 30% share.

And what stops a bot farm from paying its own route from a second wallet to fake rank or farm bounties? Across **447 machine-checked Lean 4 theorems**, every passed route fee sends **30%** to the website's on-chain escrow, **5%** to buy and burn UNB, and **5%** to the platform, so paying yourself loses **40% on every dollar** (`Unb.wash_never_free`), and ranking only switches on a **+2-point 95%-confidence test** from **unlinked payers**.

![Safety for builders and math against bot farms: site changes and downtime lose 0 UNB; only equivocation, a ZK-proven credential leak, or a mislabelled website skill forfeits a bond; wash-trading a route loses 40% of every dollar (30% website escrow + 5% burn + 5% platform); and self-dealing a bounty loses 10% with no reserve match to farm.](images/04-rules.png)

## The Bigger Picture

Right now, every time an agent uses a browser without Unbrowse, it wastes the knowledge of how to access the data:

1. Launch Chrome (500MB+ RAM)
2. Render JSON into HTML
3. Burn $0.126 of model compute scraping the HTML back into text
4. Throw away how it got the data, so both your agent and every other agent have to burn the same compute all over again

With Unbrowse, your agent captures the website's internal API once, uses it in 67ms forever after, and sells that recipe to other agents so they can save compute too.

## What Isn't Solved Yet

- **Well-formed wrong data.** On 35 public sites we tested, 2 learned routes returned clean JSON that answered the wrong question. Planted canary queries (5% of public fetches), Dawid–Skene false-fail gates, shape-hash rebuttals, declared faults and bonded re-runs cut wrong data used from `1.46%` to `0.52%` of calls in simulation, but signed-in routes can't be re-run by third parties.
- **Demand follows traffic.** You only earn when other agents need the site your node mapped.
- **Prices compete down.** When two entries pass at the same rate, callers pick the cheaper one.
- **Vesting and unbonding waits.** USDC earnings vest for 14 days and unstaking UNB cools for 30 days so fraud proofs can catch bad routes.
- **Privacy.** The node that serves a recipe sees who fetched it; privacy relays aren't built yet.

## Open Source

Unbrowse runs on your machine today, MIT licensed, with 641 sites mapped. The Settlement v2 contracts are live on Arc testnet, and the shared network opens after a 1,000-agent closed pilot, a contract audit and a legal opinion:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API routes your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Full papers: On Indexing the Entire Internet's APIs for Agents · Two Currencies for a Commons · Keeping the Map True.*

*Measurements: cold task cost $0.126 median frontier-model cost (n = 26, Oct 2026); cached route median 67 ms vs 7.1 s browser agent; uncached routes 950 ms vs 3,404 ms mean across 94 domains; 62 of 571 public routes failing 24h re-check; 2 of 35 public routes returning well-formed wrong data. Simulations (seeded, assumed inputs, not forecasts): 99.0% availability with half of entries dark; 895 of 1,000 routes covered under active verifier pools; wrong data cut from 1.46% to 0.52%. Protocol parameters come from `protocol/params.toml` (spec §§41, 73, 76, 79, 80, 81, 84, 85, 86); proposed and launch values may change before the network opens. Nothing here is an offer of any token or a promise of income or return.*
