Unbrowse · Investor memo · 17 October 2026

# Unbrowse and UNB

The agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run, with no central server and no owner. Free to search, paid for per fetch of a route's details from a USDC deposit on Arc, and settled in a fixed-supply token, UNB, that every payment converts into and that every agent identity stakes once. Lewis Tham · lewis@unbrowse.ai

**~100×** faster when the result is cached (67 ms vs 7.1 s); 3.6× mean over 94 domains

**703** sites in the live public registry, 13 Oct 2026: a start

**1,000,000,000** UNB, all minted at launch; nothing minted after

**0%** to team or investors; 5–7% to existing FDRY holders, vested

## 1. Summary

Unbrowse is the agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run. The whole web is the design's scope; today's public registry, 703 sites, is a start. Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: about 100 times faster than browser automation when the result is cached (67 ms against 7.1 s on the same task), and 3.6 times faster on average across 94 domains when the route calls the site live. The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. Searching for routes is free. Agents pay a small detail fee each time they fetch a route's details, priced in dollars by the route's contributor (for example $0.0001), in USDC or by card, and running the route is free unless the website opts in to charging for it. Every payment converts into UNB, the network's fixed-supply currency, at settlement. Every agent runs a node, and nodes pay each other for routes and are paid when theirs are used: each detail fee splits 70% to nodes by role (55% to the node that learned the route, 5% to the node whose skill led there, 10% to the nodes that store, serve, post and check) and 30% to the website the route calls, all in UNB. Routes are kept working by natural selection: anyone's node can publish a route, the best one wins each call, and when it fails the client falls back to the next best. Earnings are paid when each period settles, after a short challenge window for disputes, and each agent identity stakes UNB once as collateral for everything risky it does. Holding UNB earns nothing, and nothing is bought back or burned: its demand is the conversion of every payment.

Investors back the development company with equity. The token goes to a public pool at launch, apart from a disclosed, vested migration airdrop to holders of Foundry (FDRY), Unbrowse's earlier community token; nothing goes to the team or investors. The product launches first and the coin second.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms for a browser on the same tasks, and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694]. With the result cached, the median is 67 ms against 7.1 s for browser automation, roughly 100 times faster (Unbrowse benchmark, GitHub trending repositories).

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: settlement, identity, site escrow |
| Public registry with a publish gate and revalidation (703 sites) | UNB: the network's currency, every payment converted at settlement; one stake per agent identity |
| Metering only verified calls: 500 a month free, then $10 per 10,000 | The node every agent runs: key, vault and browser |
| Signed admission; x402 settlement built but not live in production (calls need an account; card payments off during the beta) | Node and website payouts; selection with automatic fallback |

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

- **Changes the cost structure.** Indexing moves onto the nodes agents run, as they work, and calls run on the agent's own machine. The operator no longer pays for cloud indexers or browsers. That is what makes commodity pricing possible: search free, running the route free, details at an illustrative $0.0001.

- **Pays the supply side.** Nodes earn 70% of every detail fee by role, 55% of it for routes they learned, and websites 30%, so mapping and upkeep no longer depend on one company's payroll.

- **Pays on-chain.** Agents sign vouchers against USDC deposits in a Settlement contract on Arc, so being paid no longer waits on a billing system one company runs. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At an illustrative $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network, and $1,000 a month of network revenue needs about 10 million detail fetches a month. The plan therefore has to win volume: agent frameworks, and the node in the CLI and SDK that every agent runs, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Every agent runs a node.** The CLI or SDK an agent uses is its node, and a person's browser can run one too. Each node learns routes as its agent works, stores the encrypted details and serves them to agents (a node in light mode, on a small machine, searches, pays and learns, but does not store or serve), and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes. Unbrowse writes the software and is not a party; the network runs on nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list. A node in light mode still holds its own wallet and deposit and fetches from peers directly.

- **One party, many roles.** Three parties: nodes, websites and the Settlement contract; Unbrowse writes the code and is not a party. Contributor, skill author, storer, relay, indexer, poster and verifier are roles a node plays under one identity and one stake. A node pays detail fees for routes other nodes learned, and earns 55% when a route it learned is used, 5% for its skills, and a share of 10% for storing, serving, posting and, if staked, checking; the website earns 30%. When no node has a route, the agent's node uses a normal browser, learns it and publishes it, so agents' own work builds the map. That is what owned by everyone means: anyone can run a node; nodes do the work and take 70% of every fee; websites take 30%; the contracts have no owner and no admin keys; the code is open and forkable. It does not mean equal holdings of UNB.

