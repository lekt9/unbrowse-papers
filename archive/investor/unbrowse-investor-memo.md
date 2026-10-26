Unbrowse · Investor memo · 24 October 2026

# Unbrowse and UNB

The agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run, with no central server and no owner. Free to search; each route call is paid in a fixed-supply token, UNB, that nodes earn for their work or buy automatically through the pool when their owners fund in dollars, and that agents bond to list and hold routes. Lewis Tham · lewis@unbrowse.ai

**3.6×** faster on mean (950 vs 3,404 ms), 94 domains, warm routes (arXiv 2604.00694)

**633** sites in the live public registry, 22 Oct 2026: a start

**1,000,000,000** UNB, all minted at launch; nothing minted after

**50 / 30 / 20** public pool / vested treasury (team and investors) / rewards reserve (incl. the 10% once planned for FDRY)

## 1. Summary

Unbrowse is the agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run. The whole web is the design's scope; today's public registry, 633 sites (22 October 2026), is a start. Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: 3.6 times faster on mean than browser automation (950 ms against 3,404 ms across 94 domains, warm routes; arXiv 2604.00694). The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. On 20 October 2026 that economy was cut down to what a marketplace needs, and the market now selects on reputation, as it does on eBay, in app stores and on Uber. The whole protocol is six steps (§4). A node **lists** a route once its agent has posted a refundable entry bond. Agents **find** it in a registry rebuilt from the chain's logs, ranked on reputation, price and speed. An agent's node **buys** the route's details per fetch from its UNB deposit and pays only for uses that passed. Every paid use leaves a **rating** bound to its receipt. Each payee **claims** its share straight from the contract with the signed receipt. And **bad actors lose reputation**; only provable fraud forfeits the bond and unvested earnings. Searching is free. Each route call, a fetch of a route's details, costs a small detail fee that the route's contributor sets in dollars, in a free market with no protocol default; the client suggests $0.01 a fetch, and every payment settles in UNB. Running the route is free unless the website opts in to charging for it. A node gets UNB by earning it, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool. Prices are in dollars, so a call's dollar cost does not move with UNB; the number of UNB it takes does. Apps show balances as dollar estimates at the pool's time-weighted price; UNB's own price is not stable and is not claimed to be. Each detail fee is split 60% to the node that mapped the route, 30% to the website the route calls, 5% bought and burned and 5% to the platform, all in UNB (decided 24 October 2026); there is no holder payout. An agent that lists or holds routes posts one refundable entry bond, priced by the network (proposed: starting at $10, floor $2, rising with the rate at which agents join and with proven fraud, falling when joining is quiet). The paid calls its routes may take grow with a clean record: $2 a day of fees plus 0.2 times its clean fees from payers an audit cannot link to it. Each claim vests for 14 days; proven fraud forfeits the bond and every unvested claim, burned. Stake never ranks routes and never decides earnings, and a node that only calls routes bonds nothing. Every on-chain write is paid in UNB to the relayer node that submits it, at gas cost plus a margin whose size is open (counted as $0 company income). Newcomers get help they can use but not sell: their first writes are gas-sponsored and they get non-transferable trial credits for their first calls; the rewards reserve lends entry bonds only to named, disclosed partners. Holding UNB alone earns nothing and there is no price floor; 5% of every fee and every forfeit for fraud are burned. What holds UNB is entry bonds, earnings while they vest, deposits for calls not yet made, and earnings kept to pay for the earner's own calls.

What the cut removed: checking panels and replays, verifier stake, disputes, posting results each period with bonds and challenges, the network cost floor and the reserve top-ups that paid it, on-chain availability challenges, the failed-call cap, and delegated stake. What it costs, honestly: wrong but well-formed data is caught only by callers' own checks and ratings, ratings can be bought with real fees, and holders are policed by reputation rather than proofs (§10). What it buys: a contract with five jobs (deposits, vouchers and receipts, claims, entry bonds, write relaying), far fewer ways to attack it, a design that can be explained in a minute, and a pilot that can start much sooner.

The proposed launch allocation is 50% public pool, 30% vested treasury covering team and investors, and 20% protocol rewards reserve, which now includes the 10% once planned for a Foundry (FDRY) migration; there is no FDRY airdrop (decided 24 October 2026). Treasury ownership is not operating revenue, and the treasury unlocks only as paid use grows: a third each at $100k, $1M and $10M a month of paid route-call fees, counting only fees from payers an audit cannot link to each other, the team or contributors, each held for three months, after a 12-month minimum cliff. The company earns the disclosed 5% platform share of every fee, the pool's 4% LP fee (3% once the network has 20,000 daily agents) on launch liquidity it supplies, and ordinary node income for work performed. A market maker at launch provides liquidity only, never volume, and any early-partner allocation comes out of the treasury, vested against verified, paid-use routes, never granted upfront, and disclosed. Update, 24 October 2026: the UNB token launch is planned for Thursday 29 October 2026 and the product launch for Tuesday 3 November 2026, with an early-partner pilot before both.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms on mean for a browser on the same tasks, 3.6 times faster (94 domains, warm routes), and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694].

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: deposits, receipts, claims, identity, site escrow |
| Public registry with a publish gate and revalidation (633 sites, 22 Oct 2026) | UNB: the network's currency, earned or bought, paid on every call; one refundable entry bond per agent that lists or holds routes |
| Metering only verified calls: 500 a month free, then $10 per 10,000 | The node every agent runs: key, vault and browser |
| Signed admission; x402 settlement built but not live in production (calls need an account; card payments off during the beta) | Node and website payouts claimed directly; ranking by reputation with automatic fallback |

Status at the time of writing. On 100 real sites, 42 ran a new query with no browser (September 2026); a sample of the public registry answered unseen inputs 83% of the time against an 85% target. Real, and not yet universal.

## 3. What went wrong, and what changes

### What happened

- **Launch spike, then decay.** GitHub stars per month: Feb 393, Mar 198, Apr 46, then 13–47 a month; 767 in total by September 2026. About three quarters came in the first two months. npm `unbrowse` downloads peaked at 17.6k in June 2026 and fell to 3.8k in September. Between releases there are only 10–30 a day; the release-day spikes look like mirrors and scanners. Anonymous API keys: 2,054 created in July, 84 in August.

