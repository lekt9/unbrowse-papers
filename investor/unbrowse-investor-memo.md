Unbrowse · Investor memo · 18 October 2026

# Unbrowse and UNB

The agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run, with no central server and no owner. Free to search, paid for per fetch of a route's details from a USDC deposit on Arc, and paid out in USDC. Earning from the network needs a stake in a fixed-supply token, UNB, that every agent identity stakes once and that the nodes' service share is paid in. Lewis Tham · lewis@unbrowse.ai

**~100×** faster when the result is cached (67 ms vs 7.1 s); 3.6× mean over 94 domains

**703** sites in the live public registry, 13 Oct 2026: a start

**1,000,000,000** UNB, all minted at launch; nothing minted after

**50 / 30 / 10 / 10** public pool / milestone-unlocked treasury (team and investors) / vested FDRY migration / rewards reserve

## 1. Summary

Unbrowse is the agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run. The whole web is the design's scope; today's public registry, 703 sites, is a start. Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: about 100 times faster than browser automation when the result is cached (67 ms against 7.1 s on the same task), and 3.6 times faster on average across 94 domains when the route calls the site live. The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. Searching for routes is free. Agents pay a small detail fee each time they fetch a route's details, priced in dollars by the route's contributor (for example $0.0001), in USDC or by card, and running the route is free unless the website opts in to charging for it. Each detail fee is split between the person who mapped the route (60%, the contributor share), the website the route calls (30%) and the nodes that run the network (10%). The contributor and the website are paid in USDC; the nodes' 10% is paid in UNB, the network's fixed-supply token, bought through the pool at settlement and auto-staked. Routes are kept working by natural selection: anyone's node can publish a route, the best one wins each call, and when it fails the client falls back to the next best. Earnings are paid when each period settles, after a short challenge window for disputes, and each agent identity stakes UNB once as collateral for everything risky it does. The same stake sets how much the identity can earn: beyond a free $50 a month, node earnings are capped at the stake's dollar value ÷ 3 a month (proposed). Holding UNB earns nothing, and there are no fee buybacks; proven-fault slashes are burned: its demand comes from the stake needed to earn from paid use and from the nodes' service share bought each period.

The proposed launch allocation is 50% public pool, 30% treasury covering team and investors, unlocked at paid-volume milestones, 10% vested migration to Foundry (FDRY) holders and 10% protocol rewards reserve. Treasury ownership is not operating revenue: the company proposes to earn LP fees for launch liquidity it supplies to the routed default AMM pool (0.5% proposed, down from 4%, on a pool that no longer carries every payment), plus ordinary route or node income for work performed. The treasury unlocks only at paid-use milestones (§7). The product launches first and the coin second.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms for a browser on the same tasks, and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694]. With the result cached, the median is 67 ms against 7.1 s for browser automation, roughly 100 times faster (Unbrowse benchmark, GitHub trending repositories).

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: settlement, identity, site escrow |
| Public registry with a publish gate and revalidation (703 sites) | Payouts in USDC; UNB as the nodes' auto-staked service pay and one stake per agent identity, which also sets its earning cap |
| Metering only verified calls: 500 a month free, then $10 per 10,000 | The node every agent runs: key, vault and browser |
| Signed admission; x402 settlement built but not live in production (calls need an account; card payments off during the beta) | Node and website payouts; selection with automatic fallback |

Status at the time of writing. On 100 real sites, 42 replayed a new query with no browser (September 2026); a sample of the public registry answered unseen inputs 83% of the time against an 85% target. Real, and not yet universal.

## 3. What went wrong, and what changes

### What happened

- **Launch spike, then decay.** GitHub stars per month: Feb 393, Mar 198, Apr 46, then 13–47 a month; 767 in total by September 2026. About three quarters came in the first two months. npm `unbrowse` downloads peaked at 17.6k in June 2026 and fell to 3.8k in September. Between releases there are only 10–30 a day; the release-day spikes look like mirrors and scanners. Anonymous API keys: 2,054 created in July, 84 in August.

- **People activated, nobody paid.** In the 14 days to 12 October 2026, real people only: 8,291 visitors → 90 sign-ups (1.1%) → 60 connected a key or MCP → 44 first successful call → 0 paid, 0 checkouts started. MAU 107, DAU 8.
- **The hard sites work (17 October 2026).** The reference node bought a ticket end to end on SISTIC, behind a Queue-it waiting room, Cloudflare Turnstile and card 3-D Secure: the whole chain replayed over plain HTTP and a real order was paid (SGD 94.00). No CAPTCHA-solving service was used. Routes now heal themselves when a site changes, and the Phase 1 settlement contract passes 45 tests, including payouts equal to redeemed vouchers.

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

