Unbrowse · Investor memo · 20 October 2026

# Unbrowse and UNB

The agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run, with no central server and no owner. Free to search; each route call is paid in a fixed-supply token, UNB, that nodes earn for their work or buy automatically through the pool when their owners fund in dollars, and that nodes pledge to list and hold routes. Lewis Tham · lewis@unbrowse.ai

**3.6×** faster on mean (950 vs 3,404 ms), 94 domains, warm routes (arXiv 2604.00694)

**633** sites in the live public registry, 22 Oct 2026: a start

**1,000,000,000** UNB, all minted at launch; nothing minted after

**50 / 30 / 10 / 10** public pool / vested treasury (team and investors) / vested FDRY migration / rewards reserve

## 1. Summary

Unbrowse is the agentic internet, owned by everyone: every website's internal APIs, machine-callable by any agent in one request, mapped and served by the nodes agents run. The whole web is the design's scope; today's public registry, 633 sites (22 October 2026), is a start. Every AI agent that uses a website opens a browser, renders the page and reads it with a model, and then the next agent does it all again. But every modern site already has an API: the one its own front end calls. Unbrowse learns that route once and lets any agent call it directly: 3.6 times faster on mean than browser automation (950 ms against 3,404 ms across 94 domains, warm routes; arXiv 2604.00694). The hosted product is live.