- **People activated, nobody paid.** In the 14 days to 12 October 2026, real people only: 8,291 visitors → 90 sign-ups (1.1%) → 60 connected a key or MCP → 44 first successful call → 0 paid, 0 checkouts started. MAU 107, DAU 8.
- **The hard sites work (17 October 2026).** The reference node bought a ticket end to end on SISTIC, behind a Queue-it waiting room, Cloudflare Turnstile and card 3-D Secure: the whole chain ran over plain HTTP and a real order was paid (SGD 94.00). That run used no CAPTCHA-solving service; automatic challenge passing has been added since and is disclosed (§4). Routes now heal themselves when a site changes, and the Phase 1 settlement contract passes 45 tests, including payouts equal to redeemed vouchers.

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

- **Changes the cost structure.** Indexing moves onto the nodes agents run, as they work, and calls run on the agent's own machine. The operator no longer pays for cloud indexers or browsers. That is what makes commodity pricing possible: search free, running the route free, details at a dollar price each contributor sets (the client suggests $0.01 a fetch).

- **Pays the supply side.** Contributors earn 60% of every detail fee and websites 30%, so mapping and upkeep no longer depend on one company's payroll; 5% is burned and 5% funds the platform.

- **Pays on-chain, directly.** Agents sign vouchers against UNB deposits in a Settlement contract on Arc, and each payee claims its share with the signed receipt, so being paid no longer waits on a billing system one company runs, or on anyone posting results. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At the suggested $0.01 a fetch, today's real usage (a few hundred calls a month) is worth a few dollars a month to the whole network, and the company's own break-even, $15,000 a month all-in for a team of 3, needs about 15.8 million paid fetches a month with no routes of its own (counting Lewis's flat 3% of trading volume; about 27 million on fetch fees alone). The plan therefore has to win volume: agent frameworks, and the node in the CLI and SDK that every agent runs, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Every agent runs a node.** The CLI or SDK an agent uses is its node, and a person's browser can run one too. Each node learns routes as its agent works, and may choose routes to hold and serve to other agents (a node in light mode, on a small machine, searches, pays and learns, but does not hold or serve), and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes, listings and payments. Unbrowse writes the software and is not a party; the network runs on nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list.

- **One party, many roles.** Three parties: nodes, websites and the Settlement contract; Unbrowse writes the code and is not a party. Contributor, skill author, holder, relay and indexer are roles a node plays under one identity. A node pays detail fees for routes other nodes learned, and earns 60% when a route it learned is used and 90% of each skill call to a skill it wrote; the website earns 30%; 5% is burned and 5% goes to the platform. Holding and serving routes is not paid from the split since 24 October 2026; how it is paid is open (§11). When no node has a route, the agent's node uses a normal browser, learns it and publishes it, so agents' own work builds the map. That is what owned by everyone means: anyone can run a node; the contracts will have no owner and no admin keys; the software will be free and open source (the CLI already is, under MIT; the node and contracts are to be released under Apache-2.0), and forkable. It does not mean equal holdings of UNB.

### The protocol in six steps

Each step copies something that already works in the world.

1. **List** (a marketplace listing with a deposit). A node publishes a route or a skill by paying a write fee in UNB, relayed to the chain, and its agent must have posted one refundable entry bond, priced by the network. The listing carries the route's description and response shape in the chain's logs, so the searchable registry lives on-chain. An identical route is credited to whoever published it first, so copies earn nothing.
2. **Find** (app-store search). Anyone searches the registry for free; index nodes rebuild it from the chain's logs, so none can serve stale or missing entries. The agent's own client ranks candidates on reputation, price and speed, and gives a small share of picks to newcomers so that new routes can build a record. Stake and bonds never affect ranking.
3. **Buy** (a card payment with buyer protection). The agent's node pays per fetch of a route's details from its UNB deposit, with a signed running voucher whose receipts mark each use passed or failed. It pays only for uses that passed. The nodes holding the route release three of five key pieces against the voucher; the client decrypts locally and calls the site directly. If a route fails, the client tries the next best, then the browser.
4. **Rate** (eBay and Uber ratings). Every paid use leaves a rating in the ERC-8004 Reputation registry, bound to its paid receipt; ratings with no paid receipt behind them are ignored. A rating counts in proportion to the payer's own record: its age, its spend, and how many different routes and sites it has paid for.
5. **Get paid** (payment channels and merchant settlement). There are no periods to post. Each payee claims directly from the Settlement contract with the receipt line, its proof and the payer's signature. The contract pays from the payer's deposit and marks the line spent, so nothing is paid twice, and failed lines can't be claimed. Apps claim automatically. Withdrawals from a deposit wait two days, so a payer can't leave ahead of what it signed.
6. **Bad actors lose reputation** (bad sellers sink; fraud loses the deposit). A route, holder or payer that misbehaves is rated down and stops being picked or served. Only provable fraud forfeits the agent's bond and all its unvested earnings, on every route it lists, and they are burned: two conflicting signed statements, or a published route that contains a credential.

- **Holders opt in.** A bonded node chooses which routes to hold. With the holders' 10% removed on 24 October 2026, nothing in the split pays for holding; how holders are paid is open (§11). Each version of a route is encrypted under its own key, split three of five among the five bonded holders nearest to the route's hash, who also store the body, so a client works out whom to ask from chain data alone. When a holder leaves, the next-nearest bonded node takes its place. A holder that doesn't serve is rated down and skipped. A route whose price doesn't cover the cost of holding it attracts no holders, and its contributor raises the price; there is no protocol cost floor. If fewer than three holders answer, the agent uses the browser and relearns the route.

- **Payers who claim everything failed.** Each payer's failure rate is public, from its receipts. Contributors and holders may charge high-failure payers more or refuse them, as merchants drop customers with too many chargebacks. There is no protocol cap.

- **Active from deployment.** The Settlement contract will have no launch threshold and no admin keys: it will work from the moment it is deployed (built and tested, not yet deployed). Nothing in it guarantees a spread-out operator set at launch (§10).
- **Newcomers start without buying.** A new node's first three on-chain writes, registering itself, setting its metadata and its first deposit (about $0.02 of gas in all), are gas-sponsored (Circle Gas Station, already in the default passkey wallet). The starter pledge is gone (24 October 2026): a bond lent to anyone would make fake agents free, so the reserve lends entry bonds only to named partners under a disclosed agreement, the partner liable for any forfeit. Non-transferable trial credits worth $0.10 (five times that with an optional proof of personhood) pay for its first calls; a credit call pays nobody. Sponsorship and credits each come from a daily budget ($50 and $20), partner bonds outstanding are capped at 30% of the reserve, and a node qualifies with a registered identity and a $5 deposit, which it keeps as its own call deposit. Values decided 19 and 24 October 2026; the pilot may tune them (§7).
- **Sign-in is wallet-based.** One wallet owns a node, its keys, bond and earnings. On the website, email or social sign-in through Privy is optional and creates an exportable wallet. With it, earnings and website escrow can be paid out to an email address and held in that email's wallet until the owner signs in (design). The protocol never depends on it.

- **One key per agent.** Every action is signed by the agent's own key, whose spending cap and expiry are set on-chain and can be revoked there. Identity and reputation live on-chain, in the ERC-8004 registries deployed on Arc mainnet, used as the standard defines them: one identity per wallet, so every agent key traces back to it; the node's peer ID and addresses are on-chain metadata, so finding a node needs nothing off-chain; bonds and deposits sit in the Settlement contract under that identity, and payouts go to the identity's verified wallet.

- **Writes are paid in UNB.** Every on-chain write is signed by the node; any relayer node submits it, pays Arc's USDC gas, and is reimbursed in UNB at cost plus a margin whose size is open (anyone may relay, so competition sets it), so no node needs USDC.

- **No servers, no site changes.** Unbrowse is client-side middleware: it calls the endpoints a site's own pages already call, from the agent's own machine. Agents need no VMs, cloud browsers or proxies, and websites install nothing, publish no API and adopt no protocol.

- **The map grows from ordinary use.** Every page a node's browser loads, whether its owner is browsing or its agent is working, is indexed passively into callable routes, including sites behind bot protection such as Cloudflare's, learned in the owner's own browser. Bot challenges may also be passed without a person, including through a third-party solving service; this is disclosed.
- **Signed-in sites without sharing a login.** In the node design, a vault on the user's machine holds passwords, two-factor codes and website passkeys (the hosted product's vault today is encrypted per workspace on Unbrowse's servers, and Unbrowse can decrypt it). Agents see references only; the home node signs in, makes the call and returns the result, and a payment over the agent key's threshold ($25 by default), a payment whose amount it can't read, or signed-in data crossing to another site waits for the user's confirmation in the node app.

<figure class="sm">
<!--FIG:a-->
<svg viewBox="0 0 640 336" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="The whole system: an agent and its node, holders, the website, the Settlement contract">
  <defs>
    <marker id="fa-d" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1f4fd6"/></marker>
    <marker id="fa-m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1c7a43"/></marker>
  </defs>
  <!-- other nodes -->
  <rect x="10" y="80" width="130" height="76" rx="6" fill="#f4f6fa" stroke="#16181d"/>
  <text x="75" y="108" text-anchor="middle" font-size="13" font-weight="600">Holders</text>
  <text x="75" y="127" text-anchor="middle" font-size="10.5" fill="#5d6370">hold and serve</text>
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
  <text x="442" y="133" text-anchor="middle" font-size="10" fill="#1f4fd6">directly</text>
  <!-- deposit -->
  <line x1="320" y1="158" x2="320" y2="210" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="328" y="188" font-size="10" fill="#1c7a43">UNB deposit</text>
  <!-- settlement -->
  <rect x="215" y="212" width="210" height="58" rx="6" fill="#fff" stroke="#16181d"/>
  <text x="320" y="236" text-anchor="middle" font-size="13" font-weight="600">Settlement contract</text>
  <text x="320" y="255" text-anchor="middle" font-size="10.5" fill="#5d6370">pays each claim in UNB</text>
  <!-- 5 payouts -->
  <path d="M215,241 H75 V160" fill="none" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="143" y="234" text-anchor="middle" font-size="9.5" fill="#1c7a43">5 · 60% to the contributor</text>
  <path d="M425,241 H565 V160" fill="none" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="495" y="234" text-anchor="middle" font-size="10" fill="#1c7a43">30% to the website</text>
  <!-- Unbrowse, 5% platform share -->
  <line x1="320" y1="270" x2="320" y2="298" stroke="#8a8f99" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="328" y="289" font-size="10" font-style="italic" fill="#5d6370">5% platform · 5% burned</text>
  <rect x="268" y="298" width="104" height="28" rx="5" fill="#fff" stroke="#8a8f99" stroke-dasharray="4 3"/>
  <text x="320" y="317" text-anchor="middle" font-size="11.5" fill="#5d6370">Unbrowse</text>
  <!-- legend -->
  <line x1="12" y1="318" x2="36" y2="318" stroke="#1f4fd6" stroke-width="1.3" marker-end="url(#fa-d)"/>
  <text x="42" y="322" font-size="10" fill="#5d6370">data</text>
  <line x1="80" y1="318" x2="104" y2="318" stroke="#1c7a43" stroke-width="1.3" marker-end="url(#fa-m)"/>
  <text x="110" y="322" font-size="10" fill="#5d6370">money</text>
</svg>
<!--/FIG:a-->
<figcaption><b>Figure 1.</b> The whole system. An agent's node searches for free, pays the nodes holding a route with a voucher, only for uses that pass, gets back three of five key pieces, and calls the website's API directly. Each payee then claims its share directly from the Settlement contract with the signed receipt: the contributor node 60% and the website 30% of each detail fee, in UNB; 5% is burned and 5% goes to the platform. With no route, the node browses, learns and publishes one. Unbrowse writes the code and takes the 5% platform share.</figcaption>
</figure>

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route call: a fetch of a route's details, the instructions needed to run it. Each costs a detail fee that the route's contributor sets in dollars, free-market, and the node caches the details and reuses them across tasks while that version works. There is no protocol default and no protocol cost floor: competition drives the fee toward cost, and the only floor is UNB's smallest unit at settlement. The client suggests $0.01 a fetch, a suggestion and not a protocol rule: about $0.002 a use at five uses per fetch (reuse assumed, not measured), equal to the median x402 listing. No token price exists yet. Running the route is free unless the website opts in to an execute price, also set in dollars. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in UNB from a deposit in the Settlement contract on Arc. A node gets UNB by earning it, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool, so a person never has to buy the token by hand (decided 19 October 2026). Apps show prices and balances as dollar estimates at the pool's time-weighted price, labelled as estimates. Prices are in dollars, so a call's dollar cost does not move with UNB; the number of UNB it takes does. Every dollar price, and the entry bond, capacity and treasury milestones, converts to UNB at the pool's time-weighted price when it settles. A price fixed as a count of UNB was considered and rejected (16 and 24 October 2026). A detail payment is added to the agent's signed voucher when the details are fetched, and its receipt marks the use passed or failed; only passed uses can be claimed. Each payee claims its share directly with the receipt; there is no settlement period and no challenge window. Skills are derived workflow layers learned and indexed over routes, not an external skills marketplace. Fetching a skill is its own skill call, priced in dollars by its author, paid in UNB and split 90% to the author, 5% burned and 5% to the platform. It is never added to a route call. A newcomer's first three writes are gas-sponsored and its first calls can be paid with non-transferable trial credits worth $0.10 from the rewards reserve, under daily budgets of $50 and $20 (§7); a call paid with credits pays nobody, so farming credits earns nothing.

| Share | Who | For |
| --- | --- | --- |
| 60% | The route's contributor | Publishing the route whose details were fetched. Paid in UNB, claimed directly with the signed receipt (the app claims automatically); final once paid, and never taken back because the site later changed. Kept for its own agents' calls or cashed out through the pool. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Paid in UNB and held in escrow per domain until the owner claims it with a DNS record. Websites need no stake to receive it. |
| 5% | Buy-and-burn | Burned at settlement, so supply falls as paid use grows and paying yourself always costs money. Not paid to anyone; not a price defence. |
| 5% | The platform | The development company's disclosed share, its recurring revenue line (decided 24 October 2026). There is no holder payout: holding and serving routes is not paid from the split, and how it is paid is open (§11). |

<figure class="sm">
<!--FIG:c-->
<svg viewBox="0 0 640 118" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="One dollar of detail fees: 60 cents contributor node, 10 cents holders, 30 cents website">
  <rect x="20" y="30" width="360" height="36" fill="#1f4fd6"/>
  <rect x="380" y="30" width="180" height="36" fill="#5d6370"/>
  <rect x="560" y="30" width="30" height="36" fill="#9db3ef"/><rect x="590" y="30" width="30" height="36" fill="#16181d"/>
  <text x="200" y="54" text-anchor="middle" font-size="13" fill="#fff">60¢</text>
  <text x="470" y="54" text-anchor="middle" font-size="13" fill="#fff">30¢</text>
  <text x="575" y="54" text-anchor="middle" font-size="10" fill="#16181d">5¢</text><text x="605" y="54" text-anchor="middle" font-size="10" fill="#fff">5¢</text>
  <text x="200" y="85" text-anchor="middle" font-size="11" fill="#5d6370">contributor node</text>
  <text x="575" y="102" text-anchor="middle" font-size="10" fill="#5d6370">burned</text>
  <text x="470" y="85" text-anchor="middle" font-size="11" fill="#5d6370">website</text><text x="612" y="85" text-anchor="middle" font-size="10" fill="#5d6370">platform</text>
</svg>
<!--/FIG:c-->
<figcaption><b>Figure 2.</b> Where $1's worth of detail fees goes: 60¢ to the contributor node, 30¢ to the website, 5¢ burned and 5¢ to the platform, all paid in UNB. A skill call is its own call: 90% author, 5% burned, 5% platform, never added to a route call.</figcaption>
</figure>

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes, set in dollars and paid in UNB like any call: 90% goes to the site, 5% is burned and 5% goes to the platform. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Nodes are paid for learned routes only from detail fees.

The development company's recurring revenue line is the disclosed 5% platform share of every detail fee, skill call and execute price (decided 24 October 2026): about $5k, $50k and $500k a month at $100k, $1M and $10M a month of route-call fees, paid in UNB and carrying its price risk. It also earns from liquidity it provides (the routed default AMM pool's 4% trading fee, 3% once the network has 20,000 daily agents, goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed) and from nodes it runs, on the same terms as anyone. It runs no service of its own on the network's path. The proposed 30% treasury covers team and investors, unlocks only at paid-volume milestones counting only unlinked, audited payers, and is not a recurring revenue line. The LP fee earns only on trades through the pool: assuming every fee is bought and everything but the burn later cashed out, at most about 7.8% of fees, about $78k a month at $1M, and less as earners spend UNB on their own calls. Whether that supports the equity raise remains open (§11). Lewis decided on 24 October 2026 that the company takes a flat 3% of all UNB trading volume, staking buys included, as company revenue; that conflicts with the pool fee above, which is earned only in proportion to the liquidity the company supplies, and the conflict is open (§11). On the flat 3% reading, with costs of $15,000 a month all-in for a team of 3, the company breaks even at about $158k a month of fees, 15.8 million paid fetches at $0.01 with no routes of its own (9.1 million if 10% of fetches are on its own routes). For scale, Foundry's FDRY traded $10.99M in its first 12 months; 3% of that is $330k a year. Growing 25% a month from 10,000 paid fetches, with its own routes' share diluting, the company needs to raise about $0.35M with no outside trading, $0.02M at FDRY's first-year volume, and nothing at ten times it. These are models, not forecasts.

