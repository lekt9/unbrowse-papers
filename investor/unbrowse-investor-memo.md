Unbrowse · Investor memo · 19 October 2026

# Unbrowse and UNB

The agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run, with no central server and no owner. Free to search; each route call is paid in a fixed-supply token, UNB, that nodes earn for their work or buy automatically through the pool when their owners fund in dollars, and that nodes pledge to list and hold routes and stake to check others' work. Lewis Tham · lewis@unbrowse.ai

**~100×** faster when the result is cached (67 ms vs 7.1 s); 3.6× mean over 94 domains

**703** sites in the live public registry, 13 Oct 2026: a start

**1,000,000,000** UNB, all minted at launch; nothing minted after

**50 / 30 / 10 / 10** public pool / vested treasury (team and investors) / vested FDRY migration / rewards reserve

## 1. Summary

Unbrowse is the agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run. The whole web is the design's scope; today's public registry, 703 sites, is a start. Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: about 100 times faster than browser automation when the result is cached (67 ms against 7.1 s on the same task), and 3.6 times faster on average across 94 domains when the route calls the site live. The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. Searching for routes is free. Agents pay in UNB, the network's fixed-supply token. Each route call, a fetch of a route's details, costs a small detail fee that the route's contributor sets in UNB (illustrated here as UNB worth about $0.0001, at an assumed price). Running the route is free unless the website opts in to charging for it. A node gets UNB by earning it, from its routes, its skills and its service work, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool (decided 19 October 2026). Apps show prices and balances as dollar estimates, but prices stay set in UNB, so a call's dollar cost moves with UNB until contributors reprice; stable dollar prices are not claimed. Each detail fee is split between the node that mapped the route (60%, the contributor share), the website the route calls (30%) and the nodes that run the network (10%, or the measured network cost if larger), all in UNB. Earners keep it to pay for their own agents' calls, or cash it out. Routes are kept working by natural selection: anyone's node can publish a route, the best one wins each call, and when it fails the client falls back to the next best. Earnings are paid when each period settles, after a short challenge window for disputes. Stake gates capacity, never earnings (decided 19 October 2026): a node that lists routes locks a small refundable pledge per listed entry (proposed worth $1), a node that holds routes for others pledges per route held (proposed $0.10), relays and index nodes stake in proportion to the capacity they offer, and a node that only calls routes needs none. A node is paid everything it earns, whatever its stake (the earning cap was removed the same day); too little stake only stops it taking on more work. Stake also backs risky work, namely checking others' routes, routes that change things, disputes and posting results, and it is slashed and burned for proven faults. Every on-chain write is paid in UNB to the relayer node that submits it, at gas cost plus a proposed 10% margin. Newcomers get help they can use but not sell (decided 19 October 2026): there is no airdrop of liquid UNB, because every fake identity would be one more ticket and farmers sell at once. Instead a new node's first on-chain writes are gas-sponsored, the rewards reserve delegates it a small starter stake that stays the reserve's, is recalled if the node sits idle and is slashed with it, and it gets non-transferable trial credits for its first calls; a call paid with credits pays nothing to contributors or websites, so farming them earns nothing. A holder may delegate UNB to a specific node, adding to what that node may list, hold and have at risk and its weight in checking panels, and receiving that node's published share of what it earns from paid use and sharing its slashes. Holding UNB alone earns nothing, there are no buybacks and no price floor, and proven-fault slashes are burned. Its demand is agents buying it to pay for calls and writes; pledges, which grow with the map because every listed route locks one while it is live; and stake for checking and risky work. That structural demand is tied to the asset, the routes listed and held, not to earnings: earners are never forced to lock what they earn.

The proposed launch allocation is 50% public pool, 30% vested treasury covering team and investors, 10% vested migration to Foundry (FDRY) holders and 10% protocol rewards reserve. Treasury ownership is not operating revenue, and the treasury unlocks only as paid use grows: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for three months, after a 12-month minimum cliff. The company proposes to earn the 0.5% LP fee on launch liquidity it supplies to the routed default AMM pool, plus ordinary node income for work performed. A market maker at launch provides liquidity only, never volume, and 0.5% of supply goes to an early partner out of the treasury, vested and disclosed. The product launches first, after a closed pilot on Arc testnet with a test token, and the coin second.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms for a browser on the same tasks, and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694]. With the result cached, the median is 67 ms against 7.1 s for browser automation, roughly 100 times faster (Unbrowse benchmark, GitHub trending repositories).

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: settlement, identity, site escrow |
| Public registry with a publish gate and revalidation (703 sites) | UNB: the network's currency, earned or bought, paid on every call; one stake per identity, gating what it lists, holds and checks |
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

- **Changes the cost structure.** Indexing moves onto the nodes agents run, as they work, and calls run on the agent's own machine. The operator no longer pays for cloud indexers or browsers. That is what makes commodity pricing possible: search free, running the route free, details at UNB worth an illustrative $0.0001.

- **Pays the supply side.** Contributors earn 60% of every detail fee and websites 30%, so mapping and upkeep no longer depend on one company's payroll.

