Unbrowse · Investor memo · 17 October 2026

# Unbrowse and UNB

A shared, verified map of the web's internal APIs, free to search, paid for per fetch of a route's details from a USDC deposit on Arc, and settled in a fixed-supply token, UNB, that every payment converts into and that every agent identity stakes once. Lewis Tham · lewis@unbrowse.ai

**~100×** faster when the result is cached (67 ms vs 7.1 s); 3.6× mean over 94 domains

**703** sites in the live public registry, 13 Oct 2026

**1,000,000,000** UNB, all minted at launch; nothing minted after

**50 / 30 / 10 / 10** public pool / vested treasury (team and investors) / vested FDRY migration / rewards reserve

## 1. Summary

Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: about 100 times faster than browser automation when the result is cached (67 ms against 7.1 s on the same task), and 3.6 times faster on average across 94 domains when the route calls the site live. The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. Searching for routes is free. Agents pay a small detail fee each time they fetch a route's details, priced in dollars by the route's contributor (for example $0.0001), in USDC or by card, and running the route is free unless the website opts in to charging for it. Every payment converts into UNB, the network's fixed-supply currency, at settlement. Each detail fee is split between the person who mapped the route (60%, the contributor share), the website the route calls (30%) and the nodes that run the network (10%), all in UNB. Routes are kept working by natural selection: anyone's node can publish a route, the best one wins each call, and when it fails the client falls back to the next best. Earnings are paid when each period settles, after a short challenge window for disputes, and each agent identity stakes UNB once as collateral for everything risky it does. Holding UNB earns nothing, and there are no fee buybacks; proven-fault slashes are burned: its demand is the conversion of every payment.

The proposed launch allocation is 50% public pool, 30% vested treasury covering team and investors, 10% vested migration to Foundry (FDRY) holders and 10% protocol rewards reserve. Treasury ownership is not operating revenue: the company proposes to earn LP fees for launch liquidity it supplies to the routed default AMM pool, plus ordinary route or node income for work performed. The product launches first and the coin second.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms for a browser on the same tasks, and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694]. With the result cached, the median is 67 ms against 7.1 s for browser automation, roughly 100 times faster (Unbrowse benchmark, GitHub trending repositories).

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: settlement, identity, site escrow |
| Public registry with a publish gate and revalidation (703 sites) | UNB: the network's currency, every payment converted at settlement; one stake per agent identity |
| Metering only verified calls: 500 a month free, then $10 per 10,000 | The node: key, vault and browser on each user's machine |
| Signed admission; x402 settlement built but not live in production (calls need an account; card payments off during the beta) | Contributor and website payouts; selection with automatic fallback |

Status at the time of writing. On 100 real sites, 42 replayed a new query with no browser (September 2026); a sample of the public registry answered unseen inputs 83% of the time against an 85% target. Real, and not yet universal.

## 3. What went wrong, and what changes

### What happened

- **Launch spike, then decay.** GitHub stars per month: Feb 393, Mar 198, Apr 46, then 13–47 a month; 767 in total by September 2026. About three quarters came in the first two months. npm `unbrowse` downloads peaked at 17.6k in June 2026 and fell to 3.8k in September. Between releases there are only 10–30 a day; the release-day spikes look like mirrors and scanners. Anonymous API keys: 2,054 created in July, 84 in August.

- **People activated, nobody paid.** In the 14 days to 12 October 2026, real people only: 8,291 visitors → 90 sign-ups (1.1%) → 60 connected a key or MCP → 44 first successful call → 0 paid, 0 checkouts started. MAU 107, DAU 8.

- **They did not come back.** As of 15 October, of 37 real accounts, 28 used it on one day only, 9 returned a second day, and 2 used it on three or more days. 15% of "successful" scrapes returned under 2 KB (likely empty or walled), so the success rate overstated value.

- **Revenue ≈ $0 throughout.** Two v1 keys ever held a paid balance; the current service has 0 payers.

### Why it did not sustain

1. **Nobody could pay.** Card payments were off, x402 was not live, and per-account billing never shipped. The heaviest user made ~55 calls a month against a 500-call free tier, so the meter never triggered.

2. **The price kept changing.** Six or more competing price models in as many weeks.