- **Pays the supply side.** Contributors earn 60% of every detail fee and websites 30%, paid in USDC, so mapping and upkeep no longer depend on one company's payroll.

- **Pays on-chain.** Agents sign vouchers against USDC deposits in a Settlement contract on Arc, so being paid no longer waits on a billing system one company runs. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At an illustrative $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network, and $1,000 a month of network revenue needs about 10 million detail fetches a month. The plan therefore has to win volume: agent frameworks, and the node in the CLI and SDK that every agent runs, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Every agent runs a node.** The CLI or SDK an agent uses is its node, and a person's browser can run one too. Each node learns routes as its agent works, stores the encrypted details and serves them to agents (a node in light mode, on a small machine, searches, pays and learns, but does not store or serve), and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes. Unbrowse writes the software and is not a party; the network runs on nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list. A node in light mode still holds its own wallet and deposit and fetches from peers directly.

- **One party, many roles.** Three parties: nodes, websites and the Settlement contract; Unbrowse writes the code and is not a party. Contributor, skill author, storer, relay, indexer, poster and verifier are roles a node plays under one identity and one stake. A node pays detail fees for routes other nodes learned, and earns 60% when a route it learned is used, 90% of a separate workflow skill fetch fee when its skill is fetched, and a share of 10% for storing, serving, posting and, if staked, checking; the website earns 30%. When no node has a route, the agent's node uses a normal browser, learns it and publishes it, so agents' own work builds the map. That is what owned by everyone means: anyone can run a node; nodes earn 60% for contributing routes and 10% for network services from each detail fee; websites take 30%; workflow skill fetches are separate, split 90% to the author and 10% to service nodes; the contracts have no owner and no admin keys; the code is open and forkable. It does not mean equal holdings of UNB.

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

- **The map grows from ordinary use.** Every page a node's browser loads, whether its owner is browsing or its agent is working, is indexed passively into callable routes, including sites behind bot protection such as Cloudflare's, learned in the owner's own browser. The node never solves CAPTCHAs.
- **Signed-in sites without sharing a login.** A vault on the user's machine holds passwords, two-factor codes and website passkeys. Agents see references only; the home node signs in, makes the call and returns the result, and a payment over the agent key's threshold ($25 by default), a payment whose amount it can't read, or signed-in data crossing to another site waits for the user's confirmation in the node app.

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
  <text x="320" y="255" text-anchor="middle" font-size="10.5" fill="#5d6370">each period: USDC; services in UNB</text>
  <!-- 5 payouts -->
  <path d="M215,241 H75 V160" fill="none" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="147" y="234" text-anchor="middle" font-size="10" fill="#1c7a43">5 · 60% route + 10% services</text>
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
<figcaption><b>Figure 1.</b> The whole system. An agent's node searches for free, pays the nodes holding a route with a voucher, gets back three of five key pieces, and calls the website's API directly. Each period the Settlement contract pays the contributor node 60%, service nodes 10% and the website 30% of each detail fee: the contributor and website in USDC, the service nodes in UNB bought through the pool and auto-staked. With no route, the node browses, learns and publishes one. Unbrowse writes the code and plays no role.</figcaption>
</figure>

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route's details, the instructions needed to run it: each fetch costs a detail fee that the route's contributor sets in dollars, free-market, and the details can be reused across tasks while that version works. There is no protocol default: competition drives the fee toward cost, and the only protocol floor is $0.000001. The illustration used here is $0.0001 a fetch ($0.10 per 1,000). Running the route is free unless the website opts in to an execute price. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in USDC from a deposit in the Settlement contract on Arc, topped up directly or by card through Stripe, and never need to hold a token. The contributor, the website and skill authors are paid in USDC, and any of them may opt to receive UNB instead, bought through the pool at settlement; only the nodes' service share is always paid in UNB, bought at settlement and auto-staked. A detail payment is added to the agent's signed voucher when the details are fetched and charged only if the call passes its check, so details whose call failed are never charged. Vouchers are redeemed on-chain in batches and settled once per period. Each detail fee is split three ways. Skills are derived workflow layers learned and indexed over routes, not an external skills marketplace. Fetching a workflow skill incurs its own dollar-priced fee, split 90% to its author and 10% to nodes; no skill fetch means no skill fee.