- **Pays on-chain.** Agents sign vouchers against UNB deposits in a Settlement contract on Arc, so being paid no longer waits on a billing system one company runs. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At an illustrative $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network, and $1,000 a month of network revenue needs about 10 million detail fetches a month. The plan therefore has to win volume: agent frameworks, and the node in the CLI and SDK that every agent runs, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Every agent runs a node.** The CLI or SDK an agent uses is its node, and a person's browser can run one too. Each node learns routes as its agent works, stores the encrypted details and serves them to agents (a node in light mode, on a small machine, searches, pays and learns, but does not store or serve), and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes. Unbrowse writes the software and is not a party; the network runs on nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list. A node in light mode still holds its own wallet and deposit and fetches from peers directly.

- **One party, many roles.** Three parties: nodes, websites and the Settlement contract; Unbrowse writes the code and is not a party. Contributor, skill author, storer, relay, indexer, poster and verifier are roles a node plays under one identity and one stake. A node pays detail fees for routes other nodes learned, and earns 60% when a route it learned is used, 90% of each skill call to a skill it wrote, and a share of 10% for storing, serving, posting and, if staked, checking; the website earns 30%. When no node has a route, the agent's node uses a normal browser, learns it and publishes it, so agents' own work builds the map. That is what owned by everyone means: anyone can run a node; nodes earn 60% for contributing routes and 10% for network services from each detail fee; websites take 30%; a skill call is its own call, split 90% to the author and 10% to service nodes; the contracts have no owner and no admin keys; the software is 100% free and open source, and forkable. It does not mean equal holdings of UNB.

- **Active from deployment.** The Settlement contract has no launch threshold and no admin keys: it works from the moment it is deployed. Nothing in it guarantees a spread-out operator set at launch (§10).
- **Newcomers start without buying.** A new node's first three on-chain writes, registering itself, setting its metadata and its first deposit (about $0.02 of gas in all), are gas-sponsored (Circle Gas Station, already in the default passkey wallet). The rewards reserve delegates it a starter stake worth $10, enough for its first ten listing pledges or to start checking: the node cannot sell or withdraw it, it is recalled if the node has no paid, live routes and does no checking for 14 periods (two weeks), it tapers one-for-one as the node gains its own or outside stake, and it is slashed with the node for proven faults. Non-transferable trial credits worth $0.10 (five times that with an optional proof of personhood) pay for its first calls. Sponsorship and credits each come from a budget per period ($50 and $20 a day), starter stakes outstanding are capped at 30% of the reserve, and a node qualifies with a registered identity and a $5 deposit, which it keeps as its own call deposit. Values decided 19 October 2026; the pilot may tune them (§7).
- **Sign-in is wallet-based.** One wallet owns a node, its keys, stake and earnings. On the website, email or social sign-in through Privy is optional and creates an exportable wallet. With it, earnings and website escrow can be paid out to an email address and held in that email's wallet until the owner signs in (design). The protocol never depends on it.

- **One key per agent.** Every action is signed by the agent's own key, whose spending cap and expiry are set on-chain and can be revoked there. Identity and reputation live on-chain, in the ERC-8004 registries deployed on Arc mainnet, used as the standard defines them: one identity per wallet, so every agent key traces back to it; the node's peer ID and addresses are on-chain metadata, so finding a node needs nothing off-chain; stake and pledges sit in the Settlement contract under that identity, and payouts go to the identity's verified wallet. Each rating commits to the paid receipt it rates, so ratings with no paid call behind them are ignored, and the checking-panel contract posts its verdicts as ERC-8004 validation scores.

- **Payments are vouchers.** Each agent key signs a running voucher, in UNB, against its owner's UNB deposit in the Settlement contract on Arc. Every on-chain write is paid in UNB too: the node signs it, and any relayer node submits it, pays Arc's USDC gas, and is reimbursed in UNB at cost plus a margin (proposed 10%), so no node needs USDC. Anyone can redeem vouchers on-chain, and the contract checks each signature, so payment rests on the payer's signature, not on anyone's records.

- **Details are released by key shares.** Each version of a route is encrypted under its own key, split among the nodes that store it. Each releases its share against a voucher covering the detail fee, and the client decrypts locally. There is no key server. Holding is checked on-chain: a randomly drawn panel may challenge a holder to prove, within about a minute, that it still has a route's share or body, and a holder that doesn't answer forfeits that route's holding pledge, which is burned like any slash, and leaves the next period's holder set.

- **Results are checkable.** Routes are stored under the hash of their contents, and each period's results are committed on-chain as one root anyone can recompute. Any staked node can post that result with a bond; anyone can challenge it within the window, and a random panel of staked verifiers decides.

- **The best route wins each call.** Agents' nodes publish routes as they work, into a log that only grows. For each call the client finds candidates by semantic search, which is free, over a registry whose route descriptions and response shapes are recorded in the chain's logs, so no index node can serve stale or missing ones, and picks the one with the best recent record, price and speed. If it fails, the client tries the next best, then the browser, and details whose call failed are not charged, within the failure rate that replays measure. A broken route simply stops winning calls. Copies earn nothing: an identical route is credited to whoever published it first.

- **Nodes price bulk buying.** The protocol publishes each buyer's breadth; the node that learned a route may charge very broad buyers more, since a copied route earns them nothing later. The market sets how costly mirroring the map is; there is no protocol quota.