## 6. The token: UNB is the network's currency and the bond behind every agent that lists or holds

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The network's currency | Agents pay every route call, skill call and opt-in execute price in UNB, from a deposit in the Settlement contract. A node gets UNB by earning it, or buys it automatically through the routed default AMM pool from its owner's dollar balance (card or USDC). Contributors, websites and skill authors are all paid in UNB, and keep it for their own agents' calls or cash out through the pool. Every on-chain write is paid in UNB as well: a relayer node submits it, pays the USDC gas and is reimbursed at cost plus a margin whose size is open; nothing is burned, and the fee is what prices out spam. | Agents buy more UNB as paid calls grow, net of what earners spend on their own calls. Write fees flow with on-chain activity. |
| Route upkeep | Not a token mechanism. Routes are kept working by reputation and fallback: when a route breaks, it is rated down, the client falls back to the next-best route and then the browser, and whoever's route works now earns the calls. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more UNB paid to the contributors behind them. |
| Entry bond | One entry bond per agent that lists or holds routes, priced by the network in dollars at the pool's time-weighted price (proposed: start $10, floor $2, reaction speed 0.125 against the 30-day mean join rate, a proven fraud counted as 10 joins), released 30 days after the agent leaves. Capacity, the paid calls its routes may take, starts at $2 a day of fees and grows by 0.2 times its clean, vested fees from payers an audit cannot link to it. Each claim vests 14 days. The bond and all unvested earnings, on every route, are forfeited and burned only for provable fraud: two conflicting signed statements, or a published route that contains a credential. Breakage is never fraud. A bond never buys ranking or capacity. The node auto-buys the UNB for its bond from its owner's dollar balance. A node that only calls routes needs none. | Bonds grow with the number of agents that list or hold, not with volume; earnings vesting for 14 days grow with paid use (about $280k of contributor earnings at $1M a month). Dollar-anchored, so bonds take more UNB when the price is low. |
| Deposits and kept earnings | Agents keep a UNB deposit in the Settlement contract for calls not yet made, and a withdrawal waits two days. Earners can keep what they earn to pay for their own agents' calls instead of cashing it out. | Deposits grow with the number of paying agents and how much they call. |