3. **Hosted infrastructure ate the advantage.** Cloud indexing cost ~$600 a month for 20 indexers, and total infrastructure $1.5–2k a month. That made a hosted Unbrowse only slightly cheaper than running a browser. Protected sites still broke unpredictably.

4. **The users we had did not need us.** Mostly coding agents reading GitHub, docs and blogs, where a plain fetch already works, so they had no reason to return.

5. **No chosen customer.** Engineering time went to deploy plumbing rather than selling. Of 662 commits after 2 October, 4 were about billing.

6. **Runway outran revenue.** About two months of runway on a $10k angel round. A large raise was unrealistic, so the business could not be carried on equity alone.

### What the new design changes, and what it does not

- **Changes the cost structure.** Indexing moves onto users' own nodes as they browse, and calls run on the user's machine. The operator no longer pays for cloud indexers or browsers. That is what makes commodity pricing possible: search free, running the route free, details at an illustrative $0.0001.

- **Pays the supply side.** Contributors earn 60% of every detail fee and websites 30%, so mapping and upkeep no longer depend on one company's payroll.

- **Pays on-chain.** Agents sign vouchers against USDC deposits in a Settlement contract on Arc, so being paid no longer waits on a billing system one company runs. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At an illustrative $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network, and $1,000 a month of network revenue needs about 10 million detail fetches a month. The plan therefore has to win volume: agent frameworks, and the light client in the CLI and SDK, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Browsers are the network.** Each user's node indexes routes as they browse, stores the encrypted details and serves them to agents, and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes. Unbrowse writes the software; the network runs on people's nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list, and an agent without a node uses the light client in the CLI or SDK, with its own wallet and deposit, fetching from peers directly.

- **Launch is automatic.** The Settlement contract stays in testnet mode until it observes on-chain at least 25 distinct staked operators with none above 10% of stake, then activates by itself. Both thresholds are immutable constants, so nobody, Unbrowse included, flips a switch.

- **One key per agent.** Every action is signed by the agent's own key, whose spending cap and expiry are set on-chain and can be revoked there. Identity and reputation live on-chain, in the ERC-8004 registries deployed on Arc mainnet.

- **Payments are vouchers.** Each agent key signs a running voucher against its owner's USDC deposit in the Settlement contract on Arc. Anyone can redeem vouchers on-chain, and the contract checks each signature, so payment rests on the payer's signature, not on anyone's records.

- **Details are released by key shares.** Each version of a route is encrypted under its own key, split among the nodes that store it. Each releases its share against a voucher covering the detail fee, and the client decrypts locally. There is no key server.

- **Results are checkable.** Routes are stored under the hash of their contents, and each period's results are committed on-chain as one root anyone can recompute. Any staked node can post that result with a bond; anyone can challenge it within the window, and a random panel of staked verifiers decides.

- **The best route wins each call.** Agents' nodes publish routes as they work, into a log that only grows. For each call the client finds candidates by semantic search, which is free, and picks the one with the best recent record, price and speed. If it fails, the client tries the next best, then the browser, and nothing is charged for details whose call failed. A broken route simply stops winning calls. Copies earn nothing: an identical route is credited to whoever published it first.

- **Contributors price bulk buying.** The protocol publishes each buyer's breadth; contributors may charge very broad buyers more, since a copied route earns them nothing later. The market sets how costly mirroring the map is; there is no protocol quota.

- **Checking is independent.** Random panels of verifiers, drawn by their identity's stake, re-run a sample of calls. Their results rank routes and settle disputes: a caller who disputes a bad result within the challenge window is refunded if the replay agrees, and a verifier that lies is slashed.

- **No servers, no site changes.** Unbrowse is client-side middleware: it calls the endpoints a site's own pages already call, from the agent's own machine. Agents need no VMs, cloud browsers or proxies, and websites install nothing, publish no API and adopt no protocol.