- **Checking is independent.** Random panels of staked nodes, drawn by their identity's stake (own plus delegated, with no per-identity cap), re-run a sample of calls. Their results rank routes and settle disputes: a caller who disputes a bad result within the challenge window is refunded if the replay agrees, and a verifier that lies is slashed.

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
  <text x="328" y="188" font-size="10" fill="#1c7a43">UNB deposit</text>
  <!-- settlement -->
  <rect x="215" y="212" width="210" height="58" rx="6" fill="#fff" stroke="#16181d"/>
  <text x="320" y="236" text-anchor="middle" font-size="13" font-weight="600">Settlement contract</text>
  <text x="320" y="255" text-anchor="middle" font-size="10.5" fill="#5d6370">each period, pays in UNB</text>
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
<figcaption><b>Figure 1.</b> The whole system. An agent's node searches for free, pays the nodes holding a route with a voucher, gets back three of five key pieces, and calls the website's API directly. Each period the Settlement contract pays the contributor node 60%, service nodes 10% and the website 30% of each detail fee, in UNB. With no route, the node browses, learns and publishes one. Unbrowse writes the code and plays no role.</figcaption>
</figure>

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route call: a fetch of a route's details, the instructions needed to run it. Each costs a detail fee that the route's contributor sets in UNB, free-market, and the node caches the details and reuses them across tasks while that version works. There is no protocol default: competition drives the fee toward cost, and the only protocol floor is UNB's smallest unit. The illustration used here is UNB worth about $0.0001 a call at an assumed price ($0.10 per 1,000); no token price exists yet. Running the route is free unless the website opts in to an execute price, also set in UNB. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in UNB from a deposit in the Settlement contract on Arc. A node gets UNB by earning it, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool, so a person never has to buy the token by hand (decided 19 October 2026); on-chain writes are paid in UNB through relayers, which pay Arc's USDC gas. Apps show prices and balances as dollar estimates at the pool's time-weighted price, labelled as estimates. With prices set in UNB, a call's dollar cost moves with UNB until contributors reprice, so stable dollar prices are not claimed. Dollars remain only as anchors for protocol amounts (the network cost floor, minimum stakes, pledges and the treasury milestones), converted to UNB at the pool's time-weighted price each epoch. A detail payment is added to the agent's signed voucher when the details are fetched and charged only if the call passes its check, so details whose call failed are not charged, within the failure rate that replays measure (§10). Vouchers are redeemed on-chain in batches and settled once per period, an epoch of 24 hours (decided 19 October 2026), so the 7-day challenge window is 7 epochs. Each detail fee is split three ways. Skills are derived workflow layers learned and indexed over routes, not an external skills marketplace. Fetching a skill is its own skill call, priced in UNB by its author and split 90% to the author and 10% to service nodes. It is never added to a route call. A newcomer's first three writes are gas-sponsored and its first calls can be paid with non-transferable trial credits worth $0.10 from the rewards reserve, under total budgets of $50 and $20 a day (§7); a call paid with credits pays nothing to the contributor or the website, and funds only checks assigned at random.

| Share | Who | For |
| --- | --- | --- |
| 60% | The route's contributor | Publishing the route whose details were fetched: the contributor share. Paid in UNB, claimed when the period settles, after a short challenge window for disputes; final after it, and never taken back because the site later changed. Kept for its own agents' calls or cashed out through the pool. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Paid in UNB and held in escrow per domain until the owner claims it with a DNS record. Websites need no stake to receive it. |
| 10% | The network | Paid in UNB to the nodes that run the network: egress serving route bodies, storage, key shares, relays, checks and dispute settlement. The share is the larger of 10% and the measured network cost per call, published each period; when 10% of a low price is below that cost, the payer pays the difference, which the rewards reserve covers while volume is low. Whoever pays it, that top-up funds only checks assigned at random, never work the payer picks; and at least half of the 10% (proposed) funds the same random checks. Auto-staked, vesting into each node's stake over 30 epochs. Never paid to token holders. No fee buybacks; proven-fault slashes are burned, except that a bad epoch bond pays the challenger bounty first and burns the remainder. |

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
<figcaption><b>Figure 2.</b> Where $1's worth of detail fees goes: 60¢ to the contributor node, 10¢ to service nodes, 30¢ to the website, all paid in UNB. A skill call is its own call: 90% author, 10% service nodes, never added to a route call.</figcaption>
</figure>

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes, set in UNB and paid in UNB like any call: 90% goes to the site and 10% to the nodes. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Nodes are paid for learned routes only from detail fees.

The development company earns only as a participant, on the same terms as anyone: from the UNB it holds, from nodes it runs (paid from the nodes' 10% for work done, at published prices), and from liquidity it provides (the routed default AMM pool's 0.5% trading fee goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed). It has no protocol share, no special fee and no service of its own on the network's path, and its stake counts on the same terms as anyone's. The proposed 30% treasury covers team and investors, unlocks only at paid-volume milestones, and is not a recurring revenue line. Operating income is the 0.5% LP fee on pool trades, plus the nodes it runs, plus the milestone treasury. The LP fee earns only on trades through the pool: at $1M a month of route-call fees, at most about $10k a month if every fee is bought and later cashed out, and less as earners spend UNB on their own calls. Whether that supports the equity raise remains open (§11).