| Share | Who | For |
| --- | --- | --- |
| 60% | The route's contributor | Publishing the route whose details were fetched: the contributor share. Paid in USDC (or in UNB if the contributor opts in), claimed when the period settles, after a short challenge window for disputes; final after it, and never taken back because the site later changed. Counts toward the identity's earning cap. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Paid in USDC, held in escrow per domain until the owner claims it with a DNS record. Needs no stake and is exempt from the earning cap. |
| 10% | The network | Paid to the nodes that run the network (egress serving route bodies, storage, key shares, relays, indexing, posting, checks and dispute settlement) in UNB, bought through the pool at settlement and auto-staked, vesting into each node's stake over 30 epochs. Each service is priced in dollars. The share is 10% of the fee, or the measured network cost per fetch (c_net) if that is higher; published every period, and never paid to token holders. No fee buybacks; proven-fault slashes are burned, except that a bad epoch bond pays the challenger bounty first and burns the remainder. |

<figure class="sm">
<!--FIG:c-->
<svg viewBox="0 0 640 118" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="One dollar of detail fees: 60 cents contributor node, 10 cents service nodes, 30 cents website">
  <rect x="20" y="30" width="360" height="36" fill="#1f4fd6"/>
  <rect x="380" y="30" width="60" height="36" fill="#9db3ef"/>
  <rect x="440" y="30" width="180" height="36" fill="#5d6370"/>
  <text x="200" y="54" text-anchor="middle" font-size="13" fill="#fff">60¢</text>
  <text x="410" y="54" text-anchor="middle" font-size="13" fill="#16181d">10¢</text>
  <text x="530" y="54" text-anchor="middle" font-size="13" fill="#fff">30¢</text>
  <text x="200" y="85" text-anchor="middle" font-size="11" fill="#5d6370">contributor node</text>
  <text x="410" y="102" text-anchor="middle" font-size="10" fill="#5d6370">service nodes</text>
  <text x="530" y="85" text-anchor="middle" font-size="11" fill="#5d6370">website</text>
</svg>
<!--/FIG:c-->
<figcaption><b>Figure 2.</b> Where $1 of detail fees goes: 60¢ to the contributor node, 10¢ to service nodes, 30¢ to the website; the contributor and website in USDC, the service nodes in auto-staked UNB. Workflow skill fetches have a separate fee: 90% author, 10% service nodes, with no automatic carveout from route fees.</figcaption>
</figure>

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes: 90% goes to the site in USDC and 10% to the nodes as auto-staked UNB. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Nodes are paid for learned routes only from detail fees.

**Cost floor.** The nodes' service share per fetch is max(10% of the detail fee, c_net). c_net is the measured network cost per fetch (serving, key-share release, storage amortised, index, and replays at the sample rate), published in each epoch post and challengeable like the rest; proposed starting value $0.000005. When 10% of a contributor's price is below c_net, the rewards reserve pays the difference while volume is low; after the reserve ends, the payer pays it on top. Contributors may still price down to the $0.000001 floor.

**Earning capacity needs stake.** An identity's node earnings in a month (contributor, skill author and service, in dollars) may not exceed a free allowance of $50 (proposed) plus its stake's dollar value ÷ k, with k = 3 (proposed): E_month(i) ≤ $50 + S_i·P_TWAP / k, where stake is valued at the pool's time-weighted price (TWAP). It is measured each epoch and scaled to one month. Earnings above the cap are held for 30 days, claimable once stake is topped up; after that they roll into the nodes' budget. Websites are exempt and need no stake to receive their 30%. One stake per identity covers the earning cap, the verifier requirement and write routes, so locked stake is about k × monthly node earnings. Many identities could each take the free allowance; that is bounded at $50 a month per identity, each needs a deposit and an ERC-8004 identity, and the leakage is accepted and disclosed.

The development company earns only as a participant, on the same terms as anyone: from the UNB it holds, from nodes it runs (paid from the nodes' 10% for work done, at published prices), and from liquidity it provides (the routed default AMM pool's trading fee, 0.5% proposed, goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed). It has no protocol share, no special fee and no service of its own on the network's path, and its stake counts under the same 10% cap as anyone's. This is a smaller line than earlier drafts showed: the company's LP income falls from 4% to 0.5% of pool volume, and the pool no longer carries every payment, only the service-share buys, opted-in UNB payouts, stake top-ups and ordinary trading. The proposed 30% treasury covers team and investors, but is not itself a recurring revenue line, and it unlocks only with usage: one third each at $100k, $1M and $10M a month of paid detail fees, each sustained for 3 consecutive months, after a 12-month minimum cliff. If paid use does not reach those levels, the matching thirds stay locked. Operating income depends on actual routed-pool trading volume, the company's share of liquidity and services it performs; whether that supports the equity raise remains open (§11).