- **Launch is automatic.** The Settlement contract stays in testnet mode until it observes on-chain at least 25 distinct staked operators with none above 10% of stake, then activates by itself. Both thresholds are immutable constants, so nobody, Unbrowse included, flips a switch.
- **Sign-in is wallet-based.** One wallet owns a node, its keys, stake and earnings. On the website, email or social sign-in through Privy is optional and creates an exportable wallet; the protocol never depends on it.

- **One key per agent.** Every action is signed by the agent's own key, whose spending cap and expiry are set on-chain and can be revoked there. Identity and reputation live on-chain, in the ERC-8004 registries deployed on Arc mainnet.

- **Payments are vouchers.** Each agent key signs a running voucher against its owner's USDC deposit in the Settlement contract on Arc. Anyone can redeem vouchers on-chain, and the contract checks each signature, so payment rests on the payer's signature, not on anyone's records.

- **Details are released by key shares.** Each version of a route is encrypted under its own key, split among the nodes that store it. Each releases its share against a voucher covering the detail fee, and the client decrypts locally. There is no key server.

- **Results are checkable.** Routes are stored under the hash of their contents, and each period's results are committed on-chain as one root anyone can recompute. Any staked node can post that result with a bond; anyone can challenge it within the window, and a random panel of staked verifiers decides.

- **The best route wins each call.** Agents' nodes publish routes as they work, into a log that only grows. For each call the client finds candidates by semantic search, which is free, and picks the one with the best recent record, price and speed. If it fails, the client tries the next best, then the browser, and nothing is charged for details whose call failed. A broken route simply stops winning calls. Copies earn nothing: an identical route is credited to whoever published it first.

- **Nodes price bulk buying.** The protocol publishes each buyer's breadth; the node that learned a route may charge very broad buyers more, since a copied route earns them nothing later. The market sets how costly mirroring the map is; there is no protocol quota.

- **Checking is independent.** Random panels of staked nodes, drawn by their identity's stake, re-run a sample of calls. Their results rank routes and settle disputes: a caller who disputes a bad result within the challenge window is refunded if the replay agrees, and a verifier that lies is slashed.

- **No servers, no site changes.** Unbrowse is client-side middleware: it calls the endpoints a site's own pages already call, from the agent's own machine. Agents need no VMs, cloud browsers or proxies, and websites install nothing, publish no API and adopt no protocol.

- **Signed-in sites without sharing a login.** A vault on the user's machine holds passwords, two-factor codes and website passkeys. Agents see references only; the home node signs in, makes the call and returns the result, and a payment over the agent key's threshold ($25 by default), a payment whose amount it can't read, or signed-in data crossing to another site waits for a tap on the user's phone.