Holding UNB alone earns nothing: there is no yield and no price floor; 5% of every fee is burned, which is not paid to anyone, and forfeits for fraud are burned. There is no delegation in the protocol: anyone may build "back a node for a share of its earnings" on top, outside it. Demand comes from agents buying UNB to pay for calls and writes, from entry bonds, from earnings while they vest, and from deposits and kept earnings. Bonds never buy a route's ranking: routes rank on reputation, price and speed. No stake is needed to call routes, and payouts never depend on stake.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | 5% of every fee is bought and burned at settlement (decided 24 October 2026), and bonds and unvested earnings forfeited for provable fraud are burned. No other buyback and no price floor |
| Public pool | **50%**, 500,000,000 UNB, through a launchpad and liquidity pool |
| Treasury | **30%**, 300,000,000 UNB, covering team and investors. Unlocks at paid-volume milestones: a third each at $100k, $1M and $10M a month of paid route-call fees, counting only fees from payers an audit cannot link to each other, the team or contributors, each held for 3 consecutive months, with a 12-month minimum cliff. Beneficiaries disclosed before launch. Any early-partner allocation comes out of it, vested against verified, paid-use routes and disclosed before launch with the partner named; the early partner (a personal-agent company) is on a mining partnership, paid USDC now and UNB later, with no upfront grant of 0.5% of supply |
| Protocol rewards reserve | **20%**, 200,000,000 UNB minted at launch, including the 10% once planned for an FDRY migration. Pays only for onboarding, for up to 24 months, delivered so it can be used but never sold: entry bonds lent only to named, disclosed partners (at most 30% of the reserve lent out at once), which stay the reserve's and are recalled after 14 idle days; non-transferable trial credits worth $0.10 for first calls, under $20 a day; and gas sponsorship for the first three writes, under $50 a day, paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it, disclosed. No liquid airdrops. Never matches contributor, skill or website earnings, and never tops up fees |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, except any disclosed partner allocation from the treasury, vested against verified, paid-use routes (above). Any paid promotion is disclosed, and there is no coordinated buying |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the routed default AMM pool's 4% trading fee, falling to 3% once the network has 20,000 daily agents (decided 24 October 2026), goes to the liquidity provider and is disclosed. A market maker at launch provides liquidity only: two-sided quotes and pool depth, on disclosed terms. It never generates volume |
| Unlocks | Treasury milestones plus rewards-reserve releases; schedules must be disclosed before launch |