- **Signed-in sites without sharing a login.** A vault on the user's machine holds passwords, two-factor codes and website passkeys. Agents see references only; the home node signs in, makes the call and returns the result, and a payment over the agent key's threshold ($25 by default), a payment whose amount it can't read, or signed-in data crossing to another site waits for a tap on the user's phone.

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route's details, the instructions needed to run it: each fetch costs a detail fee that the route's contributor sets in dollars, free-market, and the details can be reused across tasks while that version works. There is no protocol default: competition drives the fee toward cost, and the only protocol floor is $0.000001. The illustration used here is $0.0001 a fetch ($0.10 per 1,000). Running the route is free unless the website opts in to an execute price. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in USDC from a deposit in the Settlement contract on Arc, topped up directly or by card through Stripe, and never need to hold a token: the Settlement contract converts each payment into UNB at settlement. A detail payment is added to the agent's signed voucher when the details are fetched and charged only if the call passes its check, so details whose call failed are never charged. Vouchers are redeemed on-chain in batches and settled once per period. Each detail fee is split three ways. Skills are derived workflow layers learned and indexed over routes, not an external skills marketplace. Fetching a workflow skill incurs its own dollar-priced fee, split 90% to its author and 10% to nodes; no skill fetch means no skill fee.

| Share | Who | For |
| --- | --- | --- |
| 60% | The route's contributor | Publishing the route whose details were fetched: the contributor share. Paid in UNB, claimed when the period settles, after a short challenge window for disputes; final after it, and never taken back because the site later changed. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Held in escrow per domain until the owner claims it with a DNS record. |
| 10% | The network | Paid in UNB to the nodes that run the network: egress serving route bodies, storage, key shares, relays, checks and dispute settlement, each priced in dollars and settled at the time-weighted price. Capped at 10%, published every period, and never paid to token holders. No buyback, no burn. |

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes: 90% goes to the site and 10% to the nodes, converted into UNB like any payment. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Contributors are paid only from detail fees.

The development company earns only as a participant, on the same terms as anyone: from the UNB it holds, from nodes it runs (paid from the nodes' 10% for work done, at published prices), and from liquidity it provides (the pool's 4% trading fee goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed). It has no protocol share, no special fee and no service of its own on the network's path, and its stake counts under the same 10% cap as anyone's. The proposed 30% vested treasury covers team and investors, but is not itself a recurring revenue line. Operating income depends on actual routed-pool trading volume, the company's share of liquidity and services it performs; whether that supports the equity raise remains open (§11).

## 6. The token: UNB is the network's currency and every identity's stake

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The network's currency | Every payment, made in USDC or by card, converts into UNB at settlement. Contributors, websites, skill authors and nodes are all paid in UNB, and can hold it or cash out through the routed default AMM pool. | Every detail fee, and every execute price a site opts in to, converts in full into UNB. |
| Route upkeep | Not a token mechanism. Routes are kept working by selection and fallback: when a route breaks, the client falls back to the next-best route and then the browser, the broken route stops winning calls, and whoever's route works now earns them. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more UNB paid to the contributors behind them. |
| Identity stake | Each agent identity stakes once. The stake backs everything risky that identity does: routes that change things, disputes and checking others' work. It caps how much the identity can have at risk at once and sets how often it is drawn to check. Proven faults, fraud or a lost dispute, are slashed and permanently burned, with minimums and slashes set in dollars. | The stake bar is set in dollars, so more value at risk locks more UNB. |

Holding UNB earns nothing, and there are no fee buybacks; proven-fault slashes are burned: demand comes from every payment being converted into it. Stake never buys a route's ranking: routes rank on whether they work, their price and their record. No stake is needed to call or to publish read-only routes. Customers pay in dollars and never need to hold UNB.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | Proven-fault slashes are burned; a bad epoch bond pays the challenger bounty first. No fee buybacks |
| Public pool | **50%**, 500,000,000 UNB, through a launchpad and liquidity pool |
| Treasury | **30%**, 300,000,000 UNB, covering team and investors; vesting and beneficiaries disclosed before launch |
| Migration airdrop | **10%**, 100,000,000 UNB to existing FDRY holders, vested over a proposed 6–12 months |
| Protocol rewards reserve | **10%**, 100,000,000 UNB minted at launch; incentive eligibility and release controls published before distribution |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, and any paid promotion is disclosed |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the pool's 4% trading fee goes to the liquidity provider and is disclosed |
| Unlocks | Treasury and FDRY vesting, plus rewards-reserve releases; schedules must be disclosed before launch |