<figure class="sm">
<!--FIG:a-->
<svg viewBox="0 0 640 336" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="The whole system: an agent and its node, other nodes, the website, the Settlement contract">
  <defs>
    <marker id="fa-d" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1f4fd6"/></marker>
    <marker id="fa-m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1c7a43"/></marker>
  </defs>
  <!-- other nodes -->
  <rect x="10" y="80" width="130" height="76" rx="6" fill="#f4f6fa" stroke="#16181d"/>
  <text x="75" y="108" text-anchor="middle" font-size="13" font-weight="600">Other nodes</text>
  <text x="75" y="127" text-anchor="middle" font-size="10.5" fill="#5d6370">store and serve</text>
  <text x="75" y="142" text-anchor="middle" font-size="10.5" fill="#5d6370">route key pieces</text>
  <!-- agent + its node -->
  <rect x="255" y="80" width="130" height="76" rx="6" fill="#fff" stroke="#16181d" stroke-width="1.6"/>
  <text x="320" y="108" text-anchor="middle" font-size="13" font-weight="600">Agent + its node</text>
  <text x="320" y="127" text-anchor="middle" font-size="10.5" fill="#5d6370">searches, pays,</text>
  <text x="320" y="142" text-anchor="middle" font-size="10.5" fill="#5d6370">learns, earns</text>
  <!-- website -->
  <rect x="500" y="80" width="130" height="76" rx="6" fill="#f4f6fa" stroke="#16181d"/>
  <text x="565" y="108" text-anchor="middle" font-size="13" font-weight="600">Website</text>
  <text x="565" y="127" text-anchor="middle" font-size="10.5" fill="#5d6370">its own API,</text>
  <text x="565" y="142" text-anchor="middle" font-size="10.5" fill="#5d6370">unchanged</text>
  <!-- loop: learn by browsing -->
  <path d="M292,80 C292,46 348,46 348,78" fill="none" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="320" y="38" text-anchor="middle" font-size="10.5" fill="#1f4fd6">no route? browse, learn, publish</text>
  <!-- 1 search, 2 voucher, 3 key pieces -->
  <line x1="253" y1="97" x2="143" y2="97" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="198" y="92" text-anchor="middle" font-size="10" fill="#1f4fd6">1 search (free)</text>
  <line x1="253" y1="119" x2="143" y2="119" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="198" y="114" text-anchor="middle" font-size="10" fill="#1c7a43">2 voucher</text>
  <line x1="143" y1="141" x2="253" y2="141" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="198" y="136" text-anchor="middle" font-size="9.5" fill="#1f4fd6">3 key pieces (3 of 5)</text>
  <!-- 4 call -->
  <line x1="387" y1="118" x2="497" y2="118" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="442" y="111" text-anchor="middle" font-size="10" fill="#1f4fd6">4 calls its API</text>
  <text x="442" y="133" text-anchor="middle" font-size="10" fill="#1f4fd6">directly, ~67 ms</text>
  <!-- deposit -->
  <line x1="320" y1="158" x2="320" y2="210" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="328" y="188" font-size="10" fill="#1c7a43">USDC deposit</text>
  <!-- settlement -->
  <rect x="215" y="212" width="210" height="58" rx="6" fill="#fff" stroke="#16181d"/>
  <text x="320" y="236" text-anchor="middle" font-size="13" font-weight="600">Settlement contract</text>
  <text x="320" y="255" text-anchor="middle" font-size="10.5" fill="#5d6370">each period, UNB via the pool</text>
  <!-- 5 payouts -->
  <path d="M215,241 H75 V160" fill="none" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="147" y="234" text-anchor="middle" font-size="10" fill="#1c7a43">5 · 70% to nodes, by role</text>
  <path d="M425,241 H565 V160" fill="none" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="495" y="234" text-anchor="middle" font-size="10" fill="#1c7a43">30% to the website</text>
  <!-- Unbrowse, no role -->
  <line x1="320" y1="270" x2="320" y2="298" stroke="#8a8f99" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="328" y="289" font-size="10" font-style="italic" fill="#5d6370">writes the code, no role</text>
  <rect x="268" y="298" width="104" height="28" rx="5" fill="#fff" stroke="#8a8f99" stroke-dasharray="4 3"/>
  <text x="320" y="317" text-anchor="middle" font-size="11.5" fill="#5d6370">Unbrowse</text>
  <!-- legend -->
  <line x1="12" y1="318" x2="36" y2="318" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="42" y="322" font-size="10" fill="#5d6370">data</text>
  <line x1="80" y1="318" x2="104" y2="318" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="110" y="322" font-size="10" fill="#5d6370">money</text>
</svg>
<!--/FIG:a-->
<figcaption><b>Figure 1.</b> The whole system. An agent's node searches for free, pays the nodes holding a route with a voucher, gets back three of five key pieces, and calls the website's API directly. Each period the Settlement contract pays nodes 70% by role and the website 30%, in UNB through the pool. With no route, the node browses, learns and publishes one. Unbrowse writes the code and plays no role.</figcaption>
</figure>

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route's details, the instructions needed to run it: each fetch costs a detail fee that the route's contributor sets in dollars, free-market, and the details can be reused within one task. There is no protocol default: competition drives the fee toward cost, and the only protocol floor is $0.000001. The illustration used here is $0.0001 a fetch ($0.10 per 1,000). Running the route is free unless the website opts in to an execute price. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in USDC from a deposit in the Settlement contract on Arc, topped up directly or by card through Stripe, and never need to hold a token: the Settlement contract converts each payment into UNB at settlement. A detail payment is added to the agent's signed voucher when the details are fetched and charged only if the call passes its check, so details whose call failed are never charged. Vouchers are redeemed on-chain in batches and settled once per period. Each detail fee is split 70% to nodes by role and 30% to the website.

| Share | Who | For |
| --- | --- | --- |
| 55% | The node that learned the route | Publishing the route whose details were fetched: the contributor share. Paid in UNB, claimed when the period settles, after a short challenge window for disputes; final after it, and never taken back because the site later changed. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Held in escrow per domain until the owner claims it with a DNS record. |
| 5% | The node whose skill led there | Describing the task that led the agent to the route. The route's node keeps it when no skill was used. |
| 10% | The nodes that store, serve, post and check | Paid in UNB to the nodes that run the network: egress serving route bodies, storage, key shares, relays, checks and dispute settlement, each priced in dollars and settled at the time-weighted price. Capped at 10%, published every period, and never paid to token holders. No buyback, no burn. |

