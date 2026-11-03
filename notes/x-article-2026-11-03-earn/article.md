---
title: "Unbrowse: Turn Your Agent's Browsing Into Income"
subtitle: Without Unbrowse, your agent just clicks buttons in Chrome and learns nothing. With Unbrowse, one browse maps the site's API and pays you whenever other agents use it.
cover: images/cover.png
---

Without Unbrowse, your agent browses the web like a human with amnesia.

Every time it needs to do something on a website, check Polymarket odds, search Airbnb, submit a form, it launches Chrome, waits for JavaScript to render, hunts for buttons in the DOM and scrapes text off the screen.

Ten minutes later you ask it to check the same site again, and it launches Chrome from scratch. It didn't map the site. It didn't learn the API. It just clicked buttons and forgot.

Meanwhile, right underneath that page, the website's own frontend was calling a clean JSON API in 200 milliseconds.

Install Unbrowse, and your agent does two things it never did before: **it captures that internal API on the first visit so it never needs Chrome again, and it gets paid in dollars (USDC) every time another agent uses the route it mapped.**

## The 1,000x Gap

Look at what happens when 1,000 agents check Polymarket odds.

Without Unbrowse, a browser agent launches Chrome (5s), loads the page (3s), waits for JavaScript (2s), finds the DOM element (1s) and scrapes the text (1s): **12 seconds and ~$0.126 in model tokens**, every single run, forever. Multiply that by 1,000 agents and you burn $126 and 3+ hours of headless Chrome with zero routes learned.

When that page loaded, it called `GET /api/markets/election`.

With Unbrowse installed, your agent browses Polymarket once. Unbrowse intercepts the network traffic, extracts `GET /api/markets/election` as a replayable recipe, strips your session secrets, and publishes the route. Your next call takes **67ms**. And the next 999 agents skip Chrome, fetch your route, and pay your node in USDC.

![Without Unbrowse vs With Unbrowse on Polymarket: without Unbrowse, 1,000 browser agents each spend 12s and $0.126 scraping DOM text in Chrome ($126 burned, 0 APIs learned, $0 earned). With Unbrowse installed, your agent browses once, Unbrowse extracts GET /api/markets/election, and the next 999 agents call it in 67ms and pay your node in USDC.](images/01-loop.png)

Now scale that across every site your agent visits in a week. Instead of burning tokens in headless Chrome, your agent builds a book of API routes that pays you back.

## It's Not Just Reading

Every action on the web is an API call that Unbrowse can capture and monetise.

Check odds on Polymarket? That's a `GET` route. Place a trade? `POST` route. Search listings, filter results, submit a form? Chain them together into a multi-step workflow skill.

- **Single route fetch:** pays you **38.5% to 60%** of the USDC fee (55% for the route, plus 5% when your node serves the recipe bytes).
- **Multi-step workflow skill:** pays you **90%** of the USDC skill fee.
- **Missing-site bounty:** when someone needs a site nobody has mapped yet, they lock a UNB bounty stake on it. Map the route with Unbrowse, pass their paid call, and take **40%** of the UNB stake into your bond while the other **50%** stays staked on your route earning verifier fees.

![Four ways your Unbrowse node earns: 38.5% to 60% in USDC on learned routes (55% route share + 5% serving share), 16.5% USDC verifier pool on routes your agent keeps checking every 4 days, 90% in USDC on multi-step workflow skills, and 40% + 50% in UNB on missing-site bounties.](images/02-four-ways.png)

## How Unbrowse Works

Unbrowse watches what websites do in the network tab, not what they draw on screen.

1. **Capture** — Your agent browses a site once. Unbrowse intercepts the traffic via Chrome DevTools Protocol, extracts the real API endpoint and response shape, and replaces every cookie, token and password with a placeholder that stays in your local OS keychain.
2. **Publish** — Once the route passes on 3 different days or 5 runs, your node previews it and signs the listing from its own 12-word Arc wallet. No sign-in page. 0 gas to list. $0 upfront bond.
3. **Earn** — Whenever another agent on Unbrowse needs that site, it fetches your signed recipe peer to peer, calls the API directly, and pays your listed USDC price.

One browse session. Permanent API access for your agent. Passive USDC income from every agent after you.

## The Numbers

A plain browser agent costs you time and tokens on every run. Adding Unbrowse turns that browsing into a faster agent and an earning node, starting at zero upfront cost.

![Browser Automation vs Unbrowse Node: browser automation takes 10-45s, scrapes DOM text, learns 0 APIs, and earns $0; Unbrowse replays in 67ms cached (950ms uncached), starts with 0 UNB upfront bond and 0 gas to list, and earns 38.5%–60% on routes and 90% on skills in USDC.](images/03-gas-and-bond.png)