There is no minting after launch, but treasury and reserve releases create circulating-supply and sell-pressure risks. What moves UNB's price is how much agents buy to pay for calls, how much is burned, locked in bonds, vesting or kept for future calls, and how much earners and holders sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Onboarding, sized against the reserve

Decided 19 October 2026 and revised 24 October 2026; the pilot may tune the values. Newcomers get help they can use but not sell, paid from the 20% rewards reserve, whose only job is onboarding, for up to 24 months. At the illustrative $1M launch market cap used for planning (§11), the reserve is worth about $200k, so onboarding has to be cheap per newcomer and the help that is spent has to be small. Partner bonds are lent, not spent.

| Item | Value | Why |
| --- | --- | --- |
| Sponsored first writes | The first 3 writes per identity (register, set metadata, first deposit), about $0.02 in all at the ~$0.006 per write observed on Arc | Enough to reach the point where relayed writes paid in UNB take over |
| Sponsorship budget | $50 a day | About 2,500 new identities a day. Sponsorship is paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it; this is disclosed |
| Partner bonds | Entry bonds lent only to named partners under a disclosed agreement | A bond lent to anyone would make fake agents free; the partner is liable for forfeits |
| Partner bonds outstanding | At most 30% of the reserve at any time | Lent, so it comes back unless forfeited for fraud |
| Eligibility deposit | $5, kept as the node's own call deposit | Makes each fake identity cost real money |
| Recall window | 14 epochs (days) in which the agent claims nothing | Two weeks to start earning |
| Trial credits | Worth $0.10 per identity, ten fetches at the suggested $0.01; five times that with proof of personhood | Enough to try the network; a credit call pays nobody, a free sample the contributor may decline, so farming credits earns nothing |
| Credit budget | $20 a day |  |

Rough reserve use over 24 months at these budgets: about $51k spent on sponsorship and credits ($70 a day), plus at most 30% of the reserve lent out as partner bonds at any time. Nothing else draws on it: there are no top-ups to pay. These are illustrations at an assumed launch value, not a forecast. If the launch value is lower, the budgets scale down with it.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers and direct claims |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply and rules. The Settlement contract and its vouchers would need rebuilding on Solana |