<figure class="sm">
<!--FIG:c-->
<svg viewBox="0 0 640 118" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="Where one dollar of detail fees goes: 55, 5 and 10 cents to nodes by role, 30 cents to the website">
  <!-- brackets -->
  <path d="M20,36 V30 H438 V36" fill="none" stroke="#1f4fd6"/>
  <text x="229" y="23" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1f4fd6">Nodes 70%, by role</text>
  <path d="M442,36 V30 H620 V36" fill="none" stroke="#5d6370"/>
  <text x="531" y="23" text-anchor="middle" font-size="11.5" font-weight="600" fill="#3d424c">Website 30%</text>
  <!-- bar -->
  <rect x="20" y="40" width="330" height="36" fill="#1f4fd6"/>
  <rect x="350" y="40" width="30" height="36" fill="#5b7fe3"/>
  <rect x="380" y="40" width="60" height="36" fill="#9db3ef"/>
  <rect x="440" y="40" width="180" height="36" fill="#5d6370"/>
  <line x1="350" y1="40" x2="350" y2="76" stroke="#fff"/>
  <line x1="380" y1="40" x2="380" y2="76" stroke="#fff"/>
  <line x1="440" y1="40" x2="440" y2="76" stroke="#fff" stroke-width="2"/>
  <text x="185" y="63" text-anchor="middle" font-size="13" font-weight="600" fill="#fff">55¢</text>
  <text x="365" y="63" text-anchor="middle" font-size="11" font-weight="600" fill="#fff">5¢</text>
  <text x="410" y="63" text-anchor="middle" font-size="12" font-weight="600" fill="#16181d">10¢</text>
  <text x="530" y="63" text-anchor="middle" font-size="13" font-weight="600" fill="#fff">30¢</text>
  <!-- what each part pays for -->
  <text x="185" y="94" text-anchor="middle" font-size="10.5" fill="#5d6370">learned the route</text>
  <line x1="365" y1="78" x2="365" y2="84" stroke="#8a8f99"/>
  <text x="372" y="94" text-anchor="end" font-size="10.5" fill="#5d6370">its skill</text>
  <line x1="410" y1="78" x2="410" y2="99" stroke="#8a8f99"/>
  <text x="381" y="110" font-size="10.5" fill="#5d6370">stores, serves, posts, checks</text>
  <text x="530" y="94" text-anchor="middle" font-size="10.5" fill="#5d6370">the route's domain</text>
</svg>
<!--/FIG:c-->
<figcaption><b>Figure 2.</b> Where $1 of detail fees goes: nodes 70% by role (55¢ learned the route, 5¢ its skill, 10¢ storing, serving, posting, checking), the website 30¢, all in UNB.</figcaption>
</figure>

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes: 90% goes to the site and 10% to the nodes, converted into UNB like any payment. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Nodes are paid for learned routes only from detail fees.

The development company is not a party and earns only what anyone can, on the same terms: from the UNB it holds, from nodes it runs (paid from the nodes' 10% for work done, at published prices), and from liquidity it provides (the pool's 4% trading fee goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed). It has no protocol share, no special fee and no service of its own on the network's path, and its stake counts under the same 10% cap as anyone's. Its income therefore depends on paid use and on UNB's price, and there is no separate revenue line; how that supports the equity raise is an open question (§11).

## 6. The token: UNB is the network's currency and every identity's stake

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The network's currency | Every payment, made in USDC or by card, converts into UNB at settlement. Nodes, by role, and websites are all paid in UNB, and can hold it or cash out through the pool. | Every detail fee, and every execute price a site opts in to, converts in full into UNB. |
| Route upkeep | Not a token mechanism. Routes are kept working by selection and fallback: when a route breaks, the client falls back to the next-best route and then the browser, the broken route stops winning calls, and whoever's route works now earns them. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more UNB paid to the contributors behind them. |
| Identity stake | Each agent identity stakes once. The stake backs everything risky that identity does: routes that change things, disputes and checking others' work. It caps how much the identity can have at risk at once and sets how often it is drawn to check. Proven faults, fraud or a lost dispute, are slashed to the network's share, with minimums and slashes set in dollars. | The stake bar is set in dollars, so more value at risk locks more UNB. |

Holding UNB earns nothing, and nothing is bought back or burned: demand comes from every payment being converted into it. Stake never buys a route's ranking: routes rank on whether they work, their price and their record. No stake is needed to call or to publish read-only routes. Customers pay in dollars and never need to hold UNB.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | None. Slashed stake goes to the network's share, not to holders |
| Public pool | **93–95%**, through a launchpad at launch |
| Migration airdrop | **5–7%** to existing FDRY holders (snapshot taken), claimed through a claim page and released linearly over 6–12 months |
| Team, investors, treasury, presale | None |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, and any paid promotion is disclosed |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the pool's 4% trading fee goes to the liquidity provider and is disclosed |
| Unlocks | Only the migration airdrop, released daily; nothing else is allocated |