Finding routes is the easy part. Keeping thousands of them working, and paying the people who do, is the hard part, and it needs an economy. On 20 October 2026 that economy was cut down to what a marketplace needs, and the market now selects on reputation, as it does on eBay, in app stores and on Uber. The whole protocol is six steps (§4). A node **lists** a route with a refundable pledge. Agents **find** it in a registry rebuilt from the chain's logs, ranked on reputation, price and speed. An agent's node **buys** the route's details per fetch from its UNB deposit and pays only for uses that passed. Every paid use leaves a **rating** bound to its receipt. Each payee **claims** its share straight from the contract with the signed receipt. And **bad actors lose reputation**; only provable fraud forfeits a pledge. Searching is free. Each route call, a fetch of a route's details, costs a small detail fee that the route's contributor sets in UNB (illustrated here as UNB worth about $0.0001, at an assumed price). Running the route is free unless the website opts in to charging for it. A node gets UNB by earning it, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool. Apps show prices and balances as dollar estimates, but prices stay set in UNB, so a call's dollar cost moves with UNB until contributors reprice; stable dollar prices are not claimed. Each detail fee is split 60% to the node that mapped the route, 30% to the website the route calls and 10% to the nodes that held and served it, all in UNB. Stake gates capacity, never earnings: listing a route locks a refundable pledge (proposed: the larger of $1 and one month of what the entry earned its contributor over the last 30 epochs), holding a route for others locks one per route held (the larger of $0.10 and one month of the holder's earnings from it), a pledge is a pass/fail bar, never a ranking weight, and a node that only calls routes needs none. A node is paid everything it earns, whatever its stake. Every on-chain write is paid in UNB to the relayer node that submits it, at gas cost plus a proposed 10% margin. Newcomers get help they can use but not sell: their first writes are gas-sponsored, the rewards reserve lends them a starter pledge, and they get non-transferable trial credits for their first calls. Holding UNB alone earns nothing, there are no buybacks and no price floor, and forfeited pledges are burned. What holds UNB is the listing and holding pledges, which grow with paid use, deposits for calls not yet made, and earnings kept to pay for the earner's own calls.

What the cut removed: checking panels and replays, verifier stake, disputes, posting results each period with bonds and challenges, the network cost floor and the reserve top-ups that paid it, on-chain availability challenges, the failed-call cap, and delegated stake. What it costs, honestly: wrong but well-formed data is caught only by callers' own checks and ratings, ratings can be bought with real fees, and holders are policed by reputation rather than proofs (§10). What it buys: a contract with five jobs (deposits, vouchers and receipts, claims, pledges, write relaying), far fewer ways to attack it, a design that can be explained in a minute, and a pilot that can start much sooner.

The proposed launch allocation is 50% public pool, 30% vested treasury covering team and investors, 10% vested migration to Foundry (FDRY) holders and 10% protocol rewards reserve. Treasury ownership is not operating revenue, and the treasury unlocks only as paid use grows: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for three months, after a 12-month minimum cliff. The company proposes to earn the 0.5% LP fee on launch liquidity it supplies to the routed default AMM pool, plus ordinary node income for work performed. A market maker at launch provides liquidity only, never volume, and any early-partner allocation comes out of the treasury, vested against verified, paid-use routes, never granted upfront, and disclosed. Update, 22 October 2026: the UNB token launch is planned for Friday 23 October 2026 and the product launch for Monday 26 October 2026, with an early-partner pilot before both; hold or go on the token is decided on the 22 October call.

## 2. Problem and product

- **The web was built for people.** In a survey of 425 sites agents use, no official API covered the agent's task on 85% of them. On 1 October 2026, 37 of the 726 reachable sites in the Tranco top 1,000 ran their own MCP server. The long tail will not be covered by official integrations.

- **The interfaces already exist.** A page's own requests to its backend are an API. Learning one is expensive; calling it again is cheap: 950 ms against 3,404 ms on mean for a browser on the same tasks, 3.6 times faster (94 domains, warm routes), and under 100 ms for well-cached routes [Tham, Garcia, Hahn, arXiv:2604.00694].

- **Routes decay.** A route breaks whenever its site changes, and a shared map is only worth what its maintenance is worth.

| Shipped today | Proposed |
| --- | --- |
| Request → route → call; learning routes by browser capture; route caching | Everything on-chain: deposits, receipts, claims, identity, site escrow |
| Public registry with a publish gate and revalidation (633 sites, 22 Oct 2026) | UNB: the network's currency, earned or bought, paid on every call; refundable pledges for the routes a node lists and holds |
| Metering only verified calls: 500 a month free, then $10 per 10,000 | The node every agent runs: key, vault and browser |
| Signed admission; x402 settlement built but not live in production (calls need an account; card payments off during the beta) | Node and website payouts claimed directly; ranking by reputation with automatic fallback |

Status at the time of writing. On 100 real sites, 42 ran a new query with no browser (September 2026); a sample of the public registry answered unseen inputs 83% of the time against an 85% target. Real, and not yet universal.

## 3. What went wrong, and what changes

### What happened

- **Launch spike, then decay.** GitHub stars per month: Feb 393, Mar 198, Apr 46, then 13–47 a month; 767 in total by September 2026. About three quarters came in the first two months. npm `unbrowse` downloads peaked at 17.6k in June 2026 and fell to 3.8k in September. Between releases there are only 10–30 a day; the release-day spikes look like mirrors and scanners. Anonymous API keys: 2,054 created in July, 84 in August.

- **People activated, nobody paid.** In the 14 days to 12 October 2026, real people only: 8,291 visitors → 90 sign-ups (1.1%) → 60 connected a key or MCP → 44 first successful call → 0 paid, 0 checkouts started. MAU 107, DAU 8.
- **The hard sites work (17 October 2026).** The reference node bought a ticket end to end on SISTIC, behind a Queue-it waiting room, Cloudflare Turnstile and card 3-D Secure: the whole chain ran over plain HTTP and a real order was paid (SGD 94.00). No CAPTCHA-solving service was used. Routes now heal themselves when a site changes, and the Phase 1 settlement contract passes 45 tests, including payouts equal to redeemed vouchers.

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

- **Pays on-chain, directly.** Agents sign vouchers against UNB deposits in a Settlement contract on Arc, and each payee claims its share with the signed receipt, so being paid no longer waits on a billing system one company runs, or on anyone posting results. The contract still has to be shipped, audited and tested end to end.

- **Does not create demand.** At an illustrative $0.0001, today's real usage (a few hundred calls a month) is worth about $0.03 a month to the whole network, and $1,000 a month of network revenue needs about 10 million detail fetches a month. The plan therefore has to win volume: agent frameworks, and the node in the CLI and SDK that every agent runs, where agents already look for tools. A launch does not do that by itself.

- **Does not fix reliability on walled sites**, which remains the product's weakest point.

## 4. How the network works

- **Every agent runs a node.** The CLI or SDK an agent uses is its node, and a person's browser can run one too. Each node learns routes as its agent works, and may choose routes to hold and serve to other agents (a node in light mode, on a small machine, searches, pays and learns, but does not hold or serve), and nodes relay for one another so that those behind home routers stay reachable. There is no central server: the protocol relies only on nodes and the Arc chain, and the chain holds only hashes, listings and payments. Unbrowse writes the software and is not a party; the network runs on nodes. Unbrowse runs no service on the network's path and has no privileged role. Peers are found through the on-chain registry and the libp2p DHT, with no Unbrowse bootstrap list.

- **One party, many roles.** Three parties: nodes, websites and the Settlement contract; Unbrowse writes the code and is not a party. Contributor, skill author, holder, relay and indexer are roles a node plays under one identity. A node pays detail fees for routes other nodes learned, and earns 60% when a route it learned is used, 90% of each skill call to a skill it wrote, and a share of 10% for holding and serving routes; the website earns 30%. When no node has a route, the agent's node uses a normal browser, learns it and publishes it, so agents' own work builds the map. That is what owned by everyone means: anyone can run a node; the contracts will have no owner and no admin keys; the software will be free and open source (the CLI already is, under MIT; the node and contracts are to be released under Apache-2.0), and forkable. It does not mean equal holdings of UNB.

### The protocol in six steps

Each step copies something that already works in the world.

1. **List** (a marketplace listing with a deposit). A node publishes a route or a skill by paying a write fee in UNB, relayed to the chain, and locking a refundable listing pledge (proposed: the larger of $1 and one month of what the entry earns). The listing carries the route's description and response shape in the chain's logs, so the searchable registry lives on-chain. An identical route is credited to whoever published it first, so copies earn nothing.
2. **Find** (app-store search). Anyone searches the registry for free; index nodes rebuild it from the chain's logs, so none can serve stale or missing entries. The agent's own client ranks candidates on reputation, price and speed, and gives a small share of picks to newcomers so that new routes can build a record. Stake and pledges never affect ranking.
3. **Buy** (a card payment with buyer protection). The agent's node pays per fetch of a route's details from its UNB deposit, with a signed running voucher whose receipts mark each use passed or failed. It pays only for uses that passed. The nodes holding the route release three of five key pieces against the voucher; the client decrypts locally and calls the site directly. If a route fails, the client tries the next best, then the browser.
4. **Rate** (eBay and Uber ratings). Every paid use leaves a rating in the ERC-8004 Reputation registry, bound to its paid receipt; ratings with no paid receipt behind them are ignored. A rating counts in proportion to the payer's own record: its age, its spend, and how many different routes and sites it has paid for.
5. **Get paid** (payment channels and merchant settlement). There are no periods to post. Each payee claims directly from the Settlement contract with the receipt line, its proof and the payer's signature. The contract pays from the payer's deposit and marks the line spent, so nothing is paid twice, and failed lines can't be claimed. Apps claim automatically. Withdrawals from a deposit wait two days, so a payer can't leave ahead of what it signed.
6. **Bad actors lose reputation** (bad sellers sink; fraud loses the deposit). A route, holder or payer that misbehaves is rated down and stops being picked or served. Only provable fraud forfeits a pledge, and the pledge is burned: two conflicting signed statements, or a published route that contains a credential.

- **Holders opt in.** A node chooses which routes to hold, locks a holding pledge per route (proposed: the larger of $0.10 and one month of its earnings from the route), and is paid the 10% on the fetches it serves. Each version of a route is encrypted under its own key, split three of five among the five pledged holders nearest to the route's hash, who also store the body, so a client works out whom to ask from chain data alone. When a holder leaves, the next-nearest pledged node takes its place. A holder that doesn't serve is rated down and skipped. A route whose price doesn't cover the cost of holding it attracts no holders, and its contributor raises the price; there is no protocol cost floor. If fewer than three holders answer, the agent uses the browser and relearns the route.

- **Payers who claim everything failed.** Each payer's failure rate is public, from its receipts. Contributors and holders may charge high-failure payers more or refuse them, as merchants drop customers with too many chargebacks. There is no protocol cap.

- **Active from deployment.** The Settlement contract will have no launch threshold and no admin keys: it will work from the moment it is deployed (built and tested, not yet deployed). Nothing in it guarantees a spread-out operator set at launch (§10).
- **Newcomers start without buying.** A new node's first three on-chain writes, registering itself, setting its metadata and its first deposit (about $0.02 of gas in all), are gas-sponsored (Circle Gas Station, already in the default passkey wallet). The rewards reserve lends it a starter pledge worth $10, enough for its first ten listings at the $1 floor: the node cannot sell or withdraw it, it is recalled if the node has no paid, live routes for 14 days, and it is forfeited with the node's own pledge for provable fraud. Non-transferable trial credits worth $0.10 (five times that with an optional proof of personhood) pay for its first calls. Sponsorship and credits each come from a daily budget ($50 and $20), starter pledges outstanding are capped at 30% of the reserve, and a node qualifies with a registered identity and a $5 deposit, which it keeps as its own call deposit. Values decided 19 October 2026; the pilot may tune them (§7).
- **Sign-in is wallet-based.** One wallet owns a node, its keys, pledges and earnings. On the website, email or social sign-in through Privy is optional and creates an exportable wallet. With it, earnings and website escrow can be paid out to an email address and held in that email's wallet until the owner signs in (design). The protocol never depends on it.

- **One key per agent.** Every action is signed by the agent's own key, whose spending cap and expiry are set on-chain and can be revoked there. Identity and reputation live on-chain, in the ERC-8004 registries deployed on Arc mainnet, used as the standard defines them: one identity per wallet, so every agent key traces back to it; the node's peer ID and addresses are on-chain metadata, so finding a node needs nothing off-chain; pledges and deposits sit in the Settlement contract under that identity, and payouts go to the identity's verified wallet.

- **Writes are paid in UNB.** Every on-chain write is signed by the node; any relayer node submits it, pays Arc's USDC gas, and is reimbursed in UNB at cost plus a margin (proposed 10%), so no node needs USDC.

- **No servers, no site changes.** Unbrowse is client-side middleware: it calls the endpoints a site's own pages already call, from the agent's own machine. Agents need no VMs, cloud browsers or proxies, and websites install nothing, publish no API and adopt no protocol.

- **The map grows from ordinary use.** Every page a node's browser loads, whether its owner is browsing or its agent is working, is indexed passively into callable routes, including sites behind bot protection such as Cloudflare's, learned in the owner's own browser. The node never solves CAPTCHAs.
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
  <text x="143" y="234" text-anchor="middle" font-size="9.5" fill="#1c7a43">5 · 60% route + 10% holders</text>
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
<figcaption><b>Figure 1.</b> The whole system. An agent's node searches for free, pays the nodes holding a route with a voucher, only for uses that pass, gets back three of five key pieces, and calls the website's API directly. Each payee then claims its share directly from the Settlement contract with the signed receipt: the contributor node 60%, the holders 10% and the website 30% of each detail fee, in UNB. With no route, the node browses, learns and publishes one. Unbrowse writes the code and plays no role.</figcaption>
</figure>

## 5. Where the money goes

Searching for routes is free. What agents pay for is a route call: a fetch of a route's details, the instructions needed to run it. Each costs a detail fee that the route's contributor sets in UNB, free-market, and the node caches the details and reuses them across tasks while that version works. There is no protocol default and no protocol cost floor: competition drives the fee toward cost, and the only floor is UNB's smallest unit. The illustration used here is UNB worth about $0.0001 a call at an assumed price ($0.10 per 1,000); no token price exists yet. Running the route is free unless the website opts in to an execute price, also set in UNB. The strategy, which is not stated in any public document: make agents' access to websites so cheap that API scraping, website-API wrappers and RPA stop being viable businesses, while Unbrowse owns the distribution (the open-source client and the agent integrations) and the network effects (the shared map, its contributors and its reputation data). Contributors and sites are paid on volume. Agents pay in UNB from a deposit in the Settlement contract on Arc. A node gets UNB by earning it, or its owner funds in dollars, by card or USDC, and the node buys the UNB it needs automatically through the pool, so a person never has to buy the token by hand (decided 19 October 2026). Apps show prices and balances as dollar estimates at the pool's time-weighted price, labelled as estimates. With prices set in UNB, a call's dollar cost moves with UNB until contributors reprice, so stable dollar prices are not claimed. Dollars remain only as anchors for the pledges and the treasury milestones, converted to UNB at the pool's time-weighted price. A detail payment is added to the agent's signed voucher when the details are fetched, and its receipt marks the use passed or failed; only passed uses can be claimed. Each payee claims its share directly with the receipt; there is no settlement period and no challenge window. Skills are derived workflow layers learned and indexed over routes, not an external skills marketplace. Fetching a skill is its own skill call, priced in UNB by its author and split 90% to the author and 10% to holders. It is never added to a route call. A newcomer's first three writes are gas-sponsored and its first calls can be paid with non-transferable trial credits worth $0.10 from the rewards reserve, under daily budgets of $50 and $20 (§7); a call paid with credits pays only the holders, never the contributor or the website; a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget.

| Share | Who | For |
| --- | --- | --- |
| 60% | The route's contributor | Publishing the route whose details were fetched. Paid in UNB, claimed directly with the signed receipt (the app claims automatically); final once paid, and never taken back because the site later changed. Kept for its own agents' calls or cashed out through the pool. |
| 30% | The website | The data and the load: 30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse. Paid in UNB and held in escrow per domain until the owner claims it with a DNS record. Websites need no stake to receive it. |
| 10% | The holders | The nodes that held the route's key pieces and body and served this fetch, each with a holding pledge. Paid in UNB, claimed directly like the contributor's share. Never paid to token holders. No fee buybacks. |

<figure class="sm">
<!--FIG:c-->
<svg viewBox="0 0 640 118" xmlns="http://www.w3.org/2000/svg" font-family="Inter, sans-serif" role="img" aria-label="One dollar of detail fees: 60 cents contributor node, 10 cents holders, 30 cents website">
  <rect x="20" y="30" width="360" height="36" fill="#1f4fd6"/>
  <rect x="380" y="30" width="60" height="36" fill="#9db3ef"/>
  <rect x="440" y="30" width="180" height="36" fill="#5d6370"/>
  <text x="200" y="54" text-anchor="middle" font-size="13" fill="#fff">60¢</text>
  <text x="410" y="54" text-anchor="middle" font-size="13" fill="#16181d">10¢</text>
  <text x="530" y="54" text-anchor="middle" font-size="13" fill="#fff">30¢</text>
  <text x="200" y="85" text-anchor="middle" font-size="11" fill="#5d6370">contributor node</text>
  <text x="410" y="102" text-anchor="middle" font-size="10" fill="#5d6370">holders</text>
  <text x="530" y="85" text-anchor="middle" font-size="11" fill="#5d6370">website</text>
</svg>
<!--/FIG:c-->
<figcaption><b>Figure 2.</b> Where $1's worth of detail fees goes: 60¢ to the contributor node, 10¢ to the holders, 30¢ to the website, all paid in UNB. A skill call is its own call: 90% author, 10% holders, never added to a route call.</figcaption>
</figure>

A website that proves its domain can also opt in to its own execute price, charged on each run of its routes, set in UNB and paid in UNB like any call: 90% goes to the site and 10% to the holders. Opted-in sites admit agent traffic only with a signed receipt naming a paid execute. Nodes are paid for learned routes only from detail fees.

The development company earns only as a participant, on the same terms as anyone: from the UNB it holds, from nodes it runs (paid from the holders' 10% for routes they hold and serve), and from liquidity it provides (the routed default AMM pool's 0.5% trading fee goes to liquidity providers; the founder provides the launch liquidity, and that is disclosed). It has no protocol share, no special fee and no service of its own on the network's path. The proposed 30% treasury covers team and investors, unlocks only at paid-volume milestones, and is not a recurring revenue line. Operating income is the 0.5% LP fee on pool trades, plus the nodes it runs, plus the milestone treasury. The LP fee earns only on trades through the pool: at $1M a month of route-call fees, at most about $10k a month if every fee is bought and later cashed out, and less as earners spend UNB on their own calls. Whether that supports the equity raise remains open (§11).

## 6. The token: UNB is the network's currency and the pledge behind what it lists and holds

| Use | What it does | Why it grows with usage |
| --- | --- | --- |
| The network's currency | Agents pay every route call, skill call and opt-in execute price in UNB, from a deposit in the Settlement contract. A node gets UNB by earning it, or buys it automatically through the routed default AMM pool from its owner's dollar balance (card or USDC). Contributors, websites, skill authors and holders are all paid in UNB, and keep it for their own agents' calls or cash out through the pool. Every on-chain write is paid in UNB as well: a relayer node submits it, pays the USDC gas and is reimbursed at cost plus a proposed 10% margin; nothing is burned, and the fee is what prices out spam. | Agents buy more UNB as paid calls grow, net of what earners spend on their own calls. Write fees flow with on-chain activity. |
| Route upkeep | Not a token mechanism. Routes are kept working by reputation and fallback: when a route breaks, it is rated down, the client falls back to the next-best route and then the browser, and whoever's route works now earns the calls. A route that worked and later breaks keeps what it earned. | More detail fetches for working routes mean more UNB paid to the contributors behind them. |
| Pledges | Stake gates capacity, never earnings. Every route or skill a node makes discoverable locks a listing pledge (proposed: the larger of $1 and one month of what the entry earned its contributor over the last 30 epochs, dollar-anchored at the pool's time-weighted price), released after unbonding when the entry leaves the live set. Every route a node chooses to hold locks a holding pledge (proposed: the larger of $0.10 and one month of the holder's earnings from it). A pledge is forfeited, and burned, only for provable fraud: two conflicting signed statements, or a published route that contains a credential. Breakage is never fraud. A pledge never buys ranking and is a pass/fail bar; payouts never depend on it: a node short of UNB can't list or hold more, and an under-staked entry keeps earning, with half of each claim held in its own pledge until covered. The node auto-buys the UNB for pledges from its owner's dollar balance. A node that only calls routes needs none. | Pledges grow with paid use, not with the entry count: one month of what each entry earns, above a $1 and $0.10 floor. In the economy paper's worked example, 10,000 live routes and $1M a month of route calls lock about $700k to $715k. Dollar-anchored, so they take more UNB when the price is low. |
| Deposits and kept earnings | Agents keep a UNB deposit in the Settlement contract for calls not yet made, and a withdrawal waits two days. Earners can keep what they earn to pay for their own agents' calls instead of cashing it out. | Deposits grow with the number of paying agents and how much they call. |

Holding UNB alone earns nothing: there is no yield, no buyback and no price floor, and forfeited pledges are burned. There is no delegation in the protocol: anyone may build "back a node for a share of its earnings" on top, outside it. Demand comes from agents buying UNB to pay for calls and writes, from pledges for the routes nodes list and hold, and from deposits and kept earnings. Earners are never forced to lock what they earn; the structural demand is tied to the asset, as Filecoin's pledge is tied to the sectors it stores. Pledges never buy a route's ranking: routes rank on reputation, price and speed. No stake is needed to call routes, and payouts never depend on stake.

## 7. Supply and distribution

| Item | Terms |
| --- | --- |
| Total supply | **1,000,000,000 UNB**, minted once at launch |
| Minting after launch | None, ever. No emissions, no inflation rewards |
| Burns and buybacks | Pledges forfeited for provable fraud are burned. No buybacks of any kind and no price floor (decided 19 October 2026) |
| Public pool | **50%**, 500,000,000 UNB, through a launchpad and liquidity pool |
| Treasury | **30%**, 300,000,000 UNB, covering team and investors. Unlocks at paid-volume milestones: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for 3 consecutive months, with a 12-month minimum cliff. Beneficiaries disclosed before launch. Any early-partner allocation comes out of it, vested against verified, paid-use routes and disclosed before launch with the partner named; the early partner (a personal-agent company) is on a mining partnership, paid USDC now and UNB later, with no upfront grant of 0.5% of supply |
| Migration airdrop | **10%**, 100,000,000 UNB to existing FDRY holders, vested over a proposed 6–12 months |
| Protocol rewards reserve | **10%**, 100,000,000 UNB minted at launch. Pays only for onboarding, for up to 24 months, delivered so it can be used but never sold: a starter pledge worth $10 lent to new nodes (at most 30% of the reserve lent out at once), which stays the reserve's and is recalled after 14 idle days; non-transferable trial credits worth $0.10 for first calls, under $20 a day; and gas sponsorship for the first three writes, under $50 a day, paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it, disclosed. No liquid airdrops. Never matches contributor, skill or website earnings, and never tops up fees |
| Promotion | No token allocations to promoters or KOLs. Ecosystem partners are paid in cash, except any disclosed partner allocation from the treasury, vested against verified, paid-use routes (above). Any paid promotion is disclosed, and there is no coordinated buying |
| Founder purchases | Any purchase at launch is disclosed with its wallet and lock-up |
| Liquidity | Provided by the founder and locked for a published period; the routed default AMM pool's 0.5% trading fee (proposed, within 0.3–1%) goes to the liquidity provider and is disclosed. A market maker at launch provides liquidity only: two-sided quotes and pool depth, on disclosed terms. It never generates volume |
| Unlocks | Treasury milestones and FDRY vesting, plus rewards-reserve releases; schedules must be disclosed before launch |

There is no minting after launch, but treasury, FDRY and reserve releases create circulating-supply and sell-pressure risks. What moves UNB's price is how much agents buy to pay for calls, how much is locked in pledges or kept for future calls, and how much earners and holders sell. The launch gives the token a price from the first day; it does not create the value behind it. That value is paid use.

### Onboarding, sized against the reserve

Decided 19 October 2026; the pilot may tune the values. Newcomers get help they can use but not sell, paid from the 10% rewards reserve, whose only job is onboarding, for up to 24 months. At the illustrative $1M launch market cap used for planning (§11), the reserve is worth about $100k, so onboarding has to be cheap per newcomer and the help that is spent has to be small. The starter pledge is lent, not spent.

| Item | Value | Why |
| --- | --- | --- |
| Sponsored first writes | The first 3 writes per identity (register, set metadata, first deposit), about $0.02 in all at the ~$0.006 per write observed on Arc | Enough to reach the point where relayed writes paid in UNB take over |
| Sponsorship budget | $50 a day | About 2,500 new identities a day. Sponsorship is paid in Arc's USDC gas, so the reserve converts a small amount of UNB to fund it; this is disclosed |
| Starter pledge per node | Worth $10 | Ten listing pledges at the $1 floor |
| Starter pledges outstanding | At most 30% of the reserve at any time | It is lent, so it comes back unless forfeited for fraud |
| Eligibility deposit | $5, kept as the node's own call deposit | Makes each fake identity cost real money |
| Recall window | 14 epochs (days) with no paid, live route | Two weeks to start contributing |
| Trial credits | Worth $0.10 per identity, about 1,000 calls at the illustrative price; five times that with proof of personhood | Enough to try the network; credit calls pay only the holders, never the contributor or the website, so farming them on your own routes and site earns nothing. Limit: a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget |
| Credit budget | $20 a day |  |

Rough reserve use over 24 months at these budgets: about $51k spent on sponsorship and credits ($70 a day), plus up to $30k lent out as starter pledges at any time. Nothing else draws on it: there are no top-ups to pay. These are illustrations at an assumed launch value, not a forecast. If the launch value is lower, the budgets scale down with it.

### Launch path

| Path | When | What |
| --- | --- | --- |
| A. Arc, through Argus | If Argus commits equity, of any size | A new token launched on Argus on Arc: gas in USDC, finality on commit in about half a second, ERC-8004 registries on mainnet, and a Settlement contract on Arc for on-chain vouchers and direct claims |
| B. Solana relaunch | If Argus does not commit | Foundry relaunched on Solana under a new ticker and contract address, with the same supply, rules and migration airdrop. The Settlement contract and its vouchers would need rebuilding on Solana |

Update, 22 October 2026: the UNB token launch is planned for Friday 23 October 2026 and the product launch for Monday 26 October 2026, with an early-partner pilot before both; hold or go on the token is decided on the 22 October call. The sequence below is the earlier plan. Either way the product goes first: a closed pilot with about 1,000 agents on Arc testnet, with a test token, comes before any token launch. The leaner contract makes that pilot quicker to reach. The coin launches once paid calls run end to end on test infrastructure and the contracts have been audited, so its chart follows the product rather than replacing it. The pilot is an operational choice, not a contract rule: the Settlement contract is active from deployment, with no operator threshold, so at launch one operator, the founder included, may list and hold most routes until others join (§10).

## 8. What usage puts into UNB

The figures below illustrate how UNB flows scale with paid route calls; they are not a forecast or a price target. Assumptions: a detail fee of UNB worth an illustrative $0.0001 a call, at an assumed price, and every UNB amount below valued at that same assumed price; every detail fee is paid in full in UNB and split 60 / 30 / 10; no website has opted in to an execute price (each that does adds its own, 90% to the site and 10% to the holders); and no skill calls are counted. Pledges scale with paid use: one month of what entries earn, above a floor of $1 per listed entry and $0.10 per held route.

| Route-call fees per month, valued in dollars | $100k | $1M | $10M |
| --- | --- | --- | --- |
| Route calls at an illustrative $0.0001 | 1 billion | 10 billion | 100 billion |
| UNB paid by agents | $100k | $1M | $10M |
| UNB paid to contributors (60%) | $60k | $600k | $6M |
| UNB paid to websites (30%) | $30k | $300k | $3M |
| UNB paid to holders (10%) | $10k | $100k | $1M |
| UNB agents buy through the pool, at most (less what earners spend on their own calls) | $100k | $1M | $10M |
| Listing pledges locked, at one month of contributors' earnings (above the $1 floor per entry) | $60k | $600k | $6M |
| Holding pledges locked, at one month of holders' earnings (above the $0.10 floor per held route) | $10k | $100k | $1M |
| Pool LP fees at 0.5%, at most (every fee bought and later cashed out) | $1k | $10k | $100k |

Illustrative only. The pledge rows assume every entry's pledge sits at one month of its earnings, above the floors, which add to them for idle entries. Deposits for calls not yet made, earnings kept for the earner's own calls and write fees in flow add to what is held. No row shows earnings locked: payouts never depend on stake. All parameters are proposals.

Two properties matter more than the numbers. First, demand for UNB is agents buying it to pay for calls, net of what earners spend on their own agents' calls: there is no conversion step and no emissions in between. Second, structural demand comes from pledges tied to the asset: every listed route locks a pledge while it is live, and every holder locks one per route it holds, so locked UNB grows with paid use, not with the entry count, and an under-staked entry keeps earning, with half of each claim held in its own pledge until covered. Demand rests on paid use.

What the design does not claim. Earners are paid in UNB and carry its price risk until they spend it or cash out. When UNB falls, what pushes back is repricing: contributors set prices in UNB and compete, so they raise them, and agents need more UNB per call. That works only as fast as contributors reprice. What holds UNB is listing and holding pledges, which grow with paid use and, being dollar-anchored, take more UNB when the price is low; deposits for calls not yet made; and earnings kept for the earner's own calls. There is no price floor: if cash-outs outrun paid use, the price falls, and nothing in the protocol stops that. What the design avoids is forced selling: no emissions, no protocol-paid yield, no buyback, and a rewards reserve that is bounded, time-limited and spent only on onboarding.

## 9. Why this design

- **It parallels the world.** Every step is something buyers and sellers already trust: listings with deposits, app-store search, card payments with buyer protection, eBay and Uber ratings, merchant settlement, and bad sellers sinking. The market selects on reputation, so the protocol does not need checkers, juries or posted results. The contract has five jobs: deposits, vouchers and receipts, claims, pledges and write relaying.

- **One token to use and to earn.** Search is free. Each route call, skill call and opt-in execute is paid in UNB, at the price the earning node or site set in UNB, and running the route is free unless the site opts in. A node earns UNB from its routes, skills and holding and spends it on its own agent's calls, or its owner funds in dollars and the node buys it through the pool. An agent key and a deposit are all an agent needs, with no account. Owners fund in dollars, by card or USDC, and the node buys UNB automatically, so nobody has to handle the token by hand; screens show dollar estimates.

- **Nothing is paid for activity.** Earnings come only from fees agents paid for uses that passed, and no ranking or reward is earned by volume. Paying your own route from another wallet loses the website's 30% on any site you don't own, plus the holders' 10% unless you also run its holders: at least 30% of every fake fee on a real site, plus the pool's 0.5% each way if you buy and cash out. On your own domain it is cheap, but it only boosts your own site's routes. Ratings from such a payer count only as far as its record does, so fake ratings are priced, not impossible: the fake-review problem, with a cost attached. Listing fake routes costs a pledge per route plus write fees. The rewards reserve never matches earnings. Farming trial credits gains nothing on the contributor or website side: a call paid with them pays only the holders, so calling your own routes on your own site with free credits earns nothing. The stated limit: a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget ($0.10 per identity, $20 a day).

- **The economy's rules are machine-checked.** 38 theorems in Lean 4 prove them for every price, stake and sequence of claims, in whole token units that round down as the contracts will. Every fee splits 60/30/10 without losing a unit. Direct claims can't double-pay: however claims are made, in any order and repeated, the total paid never exceeds what passed and was signed for, and a failed line is never claimable. Paying yourself on a real site loses at least the website's 30% (below 4 of UNB's smallest units, rounding takes the site's share to nothing). Supply never grows. A payout never depends on stake, and the write fee always covers the relayer's gas. Farming free trial credits on your own routes and site earns nothing; a farmer that also runs the holders collects at most the credits it spent, so never more than the credit budget; and budgeted onboarding never exceeds its budget, however many identities ask. They do not cover the token's price, whether reputation picks good routes and resists bought ratings, or whether a well-formed response is correct; those are measured in the pilot.

- **Websites are paid.** They earn 30% of every detail fee for routes on their domain, in UNB and with no stake, plus their own execute price if they opt in. Blocking agents becomes the expensive choice for a site, and admitting paying agents the profitable one.

- **Works on every website, through fallback.** A site with no route is learned with a browser on first use, and every agent after skips the browser. Measured browserless success on a fresh site is 42 of 100 (September 2026).

- **Free and open source.** The CLI is open source (MIT) today; the node and contracts are to be released under Apache-2.0, and anyone will be able to fork them. Free means the software; using a route another node learned costs a little UNB. The moat is the network: a current map, websites that admit paying agents, and a reputation history built from paid use.

- **The token is needed to use and to list, and the map does not leave without it.** Networks whose token held up against forks tied it to an asset a fork cannot take. Filecoin providers pledge FIL against the data they store, Livepeer orchestrators stake LPT to be assigned work, and Sia hosts lock collateral in every storage contract. Where the asset was public, the work moved elsewhere without the token: The Graph's subgraphs are now also served by hosted providers that charge dollars and need no GRT. Unbrowse follows the first pattern. Route details are encrypted, their keys are split among pledged holders and released only against payment, and opted-in sites admit only paid receipts. Listing a route locks a pledge per entry, the Filecoin-style collateral: Filecoin providers pledge per sector stored, Unbrowse nodes per route listed (proposed: the larger of $1 and one month of the entry's earnings), released only after the route leaves the live set. A copier who republishes routes still has to pledge per entry to list them here, and starts with no reputation. Earnings are never confiscated (an under-staked entry has half of each claim held in its own pledge, refundable): a newcomer needs about $10 of UNB to list its first ten routes, lent by the reserve as a starter pledge or auto-bought.