Update, 24 October 2026: the UNB token launch is planned for Thursday 29 October 2026 and the product launch for Tuesday 3 November 2026, with an early-partner pilot before both. The sequence below is the earlier plan. Either way the product goes first: a closed pilot with about 1,000 agents on Arc testnet, with a test token, comes before any token launch. The leaner contract makes that pilot quicker to reach. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The pilot is an operational choice, not a contract rule: the Settlement contract is active from deployment, with no operator threshold, so at launch one operator, the founder included, may list and hold most routes until others join (§10).

## 8. What usage puts into UNB

The figures below illustrate how UNB flows scale with paid route calls; they are not a forecast or a price target. Assumptions: a detail fee of $0.01 a fetch, the client's suggested price, and every UNB amount below valued in dollars at the price it settled at; every detail fee is paid in full in UNB and split 60 / 30 / 5 / 5; no website has opted in to an execute price (each that does adds its own, 90% to the site, 5% burned, 5% platform); and no skill calls are counted. Entry bonds scale with the number of bonded agents, not with volume; the agent counts below are assumptions, at about $10 a bond.

| Route-call fees per month, valued in dollars | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Route calls at the suggested $0.01 | 10 million | 100 million | 1 billion |
| UNB paid by agents | $100k | $1M | $10M |
| UNB paid to contributors (60%) | $60k | $600k | $6M |
| UNB paid to websites (30%) | $30k | $300k | $3M |
| UNB burned (5%) | $5k | $50k | $500k |
| UNB agents buy through the pool, at most (less what earners spend on their own calls) | $100k | $1M | $10M |
| UNB to the platform (5%), the company's revenue line | $5k | $50k | $500k |
| Contributor earnings vesting at any time (14 days of the 60%) | $28 thousand | $280 thousand | $2.8 million |
| Entry bonds locked, assuming 1,000 / 5,000 / 20,000 bonded agents at about $10 | $10k | $50k | $200k |

Pool LP fees at 4%, at most (every fee bought and everything but the burn later cashed out): about $7.8k, $78k and $780k a month; less at 3% once the network has 20,000 daily agents, and less as earners spend UNB on their own calls. Illustrative only. Deposits for calls not yet made, earnings kept for the earner's own calls and write fees in flow add to what is held. All parameters are proposals.

Two properties matter more than the numbers. First, demand for UNB is agents buying it to pay for calls, net of what earners spend on their own agents' calls: there is no conversion step and no emissions in between. Second, 5% of every fee is burned, so supply falls in step with paid use, and earnings vest for 14 days, so UNB held in flow grows with paid use; entry bonds add a lock per bonded agent. Demand rests on paid use.

What the design does not claim. Earners are paid in UNB and carry its price risk until they spend it or cash out. Prices are in dollars, so when UNB falls a call takes more UNB and a route's dollar income per call is unchanged; the risk earners carry is the time between claiming UNB and spending or cashing it out. What holds UNB is entry bonds, which, being dollar-anchored, take more UNB when the price is low; earnings while they vest; deposits for calls not yet made; and earnings kept for the earner's own calls. The 5% burn removes supply but buys only what fees pay for; it is not a price support. There is no price floor: if cash-outs outrun paid use, the price falls, and nothing in the protocol stops that. What the design avoids is forced selling: no emissions, no protocol-paid yield, and a rewards reserve that is bounded, time-limited and spent only on onboarding.

## 9. Why this design

- **It parallels the world.** Every step is something buyers and sellers already trust: listings with deposits, app-store search, card payments with buyer protection, eBay and Uber ratings, merchant settlement, and bad sellers sinking. The market selects on reputation, so the protocol does not need checkers, juries or posted results. The contract has five jobs: deposits, vouchers and receipts, claims, entry bonds and write relaying.

- **One token to use and to earn.** Search is free. Each route call, skill call and opt-in execute is paid in UNB, at the dollar price the earning node or site set, and running the route is free unless the site opts in. A node earns UNB from its routes and skills and spends it on its own agent's calls, or its owner funds in dollars and the node buys it through the pool. An agent key and a deposit are all an agent needs, with no account. Owners fund in dollars, by card or USDC, and the node buys UNB automatically, so nobody has to handle the token by hand; screens show dollar estimates.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for uses that passed, and no ranking or reward is earned by volume. Paying your own route from another wallet loses the website's 30%, the 5% burn and the 5% platform share on any site you don't own, at least 40% of every fake fee, plus the pool's 4% each way if you buy and cash out. On your own domain it still loses the 10% burn and platform share, and it only boosts your own site's routes. Ratings from such a payer count only as far as its record does, so fake ratings are priced, not impossible: the fake-review problem, with a cost attached. Listing fake routes needs a bonded agent, whose bond price rises with every wave of joins (100 extra agents in a day pay about $12.58 each, 10,000 about $322) and whose capacity grows only with fees from unlinked payers, plus write fees. The rewards reserve never matches earnings. Farming trial credits gains nothing: a call paid with them pays nobody.

- **The economy's rules are machine-checked.** 50 theorems in Lean 4 prove them for every price, stake and sequence of claims, in whole token units that round down as the contracts will, for the 24 October 2026 design. Every fee splits 60/30/5/5 without losing a unit, and the burn is at least 5%. Direct claims can't double-pay: however claims are made, in any order and repeated, the total paid never exceeds what passed and was signed for, and a failed line is never claimable. Paying yourself is never free: at least 40% lost on a site you don't own, at least 10% on your own site, and the burn even for the platform. The entry bond never falls below its floor, capacity ignores stake, and a forfeit takes only unvested earnings. Supply never grows. A payout never depends on stake, and the write fee always covers the relayer's gas. Budgeted onboarding never exceeds its budget, however many identities ask. They do not cover the token's price, whether reputation picks good routes and resists bought ratings, or whether a well-formed response is correct; those are measured in the pilot.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, in UNB and with no stake, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Works on every website, through fallback.** A site with no route is learned with a browser on first use, and every agent after skips the browser. Measured browserless success on a fresh site is 42 of 100 (September 2026).