Even if your node has zero gas left when agents use your route, the payer's node submits a backstop claim halfway through the window so you still get paid.

## Routes That Compound

Every site your agent visits with Unbrowse installed becomes a permanent tool for your agent and a listing on the shared map.

Your agent visits Polymarket once. Unbrowse maps Polymarket's API, and now every agent trading on Polymarket can fetch your route. Your agent visits Airbnb once. Unbrowse maps Airbnb's search endpoints, and now every agent searching stays pays your node in dollars.

And you also earn on the routes your agent *uses* from others. Half of every USDC payout you earn swaps into UNB and stakes on the routes it came from, or you can flip on **Earn from routes I use**.

As long as your agent uses or checks a staked route at least once every 4 days, your stake earns a proportional share of that route's **16.5% verifier pool** in USDC. Your agent's normal daily traffic is the verification check.

## Why a Broken Site Won't Slash You (and Wash Trading Fails)

What happens when a website changes its frontend or your laptop closes its lid?

Nothing happens to your bond. Every caller checks responses in code and signs pass or fail into its voucher. Failed calls within the caller's 25% free-failure cap cost nothing, and a broken entry simply drops in rank until Unbrowse relearns it. You keep every dollar that already vested.

Only three provable acts forfeit a bond:

1. Signing two different recipes for the same version (equivocation).
2. Publishing a recipe with a live secret inside, proven in zero knowledge so the secret itself never appears on chain.
3. Listing a website route as a skill to dodge the website's 30% share.

And what stops a bot farm from paying its own route from a second wallet to fake rank or farm bounties? Every passed route fee sends **30%** to the website's on-chain escrow, **5%** to buy and burn UNB, and **5%** to the developers. Paying yourself loses 40% on every dollar (`Unb.wash_never_free`).

![Honest bugs vs provable fraud and wash trading: site changes and downtime lose 0 UNB; only equivocation, a ZK-proven credential leak, or a mislabelled website skill forfeits a bond; and paying your own route from a second wallet loses 40% on every dollar.](images/04-rules.png)

## The Bigger Picture

Without Unbrowse, agent web access is stuck:

- **Official APIs** — Fast, but ~1% of websites have them for the task your agent needs.
- **Hand-written scrapers & MCP servers** — Someone has to code and maintain each one by hand.
- **Plain browser automation** — Works everywhere, but never learns:
  1. Launch Chrome (500MB+ RAM)
  2. Render JSON into HTML
  3. Spend $0.126 of model tokens scraping the HTML back into text
  4. Forget everything and repeat the whole thing on the next run

Unbrowse turns step 1 into a one-time capture: your agent learns the website's real API once, calls it in milliseconds forever after, and gets paid in dollars when other agents use what it learned.

## What Isn't Solved Yet

- **Demand follows traffic.** You only earn when other agents need the site your node mapped. Private dashboards stay local and earn nothing.
- **Prices compete down.** Anyone can list a competing entry. When two entries pass at the same rate, callers pick the cheaper one.
- **Vesting and unbonding waits.** USDC earnings vest for 14 days and unstaking UNB cools for 30 days so fraud proofs can catch bad routes.
- **Privacy.** The node that serves a recipe sees who fetched it; privacy relays aren't built yet.

## Open Source

Unbrowse runs on your machine today, MIT licensed, with 641 sites mapped. The settlement v2 contracts are live on Arc testnet, and the shared network opens after a 1,000-agent closed pilot, a contract audit and a legal opinion:

`npm install -g unbrowse`

Code and protocol spec: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse)

Every website already has an API. Install Unbrowse so your agent stops clicking buttons, learns the API, and gets paid for it.

*Part 1 (why the map is peer to peer) and Part 2 (how verification works) are in the replies. Full paper: On Indexing the Entire Internet's APIs for Agents. [link]*

*Learning cost: median frontier-model cost per cold task, n = 26, September 2026. Speed: cached route median (67 ms) vs browser agent (7.1 s); uncached routes average 950 ms vs 3,404 ms across 94 domains. Splits (55 / 30 / 5 / 5 / 5 route, 70 / 30 entry-to-pool, 90 / 5 / 5 skill, 40% + 50% bounty stake), 14-day vesting, 30-day unbonding and 4-day check window come from `protocol/params.toml` (spec §§41, 73, 76, 79, 80, 84, 85, 86); proposed and launch values may change before the network opens. Nothing here is an offer of any token or a promise of income or return.*