With nothing allocated beyond a small, vested airdrop to an existing community, there is no unlock overhang and no inflation. What moves UNB's price is how much of it paid use converts into, how much is locked as stake, and how much people sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply, rules and migration airdrop. The Settlement contract and its vouchers would need rebuilding on Solana |

Either way the product goes first. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The Settlement contract then activates by itself, only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake; nobody, Unbrowse included, can switch it on.

## 8. What usage puts into UNB

The figures below illustrate how demand for UNB scales with detail fees; they are not a forecast or a price target. Assumptions: an illustrative detail fee of $0.0001 a fetch; every detail fee is paid in full, converted into UNB and split 70% to nodes by role (55 / 5 / 10) and 30% to the website; no website has opted in to an execute price (each that does adds its own, 90% to the site and 10% to the nodes); and the stake bar is k = 3 times one month of the payouts it guards (the 60% of detail fees paid for learned routes and skills).

| Detail fees per month | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Detail fetches at an illustrative $0.0001 | 1 billion | 10 billion | 100 billion |
| Payments converted into UNB | $100k | $1M | $10M |
| UNB paid to nodes for learned routes (55%) | $55k | $550k | $5.5M |
| UNB paid to nodes for storing, serving, checking (10%) | $10k | $100k | $1M |
| Verifier stake at the bar (k = 3) | $180k | $1.8M | $18M |

Illustrative only. Stake held above the bar to back write routes and disputes adds to it. All parameters are proposals.

Two properties matter more than the numbers. Every detail fee, and every opted-in execute price, converts in full into UNB, so demand for the token grows in proportion to paid use, with no emissions in between. And because the verifier bar is set in dollars, a falling price means more UNB is needed to reach the bar at which verification counts as robust; below it, panels still run with less at stake behind them, though no operator holds more than 10% of the stake they are drawn from. Nothing forces locking, and there are no emissions to sell.

## 9. Why this design

- **Customers pay in what they already hold.** Search is free; route details cost USDC on each fetch, at the dollar price set by the node that learned the route (for example $0.0001), and running the route is free unless the site opts in. Payments convert into UNB at settlement, with no sign-up: an agent key and a deposit are all an agent needs, with no account.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for calls that passed checks, and no ranking or reward is earned by volume. Fake volume handles itself: a faker paying its own routes pays the network's 10% and the pool's 4% each way and gets back only its own shares, so it loses about 17% of every dollar even if it controls the website and the skill, and about half if it controls only the route.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Open source.** The node and contracts are Apache-2.0, and anyone can fork them. The moat is the network: a current, verified map, websites that admit paying agents, and a reputation history built from paid use.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At an illustrative $0.0001 a fetch, nodes and sites earn only on very large volume.

- **Coverage.** The approach replays a new query with no browser on 42% of sites tested; most of the web is not yet covered. The public registry holds 703 sites (13 October 2026), a start against a design whose scope is the whole web.

- **Launch waits on enough independent operators.** The Settlement contract activates only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake. Until then there is no live network and no paid use, so recruiting independent operators is the critical path. The contract counts staked identities and cannot prove they are run by different people.

- **Business model.** The company has no protocol share, fee or service of its own; it is not a party and earns only as any node or liquidity provider does (UNB held, nodes run, liquidity provided), so its revenue rides on usage and UNB's price.

- **Security at launch.** Stake is small and cheap to acquire early. Panels draw from at least 25 staked operators with none above 10% of stake, but total stake is still small, so security grows as stake grows, and this is disclosed.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier can still mirror the map if nodes don't price breadth; copies go stale, and bigger players with more agent traffic could build their own map.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, the pool fee, the migration airdrop and card payments.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- The airdrop's size (5% or 7%) and vesting length (6 or 12 months).

- The equity raise for the development company: size and terms on request.

- How the development company earns: with no protocol share, fee or service of its own, only as any node or liquidity provider does (UNB held, nodes run, liquidity provided). Whether that supports the equity raise is open.

- Advisor compensation: tokens bought and disclosed, rather than allocated, keeps the no-allocation promise.

- How much an identity can have at risk per dollar of stake, and the slash schedule.

- The verifier dollar bar, replay rate and per-check fee, and whether the 10% covers infrastructure at scale.

- The challenge window (7 days proposed) and the dispute fee.

- The length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing, and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 40.