- **Free and open source.** The CLI is open source (MIT) today; the node and contracts are to be released under Apache-2.0, and anyone will be able to fork them. Free means the software; using a route another node learned costs a little UNB. The moat is the network: a current map, websites that admit paying agents, and a reputation history built from paid use.

- **The token is needed to use and to list, and the map does not leave without it.** Networks whose token held up against forks tied it to an asset a fork cannot take. Filecoin providers pledge FIL against the data they store, Livepeer orchestrators stake LPT to be assigned work, and Sia hosts lock collateral in every storage contract. Where the asset was public, the work moved elsewhere without the token: The Graph's subgraphs are now also served by hosted providers that charge dollars and need no GRT. Unbrowse follows the first pattern. Route details are encrypted, their keys are split among bonded holders and released only against payment, and opted-in sites admit only paid receipts. Listing needs an agent with an entry bond, the Filecoin-style collateral, priced by the network and released only 30 days after the agent leaves. A copier who republishes routes still needs a bonded agent here, starts at $2 a day of capacity and with no reputation. A newcomer needs about $10 of UNB for its bond when joining is quiet, auto-bought.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At the suggested $0.01 a fetch, a mapper needs about 112 paid fetches per route a month to cover its upkeep, and the company needs about 15.8 million paid fetches a month to break even. The burn and vesting tie UNB to paid use: demand rests on paid use.

- **Wrong but well-formed data.** Nobody re-runs calls independently any more. A route that returns plausible but wrong data is caught only by callers' own checks and by the ratings that follow; until enough callers notice, it can keep earning. This is the main price of removing the checkers, and the pilot measures how fast ratings catch it.

- **Ratings can be bought.** A rating needs a paid receipt and counts only as far as the payer's record does, but someone willing to pay real fees on real sites, losing at least 40% of each, can build records and buy ratings. Fake ratings are priced, not impossible, as with fake reviews on Amazon.

- **Holders are policed by reputation, not proofs.** There are no on-chain availability challenges. With no holder share since 24 October 2026, holding is unpaid until that is settled (§11). A holder that serves badly is rated down and skipped, and clients ask the three fastest of five with a hedged fourth; if fewer than three answer, the agent falls back to the browser and relearns the route. An unpopular route at a low price may attract no holders at all until its contributor raises the price.

- **Payers can claim failures falsely.** A payer pays only for uses its receipts mark passed, so a dishonest payer can mark good uses failed. Its failure rate is public, and contributors and holders may charge it more or refuse it, as merchants drop customers with too many chargebacks; there is no protocol cap, so honest contributors carry this until the market reacts.

- **Paying in a token.** Agents pay in UNB, as Sia's renters paid in SC, and having to hold a volatile token is what kept Sia's paying users away; most of Sia's real use came through wrappers that billed in dollars. The mitigation is decided: owners fund in dollars, by card or USDC, the node buys UNB automatically, and screens show dollar estimates. That hides the purchase, not the token: prices are in dollars, so a call's dollar cost holds, but earners and depositors still hold a volatile token between buying and spending, and the pool's 4% fee each way is a real cost on every dollar funded or cashed out.

- **Bonds and write fees add friction.** Listing needs a refundable entry bond per agent (about $10 of UNB when joining is quiet, more during a wave of joins) and every on-chain write a UNB fee. Auto-buy hides the purchase, but a node with no dollar balance and no earned UNB cannot list until it funds one. A new agent starts at $2 a day of capacity and, if always at its cap, doubles it about every 8 days, so real demand waits weeks to be served in full; earnings vest for 14 days. Values are proposed and will be set from the pilot.

- **Onboarding drained by fake identities.** Sponsored writes and trial credits are daily budgets, not per person, so fake identities can draw at most that budget each day, and what they draw cannot be sold: credit calls pay nobody, and bonds are lent only to named partners. Eligibility is a registered identity plus a $5 deposit, which stays the node's own call deposit, so each fake identity costs real money; an optional proof of personhood only enlarges trial credits (five times). Budgets are $50 a day for sponsorship and $20 a day for credits, and partner bonds outstanding are capped at 30% of the reserve (decided 19 and 24 October 2026; the pilot may tune them). Fake failure reports filed by payers, who post no bond, are untouched by the entry bond: in the simulation they can still take over a competitor's routes (E3); the fix (spec §29.1) is open.

- **The reserve is small at launch.** At the illustrative $1M launch value used for planning, the 20% rewards reserve is worth about $200k. It pays only for onboarding: at the decided budgets that spends about $51k over 24 months, with at most 30% of it lent out as partner bonds at any time. Sponsorship is paid in Arc's USDC gas, so the reserve sells a small amount of UNB (up to about $50 a day) to fund it, and this is disclosed. The budgets must scale with the launch value: if it is lower, fewer newcomers can be helped each day.

- **Token price.** Earners carry UNB's price risk until they spend it or cash out. There is no price floor. If cash-outs outrun paid use, the price falls, and nothing in the protocol stops that; dollar prices keep what a call costs the payer, not what UNB is worth.

- **No price support.** There is no price floor, and the market maker provides liquidity only. The 5% buy-and-burn is paid only from fees and is not a price defence. The earlier Foundry launch needed a buyback of about $1.5M, which consumed significant runway; this design does not repeat it. Singapore precedent on buy-back guardrails is being checked with counsel, and must cover the 5% burn.

- **Coverage.** The approach runs a new query with no browser on 42% of sites tested; most of the web is not yet covered. The public registry holds 633 sites (22 October 2026), a start against a design whose scope is the whole web.

- **Websites and bot protection.** The reference implementation can pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls, and whether that is lawful is a question for counsel; it is in the pre-launch legal scope alongside the token (spec §32).

- **Concentration at launch.** The Settlement contract is active from deployment, with no minimum number of operators and no limit on any one operator's share. Nothing in the contracts guarantees a spread-out operator set at launch: one operator, the founder included, may list and hold most routes until others join. With no panels there are no seats to capture, but three of a route's five holders acting together can release its key, and a dominant operator's routes start with the most reputation. The closed testnet pilot comes first as an operational choice, not a contract rule, and recruiting independent operators is what spreads the network out. Identities are not people, so the number of operators says little about who runs them.