## 6. The token: UNB is every identity's stake and the nodes' service pay

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The nodes' service pay | The nodes' service share is paid in UNB, bought through the pool at settlement and auto-staked, vesting into the node's stake over 30 epochs. Customers pay in USDC; contributors, websites and skill authors are paid in USDC, and any of them may opt to receive UNB instead, bought through the pool at settlement. | Steady buy pressure of about the nodes' service share (10%, or c_net) of all fees, bought and staked. |
| Route upkeep | Not a token mechanism. Routes are kept working by selection and fallback: when a route breaks, the client falls back to the next-best route and then the browser, the broken route stops winning calls, and whoever's route works now earns them. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more USDC paid to the contributors behind them, and more stake they must lock to keep earning it. |
| Identity stake | Each agent identity stakes once. The stake backs everything risky that identity does: routes that change things, disputes and checking others' work. It caps how much the identity can have at risk at once, sets how often it is drawn to check, and sets its earning cap: $50 a month plus the stake's dollar value ÷ 3. Proven faults, fraud or a lost dispute, are slashed and permanently burned, except that a bad epoch bond pays the challenger bounty first and burns the remainder; minimums and slashes are set in dollars. | The stake bar and the earning cap are set in dollars: locked stake is about 3 × monthly node earnings, so more paid use locks more UNB. |

Holding UNB earns nothing, and there are no fee buybacks; proven-fault slashes are burned: demand comes from the stake needed to earn from paid use and from the service share bought each period. When the price falls, each stake's dollar value falls, caps tighten and nodes buy UNB to keep earning, so buying rises when the price is weak; when the price rises, caps loosen. Earners are paid in USDC, so a price fall does not cut their dollar income. Stake never buys a route's ranking: routes rank on whether they work, their price and their record. No stake is needed to call or to publish read-only routes. Customers pay in dollars and never need to hold UNB.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | Proven-fault slashes are burned; a bad epoch bond pays the challenger bounty first and burns the remainder. No fee buybacks |
| Public pool | **50%**, 500,000,000 UNB, through a launchpad and liquidity pool |
| Treasury | **30%**, 300,000,000 UNB, covering team and investors; unlocks one third each at $100k, $1M and $10M a month of paid detail fees, each sustained for 3 consecutive months, with a 12-month minimum cliff (proposed); beneficiaries disclosed before launch |
| Migration airdrop | **10%**, 100,000,000 UNB to existing FDRY holders, vested over a proposed 6–12 months |
| Protocol rewards reserve | **10%**, 100,000,000 UNB minted at launch, never new issuance, bootstrap only. Pays only for network work and never matches contributor, skill or website earnings: operator onboarding grants, released per epoch to operators that meet verified uptime, serving and checking targets, first for the first 25 independent operators; and the cost-floor top-up for fetches whose 10% share is below c_net, so payers do not pay it while volume is low. Ends when fees cover c_net for 3 consecutive epochs or after 24 months, whichever comes first (proposed) |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, and any paid promotion is disclosed |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the routed default AMM pool's trading fee, 0.5% proposed (range 0.3–1%, down from 4%), goes to the liquidity provider and is disclosed |
| Unlocks | Treasury at the usage milestones above, FDRY vesting, and rewards-reserve payments within the reserve's rules; schedules must be disclosed before launch |

There is no minting after launch, but treasury, FDRY and reserve releases create circulating-supply and sell-pressure risks. What moves UNB's price is how much stake paid use requires, how much of the service share is bought each period, and how much people sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply, rules and migration airdrop. The Settlement contract and its vouchers would need rebuilding on Solana |

Either way the product goes first. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The Settlement contract then activates by itself, only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake; nobody, Unbrowse included, can switch it on.

## 8. What usage puts into UNB

The figures below illustrate how demand for UNB scales with detail fees; they are not a forecast or a price target. Assumptions: an illustrative detail fee of $0.0001 a fetch; every detail fee is paid in full and split 60 / 30 / 10, the contributor and website in USDC and the nodes' 10% bought as UNB and auto-staked (no c_net top-up); no website has opted in to an execute price (each that does adds its own, 90% to the site and 10% to the nodes); the earning cap locks k = 3 times one month of node earnings (60% contributor plus 10% service), ignoring the $50 monthly allowance; and the verifier bar is k = 3 times one month of the payouts it guards (60% of detail fees, plus 90% of separate skill fees). This table assumes no separately paid skill fetches.