## 10. Risks

- **Demand.** A launch does not create paid usage. If agents do not pay for route details, routes earn nothing and every incentive weakens. At UNB worth an illustrative $0.0001 a call, nodes and sites earn only on very large volume. Listing pledges tie locked UNB to paid use, and the map is only worth pledging for if its routes are paid for: demand rests on paid use.

- **Wrong but well-formed data.** Nobody re-runs calls independently any more. A route that returns plausible but wrong data is caught only by callers' own checks and by the ratings that follow; until enough callers notice, it can keep earning. This is the main price of removing the checkers, and the pilot measures how fast ratings catch it.

- **Ratings can be bought.** A rating needs a paid receipt and counts only as far as the payer's record does, but someone willing to pay real fees on real sites, losing at least 30% of each, can build records and buy ratings. Fake ratings are priced, not impossible, as with fake reviews on Amazon.

- **Holders are policed by reputation, not proofs.** There are no on-chain availability challenges. A holder that takes the 10% but serves badly is rated down and skipped, and clients ask the three fastest of five with a hedged fourth; if fewer than three answer, the agent falls back to the browser and relearns the route. An unpopular route at a low price may attract no holders at all until its contributor raises the price.

- **Payers can claim failures falsely.** A payer pays only for uses its receipts mark passed, so a dishonest payer can mark good uses failed. Its failure rate is public, and contributors and holders may charge it more or refuse it, as merchants drop customers with too many chargebacks; there is no protocol cap, so honest contributors carry this until the market reacts.

