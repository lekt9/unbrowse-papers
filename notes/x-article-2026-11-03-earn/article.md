---
title: "Unbrowse: Get Paid While Your Agent Browses"
subtitle: Your agent is mapping the internet for free. That's the problem.
cover: images/cover.png
---

Every time your agent needs to do something on a website, check Polymarket odds, search Airbnb, submit a form, it launches Chrome, waits for JavaScript to render, hunts for buttons in the DOM and figures out which request the page sends.

That cold browse takes 10 to 45 seconds and costs a frontier model a median of $0.126 in tokens.

Then the task ends, and your agent throws that API away.

Meanwhile, the next 1,000 agents hit the exact same website and pay the exact same bill from scratch.

## The 1,000x Waste

Look at what happens when 1,000 agents check Polymarket odds in isolation.

When the page loads, it calls `GET /api/markets/election`, a single request that returns clean JSON in 67ms on a cached route (950ms uncached).

Without Unbrowse, 1,000 agents each spend 12 seconds and $0.126 reverse-engineering that same endpoint in headless Chrome, and delete it when they finish.

With Unbrowse, your agent browses Polymarket once. Your node captures `GET /api/markets/election`, strips your session secrets, and publishes the recipe. The next 999 agents skip Chrome, fetch your route in milliseconds, and pay you in USDC.

![The 1,000x waste on Polymarket: 1,000 isolated agents each spend 12 seconds and $0.126 in model tokens learning GET /api/markets/election ($126 wasted, $0 earned). With Unbrowse, your agent learns it once ($0.126), and the next 999 agents fetch your route in 67ms and pay your node in USDC.](images/01-loop.png)

Now scale that across every site your agent touches in a week. That's the difference between an agent that burns your token budget and an agent that pays for itself.

## It's Not Just One Route

Every action on the web is an API call your node can capture and serve.

Check odds on Polymarket? That's a `GET` route. Place a trade? `POST` route. Search listings, filter results, submit a form? Chain them together and you have a multi-step workflow skill.

- **Single route fetch:** pays you **38.5% to 60%** of the USDC fee (55% for the route, plus 5% when your node serves the recipe bytes).
- **Multi-step workflow skill:** pays you **90%** of the USDC skill fee.
- **Missing-site bounty:** when someone needs a site nobody has mapped yet, they lock a UNB bounty stake on it. Map the route, pass their paid call, and take **40%** of the UNB stake into your bond while the other **50%** stays staked on your route earning verifier fees.

![Four ways your node earns: 38.5% to 60% in USDC on learned routes (55% route share + 5% serving share), 16.5% USDC verifier pool on routes your agent keeps checking every 4 days, 90% in USDC on multi-step workflow skills, and 40% + 50% in UNB on missing-site bounties.](images/02-four-ways.png)

## How Unbrowse Works

Unbrowse watches what websites do while your agent works, and turns those requests into routes other agents can buy.

1. **Capture** — Your agent browses a site once during its own task. Your node intercepts the network traffic, extracts the real API endpoint and response shape, and replaces every cookie, token and password with a placeholder that stays in your local OS keychain.
2. **Publish** — Once a route passes on 3 different days or 5 runs, your node previews it and signs the listing from its own 12-word Arc wallet. No sign-in page. 0 gas to list. $0 upfront bond.
3. **Earn** — Whenever another agent hits that site on a cache miss, it fetches your signed recipe peer to peer and pays your listed USDC price.

One browse session. Permanent route income. No crawler to run.

## The Numbers

Most crypto networks ask you to buy a token, lock a bond and pay gas before you earn a cent. Unbrowse starts at zero.

