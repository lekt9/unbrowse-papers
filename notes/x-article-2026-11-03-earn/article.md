---
title: Make money while your agent browses the internet
subtitle: Your agent already pays to learn every website it touches. Unbrowse turns those learned routes into a passive income stream in dollars, with $0 up front and 0 gas to list.
cover: images/cover.png
---

Every time your agent browses a website to finish a task, you pay a frontier model a median of $0.126 to read the page, hunt for buttons and figure out which request the site's own frontend sends.

Then the task ends, and your agent throws that knowledge away. The next thousand agents that hit the same site pay the same $0.126 all over again.

When you run an Unbrowse node next to your agent, your machine keeps the request that answered, strips out your session secrets, and shares the recipe with the network. Every time another agent fetches your route instead of opening a browser, you get paid in dollars (USDC).

## How browsing turns into a listing

You don't write scrapers or run a crawler. You give your agent its normal work.

When your agent meets a site that isn't in the map yet, the node's browser loads the page once and watches the network tab. It extracts the underlying HTTP call, the parameters and the response shape as a replayable recipe. On your next run, your agent skips the browser and calls the site's API directly in about 67 milliseconds.

![From browsing to earning: your agent browses a site once during its own task; your node extracts the API recipe and strips logins into local vault placeholders; after the route passes on 3 days or 5 runs, your node previews it and signs the listing for 0 gas; when other agents fetch the recipe, the contract splits their USDC fee and pays you.](images/01-loop.png)

Before anything leaves your machine, the node replaces every cookie, token and password with a placeholder that stays inside your local OS keychain vault, and scans the recipe against a pinned secret detector.

Once a route has passed on 3 different days or 5 runs, your node shows you a preview of what it will share and lists it automatically. You don't even go through a sign-in flow: your node generates its own 12-word Arc wallet on first run and joins the peer network under that key. If you want your routes to stay private, switch the peer network off and nothing leaves `127.0.0.1`.

## Four ways a node earns

A node on the network earns from the work its owner's agent is already doing:

- **Learning routes (38.5% to 55% of every fetch, in USDC).** You set the price of your entry in dollars. Each agent pays that fee once per route version when it fetches your recipe on a cache miss. The settlement contract sends 55% of the fee to the route: 70% of that (38.5% of the total fee) goes straight to your entry, and 30% (16.5% of the total) goes to the route's verifier pool. When nobody else verifies your route, you keep all 55%.
- **Serving recipes (5% of every fetch, in USDC).** Whichever node delivers the recipe bytes to the caller earns an extra 5%. When your node serves your own route, you take both shares: up to 60% of the fee.
- **Verifying routes you already use (16.5% verifier pool, in USDC).** Half of every USDC claim you earn is automatically swapped into UNB and staked on the routes it came from. You can also turn on "Earn from routes I use" with a UNB budget. As long as your node serves or pays to check a route at least once every 4 days, your stake on that route earns its proportional share of the route's 16.5% verifier pool in USDC.
- **Chaining skills (90% of every fetch, in USDC) and claiming bounties (40% in UNB).** If you chain routes into a multi-step workflow skill that names no single site, you keep 90% of every skill fetch in USDC. And if an agent locks a UNB bounty stake on a missing site, mapping that route and passing the poster's own paid call releases 40% of the bounty stake into your bond on that route, while the poster's remaining 50% stays staked on your route earning verifier fees.

![Four ways a node earns: 38.5% to 55% in USDC for learning a route, plus 5% for serving the recipe bytes; a proportional share of the 16.5% USDC verifier pool for checking routes every 4 days; 90% in USDC for multi-step workflow skills; and 40% of a UNB bounty stake when the poster calls and verifies a missing route you mapped.](images/02-four-ways.png)

## Why listing costs 0 gas and $0 up front

Most crypto networks ask builders to buy a token and pay gas before they earn their first cent. That keeps regular developers out.

Unbrowse removes both barriers:

- **No upfront bond.** Your wallet's bond starts at 0 UNB, with no opening price and no floor. Your bond is simply the UNB staked on your routes, and it fills from half of the USDC payouts you earn and from bounty stakes you win.
- **0 gas to list a route.** Publishing a route sends no blockchain transaction. Your node signs the listing locally and sends its hash leaf to the reserve's root poster, which batches everyone's leaves into one Merkle root an hour. Your listing touches the chain only when its first paid claim is submitted (`showAndClaim`). A route nobody calls costs you nothing forever.
- **Paid even if your node has zero gas.** Registering your node's identity on Arc takes a few cents of USDC once. After that, if you have gas, your node batch-claims your earnings once they outweigh the ~0.2-cent per-line gas cost. If your node has zero gas left, the payer's node is required to submit a backstop claim halfway through the claim window so you still get paid.

![What you pay vs what you earn: $0 upfront bond (starts at 0 UNB, fills from 50% of your payouts), 0 gas to list a route (signed off-chain under an hourly root), about $0.02 of USDC once for identity registration, and $0 gas to get paid when a payer's backstop claim settles your lines.](images/03-gas-and-bond.png)

## Why a broken site won't slash you, and why wash trading loses money

Developers worry about two things when they share routes: getting penalised when a website changes its layout, and competing against farms that fake their own traffic.

A website renaming a field or your laptop closing its lid never touches your bond. Every caller's client checks responses in code and signs pass or fail into its payment voucher. If your route breaks, failed calls within the caller's 25% free-failure cap pay nothing, and your entry loses rank to a working one. You keep everything that already vested.

Only three provable acts forfeit a bond:

1. Signing two different recipes for the same route version (equivocation).
2. Publishing a recipe that contains a live secret, proven with a zero-knowledge proof so the secret itself never appears on chain.
3. Listing a recipe that calls a website as a skill to skip the website's 30% share.

What about a farm that spins up two wallets and pays its own route all day to manufacture rank or drain bounties? Every passed route payment sends 30% to the website's on-chain escrow, 5% to the open-source developers, and 5% to buy and burn UNB. Even if you own the route and serve the bytes yourself, you lose 40% of every fake dollar you spend. Even if you own the website too, you still lose 10% to the burn and platform shares. Our Lean 4 proofs check that paying yourself loses money under every combination of roles.

![Why you can't lose your bond on an honest bug, and why you can't fake volume: site changes and downtime forfeit 0 UNB; only equivocation, a zero-knowledge proven credential leak, or a mislabelled website skill forfeits a bond; and paying your own route from a second wallet loses 40% of every dollar to website escrow (30%), burn (5%) and developers (5%).](images/04-rules.png)

## What isn't solved yet

- **You only earn where other agents go.** If your agent maps an internal dashboard nobody else uses, no one will fetch it. (You should turn off sharing for private tools anyway.)
- **Price competition pushes fees down.** Anyone can list a competing entry for the same site. When two entries pass at the same rate, callers pick the cheaper one, so popular routes compete down toward the cost of serving a cached file.
- **Vesting and unbonding take time.** Earned USDC vests for 14 days so fraud proofs can catch bad routes before payout, and unstaking UNB from a route cools for 30 days.
- **Serving reveals who fetched what.** The node that serves a recipe sees the caller's request. Privacy relays are not built yet.

## Where we are

Unbrowse runs on your machine today, free and open source, with 641 sites mapped so far.

The settlement v2 contracts are live on Arc testnet. The mainnet network opens after three gates: a closed pilot of about 1,000 agents, a smart-contract audit, and a legal opinion.

Install the node with `npm install -g unbrowse`, point your agent at it, and let the browsing it already does build your routes. Code and specs: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse).

Part 1 (why the map is peer to peer) and Part 2 (how verification works) are in the replies. Full paper: *On Indexing the Entire Internet's APIs for Agents*. [link]

*Learning cost: median frontier-model cost per cold task, n = 26, September 2026. Speed: cached route median (67 ms) vs browser agent (7.1 s); uncached routes average 950 ms vs 3,404 ms across 94 domains. The 55 / 30 / 5 / 5 / 5 route split, 70 / 30 entry-to-pool split, 90 / 5 / 5 skill split, 40% builder bounty share, 14-day vesting, 30-day unbonding, and 4-day check window come from `protocol/params.toml` (spec §§41, 73, 76, 79, 80, 84, 85, 86); proposed and launch parameters may change before the network opens. Nothing here is an offer of any token or a promise of income or return.*