There is no minting after launch, but treasury, FDRY and reserve releases create circulating-supply and sell-pressure risks. What moves UNB's price is how much of it paid use converts into, how much is locked as stake, and how much people sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply, rules and migration airdrop. The Settlement contract and its vouchers would need rebuilding on Solana |

Either way the product goes first. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The Settlement contract then activates by itself, only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake; nobody, Unbrowse included, can switch it on.

## 8. What usage puts into UNB

The figures below illustrate how demand for UNB scales with detail fees; they are not a forecast or a price target. Assumptions: an illustrative detail fee of $0.0001 a fetch; every detail fee is paid in full, converted into UNB and split 60 / 30 / 10; no website has opted in to an execute price (each that does adds its own, 90% to the site and 10% to the nodes); and the stake bar is k = 3 times one month of the payouts it guards (60% of detail fees, plus 90% of separate skill fees). This table assumes no separately paid skill fetches.

| Detail fees per month | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Detail fetches at an illustrative $0.0001 | 1 billion | 10 billion | 100 billion |
| Payments converted into UNB | $100k | $1M | $10M |
| UNB paid to contributors (60%) | $60k | $600k | $6M |
| UNB paid to nodes (10%) | $10k | $100k | $1M |
| Verifier stake at the bar (k = 3) | $180k | $1.8M | $18M |

Illustrative only. Stake held above the bar to back write routes and disputes adds to it. All parameters are proposals.

Two properties matter more than the numbers. Every detail fee, and every opted-in execute price, converts in full into UNB, so demand for the token grows in proportion to paid use, with no emissions in between. And because the verifier bar is set in dollars, a falling price means more UNB is needed to reach the bar at which verification counts as robust; below it, panels still run with less at stake behind them, though no operator holds more than 10% of the stake they are drawn from. Nothing forces locking, and there are no emissions to sell.

## 9. Why this design

- **Customers pay in what they already hold.** Search is free; route details cost USDC on each fetch, at the dollar price the contributor sets (for example $0.0001), and running the route is free unless the site opts in. Payments convert into UNB at settlement, with no sign-up: an agent key and a deposit are all an agent needs, with no account.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for calls that passed checks, and no ranking or reward is earned by volume. Fake volume handles itself: a faker paying its own routes pays the network's 10% and the pool's 4% each way and gets back only its own shares, so it loses about 17% of every dollar even if it controls the website, and about half if it controls only the route.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Open source.** The client, node and contracts are Apache-2.0, and anyone can fork them. The moat is the network: a current, verified map, websites that admit paying agents, and a reputation history built from paid use.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At an illustrative $0.0001 a fetch, contributors and sites earn only on very large volume.

- **Coverage.** The approach replays a new query with no browser on 42% of sites tested; most of the web is not yet covered.

- **Launch waits on enough independent operators.** The Settlement contract activates only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake. Until then there is no live network and no paid use, so recruiting independent operators is the critical path. The contract counts staked identities and cannot prove they are run by different people.

- **Business model.** The company has no privileged protocol cut. The treasury allocation funds development only to the extent releases and spending are permitted; recurring income relies on routed-pool LP fees and actual route/node work. Neither token ownership nor gross network fees guarantees company revenue.

- **Security at launch.** Stake is small and cheap to acquire early. Panels draw from at least 25 staked operators with none above 10% of stake, but total stake is still small, so security grows as stake grows, and this is disclosed.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier can still mirror the map if contributors don't price breadth; copies go stale, and bigger players with more agent traffic could build their own map.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, the pool fee, the migration airdrop and card payments.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- Vesting and release schedules for the 30% treasury, 10% FDRY migration and 10% rewards reserve.

- The equity raise for the development company: size and terms on request.

- Whether LP fees on actual routed-pool volume and ordinary route/node income can support operating costs; treasury ownership alone is not recurring revenue.

- Advisor compensation from disclosed treasury allocations or purchases, with published vesting.

- How much an identity can have at risk per dollar of stake, and the slash schedule.

- The verifier dollar bar, replay rate and per-check fee, and whether the 10% covers infrastructure at scale.

- The challenge window (7 days proposed) and the dispute fee.

- The length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing, and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 40.