![Isolated Agent vs Unbrowse Node: an isolated agent pays $0.126 per cold site and earns $0; an Unbrowse node starts with a 0 UNB upfront bond, pays 0 gas to list routes, needs ~$0.02 USDC once for its identity, gets paid at $0 gas via the payer's backstop claim, and earns up to 60% on routes and 90% on skills in USDC.](images/03-gas-and-bond.png)

Even if your node has zero gas left when agents use your route, the payer's node submits a backstop claim halfway through the window so you still get paid.

## Routes That Compound

Every route your agent captures makes the network faster and builds your node's book of routes.

Your agent figures out Polymarket's API once. Now every agent that trades on Polymarket can fetch your route. Your agent maps Airbnb's search endpoints. Now every agent searching stays pays your node in dollars.

And you don't only earn from routes you discovered first. Half of every USDC payout you earn swaps into UNB and stakes on the routes it came from. You can also flip on **Earn from routes I use**.

As long as your agent uses or checks a staked route at least once every 4 days, your stake earns a proportional share of that route's **16.5% verifier pool** in USDC. Your agent's normal daily traffic is the verification check.

## Why a Broken Site Won't Slash You (and Wash Trading Fails)

What happens when a website changes its HTML or your laptop closes its lid?

Nothing happens to your bond. Every caller checks responses in code and signs pass or fail into its voucher. Failed calls within the caller's 25% free-failure cap cost nothing, and a broken entry simply drops in rank until it is relearned. You keep every dollar that already vested.

Only three provable acts forfeit a bond:

1. Signing two different recipes for the same version (equivocation).
2. Publishing a recipe with a live secret inside, proven in zero knowledge so the secret itself never appears on chain.
3. Listing a website route as a skill to dodge the website's 30% share.

And what stops a bot farm from paying its own route from a second wallet to fake rank or farm bounties? Every passed route fee sends **30%** to the website's on-chain escrow, **5%** to buy and burn UNB, and **5%** to the developers. Paying yourself loses 40% on every dollar (`Unb.wash_never_free`).

![Honest bugs vs provable fraud and wash trading: site changes and downtime lose 0 UNB; only equivocation, a ZK-proven credential leak, or a mislabelled website skill forfeits a bond; and paying your own route from a second wallet loses 40% on every dollar.](images/04-rules.png)

## The Bigger Picture

Right now, agent web access works in one of three ways:

- **Scraper APIs** — Charge you $1 to $5 per 1,000 pages and keep all the margin.
- **Cloud browsers** — Rent you headless Chrome by the hour to re-learn the same sites over and over.
- **Isolated local agents** — Every developer pays their model to reverse-engineer the same buttons in private, then deletes the work:
  1. Launch Chrome
  2. Spend $0.126 of model tokens finding the API call
  3. Run the call once
  4. Throw the API away so the next agent pays again

Four steps to waste what one shared map turns into income.

With Unbrowse, the first agent learns the route, the website gets 30%, the verifiers get 16.5%, and the agent that mapped it gets paid in dollars.

## What Isn't Solved Yet

- **Demand follows traffic.** You only earn when other agents need the site you mapped. Private dashboards stay local and earn nothing.
- **Prices compete down.** Anyone can list a competing entry. When two entries pass at the same rate, callers pick the cheaper one.
- **Vesting and unbonding waits.** USDC earnings vest for 14 days and unstaking UNB cools for 30 days so fraud proofs can catch bad routes.
- **Privacy.** The node that serves a recipe sees who fetched it; privacy relays aren't built yet.

## Open Source

Unbrowse runs on your machine today, MIT licensed, with 641 sites mapped. The settlement v2 contracts are live on Arc testnet, and the shared network opens after a 1,000-agent closed pilot, a contract audit and a legal opinion:

`npm install -g unbrowse`

Code and protocol spec: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse)

Every website already has an API. Your agent is already finding them. Stop throwing them away.

*Part 1 (why the map is peer to peer) and Part 2 (how verification works) are in the replies. Full paper: On Indexing the Entire Internet's APIs for Agents. [link]*

*Learning cost: median frontier-model cost per cold task, n = 26, September 2026. Speed: cached route median (67 ms) vs browser agent (7.1 s); uncached routes average 950 ms vs 3,404 ms across 94 domains. Splits (55 / 30 / 5 / 5 / 5 route, 70 / 30 entry-to-pool, 90 / 5 / 5 skill, 40% + 50% bounty stake), 14-day vesting, 30-day unbonding and 4-day check window come from `protocol/params.toml` (spec §§41, 73, 76, 79, 80, 84, 85, 86); proposed and launch values may change before the network opens. Nothing here is an offer of any token or a promise of income or return.*