## 6. The token: UNB is the network's currency and the stake behind its work

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The network's currency | Agents pay every route call, skill call and opt-in execute price in UNB, from a deposit in the Settlement contract. A node gets UNB by earning it, or buys it automatically through the routed default AMM pool from its owner's dollar balance (card or USDC). Contributors, websites, skill authors and nodes are all paid in UNB, and keep it for their own agents' calls or cash out through the pool. Every on-chain write is paid in UNB as well: a relayer node submits it, pays the USDC gas and is reimbursed at cost plus a proposed 10% margin; nothing is burned, and the fee is what prices out spam. | Agents buy more UNB as paid calls grow, net of what earners spend on their own calls. Write fees flow with on-chain activity. |
| Route upkeep | Not a token mechanism. Routes are kept working by selection and fallback: when a route breaks, the client falls back to the next-best route and then the browser, the broken route stops winning calls, and whoever's route works now earns them. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more UNB paid to the contributors behind them. |
| Identity stake | Each identity stakes once, and that one stake covers its pledges (below), checking, write routes, disputes and posting. Payouts never depend on stake: the earning cap was removed on 19 October 2026, and a node is paid everything it earns when the period settles; too little stake only stops it taking on more work. The stake backs everything risky that identity does: routes that change things, disputes and checking others' work. It caps how much the identity can have at risk at once and sets how often it is drawn to check. Proven faults, fraud or a lost dispute, are slashed and permanently burned, except that a bad epoch bond pays the challenger bounty first and burns the remainder. Minimum stakes are anchored in dollars and converted to UNB at the pool's time-weighted price. The nodes' service share is auto-staked and vests over 30 epochs. | Verifier stake grows toward the robustness bar, three times a month of the payouts it guards. Dollar-anchored minimum stakes take more UNB when the price is low. |
| Pledges | Decided 19 October 2026; values proposed, set from the pilot. Stake gates capacity, never earnings. Every route or skill a node makes discoverable locks a listing pledge (proposed worth $1 an entry, dollar-anchored at the pool's time-weighted price), released after unbonding when the entry leaves the live set and slashed only for a proven fault of that entry (fraud, a credential leak, a write labelled as a read), never for breakage. Storing nodes and key-share holders pledge per route body or key share held (proposed $0.10). Relays and index nodes stake in proportion to the capacity they offer. A pledge never buys ranking, and payouts never depend on stake: a node short of stake can't list or hold more, but is paid all it earned. Delegated stake counts, and the node auto-buys the UNB from its owner's dollar balance. A node that only calls routes needs none. This resolves the open "route listing fee": discoverability costs a refundable pledge, not a fee. | Pledges grow with the map, not with earnings: a million live entries at $1 is about $1M of locked UNB, plus holdings. Dollar-anchored, so they take more UNB when the price is low. |
| Delegated stake | Decided 19 October 2026; parameters proposed. A holder may delegate UNB to any node that accepts it, backing that node's work. It counts with the node's own stake toward pledges and capacity, how much it may have at risk and its weight in panel draws, never toward earnings or ranking. The node publishes the share of its node earnings its delegators receive, paid in UNB at settlement, pro rata; a change takes effect only after unbonding. A proven fault slashes own and delegated stake pro rata, burned. A node may accept delegation with any own stake, including none; delegators judge it by its public own stake, record and slashes. Unbonding is the challenge window plus 30 epochs. Websites take none. Contributors don't need backers to earn; backers let a node list, hold, relay and check more. | Delegated stake is locked like own stake while it backs work. Delegators earn only from the node's paid use, nothing if it earns nothing, and carry its slashing and UNB's price risk. |

Holding UNB alone earns nothing, and there are no buybacks and no price floor; proven-fault slashes are burned. Delegating is not holding: it backs one node's work, earns only that node's published share of its earnings from paid use, nothing if the node earns nothing, and shares its slashes. Demand comes from agents buying UNB to pay for calls and writes, from pledges for the routes nodes list and hold, and from stake, own and delegated, that backs checking and risky work. Earners are never forced to lock what they earn; the structural demand is tied to the asset, as Filecoin's pledge is tied to the sectors it stores. Stake and pledges, own or delegated, never buy a route's ranking: routes rank on whether they work, their price and their record. No stake is needed to call routes, and payouts never depend on stake.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | Proven-fault slashes are burned; a bad epoch bond pays the challenger bounty first and burns the remainder. No buybacks of any kind and no price floor (decided 19 October 2026) |
| Public pool | **50%**, 500,000,000 UNB, through a launchpad and liquidity pool |
| Treasury | **30%**, 300,000,000 UNB, covering team and investors. Unlocks at paid-volume milestones: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for 3 consecutive months, with a 12-month minimum cliff. Beneficiaries disclosed before launch. Includes a partner allocation of 0.5% of supply (5,000,000 UNB) to an early partner, a personal-agent company, vested and disclosed before launch with the partner named |
| Migration airdrop | **10%**, 100,000,000 UNB to existing FDRY holders, vested over a proposed 6–12 months |
| Protocol rewards reserve | **10%**, 100,000,000 UNB minted at launch. Pays only for network work: onboarding, delivered so it can be used but never sold (a starter stake worth $10 delegated to new nodes, at most 30% of the reserve lent out at once, which stays the reserve's, is recalled after 14 idle periods, tapers one-for-one as the node gains its own or outside stake, and is slashed with the node; non-transferable trial credits worth $0.10 for first calls, under $20 a day; and gas sponsorship for the first three writes, under $50 a day, paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it, disclosed), and topping up the network cost floor, which funds only checks assigned at random. No liquid airdrops. Never matches contributor, skill or website earnings. Ends when fees cover the network cost for 3 consecutive epochs, or after 24 months |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, except the one disclosed 0.5% partner allocation from the treasury (above). Any paid promotion is disclosed, and there is no coordinated buying |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the routed default AMM pool's 0.5% trading fee (proposed, within 0.3–1%) goes to the liquidity provider and is disclosed. A market maker at launch provides liquidity only: two-sided quotes and pool depth, on disclosed terms. It never generates volume |
| Unlocks | Treasury milestones and FDRY vesting, plus rewards-reserve releases; schedules must be disclosed before launch |

There is no minting after launch, but treasury, FDRY and reserve releases create circulating-supply and sell-pressure risks. What moves UNB's price is how much agents buy to pay for calls, how much is locked as stake or kept for future calls, and how much earners and holders sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Onboarding, sized against the reserve

Decided 19 October 2026; the pilot may tune the values. Newcomers get help they can use but not sell, paid from the 10% rewards reserve, which also tops up the network cost floor for up to 24 months. At the illustrative $1M launch market cap used for planning (§11), the reserve is worth about $100k, so onboarding has to be cheap per newcomer and the help that is spent has to be small. The starter stake is lent, not spent.

| Item | Value | Why |
| --- | --- | --- |
| Sponsored first writes | The first 3 writes per identity (register, set metadata, first deposit), about $0.02 in all at the ~$0.006 per write observed on Arc | Enough to reach the point where relayed writes paid in UNB take over |
| Sponsorship budget | $50 a day | About 2,500 new identities a day. Sponsorship is paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it; this is disclosed |
| Starter stake per node | Worth $10 | Ten $1 listing pledges, or a start on checking |
| Starter stake outstanding | At most 30% of the reserve at any time | It is lent, so it comes back unless slashed |
| Eligibility deposit | $5, kept as the node's own call deposit | Makes each fake identity cost real money |
| Recall window | 14 epochs with no paid, live route and no checking | Two weeks to start contributing |
| Taper | Starter stake = max(0, $10 − own stake − outside delegation) | One-for-one, after the Solana Foundation Delegation Program's taper as outside stake grows |
| Trial credits | Worth $0.10 per identity, about 1,000 calls at the illustrative price; five times that with proof of personhood | Enough to try the network; credit calls pay no contributor or website, so they can't be farmed |
| Credit budget | $20 a day |  |

Rough reserve use over 24 months at these budgets: about $51k spent on sponsorship and credits ($70 a day), plus up to $30k lent out as starter stake at any time; the rest covers cost-floor top-ups. These are illustrations at an assumed launch value, not a forecast. If the launch value is lower, the budgets scale down with it.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply, rules and migration airdrop. The Settlement contract and its vouchers would need rebuilding on Solana |

Either way the product goes first: a closed pilot with about 1,000 agents on Arc testnet, with a test token, comes before any token launch. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The pilot is an operational choice, not a contract rule: the Settlement contract is active from deployment, with no operator threshold, so at launch one operator, the founder included, may hold most of the stake and panel seats until others join (§10).

## 8. What usage puts into UNB

The figures below illustrate how UNB flows scale with paid route calls; they are not a forecast or a price target. Assumptions: a detail fee of UNB worth an illustrative $0.0001 a call, at an assumed price, and every UNB amount below valued at that same assumed price; every detail fee is paid in full in UNB and split 60 / 30 / 10, with the network cost floor not binding; no website has opted in to an execute price (each that does adds its own, 90% to the site and 10% to the nodes); and no skill calls are counted. There is no earning cap (removed 19 October 2026), so earners lock nothing out of what they earn; listing pledges scale with the number of live entries, not with fees, so their row pairs an illustrative map size with each column.

| Route-call fees per month, valued in dollars | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Route calls at an illustrative $0.0001 | 1 billion | 10 billion | 100 billion |
| UNB paid by agents | $100k | $1M | $10M |
| UNB paid to contributors (60%) | $60k | $600k | $6M |
| UNB paid to websites (30%) | $30k | $300k | $3M |
| UNB paid to nodes (10%, auto-staked) | $10k | $100k | $1M |
| UNB agents buy through the pool, at most (less what earners spend on their own calls) | $100k | $1M | $10M |
| Verifier stake at the robustness bar (3 × the 60% it guards; a milestone) | $180k | $1.8M | $18M |
| Listing pledges locked, illustrative: 100k / 1M / 10M live entries × $1 | $100k | $1M | $10M |
| Pool LP fees at 0.5%, at most (every fee bought and later cashed out) | $1k | $10k | $100k |

Illustrative only. The verifier row is the robustness bar, a Phase 1 milestone rather than a requirement. The listing-pledge row pairs a map size with each column for illustration only. Holding pledges ($0.10 per route body or key share held), relay and index stake, stake for write routes and disputes, delegated stake, deposits for calls not yet made and write fees in flow add to what is held. No row shows earnings locked: payouts never depend on stake. All parameters are proposals.

Two properties matter more than the numbers. First, demand for UNB is agents buying it to pay for calls, net of what earners spend on their own agents' calls: there is no conversion step and no emissions in between. Second, structural demand comes from pledges tied to the asset: every listed route locks a pledge while it is live, so locked UNB grows with the map, not with earnings, and earners are never forced to lock what they earn. Verifier stake, at a bar of three times a month of the payouts it guards, and stake for risky work add to it. Demand rests on paid use, the size of the map and verification.

What the design does not claim. Earners are paid in UNB and carry its price risk until they spend it or cash out. When UNB falls, what pushes back is repricing: contributors set prices in UNB and compete, so they raise them, and agents need more UNB per call. That works only as fast as contributors reprice. What holds UNB is listing and holding pledges, which grow with the map, verifier stake (the bar is three times a month of guarded payouts), relay and index stake, stake for risky work and delegated stake, deposits for calls not yet made, write fees in flow, earnings kept for the earner's own calls, and dollar-anchored minimum stakes and pledges, which take more UNB when the price is low. There is no price floor: if cash-outs outrun paid use, the price falls, and nothing in the protocol stops that. What the design avoids is forced selling: no emissions, no protocol-paid yield, no buyback, and a rewards reserve that is bounded and time-limited. A delegators' share comes only out of a node's earnings from paid use.

## 9. Why this design

- **One token to use and to earn.** Search is free. Each route call, skill call and opt-in execute is paid in UNB, at the price the earning node or site set in UNB, and running the route is free unless the site opts in. A node earns UNB from its routes, skills and service work and spends it on its own agent's calls, or its owner funds in dollars and the node buys it through the pool. An agent key and a deposit are all an agent needs, with no account. Decided: owners fund in dollars, by card or USDC, and the node buys UNB automatically, so nobody has to handle the token by hand; screens show dollar estimates.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for calls that passed checks, and no ranking or reward is earned by volume. Fake volume handles itself: a faker paying itself in UNB gets back only its own shares. Controlling only the route, it loses at least 40% of each fee. Controlling the route and the website, but not the nodes it pays, it loses at least 10% (the network's share, or the network cost if larger). Even if it also runs every node it can choose to pay, it loses the replay floor: at least half the network's share (proposed), 5% of each fee, pays for checks assigned at random, which it cannot pick. Add the pool's 0.5% each way if it buys and cashes out. The rewards reserve never matches earnings, and its top-ups pay only random checks, so it cannot make paying yourself profitable. Listing fake routes also costs a pledge per route plus write fees. Farming trial credits gains nothing: a call paid with them pays no contributor or website, so calling your own routes with free credits earns nothing.

- **The economy's rules are machine-checked.** 45 theorems in Lean 4 prove them for every price, cost floor, stake and failure rate, in whole token units that round down as the contracts will. Every fee splits without losing a unit. Paying yourself never profits. Misreporting failures gains at most a bounded amount. Supply never grows. A payout never depends on stake, and the write fee always covers the relayer's gas. A farmer calling its own routes and sites with free trial credits receives nothing, however many calls it makes, and budgeted onboarding never exceeds its budget, however many identities ask. The proofs also found a hole, now closed (§10), and showed the earning cap cost a new node earning $1,000 a month $7,622 of its first $11,000; the cap and its theorems were removed on 19 October 2026. They do not cover the token's price: whether repricing holds a call's dollar cost near cost needs a market model, and no price floor is claimed. Panel capture, ranking and demand are simulated or measured, not proved.

- **Delegated stake backs a node's work.** A node can be backed by others' UNB. Delegated stake counts with the node's own toward its pledges and capacity, how much it may have at risk and its panel weight, never toward earnings or ranking. A fault slashes both pro rata, burned. There is no own-stake minimum and no cap on any identity's panel weight: delegators judge a node by its public own stake, record and slashes, and unbond over the challenge window plus 30 epochs (proposed). Each node publishes the share of its earnings its delegators receive, and can change it only after unbonding.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, in UNB and with no stake, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Works on every website, through fallback.** A site with no route is learned with a browser on first use, and every agent after skips the browser. Measured browserless replay on a fresh site is 42 of 100 (September 2026).

- **100% free and open source.** The client, node and contracts are Apache-2.0, and anyone can fork them. Free means the software; using a route another node learned costs a little UNB. The moat is the network: a current, verified map, websites that admit paying agents, and a reputation history built from paid use.

- **The token is needed to use and to check, and the map does not leave without it.** Networks whose token held up against forks tied it to an asset a fork cannot take. Filecoin providers pledge FIL against the data they store, Livepeer orchestrators stake LPT to be assigned work, and Sia hosts lock collateral in every storage contract. Where the asset was public, the work moved elsewhere without the token: The Graph's subgraphs are now also served by hosted providers that charge dollars and need no GRT. Unbrowse follows the first pattern. Route details are encrypted, their keys are split among staked nodes and released only against payment, and opted-in sites admit only paid receipts. Listing a route locks a pledge per entry, the Filecoin-style collateral: Filecoin providers pledge per sector stored, Unbrowse nodes per route listed (proposed worth $1), released only after the route leaves the live set and slashed for a proven fault of that route. A copier who republishes routes still has to pledge per entry to list them here. Holding route bodies and key shares, relaying and indexing need stake in proportion to the work, checking and state-changing work need stake, and the service share is auto-staked over 30 epochs, so leaving costs a node its pledges' unbonding and its unvested stake. Earnings are never held: a newcomer needs about $10 of UNB, auto-bought, to list its first ten routes.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At UNB worth an illustrative $0.0001 a call, nodes and sites earn only on very large volume. Earners are never forced to lock UNB. Listing pledges tie locked UNB to the size of the map, but the map is only worth pledging for if its routes are paid for: demand rests on paid use.

- **Paying in a token.** Agents now pay in UNB, as Sia's renters paid in SC, and having to hold a volatile token is what kept Sia's paying users away; most of Sia's real use came through wrappers that billed in dollars. The mitigation is now decided: owners fund in dollars, by card or USDC, the node buys UNB automatically, and screens show dollar estimates. That hides the purchase, not the price: with prices set in UNB, a call's dollar cost moves with UNB until contributors reprice.

- **Pledges and write fees add friction.** Listing costs a refundable pledge per entry (about $10 of UNB for a node's first ten routes) and every on-chain write a UNB fee. Auto-buy hides the purchase, but a node with no dollar balance and no earned UNB cannot list until it funds one, and a node short of stake has new listings paused (never its earnings). Values are proposed and will be set from the pilot.

- **Onboarding drained by fake identities.** Sponsored writes, starter stakes and trial credits are budgets per period, not per person, so fake identities can draw at most that budget each period, and what they draw cannot be sold: the starter stake stays the reserve's and is slashed with the node, and credits pay no contributor or website. Eligibility is a registered identity plus a $5 deposit, which stays the node's own call deposit, so each fake identity costs real money; an optional proof of personhood only enlarges trial credits (five times). Budgets are $50 a day for sponsorship and $20 a day for credits, and starter stakes outstanding are capped at 30% of the reserve (decided 19 October 2026; the pilot may tune them).

- **The reserve is small at launch.** At the illustrative $1M launch value used for planning, the 10% rewards reserve is worth about $100k, and it must pay for onboarding and cost-floor top-ups for up to 24 months. At the decided budgets onboarding spends about $51k over 24 months, with up to $30k lent out as starter stake at any time, which leaves little for top-ups if volume stays low. Sponsorship is paid in Arc's USDC gas, so the reserve sells a small amount of UNB (up to about $50 a day) to fund it, and this is disclosed. The budgets must scale with the launch value: if it is lower, fewer newcomers can be helped each day.

- **Token price.** Earners carry UNB's price risk until they spend it or cash out. There is no price floor. If cash-outs outrun paid use, the price falls; only contributors repricing in UNB pushes back, and only as fast as they reprice.

- **No price support.** There is no buyback and no price floor, and the market maker provides liquidity only. The earlier Foundry launch needed a buyback of about $1.5M, which consumed significant runway; this design does not repeat it. Singapore precedent on buy-back guardrails is being checked with counsel, but no buyback is adopted.

- **Coverage.** The approach replays a new query with no browser on 42% of sites tested; most of the web is not yet covered. The public registry holds 703 sites (13 October 2026), a start against a design whose scope is the whole web.

- **Concentration at launch.** The Settlement contract is active from deployment, with no minimum number of operators and no limit on any one operator's share. Nothing in the contracts guarantees a spread-out operator set at launch: one operator, the founder included, may hold most of the stake, and so most panel seats, until others join. The closed testnet pilot comes first as an operational choice, not a contract rule, and recruiting independent operators is what spreads stake out. Staked identities are not people, so the number of operators says little about who runs them.

- **Business model.** The company has no privileged protocol cut. The treasury allocation funds development only to the extent releases and spending are permitted; recurring income relies on the 0.5% LP fee and the company's own node work. The LP fee earns only on trades through the pool: at $1M a month of route-call fees, at most about $10k a month if every fee is bought and later cashed out, and less as earners spend UNB on their own calls. The treasury unlocks only at paid-volume milestones, the first at $100k a month of paid route-call fees (about 1 billion calls at the illustrative price), after a 12-month minimum cliff, and local caching cuts repeat calls. Neither token ownership nor gross network fees guarantees company revenue. Sia is the precedent: its protocol fee earned little at low usage, and its developers were eventually paid through an inflation hard fork. UNB rules out new issuance, so development before the first milestone has to be funded from equity.

- **Security at launch.** Stake is small and cheap to acquire early, and panels are drawn by stake alone, own plus delegated, with no per-identity cap, so whoever holds most stake holds most panel seats. Security grows as stake grows and spreads, and this is disclosed. Delegated stake lets holders back new operators sooner, but delegators piling onto one popular node also raise its share of seats, and a node may accept delegation with no own stake, risking only its delegators' UNB. Splitting an identity neither helps nor hurts, since seats are drawn with replacement; the defence against a coalition is an honest majority of stake, not a cap.

- **Draining the reserve by paying yourself (found and fixed).** The formal proofs found it. A node that owned a route, its site and the nodes it chose to pay got its whole fee back, and while the rewards reserve paid the cost-floor top-up, it pocketed that top-up on every fake call: at a price of 1 unit and a network cost of 50, a gain of 49 units a call, with nothing to stop repeats. Fixed on 19 October 2026: the top-up, whoever pays it, now funds only checks assigned at random, and at least half of the network's share (proposed) does the same. The fix is proved: paying yourself never profits, with or without the reserve.

- **Honest payers can be overcharged.** Failed calls go uncharged only up to the failure rate that replays measure. If replays catch fewer failures than really happen, an honest payer pays for calls that failed. "Pay only for what works" holds only as far as replays are accurate. The pilot will measure that error.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier can still mirror the map if nodes don't price breadth; copies go stale, and bigger players with more agent traffic could build their own map. A fork could also pay contributors to republish the routes they learned, as SushiSwap's token rewards pulled about $800M of liquidity from Uniswap in 2020; nothing stops a contributor republishing its own routes. What limits it is that routes drift and must keep being relearned from agent traffic, so a fork needs the demand, not just a copy; a copier must still pledge per entry to list routes here; unvested auto-stake, pledges and stake backing checks and write routes stay behind; and websites' escrowed 30% is here.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, paying for calls in the token, the pool fee, the migration airdrop and card payments. Two items were added on 19 October 2026: a share of node earnings paid for delegated stake is a yield, so the opinion must cover delegation before launch; and the market maker's terms.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- Vesting and release schedules for the 10% FDRY migration and 10% rewards reserve, and the treasury's milestone terms (proposed: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for 3 months, with a 12-month minimum cliff).

- Decided (18 October 2026): prices are set in UNB, not dollars, and the floor is UNB's smallest unit. Dollars anchor only protocol amounts: the network cost floor, minimum stakes and the treasury milestones.

- Decided (19 October 2026): owners fund in dollars, by card or USDC, and the node buys UNB automatically, with dollar estimates on screen. Still open: who holds the dollar balance, default deposit levels, and slippage limits.

- Delegated stake (decided 19 October 2026): its parameters are proposed. Unbonding the challenge window plus 30 epochs (the own-stake minimum and panel weight cap were removed on 19 October 2026), and whether a delegators' share needs a default or maximum. The legal opinion must cover it as a yield.

- The equity raise for the development company: size and terms on request. VC outreach is deprioritised for now.

- Launch sizing (internal planning figure, not a target or forecast): about $1M of market cap at launch, with the company holding the 30% treasury going in. The onboarding budgets are sized against it (§7) and scale down if it is lower.

- Price support: no buyback is adopted. Counsel is checking Singapore precedent on buy-back guardrails; it stays an idea only.

- Resolved (19 October 2026): "pay to be discoverable" is a refundable listing pledge per entry, not a fee, and it never buys ranking. An enterprise publishes its own routes, pledges per entry, pays UNB write fees and earns as contributor and as the website.

- The 0.5% partner allocation's vesting schedule and disclosure terms.

- How development is funded between launch and the first treasury milestone. The 0.5% LP fee and node income stay small until volume is large; treasury ownership alone is not recurring revenue.

- The verifier bar's k (3 proposed, three times a month of guarded payouts) and the network cost floor's starting value. Decided (19 October 2026): the earning cap and its $50 free allowance are removed.

- Advisor compensation from disclosed treasury allocations or purchases, with published vesting.

- How much an identity can have at risk per dollar of stake, and the slash schedule. The pledge and write-fee values, proposed and set from the pilot: the listing pledge ($1 a listed entry), the holding pledge ($0.10 a held route), relay and index capacity per staked dollar, the relayer margin (10%), and the unbonding period for released pledges.

- The verifier dollar bar, replay rate and per-check fee, and whether the 10% covers infrastructure at scale.

- The replay floor: the share of the network's 10% reserved for checks assigned at random (half proposed, so 5% of each fee), whether that leaves enough for serving and key shares, and the random seed that places key-share holders.

- The challenge window (7 days proposed, which is 7 epochs now that an epoch is 24 hours) and the dispute fee.

- Decided (19 October 2026; the pilot may tune them): an epoch is 24 hours, and the onboarding values in §7 (the first three writes sponsored, about $0.02 per identity, within $50 a day; a starter stake worth $10, at most 30% of the reserve lent out, recalled after 14 idle epochs and tapered one-for-one; a $5 eligibility deposit kept as the node's call deposit; trial credits worth $0.10, five times with proof of personhood, within $20 a day). Still open: scaling the budgets to the actual launch value, and whether seeding draws at random from a waitlist when the budget is short.

- The LP fee (0.5% proposed, within 0.3–1%), the length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing, and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 47.