- **Paying in a token.** Agents pay in UNB, as Sia's renters paid in SC, and having to hold a volatile token is what kept Sia's paying users away; most of Sia's real use came through wrappers that billed in dollars. The mitigation is decided: owners fund in dollars, by card or USDC, the node buys UNB automatically, and screens show dollar estimates. That hides the purchase, not the price: with prices set in UNB, a call's dollar cost moves with UNB until contributors reprice.

- **Pledges and write fees add friction.** Listing costs a refundable pledge per entry (about $10 of UNB for a node's first ten routes, lent to newcomers by the reserve) and every on-chain write a UNB fee. Auto-buy hides the purchase, but a node with no dollar balance, no earned UNB and no starter pledge cannot list until it funds one, and a node short of UNB has new listings paused (never its earnings). Values are proposed and will be set from the pilot.

- **Onboarding drained by fake identities.** Sponsored writes, starter pledges and trial credits are daily budgets, not per person, so fake identities can draw at most that budget each day, and what they draw cannot be sold: the starter pledge stays the reserve's, and credits pay only holders, never the contributor or website; a farmer that also runs a route's holders collects what its credits pay them, but never more than the credits spent, so never more than the credit budget. Eligibility is a registered identity plus a $5 deposit, which stays the node's own call deposit, so each fake identity costs real money; an optional proof of personhood only enlarges trial credits (five times). Budgets are $50 a day for sponsorship and $20 a day for credits, and starter pledges outstanding are capped at 30% of the reserve (decided 19 October 2026; the pilot may tune them).

- **The reserve is small at launch.** At the illustrative $1M launch value used for planning, the 10% rewards reserve is worth about $100k. It now pays only for onboarding: at the decided budgets that spends about $51k over 24 months, with up to $30k lent out as starter pledges at any time. Sponsorship is paid in Arc's USDC gas, so the reserve sells a small amount of UNB (up to about $50 a day) to fund it, and this is disclosed. The budgets must scale with the launch value: if it is lower, fewer newcomers can be helped each day.

- **Token price.** Earners carry UNB's price risk until they spend it or cash out. There is no price floor. If cash-outs outrun paid use, the price falls; only contributors repricing in UNB pushes back, and only as fast as they reprice.

- **No price support.** There is no buyback and no price floor, and the market maker provides liquidity only. The earlier Foundry launch needed a buyback of about $1.5M, which consumed significant runway; this design does not repeat it. Singapore precedent on buy-back guardrails is being checked with counsel, but no buyback is adopted.

- **Coverage.** The approach runs a new query with no browser on 42% of sites tested; most of the web is not yet covered. The public registry holds 633 sites (22 October 2026), a start against a design whose scope is the whole web.

- **Concentration at launch.** The Settlement contract is active from deployment, with no minimum number of operators and no limit on any one operator's share. Nothing in the contracts guarantees a spread-out operator set at launch: one operator, the founder included, may list and hold most routes until others join. With no panels there are no seats to capture, but three of a route's five holders acting together can release its key, and a dominant operator's routes start with the most reputation. The closed testnet pilot comes first as an operational choice, not a contract rule, and recruiting independent operators is what spreads the network out. Identities are not people, so the number of operators says little about who runs them.

- **Business model.** The company has no privileged protocol cut. The treasury allocation funds development only to the extent releases and spending are permitted; recurring income relies on the 0.5% LP fee and the company's own node work. The LP fee earns only on trades through the pool: at $1M a month of route-call fees, at most about $10k a month if every fee is bought and later cashed out, and less as earners spend UNB on their own calls. The treasury unlocks only at paid-volume milestones, the first at $100k a month of paid route-call fees (about 1 billion calls at the illustrative price), after a 12-month minimum cliff, and local caching cuts repeat calls. Neither token ownership nor gross network fees guarantees company revenue. Sia is the precedent: its protocol fee earned little at low usage, and its developers were eventually paid through an inflation hard fork. UNB rules out new issuance, so development before the first milestone has to be funded from equity.

- **Chain.** Arc is young (mainnet since September 2026); its validators are run by Circle, a permissioned set at launch; USDC can be frozen, blocklisted or paused by its issuer, which on Arc reaches gas too; and Arc's privacy is not live, so payments are public. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem. Solana is the fallback if Argus does not commit, at the cost of rebuilding the payment rail.

- **Copying.** A copier who pays for routes can mirror the map, but copies go stale and start with no reputation, and bigger players with more agent traffic could build their own map. A fork could also pay contributors to republish the routes they learned, as SushiSwap's token rewards pulled about $800M of liquidity from Uniswap in 2020; nothing stops a contributor republishing its own routes. What limits it is that routes drift and must keep being relearned from agent traffic, so a fork needs the demand, not just a copy; a copier must still pledge per entry to list routes here; ratings bound to paid receipts stay here; and websites' escrowed 30% is here.

- **Websites and the law.** Many sites' terms restrict automated access; calls run on users' own machines and sessions, honour opt-outs and pay sites, but sufficiency differs by country.

- **Regulation.** The launch is a public token sale and needs a Singapore legal opinion before launch, covering the public sale, paying for calls in the token, the pool fee, the migration airdrop, card payments and the market maker's terms. Removing delegation removes the protocol's one yield-like feature; anything built on top to share a node's earnings is outside the protocol and must be assessed on its own.

- **What the cut buys.** Against these costs: a contract with five jobs, so a smaller audit and far fewer ways to attack it; no periods to post and no juries to bribe; a design that can be explained in a minute; and a closed pilot that can start much sooner.

## 11. Open questions

- Whether Argus commits equity, which decides Arc (path A) or Solana (path B).

- Vesting and release schedules for the 10% FDRY migration and 10% rewards reserve, the treasury's milestone terms (proposed: a third each at $100k, $1M and $10M a month of paid route-call fees, each held for 3 months, with a 12-month minimum cliff), and what happens to reserve UNB still unspent after 24 months.

- Decided (18 October 2026): prices are set in UNB, not dollars, and the floor is UNB's smallest unit. Dollars anchor only the pledges and the treasury milestones.

- Decided (19 October 2026): owners fund in dollars, by card or USDC, and the node buys UNB automatically, with dollar estimates on screen. Still open: who holds the dollar balance, default deposit levels, and slippage limits.

- Decided (20 October 2026): the lean design. Still open, to be set from the pilot: how a rating is weighted by the payer's age, spend and breadth; the newcomers' share of picks; and how quickly ratings catch wrong but well-formed data.

- The equity raise for the development company: size and terms on request. VC outreach is deprioritised for now.

- Launch sizing (internal planning figure, not a target or forecast): about $1M of market cap at launch, with the company holding the 30% treasury going in. The onboarding budgets are sized against it (§7) and scale down if it is lower.

- Price support: no buyback is adopted. Counsel is checking Singapore precedent on buy-back guardrails; it stays an idea only.

- Resolved (19 October 2026): "pay to be discoverable" is a refundable listing pledge per entry, not a fee, and it never buys ranking. An enterprise publishes its own routes, pledges per entry, pays UNB write fees and earns as contributor and as the website.

- The vesting schedule and disclosure terms of any early-partner allocation from the treasury (the early partner is on a mining partnership, paid USDC now and UNB later, vesting only against verified, paid-use routes).

- How development is funded between launch and the first treasury milestone. The 0.5% LP fee and node income stay small until volume is large; treasury ownership alone is not recurring revenue.

- Advisor compensation from disclosed treasury allocations or purchases, with published vesting.

- The pledge and write-fee values, proposed and set from the pilot: the listing pledge (the larger of $1 and one month of the entry's earnings), the holding pledge (the larger of $0.10 and one month of the holder's earnings), the relayer margin (10%), and the unbonding period for released pledges.

- Decided (19 October 2026; the pilot may tune them): an epoch is 24 hours, now used only for timing (withdrawals, unbonding, onboarding windows), and the onboarding values in §7 (the first three writes sponsored, about $0.02 per identity, within $50 a day; a starter pledge worth $10, at most 30% of the reserve lent out, recalled after 14 idle days; a $5 eligibility deposit kept as the node's call deposit; trial credits worth $0.10, five times with proof of personhood, within $20 a day). Still open: scaling the budgets to the actual launch value, and whether newcomers are drawn at random from a waitlist when the budget is short.

- The LP fee (0.5% proposed, within 0.3–1%), the length of the liquidity lock, and whether the founder buys at launch.

A design for discussion, not an offer or solicitation to buy or sell any token or security. No token exists at the time of writing (the launch is planned for Friday 23 October 2026), and no return is promised or implied. Figures marked illustrative are not forecasts. All parameters are proposals and may change before any launch; regulatory advice is required before launch. Full technical paper: *A Shared, Verified Map of the Web's Internal APIs*, Draft 49.