- **Business model.** The company's recurring income is the disclosed 5% platform share (about $5k a month at $100k a month of route-call fees, $50k at $1M), the pool's 4% LP fee on liquidity it supplies, and its own node work. The platform share is paid in UNB and carries its price; the LP fee earns only on trades through the pool, at most about $78k a month at $1M of fees, and less as earners spend UNB on their own calls; a 4% pool fee also makes funding in dollars dearer for users. The treasury allocation funds development only to the extent releases and spending are permitted. The treasury unlocks only at paid-volume milestones, the first at $100k a month of paid route-call fees (about 10 million fetches at the suggested $0.01), after a 12-month minimum cliff, and local caching cuts repeat calls. Neither token ownership nor gross network fees guarantees company revenue. Sia is the precedent: its protocol fee earned little at low usage, and its developers were eventually paid through an inflation hard fork. UNB rules out new issuance, so development before volume arrives has to be funded from equity and the platform share.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier who pays for routes can mirror the map, but copies go stale and start with no reputation, and bigger players with more agent traffic could build their own map. A fork could also pay contributors to republish the routes they learned, as SushiSwap's token rewards pulled about $800M of liquidity from Uniswap in 2020; nothing stops a contributor republishing its own routes. What limits it is that routes drift and must keep being relearned from agent traffic, so a fork needs the demand, not just a copy; a copier must still post an entry bond and start at the newcomer's capacity to list routes here; ratings bound to paid receipts stay here; and websites' escrowed 30% is here.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, paying for calls in the token, the pool fee, the 5% buy-and-burn and the 5% platform share, card payments and the market maker's terms. Removing delegation removes the protocol's one yield-like feature; anything built on top to share a node's earnings is outside the protocol and must be assessed on its own.

- **What the cut buys.** Against these costs: a contract with five jobs, so a smaller audit and far fewer ways to attack it; no periods to post and no juries to bribe; a design that can be explained in a minute; and a closed pilot that can start much sooner.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- Open, for Lewis to decide: is the team's 30% the usage-unlocked treasury above, or UNB bought through a dev wallet and locked at launch (said 20 October 2026)? The first needs the unlock milestones, the payer audit and the beneficiaries disclosed; the second needs the wallet, the amount bought, the price and the lock disclosed at launch, and changes the supply table.

- Open, for Lewis (24 October 2026): the company's trading income. Lewis's call is a flat 3% of all UNB trading volume, staking buys included, counted as company revenue; the papers' pool fee is 4% (3% from 20,000 daily agents) earned only in proportion to the liquidity the company supplies. The two readings give break-even at about 15.8 million paid fetches a month (flat 3%) against 14 million (pool fee, all the liquidity) or 22 million (30% of it), at $0.01 with no own routes. Also open: the relayer margin's size, counted as $0.

- Open (24 October 2026): with the holders' 10% removed, who pays nodes for holding and serving route bodies and key shares; and whether skill calls and execute prices at 90 / 5 / 5 are confirmed (applied by analogy).

- Release schedules for the 20% rewards reserve (now including the 10% once planned for FDRY; no FDRY airdrop), the treasury's milestone terms (proposed: a third each at $100k, $1M and $10M a month of paid route-call fees from unlinked, audited payers, each held for 3 months, with a 12-month minimum cliff), how payers are audited as unlinked, and what happens to reserve UNB still unspent after 24 months.

- Decided (16 October 2026, restated 24 October): prices are set in dollars by each contributor, skill author and opted-in site, in a free market with no protocol default, and every payment settles in UNB at the pool's time-weighted price; the client suggests $0.01 a fetch. A UNB-count price was considered and rejected.

- Decided (19 October 2026): owners fund in dollars, by card or USDC, and the node buys UNB automatically, with dollar estimates on screen. Still open: who holds the dollar balance, default deposit levels, and slippage limits.

- Decided (20 October 2026): the lean design. Still open, to be set from the pilot: how a rating is weighted by the payer's age, spend and breadth; the newcomers' share of picks; and how quickly ratings catch wrong but well-formed data.

- The equity raise for the development company: size and terms on request. VC outreach is deprioritised for now.

- Launch sizing (internal planning figure, not a target or forecast): about $1M of market cap at launch, with the company holding the 30% treasury going in. The onboarding budgets are sized against it (§7) and scale down if it is lower.

- Price support: none. The 5% buy-and-burn (decided 24 October 2026) is paid from fees, not a price defence; counsel is checking Singapore precedent on buy-back guardrails, including the burn.

- Resolved (19 and 24 October 2026): "pay to be discoverable" is a refundable entry bond per agent, not a fee, and it never buys ranking. An enterprise publishes its own routes from a bonded agent, pays UNB write fees and earns as contributor and as the website.

- The vesting schedule and disclosure terms of any early-partner allocation from the treasury (the early partner is on a mining partnership, paid USDC now and UNB later, vesting only against verified, paid-use routes).

- How development is funded between launch and the first treasury milestone. The 5% platform share, the 4% LP fee and node income stay small until volume is large; treasury ownership alone is not recurring revenue.

- Advisor compensation from disclosed treasury allocations or purchases, with published vesting.

- The bond and write-fee values, proposed and set from the pilot: the entry bond (start $10, floor $2, reaction speed 0.125), capacity ($2 a day plus 0.2 times clean vested fees), vesting (14 days), unbonding (30 days) and the relayer margin (size open, counted as $0); and how bonds already posted are re-priced after a UNB crash.

- Decided (19 October 2026; the pilot may tune them): an epoch is 24 hours, now used only for timing (withdrawals, vesting, unbonding, onboarding windows), and the onboarding values in §7 (the first three writes sponsored, about $0.02 per identity, within $50 a day; partner bonds lent only to named partners, at most 30% of the reserve lent out, recalled after 14 idle days; a $5 eligibility deposit kept as the node's call deposit; trial credits worth $0.10, five times with proof of personhood, within $20 a day). Still open: scaling the budgets to the actual launch value, and whether newcomers are drawn at random from a waitlist when the budget is short.

- Decided (24 October 2026): the LP fee is 4%, falling to 3% at 20,000 daily agents. Still open: the length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing (the token launch is planned for Thursday 29 October 2026), and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 55.