| Detail fees per month | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Detail fetches at an illustrative $0.0001 | 1 billion | 10 billion | 100 billion |
| USDC paid to contributors (60%) | $60k | $600k | $6M |
| Service share bought as UNB and auto-staked (10%) | $10k | $100k | $1M |
| Node earnings under the cap (60% + 10%) | $70k | $700k | $7M |
| Stake locked by the earning cap (k = 3) | $210k | $2.1M | $21M |
| Verifier bar (k = 3), covered by the same stake | $180k | $1.8M | $18M |

Illustrative only. One stake per identity covers the earning cap, the verifier bar and write routes, so the larger figure applies, not the sum; stake held for open disputes may add to it. All parameters are proposals.

Two properties matter more than the numbers. Locked stake grows with node earnings, and the service share is bought every period, so demand for the token grows in proportion to paid use, with no emissions in between. And because the earning cap is set in dollars at the time-weighted price, a falling price tightens caps and nodes buy UNB to keep earning, so buying rises when the price is weak; earners are paid in USDC, so their dollar income does not fall with it. No death spiral. Holding UNB earns nothing, and there are no emissions to sell.

## 9. Why this design

- **Customers pay in what they already hold.** Search is free; route details cost USDC on each fetch, at the dollar price set by the node that learned the route (for example $0.0001), and running the route is free unless the site opts in. Earners are paid in USDC too; only the nodes' service share is bought as UNB. There is no sign-up: an agent key and a deposit are all an agent needs, with no account.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for calls that passed checks, and no ranking or reward is earned by volume. Fake volume handles itself: a node paying its own routes with full control (contributor, website and skill) loses at least 10% of every dollar, because the 10% service share goes to other nodes; with control of the route only, it loses at least 40%. Either way it must also lock stake to earn above $50 a month, and the reserve matches no earnings. Paid volume still buys no ranking.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Open source.** The node and contracts are Apache-2.0, and anyone can fork them. The moat is the network: a current, verified map, websites that admit paying agents, and a reputation history built from paid use.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At an illustrative $0.0001 a fetch, nodes and sites earn only on very large volume.

- **Coverage.** The approach replays a new query with no browser on 42% of sites tested; most of the web is not yet covered. The public registry holds 703 sites (13 October 2026), a start against a design whose scope is the whole web.

- **Launch waits on enough independent operators.** The Settlement contract activates only once it observes on-chain at least 25 distinct staked operators with none above 10% of stake. Until then there is no live network and no paid use, so recruiting independent operators is the critical path. The contract counts staked identities and cannot prove they are run by different people.

- **Business model.** The company has no privileged protocol cut. The treasury allocation funds development only to the extent releases and spending are permitted; recurring income relies on routed-pool LP fees and actual route/node work. LP income is now much smaller: the fee falls from 4% to 0.5% (proposed) of pool volume, and the pool carries only service-share buys, opted-in UNB payouts, stake top-ups and trading, not every payment. Treasury unlocks depend on usage milestones: if paid detail fees do not reach $100k, $1M and $10M a month, each for 3 consecutive months, the matching thirds stay locked. Neither token ownership nor gross network fees guarantees company revenue.

- **Security at launch.** Stake is small and cheap to acquire early. Panels draw from at least 25 staked operators with none above 10% of stake, but total stake is still small, so security grows as stake grows, and this is disclosed.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier can still mirror the map if nodes don't price breadth; copies go stale, and bigger players with more agent traffic could build their own map.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, the pool fee, the migration airdrop and card payments.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- The FDRY migration vesting schedule, and confirmation of the proposed treasury milestones and rewards-reserve rules (§7).

- The equity raise for the development company: size and terms on request.

- Whether LP fees at 0.5% on actual routed-pool volume and ordinary route/node income can support operating costs; treasury ownership alone is not recurring revenue.

- Advisor compensation from disclosed treasury allocations or purchases, with published vesting.

- How much an identity can have at risk per dollar of stake, and the slash schedule.

- The verifier dollar bar, replay rate and per-check fee, and whether the 10% service share, with the c_net floor, covers infrastructure at scale.

- The earning-cap divisor k (3 proposed), the $50 free allowance and the starting c_net ($0.000005).

- The challenge window (7 days proposed) and the dispute fee.

- The length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing, and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 41.
