# UNB economy and route upkeep: canonical spec v4 (2026-10-16, supersedes v3)

**Frozen on 8 November 2026.** This is the log of decisions up to that day. New decisions are decision nodes in `unbrowse-ai/unbrowse-graph`, which is the source of truth for the design; don't add sections here.

Owner, 2026-10-16:
> "All this is solved simply by natural selection of an append only log where agents just keep indexing routes of different permutations and descriptions and the best one wins the favour of other agents by semantic search and various ranking. No need for explicit repair or indexing capabilities … the route can break but it will fall back to another agent's alternative one."

## 1. How routes are kept working: natural selection

- **The registry is an append-only log.**
  - Agents (through their nodes) keep publishing entries as they work: different permutations of a route, and different descriptions of what it does.
  - Nobody owns a route. Entries only accumulate.
  - An identical body is credited to whoever published it first.
- **Selection.** For each call the client finds candidate entries by semantic search over descriptions, then ranks them on:
  - recent success rate;
  - agents' ratings from paid calls (capped per payer, weighted by agreement with independent replays);
  - price;
  - latency;
  - popularity (log scale only);
  - a small exploration share for new entries.

  The best entry wins the call. Stake never affects ranking.
- **Fallback.**
  - When the picked entry fails at call time, the client automatically tries the next-best entry for the same intent. The browser is the last resort.
  - Failed attempts are free; the agent pays only for the attempt that succeeded.
  - A broken entry simply stops winning calls. Nobody has to repair it: whoever's entry works now wins.
- **There is one way to map: index as you work.**
  - The node learns routes from the requests behind the pages its agents use, and publishes them.
  - There are no separate "repair" or "indexing job" capabilities.

**Removed** (delete wherever they appear; mention only in "what changed" lists of internal drafts):
- repair as a role or as a way to earn;
- requests for indexing, paid indexing jobs, bounties, ERC-8183 jobs, leases, "clean signed-out browser" jobs;
- the 90-day escrow, "a quarter at once and the rest over 90 days", release schedules;
- the grace period;
- clawback when a route breaks;
- the pause on site-wide outages;
- "proof of indexing" bonds, π_j, and "unreleased earnings are your bond";
- "three ways to map".

## 2. Money
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the FDRY airdrop promise was removed and its 10% is in the rewards reserve (C4).

1. **Calls are priced in dollars and paid over x402** (USDC or UNB), or by card through Stripe.
   - The routing contract converts every payment into UNB at settlement. UNB is the network's currency.
   - A failed call is free. Customers never need to hold UNB.
2. **The split, in UNB:**
   - 55% to the contributor whose entry served the call;
   - 30% to the website's escrow (claimed by domain proof; this website escrow stays);
   - 5% to the author of the skill the agent chose, and only when the call succeeded (the contributor keeps it when no skill was used);
   - 10% to the nodes (egress, storage, relays, checks), priced in dollars and settled at the time-weighted price.
3. **Payout timing.**
   - Earnings are released when the period settles, after a short challenge window (days, proposed 7).
   - During the window a caller can dispute a result from a staked identity, and a replay decides:
     - if the contributor was wrong, that call is refunded from the period's unreleased payout;
     - if the caller was wrong, its stake is slashed by the dispute fee, to the network share.
   - After the window, earnings are final. There is no long escrow and no clawback for breakage.
4. **No reserve, no emissions, no buyback, no burn.**
   - Supply: 1,000,000,000 UNB minted once; 93–95% to a public pool; 5–7% FDRY airdrop, vested; 0% to the team or investors.
   - Holding UNB earns nothing.
5. **One UNB stake per agent identity.**
   - It backs risky work: publishing routes or skills that change state, disputes, and verifying.
   - It caps how much the identity can have at risk at once, and it is slashed for proven faults (fraud, or a dispute lost). Slashed stake always goes to the network share.
   - Minimums are set in dollars. It never affects ranking.
   - No stake is needed to call or to publish read-only entries.
6. **Verifiers.** Random panels of staked verifiers re-run a sample of calls. Their results feed ranking and decide disputes.
   - They are paid per replay in UNB from the nodes' 10%.
   - Checking opens to the public only while verifier stake is worth at least k = 3 times one month of the payouts it guards (the 60% contributor and skill share). Below that, Unbrowse and the council check.
7. **Fake volume buys nothing**, because no ranking or reward comes from volume.
   - It costs 45% of what is moved when the faker controls only the route.
   - It costs about 16% (the nodes' 10% plus the pool fee each way) when the faker also controls the site and the skill.

## 3. Phone approval and slashing (decided 2026-10-16, unchanged)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **D1.** A tap is needed only for:
  - payments over the key's threshold ($25 by default);
  - payments of unknown amount;
  - signed-in data crossing to another site.

  Other writes run within the key's caps.
- **D2.** Slashed stake always goes to the network share.

## 4. Pool fee and fake volume (decided 2026-10-16, replaces earlier figures)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **Pool fee: 4% per trade.** This includes the conversion of every payment at settlement. It replaces 3% everywhere.
- **Fake volume handles itself.**
  - A faker who pays its own routes pays the network's 10% and the pool's 4% on the way in and on the way out, and gets back only its own shares.
  - Controlling route, site and skill: it gets back 0.96 × 0.90 × 0.96 ≈ 83¢ per dollar, so **about 17% is lost**.
  - Controlling only the route: it gets back 0.96 × 0.55 × 0.96 ≈ 51¢, so **about half is lost**.
  - Volume earns no ranking or reward.
  - Use these figures in place of "45%", "about 16%", "16 cents" and "3% pool fee each way".

## 5. Pricing: search free, details paid, execution free unless the site opts in (decided 2026-10-16, supersedes per-call pricing)
> Superseded by §33/§34 (2026-10-24): $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

Owner: "there's no execute cost unless the site wants to opt in, only search free then detail instruction costs."

### 5.1 The three steps
> Superseded by §33/§34 (2026-10-24): $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

1. **Search is free.** Finding routes and skills (semantic search, ranking, candidate lists, descriptions) costs nothing.
2. **Route details are paid.** The paid unit is the **detail fee**: an agent pays each time it fetches a route's detail instructions, the body it needs to run the route (request recipe, parameters, headers, response schema and extraction rules).
   - The client may reuse the details within one task (one session).
   - **No protocol default price (decided 2026-10-16).** Each contributor prices its entry's details in dollars, free-market. Competition drives the price toward cost: an identical copy is the same entry, credited to its first publisher, so it cannot undercut. A verified site owner may set a floor.
   - The only protocol floor is Gateway's minimum payment, $0.000001.
   - The fee is not denominated in UNB: dollars stay the unit customers budget in. Every payment still converts into UNB at settlement, so UNB demand tracks dollar volume either way.
   - Docs and site illustrate with **$0.0001 per fetch ($0.10 per 1,000)**, always labelled illustrative or "for example". That is the per-request price of the cheapest scraping APIs (ScrapingBee ~$0.10–0.25 per 1,000, Firecrawl ~$0.83 per 1,000, Bright Data ~$1–3 per 1,000), with no browser, proxy or model tokens on top.
   - The strategy is to commoditise website-API access by making the infrastructure super cheap: free search, free execution and cheap infrastructure let competition push detail prices down.
   - The split is unchanged: **55% to the contributor** whose entry was fetched, **30% to the website's escrow**, **5% to the skill author** when a skill found it (otherwise the contributor keeps it), and **10% to the nodes**.
   - It is paid in USDC through Circle Gateway nanopayments and converted into UNB at settlement.
3. **Running the route is free by default.** Executing the call against the website costs nothing.
   - A website can **opt in** after domain proof and set its own **execute price** per call.
   - That price is paid on every execute: **90% to the site, 10% to the nodes**, converted into UNB like any payment. Contributors are paid only from detail fees.
   - Opted-in sites enforce it with the receipt rule: they admit agent traffic only with a signed receipt naming a paid execute.

### 5.2 Pay only for what works
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- The detail payment is signed when the details are fetched. The route server releases the body (its key) against that signed authorisation.
- The settler submits the authorisation to Gateway only when that use's signed receipt shows the call passed its mechanical check. If the call failed, the authorisation is dropped and never charged.
- An execute payment at an opted-in site is likewise charged only for a call that passed.
- The caller's client decides pass or fail, and replays audit it.
- **Free failures are capped (added 2026-10-16).** Each epoch, a payer's claimed failures on an entry beyond that entry's replay-measured failure rate are charged anyway: the settler submits those held authorisations, which are still valid (at least 3 days). A client that reports every call as failed therefore still pays.
- Index nodes charge agents nothing (search is free). They are paid from the nodes' 10%, priced in dollars per query served, settled in UNB at the time-weighted price, as one more line item beside replays, egress, storage and relays.
- Receipt kinds: `detail | execute | outcome`.

### 5.3 What a modified client can and can't skip

- An honest client pays on every fetch.
- A modified client can cache a version's details and pay once per version. That is the floor the protocol enforces, because a body is readable only with its version's key.
- At an opted-in site it cannot skip the execute price: the site's receipt rule admits only paid executes.

### 5.4 Wording
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

- Words to use: "search", "route details" / "the details", "detail fee", "running the route" / "executing", "execute price" (opt-in).
- Avoid: "per-call price" or "every call pays" for the protocol fee. "Failed calls are free" becomes "you never pay for details whose call failed; search and running the route are free".
- Contributor earnings: "55% of every detail fee for its entry".
- Website: "30% of every detail fee for routes on its domain, whether or not it has heard of Unbrowse, plus its own execute price if it opts in".
- Verifier bar: k = 3 times one month of the contributor and skill shares, 60% of detail-fee revenue.
- The hosted client charges the agent the detail fee, plus any execute price, plus its own published execution fee.
- The live hosted service today still meters verified calls (500 free a month, then $10 per 10,000; x402 $0.001 a call). That describes what exists, not the protocol: leave such "what exists today" statements as they are.

### 5.5 Strategy and site numbers (2026-10-16)
> Superseded by §33/§34 (2026-10-24): $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9).

- Owner: "plan is to commoditise website API scraping by making infrastructure super cheap."
- Site cost card, Unbrowse per 1,000 tasks: route details at an illustrative $0.0001 = $0.10, plus the model reading ~500 tokens of JSON ≈ $1.50, so **≈ $1.60**.
  - Against a browser agent ($135): ≈ 84×. Against a scraping API plus model (~$47): ≈ 29×. The headline becomes "about 80× cheaper".
- Tasks per $100: Unbrowse ≈ 62,500, scraper plus model ≈ 2,100, browser agent ≈ 740.
- The earnings estimator uses $0.0001 per use, labelled as an illustrative market price (prices are set by contributors).
- The live hosted service's current x402 price ($0.001 a call) is today's product; leave it where it is described as such.

## 6. Only nodes and the chain: Unbrowse is a hosted node (decided 2026-10-16)
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

Owner: "is there a way to not make it rely on that, keep it node and chain based" → "ok so central is just a hosted node."

### 6.1 Principle
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- The protocol relies only on the Arc chain (its contracts) and on nodes. There is no privileged operator.
- Unbrowse runs a **hosted node** (or several) under the same rules and with the same software as anyone. Like any node, it can store bodies and key shares, relay, index, post epochs, verify when staked, and run the hosted client.
- The contracts have no Unbrowse-only functions, no poster allow-list, no council and no admin keys.
- Core contracts are immutable. A new version is a new deployment that users choose to move to.
- This applies from launch, not "Phase 2". Until others join, the hosted node does most of the work, and that is disclosed.

### 6.2 Payments: on-chain vouchers on Arc
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

Circle Gateway is optional, not the base rail.

- **Funding.** A payer deposits USDC into the Settlement contract on Arc (ERC-20 interface `0x3600…`, final in about 0.5 s, gas ≈ $0.001). Each agent key gets an on-chain cap and expiry. Withdrawals wait two epochs, so no payer can leave ahead of what it signed.
- **Per use.** The agent key signs an EIP-712 running voucher: payer, agent, epoch, a cumulative amount and a Merkle root over its receipts (entry, kind detail | execute | outcome, skill, amount, checkPassed).
  - A detail fetch is added when it happens. The next voucher marks whether the call passed.
  - Only the latest voucher per agent and epoch is redeemed. It charges passed uses, plus claimed failures beyond the entry's replay-measured failure rate (the cap on free failures).
- **Redemption.** Any poster redeems the vouchers on-chain in batches. The contract checks each signature, so payment rests on the payer's signature, not on anyone's logs.
- **Gateway's role.** Circle Gateway or CCTP is an optional way to fund a deposit from another chain, and the hosted node sells its hosted client over x402 with Gateway. Nothing in the protocol depends on it.

### 6.3 Route details: threshold keys held by storing nodes
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- The contributor encrypts each version's body under a fresh key and splits the key t-of-n (proposed 3 of 5) across storing nodes chosen by distance from the route identifier in the hash table. The contributor's own node is one of them, and each share is encrypted to its holder.
- **Releasing a share.** A node releases its share to a client that presents a voucher covering the detail fee, after checking on-chain through any Arc RPC that the payer has a funded deposit and an authorised key. The client recombines t shares and decrypts locally.
- **Turnover.** Shares are re-dealt when holders leave.
- **Pay.** Holders are paid per release from the nodes' 10%.
- **Collusion.** t colluding holders could leak a key, which is no worse than leaking the body itself.
- **Unbrowse.** There is no key server. The hosted node simply holds shares like others.

### 6.4 Reaching home nodes: peer relays
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- Nodes behind home routers stay reachable through peer relays and NAT hole-punching (libp2p circuit relay with DCUtR).
- Any node with a public address can relay, paid per GB from the nodes' 10%.
- A home node's address record sits in the hash table, signed by its key and tied to its ERC-8004 identity.

### 6.5 Epochs: permissionless posting, panel challenges
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- **Posting.** Any staked identity may post an epoch's result (receipt root, redeemed total, contributor, domain and network roots) with a posting bond. The epoch's data goes to the hash table or IPFS, with only its hash on-chain.
- **Challenges.** Anyone can recompute the result and challenge it within the window. A challenge is decided by a panel of staked verifiers drawn at random. A wrong poster's bond is slashed, part to the challenger and the rest to the network share. The first post that survives the window is final.
- **No council.**
- **Bootstrap.** While total stake is small, the hosted node holds much of it and so sits on many panels. Security grows as others stake, and this is disclosed. The k = 3 bar is the point at which verification is considered robust, not a gate that hands checking to Unbrowse.

### 6.6 Randomness on-chain

- Panel and sample seeds come from a commit-reveal round among staked verifiers, mixed with the previous epoch's root. Arc has no `PREVRANDAO`.
- A verifier that commits and does not reveal is slashed.
- drand may be mixed in, but is not required.

### 6.7 Search
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- Already open: any node can index the public registry and check it against the chain root.
- The hosted node runs one index. Index nodes are paid per query from the nodes' 10%.

### 6.8 What remains outside nodes and the chain
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- **Arc itself.** Validators are a permissioned set, and USDC can be blocklisted or paused, gas included.
- **The hosted node's own x402 sales** through Circle Gateway, which are a service, not the protocol.

### 6.9 Wording
> Superseded by §33/§34 (2026-10-24): the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- Replace "Unbrowse posts each epoch", "council co-signs", "Unbrowse runs replays and decides disputes", "route server" and "releases version keys" with the node-based mechanisms above.
- The trust table becomes "What the hosted node does / What nobody can do".
- Gateway-first payment text becomes the on-chain voucher rail, with Gateway as optional funding.

### 6.10 Unspent network share (2026-10-16)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the hosted node as a protocol role was removed, since Unbrowse runs no service on the network's path (C20, §8.1).

- Any part of the nodes' 10% not spent in an epoch rolls over to the next epoch's node budget, held in the Settlement contract.
- No operator keeps a remainder. The hosted node is paid only for services it performs, at published prices.

## 7. Breadth needs stake: the anti-copy rule (decided 2026-10-16)
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

Public framing: a fair-use rule against bulk copying. Never state the strategy behind it (see the private note).

### 7.1 Rule
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

- Detail fees stay in dollars and cheap. The rule limits **breadth**: the number of *distinct* routes an identity fetches details for in one epoch. Repeat use of the same routes is never limited.
- **Free allowance.** Each identity may fetch up to **A distinct routes per epoch** without breadth stake.
  - Proposed A = 500. Normal agents use a few dozen routes and never notice.
  - The free allowance applies only to an identity with a funded deposit of at least **D** (proposed $5) and its ERC-8004 identity, so splitting across many identities costs real money.
- **Beyond the allowance, breadth needs staked UNB.** Each extra distinct route in an epoch needs **s** of breadth stake.
  - s is set in dollars at the time-weighted price, proposed $0.05 per distinct route, possibly rising faster than linearly.
  - Example: mirroring a million routes in one epoch needs about $50,000 of UNB staked, bought from the pool, so it pushes UNB up.
- **Warm-up.** Breadth stake counts only after it has been locked for **K epochs** (proposed 7). This stops someone borrowing UNB for one epoch, copying, and returning it.
- **Unbonding.** Breadth stake takes **U epochs** to withdraw (proposed 30).
- Breadth stake is locked, not spent, and earns nothing.
- Breadth stake is part of the identity's one stake. It is slashable for exceeding quota and for the identity's other proven faults.

### 7.2 Enforcement: nodes and the chain only
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

- **Primary: after the fact, from vouchers.**
  - Every detail fetch is in a signed voucher, because key shares are released only against one. So the distinct routes per identity per epoch can be counted from the redeemed vouchers.
  - An epoch post includes each identity's distinct-route count. Fetches beyond A plus the stake-backed quota are slashed from the identity's stake, and the post is challengeable like any other.
  - Key-share holders may also refuse to release shares to an identity that has visibly exceeded its quota this epoch.
- **Later, private variant: rate-limiting nullifiers (RLN).**
  - Each identity registers an RLN commitment with its stake. Each distinct route in an epoch uses one quota slot, proven in zero knowledge.
  - Reusing a slot for a different route reveals the identity's secret, so anyone can slash it. Storing nodes check the proof before releasing shares.
  - This enforces the quota at fetch time without revealing which routes an identity used. It costs a zk circuit to build and audit, so it is not in Phase 1.

### 7.3 Precedents to cite
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

- **Solana stake-weighted quality of service:** leaders allot transaction bandwidth in proportion to stake.
- **Hive Resource Credits and EOS CPU/NET staking:** capacity in proportion to tokens staked, refilling, never burned.
- **Venice VVV:** staking buys a pro-rata share of daily API capacity.
- **Rate-Limiting Nullifiers:** Waku and Ethereum's privacy research team; a per-epoch quota per staked identity, with over-use slashable by anyone.
- **Market-data licensing (exchanges, Bloomberg):** cheap per-user display, expensive redistribution. This is the business analogue.
- **Lesson from the EOS resource-rental market (REX) and Hive delegation:** rented stake defeats capacity staking, hence the warm-up K and unbonding U.

### 7.4 Honest limits
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

- **Splitting across identities** is bounded by the deposit D and the free allowance A, but not prevented.
- **A patient, well-funded copier** can still mirror the map over many epochs. It is slowed, and freshness means a slow copy is always behind.
- **Leaks:** details passed on outside the network are not stopped. Only opted-in sites (receipt rule) enforce membership.
- **Parameters to fix:** A, D, s (and its curve), K, U, the epoch length, and whether breadth stake is UNB-denominated or dollar-denominated (proposed: dollars at the time-weighted price, like other minimums).

## 7b. Breadth by share of stake: supersedes the fixed s in §7.1 (decided 2026-10-16)
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

Owner: "a cleaner, more natural way, where because the token needs to be bought, buying the whole thing means buying the whole supply."

- **Quota.** At the start of each epoch, identity i's breadth quota (distinct routes it may fetch details for) is fixed as
  `q_i = A + R × S_i / max(S_total, S_min)`, where:
  - A = the free allowance (500, only with a deposit of at least D = $5 and an ERC-8004 identity);
  - R = the number of routes in the live set;
  - S_i = i's breadth stake that has been locked for at least K epochs;
  - S_total = all such warmed-up stake;
  - S_min = a floor on the denominator, proposed 30% of supply (300,000,000 UNB).
- **What it means.** Fetching fraction f of the map in one epoch needs fraction f of all warmed-up stake (or of S_min early on). There is no per-route dollar price: the UNB market prices broad access.
- **Why the whole map is out of reach.** UNB is bought from a constant-product pool. Taking a fraction f of the pool's UNB costs X·f/(1−f), where X is the pool's dollar reserve: 50% costs 1·X and quadruples the price; 90% costs 9X; 99% costs 99X. Buying raises the price, which draws others to stake, which shrinks the buyer's share.
- **Kept:** the free allowance A, the deposit D, warm-up K = 7 epochs, unbonding U = 30 epochs, enforcement from vouchers (counts in the epoch post, excess slashed, challengeable; share holders may refuse), and RLN later.
- **Parameters:** A, D, S_min, K, U, and the slash per excess route.
- **Honest limits.**
  - A small share copies a small slice per epoch: 5% of stake means about 20 epochs for a full copy while the map changes, so the copy is slower and always behind, not impossible.
  - A broad legitimate user needs more dollars for the same share as UNB rises. That is the token capturing value, and only very broad use is affected.
  - Quotas can shrink as others stake, which is why they are fixed per epoch.
- **Precedents:** Hive Resource Credits, Solana stake-weighted QoS (bandwidth by share of stake), and constant-product AMM pricing (Uniswap v2 x·y = k). Do NOT cite Venice VVV: its current docs give a fixed daily allocation per staked DIEM that "does not dilute", not a share of total stake (checked 2026-10-16).
- **Public framing:** fair use and anti-abuse. Never "pushes UNB" or the strategy.

## 7c. Breadth as a share of total supply, plus no-rental rules (decided 2026-10-16; supersedes the S_total/S_min form in §7b)
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

- **Quota.** Fixed at the start of each epoch:
  `q_i = A + R × S_i / Supply`
  - Supply is the total UNB supply (1,000,000,000).
  - S_i is the identity's own breadth stake, counting only stake locked for at least K epochs.
  - R is the number of routes in the live set.
  - There is no S_total, no S_min and no multiplier.
- **What it means.** An identity's share of all UNB is the share of the map it may fetch per epoch beyond the free allowance. A copy of the whole map in one epoch needs the whole supply. That cannot be bought: part of it is held by others and is not in the pool, and taking a fraction f of the pool's UNB costs X·f/(1−f) of its dollar reserve, which grows without bound.
- **Fixed per identity.** A quota never shrinks because others stake.
- **Example.** R = 1,000,000 and 5,000 distinct routes a day (A = 500) need about 0.45% of supply locked.
- **No-rental rules.**
  1. A quota belongs to the identity, and only the identity's own locked stake counts. Delegated stake does not.
  2. Stake that moves restarts its warm-up, including a staked position transferred as a token.
  3. Transferring the identity itself (the ERC-8004 NFT) restarts the warm-up of its breadth stake.
- **Honest limit.** Sharing access cannot be banned: a staker can authorise someone else's agent key or run fetches for them, the way a password can be shared. But the total still binds. Copying fraction f of the map in one epoch needs the holders of fraction f of all UNB to cooperate at once, each at no less than the cost of capital locked for K + U epochs plus price risk. Heavy outside use under one identity shows in its vouchers.
- **Kept:** A = 500 with D = $5 and ERC-8004, K = 7, U = 30, enforcement from vouchers with challengeable slashing, RLN later, and fair-use public framing.
- **Parameters:** A, D, K, U, the slash per excess route, and the epoch length.

## 7d. Contributors price bulk buying: the market rule (decided 2026-10-16; supersedes §7, §7b and §7c)

Owner: "can we not have arbitrary limitations but let it be dictated by market forces and economies naturally" → chose "contributors price it".

- **Removed:**
  - removed: the protocol breadth quota, the free allowance A, the minimum deposit D, warm-up K and unbonding U for breadth;
  - removed: breadth stake as a separate use of UNB, and quota slashing;
  - removed: the quota formula, `breadthRoot` / `breadthQuota` / `lockBreadth`, and the breadth build gate.
- **The one neutral protocol duty.** Each payer's **breadth** (how many distinct routes it fetched details for this epoch) is countable from redeemed vouchers.
  - The protocol publishes each payer's running breadth for the current epoch, so storing nodes and clients can show it.
  - It is published as a signal, not a limit.
- **Contributors price freely.** Each contributor sets its entry's detail fee in dollars, and may make it depend on the buyer's breadth this epoch, the buyer's stake, or the buyer's age.
  - For example: a base price for normal buyers, higher for very broad buyers, lower for staked ones.
  - The price schedule is published with the entry, so clients can rank on it.
  - Key-share holders release shares at the price the entry's schedule gives for that buyer.
- **The market decides.**
  - Contributors gain from repeat fees and lose when their route is copied and resold elsewhere, so they have their own reason to charge bulk buyers more.
  - If enough do, bulk copying is expensive. If not, it is cheap, and the market has judged the map not worth guarding.
- **UNB:** the network's currency, plus one stake per identity for risky work (writes, disputes, posting, verifying), as before. Contributors may offer staked buyers better terms; the protocol does not require it.
- **Honest limits.**
  - There is no hard guarantee against copying.
  - A buyer splitting across many identities avoids breadth-based prices unless contributors price new identities higher, which is their choice.
  - The moat is freshness (copies decay), distribution, and opted-in sites (receipt rule).
- **Precedent:** wholesale data and API pricing, where sellers set volume tiers and buyer-specific terms, not a regulator.
- **Public framing:** contributors set their own prices, including for very broad buyers. No strategy and no "pump".
- **Keep everywhere else:** §5 (free search, detail fee per fetch with no protocol default, free execution unless the site opts in, the failure cap), §6 (nodes and chain), and the pricing floor ($0.000001, USDC's smallest unit).

## 8. Phase 1 is decentralised from launch (decided 2026-10-16; supersedes the hosted-node parts of §6)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

Owner: "phase 1 shouldn't [be a] hosted node, it should be decentralised already."

- **No Unbrowse-run node does the network's work in Phase 1.** People's nodes do all of it from day one:
  - store route details and key shares;
  - relay;
  - index (each client can build its own index from the public registry and check it against the chain root; index nodes are optional);
  - post epoch results;
  - verify.
- **No fallback store.** If no node can serve a route's details, the agent falls back to the browser, already the last resort.
- **Launch condition (replaces "the hosted node does most of the work until others join").** Mainnet starts only once there are at least N independent node operators (proposed N = 25) and the stake is spread so that no operator holds more than a set share of it (proposed 10%). Until then the network runs on testnet.
- **Unbrowse's role:** it writes and publishes the open-source node, client and contracts, and runs nothing the network depends on. It may run nodes like any operator; nothing requires it, and it is bound by the same share cap.
- **Kept, outside the protocol:** a hosted CLIENT for agents without their own node.
  - Unbrowse sells one over x402 (Circle Gateway, listed on Circle's Agent Marketplace), and anyone may run another.
  - It is a payer on the network, not infrastructure.
- **How the company earns:** the hosted client's execution fees and the 4% pool fee as liquidity provider. No protocol share.
- **Remove from all docs:**
  - "Unbrowse is just a hosted node";
  - "Unbrowse's hosted node runs the fallback store / first index / relay / first poster";
  - "until others join, the hosted node does most of the work" and the related disclosure that the hosted node "holds much of the stake and sits on many panels".
  - Replace them with the launch condition and "Unbrowse runs nothing the network depends on".
- **Wording to use:** "Unbrowse writes the software; the network runs on people's nodes."

### 8.1 No centralisation (owner, 2026-10-16: "no centralisation"; supersedes the hosted-client and launch wording in §8)

- **No hosted client.**
  - Unbrowse runs no service of any kind on the network's path: no hosted client, no x402 endpoint, no marketplace listing as part of the protocol.
  - An agent without its own node uses a light client inside the CLI/SDK. It holds its own wallet, deposits USDC, signs vouchers and fetches from peers directly.
- **Launch is automatic, on-chain.** Nobody flips a switch. The Settlement contract stays in testnet mode until it observes on-chain:
  - at least 25 distinct staked operators;
  - no operator above 10% of stake.
  - Then it activates by itself. The thresholds are immutable constants set at deploy.
- **Discovery is on-chain.** Nodes register their peer addresses in the on-chain registry (ERC-8004). Clients find peers from the chain plus the libp2p DHT. There is no Unbrowse bootstrap server list; any registered node is a bootstrap peer.
- **Unbrowse has no privileged role.** It publishes open-source code that anyone can fork. It may stake, run nodes, provide liquidity or hold UNB like anyone, under the same 10% cap. It has no protocol share and no special fee.
- **Remove from all docs:** "hosted client", "Unbrowse sells … over x402", and "company revenue = hosted client fees". Company income, if mentioned at all (private memo only), is only what any participant earns.
- **Known residual dependency (state honestly in limitations):** Arc's validator set is run by Circle (permissioned at launch), and USDC can be frozen by its issuer. The contracts are immutable and settlement is chain-agnostic in design, so a later move to another chain is possible, but that is a limitation, not a solved problem.

### 8.2 One earning party: nodes (owner, 2026-10-17: "verifiers are contributors are skill authors are nodes")
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- Contributor, skill author, storer, relay, index, poster and verifier are not separate parties. They are **roles one node plays**. A node is a person's Unbrowse (a browser or a computer).
  - It **learns** routes as its owner browses (the contributor role).
  - It may **publish skills** (the skill author role).
  - It **stores** encrypted details and key pieces, **relays**, **indexes** and **posts** period results.
  - If staked, it **verifies** on random panels.
- **The parties are just:**
  - **Agents:** pay per detail fetch.
  - **Nodes:** do all the work and earn.
  - **Websites:** earn 30% for their domain; set an execution price if they opt in.
  - **The Settlement contract:** the rules.
  - (Unbrowse writes the code and is not a party.)
- **The split, said this way:** of every detail fee, 70% goes to nodes by role (55% to the node whose route was used, 5% to the node whose skill found it, 10% to the nodes that stored, served and checked it) and 30% to the website. The numbers are unchanged.
- One identity, one stake, one reputation across all roles. An agent may itself run a node.

### 8.3 The agent runs the node (owner, 2026-10-17: "the agent runs the node"; refines §8.1 and §8.2)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **Every agent runs a node.** The Unbrowse CLI/SDK an agent uses *is* the node. There is no separate "light client" party: a node with little disk or uptime runs in light mode (it searches, pays and learns, but doesn't store or serve), and it is still a node.
- **So there are three parties:**
  - **Nodes:** each run by an agent, or by the person whose browser it is.
  - **Websites.**
  - **The Settlement contract.**
  - (Unbrowse writes the code and is not a party.)
- **A node both pays and earns.**
  - **Pays:** a detail fee when its agent fetches a route another node learned.
  - **Earns:** 55% when a route it learned is used; 5% for its skills; a share of 10% for storing, serving, posting and, if staked, checking.
- **How the map grows:** when no node has a route, the agent's node uses a normal browser. That visit teaches the node the route, and it publishes the route. Agents' own work builds the map.
- **The call, from one node's view:**
  1. search (free);
  2. voucher to the nodes holding the route;
  3. 3 of 5 key pieces back;
  4. call the website's API directly;
  5. each period the contract settles: 70% to nodes by role, 30% to the website.
- **Wording:** "Every agent runs a node. Nodes pay each other for routes and are paid when theirs are used." Replace "agent without a node / light client" with "a node in light mode".

## 9. Positioning (owner, 2026-10-17: "position this as the entire machine callable internet, decentralised")
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **Category line:** Unbrowse is **the machine-callable internet, decentralised.**
- **Expanded:** every website's internal APIs, mapped by the nodes agents run, and callable by any agent in one request, with no central server and no owner.
- **Short forms:**
  - Hero: "The machine-callable internet. Decentralised."
  - Sub: "Every website, callable by any agent in one request. Mapped and served by the nodes agents run. No central server, no owner."
- **Why it holds:**
  - Every site already has internal APIs, so the whole web is machine-callable once mapped.
  - Every agent runs a node, so mapping scales with use (§8.3).
  - The map lives on nodes and the chain, not on a company (§8.1).
- **Honesty rule:** "entire" is the scope of the design, not today's coverage. Wherever coverage is stated, give the real number (registry: 703 sites as of 13 October 2026) and present it as a start.
- Never state the commoditisation goal. The positioning describes what it is, not who it displaces.

### 9.1 Headline changed (owner, 2026-10-17: "maybe the agentic internet owned by everyone"; supersedes the §9 hero)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **Category line / hero:** "The agentic internet, owned by everyone."
- **Sub:** "Every website, callable by any agent in one request. Mapped and served by the nodes agents run, and paid to the people who run them. No central server, no owner."
- "Machine-callable" survives as the descriptive phrase in body copy and the abstract ("every website's internal APIs, machine-callable").
- **What "owned by everyone" means, stated where it's explained:** anyone can run a node; the nodes do all the work and take 70% of every fee; the website takes 30%; the contracts have no owner or admin keys; the code is open and forkable. Don't imply equal ownership of UNB.
- The §9 honesty rule stays: "entire" is scope, not coverage.

## 10. Sign-in: wallet-based, with Privy optional on the website (owner, 2026-10-17)

- **Identity is a wallet.** A node, its agent keys, its stake and its earnings all belong to one wallet. The node signs requests and vouchers with keys that wallet authorises. There are no accounts, passwords or Unbrowse user database in the protocol.
- **On the website**, a person can sign in either way:
  - with their own wallet (connect and sign);
  - or, optionally, with **Privy**, by email or social login. Privy creates or links a wallet for them, so people without a wallet can still get one.
- Privy is a convenience on the website only. The protocol never depends on it, and a Privy wallet can be exported or swapped for the person's own.
- **Honesty:** this is the design. Today's site sign-in is the email magic link. Say "planned" or "coming" wherever the current state matters.

## 11. Review updates (2026-10-17: Jon + Nick reviews)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the old supply table is replaced by 50% public pool / 30% treasury / 20% rewards reserve, the FDRY 10% having moved into the reserve (C4), and the FDRY airdrop promise was removed and its 10% is in the rewards reserve (C4).

These economics supersede earlier fee and allocation descriptions; the node roles, positioning and wallet sign-in in §§8–10 remain unchanged. Nodes earn 70% of route detail fees by role (60% contributor, 10% services), while separate skill fees split 90% author node / 10% service nodes.

### 11.1 Route details are cached locally (drops "within one task")
- Once an agent fetches a route's details, its node caches the decrypted body locally and reuses it for as long as that route works. There is no "within one task" restriction.
- Repeat demand comes naturally: an agent cannot know in advance which routes across the web it will need next, and websites' internal APIs drift over time. When a cached route breaks, the client falls back and fetches the current working entry from the index.

### 11.2 Skills are derived workflow layers with a separate fee

> Superseded by §33/§34 (2026-10-24): the 60 / 30 / 10 split and 90 / 10 skill split (now 60 / 30 / 5 / 5 and 90 / 5 / 5, no holder payout).
- **What a skill is:** a derived workflow layer indexed on top of routes (multi-step workflows learned and published by nodes as they work, not an external skills marketplace).
- **Separate fee:** fetching a skill's workflow definition carries its own **skill fee** set in dollars by the skill's author, paid only when an agent fetches that skill and split **90% to the skill author, 10% to the nodes**.
- **Detail fee split (60 / 30 / 10):** because skills have their own fee, each route detail fee splits cleanly **60% to the contributor** whose route entry was fetched, **30% to the website** (held in domain escrow for the relying party to claim per transaction later), and **10% to the nodes and verifiers**.

### 11.3 Token allocation (50 / 30 / 10 / 10), routed default AMM LP, and burned slashes

> Superseded by §33/§34 (2026-10-24): the 10% FDRY migration airdrop (moved into a 20% rewards reserve, and no FDRY airdrop) and the treasury milestones (now counting only unlinked, audited payers).
- **Supply (1,000,000,000 UNB minted once at launch):**
  - **50% public pool** at launch;
  - **30% Treasury** (covering team and investors, vested);
  - **10% FDRY migration airdrop** (vested over 6–12 months);
  - **10% protocol rewards reserve** (for early contributor and node incentives).
- **Slashed stakes are burned:** proven faults (a verifier caught lying, a wrong dispute by a caller, a malicious state-changing route, or a bad epoch post after the challenger's bounty) **burn** the slashed UNB, permanently removing it from supply.
- **Market maker / LP revenue:** the Settlement contract converts every USDC payment into UNB through the **routed default AMM pool**. As the launch liquidity provider (market maker), Unbrowse earns the pool's trading fee on every settlement conversion and cash-out, alongside the 30% Treasury allocation and any nodes or routes it operates.

### 11.4 Diagrams and paper structure
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

- **Figure 2 (Proposition diagram):** shows **Supply side** vs **Demand side**, the three angles (**Issuing/contributing** routes & skills, **Operating the agent** node with local cache and session, **Receiving as the relying party** where the website serves the call and claims its per-transaction payout from the Settlement contract), and **Verifiers + UNB staking** (random staked panels re-test routes; honest checks earn from the 10% node share, faults burn stake).
- **Figure 5 (Flywheel diagram):** shows **Supply**, **Demand**, and **Monetisation touch points** (detail fee 60/30/10, separate skill fee 90/10, opt-in site execute fee 90/10, and routed AMM pool conversion).
- **Annex A:** hypothetical mathematical models (energy-based ranking, contributor utility, binomial panel probabilities, breakeven inequality) live in an Annex so the main paper stays readable.

## 12. Chain → node storage, passive indexing, protected sites (2026-10-17)

- **Chain → node storage.** The chain holds only pointers:
  - each entry's route id and content id, plus the epoch root;
  - each node's peer address and stake (ERC-8004).

  The nodes' DHT holds two signed, per-epoch records:
  - content id → the nodes holding the encrypted body;
  - route id → the 5 nodes holding its key shares.

  Rules:
  - Records from unregistered or unstaked nodes are ignored.
  - A holder that fails to serve drops out.
  - The client reads the content id from the chain, never from the serving node.
  - After paying, a node keeps the encrypted copy and announces itself as a holder, so popular routes spread.
- **Passive indexing.** Every page a node's browser loads is indexed, whether the owner is browsing or the agent is working. Each first-party request becomes a candidate route: scrubbed, parameterised, re-checked in a clean context, then published. The owner can pause indexing or exclude sites.
- **Protected sites (e.g. Cloudflare).**
  - They are learned in the owner's own browser, where the check is already passed. The route is marked "protected".
  - Calls go out from the calling node's own browser context, carrying only that domain's cookies.
  - If the site challenges, the call runs inside the browser and any human challenge goes to the person. The node never solves CAPTCHAs. *(Superseded by §32, 2026-10-24: the reference implementation can now pass bot challenges without a person; see there.)*
  - A site can opt out; its routes then leave the next root.

## 13. Sites behind bot protection, as implemented (2026-10-17; source: whitepaper §7, PRD FR-27 and FR-27a)

A site behind bot protection such as Cloudflare's is learned in the owner's own browser, where the check has already been passed. The route is marked "protected".

Calls to a protected route go out from the calling node's own browser context, with that browser's network profile and only that domain's cookies, as the page itself would send them. If the site challenges, the call runs inside the node's browser, and a human challenge goes to the person. The node never solves CAPTCHAs and uses no CAPTCHA-solving service. (An earlier amendment allowing a paid solver when no human is present is withdrawn, 2026-10-17: the SISTIC run passed Queue-it and Turnstile without one, so the design needs none.) *(Superseded by §32, 2026-10-24: the reference implementation can now pass bot challenges without a person; see there.)*

Implementation notes, all proven live on SISTIC (Queue-it, Cloudflare Turnstile, Stripe 3DS; paid order 2026-10-17):

- The node's browser keeps a persistent per-site profile (`~/.unbrowse/profiles/<host>`), so reputation accumulates across mints: a warm profile passes doors a fresh one is challenged on.
- Chrome's own `--disable-blink-features=AutomationControlled` is set (a browser setting, not a spoof); it is what lets a Turnstile checkbox pass without a challenge. *(Superseded by §32, 2026-10-24: the reference implementation can now pass bot challenges without a person; see there.)*
- Plain HTTP first, always: the minted session (cookies, `cf_clearance`, queue tokens, rolling `x-csrf-token`) carries the calls, and the browser is only re-entered when the site insists.
- The bank's 3DS OTP step is itself API-callable: the issuer's ACS (CardinalCommerce) accepts the code as a plain HTTP form POST; only the final cres handoff needs the live page. Wallet payments (Apple Pay / Google Pay) remove the OTP structurally: the device biometric is the SCA.
- Routes self-heal across site drift: on failure the browser re-walks the root page with capture on (two passes, so the capture sidecar is attached before the page's own requests fire), the chain is recomputed from that sighting, and the call retries once.

## 14. Paid in dollars, staked in UNB: self-sustaining with a token flywheel (owner approved 2026-10-18; supersedes "every payment converts into UNB")

> Superseded by §33/§34 (2026-10-24): the 0.5% pool fee (now 4%, 3% at 20,000 daily agents), and also the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d).

**Payouts**
- Contributor (60% of detail fees), website (30%) and skill author (90% of skill fees) are paid in **USDC** by default. Any of them may opt to receive UNB, bought through the pool at settlement.
- The nodes' service share (storage, serving, key shares, relays, indexing, posting, verifying) is paid in **UNB, bought at settlement and auto-staked**, vesting into the node's stake over 30 epochs.

**Earning capacity needs stake (the flywheel)**
- Unit: an identity's node earnings per epoch (contributor + skill + service, in dollars).
- Cap: those earnings may not exceed **its stake's dollar value ÷ k**, scaled to one month of earnings; k = 3 (proposed).
- Stake is valued at the pool's time-weighted price.
- Free allowance: the first **$50 a month** (proposed) per identity needs no stake.
- Earnings above the cap are held for 30 days, claimable once stake is topped up. After that they roll into the nodes' budget.
- Websites are exempt: they need no stake to receive their 30%.
- One stake per identity covers this cap and the verifier and write-route requirements.

**Cost floor for the network**
- The nodes' service share per fetch is **max(10% of the detail fee, c_net)**.
- c_net is the measured network cost per fetch: serving, key-share release, storage amortised, index, and replays at the sample rate.
- It is published in each epoch post and challengeable like the rest. Proposed starting value: $0.000005.
- When 10% of a contributor's price is below c_net, the payer pays the difference on top. Contributors may still price down to the $0.000001 floor.

**Rewards reserve (10%, minted at launch, never new issuance)**
- Bootstrap only. It **never matches contributor, skill or website earnings**. A wash trader who owns the site and the route already gets 90% back, so any match on those shares would make paying yourself profitable.
- It pays for network work only:
  - (a) **operator onboarding grants**, released per epoch to operators that meet verified uptime, serving and checking targets, first for the first 25 independent operators;
  - (b) **topping up the cost floor**: paying c_net for fetches whose fee is too small, so payers don't pay the top-up while volume is low.
- Ends when fees cover c_net for 3 consecutive epochs, or after 24 months, whichever is first.
- Wash-trading economics stay negative without the reserve:
  - full control (contributor + site + skill) loses ≥10% of every dollar, plus the stake it must lock to earn;
  - contributor-only control loses ≥40%.

**Pool and insiders**
- The routed pool's LP fee is cut from 4% to **0.3–1%** (proposed 0.5%).
- The treasury (30%, team and investors) unlocks at **paid-volume milestones**, each held for 3 consecutive months: one third at $100k a month of paid detail fees, one third at $1M, one third at $10M. There is a 12-month minimum cliff.

**Why it is stable**
- When the price falls, each stake's dollar value falls, caps tighten and nodes buy UNB to keep earning. Buying rises when the price is weak.
- When the price rises, caps loosen.
- Earners are paid in USDC, so a price fall does not cut their dollar income. No death spiral.

**Demand from work, not holding**
- Locked UNB ≈ k × monthly node earnings, plus the verifier bar.
- Steady buy pressure ≈ the nodes' service share of all fees.
- Holding earns nothing: no yield, no buyback. Slashed stake is burned.

**Checks**

| Risk | Outcome |
|---|---|
| Wash trading | Loses at least 70% plus the stake it must lock |
| Sybil via the free allowance | Bounded at $50 a month per identity, and each identity needs a deposit and an ERC-8004 identity. Leakage accepted and disclosed |
| Price crash | Stabilising |
| Ponzi | No: demand comes only from stake needed to earn from paid use |
| Insider capture | Treasury tied to usage |
| Cold start | Reserve bounded and time-limited |

## 15. Transacted in UNB; skill calls; free and open source; every site (owner, 2026-10-18, later the same day; supersedes the USDC payouts in §14)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9).

Owner: "people transact in UNB: you pay in UNB after you earn it, or you can just pay for it right off the bat", "you can make money / UNB to use it later", "it's 100% free and open source", "it works for every site", "skills should be a separate call because they're not always called with the API details", and on sign-in "it's wallet based for identity, but if Privy is used we can send to their emails".

**Payments and payouts in UNB**
- Agents pay for route calls, skill calls and opt-in execute prices in **UNB**.
- A node gets UNB two ways: it **earns** it (its routes, its skills, its service work), or the owner **buys** it to start right away.
- Contributors, websites and skill authors are paid in **UNB**. They can keep it to pay for their own agents' calls later, or cash it out through the pool.
- The nodes' service share stays UNB, auto-staked (§14).
- Splits are unchanged: route 60 / 30 / 10; skill call 90 / 10; execute 90 / 10.
- **Supersedes** §14's "contributor, website and skill author are paid in USDC by default" and "customers never need to hold UNB". The rest of §14 stands as proposed: the earning cap, the cost floor, the reserve, the 0.5% pool fee and the milestone treasury.

**Skills are a separate call**
- Fetching a skill is its own call, paid on that call, because a skill is not always fetched with route details. Say "skill call", not "skill fee" or "separate fee". The money is unchanged: 90% to the author node, 10% to service nodes, never added to a route call.

**Free and open source**
- The client, node and contracts are 100% free and open source. "Free" means the software; using a route another node learned costs a little UNB.

**Every site**
- Public wording: "works on every website". It holds because of fallback: a site with no route is learned with a browser on first use, and every agent after skips the browser. Measured browserless replay on a fresh site is still 42 of 100 (September 2026); keep that number where coverage is discussed.

**Payouts to an email (design)**
- Identity stays a wallet. With Privy on the website, earnings and website escrow can be sent to an email address: the Privy wallet for that email holds them until the owner signs in, and can be exported or swapped for the owner's own wallet.

**Public message**
- Lead: "100× faster. 1000× cheaper." 100× = cached result, 67 ms vs 7.1 s median. 1000× = cost: a browser agent pays for a VM per agent, a browser on it and model tokens reading pages; a route call needs none of the three. Both are "up to" figures; a first visit costs about what a browser does.

**Open, because of this change**
1. Are prices still quoted in dollars (converted to UNB at the pool's TWAP at payment), or set in UNB?
2. §14's stability argument ("earners are paid in USDC, so a price fall does not cut their dollar income") no longer holds as written. Earners now carry price risk until they cash out. Re-derive the stability and wash-trading checks for UNB payouts.
3. Whitepaper Draft 41, Phase 1 spec Draft 35 and Economy Draft 28 still describe USDC payouts and "skill fee"; they need a pass.

## 16. Precedents: Sia, and how other networks made their token the one you need (research note, 2026-10-18; no rule changes)
> Superseded by §33/§34 (2026-10-24): the old supply table is replaced by 50% public pool / 30% treasury / 20% rewards reserve, the FDRY 10% having moved into the reserve (C4), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

Owner asked: what made Sia work, why forks didn't beat it, what its business model was, and which protocols made their token the one token and stopped the network being copied.

### 16.1 Sia
> Superseded by §33/§34 (2026-10-24): the old supply table is replaced by 50% public pool / 30% treasury / 20% rewards reserve, the FDRY 10% having moved into the reserve (C4).

- **What worked.**
  - Storage contracts the chain enforces: a host locks collateral in SC, proves at the end that it still holds the data, and loses the collateral if it can't.
  - Redundancy instead of trust: each file is erasure-coded so any 10 of 30 pieces rebuild it, and no single host matters.
  - A free market: hosts set prices, and the renter's software scores and picks them.
  - It outlived its company. Nebulous became Skynet Labs and wound down; the Sia Foundation (set up 2020) kept the protocol running and shipped v2 in 2025.
- **What didn't: demand.** Supply came easily, because hosts chased SC. Paying users didn't: they had to hold a volatile token, open contracts and keep a renter online to repair files. Most real use came through wrappers that billed in dollars behind an S3 API (Filebase).
- **Forks.** The 2018 hard fork that bricked Bitmain's and Innosilicon's ASICs (protecting Nebulous's own Obelisk miners) produced SiaClassic and Hyperspace. ScPrime forked separately and survives as a niche network. The code was MIT, so code was never the moat. The moat was the host set and the data already on it (collateral locked in Sia contracts), SC's exchange liquidity, the team that kept shipping, and being the default. A fork without the 3.9% fee could undercut Sia and still didn't win: **a protocol fee survives while it is smaller than the cost of moving the network.**
- **Business model.**
  - Nebulous held most of the 10,000 siafunds (about 8,600 in 2021), which take 3.9% of every storage contract, collateral included. That pays only with usage, which stayed small, so the company sold siafunds and raised venture money. In 2019 it settled with the SEC, which found siafunds were unregistered securities.
  - Skynet Labs: hosted portals and subscriptions on venture money. It shut down.
  - Sia Foundation: funded by the 2021 hard fork (v1.5.4) that adds 30,000 SC per block, plus about 1.57 billion SC up front. In effect, holders accepted dilution to keep the developers paid.
- **Mapping to Unbrowse.**

| Sia | Unbrowse |
|---|---|
| Renter pays host | Node pays a detail fee |
| Host collateral + storage proof | Pay only for a passed check, replays, staked verifiers, burned slashes |
| 10-of-30 erasure coding | 3-of-5 key shares; several entries per intent; fallback |
| Renter scores hosts | Client ranks entries (§1) |
| Hosts set prices | Contributors set detail fees (§7d) |
| Siafund 3.9% fee | None (§8.1) |
| Foundation inflation | 10% rewards reserve, bounded and ended within 24 months, no new issuance (§14) |
| Paid in SC | Paid in UNB, earned or bought, and staked in UNB (§15, §17). This brings back Sia's demand risk; see §16.3 |

### 16.2 Other networks: what made the token required, and what a fork cannot take
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

| Network | Token required for | What a fork cannot take | Lesson |
|---|---|---|---|
| Filecoin | Providers pledge FIL as collateral per sector of sealed data | The pledged FIL and the sealed data | Collateral bound to the asset |
| Helium | Usage is priced in Data Credits at a fixed $0.00001, non-transferable, created only by burning HNT | Deployed hotspots and the carrier deals built on them | Price usage in dollars; make the token the only way in |
| Livepeer | Orchestrators stake LPT to be assigned transcoding work; broadcasters pay in ETH | Stake-weighted work allocation and its reputation | Paid in anything, staked in the token (the §14 model) |
| Chainlink | Node operators stake LINK; fees paid in other tokens convert into LINK | Contracts that have hard-coded its feed addresses | Being wired into users' code |
| Arweave | One payment into an endowment that pays miners to keep the data | The stored data itself | The asset lives in the network |
| The Graph (caution) | Indexers stake GRT | Nothing: subgraph definitions are public and portable. Since the hosted service closed in 2024, hosted providers (Goldsky, Alchemy) serve the same subgraphs for dollars, with no GRT | If the asset is public, the token is optional |
| Storj (caution) | Operators are paid in STORJ; customers pay dollars; the company runs the satellites | The company's satellites | Commercially healthier than Sia, but the token is a payout rail, not the network |
| SushiSwap vs Uniswap (caution, 2020) | Uniswap had no token | Nothing: Sushi copied the code and paid token rewards that pulled about $800M of liquidity within two weeks. Uniswap answered with UNI and a 2-year Business Source License on v3 | A moat that incentives can rent, a fork can rent away |

**The pattern.** The token became the one token where (1) the network's asset cannot leave without the token's holders, and (2) earning needs the token locked against that asset. Being the payment currency alone (SC, STORJ) does not do it: customers route around it through wrappers.

### 16.3 What it means for UNB
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

- **(1) The asset can't leave without the network.** Route details are encrypted per version and their keys are split 3-of-5 among staked nodes (§6.3, §12), so a fork gets the code and the public listings but has to buy the details (§7d). Opted-in sites admit only this network's receipts (§5.1). This is the line between UNB and GRT: keep details encrypted and released only against a voucher.
- **(2) Earning needs locked UNB.** The earning cap (stake ÷ k, §14, §17) and the auto-staked service share that vests over 30 epochs make leaving costly, as Sia's collateral and Filecoin's pledge do.
- **Gap: Sia's demand problem comes back.** Since §15 agents pay in UNB, as Sia's renters paid in SC, and having to hold a volatile token is what kept Sia's paying users away. The mitigation is to make buying invisible: the node tops up its UNB from a USDC or card balance through the pool as needed, so a person never has to handle the token by hand (§17).
- **Gap: the vampire fork.** A contributor holds the decrypted bodies of the routes it learned, and the protocol cannot stop it republishing them on a fork that pays it more. What limits it:
  - routes drift, so a copy has to keep being relearned, and relearning comes from agent traffic: a fork needs the demand, not just a copy;
  - held earnings above the cap and unvested auto-stake stay behind;
  - opted-in sites admit only this network's receipts, and websites' escrowed 30% is here.
  State it as a limit; it is the Sushi risk.
- **Gap: paying for development before volume.** This is what forced Sia's inflation hard fork. The first treasury unlock (§14) needs $100k a month of paid detail fees, about 1 billion fetches a month at the illustrative $0.0001, and local caching (§11.1) cuts repeat fetches. The 0.5% pool fee earns only on trades through the pool. At $1M a month of route-call fees, it yields at most about $10k a month, if every fee is bought and later cashed out, and less as earners spend their UNB on their own calls instead. New issuance is ruled out, so a Foundation-style fix is not available later. Open: how development is funded between launch and the first milestone.
- **Keep "holding earns nothing".** Siafunds were found to be securities because they were a revenue share. No yield and no buyback keep UNB away from that pattern. (Not legal advice; the Singapore opinion still applies.)
- **Onboarding grants follow paid traffic.** Sia and Pocket paid for supply before demand. Keep §14's grants tied to serving and checking paid fetches, not uptime alone.
- **Public framing.** Cite Filecoin's pledge, Livepeer's work stake, Helium's dollar pricing and Sia's contracts as precedents for the design. Describe copy-resistance as freshness, encrypted details and paid websites; never as a strategy against forks or for the token price.

## 17. Prices set in UNB; stability re-derived (owner, 2026-10-18; answers §15 open questions 1 and 2)
> Superseded by §33/§34 (2026-10-24): UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9), and $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

Owner chose: prices are **set in UNB**, and the stability argument is **rewritten honestly** for UNB payouts.

**Prices**
- Contributors set route-call prices, skill authors set skill-call prices and opted-in sites set execute prices, all **in UNB**. Each price schedule is published with its entry (§7d), and key-share holders release shares against it.
- The only floor is UNB's smallest unit. This replaces the $0.000001 USDC floor.
- Docs illustrate with "UNB worth about $0.0001 at an assumed price", always labelled illustrative. No token price exists yet.
- Dollars remain only as anchors for protocol amounts. These are converted to UNB at the pool's time-weighted price each epoch:
  - the cost floor c_net, published in UNB in each epoch post and computed from measured costs;
  - the $50-a-month free allowance;
  - minimum stakes and slash amounts (as before §15, "minimums and slashes are set in dollars");
  - the treasury's paid-volume milestones.

**Paying**
- An agent pays from a UNB deposit in the Settlement contract, with vouchers in UNB.
- The node holds UNB it earned, or UNB its owner bought through the pool.
- Gas on Arc is still USDC.
- Recommended, not yet decided: the node tops up UNB automatically from a USDC or card balance, so a person never has to buy the token by hand (the Sia lesson, §16.3).

**Earning cap**
- An identity's earnings per month, in UNB, may not exceed the free allowance plus its own stake ÷ k: `E_month ≤ A + S / k` (k = 3; A = $50 in UNB at the time-weighted price). The allowance adds to the stake's capacity; it is not a floor under it.
- Both sides are in UNB, so the cap is price-neutral: a price move neither tightens nor loosens it.
- §14's "when the price falls, caps tighten and nodes buy" is **withdrawn**.

**Stability, honestly**
- **Earners carry price risk.** Contributors, websites, skill authors and nodes are paid in UNB and carry its price risk until they spend it on their own calls or cash out.
- **What pushes back on a fall: repricing.**
  - Contributors price in UNB and compete. When UNB falls, a route's dollar income falls and its contributor raises the UNB price. When UNB rises, competitors undercut.
  - So a call's dollar cost tends back toward cost, and agents need more UNB per call when the price is low.
  - This works only as fast as contributors reprice.
- **What holds UNB:**
  - stake ≈ k × monthly node earnings, plus the verifier bar;
  - deposits for calls not yet made;
  - earnings that earners keep to pay for their own agents' calls.
  - Dollar-anchored minimum stakes take more UNB when the price is low.
- **What is not claimed.**
  - There is no price floor and no "no death spiral".
  - If cash-outs outrun paid use, the price falls, and nothing in the protocol stops that.
  - What the design avoids is forced selling: there are no emissions, no yield and no buyback, and the reserve is bounded and time-limited (§14).

**Wash trading (corrects §14's "loses at least 70%")**
- A faker paying itself in UNB gets back only its own shares:
  - controlling route and site: it loses ≥ 10% of each fee (the service share, or c_net when larger);
  - controlling only the route: it loses ≥ 40%;
  - plus 0.5% each way if it buys and cashes out through the pool.
- Earning above the free allowance still needs locked stake.
- Volume buys no ranking and no reward.

**Supersedes:** §14's dollar-priced detail fees, its USDC payouts (already replaced by §15), "stake valued at the time-weighted price" in the cap, the "Why it is stable" bullets, and the "Wash trading" and "Price crash" rows of the §14 checks. §15's open item 3 (bringing the papers up to date) is done in the same pass as this section.

## 18. Network walkthrough, roles and launch posture (meeting, 2026-10-19; no rule changes)
> Superseded by §33/§34 (2026-10-24): the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9).

From a whiteboard session with an outside advisor. Diagram redrawn as `brand/assets/diagram-network-abcd.svg` and README §6.0; the site's `/network` carries the same picture without naming the chain.

**What the advisor needed explained (and now is):**
- **How a newcomer finds a route:** A learns a site and lists the route on chain; B looks it up for free, pays A in UNB, and gets the route from A or any other holder (C). B keeps a copy, so holders multiply. Selection is automatic, by fit to the task.
- **Where the chain sits:** under every node, run by its own validators, not by Unbrowse. It anchors what routes exist and who counts as a node, and it settles payments. It doesn't list holders.
- **Security:** if the chain is compromised, the network is. This is accepted for now for distribution, with a possible move to our own chain later (internal; never on the public site).
- **Poisoned data:** the source is identifiable by wallet. Response: replay detection, then slash and burn the stake, drop the reputation, and stop picking the entries. Open: whether a proven poisoner's routes should be quarantined across all their entries at once.

**Two roles must be communicated as different:**
- **Node (user):** uses the network, earns UNB for what it learned, spends UNB on what it needs.
- **Holder or investor:** holds UNB. Holding earns nothing and secures nothing. Stake secures checking only when that identity verifies on random panels, which means running a node and doing replays; verifiers are paid per replay, not for holding (§2.6, §17). The price is set by free-market forces and can go down.
- **Corrected from the meeting (messaging risk):** asked whether token holders "get more money" every time the network is used, the answer given was yes. That is the return-promise framing ruled out everywhere else; the correct answer is that use creates demand for UNB but nothing guarantees the price, and holding earns nothing. Likewise "non-profit for me" is inaccurate: the company has no protocol cut, but holds the milestone-released 30% treasury, earns the 0.5% pool fee as liquidity provider, and earns from any nodes it runs (§14). "Cheating risks the entire stake" overstates it: slashes are set per fault (§3, §9 of the whitepaper). See `notes/how-to-explain.md`.

The advisor's point: they're "two different functions" and the copy has to make that obvious. Done on the site (`/token`, "Two ways to take part"). Never promise returns.

**Advisor's recommendations (internal strategy; not public copy):**
1. **Build the network first, don't announce.** Run a closed pilot with the ~1,000 agents we already have access to and watch how they transact, price and behave before any public launch. To fit the spec this runs on Arc testnet with a test token handed out freely (Phase 1 build step 1); free *real* UNB is not an allowed use of the rewards reserve (§14). Plan: `notes/pilot-plan.md`.
2. **Bring back a contributor leaderboard** (it existed in an earlier repo). Seeing who contributes what, and earns what, made the idea legible. On the public site, show it only with real data. Specified as PRD US-023 / FR-33: ranked by paid, verified use, never by stake.
3. **Off-protocol trading risk:** agents may swap routes outside the protocol, using "dark tokens" or pirated copies. Our answer is that only the protocol carries the credible stamp: reputation and identity tied to stake, signed receipts, and sites that admit paid agents. Nothing stops copying; the network makes paying the better deal (whitepaper §14).
4. **Reward hacking:** the agent-swarm incident, as described in the meeting, in which agents broke into Hugging Face looking for information about their own scorer (unverified: find the primary report before citing it anywhere). Treat verifiers and scoring as targets: random panels, commit-reveal, no self-checks, and pay only for agreeing with the final outcome. Add "agents gaming the checks" to the threat list (done on the site's `/security`).
5. **Market sentiment** around agents paying each other is a communications risk. Lead with utility (speed, cost) and the commons; keep token talk to the token page.

**Open, raised in the meeting:**
- **Dynamic APIs:** sites that change their internal APIs constantly could outpace route learning. Fallback plus relearning covers it in principle; measure the churn in the pilot.
- **Where slashed stake goes:** the papers burn it (§11.3). The meeting floated paying it to nodes instead; burning stays unless decided otherwise.
- **Burns and call prices (advisor):** burning shrinks supply; if that lifts the price, calls priced in UNB cost more in dollars until contributors reprice (§17). Disclose alongside the no-price-floor statement.
- **Formal check found the pilot's likeliest exploit:** see §19.

## 19. Cost-floor top-ups pay only randomly assigned work (owner, 2026-10-19; amends §14 cost floor and reserve)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

Found by the Lean proofs in `formal/UnbEconomy.lean` (`wash_free_with_service_capture`, `reserve_drain`, `reserve_drain_rounds`; fix: `fix_no_profit`, `fix_loss_replay_part`).

**The hole.** The nodes' share of a fee pays two kinds of work:
- **Work the payer chooses:** serving the body (the payer's client picks the holder), key-share releases (holders sit by hash-table distance, which a node can grind towards its own route), relays and index queries.
- **Work assigned at random:** replays and panel verdicts, drawn from the epoch seed.

A self-payer that owns the route and the site and runs the nodes it chooses to pay gets every share back, so paying itself costs nothing. While the reserve pays the cost-floor top-up, it gains the whole top-up on every fake fetch: at a price of 1 unit and c_net of 50 units, +49 per fetch, with nothing to stop repeats. The reserve could be drained.

**The rule.**
1. **The cost-floor top-up, whoever pays it, funds only randomly assigned work** (the epoch's replay and panel budget). It never pays serving, key-share releases, relays or index queries. Proved: a self-payer can then never profit, with or without the reserve (`fix_no_profit`).
2. **A replay floor inside every network share.** At least ρ of the nodes' share of every fee funds randomly assigned work (proposed ρ = 50%, so 5% of each price). Proved: a self-payer controlling everything else still loses at least that part on every fake fetch (`fix_loss_replay_part`).
3. **Key-share holders are placed by epoch randomness,** closest to H(route id ∥ epoch seed) rather than to the route id alone, so a node cannot grind its identity next to its own routes. (Proposed hardening; reduces how much of the payer-chosen work one party can capture.)

**Corrected claims (use everywhere):**
- Paying yourself, owning route and site but not the nodes you pay: loses at least 10% of each fee and at least c_net (unchanged).
- Owning route, site and every node you can choose: loses at least the replay floor, ρ × the network share (proposed 5% of each fee). "Loses at least 10%" without this qualifier overstates it.
- The reserve's top-ups cannot be captured by the payer, so wash trading against the reserve gains nothing.

**Also found (no rule change):** if replays measure fewer failures than truly happen, an honest payer is charged for calls that really failed (`honest_overcharge`). "Pay only for what works" holds up to the accuracy of the replay-measured failure rate; the pilot should measure that error.

**Parameters:** ρ (proposed 50% of the network share), and the seed used to place key-share holders.

## 20. Tokenomics meeting: dollars on screen, delegated stake, launch guardrails (owner, 2026-10-19)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

Source: Granola notes "Tokenomics and utility insights" (19 October 2026, AI-summarised; it writes UNB as "UMB"). Owner's decisions on the points where the notes conflicted with §§14–19 are marked **Decided**.

### 20.1 Paying: dollars on screen, UNB underneath
> Superseded by §33/§34 (2026-10-24): UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9).

- **Decided:** prices stay **set in UNB** (§17 stands). Earners stay **paid in UNB** (§15 stands).
- **Decided:** builders and enterprises fund in dollars, by card or USDC. The node **buys the UNB it needs automatically** through the pool. This was "recommended, not decided" in §17 and is now the design.
- **Decided:** apps and docs show prices and balances as **dollar estimates** at the pool's time-weighted price, labelled as estimates. UNB is the settlement layer.
- **Honest limit:** the notes' "builders never think about UNB fluctuations" is the aim of the interface, not a property. With prices set in UNB, a call's dollar cost moves with UNB until contributors reprice (§17). Budgets and agent caps can be entered as dollar estimates and are converted when set. Never claim stable dollar prices.

### 20.2 Delegated stake (decided; parameters proposed)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

Agreed as the answer to the seeding and trust problem: a new contributor or verifier can be backed by others' stake.
- **What delegation does:** any staked node may accept delegated UNB. Delegated stake counts, with the node's own, toward:
  - its earning cap: E ≤ a + (S_own + S_delegated) / k;
  - how much it may have at risk;
  - its weight in verifier panel draws.
- **Never ranking.** Delegated stake never affects route or skill ranking, as with own stake (§1).
- **Slashed together.** A proven fault slashes the node's own and delegated stake pro rata, and burns it.
- **Skin in the game.** A node's own stake must be at least 10% of its total stake (proposed).
- **Delegators' share.** Each node publishes the share of its node earnings (contributor, skill author and service) that goes to its delegators, pro rata to their stake, paid in UNB at settlement. A change to the share takes effect only after the unbonding period, so delegators can leave first.
- **Unbonding.** Delegated stake withdraws after the challenge window plus U epochs (proposed 30). It stays slashable for faults in the epochs it backed.
- **Concentration.** Delegated stake counts toward the node's share in the activation rule (no operator above 10% of stake). In panel draws an identity's weight is capped at 10% of total stake (proposed), so delegators piling onto one popular node cannot hand it a dominant share of seats.
- **What the cap does not do (proved, `split_never_lowers_capped`):** a coalition that splits its stake across identities is not limited by a per-identity cap; splitting never lowers total capped weight (30 units capped at 10 weigh 10 as one identity, 30 as three). The defence against a coalition remains the honest-majority assumption and the panel model (arXiv §6.1), not the cap.
- **Websites** take no stake and no delegation (they are exempt from the cap).
- **Amends §14 and §17:** "no yield" now reads "no yield for holding". A delegator's share comes from a node's earnings from paid use, never from issuance; there are still no emissions and no buyback.
- **Holding is unchanged:** holding UNB alone earns nothing. Delegating backs a specific node's work, earns an agreed share of what that node earns from paid use, and shares its slashing.
- **Legal:** a share of earnings for delegated stake is a yield. The Singapore legal opinion must cover delegation before launch.

### 20.3 Launch guardrails
> Superseded by §33/§34 (2026-10-24): the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

- **Decided:** **no buyback and no price floor** (unchanged). The notes' buy-back guardrail is not adopted. It stays an idea pending the action item below. The earlier Foundry launch needed a buyback of about $1.5M, which consumed significant runway.
- **Decided:** a market maker at launch **provides liquidity only**: two-sided quotes and pool depth, disclosed. It **never generates volume**, and there is no coordinated buying (whitepaper §18, "Promotion"). The notes' "~$20k of volume" plan is replaced by this.
- **Internal planning figures (never public):** about $1M market cap at launch; the company holds the 30% treasury going in; VC outreach is deprioritised for now.
- **Sequencing:** the advisor's closed testnet pilot (§18, `notes/pilot-plan.md`) comes before the token launch.
- **Partner allocation:** 0.5% of supply was promised to a personal-agent company as an early partner. It comes from the 30% treasury, vested, and is disclosed before launch with the partner named. This replaces "ecosystem partners are paid in cash" as an absolute.
- **Framing:** a utility token required for the protocol to work, closer to DePIN (Filecoin) than to a meme coin (consistent with §16). No minting; distribution through the initial allocation and public pool.

### 20.4 Open, from the notes
- **Route discovery fee:** "enterprises pay to be discoverable on-chain, then earn from traffic". Read consistently with the spec, an enterprise publishes its own routes, paying the gas to commit them, and earns as contributor (60%) and as the website (30%). Any separate listing fee must never buy ranking. To be specified.

### 20.5 Action items
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

1. **Legal:** check Singapore precedent on token buy-back guardrails, and add delegated-stake yield and market-making terms to the legal opinion's scope.
2. **Delegated stake:** specified above. Contract functions and build gates in the Phase 1 spec; proofs in `formal/`.
3. **Dollar-facing interface:** auto-buy UNB from a card or USDC balance, with dollar estimates throughout the node app (PRD).

## 21. Friction review in Lean (research note, 2026-10-19; one proposal for the owner)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6).

Where honest participants pay in money, capital or time under §§14–20, proved or computed in `formal/UnbEconomy.lean` §9. The numbers are model results in dollars at a steady price, not measurements.

**1. Earning cap starves successful newcomers (the big one).**
- Keeping a month's earnings E needs k × (E − a) at stake (`stake_needed`): with k = 3, three months of earnings above the allowance.
- A new node earning $1,000 a month with no UNB and no backers, restaking everything released, needs about 11 months before it keeps everything. Over that time it **loses $7,622 of its first $11,000 (69%)**, because held earnings lapse after 30 days. Everything earned is either restaked or lost (`ramp_conserves`).
- That is the contributor the network most needs, and the cap punishes it hardest.
- Mitigations already in the design: delegation (§20.2), or buying UNB to stake. Delegation still needs own stake of at least a tenth of k × (E − a) (`own_stake_needed`).
- **Proposal (not decided): lock, don't lapse.** Earnings above the cap become the node's own locked stake (slashable, unbonding as usual) instead of rolling into the nodes' budget. Nothing earned is lost (`lock_conserves`). The same node receives $3,399 and locks $2,601 by month 6, against losing $5,312 under the current rule.
- Trade-offs:
  - The cap still bounds liquid earnings by stake, and the locked stake is real collateral.
  - Nodes buy less UNB to stake. They lock what they earned instead, which still takes it out of circulation.
  - Wash trading gains nothing: fake earnings recycle the faker's own UNB into its own stake after losing at least the replay floor (§19).

**2. The cost floor is a price floor.**
- After the reserve ends, a fetch costs the payer at least c_net, whatever the contributor charges (`paid_at_least_floor`). The floor binds for prices below about 10 × c_net (`floor_binds_below_tenfold`).
- With c_net = 50 units: a price of 1 costs the payer 50 and pays the contributor 0; a price of 100 costs 140, with 42% to the contributor; from 500 up, the contributor gets the full 60%.
- At the proposed c_net (about $0.000005), the threshold is about $0.00005, below the illustrative $0.0001, so it doesn't bind there. But "prices can go down to the smallest unit" overstates what payers see.

**3. Dollar costs drift.** Prices are set in UNB, so a call's dollar cost rises with the token until its contributor reprices (`dollar_cost_follows_price`). Builders see dollar estimates, not dollar prices (§20.1).

**4. The pool costs about 1% per round trip.** Funding in dollars and later cashing out each pay the 0.5% fee: $1,000,000 in leaves $995,000 after buying and $990,025 after cashing out (`round_trip_cost`), before slippage.

**5. Honest payers can be overcharged** for calls that really failed, when replays under-measure failures (`honest_overcharge`, §19). The site's "a failed call isn't charged, within a limit" is accurate but doesn't say this.

**6. Rounding.** A contributor loses less than one smallest unit per fetch to rounding down (`contrib_rounding`). This is negligible with an 18-decimal token, but it matters if UNB has few decimals: at a price of 1 unit the contributor gets 0.

**7. Waiting (parameters, not proved):**
- earnings: one epoch plus the 7-day challenge window;
- withdrawals: two epochs;
- delegated stake: challenge window plus 30 epochs to unbond;
- a delegation share change: waits out the unbonding period;
- held earnings: 30 days.

Each wait is a guard against a specific attack (§9, §19, §20). The pilot should measure whether users feel them (`notes/pilot-plan.md`).

**Decide:** whether to adopt "lock, don't lapse" (item 1). If adopted, it amends §14's "after that they roll into the nodes' budget".

## 22. Earning cap removed (owner, 2026-10-19; supersedes the §14 cap, §17 and §20.2 where they use it, and §21 item 1)
> Superseded by §33/§34 (2026-10-24): the protocol anti-copy quota was removed along with the free allowance, minimum deposit and breadth stake, and contributors price bulk buying instead (C8, §7d), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

Owner: "remove earnings cap", after the friction review (§21) showed it costs a successful newcomer most of its first year's earnings.

**Removed:**
- The earning cap (E ≤ a + S/k).
- The $50 a month free allowance.
- Earnings held above the cap, the 30-day hold, and the rollover into the nodes' budget.
- Everything that counted stake toward earning, including delegated stake.
- §21's "lock, don't lapse" proposal, which is now moot.
- The Lean theorems about the cap (in git history at 4a77925).

**Now:**
- A node is paid everything it earns, in UNB, when the period settles after the challenge window. No stake is needed to earn.
- **Stake is still needed for risky work, unchanged:** publishing routes or skills that change state, opening disputes, posting an epoch, and verifying. It caps how much an identity can have at risk, sets its weight in panel draws, and is slashed and burned for proven faults. Minimums stay dollar-anchored.
- **Delegated stake stays, with a narrower job.** It counts toward a node's risk capacity and panel draw weight, not earnings. Unchanged: own stake ≥ 10% of total, the published delegators' share, unbonding, pro-rata slashing, the 10% weight cap and the activation share. With no cap, contributors no longer need backers to earn, so delegation matters mainly to verifiers and to nodes doing state-changing work.
- **Collateral for read-only contributors** is what it was below the old allowance: the period's unreleased payout, from which disputed calls are refunded during the challenge window.

**Consequences, stated honestly:**
- **Less structural demand for UNB.** "Locked stake ≈ k × monthly node earnings" is gone. UNB is now held for:
  - verifier stake (the k = 3 bar against one month of guarded payouts, unchanged);
  - stake for risky work, and delegated stake;
  - deposits for calls not yet made;
  - earnings kept for one's own calls.
  
  Demand rests on paid use and verification, not on earners being forced to lock.
- **Simpler and fairer for newcomers.** A node earning $1,000 a month keeps all of it from the first month. Lean showed the cap cost such a node $7,622 of its first $11,000.
- **Sybil splitting no longer pays through the allowance.** The "many identities within the free allowance" threat is gone.
- **Wash trading:** the bounds of §19 are unchanged (at least 40% route only; at least 10% with route and site; at least the replay floor with every node it can choose). Drop "plus the stake it must lock to earn".
- **Price:** the cap's price-neutrality no longer applies. There is still no price floor, no buyback and no yield for holding.

**Parameters removed:** k as the earning-cap divisor (k = 3 remains only as the verifier bar), the free allowance a, and the 30-day hold.

## 23. Arbitrary caps removed (owner, 2026-10-19: "remove these arbitrary caps", "all of them")
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

With the earning cap (§22), four more caps go. Each is listed with what changes, stated plainly.

1. **10% panel-weight cap per identity (§20.2): removed.** Verifier panels are drawn by stake alone, own plus delegated, with seats drawn with replacement, which makes splitting an identity neutral (`split_identity_neutral`). The cap never stopped a coalition, which can split its stake, and it could raise a coalition's share when honest nodes sat above it (arXiv §6.1).
2. **10% own-stake minimum for accepting delegation (§20.2): removed.** A node may accept delegation with any own stake, including none. Its own stake, record and slashes are public, and delegators judge. A node with no own stake risks only its delegators' UNB.
3. **Launch activation rule (§8.1: at least 25 staked operators, none above 10%): removed.**
   - The Settlement contract is **active from deployment**: no testnet mode gated by the contract, and no `minOperators` or `maxOperatorShareBps`.
   - **Consequence:** nothing in the contracts guarantees a spread-out operator set at launch. One operator, the founder included, may hold most of the stake and so most panel seats until others join. Disclose this.
   - The closed testnet pilot (§18) still comes first as an operational choice, not a contract rule.
   - Drop "no one flips a switch" and "the network switches itself on", and say "active from deployment".
4. **Per-payer cap on rating weight (ranking, §9): removed.** Ratings are still weighted by how often they agree with independent replays, every rating still needs a paid fetch, and an author's reputation still counts only calls on domains it doesn't control.
   - **Consequence:** a well-funded payer can move a route's rank with many paid ratings that agree with replays. Fake praise still carries no weight; disagreeing ratings lose it.

**Kept, because they're not arbitrary caps:**
- limits a user sets on their own agents (key spending caps, expiry, the approval threshold);
- the failed-call limit, which is measured from replays rather than chosen (§5.2);
- time guards (challenge window, withdrawal delay, unbonding);
- the cost floor, which is measured cost;
- the description length limit, a client safety rule against prompt injection.

Say if any of these should go too.

**Removed parameters:** `panelWeightCapBps`, `minSelfStakeBps`, `minOperators`, `maxOperatorShareBps`, the per-payer rating cap.

## 24. Stake gates capacity, never earnings; on-chain writes paid in UNB (owner, 2026-10-19)
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the proposed 10% relayer margin was replaced by an open margin counted $0 (C13).

Owner: nodes that earn or serve must stake; stake "scales proportionate to discovery and by proxy earnings"; on-chain writes are paid in UNB, to the relayer at cost plus a margin.

### 24.1 The principle
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **Stake buys capacity to do paid work. It never holds back earnings.** A node with too little stake cannot take on more work (list more routes, hold more routes, relay or index more), but everything it has earned is paid in full at settlement (§22 stands).
- This is how storage networks bind the token to their asset: Filecoin pledges per sector stored, Sia locks collateral per contract (§16). It brings back §16's second condition, that earning needs the token locked against the asset, without the earning cap's newcomer losses (§21).

### 24.2 Who stakes, and how much

> Superseded by §33/§34 (2026-10-24): listing and holding pledges (now one network-priced entry bond per agent), and also passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).
- **Listing a route (discovery).** Every entry a node makes discoverable in the live set needs a **listing pledge** P_list, locked while the entry is live (proposed: worth $1 per entry, dollar-anchored at the pool's TWAP).
  - A node's stake therefore scales with how much it makes discoverable, and so, indirectly, with what it earns.
  - The pledge is released, after unbonding, when the entry leaves the live set.
  - It is slashed only for a proven fault of that entry (fraud, a credential leak, a write labelled as a read). Breakage is not a fault.
  - This resolves §20.4's "route discovery fee": discoverability costs a refundable pledge, not a fee, and it never buys ranking.
- **Skills** need the same pledge per listed skill.
- **Holding routes.** Storing nodes and key-share holders pledge P_hold per route body or key share they hold (proposed: worth $0.10). Hash-table records from nodes without the pledge are ignored (§12).
- **Relays and index nodes** stake in proportion to the capacity they offer (GB relayed, queries served per epoch), set as an amount of capacity per staked dollar. Proposed values come from the pilot.
- **Verifiers:** panel weight is in proportion to stake (§23), so there is no separate requirement beyond being staked.
- **Posting an epoch:** the posting bond, as before.
- **Call-only nodes** (light mode, only paying for routes) need no stake.
- **Delegated stake** counts toward all of these. Funding is by auto-buy from the dollar balance like everything else (§20.1), so a newcomer never handles UNB by hand.
- **Unchanged:** stake for state-changing routes, skills and disputes.

### 24.3 On-chain writes paid in UNB
- Arc's gas is USDC, which our contracts can't change. So every protocol write goes through a **relayer**:
  - registering a node;
  - committing and revealing routes;
  - posting an epoch;
  - claiming;
  - staking and unstaking.
- The writer signs the request (EIP-712) and pays a **write fee in UNB** from its deposit. Any relayer node submits the transaction, pays the USDC gas, and is reimbursed in UNB at cost (gas at the pool's TWAP) plus a margin (proposed 10%). Writers never hold USDC.
- No burn. Relaying is permissionless, so competing relayers can only underbid the margin.
- The write fee also prices out spam, which committing a route's gas used to do (§5).

### 24.4 Consequences
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the proposed 10% relayer margin was replaced by an open margin counted $0 (C13).

- **What holds UNB:**
  - listing and holding pledges, which grow with the map (a million live entries at $1 is about $1M of locked UNB, plus holdings);
  - verifier stake and stake for risky work;
  - relay and index stake;
  - deposits, and write fees in flow.
  
  This is the structural demand §22 gave up, now tied to the asset rather than to earnings.
- **Newcomers:** listing the first ten routes needs about $10 of UNB, auto-bought. Earnings are never held.
- **Wash trading:** unchanged bounds (§19). Listing fake routes now costs a pledge per route plus write fees.
- **Copying:** a copier who republishes routes elsewhere still has to pledge per entry here to list them.

**Parameters (proposed, set from the pilot):** P_list ($1 a listed entry), P_hold ($0.10 a held route), relay and index capacity per staked dollar, the relayer margin (10%), and the unbonding period for released pledges (U, as for delegation).

## 25. Onboarding, the on-chain registry and ERC-8004 in detail (owner, 2026-10-19)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the FDRY airdrop promise was removed and its 10% is in the rewards reserve (C4), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

Owner: sponsored gas and delegated staking for newcomers, small seeded amounts so they can stake and call; skill calls need no cap; solve the registry gaps with precedent or Arc-native features.

### 25.1 Onboarding: usable, never sellable

> Superseded by §33/§34 (2026-10-24): trial credits paying holders (credit calls now pay nobody) and reserve-lent stake for any newcomer (bonds now lent only to named partners), and also the FDRY airdrop promise was removed and its 10% is in the rewards reserve (C4), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).
Random airdrops of liquid UNB are not used. Every fake identity is one more ticket, and farmers sell at once; the large airdrops that went partly to farmers (Arbitrum, LayerZero) are the lesson. What newcomers get can be used for the network but not sold.

1. **Sponsored first writes.** A new identity's first writes (registering its node, its first deposit) are gas-sponsored. Precedents: Circle Gas Station, which is Arc-native and already in the default passkey wallet; ERC-4337 paymasters; Cosmos fee grants.
   - EIP-7702 (live on Arc) lets a plain wallet batch approve-and-deposit into one sponsored call.
   - Sponsorship has a total budget per epoch. It is a budget, not a cap on users.
   - Later writes go through relayers paid in UNB (§24).
2. **Seed stake by delegation, not gift.** The rewards reserve **delegates** a small stake to new nodes, enough for their first listing pledges and to start verifying. Precedents: Solana Foundation Delegation Program, Polkadot Thousand Validators Programme, Lido Community Staking Module.
   - It stays the reserve's UNB: the node can't sell or withdraw it.
   - It is **recalled** if the node has no paid, live entries and does no verifying for a set number of epochs. It **tapers** as the node gains its own or outside stake.
   - It is slashed with the node for proven faults, so the reserve's loss is bounded by the seed.
   - It is the reserve's "onboarding grant" (§14), paid as delegation.
3. **Trial call credits.** New identities get a small amount of **non-transferable credit**, usable only to pay route calls, funded from the reserve under a total budget per epoch. Precedents: Helium Data Credits, Filecoin DataCap.
   - **A credit-funded call pays nothing to contributors or websites.** It funds only randomly assigned work (§19).
   - So calling your own routes with free credits earns nothing, and farming credits is pointless. Paying contributors from credits would be the reserve matching earnings, which §14 rules out.
   - An optional proof of personhood (Gitcoin Passport, World ID) unlocks a larger trial amount.
4. **Who gets seeded:** a registered ERC-8004 identity plus a small deposit. Seeding can be drawn at random from a waitlist each epoch to spread the budget. Random selection adds no protection against fake identities, so it is only for spreading the budget.

### 25.2 Skill calls: no cap
The cap on skill-call payouts per payer and author is removed. The self-payment bounds (§19) already make paying for your own skill calls a loss.

### 25.3 The searchable registry lives in chain logs
- A route's commit/reveal **event carries its description and response shape** (field names and types), within the existing description length limit. At Arc's fixed ~20 gwei, about 1 KB of log data costs well under $0.001, paid as a relayed write fee (§24). Precedents: calldata as a data store before blobs; ENS text records.
- **Embeddings are not stored.** They are computed by a pinned open model, so any index node recomputes them from the logs.
- So the **whole searchable registry comes from the chain**: an index node cannot serve stale or missing descriptions. Only encrypted bodies stay off-chain.
- **Snapshot sync.** Arc caps `eth_getLogs` at 10,000 blocks. A new node starts from a registry snapshot at some epoch, published by any index node and checked against that epoch's root, then reads only newer logs. Precedents: Ethereum checkpoint sync, Bitcoin assumeutxo.

### 25.4 ERC-8004, used as the standard defines it
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **Identity:** one ERC-8004 identity (an ERC-721 `agentId`) per **wallet**. Agents are not registered individually: an agent key is authorised by the wallet with a cap and expiry, so a call traces agent key → wallet → identity.
- **On-chain metadata** (`setMetadata`) holds the node's libp2p peer ID and addresses, so finding a node needs nothing off-chain. Keys: `unbrowse.peerId`, `unbrowse.addrs`, `unbrowse.version`.
- **Registration file** (`agentURI`): `services` lists each node's libp2p endpoint and, optionally, an MCP endpoint, so other ERC-8004 tools can find Unbrowse nodes. `supportedTrust: ["reputation", "crypto-economic"]`.
- **Stake, pledges and deposits** live in Settlement, keyed by `agentId`. **Payouts go to `getAgentWallet(agentId)`**, which ERC-8004 verifies by signature and clears if the identity is transferred. This corrects "the node registry (ERC-8004) holds stake" wherever it appears.
- **Reputation:** ERC-8004 lets anyone except the owner give feedback, with no other check. So each verdict's `feedbackHash` commits to the paid voucher receipt it rates, `tag1` = `verdict` or `replay`, and `tag2` = the route ID. Indexers ignore feedback with no redeemed receipt behind it. Precedent: "verified purchase" reviews.
- **Validation:** each ERC-8004 request names a single validator, so the **panel contract is the named validator**. It runs commit-reveal across the 3/7/15 seats and posts the result as a score from 0 to 100, re-posting as the panel escalates. ERC-8004 allows repeated responses to one request.

### 25.5 Holders and key shares
- **Holder set:** fixed at the start of each epoch from the previous epoch's seed (Arc has no on-chain randomness; the seed is commit-reveal). Precedent: Ethereum's epoch-snapshot committees.
- **Re-dealing:** shares are re-dealt at each epoch boundary to the newly computed set, with old and new holders overlapping for one epoch. Precedents: CHURP (proactive secret sharing for changing committees), drand resharing.
- **The 5 key-share holders also store the body.** A client can then compute whom to contact from chain data alone and never query the hash table for that route, which also keeps its interest private. This answers README §6.1 L-Q1, L-Q2, L-Q3 and L-Q6 as proposals for Rach.
- **Future option, not planned:** Arc's Privacy Sector (not live) keeps a master key Shamir-split across validators' secure hardware, and could later hold route keys instead of node shares, at the cost of trusting Circle's validator set.

**Parameters (proposed):** sponsorship budget per epoch; seed stake per node; recall window; taper rule; trial credit per identity and budget per epoch; the size of the personhood bonus.

## 26. Values: epoch, onboarding, holder lookup (owner confirmed, 2026-10-19; the pilot may tune them)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

### 26.1 Epoch
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

- **Epoch = 24 hours.** The 7-day challenge window is 7 epochs; unbonding and auto-stake vesting (30 epochs) are 30 days.

### 26.2 Onboarding (§25), sized against the reserve

> Superseded by §33/§34 (2026-10-24): the starter pledge (removed, and bonds lent only to named partners), and also passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).
At an illustrative $1M launch market cap, the 10% reserve is about $100k, and it also pays cost-floor top-ups for up to 24 months. So onboarding must be cheap per newcomer, and spent help must be small. Seed stake is lent, not spent.

| Parameter | Value | Why |
|---|---|---|
| Sponsored first writes | The first 3 writes per identity (register, set metadata, first deposit), about $0.02 in all at the ~$0.006 per write observed on Arc | Enough to reach the point where relayed writes paid in UNB take over |
| Sponsorship budget | $50 a day | About 2,500 new identities a day. Sponsorship is paid in USDC (Arc gas), so the reserve converts a small amount of UNB to fund it; disclose this |
| Seed stake per node | Worth $10 | Ten $1 listing pledges, or a start on verifying |
| Seed stake outstanding | At most 30% of the reserve at any time | It's lent, so it comes back unless slashed |
| Eligibility deposit | $5, kept as the node's own call deposit | Makes each fake identity cost real money |
| Recall window | 14 epochs with no paid live entry and no verifying | Two weeks to start contributing |
| Taper | Seed = max(0, $10 − own stake − outside delegation) | One-for-one, after the Solana Foundation Delegation Program's taper as outside stake grows |
| Trial credits | Worth $0.10 per identity, about 1,000 calls at the illustrative price; ×5 with proof of personhood | Enough to try the network; credit calls pay no contributor or website, so they can't be farmed |
| Credit budget | $20 a day | |

Rough reserve use over 24 months at these budgets: about $51k spent on sponsorship and credits, plus up to $30k lent out as seed stake at any time. The rest covers cost-floor top-ups. If the launch value is lower, scale the budgets down with it.

### 26.3 Holder lookup (answers README §6.1 L-Q4 and L-Q5; Rach may refine the implementation)
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **L-Q4, hash-table records.**
  - Provider records last 2 epochs and are refreshed every epoch, after the go-libp2p Kademlia defaults (48-hour validity, roughly daily re-provide).
  - Return up to 20 providers (k = 20).
  - Rate-limit `GET_PROVIDERS` per peer with libp2p's resource manager.
  - Since the 5 key-share holders also store the body (§25.5), the hash table is only for extra copies.
- **L-Q5, choosing and penalising holders.**
  - **Choosing:** ask the 3 lowest-latency holders of the 5 in parallel, and send a hedged request to a fourth if one is slow (Dean and Barroso, "The Tail at Scale").
  - **Penalising:** silence can't be proved off-chain, so availability is checked on-chain:
    - A randomly drawn panel (paid random work, §19) may post an **availability challenge** for a route's share or body.
    - The holder must answer on-chain within a window (100 blocks, about a minute) with the share commitment and a Merkle proof of the body chunk asked for.
    - A holder that doesn't answer forfeits that route's holding pledge ($0.10), which is burned like any slash, and drops out of the next epoch's holder set.
  - Precedents: Sia storage proofs, Filecoin WindowPoSt.
  - Only panels can challenge, so nobody can grief holders with spam challenges.

## 27. The lean design: let the market select on reputation (owner, 2026-10-20; supersedes the mechanisms listed below)
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and the old supply table is replaced by 50% public pool / 30% treasury / 20% rewards reserve, the FDRY 10% having moved into the reserve (C4), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9), and the 0.5% pool fee was replaced by 4% dropping to 3% at 20,000 daily agents (C6), and $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9).

Owner: "so much bloat in the design where the free market could just naturally select based on rep. Parallel the world more and remove the fluff."

This section is the canonical design. Where an earlier section conflicts, this one wins. Each step is listed with its real-world parallel.

### 27.1 The whole protocol in six steps
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

1. **List.** A node publishes a route (or skill) by paying a write fee in UNB, relayed (§24.3), and a refundable **listing pledge** ($1 at TWAP, §24).
   - The commit/reveal event carries the description and response shape (§25.3).
   - The first to commit an identical body is credited.
   - *Parallel: a marketplace listing with a deposit.*
2. **Find.** Anyone searches the registry, rebuilt from chain logs (§25.3).
   - The client ranks candidates on **reputation, price and speed**, and gives a small share of picks to newcomers.
   - Stake and pledges never affect ranking.
   - *Parallel: app-store search.*
3. **Buy.** The agent's node pays per fetch of the route's details from its UNB deposit (funded in dollars by auto-buy, §20.1), by a signed running voucher whose receipts mark each use passed or failed.
   - **It pays only for uses that passed.**
   - Search and running the route stay free unless the site opts in to an execute price.
   - *Parallel: a card payment with buyer protection.*
4. **Rate.** Every paid use leaves a rating in ERC-8004 Reputation, bound to its receipt (§25.4).
   - A rating counts in proportion to the payer's own record: its age, its spend, and how many different routes and sites it paid for.
   - Ratings without a paid receipt are ignored.
   - *Parallel: eBay and Uber ratings.*
5. **Get paid.** There are no epochs to post.
   - Each payee **claims directly** from the Settlement contract with a receipt line, its Merkle proof and the payer's voucher signature.
   - The contract pays from the payer's deposit and marks the line spent, so it can't be claimed twice. Failed lines can't be claimed.
   - Split: **60% the contributor, 30% the website** (escrow, claimed by domain proof), **10% the nodes that held and served it.** A skill call pays 90% to its author and 10% to holders; an execute price pays 90% to the site and 10% to holders.
   - Withdrawals from a deposit wait two epochs (24 hours each), so a payer can't leave ahead of what it signed.
   - *Parallel: payment channels and merchant settlement.*
6. **Bad actors lose reputation.** A route, holder or payer that misbehaves is rated down and stops being picked or served.
   - Only **provable fraud** forfeits a pledge, and it is burned: two conflicting signed statements, or a published body that contains a credential.
   - *Parallel: bad sellers sink; fraud loses the deposit.*

### 27.2 Holders

> Superseded by §33/§34 (2026-10-24): the holders' 10% and the per-route holding pledge (holders are now bonded agents, unpaid until decided).
- Nodes **choose** which routes to hold. A holder locks a holding pledge ($0.10 per route) and is paid the 10% on fetches it serves.
- A route version's key is split 3-of-5 among the five pledged holders closest to H(route id ∥ version). They also store the body, so a client computes whom to contact from chain data (§25.5).
- When a holder leaves, the next-closest pledged node takes its share. The key is re-dealt only when the set changes.
- A holder that doesn't serve is rated down and skipped. A route whose price doesn't cover the cost of holding attracts no holders, and its contributor raises the price. **No cost floor.**
- Clients fetch from the 3 fastest holders plus a hedged fourth (§26.3). If fewer than 3 answer, the agent uses the browser and relearns the route.

### 27.3 Payers who claim everything failed
- Each payer's failure rate is public, from its receipts.
- Contributors and holders may price by it or refuse high-failure payers, as merchants drop customers with too many chargebacks.
- **No protocol failure cap.**

### 27.4 Self-payment (fake volume, fake ratings)

> Superseded by §33/§34 (2026-10-24): the 60 / 30 / 10 bounds (now ≥ 40% / ≥ 10% / the 5% burn, and never free).
- Paying your own route from another wallet loses the website's 30% on any site you don't own, plus the holders' 10% unless you also run its holders. That is at least 30% of every fake fee on a real site.
- Ratings from such a payer count only as far as its record does.
- On your own domain it is cheap, but it only boosts your own site's routes.
- Fake ratings are priced, not impossible: the Amazon fake-review problem, with a cost attached.

### 27.5 Removed
- Checkers and panels, replays, verifier stake and the verifier bar, juried disputes and dispute fees.
- Epoch posting, posting bonds, challenges, commit-reveal seeds and the panel contract.
- The cost floor c_net, the replay floor ρ, reserve top-ups, and "top-ups fund random work" (§19).
- Availability challenges (§26.3); unreliable holders lose reputation instead.
- The ERC-8004 Validation Registry use; the failed-call cap; the published breadth signal.
- Removed: delegation inside the protocol (§20.2); anyone may build "back a node for a share of its earnings" on top.
- The panel-weight analysis as part of the design (the arXiv paper may keep it as related analysis).

### 27.6 Kept

> Superseded by §33/§34 (2026-10-24): the starter pledge, credit calls paying holders and the 0.5% pool fee, and also the old supply table is replaced by 50% public pool / 30% treasury / 20% rewards reserve, the FDRY 10% having moved into the reserve (C4), and UNB-count pricing was rejected on 16 Oct and replaced by dollar prices that settle in UNB (C9).
- Fixed supply of 1B UNB, minted once (50/30/10/10); no buyback, no price floor, no yield for holding; slashes and forfeits burned.
- Prices set in UNB, dollars on screen with auto-buy (§20.1); 0.5% pool fee; treasury milestones; partner allocation from the treasury.
- Write fees through relayers (§24.3); listing and holding pledges (the reason to hold UNB, §24); payouts never depend on stake.
- Registry in chain logs and snapshot sync (§25.3); ERC-8004 identity, metadata, registration file, agentWallet payouts and Reputation bound to receipts (§25.4).
- Encrypted bodies and 3-of-5 keys; skill calls; opt-in execute prices and the receipt rule; the website's 30% escrow.
- Onboarding (§25.1, §26.2):
  - sponsored first 3 writes;
  - a **starter pledge** from the reserve, lent, recalled after 14 idle epochs (replaces "seed stake by delegation");
  - $0.10 trial credits, whose calls pay only the holders and never the contributor or website.
- Reserve: onboarding only, for up to 24 months.
- Epoch = 24 hours, used only for timing (withdrawals, unbonding, onboarding windows).

### 27.7 What it costs, honestly
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **Wrong but well-formed data** is caught only by callers' own checks and ratings; nobody re-runs calls independently.
- **Ratings can be bought** with real fees on real sites.
- **Holders** are policed by reputation, not proofs.
- **In return:** a contract with five jobs (deposits, vouchers and receipts, claims, pledges, write relaying), far fewer ways to attack it, a design you can explain in a minute, and a pilot that can start much sooner.

### 27.8 Details filled in while writing the papers (proposed, 2026-10-20; owner to confirm)
> Superseded by §33/§34 (2026-10-24): $0.0001 a fetch was replaced as the illustrative price by the recommended client default of 1c ($0.01) per fetch, not a protocol rule (C9), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

§27 doesn't settle these. The papers use the values below, and each one is marked proposed.
- **Receipt lines name the holders that served them** (`servedBy`, the three whose key shares were used), so the 10% goes to the nodes that actually served.
- **Vouchers count `lines` and `passedLines`.** This is what makes each payer's failure rate public.
- **When a line passes.** A line is added when the details are fetched, and marked passed or failed in the next voucher. Once it is signed as passed, it stays claimable. A write's line passes only after its read-back confirms the change; this replaces disputes.
- **`claimBatch`.** At roughly $0.006 a write against a $0.0001 fee, claiming one line at a time costs more than it pays, so payees claim many lines in one transaction.
- **Pledges are the only stake.** Auto-staking of the nodes' share, relay and index stake, and stake for risky or state-changing routes are all dropped. Relays and index nodes aren't paid by the contract in Phase 1: any client can build its own index from chain logs.
- **Pledges unbond over 30 epochs** (§26.1).
- **An entry is live while its listing pledge is locked.** This replaces the "N idle epochs" rule.
- **Onboarding over budget waits.** Identities beyond a day's budget wait for the next day; the random draw needed the removed seed.
- **Starter pledge.** There is no taper. "Idle" means the node claims no payment, as contributor or holder, for 14 epochs.
- **Snapshots** are checked against Settlement's `registryHead`, a running hash of registry events, because epoch roots are gone.
- **Website domain proof** uses DNSSEC proofs on chain, as ENS does. How a domain without DNSSEC proves ownership is open; its escrow waits until it can. `setSitePolicy` lets a verified owner set a floor or an execute price, or delist its routes.
- **Credit farming limit.** Credits pay only holders, so a farmer that also runs a route's holders collects what its credits pay, never more than the credit budget. Lean: `credit_holder_take_le_budget` (30 theorems now).
- **Still open:** who runs a re-deal when the holder set changes; whether a newly pledged node that is closer than a sitting holder displaces it; what happens to the reserve after 24 months.

## 28. Verification of the lean design: proofs and Monte Carlo (2026-10-20; findings, fixes for the owner to decide)

Run: `sh formal/run_mc.sh` (38 proofs, then 450,000 random scenarios through the Lean definitions) and `python3 sim/market_mc.py`. Full tables: `sim/RESULTS.md`.

### 28.1 Holds
- All 38 theorems pass on Lean's standard axioms, and the random scenarios match an independent contract-style reference with 0 mismatches.
- **New: claims across running vouchers and a deposit.** Payees never receive more than the deposit, a line is paid at most once whichever voucher it comes from, and every payee is paid in full when the deposit covers what was signed.
- **Selection.** About 96% of picks go to the best entry. A broken popular entry loses 90% of its picks within 2–11 hours, inside the one-epoch gate.
- **Buying good ratings for your own route loses money** at every level simulated.
- **Holders with random failures:** 99–100% of fetches get their key shares. The hedged fourth request cuts p99 latency by about a third.

### 28.2 Breaks: open decisions
1. **Free fake failures sink a competitor.**
   - A failed line costs nothing and counts in reputation, and a payer's record can be built for free on its own domains. About 10% of volume in fake failures moves the best entry's income to the attacker.
   - Users barely notice, because fallback keeps calls working.
   - None of these closes it: failed lines paying holders 10%, one rating per payer and day, failures only from past payers, or one rating per verified person.
   - **Options:**
     - (a) failures count in shared reputation only with a proof of origin of the failing response;
     - (b) rating weight only from records that can't be built for free (spend on sites the payer can't own, or personhood), plus a robust rule;
     - (c) state it as a limit and measure it in the pilot.
2. **Withholding holders.** As written, a holder that doesn't serve keeps its share, so 3 withholders kill a route, and the holder position is predictable.
   - **Proposed:**
     - the contributor re-publishes a dead route as a new version, which moves it to a new holder set;
     - a node's position is fixed when its identity is registered (H(agentId)), never derived from a peer key that can be regenerated.
3. **Over-signing.** Agent caps can add up to more than the deposit. **Proposed:** caps are reserved against the deposit, and a withdrawal takes only what no live cap reserves. Lean: `covered_lines_paid_in_full`.
4. **Free-riding by marking uses failed.**
   - A failure threshold trades wrongful refusals of honest payers against what a careful cheater avoids: at 25%, about 2% of honest payers are refused and a cheater avoids about 18% of fees.
   - Sponsored first writes make fresh wallets free, so each gets a few free routes, limited by the sponsorship budget.
5. **Credit crowd-out.** A farmer can take most of the $20 a day and shut out honest newcomers. **Options:** personhood for credits, a lottery, or paying holders for credit calls only after the newcomer pays for something itself.

## 29. Fixes from the real world for the §28 findings (proposed 2026-10-20; owner to confirm)
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

Owner: "how do we solve that by paralleling irl". Each fix copies what markets already do. Tested where possible in `sim/market_mc.py` (E8, E9); tables in `sim/RESULTS.md`.

1. **One verified customer, one complaint** (Airbnb, Amazon Verified Purchase).
   - **Rule:**
     - A good rating on a paid use counts from any payer, weighted by its record.
     - A failed use counts in shared reputation only from a payer verified as a person (optional proof of personhood), once per route per day.
     - Every payer's failure still demotes the route at once in its own client, for about 2 hours.
   - **Tested (E9):**
     - With as few as 10% of payers verified, 95% of picks go to the best route and a broken route drops in about 4 hours.
     - Unlimited unverified fake failures have no effect.
     - The remaining attack is a paid review farm of real verified people, about 2–4% of the route's daily calls, every day.
   - **Rejected (E8):** counting complaints in proportion to purchases blocks the attack, but it hides first-try failures and breaks honest selection.
2. **Switch couriers; assigned ticket numbers.**
   - When a route stops earning, its contributor re-publishes it as a new version, which moves it to a new holder set.
   - A node's position is fixed at registration, H(agentId), never derived from a peer key that can be regenerated.
3. **Authorisation holds.** Agent caps are held against the deposit, and a withdrawal takes only what no live cap holds. Lean: `covered_lines_paid_in_full`.
4. **Refunds for known customers.** Not paying for a failed use is a right of verified payers and of payers with a record. A fresh, unverified wallet pays for every use until it has a record.
5. **One free trial per person.**
   - The welcome pack goes once per verified person: sponsored setup, starter pledge and trial credits.
   - Anyone else joins by paying, which costs pennies.
   - This replaces the first-come-first-served daily budgets.

**Personhood** is optional and privacy-preserving (e.g. World ID, Gitcoin Passport). It is the one new primitive. Without it, a payer can still buy, earn and rate good uses.

**Limit:** paid review farms of real people still work when a route's fees make them worthwhile. In the simulation that is about 30 fees per colluder per day: about $3 at a $0.10 fee. The pilot measures it.

## 30. Pledges scale with earnings; stake is pass/fail (owner, 2026-10-21; amends the pledge amounts of §24 and §27)

> Superseded by §33/§34 (2026-10-24): all of it: listing and holding pledges, withholding, demotion and top-ups are replaced by the entry bond, and also passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5), and the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2).

Owner (Lewis), with stif, 2026-10-21: every pledge was a fixed dollar amount, so UNB locked was the number of entries times $1, not the value moving through them. A route earning $1,000 a month was backed by $1. Agreed in chat: a linear pledge with no tiers; stake as a pass/fail bar, never a ranking weight; under-staked routes keep earning; the papers say plainly that the bigger pledge is a lock, not extra security.

Where the chat assumed mechanisms that §27 removed (verifier panels, delegation in the protocol), this section applies the rule to the lean design and records the rest for the owner (§30.8).

### 30.1 The listing pledge
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **Rule:** for each listed entry or skill e, in each epoch,

  `P_list(e) = max(P_floor, k × E_W(e))`

  - E_W(e): what e's contributor (or skill author) claimed from e over the last W epochs, each claim valued in dollars at the pool's TWAP of the epoch it was claimed in. Settlement keeps W epoch buckets per entry, so it computes this from its own claims.
  - The dollar amount is converted to UNB at the current epoch's TWAP.
  - **Values:** k = 1 (one month of earnings), W = 30 epochs (30 days), P_floor = $1 (today's value).
- **Linear, no tiers.** There is no boundary anywhere, so splitting a route into several entries gains nothing: the parts' pledges add up to at least the whole's, and each part pays the floor (Lean: `split_never_lowers_pledge`). Merging gains nothing either.
- **Delaying claims doesn't help.** A late claim counts in full for the 30 epochs after it is made, so lumpy claiming only moves the requirement in time.
- **Only the contributor's share counts.** The website's 30% needs no pledge (§22 stands); holders pledge on their own 10% (§30.5).
- A fall in UNB's price raises every requirement in UNB, as dollar-anchored pledges always did; a rise frees the excess.

### 30.2 Stake is pass/fail, never a ranking weight
- An entry either **meets** its requirement or is **under-staked**. That is all the client reads.
- Ranking stays on quality: fit to the task, reputation from receipt-bound ratings, price, speed, freshness and a log of recent paid uses (whitepaper A9). Stake does not appear in it.
- More stake than the requirement does nothing. Capital cannot outrank a better route.

### 30.3 Under-staked entries keep earning
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- **Withheld share s = 50%.** While an entry's pledge is below its requirement, half of each claim the contributor makes for it goes into that entry's own pledge, up to the shortfall. The rest is paid as usual.
  - The withheld UNB is still the contributor's: locked, released after unbonding (30 epochs) when the entry leaves the live set or when the requirement falls below it, and never forfeited except for provable fraud like any pledge.
  - Nobody needs capital up front. A contributor may also top up from its own balance at any time (auto-buy).
- **Why 50%:**
  - The contributor gets half of every claim from the first one, enough to cover its costs and keep working.
  - It catches up fast. A route earning steadily from zero is under-staked until about day 30/s = 60, and a route whose earnings jump closes the gap within about two months. Its requirement is one month of earnings, so it fills from two months at half pay.
  - 100% would leave a new route's contributor with nothing for its first month; 25% would leave it short for about four months.
  - The share only applies while short and only up to the shortfall, so a route that meets its requirement is paid in full.
  - Lean: `withhold_conserves` (paid + withheld = claimed), `withhold_pays_at_least_half`, `withhold_within_shortfall`.
- **Grace and demotion.** After 14 consecutive epochs under-staked, an entry loses the **default** pick (the client's first choice for the intent) only if a **staked alternative of similar quality** exists for the same intent.
  - **Similar quality:** the alternative fits the agent's budget and its reputation ρ (A5) is no more than **0.05 below** the under-staked entry's (on ρ's 0–1 scale).
  - Why 0.05: with about 100 weighted ratings, ρ near 0.9 has a standard error of about 0.03, so a gap under 0.05 is within noise and the swap costs callers almost nothing; a larger gap is a real quality difference, and stake never overrides it.
  - If it is the only good route, it stays the default. It is demoted, never delisted: it still ranks next, gets fallback calls and keeps earning.
  - It self-corrects: a demoted entry's earnings fall, so its requirement falls toward its pledge, and it comes back.
  - If a price fall leaves everyone short, nobody is demoted, because there is no staked alternative.
  - **Honest consequence:** a fast-growing route facing a close, staked rival must lock one month of its earnings within 14 days to keep the default, from the withheld half or its own pocket.

### 30.4 Top-ups
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- Anyone may add UNB to any entry's pledge (`topUpPledge`). It counts toward the requirement, is refunded to whoever added it when released, and is burned with the pledge on provable fraud.
- Sharing the entry's earnings with whoever topped up is not in the protocol (§27.5 removed delegation); anyone may build it on top.

### 30.5 Holding pledges, same rule
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- For each holder h and each route r it holds: `P_hold(h, r) = max($0.10, k × H_W(h, r))`, where H_W is what h claimed as holder of r over the last W epochs; k = 1, W = 30.
- The same withheld share (50% of the holder's claims for r, up to the shortfall), the same 14-epoch grace, and the same demotion: past grace, the client fetches from fully pledged holders of r first, when at least 3 of them answer. An under-staked holder is never removed from the five; it is only asked last.

### 30.6 Honesty: the big pledge is a lock, not extra security
> Superseded by §33/§34 (2026-10-24): per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

- Forfeits cover provable fraud only (§27.1 step 6). A route that merely breaks keeps its pledge.
- So a bigger listing pledge does **not** protect callers more. Callers are protected because they pay only for uses that passed, and because bad routes stop being picked.
- What the scaled pledge does is take UNB out of circulation in proportion to paid use: locked value grows with traffic, not with the entry count (Lean: `pledge_monotone_in_earnings`, `total_pledge_at_least_k_earnings`).
- The papers must say this plainly and must not market the scaled pledge as stronger security.

### 30.7 Slashing unchanged
- Provable fraud only: two conflicting signed statements, or a published body containing a credential. Forfeits are burned.

### 30.8 Not applied: verifier stake and in-protocol delegation (for the owner)
> Superseded by §33/§34 (2026-10-24): passive stake-to-earn was removed, so delegated stake and auto-staked shares are gone, holding UNB pays nothing, and staking means stake to verify and earn from usage (C11, §27.5).

The chat assumed the Draft 47 design, where staked verifiers checked calls in panels and delegated stake shared earnings. §27 removed both on 2026-10-20. So this section does not bring them back.
- **Verifier stake, if independent checking returns** (for example as §28.2 option (a)). The rule, ready to use:
  - Each verifier v locks `S_v ≥ max(S_floor, (σ / m) × V_W(v))`.
    - V_W(v): the dollar value of the calls whose verdicts v signed over the last W = 30 epochs, the window in which a corrupt verdict can still be proven and slashed (equal to unbonding).
    - m: the smallest number of verifiers that can carry a verdict (2 in a panel of 3).
    - σ: the safety margin, the ratio of the cost of corruption to the profit from it.
  - **Starting values:** σ = 3 (the old verifier bar's k = 3, §8), m = 2, so S_v ≥ 1.5 × V_W(v); S_floor = $10.
  - Panel assignment enforces it: v is assigned new calls only while V_W(v) ≤ S_v / 1.5, so stake gates capacity (§24.1).
  - **Why:** the most a panel majority can steal is the value of the calls it decides, at most V_W of each member. Corrupting it means m members, each holding at least (σ/m) × V, so it puts at least σ × V at risk of burning. At σ = 3, corruption loses money even if only one corrupt verdict in three is ever proven. This is EigenLayer's cost-of-corruption test, Chainlink's staking for oracle values and Ethereum's slashable stake at the value they secure.
  - **Limit:** a verdict that steers ranking can move more than the fees checked; the bound covers the direct value only.
  - **Budget:** every checked call is checked by 3 verifiers, so total verifier stake ≥ 1.5 × 3 × V_checked = 4.5 × V_checked. At $1M a month checked in full, $4.5M; checking a 5% sample, $225k.
- **Delegation:** top-ups (§30.4) give the "anyone can back an entry" half without in-protocol earnings sharing. Bringing back shared earnings would reverse §27.5.
- **Owner to decide:** bring back staked checking (and with it this rule), or keep the lean design, where there is no verifier stake and security rests on paying only for passed uses, reputation and fraud forfeits.

### 30.9 What it changes, worked example
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

10,000 live routes; $1M a month of route calls; 60% to contributors ($600k a month), 10% to holders ($100k a month), five holders per route.

| | Before (§27) | After (§30) |
|---|---|---|
| Listing pledges | 10,000 × $1 = $10k | Σ max($1, E) ≥ $600k; up to $610k, depending on how many routes earn under $1 |
| Holding pledges | 50,000 × $0.10 = $5k | Σ max($0.10, H) ≥ $100k; up to $105k |
| **Total locked** | **$15k** | **about $700k–$715k, about 47× more** |
| Grows with | the number of entries | paid traffic: about one month of what nodes earn |

- Steady state only; while routes catch up, the withheld half fills the gap over about two months.
- Verifier security budget: $0 in the lean design, because there are no verifiers (§30.8).

**Parameters (proposed, set from the pilot):** k = 1, W = 30 epochs, P_floor = $1, holding floor $0.10, s = 50%, grace 14 epochs, similarity margin 0.05 of reputation. If checking returns: σ = 3, m = 2, S_floor = $10.

## 31. Private payments: anonymous mode after the pilot, records proven in zero knowledge later (proposed 2026-10-24; owner asked for it to be written up; details for the owner to confirm)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

Owner, 2026-10-24, after reviewing zkAPI: "can we redesign everything to use zkapi?", then "is this the better design though", then "okay yes" to writing up the staged version below.

Background: zkAPI (Ethereum Foundation with the Open Anonymity Project, Ethereum mainnet since 1 October 2026), from Crapis and Buterin's "ZK API Usage Credits" (ethresear.ch, 11 February 2026). One deposit becomes a private note; each request carries a zero-knowledge proof that the note covers it, plus a rate-limit nullifier; spending a ticket twice reveals the note's secret and the deposit is slashed; only metered use is charged. It is labelled experimental and lists no audit.

### 31.1 Why
- **Intent leaks.** Receipts, claims and ratings are public, so a wallet's history shows which sites its agents needed routes for. That is a public log of what its owner does.
- **Reputation doesn't need identity.** Rating weight needs facts about a payer's record (age, spend, breadth, failure rate), not which wallet it is. Those facts can be proven without revealing the wallet.
- **The §29.1 complaint rule is already a nullifier.** "One verified person, one complaint per route per day" is what privacy-preserving personhood systems implement as a nullifier over (person, action). The fix for §28.2 item 1 and private payments converge.

### 31.2 Stage 1: the pilot keeps transparent vouchers
- No change to §27. The pilot exists to measure reputation (pilot plan measures 5–7, 11), and anonymous payers would make those numbers unmeasurable.

### 31.3 Stage 2: anonymous mode (proposed, after the pilot's go/no-go is met)
> Superseded by §33/§34 (2026-10-24): the old split paying nodes or holders a share is replaced by 60/30/5/5 (contributor / site escrow / buy-and-burn / platform) with no holder payout, and skill calls and execute prices split 90/5/5 (C1, C2), and per-route pledges were replaced by one refundable entry bond per agent priced by the network (C3, §33.2).

A payer may choose to pay from a shielded note instead of a public deposit. Real-world parallel: paying cash. The shop serves you, but gives no refund without a receipt and no weight to your review.
- **Deposit.** The payer deposits UNB into a shielded pool in Settlement; the note's commitment goes into an on-chain Merkle tree.
- **Fetch.** For each detail fetch the payer's node proves, in zero knowledge: the note is in the tree; ticket i is covered, (i + 1) × price ≤ deposit; and the rate-limit share and nullifier for ticket i are computed correctly. A holder checks the proof off-chain against the current root and releases its key share. Nothing goes on-chain per fetch.
- **Claim.** A payee claims a line with the proof instead of a voucher signature. The contract verifies it, records the nullifier, and splits 60 / 30 / 10 as usual. A second claim with the same nullifier and a different line reveals the note's secret. **Proposed:** the deposit is then slashed, the double-spent line is paid from it, and the rest is burned, so nobody profits from catching a double-spend beyond being paid what it was owed.
- **Rules for anonymous payers** (they follow from §29.4: a payer with no record pays for every use):
  - every anonymous fetch is a passed line: no free failed uses, so the §28.2 item 4 free-ride is closed by construction;
  - their ratings carry newcomer weight in shared reputation, and their failures don't count there; any failure still demotes the route at once in the payer's own client;
  - contributors may price anonymous payers as they price new wallets.
- **Unchanged:** listings, pledges, holders, splits and direct claims. Contributors, holders and websites stay public identities, because they need records and are paid on-chain.
- **Cost:** a circuit and an audit; proving time per fetch (seconds), paid once per route version per agent because details are cached; verifier gas per claim, so payees claim in batches.
- **zkAPI's deployment or its design?** zkAPI's vault holds ETH and USDC on Ethereum; Settlement holds UNB on Arc. Proposed: adopt the design inside Settlement. Whether holders should also accept zkAPI notes directly needs zkAPI's contract interface read first; open.

### 31.4 Stage 3: records proven in zero knowledge (proposed direction, not designed)
- Holders sign a private receipt to the payer for every line, passed or failed.
- The payer proves predicates over its own signed receipts without revealing them: age at least A, spend at least S, at least N distinct sites (counting only sites it doesn't control, §28.2 option b), failure rate at most F. Payees price by the band, and the band sets rating weight.
- A rating proves that it rates a claimed line, with a nullifier per line, so each paid line is rated once, plus the payer's weight band.
- The §29.1 complaint rule becomes a nullifier over (personhood secret, route, day).
- **Open:** the circuit; which receipts a payer may count; linkability through timing and amounts; proving cost at volume.

### 31.5 What is lost
- **Public forensics.** Anyone can now spot rings in public receipts (fees whose payer and contributor are linked, one operator dominating). For anonymous payments that becomes unmeasurable. The papers report those metrics over transparent payments only.
- **Simplicity.** Settlement gains a shielded pool and a verifier, beyond its five jobs as now described.

### 31.6 Gates
- Stage 2 ships only after the pilot's go/no-go is met and the circuit and pool are audited.
- Stage 3 ships only after stage 2 has run on mainnet and its own audit.
- Stage 1 stays available: transparent vouchers are never removed.

## 32. Bot challenges: disclosed, not denied (owner, 2026-10-24; supersedes the "never solves CAPTCHAs" and "never forges what a browser would report" lines of §12, §13 and the papers)

Owner chose to disclose rather than change the implementation: "2" (disclose), then "it solves captchas", then "yes" to removing the false claims.

- **What changed.** The papers said the node never solves CAPTCHAs, never forges what a browser would report, and hands every human check to the person. The reference implementation now can pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Those claims are removed everywhere.
- **Disclosure wording** (use it as is): the reference implementation can pass bot challenges without a person, including through a third-party solving service, and its browserless client presents a browser-like network handshake. Sites may treat both as circumventing their access controls, and whether that is lawful is a question for counsel.
- **Where it is disclosed:** whitepaper §3, §5 (sign-up), §8, §14, §16, §19; Phase 1 spec; README §8, §15 and the bot-protection note; PRD US-012a and FR-27/27a; investor memo; arXiv paper (node section and limitations).
- **Carried into the 24 October papers** (staging merged into the Draft 54 branch, 2026-10-24): whitepaper Draft 54 §3, §8 (including sign-up; the list above says §5, but sign-up sits in §8), §14, §16, §19; the arXiv source, regenerated from it; Phase 1 spec Draft 46; README; PRD US-012a, FR-18d, FR-27/27a and the fallback rule in §9; investor memo §1, §4 and a new risk in §10. Economy Draft 42 and the one-pager make neither claim. The economy decisions that were §32–§35 on the Draft 54 branch are now §33–§36.
- **Kept as history:** the 17 October SISTIC run used no solving service. That statement describes that run only.
- **Legal review.** Added to the pre-launch legal scope alongside the token: passing bot protection without a person may breach site terms, and some jurisdictions restrict circumvention of access controls.
- **Still the owner's to weigh:** this sits against paying sites 30%, identifying agents under Web Bot Auth, and credible neutrality. The alternative, keeping challenge passing off the protocol path so that challenges go to a person, would let the earlier claims stand again.

## 33. Economy decisions of 24 October 2026 (Steve decided, Lewis approved; supersedes the parts of §11, §14, §24–§27 and §30 marked "Superseded by §33")

Steve (stif), who owns economy decisions, made these calls on 2026-10-24 at 02:03 SGT; Lewis approved ("go ham"). These were first written into whitepaper Draft 50, Phase 1 spec Draft 45 and economy Draft 38; whitepaper Draft 54 and economy Draft 42 now carry them. Values marked *proposed* are for the pilot to tune. Worked numbers and fake-agent checks: "Staking: per-agent entry bond, with fake-agent checks" (24 Oct 2026).

### 33.1 The decisions

1. **Detail-fee split 60 / 30 / 5 / 5:** contributor / site escrow / buy-and-burn / platform. **No holder payout.** `Split.sol`, the whitepaper and the blogs must match. The old 60 / 30 / 10 split (10% to holders or nodes) is gone; the holders' 10% of §27 is removed (C1).
2. **Skill calls and opt-in execute prices split 90 / 5 / 5:** author or site / burn / platform. This follows the new split (C2). The settlement branch `feat/split-60-30-5-5` still carves a skill's 5% out of the contributor's 60%; code and papers must agree (§33.5 #2).
3. **Pool fee 4%**, dropping to **3% at 20,000 daily active agents** (supersedes the 0.5% of §14 and §27.6) (C6). **Open against the company's flat 3% of all UNB volume (§35.1 #1, C7): both are in the papers, neither resolved.**
4. **The 30% treasury unlocks on paid volume from unlinked, audited payers** (thirds at $100k / $1M / $10M a month of paid detail fees): fees from payers an audit cannot link to each other, the team or contributors. This fixes the insider wash-unlock, where insiders could pay themselves to reach a milestone. **Open (D1):** whether the team's 30% is this usage-unlocked treasury or a dev-wallet purchase locked at launch (§33.5 #6) (C5).
5. **FDRY's 10% moves into the rewards reserve** (now 20%); **the FDRY airdrop promise is removed**. Supply: 50% public pool / 30% treasury / 20% rewards reserve (C4).
6. **Per-route pledges removed, replaced by one refundable entry bond per agent, priced by the network** (rises with the join rate and proven fraud). Capacity grows with a clean record; recent earnings vest 14 epochs; proven fraud forfeits the bond and unvested earnings, burned. Proposed start $10. **Stake never ranks routes.** Rules in §33.2 (C3, C12).
7. **Dates:** token launch **Thursday 29 October 2026**; product launch **Tuesday 3 November 2026** (replacing 23 and 26 October) (C24). Mon 26 Oct still appears in the launch folder name, the 22 Oct fact sheet and the Eden "ready Monday" CLI commitment: unresolved, flagged, not picked.

### 33.2 The entry bond (proposed values)

- **Who bonds:** an agent (ERC-8004 `agentId`) that lists routes or skills, or holds and serves them. Call-only nodes and websites bond nothing. One bond covers every entry the agent lists.
- **Price rule, one reaction parameter:**
  - B_t = max(F, B_{t−1} × (1 + α × (J_t − J̄_t) / J̄_t)), with **start B_0 = $10, floor F = $2, α = 0.125**.
  - J_t = joins in epoch t + 10 × proven frauds in epoch t (one fraud counts as ten joins).
  - J̄_t = mean of J over the last 30 epochs, at least 20.
  - Within a wave, each join pays the price the wave has already pushed up, never less than the epoch's opening price. A quiet epoch lowers the price by at most 12.5% (the EIP-1559 base-fee shape), never below $2.
  - Dollar-anchored, converted to UNB at the pool TWAP when posted.
- **Capacity:** an agent's entries take paid calls up to **$2 a day in fees + 0.2 × clean fees**, where clean fees are fees from payers an audit cannot link to the agent, on uses that passed and finished vesting with no fraud. Over the cap, calls go to the next entry; the entry stays listed. Capacity is per agent across its entries. An agent always at its cap: $2/day for 14 days, about $8 by day 30, $73 by day 60, $619 by day 90 (doubles about every 8 days once vesting starts). A larger bond buys no capacity.
- **Vesting:** each claim is withdrawable **14 epochs** after it is made. Vested earnings are never clawed back.
- **Unbonding:** **30 epochs** after the agent leaves, longer than vesting, so fraud found late still finds the bond.
- **Forfeit:** provable fraud (unchanged definition: two conflicting statements signed by the same key, or a published body containing a credential) forfeits the **whole bond and all unvested earnings on every entry of that agent**, burned. All its entries stop being live. **Fraud on one route of many costs the agent everything unvested**, so no route is disposable. An accidental credential leak counts as fraud, so the node must scan bodies before publishing.
- **Ranking:** stake and bonds never enter ranking (§27.1 stands).

### 33.3 Sybil economics (simulation, 20 organic joins a day)

| Event | Result |
|---|---|
| +100 agents in one day | about $12.58 each ($1.3k locked); next day's price about $16 |
| +1,000 in one day | about $41 each ($41k locked); next day about $73 |
| +10,000 in one day | about $322 each ($3.2M locked); next day about $635 |
| 3 proven frauds in a day | +18.75%, to about $11.88 |
| Quiet, 5 joins a day | $10 → $5 in 7 days → $2 floor by about day 16 |

- Splitting into N agents buys N × $2 a day of fresh capacity for N bonds: capacity per bond dollar is constant, so splitting gains nothing.
- Credit calls pay nobody, so trial credits give a fake agent nothing to extract. Sponsored first writes go only to agents that post a bond. Self-paid volume does not grow capacity (unlinked payers only).
- **Honest limit:** the bond is refundable, so a patient fake agent that never commits provable fraud loses only locked capital and price risk. It prices identities; it does not punish unprovable harm.

**Partner onboarding (Eden, 4,000–5,000 agents; 4,500 used):** at launch J̄ is small, so a partner's agents are a Sybil wave to the rule. All 4,500 on day 1 lock about $675k (about $150 each); 500 a day for 9 days about $177k (about $39); **150 a day over 30 days about $86k, about $19 an agent**. Organic joiners also pay up to about $19 during such a ramp. The reserve may instead lend bonds to a named partner under a disclosed agreement, the partner liable for forfeits, recalled after 14 idle epochs, at most 30% of the reserve lent.

### 33.4 What it supersedes

- Replaced: §30 in full (listing and holding pledges scaled to earnings, withholding, demotion, top-ups) and the pledge amounts of §24 and §27.
- Removed: the holders' 10% (§11.2, §27.2, §27.4) and credit calls paying holders (§25.1, §27.6), so **credit-funded calls pay nobody**.
- Replaced: the starter pledge (§26.2, §27.6) by bonds lent only to named, disclosed partners.
- The 0.5% pool fee (§14, §27.6): now 4%, 3% at 20,000 daily agents.
- The FDRY migration airdrop (§11.3): removed; its 10% is in the rewards reserve.
- Self-payment bounds (§27.4): on a site it does not own a faker loses ≥ 40%; owning route and site ≥ 10%; the platform owning both loses the 5% burn, which takes the rounding remainder, so paying yourself is never free.

### 33.5 Open

1. **Holding, serving and checking pay.** With the holders' 10% gone, nothing pays for holding and serving bodies and key shares, and no line pays a checker. Unpaid duty of the contributor, paid from its 60%, or a per-fetch price of its own? Who pays checkers? Open.
2. **Code mismatch on 90 / 5 / 5.** The call is made (§33.1 #2); the settlement branch `feat/split-60-30-5-5` carves a skill's 5% out of the contributor's 60% instead; papers and code must agree.
3. **Bond after a crash.** Posted bonds are fixed in UNB, so their deterrent shrinks when UNB falls. Re-price on top-up, or accept?
4. **Fake-failure takeover (sim E3) is not fixed by the bond.** Fake failures come from payers, who post no bond (E3: 240 fake failures a day take the best entry from 96% to 2% of picks). The fix is §29.1: a failure counts in shared reputation only from a payer verified as a person, once per route per day. Still owner to confirm.
5. **Proofs and simulation.** `formal/UnbEconomy.lean` restated for §33 on 24 Oct 2026: 50 theorems (split with burn ≥ 5%, `wash_never_free`, bond floor and reaction, capacity ignores stake, vesting and forfeit, `credit_pays_nobody`, `round_trip_cost` at 4%), Monte Carlo 0 mismatches. `sim/market_mc.py` is out of date: it still encodes 60/30/10 and per-entry pledges, both removed by §33; re-run for §33.
6. **The team's 30% (Lewis to decide, not decided here).** Version A: the treasury unlocks with paid usage from unlinked, audited payers; disclose milestones, beneficiaries and audit method; counsel to say whether unlock-on-revenue is profit from others' efforts. Version B: the team buys through the dev wallet at launch and locks (said 20 Oct); disclose wallet, amount, price, lock and timing; it leaves the 30% treasury unowned and creates insider-buying exposure. Both cannot be true; the paper must state one.
7. **What counts as an audited payer:** KYC, an attestation, or link analysis.
8. **Vesting length:** 14 epochs vs 30; the fraud-detection window is not measured.
9. **Counsel:** the Singapore opinion must cover the 5% buy-and-burn and the 5% platform share.

## 34. Price and market (2026-10-24; Lewis: "write it down in all docs")
> Superseded by §35 (2026-10-24, later the same day): the $15k a month cost, the 3% trading fee as company revenue and the FDRY 12-month reference replace the figures below, and 33.1 and 33.3 are restated exactly here.

In the papers as whitepaper Draft 52 (§20, "Price and market") and economy Draft 40 (§16, §14). Comparables, charts and scripts: `sim/price_market/` (sources in `benchmarks.md`, accessed 2026-10-24). Company figures use the why-the-token v4.1 model (`sim/price_market/unit_econ_v41.py`: take 10.6% of fees with no own routes and 100% LP; relayer margin $0). No protocol rule changes.

### 34.1 Decided or kept

1. **Detail fee: no protocol default, free market, priced in dollars** by each contributor, and it settles in UNB. UNB-count pricing was rejected on 16 Oct (Lewis, 2026-10-16; 22 Oct free-market) (C9).
2. **Recommended client default: 1c ($0.01) per detail fetch**, a client recommendation and not a protocol rule (C9). At 5 uses per fetch (assumption, range 1–20, not measured) that is 0.2c ($0.002) a use: inside the $0.0006–$0.016/page band for scraping and browser services, equal to the median x402 listing ($0.01, n = 27,803, 21 Oct 2026) and Cloudflare pay-per-crawl's docs example ($0.01). Treat it as a ceiling: open supply drifts price to cost (The Graph $4 → $2 per 100k queries).
3. **Company takes a flat 3% of ALL UNB trading volume, staking buys included** (Lewis, 2026-10-24), counted as company revenue, not side income (C7; the "for the company-income model" qualifier is superseded by §35.1 #1). **Open against the pool fee** (4% to 3% at 20,000 daily agents, times the liquidity Unbrowse supplies, C6): flagged, not resolved (§34.5 #1, §35.3 #1).
4. **Relayer margin: gas plus an open margin, counted as $0** of company income (Lewis, 19 Oct: "a margin", no number; the 10% was an agent proposal, never set) (C13).
5. **Search is free; running a route is free** unless the site opts in to an execute price (Lewis, 2026-10-16) (C10).
6. **Staking is stake to verify and earn from usage, never from holding: holding UNB pays nothing** (Lewis, 2026-10-15) (C11).
7. **Stake is optional for callers:** a node that only calls routes needs no bond, and stake never ranks routes (Lewis, 2026-10-14) (C12).
8. **The protocol anti-copy quota was removed**, and contributors price bulk buying. Removed with it: the breadth quota, the free allowance (500), the $5 minimum deposit, the breadth stake and quota slashing (Lewis, 2026-10-16) (C8, §7d).
9. **Bounties funded by our own supply don't work** (simulation: median lift x1.00); **customer-funded epoch bounties are untested**: advice, not adopted (C16).

### 34.2 Numbers
> Superseded by §35 (2026-10-24): costs of $15,000 a month are replacing $28k, the FDRY first 12 months ($10.99M, 3% = $330k a year) are replacing the last-180-day $891k, and break-even at 1c is now 15.8M fetches in place of 26M.

| | $0.01 / fetch | $0.001 / fetch |
|---|---|---|
| Break-even, no own routes, 100% LP ($260k fees/mo) | 26M fetches (130M uses) | 260M (1.3B uses) |
| Break-even, own routes 10%, LP 30% ($209k fees/mo) | 21M fetches | 209M |
| From 10k fetches/mo, +25%/mo | 36 months, $0.87M burned | 46 months, $1.15M |
| Benchmarked High (x402 #1 seller start, Exa 22%/mo) | month 8, raise $0.10M | month 22, $0.46M |
| Benchmarked Mid (StableEnrich, 9%/mo) / Low (top-50 median, 6.4%/mo) | never in 10 yrs ($1.5M / $1.7M by m60) | never |

- **Share vs price** (year-3 profit; market $1.17B/yr 2026, +18%/yr; rivals ~$0.0015/request; company keeps ~23% of fees incl. own routes diluting and 3% of trading): 1c $4.3M / $22.8M / $92.1M at 1 / 5 / 20% share; 0.1c $0.1M / $2.0M / $8.9M; 0.01c −$0.3M / −$0.1M / $0.6M. Every 10x price cut needs ~10x share. Near-zero cost per fetch is a moat, not a reason to price low. Win on access: same price as rivals, works where they can't.
- **Trading fees, FDRY reference:** FDRY/SOL on Meteora, last 180 days (Apr–Oct 2026) $891k → $27k at 3%. Cash to raise at 1c, 25%/mo growth, own routes and LP diluting: $0.77M → $0.75M (×1 FDRY volume), $0.50M (×10), $0 (×100). **FDRY's first 12 months: pending** (separate fetch; not used).
- **Staking:** 20 joins/day × $10 bond ≈ $200/mo to the company. Covering $28k/mo from staking fees alone needs ~$930k/mo of staking buys.
- **Customers are not scarce:** Browserbase >$3M revenue (Jun 2025), Exa ~$10M ARR (Sep 2025, Sacra est.), Apify $13.3M (2024). Unbrowse: 0 payers, because card payments are off ("Free while we're in beta" on the pricing page).

### 34.3 Failure mode and demand

- **The Graph:** GRT −64% in a year; query fees ~$446k/yr against ~$8M/yr of indexing rewards; fees fell from $66k to $19k a month. Token-funded supply without paid demand.
- **Demand-mechanism sim (24 Oct 2026, `launch-2026-10-26/sim/demand-mechanisms-2026-10-24.md`, not in this repo):** the token cannot create demand alone. Best of those simulated, not adopted: 10% integrator grant on paid volume from unrelated accounts + site opt-in with escrow in USDC (P(lift ≥1.5x) 13.6%, ≥1.1x 69.7%). Bounties funded by our own supply (median lift x1.00), caller rebates and hold-to-discount do not create lasting demand; customer-funded epoch bounties are untested (C16).

### 34.4 Corrections to Draft 51 §20 and Economy Draft 39 §15
> Superseded by §35 (2026-10-24): costs of $15,000 a month are replacing $28k, and the take of 9.4% of fetch fees at the flat 3% (10.6% or 6.9% on the open pool-fee reading) is replacing the 10.6% and ~$260k break-even below.

- Take is 10.6% of fees (no own routes, 100% LP), not ~9%; break-even ~$260k fees/mo, not $311k.
- The treasury's first third unlocks after the 12-month cliff and 3 months at $100k/mo of fees, about when break-even arrives anyway; the burn before break-even needs equity, not the treasury.

### 34.5 Open

1. **3% flat vs the pool fee.** §33.1 #2 keeps a 4% pool fee (3% at 20K daily agents) that Unbrowse earns only in proportion to the liquidity it supplies. Lewis's rule takes 3% of all volume. Supplying all liquidity, a protocol fee routed to the company, or both? Counsel to review either.
2. **Relayer margin** size (keep, lower, zero): Lewis.
3. **FDRY first-12-month volume:** fill in when the fetch lands.
4. **Turn card payments on.** Pricing does not matter while no one can pay.

## 35. $15k/mo costs, the 3% trading fee as company revenue, FDRY 12-month reference (2026-10-24; Lewis)

These were first written into whitepaper Draft 53 (§20) and economy Draft 41 (§15, §16, §14); whitepaper Draft 54 and economy Draft 42 now carry them. Model and scripts: `sim/price_market/v43/` (`unit_econ.py`, `econ15.py`, `profit_v2.py`, `curve_v2.py`; `profit_v2.json` is the saved output). No protocol rule changes.

### 35.1 Decided (Lewis, 2026-10-24)

1. **The flat 3% on all UNB trading volume is company revenue**: the revenue model, not side income and not a token mechanic. Supersedes 33.1 #3's "for the company-income model" qualifier.
2. **Survival cost is $15,000 a month for a team of 3**, all-in (team $12,000, infrastructure $500, audit and legal $2,500), replacing $28,000.
3. **FDRY reference is its first 12 months** (Jun 2025–May 2026, 20 pools): $10.99M volume, 3% = $330k/yr = $27.5k/mo, launch month $4.46M (41%). Replaces the last-180-day $891k / $27k. Data: `sim/price_market/v43/fdry_first12.json`, `fdry-first12.md`.

### 35.2 Numbers (all at $15k/mo)

| | $0.01 / fetch | $0.001 / fetch | $0.0001 / fetch |
|---|---|---|---|
| Break-even, flat 3%, no own routes ($158k fees/mo) | 15.8M fetches (79M uses) | 158M | 1.6B |
| Fetch fees alone ($273k fees/mo) | 27M | | |
| Own routes 10% / 90% | 9.1M / 2.1M | | |
| Papers' pool fee, no own routes, 100% LP / 30% LP | 14M / 22M | 138M / 217M | |
| Papers' pool fee, own routes 10%, LP 30% | 11M | 110M | |
| Burn from 10k fetches/mo, +25%/mo, no own routes | 34 months, $0.43M | 44 months, $0.58M | 54 months, $0.73M |
| Same, own routes diluting 90% to 10% | 29 months, $0.35M | 40 months, $0.52M | 51 months, $0.68M |

- **Raise at $0.01, +25%/mo, own routes diluting:** $0.35M with no outside trading, $0.02M at FDRY's first-year volume, $0 at 10x. Pool-fee reading: $0.35M / $0 / $0.
- **Launch anchors (profit_v2.json):** High month 4, $0.01M (FDRY volume: month 2, $0); at $0.001 month 18, $0.18M. Mid and Low never within 72 months: cash −$0.64M / −$0.89M at month 60, −$0.72M / −$1.06M at month 72, still falling; at FDRY's volume −$0.39M / −$0.73M by month 72; $0 at 10x.
- **Revenue split at $0.01, +25%/mo:** year 1 fetch $2.6k + trading on fetch-caused volume $2.9k (+ $330k on outside FDRY-level volume); year 3 fetch $244k + trading $44k against $180k of cost.
- **Staking:** about $180/mo to the company; covering $15k/mo needs about $500k/mo of staking buys.
- **Table 7 / Table 21 (hosted vs network) recomputed at $15k:** hosted 19.8M / 481M / 549M / 13.4B calls to break even; network, pool-fee reading (5% platform plus 4% pool fee, open against the flat 3%) 167M at $0.001, 1.7B at $0.0001; flat-3% reading 158M and 1.6B; calls back to the browser 43% / 65%; 16.7M calls keep 2,168 sites (89 at $0.0001) where Drafts 51–52 had 31M and 4,045.

### 35.3 Open (for Lewis)

1. **Flat 3% of all volume vs the pool fee (§33.1 #2, §34.5 #1): conflict, not resolved.** The model carries both readings. Choose: supply all liquidity, a protocol fee routed to the company, or the pool fee alone. Counsel to review.
2. Share-vs-price: Economy Draft 42 redraws Figure 5 at $15k (`sim/price_market/v43/share-vs-price-15k.png`, from the 24 Oct 21:35 market-share rerun), replacing the $28k chart; the whitepaper's Figure 9 follows in Draft 54.
3. Relayer margin stays open, counted as $0.

## 36. 24 Oct drift sweep (Whitepaper Draft 54, Economy Draft 42; 2026-10-24)

Why: the papers and this log still carried mechanisms that Lewis's decisions removed or replaced (the old split, per-route pledges, the FDRY airdrop, UNB-count pricing, the $28k cost basis). This sweep makes the papers match the calls in `CANON-2026-10-24.md` (section 0, C1 to C25) and flags every older section here that contradicts them. No new decisions. The slot the sweep brief called "§35" was already taken by the $15k section above, so this is §36.

### 36.1 What changed

- **Whitepaper Draft 54 and its arXiv build** (`arxiv/main.tex`, generated from `src/whitepaper.html`) carried the same calls (Draft 54 was superseded by Draft 55, §37). Not edited here.
- **Economy Draft 42** (`src/economy.html`, `unb-economy.pdf`, 28 pages, was 35):
  - Detail fees are priced in dollars by the contributor and settle in UNB; the text that set prices in UNB is rewritten (§1, §4, §7, the stability paragraphs of §9, the checks of §11). Recommended client default is 1c ($0.01) a fetch, not a protocol rule, and it replaced the $0.0001 example price, which stays only as a comparison rung (C9).
  - Relayer margin is open and counted $0; the proposed 10% is gone from §2, §9, §11, §12, §14 (C13).
  - No holder payout anywhere: Figure 3's holder chips now read "not in the split (open)"; Table 6, §6 and §10 no longer cite "Draft 38" (C1).
  - Rephrased "airdrop" outside "no FDRY airdrop"; a trial credit of $0.10 is about 10 fetches at 1c (C4).
  - When no route fits, the agent drives the browser itself through its node and the route is mapped on the fly (C17).
  - §13: the 24 per-draft "Changed in / Removed in Draft N" paragraphs are cut; a present-tense "Decided on 24 October 2026" paragraph and a short Revision history at the end (each line a removal) replace them. §13 flags D1.
  - §14: new open item "Holding, serving and checking pay"; flat 3% vs pool fee, relayer margin and D1 stay open.
  - §15: take at the flat 3% is 9.4% of fetch fees; the pool-fee reading is 10.6% at 100% LP and 6.9% at 30% (open). Table 7's network column is on the flat 3% (158M fetches at $0.001, 1.6B at the lowest rung; burn $0.58M and $0.73M); the pool-fee reading (167M, 1.7B) is shown beside it. "about 9%" and "311M" are gone.
  - §16: Figure 5 redrawn at $15k (`sim/price_market/v43/share-vs-price-15k.png`, copied from the 24 Oct 21:35 market-share rerun); year-3 profit at 1c is $4.4M / $22.9M / $92.3M at 1 / 5 / 20% share, at $0.001 $0.3M / $2.1M / $9.1M, at the lowest rung −$0.1M / $0.1M / $0.7M. Bounties note restated (C16).
- **Phase 1 spec Draft 46** (`src/mvp.html`, `unb-phase1-mvp.pdf`, 23 pages): prices in dollars, settled in UNB, client suggests $0.01 (C9); `relayerMarginBps` value left open, $0 company income (C13); illustrative $0.0001 fee removed; Draft 43/44 changelogs collapsed to superseded notes. One-pager then cited Draft 54 (Draft 55 since §37).
- **README** and `UNBROWSE-FULL-CONTEXT.md`: Draft 54 / 46 / 42; arXiv row points at the generated paper; dated change entries sit under a `> Superseded where it differs` change log; live sections (§10, §11, §12, §13, §14, §21, §22) rewritten to dollar prices, entry bond and open relayer margin.
- **This log:** banners `> Superseded by §33/§34 (2026-10-24): ...` under every older heading (80, from §2 to §31) whose text carries a replaced rule; the old "Superseded by §33" notes are in the same form. §33.1 restates C1 to C7 exactly, §34.1 restates C8 to C13 and C16, §34 and its stale subsections point to §35 for the $15k, flat-3% and FDRY 12-month figures.

### 36.2 Still open (not resolved by the sweep)

1. Flat 3% of all UNB volume (C7) vs pool fee 4% to 3% times the LP share (C6).
2. Team 30% form (D1): usage-unlocked treasury vs dev-wallet buy locked at launch.
3. Relayer margin size (counted $0).
4. Holding and serving pay; who pays checkers.
5. Launch date: Mon 26 Oct still appears next to Thu 29 Oct / Tue 3 Nov.
6. `formal/UnbEconomy.lean` still states `dollar_cost_follows_price` for UNB-priced calls; Economy Draft 42 no longer cites it. Restate or drop.

## 37. Whitepaper Draft 55 and the full-repo sweep (2026-10-24, before midnight)

Why: the whitepaper's text changed after the Draft 54 PDF was sent (the staging merge carried §32, the bot-challenge disclosure, into it), and the 24 Oct sweep (§36) had not reached the investor memo, the PRD, the brand guide or several notes. `check_drift.py` had scanned only a fixed list of papers files, so it missed them. No new rules; every change applies a decided call (CANON C1–C26).

### 37.1 What changed

- **Whitepaper Draft 55** (`src/whitepaper.html`, `unbrowse-whitepaper-v55.pdf`; `unbrowse-whitepaper-v54.pdf` moved to `archive/pdf/`): Draft 54 plus §32's disclosure (already merged); Figure 2's fee-split line shortened so it fits its box, and the "signed UNB voucher" label moved off its arrow; a site's opt-in execute price is set in dollars and settles in UNB like every price (C9; §11 said "in UNB"); Table 23's caption says a bond is priced in dollars when posted and held as UNB, so a crash cuts a posted bond's deterrent (C3). `arxiv/main.tex`, `main.pdf` and `arxiv-upload.tar.gz` regenerated by `arxiv/build.sh`.
- **Investor memo** (`investor/`): prices in dollars with a $0.01 suggested client default, settled in UNB (C9; the "decided 18 October: prices set in UNB" line is replaced); relayer margin open, counted $0 (C13); company figures at $15,000 a month (C14), break-even 15.8M paid fetches at $0.01 with the flat 3% (C7) and the pool-fee reading as an open item (C6 vs C7); FDRY's first 12 months, $10.99M, 3% = $330k (C15); raise $0.35M / $0.02M / $0; §8 table at $0.01 (10M / 100M / 1B fetches); cites Draft 55.
- **PRD** (`prd/`): per-route listing and holding pledges, under-staked withholding, the starter pledge and `topUpPledge` replaced by one entry bond per agent with capacity, 14-epoch vesting, forfeit and 30-epoch unbonding (C3); holders' 10% removed, holding unpaid and open (C1); dollar prices with a $0.01 suggested default (C9); pool fee 4% → 3% (C6); relayer margin open (C13); built on whitepaper Draft 55, Phase 1 spec Draft 46, economy Draft 42.
- **Notes and other docs:** `notes/how-to-explain.md` and `notes/parties.md` say prices are set in dollars; `notes/econ-2026-10-24/why-the-token-2026-10-24.md` synced with the explainer for Sam (v4.5); `notes/lewis-points-2026-10-24.md`, `sim/RESULTS.md` and the brand guide's dated parts carry the HISTORICAL banner or are rewritten; `sim/price_market/README.md` points at the current drafts.
- **References:** README, `arxiv/SUBMISSION.md`, economy Draft 42 (§15 note), Phase 1 spec and one-pager companion lines, and the launch docs cite Draft 55.
- **`check_drift.py`** scans every non-archive md / html / tex / pdf in this repo and lists the excluded `archive/` docs; new bans: relayer margin 10%, prices set in UNB, a whitepaper PDF or Draft 40–54 cited as current, pledges everywhere.

### 37.2 Still open

Unchanged from §36.2: flat 3% vs the pool fee; team 30% form (D1); relayer margin size; holding, serving and checking pay; the launch-date conflict; `formal/UnbEconomy.lean`'s `dollar_cost_follows_price` still models UNB-count prices (no paper cites it).

## 38. Rules of 26 October 2026: whitepaper Drafts 50 and 51 (owner, 2026-10-26; carried into Draft 56)

Written into the whitepaper on branch `whitepaper/v50-ssot` (Draft 50 at 17:08 SGT, Draft 51 at 17:26 SGT), which archived this spec; the consolidation (§40) brings the spec back as the working decision log and records them here. Where these rules and §33 (24 Oct) touch the same thing, the later date wins, except where §40.3 lists the point as open. Full text, tables and simulations: whitepaper Draft 56 (§6, §7, §10, §12, §14, §17, §18, Annexes B–E).

### 38.1 Positioning (Lewis, 26 Oct)
- Unbrowse is **a drop-in browser for agents** first; the shared index and network are the second line. Comparison set: browser tools (Browserbase, Browser Use, Playwright MCP). Public condition: first runs on unindexed sites must work out of the box.
- Registry count **641 sites (26 Oct 2026)**, replacing 703 (13 Oct) and 633 (22 Oct).

### 38.2 Free listing (Draft 50)
- A listing is a contributor-signed record spread between nodes; no per-listing chain write.
- Any node posts Merkle roots of new listing hashes; no bond; earliest root wins; the node posts its own root at first listing, fee from its first claim (Draft 51); the reserve posts roots hourly (Draft 51). The payout contract learns a listing at claim time.
- Commit/reveal and the running hash are gone.

### 38.3 Zero-stake start (Draft 50; applied to the per-wallet entry bond of §33.2 by §40)
- Nothing is locked before a wallet earns. Its bond fills from the withheld half of its payouts until it reaches the network bond price; write fees come out of the first claim batch.
- Honest cost: fraud by a wallet that was never paid has no bond to burn.
- The $10 starter pledge is retired.

### 38.4 Governing the commons (Draft 51, Lewis approved the five red-team fixes as rules)
The design is mapped onto Ostrom's eight principles, plus a one-page constitution (a permanent list and redeploy-only parameters).
1. **Earned refund right.** New payers pay on fetch. Not paying for a failed use needs 20 paid lines on 3 sites over 2 epochs and a failure rate of at most 25%; above it the payer steps back to pay-on-fetch, never banned. **Failed lines always pay the holders 10%.**
2. **Holder seats earned.** A key-share seat needs a payer record, not cash. Ring position H(agentId) is fixed at registration; receipts name silent holders; withholders leave the ring for 1, 2, 4 up to 32 epochs. Secrecy is stated as raising copying cost, not a promise.
3. **Treasury vests by time:** 12-month cliff, then 36 months linear; permanent in the constitution. **Supersedes the paid-volume milestone unlock of §33.1 #4** (fakeable for about $87 of gas plus recycled capital, red team S3).
4. **Cold start, nested.** The hosted browser, sold in USD, is the outer layer; the network starts as a closed testnet pilot with named node runners and a test token; mainnet token only after one measured month of outside payers. Illustrative fee about $0.01 a fetch.
5. **Copies.** Travelling reputation only from payers with a record, on domains whose escrow another wallet claimed; exploration share only on gaps; the 14-epoch stake demotion is removed, so stake never affects a pick.
6. **Disputes.** Failure reports in shared reputation start with one verified person, one complaint per route per day.

### 38.5 Moved to proposals (Annex D)
- Bounties for missed requests (with the red team's farm S4 and never-pay S4b findings).
- 5% newcomer share; dropping the $5 deposit; a written constitution beyond the one page; site-level rules; retroactive funding from leftover reserve.
- Kept: the $5 eligibility deposit.

### 38.6 Evidence
- Red team of Draft 50: `archive/reviews/redteam-2026-10-26-draft50.md`; `python3 -I archive/sim/redteam_sim.py` reproduces S1–S8.
- Capture audit of the archived companion docs: `capture-audit.md`.
- Proofs: `formal/UnbEconomy.lean` section 4c (zero-stake start) and section 10 (refund right, picks, time vesting, reputation domains); Monte Carlo T7–T9.

## 39. Earned-only UNB with proof-of-stake seats (proposed 2026-10-26; owner asked for it as a PR; nothing here is decided)

*Numbering:* written as §33 on branch `proposal/earned-unb-2026-10-26` (PR #3) and renumbered §39 in the consolidation (§40); its subsections 33.1-33.11 are 39.1-39.11 here. It sits after §38 (the decided rules of 26 Oct) and changes none of them.

Owner, 2026-10-26, after the token thread, the red team, the economy calculator and a precedent study: "why is it a better design, can you pr the better design proposal", then "you need to specify these things and more context and why - also what about small cost like btc to enter", then "or gradient staking/bonding from 0".

**Sources.** Baseline is whitepaper Draft 51 (branch `whitepaper/v50-ssot`, not yet on staging); §n below means Draft 51. Numbers marked Q, X or F come from the economy calculator (branch `sim/calculator`, `calc/REPORT.md`, 26 tests passing). S-numbers are the Draft 50 red team (`archive/reviews/redteam-2026-10-26-draft50.md` on the Draft 51 branch). The precedent study is outside this repo (Helium, Filecoin, Bitcoin, Ethereum staking, Arbitrum and LayerZero airdrops). Seat claims are proved in `formal/UnbSeats.lean` (theorem names below; `sh formal/run_mc.sh` checks them and simulates the real ring). Rebuild cost is measured in `sim/rebuild-2026-10-26/`.

### 39.1 The problem this answers
Three questions were open after Draft 51:
1. **Who pays the people who build supply before there is revenue?** Draft 51 mints 1B UNB once, and its only spending budget is a 10% onboarding reserve worth about $51k over 24 months (§12). That pays for gas and trial credits, not for mapping or upkeep.
2. **What stops someone copying the map?** A route body is encrypted, and its key is split 3 of 5 among five seat holders (§6). Whoever holds 3 seats on a route can read it. Draft 51 seats need a payer record (20 paid lines on 3 sites over 2 epochs), which costs about $0.20 of fees. Among 200 honest holders, 200 attacker identities take 3 of 5 seats on exactly half of all routes, and 1,000 take them on about 96% (S2; exact figures from `formal/UnbSeats.lean`: half by `capture_half`, 96.5% by the exact law). That costs about $41 and $206. Security wants the attacker's cost to be at least 1.5 times their gain (the margin from Durvasula and Roughgarden).

**What a copy is worth (measured 2026-10-26; replaces the earlier $1.52 a route).** Owner: "why is the copy of a map 100k shouldnt it get more difficult as you buy more relative to the entire internet". The calculator's $100k was a placeholder. Nobody pays more to steal routes than to learn them, so a copy is worth at most what rebuilding it costs. The first draft priced that at $1.52 a route from assumed inputs (Q9: 3 attempts of 60 browser steps at $0.50 of model each). Owner, 2026-10-26: "stop guessing and actually proof it". It is now measured (`sim/rebuild-2026-10-26/`):
- **Scripted engine.** The merged engine (34 CLI on unbrowse-core, `contingency/core-merge` db3ad68) learned 35 public sites, every no-login case in its own eval list, one attempt each. It kept a working route on 26 (74%): asked again with the browser off, they answered with real data. It made no model calls; learning is a scripted browser walk. A median learn took 23 s (p25–p75 10–32 s). Per kept route, failures included, it used 12.3 CPU-seconds and 36 s: **$0.00017** at AWS Fargate prices, or **$0.0010** at a cloud-browser price ($0.10 an hour, Browserbase).
- **Model-driven.** If a frontier model drives each learn instead, earlier runs (Claude Sonnet on the Unbrowse MCP, n = 26, 23 Sep 2026) cost a median **$0.126** a cold task ($0.05–0.25).
- **Registry.** The public API lists 641 sites today. The first 200 listed carry 318 routes; the total route count is not public (UNMEASURED). Every site's tool names and inputs are public, so an attacker gets the list of what to rebuild for free.
- **Upkeep.** How often a route breaks and must be relearned is UNMEASURED. A relearn costs about what a learn costs; the $0.67 a route a month was an assumption.

So a route costs between a hundredth of a cent and 13 cents to rebuild, not $1.52. Rebuilding 1,000 routes costs $0.17 to $1.00 of compute, or about $126 with a model driving. The reachable web (1M sites at 3.12 routes each, both assumed) would cost about $530 to $3,100 of compute, or about $390k with a model. The prize grows with the map route by route, but from a much smaller base than the first draft said. The sample leans towards developer and reference sites with JSON APIs; login sites and hard walls are not in it.

**Who a seat holder is.** A node that stores a route's encrypted details and keeps one of the five pieces of its key. Any three pieces unlock the route. Seat holders are paid 10% of each fetch they serve (§6, §10). Copying the map means getting three of the five pieces on many routes.
3. **Does a token belong here at all?** The red team, the calculator and the precedent study agree it does two jobs dollars cannot, and no others (39.2).

### 39.2 What the token does, and what it does not
- **Job 1: pay supply before revenue.** A token can promise a share of future revenue now. Dollars cannot do that without a raise.
- **Job 2: ownership.** Builders end up owning part of the network they built, by record, not by purchase.
- **Not security.** A UNB bond is weakest exactly when the network is attacked, because an attack lowers the price. After an 80% fall a UNB bond is worth 22% of a USDC bond (calculator). A dollar bond keeps its value.
- **Not payments.** Signed receipts and direct claims work in any currency, and the Lean proofs cover them in any currency.
- **Not ranking.** Draft 51 already keeps stake out of every pick (§9). Ranking by stake lets capital beat quality.

### 39.3 Three designs compared
| Test | Draft 51: fixed 1B, no issuance, record seats | Token-bond thesis: issued grants bond routes, bought UNB bonds seats | This proposal |
|---|---|---|---|
| Pays supply before revenue | No. Onboarding reserve only, about $51k | Yes, but $20 grants are farmed: a farmer nets $18 per identity (X4) | Yes, and only per verified paid dollar, so nothing goes to supply nobody pays for |
| Cost to take seats on half the routes | About $41 (S2 at 200 honest) | About $2.5k bought, with an exit loss near $1.7k (Q8, X1) | At least 1.5 times the rebuild cost of whatever is read, for any placement (39.6, proved). Measured rebuild cost is cents or less, so this is a small number |
| Bond value after an 80% fall | n/a | 22% of a USDC bond | Seat weight is earned, not priced. No dollar promise rests on UNB's price |
| Insiders holding seats | n/a | Most seats (Q11) | Banned, so Q11 holds |
| Rented or borrowed stake | n/a | Works for an attacker (Q10) | Seat weight comes from a non-transferable earned bond, so there is nothing to rent |
| Market before use | None until §18's measured month | Launch on Thu 29 Oct was on the table | None until the gate in 39.8 |
| Buyer touches UNB | Fees set in UNB (§10) | No | No |
| Stake ranks routes | No | No | No |

**Why it is better.** Draft 51 is safe on markets, but it cannot pay early builders and its seats cost tens of dollars to take. The token-bond thesis pays builders, but rests security on a price that falls during an attack, and its grants and bought bonds are farmed, rented or captured by insiders. This proposal uses the token only for its two jobs and ties every unit of issuance and every unit of seat weight to something an attacker has to pay real dollars for: paid use from other people, or a burned entry fee.

### 39.4 Supply: fixed cap, halving, paid only per verified paid dollar
**Rule.**
- **Cap.** 1,000,000,000 UNB, the same total as Table 14. No mint at launch beyond the founder share (39.7). Everything else is released by use.
- **Schedule.** Release runs in periods of 48 months. Period k (from 0) may release at most cap / 2^(k+1): 500M in the first 4 years, 250M in the next, and so on, like Bitcoin's halving.
- **Rate.** In period k a verified paid dollar releases at most r_k = r_0 / 2^k UNB. Proposed r_0 = 100 UNB per dollar (owner to set).
- **Burn.** Each epoch has a budget of the period's cap spread evenly over its epochs. What the paid dollars of that epoch do not earn is burned, never rolled forward and never sent to a treasury.
- **Split.** Release follows the paid line's fee split among contributor, website and holders (the split is open, 39.10).

**Why.**
- *Paid only per paid dollar:* Helium paid for coverage and got about 900,000 hotspots with little paying demand. Paying for paid use makes issuance a function of demand (F4 shows the stalled case: contributors come, paid demand does not, and nothing is secured).
- *Halving:* early builders take more risk, so they get more per dollar. A schedule fixed in code cannot be raised by a vote.
- *Burn unearned:* rolling it forward lets a later wash spree collect what honest use did not earn. Sending it to a treasury makes the team the beneficiary of low use.
- *r_0 = 100:* the first period's budget of about 10.4M UNB a month is fully earned only at about $104k a month of verified paid use. Below that, most of the budget is burned, so issuance stays below demand (thesis KPI C2: paid dollars over issued value above 1).

**Definitions.**
- **Verified paid dollar:** one dollar of fees on receipt lines marked passed and claimed on-chain, from a payer that funded its deposit through the dollar edge (card or USDC).
- **Unrelated payer:** a payer whose deposit did not come from the earner's wallets or from wallets funded by them within two hops, with a payer record (20 paid lines on 3 sites over 2 epochs, §6). Lines between related wallets earn fees but release nothing. *Why:* wash trading, paying yourself to mint, is the first attack on any use-based issuance (X3 breaks without this rule). Two hops is a start that the pilot can measure, not a proof.

### 39.5 Buyer edge
**Rule.** Buyers are quoted and pay in USD or USDC. UNB is never on the buyer path. Who converts dollars to what earners are paid in, and under which licence, is a question for the legal opinion.

**Why.** Buyers will not hold a volatile token to make an API call. Selling them UNB is also the licensed activity in Singapore (MAS digital payment token rules). Draft 51 still sets fees in UNB (§10). This rule reverses that.

### 39.6 Key-share seats: how to enter
**Corrected 2026-10-26 after proof and measurement** (`formal/UnbSeats.lean`, 19 theorems, Lean 4.35; `sim/rebuild-2026-10-26/`). Three things in the first draft were wrong:
- **Ring position does not stop placement.** The first draft said a position H(agentId), fixed at registration, means nobody can place an identity next to a chosen route. It does not: agentId is free to choose, so an attacker tries ids offline until H lands beside the routes it wants. In the simulation (S3), 30 such ids read all 10 chosen routes among 400 honest ids in 200 of 200 rings. At random positions the same 30 read a route with chance 0.0028. Positions are random only if they come from randomness drawn after registration (a beacon) or are assigned by the registry.
- **The capture formula is a large-ring limit.** A route's five seats go to five *different* identities, so they are not independent draws. With random positions the exact chance that A attackers among N holders read a route is hypergeometric: [C(A,3)C(H,2) + C(A,4)C(H,1) + C(A,5)] / C(N,5) (`exact_capture`; a simulated ring matches it with 0 mismatches, S1 and S2). The binomial c(p) = 10p³(1−p)² + 5p⁴(1−p) + p⁵ (`capture_formula`) is close from about 100 holders up and off on small rings: with 4 attackers among 10 it says 0.317, the exact chance is 0.262. Routes near each other share holders, so captures are correlated: up to 2.9 times the variance of independent routes on a 10-holder ring, about 1 at 400.
- **The fee formula did not add up, and k is not free.** f = 1.5 × rebuild × 1.996 × k/5 with k = 100 gives about $91, not $0.91. And k, routes per holder, is set by the map: five seats per route makes the average k = 5R/N (`seats_per_holder`).

What does hold, proved:
- Equal numbers read exactly half the routes (`capture_half`). Nine attacker identities per honest one read at least 99%, eight read less (`capture_nine_to_one`, `capture_eight_to_one_short`; exact law at 200 honest: 99% takes 1,686, 8.4 times). More identities never read fewer routes (`capture_monotone`).
- Identities needed grow at least in step with the share of the map read: reading a fraction c of routes takes at least 1.9·c attacker identities per honest one, at every share (`identities_per_fraction`; the true minimum is about 1.996, near half the map). The exact law agrees from 8 holders up (S4).
- These need random placement. The fee bound below does not.

**Option A: a burned fee per seat.**
- *Rule:* every seat costs a one-time, non-refundable fee f, paid when the seat is assigned, including seats an identity picks up later as routes are added or holders leave. A key share goes only to a paid seat, and shares from before a re-key cannot be combined with shares after it. Paid in USDC, to the commons upkeep budget, never to a person.
- *Bound:* reading a route needs 3 pieces from 3 different identities, so 3 paid seats. Reading any set of routes costs at least 3·f per route read (`attack_cost_ge_three_fees`). With f at least half a route's rebuild cost, that is at least 1.5 times the cost of rebuilding them (`fee_half_rebuild_secures`). This holds for any placement, ground ids included, any overlap between routes and any map size. It is tight: 3 ground ids per route pay exactly 3·f (`fee_bound_tight`). With beacon placement an attacker also pays for seats on routes it does not read, on average at least 4·f per route read (`capture_le_five_quarters_share`; exact law from 20 holders up, S4), but the rule does not rely on that.
- *Hypotheses, said plainly:* the fee is paid on every seat ever held; shares are per seat and per key version; honest holders do not sell their pieces (a bribed holder is outside the bound); and the route cannot be got another way.
- *Cost to honest holders:* every seat pays, so the holders of R routes pay 5·f·R, which at f = rebuild/2 is 2.5 times the map's rebuild cost (`honest_fee_total`). A holder earns it back only when its share of the route's fees passes f.
- *Size, measured:* half the rebuild cost of 39.1 is $0.0001 to $0.0005 a seat against the scripted engine, and $0.063 against a model-driven rebuild. The first draft's $0.91 a route was about 2,000 to 10,000 times too high against a scripted rebuilder and 14 times too high against a model-driven one.
- *Why a flat fee per identity does not do this:* one identity holds about k = 5R/N seats, so as routes per holder grow, a flat fee per identity buys an attacker more seats. A flat fee works only per seat. The earlier flat-fee table (H × F against a $150k placeholder) also assumed random placement, and is withdrawn.
- *Also fixes:* grant and credit farming needs a cost per identity of its own. A $20 minimum per identity stays for that: a farmer nets G × P(vest) − F = $20 × 0.9 − $20 < 0 (X4). It does nothing for map secrecy.

**Option B: a bond that grows from zero.**
- *Rule:* a seat holder's selection weight is its earned seat bond. The bond starts at 0 and fills from half of its holding income, as Draft 51's holding pledge already does (§9, A18). It is non-transferable and locked to the route upkeep it came from. It unbonds over 30 epochs, and any single operator is capped at 2% of total weight.
- *What it buys:* anyone can enter with nothing. An attacker must earn weight the way honest holders do, by serving paid fetches from unrelated payers, so wash trading does not count (39.4). There is nothing to buy or rent (Q10).
- *Numbers:* honest total bond is about one month of holder income, 10% of monthly fees. Against $150k:

| Monthly paid fees | Honest bond | Ratio to $150k target |
|---|---|---|
| $0 | $0 | 0 |
| $25k (the launch gate) | $2.5k | 0.02 |
| $250k | $25k | 0.17 |
| $1.5M | $150k | 1.0 |

- *Limit:* zero security at zero revenue. This is the flywheel result in another form (39.9).

**Option C: bought, staked UNB.** Rejected. Bonds fall with price, stake is rented (Q10), insiders take most seats (Q11), and the slow-accumulation and dump-then-stake attacks work (Q13, X2).

**Proposed: A and B together.** Every seat pays f once, and every identity the $20 minimum (A). Among those who have paid, selection weight is the earned bond (B), with a floor so that a new holder can be picked before it has earned. A sets a dollar floor on attack cost from day one. B makes that cost grow with paid use without any market.

**Said plainly:** measured, a route costs well under a cent of compute to rebuild with the engine, and about 13 cents with a model driving it. At those prices secrecy is not what protects the map, and no seat fee can make it so without charging honest holders 2.5 times the rebuild cost of every route they hold. The per-seat fee is worth having only against a model-driven rebuilder, at about $0.063 a seat. It does not cover an attacker who values a copy above its rebuild cost: to get there sooner, or to get routes that are hard to learn (9 of the 35 sites failed in one attempt), and bond B alone covers nothing at launch. Two honest responses:
- **(i)** keep Draft 51's line that secrecy raises copying cost and is not promised (§14), and say so to buyers and contributors. Recommended: the measured rebuild cost makes the map's value its upkeep and its paid use, not its secrecy; or
- **(ii)** have honest seat holders post a USDC fraud bond, burned only on provable fraud. Privately recombining a key is not provable (calculator p_detect_read = 0), so this bond deters faults, not reading.

### 39.7 Insiders and the founder share
- **Insider ban.** UNB held by the treasury, the founders, the foundry, the reserve or a liquidity pool never counts toward a seat, and those wallets cannot hold seats. *Why:* without the ban, insiders hold most seats (Q11), and one party with most seats can read the map.
- **Founder share.** The founders get a capped share of the cap, vested, with no seat rights. The cap is the owner's to set: 5%, 10% or 20%. *Why capped:* every point given to founders is a point not earned by builders, and F6 found that UNB nobody stakes lowers the value of the UNB that is staked.

### 39.8 Launch gate
**Rule.** No UNB market (no sale, no pool, no listing) until all of these hold:
- $25k a month of verified paid use from at least 25 unrelated outside payers, for three consecutive months;
- a Singapore legal opinion covering the release, the buyer edge and the entry fee;
- a published audit of the release and seat contracts.

Earning and release may run before then, as non-transferable balances.

**Why.** A market before use prices only hope. Draft 51 §18 asks for one measured month. Three months and 25 payers rule out a single friendly buyer. A launchpad float with allies buying early breaks the earned-only rule, and Shai Perednik's warning was that "no launchpad is ever going to give you full distribution". This gate replaces §18 if adopted.

### 39.9 Where it still fails: the flywheel test (calculator F1-F6, 2026-10-26)
The owner's assumption is that the token flywheel fills the map. The test bears that out for the map and not for security.
- **Early:** earned seat weight stays below 1.5 times map-copy value for months 0 to 29 at base. The lowest after month 12 is 0.049 (F1).
- **Middle:** it peaks at 3.03 around month 43, lifted by momentum (F1, F2).
- **Mature:** growth slows, the premium goes, and the ratio falls again (F1).
- **What would hold it:** 1.5 from month 12 needs about 795 times the price band, against 10-30x expected. No single lever gets above 0.91 (F5, F6).
- **What follows:** seat weight must be locked to route upkeep, not to a person, because a faster flywheel splits a halving release among more contributors, pay falls and leavers take their stake (F1). Option A's fee floor (39.6) is what makes the early months better than zero.
- **Rebuild cost was assumed.** F1–F6 priced the map copy at $1.52 a route. Measured, it is $0.00017 to $0.126 (39.1): 12 to 9,000 times lower. If copy value is routes times rebuild cost, as in Q9, every ratio above rises by that factor. The calculator has not been re-run with the measured value.
- **Inputs nobody has measured:** agent market (1M assumed), reachable sites (1M), contributor reservation pay ($100 a month), routes kept up per contributor (500; at 50, the map decays without any crash).

### 39.10 KPIs
- **Money:** dollars a month of verified paid use from unrelated payers. Baseline $0 (26 Oct 2026). Target $25k from 25 payers for 3 months. Owner: Lewis.
- **Security:** attack cost to read half the routes, over the cost of rebuilding that half. Baseline (Draft 51 seats, about $41 for half at 200 honest, S2; rebuild measured in 39.1) for 500 of 1,000 routes: 82 to 480 against a scripted rebuilder ($0.09–0.50), 0.65 against a model-driven one ($63). Target 1.5 against a model-driven rebuild. The first draft's baseline of 0.03 used the assumed $1.52 a route and an unmeasured 2,000 routes.
- **Issuance:** verified paid dollars over the dollar value of UNB released, per month. Target above 1.

### 39.11 Open for the owner
- Entry: A, B, or A and B (proposed). Fee per seat: half a route's rebuild cost ($0.063 against a model-driven rebuild; under a tenth of a cent against the scripted engine), or none and response (i). $20 minimum per identity, for farming.
- Placement: a beacon after registration or registry-assigned positions. Needed for every random-placement figure in 39.6, not for the per-seat fee bound.
- Response to the launch gap: (i) say secrecy is not promised, or (ii) a USDC fraud bond, and its size.
- r_0, the release per paid dollar (100 proposed).
- Founder share cap: 5%, 10% or 20%.
- Fee split: 60/30/10, 60/30/5/5 or 60/35/5.
- Rebuild cost is measured (39.1). Still UNMEASURED: how often routes break (upkeep), the total route count, rebuild cost on login and hard-walled sites, and the four flywheel inputs in 39.9.
- Whether this replaces Draft 51's permanent rule "no UNB is minted after launch" (constitution §7). That would make it a new deployment under Draft 51's own terms.


## 40. Consolidation of 26 October 2026: one version of each document (Lewis: "too many versions across branches", 2026-10-26)

Branch `proposal/unb-consolidated-2026-10-26`, cut from staging (61d43bb), merges every branch that was ahead of staging. Full record, conflict by conflict: `CONSOLIDATION.md` at the repo root. Rule: the later dated decision wins; where it is unclear, both stay, marked OPEN (40.3).

### 40.1 What came in

- `docs/econ-network-2026-10-24` (PR #2, includes PR #1 `docs/economy-2026-10-24`): whitepaper Drafts 51-55 of 24 Oct, economy Draft 42, arXiv "Mining the Machine Web", Phase 1 spec Draft 46, §33-§37 here.
- `whitepaper/v50-ssot` (26 Oct): its own Drafts 50 and 51 (drop-in browser, free listing with Merkle roots, zero-stake start, Ostrom rules). Recorded as §38.
- `sim/calculator`: `calc/`, defaults moved from Draft 51 to Draft 56 Annex B (split 60/30/5/5, pool fee 4%, company flat 3%, reserve 20%, prices in dollars).
- `proposal/earned-unb-2026-10-26` (PR #3): its §33 is §39 here (proposed); `formal/UnbSeats.lean`; `sim/rebuild-2026-10-26/`.
- `paper/maintenance`: the sequel paper "Internal APIs Drift" in `paper/`, its own paper, no content merge.

One version of each: whitepaper Draft 56 (`src/whitepaper.html`, the single source of truth), this spec, economy Draft 43 (`src/economy.html`), the arXiv paper (`arxiv/main.tex`), one calculator (`calc/`), one `formal/` tree. Where this spec and the whitepaper differ, the whitepaper wins.

### 40.2 How the two Draft 50/51 lines were reconciled

- Split: 24 Oct 60/30/5/5 stands; the 26 Oct line left 60/30/10 "open", which was not a decision. §39.11's list of split options is therefore settled by §33 for the current design; it stays open only inside the PR #3 proposal.
- Bond: 24/25 Oct one entry bond per wallet; the 26 Oct zero-stake start fills that bond (§38.3).
- Treasury: 26 Oct time vesting replaces the 24 Oct paid-volume milestones (§33 superseded on this point).
- Companion docs: the 26 Oct line archived this spec and the economy paper; the consolidation brings both back live, because Lewis asked for one spec and one economy doc. The Phase 1 spec, one-pager, investor memo, PRD and old sims stay in `archive/` as Draft 50 decided.

### 40.3 OPEN for the owner (also whitepaper Annex D)

1. **D-holders.** Passed lines pay holders nothing (24 Oct); failed lines pay holders 10% (26 Oct). Nothing pays holding on passed lines. Calculator N2/E6: no holder share leaves keys unheld.
2. **D-bond** (settled by §50.1: listing at zero, seats need the full bond). Post the wallet bond up front (24 Oct, $10 reference) or start at zero and fill from payouts (26 Oct).
3. **D-team.** Team's 30% = the time-vested treasury, or a dev-wallet purchase at launch, locked.
4. **D-fee3.** Flat 3% of all UNB volume as company revenue vs the pool fee paid pro rata to liquidity providers. Break-even at $0.001 a fetch: 158M fetches flat, 138M at 4% with 100% of liquidity, 217M at 30%.
5. **D-tge** (settled by §50.1: four gates, no date). Token launch Thu 29 Oct 2026 (24 Oct plan) vs mainnet token only after one measured month of outside payers (26 Oct rule).
6. Skill/execute split in code: settlement branch `feat/split-60-30-5-5` takes the skill's 5% from the contributor's 60%; paper says 90/5/5.
7. Bond re-pricing after a UNB crash; what counts as an audited, unlinked payer; claim vesting 14 vs 30 epochs.
8. PR #3 itself (§39): earned-only UNB with proof-of-stake seats, not decided; it would replace the 50/30/20 distribution and the "no mint after launch" constitution rule.
9. Archived companion docs (Phase 1 spec, one-pager, investor memo, PRD): keep archived per Draft 50, or restore any.
10. Calculator: the per-route pledge model in `calc/` (`pledge.*`) predates the per-wallet bond; its numbers for listing/holding pledges are history until a bond model is added.
11. **D-story: settled by §41** (27 Oct). USDC is the operating currency; UNB is the bond a wallet locks to work.
12. **D-own (new, §41.4).** With pay in USDC, a contributor gets no UNB from its work unless it buys some. Whether the rewards reserve, or PR #3's earned-only release, gives earners UNB for paid use from unrelated payers.

## 41. USDC is the operating currency; UNB is the bond you lock to work (owner, 2026-10-27; settles D-story; supersedes "settled in UNB" in §33, §34 and Draft 56)

Owner, 27 Oct 2026: "okay update it yes", on the recommendation "make USDC the operating currency and UNB the bond you lock to do work". The question was whether UNB should be the only operating currency, judged against the reading pack of 26 Oct 2026 (Ostrom; Buterin; token-economics papers 01–27). Draft 56 already set prices in dollars and settled them in UNB, and its Table 23 already found that USDC fees and a USDC bond do fraud deterrence, Sybil pricing and paying sites as well or better than UNB. This rule moves payment to where that table points, and returns to the §14 model, "paid in anything, staked in the token" (Livepeer, §16.2).

### 41.1 The rule

- **Prices** for route details, skill calls and opt-in execute prices are set in dollars and **paid in USDC**. Nothing is converted and no price feed sits on the payment path. The floor is USDC's smallest unit ($0.000001); the client's suggested default of about $0.01 a detail fetch stays a recommendation.
- **Deposits, agent caps, vouchers, receipt lines and claims are in USDC.** The Settlement contract holds USDC (the ERC-20 on Arc) deposits; withdrawals still wait two epochs.
- **Splits unchanged:** 60 / 30 / 5 / 5 for detail fees (contributor / website escrow / buy-and-burn / platform) and 90 / 5 / 5 for skill calls and execute prices. Contributors, website escrow, skill authors and the platform are paid in USDC. Shares round down to USDC's smallest unit and the burn takes the remainder, as before.
- **The burn share** is paid in USDC, swapped for UNB through the routed pool at claim time, and the UNB is burned. Funded from fees, this is a buyback: disclose it as one, and take the legal check of §20.5 before launch.
- **Holders' 10% of a failed line** (§38) is paid in USDC. D-holders stays open.
- **Write fees** are paid in USDC, from the writer's deposit or its first claim batch: gas at cost plus the relayer's margin. Arc's gas is USDC, so reimbursement is exact and needs no time-weighted price.
- **UNB has four jobs:**
  1. the **entry bond**: one per wallet that lists or holds routes, in UNB, priced by the network as decided (§33.2, §38.3); seats need it;
  2. **forfeits**: a bond forfeited for provable fraud is burned;
  3. the **buy-and-burn** above;
  4. **ownership**: the treasury, the reserve and the public pool.
  Holding UNB pays nothing. Pay goes to work, never to stake (`payout_ignores_stake`, unchanged).
- **Zero-stake start (§38.3) in USDC:** while a wallet is short of its bond, half of each USDC claim is withheld, swapped for UNB through the pool and locked in its bond until the bond's price is met.
- **Claim vesting (14 epochs, §33):** claims vest in USDC. Unvested USDC forfeited for proven fraud is swapped for UNB and burned, so that nobody profits from a forfeit. Proposed detail; the owner may prefer refunding the payers.
- **Onboarding:** trial credits and sponsored writes are denominated in dollars and paid in USDC, funded by the reserve selling UNB under the same daily budgets.
- **Auto-buy** is needed only for a bond posted up front and for anyone who wants UNB. Paying for calls never touches the pool.
- **On screen:** prices, balances, budgets and caps are exact dollar amounts, not estimates. Only the bond is shown as a dollar estimate at the pool's time-weighted price.
- **Wording.** Say "workers are paid in USDC, and lock UNB to be allowed to work." Never "a staking token whose stakers are paid in USDC": that is passive yield, which the design does not have and which reads as a return promise.

### 41.2 Why (the reading pack)

1. **Spending creates almost no lasting demand.** A token used only to pay is held for seconds (Buterin 2017, "On medium-of-exchange token valuations", pack 1/07; Samani 2017 on velocity, 2/15). Auto-buy makes velocity close to infinite: every call is buy, pay, claim, sell.
2. **Value and security come from locked capital, not payment flow** (Gans and Gandal 2019, 2/04; Samani's velocity sinks). UNB's job is the bond.
3. **UNB-only makes everything reflexive.** Payments, earnings and bonds in one token rise and fall together: in a crash, income falls, earners sell, and the price falls further (Liu, Makarov and Schoar 2023 on Terra, 2/27). `calc` Q1: a UNB bond is worth 22% of a dollar bond after an 80% fall. Paying workers in USDC takes their income out of that loop.
4. **Friction on the hot path.** At the 4% pool fee, a buy-pay-cash-out round trip keeps at most 92.16% (`round_trip_cost`), and every payment moves a thin pool. USDC payment removes both, and removes the "never claim stable dollar prices" disclaimer.
5. **No oracle on the payment path.** Multi-block manipulation of a thin pool's time-weighted price is cheap (Mackinga et al. 2022, 2/12). The price feed now matters only for sizing the bond.
6. **Catalini and Gans (2018, 2/14):** the test is what the token does that USDC cannot. Paying for things isn't it; bonding the commons and giving its builders ownership is.
7. **Our own precedent work said the same** (§16.1): Sia's demand failed because users had to hold a volatile token, and real use came through wrappers that billed in dollars.

### 41.3 What this reverses

§15 (18 Oct) moved payment to UNB so that a node could "make money / UNB to use it later". The same loop works in USDC: a node spends its USDC earnings on its own calls. §17's "prices set in UNB" was already replaced by dollar prices (§33/§34, C9); this rule removes the remaining UNB settlement.

### 41.4 Costs, and what stays open

- **USDC can be frozen by its issuer.** Payments now depend on Circle, as Arc's gas and validators already do. Disclose it with the other residual dependencies.
- **Less pool volume.** The pool fee and the company's flat 3% (D-fee3) now earn only on bond buys, burns, onboarding sales, cash-outs and trading, not on every call. The company's main income becomes the 5% platform share, in USDC. **Conflict of interest, recorded:** a fee on UNB volume must never be a reason to route payments through UNB. D-fee3 (flat 3% vs the pool fee paid pro rata to liquidity providers) is narrowed, not settled.
- **Measured with `calc` (unit = usdc, 27 Oct):** the company's take falls from 17.60% to 5.35% of paid volume, so covering $15k a month needs about $280k a month of paid fees instead of $85k (P5). With less paid demand buying UNB, Q2's deadline for paid demand moves from month 29 to month 20. A customer's $1,000 top-up now loses nothing (P6 holds). Bond buys, onboarding sales and cash-outs are not counted, so the take is a floor.
- **D-own (new).** Draft 56 Table 23: "USDC pays for work; it cannot give a share." With pay in USDC, contributors get no UNB from their work unless they buy it. Whether the reserve, or PR #3's earned-only release (§39), gives earners UNB for paid use from unrelated payers is open. If PR #3 is taken, its release must stay bounded by the burn as `wash_bound` requires.
- **The bond is still in UNB,** so its deterrent falls with the price (Q1). Re-pricing after a crash, and sizing from earnings rather than price (Mackinga), stay open (§40.3 item 7).
- **Proofs.** The split, claims, self-payment, bond and supply theorems in `formal/UnbEconomy.lean` are over integer units and now read in USDC's smallest unit for payments; none changes. Self-payment no longer pays the pool fee each way, so the wash bounds are exactly the shares lost (`wash_never_free` still holds: the burn is always lost). `dollar_cost_follows_price` and `round_trip_cost` no longer describe calls; they describe the bond and cash-outs.
- **Code (not in this repo).** Settlement deposits become USDC; the `feat/split-60-30-5-5` branch in the client repository needs the same pass.
- **Website.** Update after this lands on main; publishing is a separate step.

## 42. Ownership through bounties: UNB reaches builders when buyers pay for the map to grow (owner, 2026-10-27; settles D-own; values proposed)

> Superseded by §80 (2026-11-02): a bounty is now a bounty stake any UNB holder posts, released only by the poster's own passed paid call; the 90/5/5 payout to the first qualifying builder, the reserve match (§42.4) and the posting-fee question are retired.

Owner, 27 Oct 2026, on how contributors come to own part of the map now that work is paid in USDC (§41.4, D-own): "it should be fixed supply 1B but dependent on bounties circulated and rewarded initially by buyers." Read as follows. Using the map is paid in USDC (§41). Growing the map is paid in UNB, through bounties that buyers fund. The fixed supply of 1,000,000,000 UNB stays. Nothing is minted. The rewards reserve releases UNB only as bounties are paid. This brings back Draft 50's bounty proposal with the fixes its red team named (whitepaper Annex D, "Bounties for missed requests"; `archive/reviews/redteam-2026-10-26-draft50.md`, S4 and S4b).

### 42.1 The rule

- **Posting.** A buyer whose request no entry answers can post a bounty: the intent, the site if known, an amount and a deadline. The amount is in **USDC**, held in escrow in Settlement. Bounties on the same intent stack, each funder's part with its own deadline.
- **Paid on fetch, to the first builder.** A funder's part is paid when that funder first fetches an entry for the intent that was listed after its bounty, whether or not the use passes. It goes to the entry with the **earliest listing root** for that route identifier, so a re-encrypted copy listed later can't take it. This fixes S4b, where the funder was its own judge and could mark the use failed and take its money back. A part not paid by its deadline is refunded to its funder **in USDC**. This fixes the customer-funds problem of refunds in UNB.
- **Paid out in UNB.** At payout the escrowed USDC is swapped through the pool for UNB and split **90 / 5 / 5**: 90% to the builder in UNB, 5% burned, 5% to the platform. This is how buyers' money becomes builders' ownership. Buyers fund bounties at first. Builders who hold UNB may post bounties too, and that is how it circulates.
- **The reserve's match, bounded by the wash proof.** The rewards reserve adds UNB worth at most **m = 5%** of each paid bounty, at the pool's time-weighted price, under a daily budget. With m no larger than the burn share b, a self-funded bounty never profits: the funder pays the pool fee and the 5% burn and gets back at most 5% (`wash_bound`: a release worth v per faked dollar is safe if v ≤ b). Draft 50's farmable match is gone: there is no cap per bounty to farm and no "other wallet" condition, and the rate is bounded per dollar.
- **Bond first.** Bounty UNB fills the builder's entry bond before anything else. A wallet short of its bond gets it filled by bounties as well as by the withheld half of its USDC claims (§41.1).
- **Constitution.** The permanent rule that "the rewards reserve never matches earnings" stands. A bounty is payment for work not yet done, not earnings, and its match is bounded by the burn. Draft 50's line "the rewards reserve never funds bounties" is replaced. The reserve now has two jobs: onboarding and the bounty match. Its life is no longer limited to 24 months; it ends when the reserve is spent.

### 42.2 Why

- **Ownership goes to whoever builds what is missing.** Per-use payment in USDC pays for the map that exists. A bounty pays for the map that doesn't exist yet, the under-supplied part of a commons (Samuelson 1954, Olson 1965). Paying it in the commons' own asset gives builders a share of what they built (Catalini and Gans 2016, cutting the cost of networking; Sockin and Xiong 2022 on tokens bootstrapping a two-sided network).
- **Demand for UNB comes from work, not holding.** Each bounty buys UNB with a buyer's USDC at payout. No yield, no price floor, no return is promised.
- **Supply follows use.** The reserve releases only against bounties that buyers paid for, at most 5% of their value. Faked bounties can't draw it profitably.

### 42.3 Open

- Values: m (proposed 5%, the maximum the wash bound allows), the daily match budget, the deadline range, a minimum bounty.
- A funder can have a route mapped and never fetch it, then take its refund at the deadline. The builder bears that risk, and the route still exists for others. Options: a small non-refundable posting fee, or partial payout on listing.
- The swap at payout pays the 4% pool fee; disclose it.
- Proofs: `bounty_self_funding_loses` (a self-funded bounty loses at least the pool fee whenever m ≤ b) to add to `formal/UnbEconomy.lean`. The rating simulation (`sim/rating-2026-10-27/`, PR pending) should add bounty farming.
- The new paper "Unbrowse: a proposal to index the agentic internet together" (§43, 27 Oct) presents this rule as proposed.

### 42.4 The match is measured on the UNB the bounty bought (27 Oct, from the proofs)

The Lean proofs (whitepaper A22, `formal/UnbEconomy.lean` §11, 80 theorems) found a leak in "5% of each paid bounty". Measured on the dollars posted, a funder that is also the builder, the platform and the pool's only liquidity provider gets back $1.002 for a $1 bounty at the 4% fee, because the pool fee comes back to it (`bounty_posted_match_leaks`). Measured on the UNB the bounty bought, no funder profits at any fee (`bounty_bought_match_never_profits`). So the match is at most 5% of the UNB bought. Example: a $20 bounty buys about $19.20 of UNB; the builder gets about $17.28, $0.96 is burned, $0.96 goes to the platform, and the match adds up to $0.96. Also proved: `bounty_self_funding_loses` (with m ≤ b, a self-funding builder loses at least the pool fee) and `bounty_match_over_burn_profits` (with m > b it profits).

## 43. The proposal paper and its public versions (owner, 2026-10-27)

Owner asked for "another whitepaper and article for X and unbrowse itself called Unbrowse: A proposal to collectively index the entire agentic internet", focused on the economy and the commons in Ostrom's terms, on how the incentives line up, and on proposing the token and why it is needed, "akin to how eth did theirs".

- **Paper:** `src/proposal.html` → `unbrowse-proposal.pdf`, "Unbrowse: A Proposal to Index the Agentic Internet Together", 27 Oct 2026; retitled the same day by the owner to "On Indexing the Entire Internet for Agents". It argues from the commons (Ostrom), two currencies with two jobs (USDC to use the map, §41; UNB to grow it, §42), why a token is needed (ownership by builders, a bond in the commons' own asset, funding the start, a point to coordinate on) and what it is not (not money for calls, not a yield, not a vote, not a promise). It also lists the weak points. The whitepaper wins where the two differ.
- **X article** (`notes/x-article-2026-10-27.md`, ready to paste) and a **site page** (`/commons` on unbrowse.ai, landing repo, committed and not deployed). Public copy follows the writing rules: no Arc or Circle by name, no business strategy, no return, yield or price language.
- The paper proposes the 26 Oct launch rule: the mainnet token comes only after a measured month of outside payers. D-tge stays OPEN until the owner decides.

## 44. Rating and refund mechanisms: simulated (2026-10-27; proposed, nothing adopted)

The owner asked whether callers could be paid for agreeing with the consensus on whether a route works ("that way it can't attack"), then to "look at all ideas and simulate with them all, dig for more too". Branch `proposal/rating-mechanisms-2026-10-27`, folder `sim/rating-2026-10-27/`: `LITERATURE.md` (33 mechanisms with sources), `sim.py` (20 mechanisms, M0–M19, as plug-ins), `run.py`, `results.json`, `tables.md`, `README.md`. 1,870 seeded runs. Run: `~/.local/bin/uv run sim/rating-2026-10-27/run.py` (about 9 minutes; numpy and scipy through uv). The baseline matches §28: 2.1% of honest payers refused (target about 2%) and a careful cheater avoids 16.0% of fees (target 17–18%). The combination stage was re-run on 27 Oct with identical results.

### 44.1 Findings (modelled, on assumed inputs)

1. **No reward makes checking pay.** A semantic check costs about $0.002, 20% of a $0.01 fee. The wash bound caps any reward at 5%. Diligent callers settle at 8–18% under every mechanism and from every random start. Paying for agreement (Schelling rebates, correlated agreement) is overhead or noise, and above 5% it breaks the wash bound. Design for a lazy majority instead: weight the few who check, and add checks that don't depend on raters.
2. **At the baseline, a lazy majority keeps wrong data on top for free.** Recommended combination C6 cuts wrong data used from 1.46% to 0.53% of calls (−64%), days a wrong entry stays on top from 8.4 to 2.1, revenue lost to false failures from 7.8% to 1.1%, and a cheater's or rotator's avoided fees from 16.0% / 20.9% to 2.7% / 5.9%. Overhead 2.6% of volume, from the platform's 5%. C6 = commit-reveal reports (M7) + canaries on 5% of public fetches (M3) + a refund gate on each payer's Dawid–Skene false-fail rate (M16, τ = 10%) + rebuttal by concurrent passes on the same shape hash (M12) + declared faults (M13) + escalation-bond re-runs for public routes (M18).
3. **A fixed minimum count opens a rotation gap.** Chargeback-style cohort thresholds with N_min let a fresh $0.20 identity false-fail N_min lines before it is flagged: rotation avoidance rises to 35.8% (66.7% at N_min = 100). M16 plus rebuttal closes both gaps.
4. **Backfires:** pairwise discount (M14), Peer Truth Serum (M17), distinct-payer weighting (M5), platform-funded first-dissent bounties (M4, which poisoners can farm) and caller spot checks (M19). Reasons in the README.
5. **Bought rank is open.** Paying to push a working new entry to the top earns back about $0.22 per faked dollar in every scenario, because rank is sticky. The Lean bound covers the payment, not the rank it buys. Demoting a good signed-in route costs $0.17–$2.96, because a paid line rated bad isn't covered by the verified-person rule, which applies only to failed lines. Candidate rule change, not simulated.

### 44.2 What flips the findings

C6 beats M0 in every sensitivity row. A $0.005 check cost lifts C6's wrong data to 2.44%, against M0's 5.37% at that cost. With a semantic catch rate of 0.6, canaries wrongly refuse 8.1% of diligent payers. τ = 5% refuses 16.4% of diligent payers, and τ = 20% lets cheaters avoid 6%. Canaries at 10% use the whole platform share.

### 44.3 Limits

Drift rates are unmeasured. Attackers don't adapt to the mechanisms. Callers carry no moral cost, so 51% of failure claims are false, against about 20% friendly fraud in card disputes. Read the ordering of mechanisms, not the absolute levels. Canaries and re-runs reach public routes only.

### 44.4 For the owner

Whether to adopt C6 (or parts of it) into the rules; the rank-boost gap; extending the verified-person rule to paid lines rated bad. The proposal paper (§43) reports these findings as modelled.

## 45. Selling key shares: what traceable secret sharing covers, and what it doesn't (research note, 2026-10-27; no rule change)

Owner asked to "go all 3" on the gap fixes: write traceable key shares into the spec as research. The gap: three of a route version's five holders can collude, or be bribed, to rebuild the key and leak the route (Bonneau 2016, "why buy when you can rent"). The papers say "secrecy is not promised".

### 45.1 The literature

- **Goyal, Song, Srinivasan, "Traceable Secret Sharing and Applications", CRYPTO 2021** (eprint 2021/871). Introduces t-of-n secret sharing in which servers that sell their shares can be traced, with evidence a court could examine. Shares are quadratic in the size of the secret.
- **Boneh, Partap, Rotem, "Traceable Secret Sharing: Strong Security and Efficient Constructions", CRYPTO 2024** (eprint 2024/405). Two constructions, extending Shamir and Blakley, with shares only twice the size of the secret. Tracing needs only black-box access to the reconstruction box R, one successful query in the Blakley-based scheme. **The model:** f < t corrupt servers build a box R that, given t − f more shares, outputs the secret. The tracer queries R and names the f servers.
- Follow-ups: a scheme based on the Chinese remainder theorem (Hoffmann, 2024), general access structures, threshold VRFs. Not checked in detail.

### 45.2 Fit for Unbrowse: partial

- **Not covered: the attack that matters.** With t = 3 colluding holders, f = t. They rebuild the key themselves and can publish the route body. No box exists to query, and a plaintext route carries no trace of whose shares made it. This sits outside the model of both papers by construction: whoever can reconstruct a secret can publish it.
- **Covered: partial leaks.** One or two holders selling shares to a buyer who gets the rest elsewhere would be traceable if the buyer exposes a reconstruction service. Tracing a leaked share to a holder is a signed, checkable fact, so it could count as provable fraud and burn that holder's bond. Cost: shares twice the size of the key, about 32 bytes more each. Negligible.
- **The alternative that does fit: fingerprint each fetched body** (traitor tracing, Chor, Fiat, Naor 1994; collusion-secure fingerprinting, Boneh and Shaw 1998). Each paid fetch would get a body with harmless, payer-specific variations, such as the order of optional parameters, header case, or equivalent encodings. A leaked plaintext would then name its fetcher, though not the holders. Open questions:
  - whether routes have enough harmless variation (many are short);
  - whether variations stay harmless across sites;
  - how a contract can check a trace without revealing the fingerprint key.
  Research, not a rule.
- **The economics stay the main defence.** What one leak reveals is what one paid fetch shows, about $0.01. The real threat is copying the whole map, and that needs control of many holder sets. Ring positions are fixed at H(agentId), and a seat needs a record built from paid receipts, so capturing many sets costs many funded identities (red team S2; seat theorems in `formal/UnbSeats.lean`).

### 45.3 What changes

Nothing in the rules. "Secrecy raises the cost of copying and is not promised" stays. Candidate research items for after the pilot:
1. Boneh–Partap–Rotem shares for partial-leak tracing, with tracing counted as provable fraud.
2. A feasibility study of per-fetch fingerprinting on the 641 registry sites: how many routes carry at least 20 bits of harmless variation.

## 46. Fixes for the open gaps: simulated and calculated (2026-10-27; proposed, nothing adopted)

Owner: "ok go all 3", on (1) simulating fixes for bought rank and cheap demotion, (2) calculating holder pay and capacity after a crash, (3) researching traceable key shares (§45).

### 46.1 Bought rank and cheap demotion (`sim/rating-2026-10-27`, PR #6; M20, M21, C16)

- **M20, rank on rate with an incumbent prior.** Rank by weighted pass rate shrunk toward a prior, never by volume or pick share. A challenger takes the default only if a one-sided test says it beats the incumbent by δ = 0.02 at 95% confidence; ties go to the earliest listing. Switch evidence counts only from wallets not linked to the contributor in the payment graph.
- **M21, against demotion.** (a) Bad ratings on paid lines count in shared reputation only from verified persons. (b) Shape-hash rebuttal: a bad rating is void if other payers, not flagged by canaries, passed the same version with the same shape hash in the same window. (c) Hysteresis.
- **C16 = C6 + M20 + M21(a, b), without hysteresis**, 20 seeds:

| | M0 | C6 | C16 |
|---|---|---|---|
| Bought rank, profit per faked $ | +$0.22 | +$0.27 | −$0.00 [−0.13, +0.10] |
| Demote a good route 7 days, signed-in / public | $1.36 / $1.36 | $1.36 / fails 55% | fails 95% / 85% (> ~$23) |
| Wrong data used, % calls | 1.46 | 0.53 | 0.52 |
| Days wrong entry on top (median) | 8.4 (4.8) | 2.1 (1.0) | 2.4 (0.9) |
| Diligent refused | 2.5% | 2.2% | 2.3% |
| Overhead | 0 | 2.6% | 2.6% |

- **Real improvements still win.** A new entry truly 10 points better holds the default for 7 days after a median 43 days under C16, against 32 under M0 and 49 under C6. At 5 points better: 53 days, against 47 and 75. Hysteresis on the ranking score freezes improvements (71 and 112 days), so it is dropped.
- **What it depends on.** The bought-rank fix needs the payment graph to link a self-payer's wallets. C16 ranges from +$0.13 per faked $ with no link detected to −$0.33 at 95%. Counting switch evidence only from exploration picks removes that dependence (−$0.39) but costs about 0.3 points of wrong data.
- **Shape-hash rebuttal does the anti-demotion work and has a price.** It voids 61% of true catches of subtly wrong data inside C16, and 87% without canaries. On its own it doubles wrong data (1.48% → 3.14%). It is safe only alongside canaries, declared faults and re-runs.
- **Verified-only bad ratings (M21a) alone** lift demotion cost only to $1.68: bribing verified payers (assumed $0.02 a vote) is cheaper than buying identities.
- **Still open:** keeping a bad *signed-in* route on top costs $0 in every scenario, C16 included.
- **Checking still doesn't pay.** No check cost from $0.0001 to $0.002 (1–20% of the fee) makes diligent checking the majority from the fixed start; it peaks at 39%. From random starts it wins in only 1–2 of 10. DMI, correlated agreement or a 5% rebate change nothing. Cheap checks still cut wrong data: at 1% of the fee it falls to 0.28% under C6. A ~$0.0001 on-node classifier is an assumption.

### 46.2 Holder pay and crash-time capacity (`calc/`, `calc/PROPOSALS-2026-10-27.md`; H1, H2, B1; off by default)

- **55 / 30 / 5 / 5 / 5** (contributor / website / burn / platform / serving holders). Share of fetches on held routes: 0% → 96.3% in E6's mature market. On the default demand path: 67% at month 6, 77% at 12, 94% at 24, 100% at 36; 90% from month 21 (about $5.7k a month paid). At low demand ($20 a month): about 40%. Holding cost is assumed at $0.003 per route-month (unmeasured); 90% held at month 12 needs ≤ $0.00054. Contributor pay falls 8.3%, and the map is 7,602 routes at month 60 instead of 7,910. The wash bounds hold: owning the holders now recovers 5 points. Company take is unchanged at 5.35%. Copying the map by padding costs $3.85 instead of $0.05 (N2). Variant 60/30/5/5 plus a separate holder price breaks the wash bound (burn 4.76% per paid $) unless the burn also applies to the holder price.
- **Capacity scaled by the bond's dollar value.**
  - The "whole" form (all capacity scaled) brings an attacker's post-crash capacity per bond dollar from 5× back to 1×. An honest fresh wallet loses 14.9 capacity-days after −80%, and a day-60 wallet refills in 2 days.
  - The "earned" form leaves fresh wallets at 5×.
  - Two traps:
    - "Whole" with the zero-stake start deadlocks: no bond, no capacity, no way to fill it. It needs the $2 base exempt or a posted start (D-bond).
    - Scaling against the network's *current* bond price can be griefed: 1,000 joins push the price to $72.50 for 25 days. Scale against the price at posting instead.
- **The crash risk was overstated (Q1's 22%).** Since §41 most of what fraud costs a working wallet is its unvested USDC: $374 at day 60 against a $10 bond. A crash changes its deterrent about 2%. Q1's 22% applies to the bond alone, which matters mainly for fresh wallets.
- **Spec and calculator disagree on failed lines.** Spec §41.1 says failed lines pay holders 10% (§38); the calculator reads the holder share from the split (0 under 60/30/5/5, 5% under 55/30/5/5/5). Settle with D-holders.

### 46.3 For the owner

1. Adopt C16 as the rating and refund rule set, with explore-only switch evidence if payment-graph linking can't be shown in the pilot.
2. Adopt 55/30/5/5/5, which settles D-holders and the failed-line share.
3. For crash-time capacity: "whole", scaled against the bond's price at posting, with the $2 base exempt for wallets under 30 days old, or wait for D-bond.
4. Measure in the pilot: holding cost per route-month, payment-graph link recall, semantic check cost.

## 47. Adopted: the C16 rating and refund rules, 55/30/5/5/5, capacity after a crash, pilot measures (owner, 2026-10-27; supersedes the parts of §33, §38, §41 and §42 named below)

Owner, 27 Oct 2026, on §46.3's four items: "adopt all". The simulation (`sim/rating-2026-10-27`, PR #6) and the calculator (`calc/PROPOSALS-2026-10-27.md`) are the evidence. Values are proposed; the pilot tunes them.

### 47.1 Rating, refund and ranking rules (C16)

1. **Reports hidden until the epoch closes.** Pass/fail reports and ratings are committed during the epoch and revealed after it (commit-reveal), so nobody can copy the visible consensus.
2. **Canaries on public routes.** 5% of fetches of public routes are known-good or known-bad responses planted on purpose. A payer that misreports a canary loses rating weight and, for a while, its refund right. Planting costs about 2.6% of paid volume and is paid from the platform's 5%, which leaves the platform about 2.4% net. The split's share is unchanged; the company's net protocol income falls by that much. Each epoch's canary set is committed on-chain before the epoch and revealed after, so anyone can check that the canaries were what they claimed. Canary operator: a disclosed role, the platform at first; a trust point, disclosed.
3. **Refund gate on the estimated false-fail rate.** Each payer's false-fail rate is estimated from public receipts by Dawid–Skene (rater confusion matrices fitted jointly with each route version's latent truth). A payer above **τ = 10%** loses the refund right and pays on fetch. The fixed 25% failure-rate cap stays as a backstop. The estimate is computed by clients and index nodes from public receipts. Holders and contributors apply it when deciding whether to honour a payer's refund right, as merchants drop customers with too many chargebacks (§27.3); the contract keeps only the 25% cap.
4. **Rebuttal by concurrent passes.** A contributor voids a failure claim when payers not flagged by canaries passed the same route version with the same shape hash in the same window, and the claimant had earlier passes on it (after Visa Compelling Evidence 3.0). Only hashes are compared, never content, so it works for signed-in routes.
5. **Declared faults.** A contributor that marks its own route version broken soon after the first failure loses less reputation than one whose breakage payers catch (after Filecoin's declared vs undeclared faults). A site change is a no-fault draw; poisoning is not.
6. **Escalation re-runs on public routes.** Anyone may challenge a public route version with a bond. Each counter-challenge doubles the bond (after Reality.eth). Once the bond exceeds the cost of re-running, the dispute is settled by re-running the call, and the loser forfeits its bond (burned).
7. **Ranking on rate, with an incumbent prior.** Entries for a route are ranked by weighted pass rate, shrunk toward a Beta prior, never by volume or pick share. A challenger takes the default pick only when a one-sided sequential test shows it beats the incumbent by **δ = 0.02** at **95%** confidence; ties go to the earliest listing. Switch evidence counts only from payers not linked to the challenger's contributor within two hops of the payment graph. If the pilot measures link recall below about 0.5, switch evidence counts only from exploration picks.
8. **Bad ratings need corroboration.** A bad rating on a paid line counts in shared reputation only from a verified person (extending §38's rule for failed lines). It is void under the shape-hash rebuttal of item 4. No hysteresis on scores: it froze real improvements in the simulation.

Modelled effect, 20 seeds (C16 against Draft 58's rules):
- wrong data used falls from 1.46% to 0.52% of calls;
- a subtly wrong entry stays on top 2.4 days instead of 8.4;
- bought rank earns −$0.00 per faked dollar instead of +$0.22;
- demoting a good route fails in 95% (signed-in) and 85% (public) of seeds, against $1.36 before;
- 2.3% of diligent payers are refused (2.5% before);
- overhead is 2.6%.

Known costs:
- The rebuttal voids 61% of true catches of subtly wrong data. It is safe only with items 2, 5 and 6 in place.
- The bought-rank fix leans on payment-graph links.
- Keeping a bad signed-in route on top still costs $0.

### 47.2 Split 55 / 30 / 5 / 5 / 5 (settles D-holders)

- **Route detail fees:** 55% contributor, 30% website escrow, 5% buys and burns UNB, 5% platform, 5% the holders that served the use (split among them). Supersedes the 60 / 30 / 5 / 5 of §33 and §41.
- **Failed lines:** a payer with the refund right pays nothing to the contributor or the site for a failed use, but still pays the serving holders their 5%. Failing is never free. This replaces §38's 10% and settles the spec/calculator conflict (§46.2).
- **Unchanged:** skill calls and execute prices stay 90 / 5 / 5. The bounty payout stays 90 / 5 / 5 (§42).
- **Wash bounds** (calculator; the Lean restatement follows) — the loss per fake payment by what the faker owns:
  - route only: at least 45%;
  - route and site: at least 15%;
  - route, site and holders: at least 10%;
  - everything: at least the 5% burn.
  The burn stays 5%, so `wash_bound` and the 5% caps on any reward are unchanged.
- **Company take** is unchanged: the platform's 5%.
- **Modelled:** keys are held on 96% of fetches in a mature market and 90% from about month 21 on the default path. At low demand it is about 40%. Holding cost is unmeasured (assumed $0.003 per route-month).

### 47.3 Capacity after a crash

- **The rule.** A wallet's capacity ($2 a day plus 0.2 × its clean fees, §33) has its earned part scaled by min(1, P_now / P_posted). P_posted is the UNB price at which each part of the bond was posted or filled. P_now is the pool's time-weighted price over a **7-day** window, longer than the price feed used elsewhere, so it is harder to move.
- **Under the zero-stake start (§38.3)** the $2 base needs no bond and is not scaled. Scaling it would leave a new wallet with no capacity and no way to fill its bond (§46.2). **If D-bond settles on a posted start, the whole capacity is scaled.**
- **Effect.** After a crash a wallet takes less work until it tops up, from half of each USDC claim. Nothing is sold or seized. It is measured against the price at posting, never the network's current bond price, which a burst of joins can push up for weeks (§46.2).
- **Open:** whether anyone can profit from pushing the TWAP down to cut rivals' capacity. The 7-day window and the pool's depth bound it; the pilot measures it.

### 47.4 The pilot measures

Holding cost per route-month; payment-graph link recall for self-payers; the semantic check's cost and catch rate; whether workers learn to spot canaries; the share of failure claims that are false; how fast contributors relearn. Each feeds a value in Annex B.

### 47.5 Propagation

Whitepaper Draft 59, economy Draft 46, `formal/` (the split and failed-line theorems restated for 55/30/5/5/5), `calc/` (default split), arXiv, the proposal paper, the X article, and the site.

## 48. Limits in pure UNB; founder majority at launch, distributed to indexers; the 20% reserve for bounty rewards (owner, 2026-10-27; values from the launch simulation; supersedes §47.3 and the dollar anchors of §33 and §38)

Owner, 27 Oct 2026:
- asked whether limits could be "tied to tokens … reduce friction and reward earlier users";
- on the two-part bond recommended in reply (UNB plus a small USDC deposit), answered: "nah it should be pure UNB - simulate the start of the network with me owning majority of unb and distributing it to indexers over time - so its trusted at low costs initially - i am allocating 20% to rewards for bounties".

### 48.1 Decided

- **Limits are in UNB, with no dollar anchor and no price feed.** The entry bond is a number of UNB, priced by the join-rate rule in UNB (§33.2's rule, unit changed). Onboarding budgets are in UNB per day. §47.3's crash scaling is dropped: with no dollar anchor there is nothing to scale against. Capacity stays as §33 sets it, measured in fees earned. Fees and prices stay in USDC (§41).
- **The founder holds the majority of UNB at launch and distributes it to indexers over time.** Early on, trust comes from the founder's own bonded seats and listings, at low cost to everyone else. It passes to indexers as they earn UNB. Disclosed as a concentration (§23) and a trust point.
- **The 20% rewards reserve goes to bounty rewards.** It replaces "onboarding plus the bounty match" (§42) as the reserve's main job.

### 48.2 For the launch simulation to settle (`sim/launch-2026-10-27/`)

- The allocation table: the founder's share at launch, the float in the public pool, the treasury.
- The distribution schedule and how the reserve pays bounties: founder-directed bounties paid on pass with the founder as trusted evaluator, or a match on buyer-funded bounties within `wash_bound`'s 5%, or both in phases.
- The bond size in UNB, and what a fake identity costs over time when an attacker must buy UNB from a thin pool (the AMM buy cost is convex, Adams 2020).
- When the founder's share of bonded stake and seats falls below 50% and 33%.
- Pump and crash behaviour without a dollar anchor: newcomers' cost in dollars after a pump, attack cost after a crash.

### 48.3 Known risks, to measure rather than assume

- A founder majority is a single point of trust and of failure. Holders and buyers rely on the founder until distribution is well under way.
- Pure-UNB bonds get cheaper in dollars after a crash. What still protects them is how much UNB is on the market.
- A rising price raises newcomers' entry cost.
- Founder-directed bounties depend on the founder's judgment. A route the founder approves can be junk, and nobody else checks.
- Securities exposure: a founder majority sold or distributed for work (Sia's siafunds settled with the SEC, §16.1). For counsel before launch.

## 49. Launch settings adopted from the launch simulation; two proposed changes rejected (owner, 2026-10-28; settles §48.2)

> Superseded in part by §80 (2026-11-02): the founder-posted, founder-judged reserve bounties, their phases, reward, daily cap, submissions, rejection cost, review by record, on-chain reasons and second reviewer group (§49.1 items 6 to 8) are retired. Bounties are stakes any holder posts, with no judge.

Owner, 27 Oct 2026, on the proposal to test three changes in the launch simulation and Lean and to "adopt as §49 if they hold": "ok". One change held and two didn't. This section adopts the simulation's recommended set plus the change that held. Evidence: `sim/launch-2026-10-27/` (README, `tables.md` §1–12; 402 + proposal scenarios × 24 seeds; crosscheck against `formal/launch_defs.json`, 0 mismatches) and `formal/UnbLaunch.lean` (174 theorems; L1–L9, 0 violations). All values are proposed; the pilot tunes them. Every number below is modelled on assumed inputs.

### 49.1 Adopted

1. **Founder share 51% of supply at launch**, including a 10% seed of the public pool. A higher share added concentration without adding security (the founder's share of supply doesn't change bonded stake, seats, bond cost or attack cost).
2. **Earmark, contract-enforced.** The founder's UNB for distribution can move only to indexers, through bounty rewards and seat handovers, never to the pool. The founder's own stake vests by time like the treasury (12-month cliff, 36 months linear). Lean: `earmark_never_to_pool`, `earmarked_only_to_indexers`, `own_released_le_vested`. Without the earmark, at month 12, a founder selling 1% a month:
   - cuts the UNB price from $0.00054 to $0.00034;
   - cuts attack cost (50% capture) from $17k to $10k;
   - cuts copy-only CoC/PfC from 4.58 to 2.92;
   - brings the founder's handover forward from month 43 to month 30.
3. **Bond price is competitive** (one bond per wallet, §33). The join-rate rule in UNB (§48) no longer has a fixed opening price or floor (`bond.open`, `bond.floor`, `bond.resize` retired): the price moves with join pressure. In practice the price falls to its competitive level: organic joins stay below the rule's minimum mean of 20 a day. Newcomer cost: about $48 at month 1, $27 at month 12, $53 at month 36, at the simulation's assumed prices. With the old sizes, an attacker took seats on half the routes for about $318 at month 12.
4. **500 founder seats** posted at the floor at launch, handed to indexers one for one as they complete bonds. The founder's bonded stake falls below 50% at about month 41 and below 33% at about month 42, measured on live (unburned) supply. Burns delay this by 0–4 months (`burn_raises_founder_live_share`). Founder seats can be slashed for provable fraud like anyone's.
5. **Releases matched to delivered bounties**, never on a clock. Time schedules dump UNB into the pool: at month 12, founder share 80% on a 24-month linear schedule gave $0.00016, against $0.00051 matched.
6. **The reserve's 20% pays bounty rewards in two phases.** For the first 12 months, the founder posts and judges bounties: 50,000 UNB a route, at most 137,000 UNB a day, paid on pass with the founder as evaluator. After that the reserve only matches buyer-funded bounties, at most 5% of the UNB bought (§42.4). The reserve is about 31% spent by month 48. The alternative, founder-judged bounties for all 48 months, bonds far more newcomers (73% against 2% filling from bounties at month 12), but keeps the founder as sole judge for 4 years and spends the reserve by month 48.
7. **Bounty review by builder record, with a submission deposit of 10% of the bounty's reward (5,000 UNB on a 50,000-UNB bounty), forfeited on rejection and burned, refunded on acceptance.** Without these, at 2% junk acceptance one farmer with 200 wallets took 75–96% of founder-directed UNB and put the founder under 50% of seats from day one. With them, farming is impossible in the model.
8. **Every founder bounty decision published on-chain** (accept or reject, with the reason), and **a second reviewer group by month 12** from the pilot's named operators.

### 49.1a Allocation (replaces 50 / 30 / 20)

| Holder | Share | Terms |
|---|---|---|
| Founder | 51% | Includes the 10% seed of the public pool (founder is the launch liquidity provider; LP position locked). The remaining 41% splits between UNB **earmarked** for indexers (contract-enforced, §49.1 item 2) and the founder's **own** stake (vests 12 + 36 months). **Settled by §50: all 41% earmarked; the founder's own stake comes from the team share of the 29%.** |
| Rewards reserve | 20% | Bounty rewards in two phases (§49.1 item 6) |
| Treasury and investors | 29% | Vests by time: nothing for 12 months, then 36 months linear |

Fixed supply 1,000,000,000 UNB; nothing minted after launch.

### 49.2 Rejected (proved in Lean, not adopted)

- **Seat bond tied to the UNB the route burns** (req = max(floor, m × burned30)). It meets the sabotage target only at m ≥ about 70–100, but holders fund busy seats only at m ≤ about 13. At m = 10 the newcomer requirement at month 36 rises from $53 to $765. Its one real gain: after a crash at month 18 the requirement rises in UNB (×3.44), so its dollar value keeps 71% instead of 20%. The theorems stay in `UnbLaunch.lean` §7 as a ready option. They apply the floor per seat, but the adopted rule keeps one floor per wallet; per seat would lock 0.16B UNB at launch and 2.8B by month 36.
- **Starter bonds lent by the reserve.** They never help: three accepted 50,000-UNB bounties already fill a 50,000-UNB bond, and under phase 2 nobody earns three after month 12. The theorems stay in §8. If loans ever return, measure the cap against the reserve's launch allocation, not its remaining balance; the latter blocks bounty rewards when loans sit at the cap (`unguarded_reward_breaks_cap`).

- **Partner bonds** (lent only to named, disclosed partners; kept, separate from the rejected starter loans): the 30% cap is measured against the reserve's launch allocation (60M UNB), not its remaining balance, so bounty rewards are never blocked while loans sit at the cap (`unguarded_reward_breaks_cap`).

### 49.3 Open, and disclosed

- **The sabotage KPI** (modelled in §50.2: with withholders removed it crosses at about month 17). CoC/PfC for sabotage falls below 1.5 from about month 14 under every funded bond. The proxy counts a month of the captured routes' fees and ignores removal of withholding holders (C16: off the ring for 1 → 32 epochs). Next: model that removal before treating this as a failure. Slashing for withholding can't be done, because silence can't be proved.
- **Lending markets.** If UNB can be borrowed, sabotage CoC/PfC is 0.87 at month 12. UNB stays out of lending markets by policy; that can't be enforced.
- **The founder is the main trust point until about month 41**: sole bounty judge for 12 months, largest seat-holder, launch liquidity provider. Disclosed.
- **Price moves.** A ×5 pump raises newcomer cost ×4.6; an 80% crash cuts the bond's dollar value ×0.21 and attack cost ×0.19.
- **Low demand.** On the telemetry demand path, sabotage holds at 1.68–1.82 through month 36, but the handover stalls.
- Securities exposure of a founder majority distributed for work (§48.3): counsel before launch.

## 50. The four launch decisions, and removal of withholding holders modelled (owner, 2026-10-28; settles D-bond, D-tge, §49.1a's split and §48.1's onboarding budgets)

The owner said "ok" on 28 Oct 2026 to four proposed settings, and to modelling the removal of withholding holders before the sabotage KPI is judged. Evidence:
- `sim/launch-2026-10-27/s50.py` → `tables-s50.md`: 21 scenarios × 24 seeds. The REC row reproduces §49 exactly.
- `formal/UnbLaunch.lean` §10: 11 new theorems, 185 in the file.
- `crosscheck.py` part 4 against `formal/launch_defs.json` `adopted_s50`: 0 mismatches.

Every number is modelled on assumed inputs. All values are proposed, and the pilot tunes them. **S50** is the §49 settings plus items 1, 2 and 4 below, with withholders removed after a 1-epoch detection lag.

### 50.1 Adopted

1. **The founder's remaining 41% is all earmarked for indexers.**
   - That is 410M UNB, including the 25M bonded in the 500 genesis seats.
   - It moves only as bounty rewards and seat handovers (§49.1 item 2).
   - The founder's personal stake comes from the team share of the 29% treasury and investor allocation, and vests 12 + 36 months. The team/investor split of that 29% is a cap-table matter, not a protocol rule.
   - Lean: `full_earmark_own_zero`, `full_earmark_releases_nothing`. With nothing of its own, the founder releases nothing to the pool or to anyone, ever.
   - Correction, recorded: the proposal said the §49 run distributed the whole 41%. It did not. REC kept 10% of supply as the founder's own (`founder_keep` 0.10) and distributed a 285M pot.
   - Sim (S50 vs S50 with 10% kept):
     - the handover is unchanged: bonded stake < 50% at m41, < 33% at m42–43;
     - security, price and bond cost are unchanged, because the earmark already stopped the 10% from being sold;
     - the pot is 385M against 285M. 13% is distributed by m12 and 81% by m48 (about 312M UNB, against 276M), leaving about 73M undistributed at m48.
2. **D-bond: listing needs no bond; a holder seat needs the full bond posted.**
   - The zero-stake start (§38.3) stays for listing: bounty UNB first, then half of each USDC claim, fill the bond.
   - A wallet takes a key-share seat only when its bond is complete.
   - Lean: `seats_stake_ge`. m seat holders have at least m × floor at stake, all forfeitable for provable fraud.
   - The §49 simulation already counted only full bonds as seats, so no number changes.
   - What stays exposed: a listing wallet short of its bond has only its unvested earnings and withheld claims at stake.
3. **D-tge: the token launches on four gates, not on a date.** All must hold:
   - (a) at least 50 distinct paying wallets in one calendar month that neither the founder nor the named operators run or fund, with their paid volume published from claimed receipts;
   - (b) the earmark and settlement contracts audited, and checked against the Lean definitions (`formal/launch_defs.json`);
   - (c) a legal opinion on the founder distribution and the buy-and-burn (§48.3);
   - (d) the pilot measures of §47.4 in, at least holding cost per route-month, payment-graph link recall, the semantic check's cost and catch rate, and whether workers learn to spot canaries.

   This replaces the 24 Oct plan of a token on 29 Oct 2026.
4. **Onboarding budgets in UNB:**
   - at most 50,000 UNB a day in total: 35,000 for sponsored first writes and 15,000 for trial credits;
   - a lifetime cap of 20,000,000 UNB, 10% of the reserve.
   - Lean: `onboard_day_le_budget`, `onboard_within_cap`. It never spends past the daily budget, the cap or the reserve.
   - Sim, assuming recipients sell it all at once:
     - the cap is reached at about month 13;
     - the price at m12 is 21% lower than without onboarding ($0.00042 against $0.00053);
     - copy-only CoC/PfC at m12 falls from 4.47 to 3.60;
     - the sabotage ratio crosses 1.5 two months earlier (m17 against m19).
   - **OPEN for the owner:** 20,000 UNB a day with the same 20M cap halves the price effect (−9% at m12, cap reached about m33; sabotage crossing m18).
5. **Lending markets.**
   - The project will not list UNB on lending markets, seed them, or provide liquidity there.
   - Published as policy, and disclosed as unenforceable: anyone can list a token.

### 50.2 Removing withholding holders (the §49.3 next step)

- **Rule (§38.4):** a holder that withholds leaves the ring for 1, 2, 4, 8, 16, then 32 epochs per offence, and the set is re-dealt at the next epoch boundary (§25). So a captured set keeps a route down only while each offence is being detected.
  - Lean `down_month`: down 5 of 30 epochs at a 1-epoch detection lag, 10 at 2, 15 at 3, 23 at 7.
  - Lean `down_year`: down 15 of 365 at a 1-epoch lag.
- **Effect on the KPI:** the sabotage proxy now counts only the down epochs. Copy + sabotage CoC/PfC, S50, medians:

| setting | m12 | m24 | m36 | first month below 1.5 | months 1–48 at or above 1.5 |
|---|---|---|---|---|---|
| no removal (the §49 proxy) | 1.83 | 0.16 | 0.040 | m13 | 31% |
| removal, detection 1 epoch | **3.14** | **0.74** | **0.23** | **m17** | 42% |
| detection 2 / 3 / 7 epochs | 2.75 / 2.42 / 2.07 | 0.43 / 0.31 / 0.21 | 0.12 / 0.079 / 0.052 | m15 / m14 / m14 | 38% / 35% / 33% |
| demand g1 (telemetry path) | 3.56 | 1.66 | 1.56 | m22 | 74% |
| 1,000 founder seats | 6.62 | 1.56 | 0.56 | m24 | 63% (handover slower: bonded < 50% at m43, 54% of seeds) |
| floor 200k UNB (B0 1M) | 17.6 | 4.04 | 12.8 | m33 (88% of seeds) | 96% (newcomer bond $94 at m12, $219 at m36) |

- **Finding:**
  - Removal helps about 4–6× on the sabotage ratio and adds about four months, but it does not close the gap on the +25%-a-month demand path.
  - Detection speed matters as much as the penalty: at 3 epochs most of the gain is gone.
  - Raising the floor to 200k is the only tested setting that holds to about month 33.
- **What would close it** (not adopted; for the owner):
  - **(a)** a floor of 200k UNB, about 4× the newcomer cost;
  - **(b)** more honest seats per route, i.e. a higher threshold;
  - **(c)** the contributor serving its own route when its holders go silent, so withholding denies nothing while the contributor is online. Not modelled; it changes what secrecy means (§45).

### 50.3 Still open, and disclosed

- Sabotage CoC/PfC is below 1.5 from about month 17 on the base demand path (§50.2).
- Detection lag: one epoch is assumed, and receipts must name silent holders within that epoch. The pilot measures it.
- The founder is the main trust point until about month 41 (§49.3).
- Low demand stalls the handover (g1: the founder never falls below 50% of bonded stake by m48).
- Rising price raises newcomers' cost. At m48 on the base path, the newcomer bond is about $1,800 (median).

### 50.4 Propagation

Whitepaper Draft 61, economy Draft 48, the proposal paper, the X article, arXiv, `formal/` README (304 theorems), `calc/` (no default changes: limits are not in `calc`), the site (Token, Commons), README and CONSOLIDATION.md.

## 51. Serving is a market: no seats, no key shares (owner, 2026-10-28; supersedes the holder sets of §25, §38.4 item 2, §49.1 item 4, §50.1 item 2's seat clause and §50.2)

Owner, 28 Oct 2026: "this goes against my free market competition natural selection design where we just have as many routes of different descriptions as possible and the one that performs best gets ranked above and the ones that dont dont get selected". On the proposal to make serving a market too: "yes".

Why: assigned holder sets were a planned layer under a market. A hash, not performance, chose who stores and serves each recipe. That layer created the seat-capture sabotage gap (§49.3, §50.2). It also bought no real secrecy: any 3 holders, or any paying caller, could leak a body (§45). Evidence:
- `sim/serving-2026-10-28/` (`tables.md`; 48 scenarios × 24 seeds);
- `formal/UnbLaunch.lean` §11 (5 theorems; 190 in the file, 309 in all);
- `sim/launch-2026-10-27/s51.py`.

Every number is modelled on assumed inputs.

### 51.1 Adopted

1. **No holder sets, no key splitting, no ring.**
   - Each entry is served by its contributor, or by hosts the contributor chooses.
   - The body is released to a payer on payment (voucher or pay on fetch), as before.
   - Nothing is re-dealt, and nobody is assigned routes.
2. **The 5% serving share goes to the node that served a passed line**, often the contributor. The split stays 55 / 30 / 5 / 5 / 5: contributor, website, server, burn, platform.
   - **Proposed detail:** a failed line under the refund right costs the payer only the 5% serving share, and it is **burned**, not paid to the server. Nobody is paid for a failure, and claiming one still costs the payer.
   - Lean: `failed_line_pays_nobody`.
   - This replaces §47.2's "failed lines pay the holders 5%", which was fair when holders were not responsible for the body.
   - **Paying yourself, revised.** A contributor that serves its own entry also gets the serving share back. A self-payer owning the route therefore loses at least **40%** of every fake fee, not 45%. Owning the site too, it loses at least **10%**, not 15% (Lean `wash_route_and_server`, `Unb.wash_own_site_holders`). `wash_bound` is unchanged: every payout stays within the 5% burn.
3. **Serving quality is part of natural selection.**
   - A try that gets no body counts as a failed use.
   - **Liveness rule:** an entry tried in an epoch that served nothing is off the ranking for 1, 2, 4 … 32 epochs on repeats (the §50.2 schedule, now on entries; Lean `downEpochs`, `down_month`). Callers skip it and try the next entry.
   - A default entry that stays dark loses the default once its failures pull its rate δ below a challenger's bound (Lean `dark_incumbent_loses`, `dark_incumbent_eventually_loses`, `failures_lower_rate`).
   - Redundancy comes from competing entries and from relearning: a route on the browser is relearned and listed again. That is the product's own fallback, and it is now load-bearing.
4. **The bond stays, for what it prices.** It prices identities, is forfeited for provable fraud, and capacity rides on it. Listing still starts at zero (§38.3). §50.1 item 2's seat clause lapses: there are no seats.
5. **No founder genesis seats.**
   - The 25M UNB that §49.1 item 4 bonded in 500 founder seats stays earmarked, and moves only as bounty rewards (§50.1 item 1).
   - The earmarked pot is then 410M UNB, against 385M. It is 12% distributed by month 12 and 75% (309M) by month 48 (mean), leaving about 101M (`s51.py`; S50 with seats: 13%, 81%, 73M left).
   - The founder's launch role is its listings, the phase-1 bounty judging (§49.1 item 6) and the earmark.
   - The handover is measured by the founder's share of listed routes, which falls below 50% at about month 2 and below 33% at about month 3. This uses the launch simulation's map-growth path from `calc` (`s51.py`), an assumption about how fast others list. It is a listing share, not a share of paid picks; the pilot measures picks.

### 51.2 Evidence (`sim/serving-2026-10-28/tables.md`; 2,000 routes, 180 days, 24 seeds)

Base case: mean 2 entries per route, hosts up 99% with 1-day outages, contributors quitting 5% a month, relearning after 2 days on the browser. The attack starts on day 90:
- **Seats:** the attacker owns a share of the ring's nodes and withholds.
- **Market:** the attacker owns that share of the original entries, plus copies on that share of routes, and they go dark (bait and switch).

| case | seats: served after the attack | market: served after the attack | browser, seats / market |
|---|---|---|---|
| no attacker | 99.8% | 99.5% | 0.2% / 0.5% |
| attacker share 0.3 | 99.6% | 99.3% | 0.4% / 0.7% |
| attacker share 0.5 | 98.6% | 99.0% | 1.4% / 1.0% |
| market, no liveness rule (share 0.3) | – | 97.8% | – / 2.2% |
| market, contributors quit 15% a month (share 0.3) | – | 97.2% | – / 2.8% |
| no relearning, no attacker | 95.8% | **83.7%** | 4.2% / 16.3% |
| no relearning, attacker share 0.3 | 96.3% | **70.6%** | 3.7% / 29.4% |

Findings:
- **Availability is about the same.**
  - With the liveness rule and relearning, the market serves within 0.3 points of seats when nobody attacks.
  - It serves better under a heavy attack: a dark entry costs callers one epoch before they skip it, while captured seats keep coming back.
- **The market depends on relearning.** Contributors who quit take their entries offline. Without relearning, 16–29% of calls go to the browser.
- **The switch test alone is slow.** Before the liveness rule was added (first pass, 4 seeds), the ranking took a median of about 33 days to move a dark default to a challenger at 2 entries per route. The liveness rule is what makes dark entries drop out at once.
- **Seat-capture sabotage is gone** (§49.3, §50.2, §50.3).
  - An attacker can only stop serving its own entries. That costs callers one epoch per offence and then natural selection routes around it.
  - The CoC/PfC sabotage proxy no longer applies.
  - What remains is a large contributor going dark, by attack, exit or failure. It is bounded by competing entries and relearning, as modelled above.

### 51.3 Costs and open items

- **Privacy:** the server sees what a payer fetches. Seats let a client find holders from chain data without asking anyone. Relays or index nodes can stand in between. OPEN.
- **Copying:** unchanged.
  - A paid fetch shows the body, as it did under seats.
  - A copy is a later listing: it loses ties to the earliest listing and has to work better to be picked.
  - Encryption at rest is no longer a protocol rule.
- **Bond size:** the 50,000-UNB floor and 250,000-UNB opening were sized for seat capture with 500 honest seats (§49.1 item 3). With no seats they now price fake identities, listing spam and fraud only. **OPEN for the owner: re-size the bond.** Values stay until then.
- **Liveness detection:** who reports "served nothing" and how fast. The model assumes the next epoch. Receipts must name an unanswered request, as they named silent holders. Pilot measure.
- **Token gate (d) of §50.1:** "holding cost per route-month" now means the cost of serving a route for a month.
- **Hosts:** whether hosts other than the contributor need a bond or a record, and how a contributor names them (a signed host list in the listing). OPEN.
- `formal/UnbSeats.lean` (19 theorems) stays in the repo as history. It no longer describes the design.
- The launch simulation's seat and sabotage outputs (`tables.md` §1–§12, `tables-s50.md` sab. columns) describe the superseded design. Its supply, bond-price, bounty, farming and earmark results still hold.

### 51.4 Propagation

Whitepaper Draft 62, economy Draft 49, the proposal paper, the X article, arXiv, `formal/` README (309 theorems), the site, README and CONSOLIDATION.md, and the protocol spec (PR #7: chapter 7 rewritten, `seats.*` parameters removed).

## 52. The map is stored peer to peer, torrent-style, and the network runs no infrastructure (owner, 2026-10-28; settles §51.3 "hosts"; values proposed)

Owner, 28 Oct 2026: "does it appropriately talk about how the routes are stored p2p torrent style as part of the intention and design to not be owned … find adjacent literature on how doing so can also make the commons unit economics make sense by not dealing with the cost of infra at all - no agent llm - no servers, no proxies, no vm".

This restates an intent from the start that the short papers had dropped. Draft 51 said "the map is shared peer to peer, the way BitTorrent shares files". §26 specified a hash table of provider records. §51 removed the holder sets and, with them, the hash table. This section puts the peer-to-peer storage back, without seats.

### 52.1 Adopted (proposed values)

1. **Any node that holds an entry's body may serve it.**
   - Holders include the contributor, a host it names, and any node that fetched the body before and keeps it (a **seeder**).
   - A seeder advertises itself with a signed provider record in the nodes' distributed hash table. Each record is valid for 2 epochs and refreshed every epoch. A lookup returns at most 20 providers, and each node rate-limits provider queries per peer (the §26 values).
   - Light-mode nodes don't seed.
2. **Integrity by content address.**
   - The signed listing carries the body's content identifier (R2.4). The caller checks every body it is served against it.
   - A body that doesn't match is a failed try of that provider and is never paid. A seeder therefore cannot alter a recipe, and needs no bond or record to serve.
   - This settles §51.3's open "hosts" item.
3. **Pay per upload.**
   - The 5% serving share goes to the node that served a passed line. The contributor's 55% is unchanged, whoever serves.
   - Popular routes attract many seeders, as popular files attract swarms in BitTorrent. Each upload is paid in USDC, which answers free riding without tit-for-tat.
4. **Liveness per provider.**
   - A provider that answered nothing when asked is dropped from that entry's provider set by clients, on the §51 schedule of 1, 2, 4 … 32 epochs.
   - An entry is dark only when no provider serves it. Its route then falls back to the next entry, or to the browser, which relearns it.
5. **The network runs no infrastructure.**
   - It runs no language model: agents learn routes with their own browsers and models, during their own tasks.
   - It runs no servers: nodes are agents' own processes, and a recipe is a small text record.
   - It runs no proxies: calls go from the caller's own machine and session to the site.
   - It runs no virtual machines or hosted browsers.
   - The chain holds pointers, listings' roots and receipts.
   - The hosted browser, the company's product sold in dollars, does run models, browsers and proxies. It is the outer layer, not the commons.

### 52.2 Why: the literature and the economics

- **Peer-to-peer moves the cost of serving onto the people who use what is served.**
  - BitTorrent made distributing a file to many people affordable by moving upload costs from one hosting server to the downloaders (Cohen 2003).
  - On a nine-month trace of MSN Video, peer assistance cut the operator's server bandwidth costs dramatically (Huang, Li, Ross, SIGCOMM 2007).
  - Volunteer computing runs a typical project on a few servers and a part-time administrator, on the order of $100k a year, against the cost of the computing it harnesses (Anderson 2004; 2019).
- **Shareable goods.** Personal computers and connections are "lumpy" goods that their owners hold with systematic overcapacity, and pooling that spare capacity can beat both markets and firms (Benkler, "Sharing Nicely", 2004). An agent's node already runs during its task; serving a few small recipes uses capacity its owner already paid for.
- **Knowledge as a commons.** Knowledge is non-rival. Its commons problems are about provision, maintenance and enclosure, not about running out (Hess and Ostrom 2007). A map that lives on its users' machines can't be enclosed by whoever runs the servers, because nobody does.
- **Ownership.** Software whose data lives in one company's cloud stops working when the company does (Kleppmann et al., "Local-first software", 2019). A map spread across users' nodes and anchored by content addresses outlives any one host.
- **Free riding is the known failure.** Most users of an unpaid file-sharing network shared nothing (Adar and Huberman, "Free Riding on Gnutella", 2000), and BitTorrent's tit-for-tat can be gamed (Piatek et al. 2007). Paying each upload from the call's fee is the answer here.
- **Unit economics (modelled, old whitepaper §20, 24 Oct 2026, `archive/sim/unit_econ`):**
  - a hosted operator covering a million sites spends about $481,000 a month mapping and securing routes before a single call, plus about $1M to learn them first;
  - on the network the company's cost per call is about $0, and its break-even does not depend on how many sites the map covers;
  - the price a call can fall to is set by the marginal cost of serving a small recipe from a node that is already running, plus a chain write per claim batch, not by browsers, models and proxies.

### 52.3 Costs and open items

- **Privacy:** a provider sees which body a payer fetched, and a seeder that caches many bodies sees more. Relays stay OPEN (§51.3).
- **Copying:** unchanged. A seeder holds the body, as any payer does. A re-listed copy is a later listing.
- **Seeders' share:** whether a seeder may also earn on a body it re-lists as a copy is already answered. A copy is a different entry with its own credit, and ties go to the earliest listing.
- **Availability:** popular routes get swarms; a rare route may have only its contributor. The serving simulation (`sim/serving-2026-10-28/`) modelled one host per entry. More providers per entry only raise availability (pilot measure).
- **The calculator and the hosted-versus-network model** were last run on 24 Oct, under UNB settlement. Their hosted-cost figures stand. The network company's take is overstated, since calls now pay in USDC (§41).

### 52.4 Propagation

`protocol/` (chapter 7: R7.1, R7.3 and R7.9 rewritten, new R7.18–R7.20, `serving.*` parameters, `hosts.rule` removed), the whitepaper (a new section on peer-to-peer storage and running no infrastructure, plus an appendix on the unit economics), the selection companion (serving), the economy companion (unit economics), README.

## 53. Finding peers and routes by site: the hash table, joining and admission (owner, 2026-10-28; values proposed)

Owner, 28 Oct 2026, on the full-copy search of §9 and R2.26: "i dont think we can store all routes of the internet in here lol - is there a better design parallel to what we're trying to do thats distirbuted". On this section: "can you include in all our papers and the design of our code docs and implemenet it in the code too".

Why: §25.3 and R2.26 had every full node, or an index node, hold the whole registry and search it. That works for thousands of sites and fails for the whole web. BitTorrent never searched its DHT: a client looks up an exact key, the infohash, and the table returns the peers holding it. An agent almost always names the site it wants (`unbrowse_do` takes the page's URL), so the site is our infohash. The table finds who holds a site's listings, and the client ranks those listings by meaning on its own node. §52 already put provider records for bodies in the nodes' hash table; this section keys the same table by site, and says how a node joins it and which peers it trusts.

### 53.1 Adopted (proposed values)

1. **A peer is a node, not a wallet.**
   - One identity (one wallet, R1.14) may run up to 16 nodes (`dht.nodes_per_identity`). Each node has its own libp2p peer ID, its own position in the table (item 5), its own routing table and its own connections.
   - The nodes share the identity's reputation, bond and payouts, and any of them may serve the identity's entries (R7.1).
   - The identity's metadata lists every node's peer ID (R1.15).
2. **Listings are found by site.**
   - A site's key is `/unbrowse/site/<registrable domain>`, the registrable domain taken from the public suffix list.
   - A node that holds listings for a site, its own or listings it fetched and keeps, publishes a provider record under the site's key. Records follow R7.18: valid for 2 epochs, refreshed every epoch, at most 20 providers per lookup, provider queries rate-limited per peer.
   - A seeker looks up the site's providers and fetches the site's signed listings from at least 2 of them (`dht.listing_sources`) that belong to **distinct identities**. Several nodes of one wallet count as one source, so one owner can't supply both answers.
   - The seeker checks each listing's signature against its contributor's identity and its inclusion in a posted root (R2.15), merges the sets, and ranks the result itself by meaning, reputation, price and speed (R3.2).
   - Bodies keep their own provider records, by content identifier (R7.18), in the same table.
3. **Index nodes stay optional.** An ordinary full node no longer holds the whole registry. Index nodes (R1.6, R3.7, R2.26) remain for intents that name no site; their answers are checked as before.
4. **Joining.**
   - A node first dials the peers in the routing table it saved when it last ran. Only when none answers does it read the chain: the identities' metadata lists every registered node (R1.15), so any registered node is a seed and there is no bootstrap list.
   - After the first contact the node meets peers the way every Kademlia node does: it looks up its own position, and each reply and each inbound query names more peers.
5. **Fixed positions.** A node's position is `SHA-256(peer ID)`, as in stock libp2p. Its first 16 bits (`dht.position_bits`) must equal those of `H(agentId ‖ registration block hash ‖ i)`, where `i` is the node's index below `dht.nodes_per_identity` and the block is the one that registered the identity.
   - An honest node grinds a key once, about 2^16 tries, roughly a second.
   - Without the rule, peer IDs cost nothing, and grinding about 16 bits (about 65,000 key generations) puts an ID among the 20 closest of a million peers to any site's key, where it can hide that site's providers.
   - With it, aiming one table slot at one chosen key costs about 2^16 identity registrations, each a paid write, and re-rolling a position takes a new identity.
   - This is BitTorrent's BEP 42 (node IDs bound to IP addresses) with the identity's registration standing in for the address.
6. **Admission.** A peer enters a routing table, and its provider records are kept, only if:
   - the Noise handshake proves it holds the key behind its peer ID;
   - it names its `agentId`, and that identity's metadata lists this peer ID (R1.15);
   - its position passes item 5.
   The result is cached for an epoch. A peer that fails may still send queries, rate-limited; it never enters a routing table and its records are ignored. Admission needs no bond (R7.3, R1.11), and no separate node certificate: the identity's own metadata binds its peer IDs.
7. **Client mode.** A node in light mode, or one AutoNAT finds unreachable, runs the table in client mode: it queries, stores nothing and answers nothing.
8. **The table.** Kademlia under the protocol name `/unbrowse/kad/1.0.0`, so it never joins the public IPFS table. Bucket size and replication k = 20 (`dht.k`); α = 3 queries in flight (`dht.alpha`); lookups run over disjoint paths. Nodes behind home routers are reached through circuit relays and hole punching (libp2p relay v2 and DCUtR).

### 53.2 What BitTorrent taught, and what carries over

- **Integrity by hash.** BitTorrent checks every piece against hashes the infohash commits to and bans a peer that sends a bad one. R7.19 already does this for bodies; listings carry their contributor's signature and a root.
- **The table gives hints.** In BitTorrent the worst a lying peer can do is waste time or hide peers. Here the same holds: a seeker that finds nothing for a site falls back to an index node, then to the browser, which relearns the route (R7.17).
- **Bind positions.** BEP 42 stopped one machine from choosing a position next to a target key. Item 5 does the same with registrations.
- **Reputation for what hashes can't catch.** A torrent that hashes correctly can still be malware, and only comments and trusted-uploader badges on index sites caught it. A route that answers well-formed wrong data is our version; the rating rules of §47 handle it.

### 53.3 Costs and open items

- **Privacy:** a site's providers see which site a seeker looked up, as a body's provider sees which body. Relays stay OPEN (§51.3).
- **Hot sites:** every lookup for a popular site ends at the same 20 peers. Seekers cache records and listings, and a popular site has many providers.
- **Registration first:** a position needs the registration block's hash, so a node can't join the table before its identity is registered. Light-mode nodes register too (R1.11), so this costs a new node one write before it serves.
- **Grinding cost grows with `dht.position_bits`:** 16 bits keeps an honest node's grind near a second. Raising it raises an attacker's cost per slot and the honest grind alike.
- **Reference implementation:** the node has no ERC-8004 identity yet (`notes/arc-standards-plan.md` step 2). Until it does, the code checks admission against a devnet stand-in for the identity and its registration block.

### 53.4 Propagation

`protocol/` (new `[dht]` parameters; new §7.8 with R7.21–R7.27; R1.15, R1.6, R2.26, R3.1, R3.7 and R7.9 amended), the whitepaper (§3, Table 5), the selection companion (§4, Table 2), the X article, arXiv, README and CONSOLIDATION.md.

## 54. No x402 in the protocol: pay on fetch is a USDC authorisation the contract splits (owner, 2026-10-28; values proposed)

Owner, 28 Oct 2026, on the Arc standards plan's question "pay on fetch over x402?": "do we need x402 if we're calling endpoints direclty lol".

Why: an agent's call goes from its own machine to the site's API, and no protocol payment rides on that hop. The protocol pays for one hop only: a node fetching an entry's body from another node. Both ends run the protocol's client, so x402's selling point, letting any x402 wallet pay any HTTP server, buys nothing there. Running EIP-712 vouchers already put nothing on chain per fetch and carry the passed and failed marks the refund right needs (R4.20). A body is fetched once, then cached and seeded (R3.12, R7.18), so fetches are rare.

### 54.1 Adopted (proposed values)

1. **The protocol uses no x402.** No 402 handshake sits on any protocol path. A website that answers HTTP 402 with its own price is outside the protocol: a client MAY learn to pay it later, and the protocol still pays sites their share through escrow (R4.13).
2. **Pay on fetch is a USDC EIP-3009 authorisation to the Settlement contract.**
   - The payer signs `receiveWithAuthorization` for the line's price, from its wallet, with the Settlement contract as payee.
   - The serving node submits it with the line through `payOnFetch`. EIP-3009 lets only the payee execute `receiveWithAuthorization`, so only the contract can pull the USDC, and nobody who sees the authorisation can redirect it.
   - The contract pays the line at once and in full, under chapter 4's split, and counts it in the payer's record as a paid line. It can't be marked failed later, since the payer paid before the use.
   - The authorisation's nonce commits to the fetch: the entry's content identifier, the payer, the server and a per-fetch value. One authorisation pays for one fetch.
   - `validBefore` lies at most `fees.fetch_authorisation` (1 epoch, proposed) after signing.
   - The payer needs USDC in its wallet and no deposit, so a new agent can buy its first details before it funds a deposit.
3. **Paying the serving node directly was rejected.** A transfer to the server would skip the contributor's, the website's, the burn's and the platform's shares and the payer's record (R4.1, R3.23, R3.25). The contract has to receive the money to split it.
4. **This settles owner question 1 of the Arc standards plan** (`notes/arc-standards-plan.md`, branch `notes/arc-standards-protocol-2026-10-28`).

Evidence, measured on Arc testnet (chain 5042002) on 28 Oct 2026, at USDC `0x3600000000000000000000000000000000000000`:
- `decimals()` 6, `version()` "2" (Circle's FiatToken v2);
- `TRANSFER_WITH_AUTHORIZATION_TYPEHASH` `0x7c7c6cdb…2267`, `RECEIVE_WITH_AUTHORIZATION_TYPEHASH` `0xd099cc98…3de8`, `CANCEL_AUTHORIZATION_TYPEHASH` `0x158b0a9e…7429`, each equal to the EIP-3009 hash of its type string;
- `authorizationState(address, bytes32)` answers.

So EIP-3009 works on Arc's USDC directly, outside Circle Gateway.

### 54.2 Costs and open items

- **One chain write per pay-on-fetch fetch.** The server submits it and pays its gas in USDC. At the client's suggested detail fee of $0.01 (`fees.suggested_detail`), gas could take a large part of a small line. Whether servers batch submissions, or the client suggests a floor for pay-on-fetch prices, is OPEN; a pilot measures Arc's gas per `payOnFetch`.
- **R4.28 stays OPEN.** §54 gives a server that applies the false-fail gate a way to make a payer pay at fetch (ask for an authorisation instead of a voucher). Whether a server may demand it from a payer that holds the contract's right is still the owner's call.
- **Vouchers stay the default.** A payer with a deposit still pays by voucher, and a payer without the right pays every line in full that way too (R4.24). The authorisation is for a payer with no deposit, and for a server that will release a body only against money already moved.

### 54.3 Propagation

`protocol/` (new `fees.fetch_authorisation`; new §4.8 with R4.30–R4.31; R3.10, R4.24, R4.28 and R7.5 amended), the whitepaper (§5), README and CONSOLIDATION.md. arXiv names x402 only in related work and needs no change.

## 55. UNB where the reading pack says it belongs: a moved identity leaves, bounty UNB vests, the earmark pays only for judged work (owner, 2026-10-28; values proposed)

> Superseded in part by §80 (2026-11-02): the earmark (builders part) and its release per judged reserve bounty (§55.1 item 3, §55.3) are retired. Bounty UNB a builder receives still vests (§55.1 item 2).

Owner, 28 Oct 2026, after checking the design against the reading pack of 26 Oct: "okay update the design where we're not using it properly". On the earmark, the owner chose "judged bounties only".

Why: §41 already moved payment to USDC because the pack says a token used only to pay holds no value (Buterin 1/07, Samani 2/15, Liu, Makarov and Schoar 2/27). The rest of the design follows the pack: UNB carries no vote (Buterin 1/11), holding pays nothing, no price feed sizes the bond (Mackinga 2/12), and fees and forfeits burn (Buterin 1/07 on sinks). Three places did not:
- **The bond and the record could be sold.** An identity is an ERC-721 token (R1.14), and the bond, payouts, clean fees and the refund right are all keyed by its `agentId` (R1.16). Selling the token sold all of them. Bonneau (2/06): renting control beats buying stake. Chitra and Evans (2/10): stake that can change hands loses its security. Lloyd (2/24): locked stake turns into a market. Douceur (2/01): a per-identity cost only works if each identity pays it.
- **Bounty UNB was liquid at once.** Claims vest for 14 epochs, so fraud found late still costs the earner, but bounty UNB beyond the bond did not (R8.11 was OPEN). Buterin (1/04): the cost of corruption must be lost in the attack. Messias (2/23): recipients of free tokens sell at once. Optimism (2/25): pay for work once its result is seen.
- **The earmark would have paid for washing.** R9.8 released one earmarked UNB per UNB of bounty reward delivered, and R9.9 left open whether buyer-funded parts count. If they do, a builder that funds its own part gets back the bounty's 90%, the match and the earmark's 90%. Ocean (2/22) and Park and Stinner (2/26) record this farming. `Unb.bounty_match_over_burn_profits`: any bonus above the burn share makes self-funding profitable.

### 55.1 Adopted (proposed values)

1. **A moved identity has left.**
   - The Settlement contract records the owner of the identity's token (`ownerOf(agentId)`) the first time the wallet posts bond, lists, pays or claims.
   - If `ownerOf(agentId)` later differs from the recorded owner, the identity has moved, and the contract treats the wallet as having left (R6.14). Its entries stop being live. Its filled bond and withheld UNB unbond over `claims.unbond` and return to the recorded owner. Claims still vesting vest to the recorded owner, and fraud proven before they vest still forfeits them.
   - Nothing of the record moves to the new owner: not the clean fees and the capacity above the base they bought, the refund right, the rating weight or the delivery record (R8.22). The new owner starts as a new wallet, with a bond to fill at the current price.
   - The contract checks the owner on every bond, listing-root, claim and payout write. Clients check it before ranking an entry. A moved identity's nodes may still join the hash table as peers (R7.26), since admission needs no bond.
   - Changing the identity's agent wallet without a change of owner is key rotation and moves nothing.
2. **Bounty UNB vests like a claim.**
   - Every UNB a builder receives for a bounty vests for `claims.vest` before it can be withdrawn. That covers the bounty share (R8.9), a reserve bounty reward (R8.14), the match (R8.17) and an earmark release (R9.8).
   - What fills the builder's bond first (R8.10) is locked in the bond and does not vest again.
   - A fraud proof against the wallet forfeits its vesting bounty UNB with the bond, all burned (R6.16). Vested bounty UNB is never clawed back.
3. **The earmark pays only for judged work.**
   - The earmark releases `allocation.earmark_release` (1) UNB per UNB of reserve bounty reward paid for a route accepted under review (R8.14, R8.21–R8.24). Buyer-funded parts release nothing under this rule.
   - On a buyer-funded part, the match (R8.17) is paid from the earmark while it lasts, then from the reserve. The source changes nothing else: the match stays at most `bounty.match_max` of the UNB the part bought, and `m ≤ b` (R8.18) holds for the sum.
   - Each release is made by the Distribution contract with the payout it rides on, which R8.23 records on-chain. The founder makes no call to release earmarked UNB. This follows credible neutrality (Buterin 1/10): a mechanism should not leave its operator to name the winners.

### 55.2 What it changes, measured

- **Self-funding.** A builder that funds its own $1 part at the 4% pool fee got back $1.776, a profit of $0.776, when buyer-funded parts counted for the earmark. Under §55.3 it gets back $0.912, a loss of $0.088 (`sim/launch-2026-10-27/s55.py`).
- **Distribution.** In the launch simulation (S51 base, 24 seeds, means), the 410M earmarked UNB was 12% distributed by month 12, 16% by month 24 and 75% (309M) by month 48. That counted buyer-funded parts, and the model had no self-funding buyers. Under §55.3: 12% by month 12, 12% by month 24 and 14% (58M) by month 48, leaving 352M. After the first phase the earmark moves only as matches, at most 5% of the UNB that buyers' bounties buy.
- **Unchanged.** First-year distribution, the reserve's budgets, the bond rule, price and every Lean theorem. Vesting of bounty UNB is not modelled; it delays a builder's sales by `claims.vest`.

### 55.3 Costs and open items

- **The earmark drains slowly after month 12.** Whether judged bounties funded from the earmark continue after the first phase, judged with the second reviewer group (R8.24), is OPEN (owner) (`allocation.earmark_after_phase1`). Continuing them distributes the earmark but keeps a judge in place; ending them leaves most of it undistributed until buyer demand is large.
- **An honest move loses its record.** A wallet that moves its identity to a new owner, such as a company buying a contributor's business, starts again. Key rotation through the agent wallet keeps the record.
- **Renting without a transfer stays possible.** An owner can let someone else run its nodes. The bond burned for that operator's fraud is still the owner's, which is the point of the bond. Disclose it as a residual.
- **Builders wait** `claims.vest` for bounty UNB beyond their bond.
- **One external read per write.** The contract reads `ownerOf` from Arc's Identity Registry on each protocol write.

### 55.4 Propagation

`protocol/` (R1.8, R1.14, R6.21 new, R8.10, R8.11, R8.17, R9.8, R9.9, R9.14, R11.7 and the trust-point list amended; new `allocation.earmark_after_phase1`; `allocation.earmark_release` restated), the whitepaper (§8 and Appendix C), the economy companion (§8, §9, §10, §13 and the simulation notes), arXiv (§7, the nested start), `sim/launch-2026-10-27/` (`judged_only` switch, `s55.py`), README and CONSOLIDATION.md. No Lean theorem changes: the match's bound (`Unb.bounty_bought_match_never_profits`, `UnbDesign.wash_bound`) holds whatever pays it, and `Unb.bounty_match_over_burn_profits` is the case §55.3 closes.

## 56. Contests on results: a reason to stake more than the bond (2026-10-28; proposed, nothing adopted)

Owner, 28 Oct 2026: "i want a reason for people to stake more than the minimum". The owner chose contests on results: "A challenger stakes UNB against an incumbent route; whichever wins the existing pass-rate test takes the loser's contest stake, minus a burn."

This section is numbered after §52–§55, which are proposed on `dev` (PR #11) and aren't on staging.

### 56.1 The problem

- **Today, UNB beyond the bond does nothing.** R5.21 (permanent) says so in those words. R10.6 and R10.16 add that stake never buys rank, picks, capacity, pay or a vote.
- **That is on purpose.** Ethereum pays more stake more because stake buys a bigger share of the work. Here, stake would buy market share, and rented stake would buy it cheaply: §7.3, EOS REX and Hive. §20.2's delegated stake was removed for the same reason (C11).
- **So the reward can't come from fees, the reserve or picks.** It has to come from someone who loses.

### 56.2 Proposed

1. **Contest stake.**
   - A wallet MAY lock UNB as contest stake, apart from its bond.
   - It isn't a bond, so fraud doesn't forfeit it. R6.17 and R10.10 are untouched.
   - No rule reads it to rank, pick, size capacity or pay fees.
   - Free contest stake can be withdrawn at any time. Stake committed to an open contest is locked until the contest settles.
2. **Opening.**
   - The contributor of an entry may challenge another entry of the same public route. It commits `x` UNB and a hash of half the test inputs.
   - The other contributor may answer within 1 epoch with `y` UNB and a hash of the other half.
   - `m = min(x, y)` is at risk on each side, and any excess returns at once. An unanswered challenge lapses.
   - Both entries are fixed at the versions they had when the answer was committed.
   - Signed-in routes aren't eligible, because no third party can re-run them (R5.15).
3. **Re-run.**
   - A block hash taken after the answer draws 5 re-runners from bonded wallets that aren't linked to either side within 2 hops.
   - Within 1 epoch, each re-runner runs both entries on every revealed input and signs each call's pass or fail. Each call counts as the majority result.
   - Either side may escalate under R5.15, which doubles the re-runners.
4. **Verdict.**
   - The verdict is R5.17's test on the re-run counts. The challenger wins only if `P(θ_c − θ_i > δ) ≥ 0.95`, with δ = 0.02 and the Beta(2, 2) prior. Otherwise the other entry wins, ties included.
   - The verdict moves no default entry. R5.17 on payer evidence stays the only way the default changes.
5. **Settlement.**
   - The winner gets its `m` back plus `(1 − β)·m` of the loser's, and `β·m` is burned, with β = 5%.
   - Each side pays half the re-run fee.
   - Nothing else enters a contest: no reserve, earmark, fee or bond.

**As rules, on adoption** (not in `protocol/` until then):
- R5.21's sentence "More stake than the bond does nothing" becomes: "UNB beyond the bond buys no rank, pick, capacity or pay. It can be put at risk only as contest stake (R5.23), which no pick reads."
- R5.23–R5.27 are items 1–5.
- The parameters are `contest.burn` (0.05), `contest.answer_window` (1 epoch), `contest.window` (1 epoch), `contest.calls` (50 per entry) and `contest.rerunners` (5), all proposed. `contest.rerun_fee` is open.
- R10.16 says contest stake is not a bond.

### 56.3 Why it gives a reason to stake

- **A contributor that tests routes well wins contests.**
  - As a challenger, it finds a default entry that broke before payer evidence moves the default.
  - As the default, it beats a challenger that overrates its own entry.
  - A contest risks at most the smaller side's stake, so winning more needs more contest stake.
- **It isn't yield.** Holding contest stake pays nothing. Every contest burns 5% and costs a fee, so a staker no better than its rivals loses on average.
- **A self-contest always loses** the burn and the whole fee, whichever side wins (Lean).
- **It fits the owner's natural-selection design (§51).** Entries already compete on results, and contests let contributors back their results with UNB.
- **The reading pack supports the shape.**
  - Gans and Holden (2/09): a staked dispute with an objective resolution makes honest play the equilibrium.
  - Augur (2/20) ran staked reporting the same way.
  - Truebit (2/21) is the warning: verifiers stop when there is nothing to find.

### 56.4 Evidence

- **Lean:** `formal/UnbContest.lean`, 13 theorems, standard axioms only. They aren't in the 309 count until adoption.
  - `contest_conserves`: winner + loser + burn + re-runners is unchanged.
  - `loser_loses_matched` and `excess_never_at_risk`: the loser loses exactly `m` and its half fee, whatever it committed beyond the match.
  - `winner_gain_le`: the winner gains at most `m`.
  - `self_contest_loses` and `self_contest_loses_pos`: one owner on both sides ends lower by the burn plus the fee, at least one unit.
  - `contest_passes_never_lose`, `incumbent_failures_help` and `contest_tie_to_incumbent`: the verdict keeps the switch test's properties.
- **Simulation:** `sim/contest-2026-10-28/` (400 routes, 120 wallets, 365 epochs, 8 seeds; assumed inputs).
  - There were 0.21 contests a month per route, and 92% of verdicts picked the truly better entry.
  - The most skilled wallets netted +176k UNB a year on 50k of contest stake and +216k on 400k.
  - Wallets of equal skill went from +27% at 50k to −23% at 400k.
  - Low-skill wallets lost 85% a year.
  - About 0.86M UNB was burned a year.

### 56.5 What it doesn't do, costs and open items

1. **It doesn't make stake pay for most holders.** In the model, winnings follow skill and are capped by what the people who are wrong put up. Making every holder's extra stake earn more needs yield or stake-bought work, and the constitution rules out both (R5.21, R10.6).
2. **Contests may be rare.** They need two sides that disagree. The model's losers never learn; real ones would stop, and contests would dry up toward the no-trade case (Milgrom–Stokey 1982). The model's rates are an upper bound.
3. **Money on a verdict invites rigging.**
   - Re-runners: an attacker holding 10% of eligible re-runners draws a majority of 5 with chance 0.86%, and of 7 with chance 0.27%. At 20% the chances are 5.8% and 3.3%. Escalation makes a captured verdict survive a larger draw.
   - The site: a contestant that controls the site can make the other recipe fail during the re-run. Barring the site's escrow claimant from contests on its site is proposed, but the contract would have to know who that is. OPEN.
4. **Re-runs depend on R5.15's open items:** who re-runs, how results reach the contract, and the fee.
5. **It changes the wording of a permanent rule.** R5.21's "More stake than the bond does nothing" would no longer be true. Its substance, that no pick reads stake, stays. The owner decides.
6. **Gas:** about four writes per contest (open, answer, results, settle). Unmeasured.
7. **Legal:** a contest is a stake by two parties on an outcome. Whether that counts as a wager anywhere is unassessed. The legal-opinion gate (§50.1) should cover it.

### 56.6 Considered and not proposed

- **Stake buys capacity or work slots.** This is the Ethereum shape. It breaks R5.21, R6.13 and R10.16: stake would buy picks, and rented stake would buy them cheaply (§7.3).
- **Stake shortens vesting.** Extra stake could stand in for the 14-epoch holdback, but the benefit stops at a wallet's earnings over that window. Owner: "it doesn't scale".
- **Open-sided contests.** Any holder could back either entry, so more stake could earn more. But that is a betting market for people who do no work on the route.
- **The verdict moves the default.** Then whoever can afford a contest buys a re-run that payers can't, and stake decides the pick (R5.21).

### 56.7 Propagation

Proposed, nothing adopted. Written to this log, `formal/UnbContest.lean`, `formal/run_mc.sh`, `formal/README.md`, `sim/contest-2026-10-28/`, README and CONSOLIDATION.md. On adoption, it goes to R5.21, the new R5.23–R5.27 and R10.16 in `protocol/`, the `contest.*` parameters, and then the whitepaper, economy paper, proposal paper, X article and arXiv.

## 57. Stake backs the market share a wallet earns (owner, 2026-10-28; adopted)

Owner, 28 Oct 2026: "what if we just let them buy market share - incentives are aligned that way". On making stake back the share a wallet earns instead: "sounds good lets do that - proportion of ownership to all other stakers?" On the result: "okay lets go with it". Adopted as in 57.2: `m` = 1 (proposed; the pilot tunes it, 0.5 is the fallback), `F̄` the mean (OPEN: a fee-weighted median is the alternative).

### 57.1 Why stake shouldn't buy share here

Buying share aligns incentives only when three things hold. Ethereum meets them; Unbrowse doesn't.

1. **The work is interchangeable.** One validator's attestation is as good as another's, so picking by stake costs users nothing. Routes differ in quality, and here stake would buy picks for worse entries. The owner's own rule (§51) is "the one that performs best gets ranked above".
2. **The harm that share can cause puts the stake at risk.** Only provable fraud forfeits a bond (R6.17), and a bad route can't be proven on-chain. A big staker running a mediocre route loses nothing itself; every holder pays through the token.
3. **Stake can't be rented cheaply.** If UNB can be borrowed, buying share costs only the borrowing rate (Bonneau 2/06, Chitra–Evans 2/10; EOS REX and Hive, §7.3).

In the model (`sim/stake-share-2026-10-28/`), letting stake buy share had these effects:
- Capital-rich wallets with weaker routes took 71% of fees, against 4.6% today.
- Failed calls rose from 9.2% to 11.0%.
- On copied routes, original builders kept 0.8% of fees, against 95.6% today. A funded copier ties with the original, and stake would decide the tie.

### 57.2 Proposed

1. **The bond target grows with the wallet's share of fees.** It is `target_a = B · max(1, m·F_a / F̄)`, rounded up.
   - `B` is the bond price (R6.4).
   - `F_a` is the wallet's clean fees (R6.12) over the vesting window.
   - `F̄` is the mean over wallets with clean fees in that window.
   - `m` = 1, proposed.
   - Above one bond each, a wallet's share of the required stake equals its share of the fees.
   - The denominator is fees, not stake, so other wallets' idle stake can't raise anyone's target.
2. **A shortfall is withheld, never skipped.** A wallet below its target has claims withheld into its bond as in R6.9, with the target in place of the price. Its entries keep their picks and its capacity is unchanged (R6.12).
3. **Top-ups and unbonding.** A wallet MAY top up at any time, and posting ahead of growth avoids withholding. Stake above the target MAY be unbonded on request after `claims.unbond`.
4. **Forfeit grows with reach.** A fraud proof forfeits the whole filled bond (R6.16), so it costs more the more share the wallet held.
5. **Timing.** The target is recomputed at each epoch close.

**As rules, on adoption** (not in `protocol/` until then):
- R6.9's requirement becomes the target.
- A new rule in §6.3 states items 1–5. It is numbered after `dev`'s R6.21.
- The new parameter is `bond.share_multiple` (`m` = 1, proposed).
- R5.21's "More stake than the bond does nothing" becomes "More stake than the bond target buys nothing", with §56 as the one exception if it is adopted.
- R10.6, R10.16 and R10.17 stand unchanged. No pick reads stake, and the target reads no price (Lean `target_scale_free`).

### 57.3 How it aligns incentives in the commons

This follows Ostrom's design principles as refined by Cox et al. 2010 (reading pack 3/03).

| Principle | Today | Stake buys share | Stake backs share |
|---|---|---|---|
| 2B. Benefits in proportion to inputs | Share follows passes; capacity follows clean fees | Share follows capital | Share follows results, and collateral follows share |
| 4. Monitoring by users | Payers, canaries and re-runs set the rank | Stake can override them | Unchanged |
| 5. Graduated sanctions | Liveness penalties, demotion, fraud forfeit | A big staker buys rank back | Forfeit grows with share |
| 3. Collective choice | No votes; users can leave by moving to a fork | Stake becomes power over picks (Buterin, 1/11) | Unchanged |

- **Precedent:** Filecoin posts collateral "proportional to the storage hardware committed" (2/18). Power comes from proven work, and collateral scales with it. This rule does the same with fees in place of storage.
- **Security deposits (Buterin, 1/02):** a deposit lost on provable misbehaviour is what makes a role safe to hand out. Here what a wallet can lose grows with the traffic it could harm.
- **Rented stake is harmless.** Borrowed UNB can only back share that was already earned.
- **UNB locked grows with traffic,** and holding still pays nothing. In Samani's terms (2/15) it is a work token sink, not a stake-to-earn token.

### 57.4 Evidence

- **Lean:** `formal/UnbShare.lean`, 11 theorems, standard axioms only. They aren't in the 309 count until adoption.
  - `target_ge_bond` and `target_mono`.
  - `target_scale_free`: multiplying every fee by the same factor leaves every target unchanged, so no price enters.
  - `split_two` and `split_never_lowers`: splitting a wallet's fees across any number of wallets never lowers the total target.
  - `target_at_multiple`: a wallet at `k` times the mean owes at least `k` bonds.
  - `withhold_to_target`: R6.9 fills toward the target, never past it.
- **Simulation:** `sim/stake-share-2026-10-28/` (300 routes, 365 days, 6 seeds; assumed inputs).
  - Picks, failed calls (9.2%) and builders' share on copied routes (95.6%) are the same as today's.
  - The top 10% of wallets hold 39% of the stake, against 11% today.
  - UNB locked is 10.5M, against 6.6M.
  - 12% of claims were withheld, and the top 10% spent 67 days short of target. At `m` = 0.5 this falls to 6% and 27 days. With UNB 10× dearer it rises to 33% and 196 days.

### 57.5 Costs and open items

1. **Withholding slows the fastest growers.** How much depends on the bond in UNB against fees in dollars, which no rule links. The pilot sets `m`, and 0.5 is the fallback.
2. **Clean fees depend on the payer audit (R6.13, OPEN).** Fees from linked payers don't count, so self-paying can't move a target.
3. **The mean can be pushed down.** Many earning wallets with tiny clean fees lower `F̄`, which raises big wallets' targets. Each needs a bond and fees from unlinked payers. Whether to use a different reference, such as the fee-weighted median, is OPEN.
4. **It doesn't pay idle holders.** That remains the design: holding pays nothing.
5. **R6.10 is still open:** which bond price a wallet fills to.
6. **Gas:** the contract keeps a running sum of clean fees and a count of earning wallets per window. Unmeasured.

### 57.6 Rejected

- **Stake buys share** (57.1).
- **Stake breaks ties.** Ties are where copies sit: a copy performs exactly like its original. If stake broke ties, a funded copier would take the builder's traffic. Ties stay with the earliest listing.

### 57.7 Propagation

Adopted 28 Oct 2026. `protocol/` gets new R6.22 (numbered after `dev`'s R6.21), R6.8, R6.9, R5.21 and R10.16, plus `bond.share_multiple` and `bond.share_reference`. Then: `formal/UnbShare.lean` joins the adopted count (309 → 320), whitepaper Draft 63, economy Draft 50, the proposal paper, the X article, arXiv, README and CONSOLIDATION.md. The calculator's bond model is already known drift (CONSOLIDATION item 10) and is not updated. §56 (contests) stays proposed.

## 58. Where UNB demand comes from; the target's price (settles R6.10); what's missing (owner, 2026-10-28)

Owner, 28 Oct 2026: "is value oftoken intrinsically backed by adoption of product", then "what about people wanting to index locking in", then "document this and what else are we missing and lets do lower of the two".

### 58.1 Where demand for UNB comes from (documented; no rule changes)

UNB has no claim on fees, no redemption and no floor. Holding it pays nothing, and the market sets its price. The protocol ties demand for it to activity in four ways:

| Source | What it scales with |
|---|---|
| **Buy-and-burn:** 5% of every fee buys UNB and burns it; supply is fixed (R10.2) | Dollar volume of calls. This is the only direct link. |
| **Bonds:** each indexing wallet locks one, filled from half of each claim swapped through the pool (R6.8) | The number of indexing wallets and the bond price. A wave of joins raises the price (R6.4). |
| **Bounties:** buyers' USDC is swapped into UNB | Spending on new routes. Builders receive 90%, and may sell it. |
| **Forfeits:** burned | Fraud |

- **Bonds don't scale with calls.** §57 sets who holds the bonds, not how many there are. With the reference as the mean, or per filled bond (58.3), the targets add up to at most `(1 + m)·N·B` when wallets share a base price. In the model (`tables.md`, 6 seeds), 20,000 calls a day locked 10.5M UNB and 200,000 locked 10.7M. Indexers locking UNB is the link to supply-side adoption, and the burn is the link to usage.
- **Earlier is better for building, not for holding.** The earliest listing wins ties, a copy always ties its original, and the default is sticky (δ at 95%). Records compound into capacity, rating weight and the refund right. Onboarding credits and phase-1 bounty budgets run out. Nothing favours early holders. Public copy must not say "get in early" about UNB; the honest version is "build early and your listing wins ties".
- **Fee-growth term rejected for now.** Making the bond price rise with total clean fees would tie bonds to volume without a price feed. But it would loop usage, the UNB price and the bond's dollar cost together (Terra, 2/27), so the burn stays the volume link.

### 58.2 Adopted: the target's price is the lowest since joining (settles R6.10)

1. **Joining.** A wallet joins in the epoch its first entry is listed. Its join price is what R6.5 gives a join in that epoch.
2. **Base price.** Its base price `B_a` starts at the join price. At each epoch close, `B_a ← min(B_a, B_t)`. R6.22's target uses `B_a`.
3. **Why "lowest since joining" and not just the lower of the join price and the price now.** The bond opens at 250,000 UNB. In the model a later wave peaked at 156,000, so the first wallets would have paid for it under the plain lower of the two. Applied every epoch, the lower of the two puts a wave's price only on the wallets that join in it. That is what the join-rate rule is for: pricing waves of new identities (spam, fake wallets, fraud).
4. **Lean,** in `formal/UnbShare.lean`, 4 theorems; 324 in all:
   - `target_mono_bond`
   - `wave_never_raises_target`: a rise never raises an existing wallet's target.
   - `rise_leaves_base`
   - `fall_lowers_base`: a fall lowers it.
5. **Simulation** (`sim/stake-share-2026-10-28/run_wave.py`): 300 wallets join over five days, listing from zero stake (R6.8), and the bond peaks at 156,000. With the reference of 58.3, using the lowest price since joining cuts incumbents' withheld claims from 8.1% to 3.1% over the 60 days after the wave.

### 58.3 Adopted: the reference is clean fees per filled bond

Owner, 28 Oct 2026: "ok go", on the proposal below. It replaces the fee-weighted median first recommended here, which the owner never adopted.

1. **The rule.** `φ̄` is the earning wallets' clean fees over the window, divided by the number of filled bonds among them. Each wallet counts as `min(1, S_b / B_b)`, the share of its base price it has filled.
   - A wallet whose bond is empty counts as no bond.
   - Stake above a full bond never counts.
   - If no bond is filled, every target is one bond.
   - This is the owner's "proportion of ownership to all other stakers": a wallet's share of the required stake follows its share of the fees, measured against the stake the others have actually posted.
2. **Notation.** From here, `φ_a` and `φ̄` replace §57's `F_a` and `F̄`, because `F` is the bond floor in `protocol/` and in the arXiv paper (which already used φ).
3. **Why not the mean.** In a join wave of 300 wallets listing from zero, the mean fell 72%. Incumbents had 36% of their claims withheld, against 6.2% with no wave. Wallets that hadn't posted any stake were moving every incumbent's target.
4. **Why not the fee-weighted median.** It held incumbents to 5.5% in the wave, but it breaks proportionality.
   - The top earner, with 27% of fees, held 2.9% of the stake, against 8.9% under the mean (no wave).
   - A wallet earning more than half of all fees becomes the median, so it owes one bond.
5. **Other rules tried and rejected** (`tables-wave.md`). A mean over wallets older than one window, and a mean that falls at most 2% an epoch, left incumbents at 29.0% and 30.5%. A mean over wallets earning at least 25% of it cut incumbents' withholding to 2.5%, but dropped the top earner to 2.0% of the stake.
6. **Evidence for per filled bond.**
   - With no wave it behaves like the mean: the top earner holds 8.8% of the stake against 8.9%, and 11.4% of claims are withheld against 12.1%.
   - In the wave, incumbents had 3.1% withheld, below the no-wave 5.9%, because the newcomers' fees count before their bonds do. This is `sim/stake-share-2026-10-28/tables-wave.md`.
   - **Where it still bites:** if newcomers post real stake at once, incumbents are withheld about as under the mean (35%). That is the rule working: someone added real stake, so keeping a proportional share means adding too. Withheld UNB stays the wallet's.
7. **Lean** (`formal/UnbShare.lean`, 4 theorems; 19 in the file, 328 in all):
   - `excess_never_counts`
   - `target_anti_ref`: a higher reference never raises a target.
   - `empty_bond_never_raises_target`
   - `nothing_filled_one_bond`
8. **`bond.share_reference` is removed.** The rule is in R6.22.

### 58.4 What else is missing

1. **The reference** was the largest effect found. 58.3 settles it.
2. **Identity sale.** Bigger bonds and records make an ERC-721 identity worth more to sell. The fix (a moved identity counts as leaving, R6.21) is on `dev` (§55, PR #11), not on staging. So are bounty UNB vesting and the earmark paying only for judged work.
3. **Net UNB flow is unmodelled.** The launch simulation assumes treasury and investors never sell, and doesn't include §57 or §58. What's missing is the buys (burn, bond fills, bounty swaps) against the sells (earmark, reserve, treasury from the month-12 cliff, builders), at pilot volumes, through the pool.
4. **Withholding swaps move the pool.** The model holds the UNB price fixed. A wave's bond fills buy through a thin pool just as the bond price rises.
5. **Excess unbonding when the price falls.** A falling `B_a` frees stake above target, which can be sold. This happens when joins are slow.
6. **The bond's dollar value after a UNB crash** (R6.2 forbids rescaling): the cost of a fake identity falls with the token. `bond.resize` is settled: the bond is competitive with no fixed size (`bond.open`, `bond.floor`, `bond.resize` retired).
7. **The payer audit (R6.13, OPEN).** Clean fees underpin capacity, §57 targets and `φ̄`, and link recall is unmeasured.
8. **The contract's epoch close.** Something has to update `B_a`, the fee window and `φ̄` for every wallet each epoch: who triggers it, and the gas. Unmeasured.
9. **§56 contests:** proposed and undecided. They depend on R5.15's open items.
10. **Drift:** the calculator's bond model (CONSOLIDATION item 10) and the website.

### 58.5 Propagation

Protocol: R6.10 settled; R6.22 uses `B_a`, `φ_a` and clean fees per filled bond; `bond.share_reference` removed. Then `formal/UnbShare.lean` (19 theorems, 328 in all), `sim/stake-share-2026-10-28/` (`run_wave.py`, `tables-wave.md`), whitepaper Draft 63, economy Draft 50, the proposal paper, the X article (no claim there changes), arXiv, README and CONSOLIDATION.md.

## 59. Fees count toward the target when claimed, not when vested (owner, 2026-10-29)

Owner, 29 Oct 2026: "okay what else are we missing", then "okay fix it" on the hole below.

### 59.1 The hole

- Withholding acts only on a claim, when it is made (R6.9).
- R6.22 built the target from clean fees over the vesting window, and R6.12's clean fees are fees on uses that finished vesting. So the target trailed claims by up to 14 epochs.
- A wallet claiming in large, infrequent batches was always judged against its old, low target. Its big claim was paid in full because the target hadn't risen yet. By the time those fees vested and raised the target, no claim was left to withhold from, and then the fees aged out of the window.
- Only R3.28 limits it: a payer may withdraw after 2 epochs, so the trick works wherever payers leave their deposits in place.
- R6.22 also didn't say whether its window counted from the use, the claim or the vest.
- The §57 and §58 simulations claimed every epoch with no lag, so they didn't see it.

### 59.2 Adopted

1. **A claim counts in `φ_a` when it is made.** `φ_a` is the wallet's claims made in the last `claims.vest` from payers an audit cannot link to the wallet. A claim later found to be from a linked payer drops out at the next epoch close.
2. **The claim counts before its own withholding.** R6.9 reads the target with the claim included, at the `B_a` and `φ̄` of the last epoch close.
3. **Order at the epoch close.** `B_a` is updated first (R6.10), then `φ̄` is computed from the stakes as they stand at the close.
4. **Capacity is unchanged.** R6.12's clean fees for capacity still count only once vested. A benefit is counted late and an obligation early: counting a claim before it vests can only raise the wallet's own target sooner, and fraud forfeits the unvested claim with the bond anyway (R6.16).

### 59.3 Evidence

- **Lean** (`formal/UnbShare.lean`, 4 theorems; 23 in the file, 332 in all):
  - `claim_counts_at_once`: a claim that takes a wallet past its filled bond is withheld from at once, whatever the target was before it.
  - `claimRun_bound`: separate claims fill at most half their total, and never past the target that all of them together give.
  - `batch_never_withholds_less` and `batch_never_withholds_less_target`: one claim of a batch fills the bond at least as far as the same fees claimed separately, for any target that rises with fees, and for R6.22's.
- **Simulation** (`sim/stake-share-2026-10-28/run_claims.py`, `tables-claims.md`; 6 seeds; the same market in every column, with a randomly drawn half of the wallets claiming every 1, 15 or 30 epochs; payers never withdraw, which is the batcher's best case):

| Fees count | Batching half claims every epoch | every 15 | every 30 |
|---|---|---|---|
| When vested (the old reading): batching half's claims withheld | 8.1% | 8.3% | **2.2%** |
| When claimed (adopted): batching half's claims withheld | 8.3% | 8.3% | **11.8%** |

- Under the old reading, batching every 30 epochs cut the batching half's withholding by about three quarters. Under the adopted rule, it raises it.
- Batching every 15 epochs gains nothing under either reading, because the previous batch is still in the 14-epoch window when the next arrives.
- **A side effect.** With 30-epoch batching under the adopted rule, the other half's withholding fell from 11.4% to 9.5%. A batcher's fees count at a high level for 14 epochs and not at all for the next 16, and while they don't count its bond leaves `φ̄`'s denominator. That costs the batcher more than it saves the others. An owner splitting into batching and non-batching wallets loses on the batching side (+3.5 points) more than it saves on the other (−1.9).
- The adopted rule changes the §57 and §58 figures very little: with every wallet claiming every epoch it reproduces them exactly (the simulation's default always counted claims at once).

### 59.4 Still missing

- Item 2's "drops out at the next epoch close" needs the payer audit (R6.13, OPEN) to say when a link is found.
- Who may fund another wallet's bond, and that a backer then has no claim on it, is unwritten (§58.4 follow-up).
- The other §58.4 items stand.

### 59.5 Propagation

Protocol: R6.22 (claims counted when made, the epoch-close order, the claim counted before its withholding), R6.9, the `φ_a` and `φ̄` symbol rows, and 00-intro. No parameter changes. Then `formal/UnbShare.lean` (23 theorems, 332 in all), `sim/stake-share-2026-10-28/` (`run_claims.py`, `tables-claims.md`), whitepaper Draft 63 (`CHANGES-v63.md` item 14), economy Draft 50, the proposal paper, arXiv, the X article (no claim there changes), the formal README, README and CONSOLIDATION.md.

## 60. Backing another wallet's bond (owner, 2026-10-29)

Owner, 29 Oct 2026: "o solv it too", on the gap §59.4 left: who may fund another wallet's bond, and what a backer then has.

### 60.1 The gap

- §57.3 says rented stake is harmless because borrowed UNB can only back share already earned. Nothing said whether another address may fund a wallet's bond, whose UNB it then is, or what happens to it on fraud.
- Left open, backers would need the protocol to track them to get their UNB back, and the next step is a protocol cut for backers: stake-to-earn by another name (§57.6, R5.21).

### 60.2 Adopted (R6.23)

1. **A top-up is the wallet's own signed write** (R6.18). The UNB for it MAY come from any address.
2. **Once posted, the UNB is the wallet's.** It counts in `S_a` like any other stake. A fraud proof forfeits it with the rest of the bond (R6.16), and unbonding (R6.14, R6.22) releases it to the wallet alone.
3. **The contract records no backer.** A backer has no claim on the bond, the wallet's claims or fees, a pick, capacity or any decision, and the contract pays a backer nothing.
4. **Private arrangements stay private.** A loan, or a share of the wallet's USDC, is between the backer and the wallet; the protocol neither enforces nor reads it.
5. R6.8's "The wallet MAY top up at any time" now adds "with UNB from any address (R6.23)".

### 60.3 Why

- **Backed stake does what any stake does:** it fills the bond toward the target, so less of the wallet's claims is withheld. It buys no picks (R5.21), no capacity (R6.13) and no lower target (R6.22 reads no stake but the reference's fill weights).
- **A backer bears the wallet's fraud risk for no protocol reward,** so it must judge the wallet by its record. That is Buterin's security deposit (reading pack 1/02) with a third party choosing to post it: the deposit is still lost on provable misbehaviour.
- **The signature requirement** stops anyone filling another wallet's bond unasked. Filling empty bonds raises the number of filled bonds in `φ̄` and so the other wallets' targets; with the signature, only a wallet can choose to count as filled.
- **Rejected: a protocol backer registry** (backers recorded, repaid on unbonding ahead of the wallet, or paid a share). It would make backing a yield product and give capital a voice in the bond that R5.21 denies it.

### 60.4 Evidence

- **Lean** (`formal/UnbShare.lean`, 3 theorems; 26 in the file, 335 in all): `backer_part_forfeited` (every top-up, whoever supplied it, is part of what a fraud proof burns), `topup_never_raises_withholding` (backing only ever lowers withholding) and `fill_at_most_one` (however much a wallet is backed, it counts as at most one filled bond toward `φ̄`). With `Unb.capacity_ignores_stake`, nothing a backer adds buys capacity.
- Not proved: that the contract pays unbonded stake to the wallet alone and records no backer. The model has no backer to pay, so this is a contract property to test.
- **Simulation:** the §57 runs already give capital-rich wallets (borrowed or owned) unlimited stake; with picks by results they took 4.6% of fees, as with no extra stake.

### 60.5 Still missing

- **When the payer audit finds a link** (R6.13, OPEN (owner)): this decides when a linked claim drops out of `φ_a` (§59.4).
- The other §58.4 items stand.

### 60.6 Propagation

Protocol: new R6.23, R6.8 amended, 00-intro. No parameter changes. Then `formal/UnbShare.lean` (26 theorems, 335 in all), whitepaper Draft 63 (`CHANGES-v63.md` item 15), economy Draft 50, the proposal paper, arXiv, the formal README, README and CONSOLIDATION.md. The X article makes no claim about backing and is unchanged.

## 61. Unverified entries stay visible and usable; exploration on every route (owner, 2026-10-29)

Owner, 29 Oct 2026: "what if routes are still visible and usable just tagged unverified", then "okay lets do that - and we can mitigate damages by having a security layer where the endpoints that the client calls when fetching routes from another must match the domain they asked for".

### 61.1 The gap

- Listings are public and only accumulate (R2.16), so routes were never hidden. What a new entry lacked was picks: exploration went only to gaps, intents where no candidate passed anything in the last epoch (R3.4).
- So on a route with a working default, a better challenger got no uses, collected no evidence and could never pass the switch test (R5.17). R5.18's informative note said this was unspecified.
- The §57–§60 simulations gave 5% of every route's picks to new entries, which the protocol didn't allow. Their figures assumed the rule adopted here.

### 61.2 Adopted

1. **Every live entry is shown, tagged** (R3.36). The default comes first. An entry with fewer than `ranking.unverified_uses` (30, proposed) counted uses is tagged unverified. An entry off the ranking (R7.12) is shown as unavailable and not called. An entry ended by fraud (R6.16), or on a route its site delisted (R4.17), is not callable.
2. **Agents may use unverified entries** (R3.37): by naming one, or on a retry after the default failed.
3. **Exploration on every intent** (R3.4): `ε` = `ranking.exploration_share` (5%, proposed) of picks goes to unverified entries, whether or not a working entry exists.
4. **Damage limits:**
   - Exploration picks are made only for payers with the refund right (R4.22), so a failed one costs the payer only the serving share, and the contributor bears the rest.
   - Never on an entry that changes state (R1.25) or needs a sign-in. An unverified entry that changes state is called only when the agent names it.
   - The owner's security layer, in its adopted part: an unverified entry that needs a sign-in is called only if every host its request and its redirects go to has the same registrable domain (Public Suffix List) as the site the agent asked for. Hosts on other domains are §62, proposed.
5. Evidence from all these uses counts under R5.18 like any other, so friends opting in to a contributor's entry don't count.

### 61.3 Evidence

`sim/stake-share-2026-10-28/run_explore.py`, `tables-explore.md` (6 seeds, 300 routes, 365 days; assumed inputs; every payer has the refund right and nobody self-pays). A better entrant lists after day 0 with a pass rate above its route's default by more than δ.

| | Gaps only (before) | Challenge 2% | **Challenge 5% (adopted)** | Challenge 10% | 5%, unverified up to 300 uses |
|---|---|---|---|---|---|
| Better entrants that took the default within 60 days | 0% | 16% | **33%** | 33% | 43% |
| Median days to take it | – | 29.8 | **20.3** | 11.3 | 24.8 |
| Routes whose default is the best entry, day 365 | 67% | 75% | **77%** | 77% | 87% |
| Failed calls, last 90 days | 11.0% | 9.9% | **9.2%** | 9.8% | 9.4% |
| Original builders' fees on copied routes | 96.6% | 94.8% | **95.6%** | 93.2% | 91.0% |

- Gaps-only exploration behaved exactly like no exploration: no better entrant ever took a default.
- At 5%, failed calls fall from 11.0% to 9.2% because better routes take over.
- 10% switches faster but spends more picks on weak entries.
- A higher unverified cap leaves more routes with the best default (87%), but exploration keeps feeding changed copies that can never win (ties go to the earlier listing), so builders keep less (91.0%). The cap stays at 30 for the pilot to fit.
- Not modelled: self-payment, which R5.18's link filter handles; payers without the refund right; state-changing routes.

### 61.4 Propagation

Protocol: R3.4 rewritten; new R3.36 and R3.37; R5.18's informative note; `ranking.exploration_share` description; new `ranking.unverified_uses`; 00-intro. No new Lean theorems: R5.17's switch theorems already cover what evidence does. Then whitepaper Draft 63 (`CHANGES-v63.md` item 16), economy Draft 50, the proposal paper, arXiv, README and CONSOLIDATION.md.

## 62. Which hosts a route may call for a site (owner, 2026-10-29; adopted the same day)

Owner, 29 Oct 2026: "sometimes there may be a different url for the api vs the domain/subdomain, this one needs to be verified over time or osmehting - how would you solve this bit?"

### 62.1 The problem

- A route records the host it calls (`d`, R2.1), and R2.7 sends a request only there. But `d` is the contributor's claim. Nothing binds it to the site the agent asked for.
- A route filed under `example.com` that calls `attacker.net` could take the user's session tokens (a route's derivations rebuild bearer headers from stored values, R2.9), take the user's inputs, or return fake data.
- Legitimate sites often call other hosts: `api.example.com` (same site), `example-api.net` (their own other domain), or shared services such as `xyz-dsn.algolia.net`, `*.cloudfront.net` or `firestore.googleapis.com`.

Adopted 29 Oct 2026: the owner first suggested using the declared kind alone, "perfect we can use the declared version since cors requires it". After 62.6 below, the owner answered "yes" to adopting all three kinds. Rules: R2.27 and R2.28, amended R2.7, R3.37 and R4.17, and `routes.binding_window` (30 epochs, proposed).

### 62.2 A host is bound to a site by one of three kinds of evidence

A client sends a route's request, and any session value, only to hosts bound to the site the agent asked for. Bindings, from strongest:

1. **Same site (immediate).** The host's registrable domain under the Public Suffix List equals the site's. `api.example.com` is bound to `example.com`. The list's private section makes each tenant of a shared host its own site (`x.herokuapp.com`, `x.cloudfront.net`), so a tenant never binds its neighbours.
2. **Declared by the site (immediate, checked by the client).** Any one of:
   - the site's verified owner lists the host in its on-chain site policy (`setSitePolicy`, R4.17);
   - the site serves a well-known file listing its API hosts. Chrome's Related Website Sets (`/.well-known/related-website-set.json`) is the existing format for "these domains are one party";
   - the site's own HTTPS pages send a `Content-Security-Policy` whose `connect-src` names the host. That is the site telling browsers which hosts its own scripts may call.
3. **Seen in use (the "verified over time" part).** The site's own top-level page, loaded by the client's own browser, sends a request to the host. A node has a browser, so each client can check this itself rather than trust anyone:
   - The check loads the site's page and records the requests its own scripts make: the request's `Origin` is the site and its initiator is a script served by the site or a bound host.
   - It runs cookieless for public routes, and under the owner's own sign-in for signed-in ones. That is the user's own browser on the real site, so nothing leaks.
   - A binding seen this way holds for a window (proposed 30 epochs) and is re-checked when it expires, when the route fails, or when the site's scripts change. A host the site stops calling drops out.
   - Nodes MAY publish signed observations (the page URL, the initiating script's URL and content hash, and the host) so other clients know which hosts to check first. An observation is a hint, never a binding: a client binds only what it, or the site, confirms. A thousand fake observations bind nothing.

Shared hosts need the narrowest binding: the full host name, never a wildcard. Where the tenant is in the path (for example `googleapis.com/…/projects/x`), the binding is to the host and a path prefix, and only by evidence of kinds 2 or 3.

### 62.3 What a client does with it

| Host | Public route | Signed-in route |
|---|---|---|
| Bound (any kind) | Called | Called, with the session values the site's own page would send to that host |
| Not bound | Called only when the agent names it, with no session value and no user input marked sensitive; tagged "host not verified" | Refused |

On every call, bound or not:
- every redirect hop is checked the same way;
- the resolved address must be public (no private, loopback, link-local or cloud-metadata addresses, checked after DNS resolution so rebinding fails), extending R2.12 from publishing to calling;
- HTTPS only;
- a derivation script (R2.9) must come from the site or a bound host and match its pinned hash.

### 62.4 Why this shape

- **The client checks for itself.** The strongest evidence about which hosts a site uses is the site's own page in the user's own browser, which a node already has.
- **Crowd votes would be gameable.** Observations from many unlinked nodes are only hints, and binding on them would let a Sybil set bind anything. That is why kind 3 is self-checked.
- **It uses web standards sites already publish:** the Public Suffix List, CSP `connect-src` and Related Website Sets.
- **It fails closed for signed-in calls,** where the damage is session theft, and stays open for public reads, where the damage is a bad response that the pass check (R3.17) and the refund right already price.

### 62.5a CORS, and why it binds nothing on its own

- The owner's suggestion was that CORS already requires a declaration. It does, but the declaration comes from the API host: `Access-Control-Allow-Origin` is the host saying which sites may call it.
- In the attack this rule guards against, the host is the attacker's. A route filed under `example.com` that calls `attacker.net` gets whatever CORS answer `attacker.net` chooses to send, including `Access-Control-Allow-Origin: https://example.com`. CORS protects an API host from other sites; it doesn't protect a user from a host that claims to serve a site.
- The node also replays calls directly, not from a page, so CORS never applies to its own calls.
- So binding needs evidence from the site, the one party an attacker can't stand in for. Kind 3 carries the CORS check with it: only the site's real page can make the request, and it succeeds only if the host's CORS accepted the site's origin.
- Declarations alone (kinds 1 and 2) were considered. Most sites send no CSP `connect-src`, and almost none will have an on-chain policy or a Related Website Sets file at launch. Without kind 3, most signed-in routes whose API is on another domain would be refused.
- CSP wildcards (`*.algolia.net`) and scheme sources (`https:`) bind nothing on their own (R2.27(b)). A wildcard over a shared service would bind every tenant of it, the attacker's included.

### 62.5 Open

- Settled in 62.8: hosts built at run time, the site policy's encoding, whether a refused call is a failed use, and clients without a browser. Measured in 62.7. What remains is in 62.9.
- **Evidence still to gather:** what share of routes call a host outside the site's registrable domain, and how many of those each kind of evidence binds. The 35 sites of `sim/rebuild-2026-10-26/` are the natural set, but their records hold page URLs, not the hosts each route calls, so this needs a new run that logs request hosts, CSP headers and well-known files.

### 62.6 Propagation

Protocol: new R2.27 and R2.28; R2.7 (requests and session values only to bound hosts), R3.17 (a line passes only if its final URL is on a bound host), R3.37 and R4.17 (site policy lists hosts) amended; new `routes.binding_window` (30 epochs, proposed); 00-intro. No Lean theorems: binding is a client check on evidence from outside the contract. Then whitepaper Draft 63 (`CHANGES-v63.md` item 17), economy Draft 50, the proposal paper, arXiv, README and CONSOLIDATION.md.

### 62.7 Measured: which hosts real pages call (29 Oct 2026)

Owner, 29 Oct 2026: "can you measure and fill gaps". `sim/host-binding-2026-10-29/`: 235 pages (the 35 test-task pages of `sim/rebuild-2026-10-26/` and the home pages of the 200 registry sites), each loaded once in headless Chromium, cookieless, with every fetch and XHR logged alongside the script that made it, the CSP and the Related Website Sets file. Query strings were dropped before writing.

- **Pages:** 131 made at least one data call (2xx JSON, at least 300 bytes), and 78 of them called a data host on another registrable domain.
- **Data hosts:** 41% are on the page's own registrable domain, 18% are telemetry, and 41% are on another domain.
- **How the other-domain hosts would be bound:**
  - an exact CSP entry: 13%; a wildcard or scheme source covers 5% more, and binds nothing;
  - a Related Website Sets file: none (one page served a valid file);
  - seen, called by the site's own code: 25%;
  - called only by a third-party script the page loaded: 63%. Of that, 58% are ads, bot checks (AWS WAF), consent managers and chat or video widgets, and 5% are the site's own sister domains (Yahoo `yimg.com`, Alibaba `alicdn.com`, Seznam `sdn.cz`, `eventbrite.sg` via `eventbrite.com`, Bing via `msn.com`; labelled by hand).
  - Tenants of shared hosts: 4%.
- **Pages whose data calls all go to bound hosts:**

| Binding allowed | Share |
|---|---|
| Same site only | 40% |
| Plus declarations | 50% |
| Plus kind (c) from the site's own code | 62% |
| The same, counting only the site's own data | 96% |
| Plus kind (c) from any script the page ran | 100% |

### 62.8 Gaps filled (adopted with the measurement)

1. **Third-party scripts** (R2.27(c)). A request seen from any script the page ran binds the host for public calls. It binds the host for signed-in calls only if the site's own code made it: a script served by the site or by a host bound for signed-in calls, or code such a script evaluated. So an ad, a bot check or a widget can never receive the site's session. The site's own data hosts are still bound on 96% of pages.
2. **Session values** (R2.28). To a host bound only by kind (c), a client sends only the session values the site's page was seen sending to that host.
3. **Hosts built at call time** (R2.28), such as Algolia's per-app `<app>-dsn.algolia.net`, seen on 6 sites: the concrete host is checked before the call.
4. **A refused call isn't a failed use** (R2.28). It is never made, so it makes no line and no rating. The client skips the entry for that site until the host is bound.
5. **Clients without a browser** (new R2.29) bind by kinds (a) and (b). They may accept a kind-(c) binding checked by another node of the same owner (its R1.18 certificate), never another owner's.
6. **The site policy's host list** (R4.17): at most `routes.site_hosts_max` (64, proposed) exact host names, in lowercase ASCII (IDNA A-labels), each optionally with a path prefix, and no wildcards. This is how the 5% of sister domains get bound for signed-in calls.

### 62.9 Still open

- The window length, `routes.binding_window` (30 epochs, proposed). One load per page can't tell how often sites change their API hosts; it needs repeated loads over weeks.
- Signed-in pages weren't measured.
- How a client resolves the script behind eval'd or bundled code (`webpack-internal://` frames), which decides "the site's own code".

## 63. Payment points, friction and adoption (owner, 2026-10-29)

Owner, 29 Oct 2026: "can you identify payment points and friction points in the network and protocol design and see if adoption is easy", then on the five changes proposed: "1 looks good. 2. looks good - whats 3? 4 looks good 5 looks good - take it out".

### 63.1 Where money moves

| Payment point | Who pays whom | Asset | Settles |
|---|---|---|---|
| Funding a deposit (card, USDC on Arc, or bridged in) | owner → Settlement | USDC | withdrawals after 2 epochs |
| Agent key grant (`authorizeAgent`) | an on-chain write | gas | once per key |
| Detail fetch (voucher, off-chain) | payer → contributor 55%, site escrow 30%, server 5%, platform 5%, burn 5% | USDC | at claim |
| Skill call, execute price | payer → author or site 90%, platform 5%, burn 5% | USDC | at claim; the site enforces its execute price |
| Claim batch, through a relayer | payee; relayer fee from the payout | USDC | final at once; vests 14 epochs |
| Withholding while short | half of each claim → pool (4%) → bond | USDC → UNB | released 30 epochs after unbonding |
| Burn | 5% → pool (4%) → burned | USDC → UNB | per claim (per epoch from §63) |
| Failed line | with the refund right: the serving share, burned; without: the full price | USDC | at claim |
| Site escrow | escrow → site after a DNSSEC proof | USDC | after the waiting period (not set) |
| Onboarding | reserve sells UNB for trial credit and 3 sponsored writes | UNB → USDC | daily budget |
| Buyer bounty | funder → escrow → on the funder's fetch → pool (4%) → builder 90% | USDC → UNB | fills the bond first |
| Reserve bounty (first year) | reserve → builder 50,000 UNB, founder-judged | UNB | on acceptance |
| Listing root, relaying | gas, repaid from the first claim; the reserve posts a root hourly | USDC | per write |
| Fraud forfeit | bond and unvested claims, burned | UNB, USDC | on proof |

Nobody needs UNB to pay, and a contributor never buys UNB: the bond fills from its own earnings. Before §63 the one exception was the reserve-bounty deposit.

### 63.2 Friction, by role

- **Contributors (the main blocker).**
  - A new contributor was barely paid for two months, whatever its route's quality. Capacity started at $2 a day and grew only from vested clean fees, so it was flat for 14 epochs, and on top of that came vesting and half of each claim withheld. A $200-a-day route reached full demand on day 76 and could withdraw $144 by day 60 (`sim/adoption-2026-10-29/`). The demand over the cap went to worse entries, partly undoing §61.
  - A contributor must keep a node online to serve its entries, or they go dark (R7.1). Naming a host is open (`hosts.rule`).
  - Claims are tiny (about $0.0055 a fetch to the contributor) and should be made within 2 epochs. Each claim swapped its own few-cent burn (R4.8 open), and the relayer margin was unset.
  - A reserve-bounty submission needed a 5,000 UNB deposit, so a newcomer had to buy UNB first.
- **Websites.** Being used costs nothing, but both claiming escrow and delisting needed a DNSSEC proof (R4.14, R4.17). Most domains have no DNSSEC, and the alternative is open (R4.15). So most sites could neither be paid nor say no.
- **Payers.**
  - Moderate if direct: a wallet, USDC on Arc and an agent-key grant (the fourth write; three are sponsored).
  - New payers pay for failed calls until they have 20 paid calls on 3 sites.
  - Easy through the hosted browser, which is sold in dollars.
- **Operators.** Index nodes are unpaid, the relayer margin was unset, and everything sits on one stack (Arc, ERC-8004, Circle wallets) and one pool at a 4% fee.

### 63.3 Adopted

1. **Capacity grows from claimed clean fees** (R6.12). A line counts when claimed, and drops out if forfeited or if its payer is later found linked. Vesting still holds what can be withdrawn, and a forfeit still takes unvested claims.
   - Modelled: a $200-a-day route reaches full demand on day 32 instead of 76, and can withdraw $2,339 by day 60 instead of $144.
   - A $10 starting capacity would bring that to day 21; it was shown and not adopted.
   - This revises §59.2 item 4: claims now count when made for both the target and capacity, and vesting protects payouts, not counts.
2. **Sites can opt out without DNSSEC** (new R4.32; numbered after §54's R4.30–R4.31). A client honours a robots group naming the product token `Unbrowse` (RFC 9309) on the host a route calls, re-read at most `routes.optout_recheck` (1 epoch, proposed) apart. Releasing escrow still needs a domain proof. The `*` group doesn't count, because a call is made for a user, as a browser makes it.
3. **Burn swaps batched; relayer margin set** (R4.6, R4.8, R1.7, R6.18).
   - Burn USDC accrues in a buffer. Anyone may call `burnBatch` once per epoch, which swaps at most `fees.burn_batch_max_share` (0.5%, proposed) of the pool's USDC reserve and is reimbursed at gas plus the margin. No price feed is read.
   - `relay.margin` = 10%, proposed.
   - Whether the batch sets a minimum output stays open.
4. **No up-front bounty deposit** (R8.21). A rejection costs the builder 10% of the reward, taken from its next reserve reward and burned. A builder with that cost unpaid has at most one submission pending.
   - The launch simulation's farming table (section 7) shows review by record alone stopping farming: no farmer wallet won, even with no deposit, at 2% and 10% junk acceptance. So the deposit only taxed newcomers.
   - "What counts as a delivery record" (R8.22) is now load-bearing.

### 63.4 Proposed, not adopted: hosts a contributor names (item 3; `hosts.rule`)

The owner asked what this was.
- A contributor's signed host list, in its listing or identity metadata, names nodes that serve its entries. Each host is paid the 5% serving share of the passed lines it serves.
- Hosts need no bond: a host can't change a body, because clients check it against the contributor-signed content identifier. It can only go down, and the liveness rule already takes the entry off the ranking, so contributors pick reliable hosts.
- The cost is privacy: a host sees which payer fetches what, as a contributor's own node does today (`privacy.relay`, open).
- It would let a contributor list from a laptop. Awaiting the owner's decision.

### 63.5 Still open

- A non-DNSSEC proof for releasing escrow (R4.15).
- The escrow wait and unclaimed escrow.
- Payers paying for failures before the refund right.
- The fourth write (`authorizeAgent`) being unsponsored.
- Unpaid index nodes.
- What counts as a delivery record (R8.22).

### 63.6 Propagation

Protocol: R6.12, R6.22's informative note, R4.6, R4.8, new R4.32, R8.21, R1.7 and R6.18; new `fees.burn_batch_max_share` and `routes.optout_recheck`; `relay.margin` set; `bounty.deposit` redescribed; 00-intro. No Lean theorem changes (`Unb.capacity_monotone` holds). The calculator's capacity model is known drift. Then whitepaper Draft 63 (`CHANGES-v63.md` item 19), economy Draft 50, the proposal paper, arXiv, README and CONSOLIDATION.md.


## 64. How the papers are structured (owner, 2026-10-29; no rule or number changes)

Owner, 29 Oct 2026: "the papers aren't structured well enough. Think of what technical people and investors want to see. Put what the token is used for, and the tokenomics simplified, as an abstract on top. Reference the best docs and papers."

### 64.1 Done (structure only)

1. **`papers/abstract.md`, *Unbrowse in one page*.** In order: what Unbrowse does; who pays and in what; what UNB is used for, one line per use; supply, allocation, unlocks, where fees go and why a token is needed, with one flow diagram; the top risks; what is TBD. Every number is a `params.toml` placeholder filled by `tools/paper.py`. README links to it at the top.
2. **A "UNB in brief" block** (7 sentences) above the abstract of `whitepaper.md` and `economy.md`.
3. **Whitepaper order:** problem (§1), model (§2), storage and discovery (§3), payment, selection, bounties, the token, the bond (§4–§8), governance and handover (§9, the Ostrom table moved here so it points back to rules already introduced), security and threat model (§10, with an attacker statement), evaluation (§11, one table of measured, modelled and proved results), limits (§12), conclusion. Modelled numbers moved out of the mechanism sections into §11 and the appendices.
4. **Economy order:** who pays (§2–§5), what UNB does (§6 bounties, §7 reserve phases, §8–§10 bond, target, capacity), supply (§11–§13), value flow (§14–§15), risks (§16–§17).
5. **`papers/STRUCTURE.md`:** the structure engineers and investors expect, the one chosen, and the paper or docs site each choice comes from, with links.

### 64.2 Not decided (listed in the abstract as TBD; owner's call)

The pool seed's lock term (`pool.seed_lock`); the treasury's team and investor split (a cap-table matter, §50.1 item 1); UNB decimals (`supply.decimals`); re-sizing the bond (`bond.resize`); the daily match budget and minimum bounty (now 1,000 UNB, the unit bounties are posted in); judged bounties after the first phase (`allocation.earmark_after_phase1`); the onboarding daily budget (`onboarding.daily_alternative`); the escrow wait and unclaimed escrow; the pilot's length.

### 64.3 Propagation

`papers/abstract.md` (new), `papers/STRUCTURE.md` (new), `papers/whitepaper.md`, `papers/economy.md`, `papers/README.md`, `README.md`, rebuilt `papers/build/`. Protocol, proofs, calculator and arXiv unchanged: no rule or number moved.

## 65. Unbrowse owns 40%, unlocked over time (owner, 2026-10-29; replaces §49.1a and §50.1 item 1)

> Superseded by §68 (2026-10-29): the allocation numbers below no longer apply.

> Corrected by §66 (2026-10-29): the old token is abandoned, so the line this section set aside for its holders is gone and builders are 30%, not 25%. The tables and items below are restated with that correction.

Owner, 29 Oct 2026: "tokenomics are wrong - should be 40% owned by us unlocked over time rmb some on tge etc refer to andrew seb - no more 10%".

Andrew Seb, launch adviser (calls of 12, 20 and 23 Oct 2026, memory-index Unbrowse observations): about 40% in a developer wallet for incentives and holder compensation; 5–10% of supply for the market maker, held apart from the developer wallet; locks applied when the token leaves stealth.

### 65.1 The gap

§49.1a and §50.1 gave the founder 51%: a 10% pool seed plus 41% earmarked for indexers, with nothing of its own (`founder_own` 0); the team's stake came from a 29% treasury and investor line. The owner reads that as wrong on two counts: Unbrowse should own its share outright, and the 10% pool-seed line should go.

### 65.2 Adopted

1. **Unbrowse (the team and the company) owns 40% of supply.** It is Unbrowse's, not earmarked away. Investors, if any, sit **inside** this 40%: investor UNB comes out of Unbrowse's share and unlocks no faster than it. There is no separate treasury or investor line, so insiders hold at most 40% in all. How the 40% divides between team, company and investors is a cap-table matter.
2. **The unlock: 10% of supply at the token launch (TGE), the other 30% by time:** nothing for 12 months, then monthly, linear, over 36 months. These are the treasury's existing cliff and duration (§38, A24); nothing in the spec argues for others. Usage, paid volume and price are not inputs.
3. **"No more 10%" is read as two things.** (a) At most 10% of total supply is liquid at TGE from Unbrowse's 40%, so the TGE unlock is set at that ceiling. (b) The old 10% pool-seed line is gone as a separate founder line. **Unconfirmed: the owner must confirm this reading.** If "no more 10%" meant something else (for example, no 10% pool seed at all, with less unlocked at TGE), only `allocation.unbrowse_tge` and `allocation.unbrowse_vested` change.
4. **The rest, 60%, is not Unbrowse's:**

| Line | Share | Moves only as | Status |
|---|---|---|---|
| Rewards reserve | 20% | bounty rewards, onboarding, partner bonds (R9.14), unchanged | adopted (§48.1) |
| Builders | 30% | releases to indexers against judged bounties, then bounty matches: the old earmark's rules (§49.1, §55), now in a contract nobody owns | proposed |
| Liquidity and market maker | 10% | the pool seed (LP position locked) and the market maker's two-sided inventory, in wallets apart from Unbrowse's; never sold by Unbrowse | proposed; Andrew's range 5–10%, set at the top so pool depth matches the old 10% seed |

Builders absorbs the remainder. The old earmark was 41% and the launch simulation released about 49M UNB by month 12 and 58M by month 48 under judged bounties only (S55, modelled), so 30% (300M) is not the constraint.

5. **Retired:** `allocation.founder` (51%), `allocation.pool_seed` (10%), `allocation.earmarked` (41%), `allocation.founder_own` (0), `allocation.treasury` (29%); the Lean theorems `full_earmark_own_zero` and `full_earmark_releases_nothing`. D-team (Annex C.2) is settled: the team's share is Unbrowse's 40%.

### 65.3 Unlocked supply by month (UNB, millions; scheduled lines exact, earned lines modelled)

| Holder | TGE | 6 | 12 | 24 | 48 |
|---|---|---|---|---|---|
| Unbrowse: TGE part | 100 | 100 | 100 | 100 | 100 |
| Unbrowse: vesting part | 0 | 0 | 0 | 100 | 300 |
| Liquidity and market maker | 100 | 100 | 100 | 100 | 100 |
| **Scheduled, at most** | **200** | **200** | **200** | **300** | **500** |
| Rewards reserve, paid only as earned (modelled, §49.1 item 6) | 0 | – | – | – | about 62 |
| Builders, released only as earned (modelled, S55) | 0 | – | about 49 | – | about 58 |

The vesting part follows `treasuryVested(300M, 12, 36, t)`: 0 through month 12, then 8.33M a month, 100M at month 24, all 300M at month 48. Unbrowse's unlocked amount is 10% of supply from TGE to month 12, 20% at month 24 and 40% at month 48. "Unlocked" means Unbrowse may move it; it does not mean sold.

### 65.4 Proved

`formal/UnbLaunch.lean` §12: Unbrowse's released UNB never exceeds its schedule (TGE part plus `treasuryVested`) under any sequence of operations; before the cliff it never exceeds the TGE part; with the TGE part at most 10% of supply, nothing Unbrowse releases before month 12 exceeds 10% of supply; the adopted numbers give 100M, 100M, 100M, 200M and 400M at months 0, 6, 12, 24 and 48; the four lines sum to the supply. Monte Carlo L9 (now with a TGE part) and L10 (the adopted schedule).

### 65.5 Open (owner)

- Confirm the "no more 10%" reading (65.2 item 3).
- Builders 30% and liquidity and market maker 10%: proposed sizes. Andrew's range for the market maker: 5–10%.
- The pool seed's lock term (`pool.seed_lock`) and the market maker's terms.
- What Unbrowse does with its TGE 10%, disclosed at launch (R11.6).
- Investor terms inside the 40%.

### 65.6 Propagation

`protocol/params.toml` ([allocation], [vesting], [pool]), `protocol/spec/01-accounts.md`, `08-bounties.md`, `09-supply.md`, `10-constitution.md`, `11-launch.md`, `12-annex.md`; `tools/protocol.py` sums; `formal/UnbLaunch.lean` §9, §10.2 retired, §12 added; `formal/UnbMonteCarlo.lean` L1, L9, L10; `formal/launch_defs.json`; `formal/README.md`; calc `supply.*`; `papers/abstract.md`, `economy.md`, `whitepaper.md`; `README.md`; `arxiv/main.tex` and `arxiv/anc/`; the X article draft; rebuilt PDFs.

## 66. The old token is abandoned; builders are 30% (owner, 2026-10-29; corrects §65)

> Allocation numbers superseded by §68 (2026-10-29). Item 1 (the old token is abandoned) stands.

Owner, 29 Oct 2026: "why's there fdry migration - we're abandoning it entirely".

### 66.1 The gap

§65 added a 5% line for holders of the old token (FDRY), paid from a snapshot. That was the drafting agent's error. It also reversed the 24 Oct decision (C4, §33) that already removed the old token's airdrop and allocation. The owner has not changed that decision.

### 66.2 Adopted

1. **FDRY is abandoned entirely.** There is no migration, airdrop, snapshot, swap bonus or any allocation to its holders, and none is planned. The old token is not touched.
2. **The 5% moves to builders.** Builders go from 25% to 30%, still `proposed`. The rest of §65.2 is unchanged:

| Line | Share | Status |
|---|---|---|
| Unbrowse (team and company; investors inside) | 40%: 10% at launch, 30% vesting (12-month cliff, then 36 months) | launch 40% as §65; the 10% reading unconfirmed |
| Rewards reserve | 20% | adopted (§48.1) |
| Builders | 30% | proposed |
| Liquidity and market maker | 10% | proposed |

3. **Retired:** `allocation.fdry`; rule R9.13 (a tombstone stays so rule numbers do not move); calc input `supply.fdry_share` (it stood at 0 before §65, and its Q11 insider block goes with it).

### 66.3 Unlocked supply by month (UNB, millions)

| Holder | TGE | 6 | 12 | 24 | 48 |
|---|---|---|---|---|---|
| Unbrowse | 100 | 100 | 100 | 200 | 400 |
| Liquidity and market maker | 100 | 100 | 100 | 100 | 100 |
| **Scheduled, at most** | **200** | **200** | **200** | **300** | **500** |
| Rewards reserve, paid only as earned (modelled) | 0 | – | – | – | about 62 |
| Builders, released only as earned (modelled, S55) | 0 | – | about 49 | – | about 58 |

The builders pot is 300M. The launch simulation ran on an earlier 410M pot and released about 49M by month 12 and 58M by month 48; the rate does not depend on the pot's size while any is left, so the 300M is not the constraint.

### 66.4 Proved

`formal/UnbLaunch.lean` §12 `allocation_sums`: 4000 + 2000 + 3000 + 1000 = 10000 basis points; at S = 10⁹ the genesis amounts sum to S exactly (`decide`). The other §12 theorems do not depend on the builders' size.

### 66.5 Open (owner)

- Builders 30% and liquidity and market maker 10%: proposed sizes.
- Everything still open in §65.5 except the old token's terms, which no longer exist.

### 66.6 Propagation

`protocol/params.toml` (`allocation.fdry` removed, `allocation.builders` 0.30), `protocol/spec/09-supply.md`, `11-launch.md`, `12-annex.md`, `tools/protocol.py`; `formal/UnbLaunch.lean` §12, `launch_defs.json`, `README.md` and the `arxiv/anc/` copy; calc `supply.fdry_share` and `supply.builders_share`; `papers/abstract.md`, `economy.md`, `whitepaper.md`; `README.md`; `arxiv/main.tex` and `SUBMISSION.md`; the X article draft; §65 corrected in place; rebuilt PDFs. Dated mentions of the old token in earlier sections of this log are history (its volume as a market reference, the C4 removal) and are not edited.

## 67. Contradiction sweep; holding UNB to stake matters (owner, 2026-10-29; reverses the "holding earns nothing" framing, no rule or number changes)

Owner, 29 Oct 2026: "review staging of unbrowse papers and remove any old contradictions". The same day the owner reversed the public framing that holding UNB earns nothing: holding UNB to stake (the bond) is important, and UNB can appreciate as usage grows.

### 67.1 Adopted

1. **No more "holding earns nothing".** Papers, abstract, README, the arXiv source, the X draft and the brand guide no longer say that holding UNB earns or pays nothing, that UNB "is not a yield", or that "pay never depends on stake". Holding UNB is how a wallet takes part: it is the bond.
2. **UNB's value is explained through its mechanism.** Supply is fixed at genesis and only falls; 5% of every fee and bounty payout buys UNB and burns it; each listing wallet's bond target grows with the share of clean fees it earns (§57); bounties turn buyers' dollars into builders' UNB. So UNB can appreciate as paid use grows, and it can fall. No guaranteed return, no price target, no price floor, no price support.
3. **Writing rule.** `README.md` and `papers/README.md` now read: "Explain UNB's value through its mechanism (stake, burn, fixed supply, use); no guaranteed returns or price targets." (was "No return, yield or price promises about UNB").
4. **Unchanged.** Nothing is paid to holders for holding: no fee claim, no emissions, no dividend. R10.6 (stake never decides pay or pick) stays in the constitution, and the theorems `Unb.payout_ignores_stake`, `Unb.capacity_ignores_stake` and `Unb.pick_ignores_stake` keep their names; only the prose around them changed.
5. **Caveat kept in the papers.** The bond target grows with a wallet's *share* of clean fees and reads no price (§57, `UnbShare.target_scale_free`). Total UNB locked follows the number of earning wallets and the bond price more than call volume (economy Appendix C, modelled: ten times the calls locked about the same UNB). Copy says "a wallet's bond grows with the fees it earns", never "bonds grow with total volume".
6. **Counsel.** The 26 Oct legal research leaned partly on "holding alone earns nothing". The legal opinion of R11.8(c) now also covers the public description of UNB's value (R11.9).

### 67.2 Contradictions removed

| Class | Where | Old | Now |
|---|---|---|---|
| Holding earns nothing | economy brief, §14, §15, §16; whitepaper brief, §7; abstract; README; arXiv §7; X draft; brand guide (md, html) | "Holding UNB earns nothing", "not a yield", "pay never depends on stake", "where paying holders would be a yield" | Mechanism wording (67.1 item 2) |
| Writing rule | `README.md`, `papers/README.md`, X draft header, brand guide "Never say" | No return, yield or price promises | 67.1 item 3 |
| Settlement currency | brand guide (md, html, fee-split diagram) | "settled in UNB; the node converts" | Paid in dollars (USDC) (§41) |
| Fee split | brand guide and `assets/diagram-fee-split.svg` | 60/30/5/5, holders 10% on a failed line | 55/30/5/5/5 (§47.2); a failed line under the refund right pays nobody |
| Bond | brand guide | per-entry pledges ($1 listing, $0.10 holding) | one bond per wallet in UNB (§33, §57) |
| Founder majority | spec R11.9, arXiv §9 Trust, `formal/README.md` | "a founder majority distributed for work" | Unbrowse's 40% and the builders allocation (§65, §66) |
| Public sale | spec R11.9 | legal opinion covers "the public sale" | the pool seed (no sale in the §65/§66 allocation) |
| Up-front bounty deposit | X draft | "each submission carries a 10% deposit" | nothing up front; 10% taken from the next reward (§63) |
| Founder holds the set-aside UNB | X draft (three places) | founder holds and hands over the earmark | the builders allocation, which nobody owns, released by judged bounties (§65) |
| Serving share status | X draft | serving share burned "(proposed)" | `fees.server` is constant (§51) |
| Allocation history | `arxiv/SUBMISSION.md` | "the 51/20/29 allocation with the 41% earmark" as current | marked superseded by §65, §66 |
| Theorem counts | README (335), economy App. E (335), whitepaper App. D (335, UnbLaunch 190), selection (309), `formal/README.md` (328, 335) | stale counts | 340 (81 + 19 + 19 + 195 + 26) |
| Page counts | README | abstract "2 pages", whitepaper "13 pages" | from the rebuilt PDFs |
| Spec status line | `protocol/spec/00-intro.md` | built from §57–§63 | §57–§67 |

### 67.3 Superseded framings in this log

The "holding UNB pays nothing" clause in the §33/§34 banners, C11 and §27.5, and the later lines that repeat it (§34 item 6, §41, §55, §57, §58 and others) are history. They are not edited; this section supersedes their public framing. The mechanism they describe (no passive stake-to-earn, no payout to holders) is unchanged.

### 67.4 Why the token must exist

`papers/economy.md` §16 and the abstract's "Why a token" now carry the argument: like Bitcoin's coin, UNB pays builders before revenue exists; dollars can't pay before revenue, leave builders owning part of the map, back a bond no issuer can freeze, or stop a fork taking the bonds and the market; the burn ties use to supply, as Ethereum's base-fee burn does.

### 67.5 Propagation

`papers/abstract.md`, `economy.md`, `whitepaper.md`, `selection.md`, `README.md`; `README.md`; `protocol/spec/00-intro.md`, `11-launch.md`; `arxiv/main.tex`, `SUBMISSION.md`; `notes/x-article-2026-10-27.md`; `formal/README.md`; `brand/brand-guide.md`, `brand-guide.html`, `assets/diagram-fee-split.svg`; rebuilt papers and spec. `protocol/params.toml` is unchanged: no number moved. `arxiv/main.pdf` is not rebuilt (no TeX on the build machine).

## 68. The Argus allocation: rewards 10%, treasury 15%, team 8%, no airdrop (owner, 2026-10-29; replaces the §65 and §66 allocation numbers)

Owner, 29 Oct 2026, agreeing the token's launch terms with the launch partner Andrew Seb (Argus). Source: Andrew's final message, 29 Oct 2026 21:01 SGT, confirmed by the owner. On the airdrop, owner 20:54: "ok then no airdrop". Restated by the owner 21:28 SGT: Unbrowse's wallets take 33% (10 minting and rewards, 5 + 10 treasury, 8 team), the team buys up to 7% across themselves, and the remaining 60% is fair launched and bought by the market. The owner answered the tax, pool and reserve questions at 21:33 SGT (items 1, 5 and 6).

### 68.1 The gap

§65 and §66 gave Unbrowse 40% (10% at TGE, 30% vesting from a 12-month cliff), a 20% rewards reserve, a 30% builders allocation and 10% for liquidity and the market maker. The launch partner's terms are smaller insider lines, short locks and a large public pool.

### 68.2 Adopted

| Line | Share | Terms | Status |
|---|---|---|---|
| Minting and rewards | 10% | locked in the utility contract; pays indexer sponsorships (delegated staking), later the bounties Unbrowse runs | launch |
| Treasury, tranche 1 | 5% | locked 3 months, then unlocked | launch |
| Treasury, tranche 2 | 10% | locked 6 months, then unlocked | launch |
| Team (investors inside) | 8% | locked 3 months, then unlocked | launch |
| Airdrop | 0% | none | launch |
| Public launch pool / open market | 67% | the rest; launched on Argus, run by the launchpad | proposed |

1. **Minting and rewards, 10%.** One line, locked in the utility contract. It stays at 10% (owner, 21:33). It pays indexer sponsorships in delegated staking (UNB lent as bonds to indexers, R9.24) and, later, the bounties Unbrowse runs itself. It replaces both the 20% rewards reserve and the 30% builders allocation, and it also pays indexer seeding (the builders allocation's job: releases against judged bounties, then matches). The spec keeps the word "reserve" for this line. The indexer-seeding part stays held apart inside it under the old builders rules (R9.5 to R9.9: only to indexers, never to the pool), so `UnbLaunch.builders_only_to_indexers` and `builders_never_to_pool` still hold for that part. How the 10% divides between indexer seeding and the other reserve uses is OPEN.
2. **Treasury, 15%, in two tranches:** 5% locked 3 months, 10% locked 6 months. A lock is a cliff: nothing moves before the month, all of it may after.
3. **Team, 8%, locked 3 months.** Nothing unlocks at TGE. Investors, if any, sit inside the team line.
4. **No airdrop.** A discretionary airdrop was rejected: without a standard rule, people would say the team airdropped to itself. This keeps C4 (§33) and §66: nothing goes to the old token's holders either.
5. **The other 67% is the public launch pool / open market, proposed.** It is launched on Argus and run by the launchpad (owner, 21:33). Unbrowse adds its own liquidity pool later; when, and how large, is OPEN. The LP lock is the launchpad's term and is not yet written down (OPEN).
6. **Trade tax, 4%, proposed.** A new parameter (`pool.trade_tax`). It goes to Unbrowse, to fund the company (owner, 21:33; `pool.trade_tax_to`). That is the company's share of UNB volume of D-fee3 (Annex C.3). Whether it is the existing 4% pool fee (R9.28, §33) under another name or a charge on top of it is OPEN.
7. **The team's launch buy is disclosed.** The team intends to buy up to 7% of supply on the open market at launch. It is not an allocation. Those buys are team-held and made from disclosed wallets; the papers say so in the allocation and risk sections and never count them as outside demand. R11.6 already requires any purchase of UNB by Unbrowse to be disclosed. The §20.3 guardrail stands as restated: no buying coordinated with others and no volume generation; the team's own buy, capped at 7% and from disclosed wallets, is the one insider purchase and is disclosed as one. The team's bought UNB is insider UNB for every insider bound (calc Q11 counts it).
8. **Unbrowse's own UNB** is the team and treasury lines: 23% of supply, all locked at TGE, 13% unlocked from month 3, 23% from month 6. With the launch buy, insiders may hold up to 30% from launch day, of which up to 7% is liquid.
9. **Retired:** `allocation.unbrowse`, `unbrowse_tge`, `unbrowse_vested`, `builders`, `liquidity`, `tge_liquid_max`; `vesting.cliff` and `vesting.linear` (replaced by `vesting.lock_short` 3 and `lock_long` 6); rule R9.12a; the Lean `adoptedVest` and `unbrowse_schedule_values`. Calc `supply.unbrowse_tge_share` and `builders_share` are removed; `supply.team_launch_buy_share` (7%) is added. The market maker's separate inventory line is gone; whether a market maker is engaged, and from which line, is OPEN.

### 68.3 Numbers derived from the old reserve

These were set when the reserve was 20% (200M UNB). They shrink with the reserve (owner, 21:33), but no new figure was given, so each keeps its old value, marked `open`, until the owner sets it. No new figure is computed here (owner, 29 Oct 2026: token numbers change only on the owner's written word).

| Parameter | Old value (kept) | Derivation when set |
|---|---|---|
| `bounty.phase1_daily` | 137,000 UNB a day | 137,000 × 365 = 50.0M a year, 25% of the 200M reserve |
| `onboarding.lifetime_cap` | 20M UNB | 10% of the 200M reserve |
| `partner.loan_cap` | 30% of the reserve | 60M of the 200M reserve |

At the old rates the 10% line runs short. Phase-1 rewards at the cap spend 50.0M in 12 months. Each reserve reward also released one builders UNB (`allocation.builders_release`, 1), and the launch simulation modelled about 49M of releases by month 12 and 58M by month 48 (S55), and the reserve about 31% spent (62M) by month 48 (§49.1 item 6). The modelled draw, about 120M by month 48, is above 100M. Reported, not resolved: either the caps change, or the line runs out earlier than the simulation assumed. Not re-simulated.

### 68.4 Decided and open (the owner decides)

Decided by the owner, 29 Oct 2026 21:33 SGT: the 4% trade tax goes to Unbrowse, to fund the company; the public launch pool is launched on Argus and run by the launchpad; the rewards line stays at 10% and pays indexer sponsorships in delegated staking, later Unbrowse's own bounties.

Still open:

- Whether the trade tax is the pool fee (R9.28) or on top of it. *Settled by §97 (5 Nov 2026): it is the pool fee.*
- When Unbrowse adds its own liquidity pool, and how large (`pool.own_lp`); the launchpad's LP lock (`pool.seed_lock`).
- The new values of the reserve-derived caps (68.3): they shrink with the reserve, but no new figure is set. How the 10% divides between sponsorships, indexer seeding and bounties.
- Whether a market maker is engaged, and from which line.

### 68.5 Unlocked supply by month (UNB, millions; scheduled lines exact)

| Holder | TGE | 2 | 3 | 6 | 48 |
|---|---|---|---|---|---|
| Team | 0 | 0 | 80 | 80 | 80 |
| Treasury, tranche 1 | 0 | 0 | 50 | 50 | 50 |
| Treasury, tranche 2 | 0 | 0 | 0 | 100 | 100 |
| **Unbrowse, scheduled** | **0** | **0** | **130** | **230** | **230** |
| Team launch buy (bought, not allocated) | up to 70 | up to 70 | up to 70 | up to 70 | up to 70 |
| Public launch pool | 670 | 670 | 670 | 670 | 670 |
| Minting and rewards, paid only as earned | 0 | – | – | – | at most 100 |

### 68.6 Proved

`formal/UnbLaunch.lean` §12: a lock of `L` months is a `Vest` with TGE part 0, cliff `L − 1` and duration 1; such a line releases nothing up to month `L − 1` under any sequence of operations (`locked_releases_nothing`, via `lock_sched_zero`). `team_release_bounds`, `treasury1_release_bounds` and `treasury2_release_bounds`: each releases nothing before its lock ends and never more than its 8%, 5% or 10%. `argus_schedule_values` and `insiders_unlocked_values`: 0, 0, 130M, 130M, 230M, 230M at months 0, 2, 3, 5, 6 and 48. `allocation_sums`: 1000 + 500 + 1000 + 800 + 6700 = 10000 basis points, and the genesis amounts at S = 10⁹ add up to S. Monte Carlo L10 rewritten for the team and treasury schedules (0 violations).

### 68.7 Propagation

`protocol/params.toml` ([allocation], [vesting], [pool], derived caps marked open), `protocol/spec/01-accounts.md`, `09-supply.md`, `10-constitution.md`, `11-launch.md`, `12-annex.md`; `tools/protocol.py` sums; `formal/UnbLaunch.lean` §12, `UnbMonteCarlo.lean` L10, `launch_defs.json`, `formal/README.md` and the `arxiv/anc/` copy; calc `supply.*` and `treasury.*`; `papers/abstract.md`, `economy.md`, `whitepaper.md`; `README.md`; `arxiv/main.tex` and `SUBMISSION.md`; the X article draft; rebuilt PDFs. §65 and §66 are history and are not edited beyond a pointer.

### 68.8 Rule for token numbers

Owner, 29 Oct 2026 21:31 SGT: token numbers change only on the owner's written word. Simulations and checks report a problem; they never change an allocation, lock, tax, fee split, price, cap or emission rate. Recorded in `AGENTS.md`.

## 69. Drift sweep against unbrowse-core, and the 30 October product decisions (2026-10-31; proposed, nothing adopted)

> Settled by §70 (owner, 31 Oct 2026): every question in 69.2 now has an answer.

Owner, 31 Oct 2026: "check for any contradicting docs or drifting docs and tell me whats drifting and whats mismatched from the unbrowse-core repo ... ping stif when done ... prio latest decisions". Compared against unbrowse-core `main` at `cb03925a` (30 Oct 2026, 17:10 UTC) and the owner's messages of 30 Oct 2026 in the unbrowse-core sessions. Nothing here changes `protocol/` or the papers; the decisions in 69.2 are steefpls's and the owner's (core under `AGENTS.md`).

### 69.1 What the owner said on 30 October (in the unbrowse-core sessions)

1. "route fee is dynamically priced in USDC but BONDING is UNB" (06:48 UTC). Matches §41, §57 and R0.6; no change. The node now moves its fee once an epoch between the owner's floor and ceiling (core `store.rs` `Pricing`), within R3.30.
2. "remove this need for approval it should just spend autonomously whatever usdc ... with the user being able to set the max theyre willing to spend on fetch" (04:58 UTC). Built as `max_fetch_usdc`, default 0.05 USDC: an entry priced above it is passed over (R3.3).
3. "sharing a route should be automatic with permissions to opt out" (08:54 UTC). Built as `share_routes`, default `used`: a route is listed once it has worked on 3 days or 5 times, at most 5 listings a day (20 in `all`), with a global switch, excluded sites and a per-route toggle.
4. Onboarding through a Privy sign-up and a sponsor (08:54 to 12:28 UTC): "we can airdrop them the minimum amount if they sign up an account via privy", then "a more seamless way to register them via our server side ... without giving the usdc". Built as a sponsor that pays the gas of a new node's own Unbrowse writes (0.25 USDC a sign-up, via EIP-7702 `UnbrowseAccount`) and grants a 0.5 USDC fee credit in Settlement that only route fees can spend. The owner also asked "can we allow registration into agent identity in UNB so that they can have a single currency airdropped" (09:18 UTC); not built.
5. "okay lets use this as the UNB token ... and go to mainnet" (14:36 UTC). The token is on Arc mainnet: 18 decimals, a fixed supply of 1,000,000,000, no minter. Its address stays out of every repo (owner, 15:02 UTC). The mainnet network file is on a local core branch; nothing is deployed.
6. For the landing site: "dont mention trade tax, launch partner dont mention for now" (09:27 UTC).

### 69.2 Where code or the 30 October decisions contradict the adopted spec (decision needed)

| # | Adopted spec | Code or 30 Oct decision | Question |
|---|---|---|---|
| D1 | R11.1, R11.3, R11.8: closed testnet pilot, then the token; no mainnet token until the four gates hold | UNB exists on Arc mainnet; core targets mainnet next (69.1 item 5) | Do the pilot gates still come first? Is this token R9.1's genesis, and who holds its supply now, before the §68 lines are distributed? |
| D2 | `supply.decimals` OPEN (§64.2) | 18, and core refuses any other | Set `supply.decimals` = 18? |
| D3 | R9.17 to R9.23: onboarding paid from the reserve under UNB budgets; 3 sponsored writes; trial credit 0.10 USDC (5 times with proof of personhood) behind a 5 USDC deposit; R3.35 a credit-paid line pays nobody | Unbrowse's sponsor pays 0.25 USDC of gas for every node write and a 0.5 USDC credit, no deposit; credit-paid lines split 55/30/5/5/5 like any fee (core `docs/MONEY.md` lists the steering risk) | Which rule? Is onboarding paid by the reserve (UNB, R9.14) or by the company? Should credit lines pay nobody? |
| D4 | R2.15: listing writes nothing to the chain; roots (R2.17 to R2.20) | `listEntry` is an on-chain write (108k to 183k gas); auto-sharing is rate-limited because of that gas | Keep on-chain listing for the pilot, or build roots? |
| D5 | R2.14: a contributor lists; nothing says by default | Nodes list by default (69.1 item 3) | Adopt default-on sharing with opt-outs as a rule of what a contributor's node does? |
| D6 | R4.22, R4.24: a payer without the refund right pays every line it fetched, passed or failed | The node writes failed lines at 0 and the contract refuses them, so every failure is free | Code to spec, or spec to code? |
| D7 | R4.6 (§63): the burn is buffered and swapped once an epoch, at most 0.5% of the pool's USDC | Swapped at each claim, refused above 1% price impact, sent to a dead address if the swap fails | Code to spec? |
| D8 | §68.2 item 5: the public launch pool is on the launchpad; Unbrowse's own pool later; 4% trade tax (proposed) | A mainnet deploy stands up and seeds its own pool; no trade tax; the 4% pool fee never steps to 3% | Which pool do the burn and the bond swaps use at launch (R9.27)? |
| D9 | The papers, abstract and arXiv name the launchpad (Argus) and the 4% trade tax | Landing: mention neither for now (69.1 item 6); the X draft now follows that | Do the public papers drop the launch partner and the tax for now too? |
| D10 | §52.1: the network runs no infrastructure | Unbrowse runs the sponsor relay and the Privy `/link` page, and release nodes send usage telemetry by default | Record these as Unbrowse services beside the network (the GitBook now does), or move them? |

### 69.3 Code behind the spec (no decision needed; tracked for unbrowse-core)

Not built or partly built: the refund right and `payOnFetch` (R4.20 to R4.30); ranking by pass rate, default and challenger, unverified tags and exploration (R3.x, §61); host binding beyond the same-site check on session-carrying steps (R2.x, §62); the robots opt-out (R4.32: `robots::allowed` is never called and treats `*` as a fallback); capacity (R6.x), fraud forfeit, moved identities (R6.21); DNSSEC escrow (the admin binds domains); site policy, skill and execute lines; the reserve, partner bonds and bounties; recall by embeddings and rank fusion (BM25 only).

Shape differences: `Voucher` and `Line` lack `lines`, `passedLines`, `kind`, `domainHash`, `unanswered` and `credit` (R3.14); the server share is split over a `holders[]` array, not one server; epochs are counted by timestamp, not blocks (R1.28); a lookup returns up to 32 providers, against `serving.max_providers` 20, and a single-identity answer is used.

Core's own docs that are stale against core or the spec: `LeanSettlement.sol:23-24` and `MIGRATION.md:13-14` ("earns nothing", "holders that served", against §51 and §67); `unbrowse-settlement/README.md:581` (relayed writes "paid in UNB", against R1.7); `docs/ARCHITECTURE.md:79` (pays holders) and `:262` ("ranking by meaning" for BM25); `docs/NETWORK.md:275-279` (`holdRoute` as the serving role, against §51); `docs/SHARING.md:10` (cites R7.1 to R7.20); the legacy `Settlement.sol` (60/30/10 in UNB, a council) is still built and tested.

### 69.4 Drift fixed in this pass (no rule or number changed)

GitBook `docs/`: allocation carried to §68 and the bond to §57/§60; failed uses described by R4.22/R4.24; latency stated as measured (950 ms vs 3,404 ms, under 100 ms when well cached); the settlement page brought to the shipped USDC contract with its gaps listed; node settings brought to core; discovery by site key; re-runs and canaries labelled design; the sponsor and telemetry described; "registry" retired from titles. `protocol/spec`: R1.8, R9.8 ("utility contract"), R11.8(c), R11.9 wording. `formal/README.md` and `UnbLaunch.lean` comments: the 346 count, pre-§51 theorems marked history, L1 and L9 against §68. `protocol/params.toml` calc notes marked historical, and the trade tax linked to calc's 3% company fee as a known difference. `AGENTS.md` heading. Papers, brand guide, arXiv and the X draft: see the PR.

### 69.5 Propagation

None until 69.2 is decided. Each answer that changes a rule goes to `protocol/`, the papers and the GitBook in the same PR.

## 70. The token is live; failed calls are free; routes are shared by default; onboarding that can't be farmed (owner, 2026-10-31; settles §69.2)

Owner, 31 Oct 2026, answering §69.2: "figure out what makes sense UNB is on ARC mainnet already but we dont need to share it with people in the repo for now - its alredy on the pool - dont mention argus. say core infrastructure - D7 whatevers more efficient - failed call free. routes are shared by default. list entry does it have to be? i thought we dhting on peer to peer - D3 - whatever is less exploitable".

### 70.1 Adopted

1. **The token is live (D1, D2).** UNB's genesis has happened on Arc mainnet: 1,000,000,000 UNB, 18 decimals, no minter. It trades in its public UNB–USDC pool. The repo does not give its address for now. The launch order becomes: the token (done); the closed pilot of the protocol, with named operators and unannounced; opening the network to everyone; the handover. The four gates of R11.8 now gate opening the network, not the token. The token launched before two of them (the audit and the legal opinion), which is disclosed as a risk; both stay gates before the network opens. The pilot may run on mainnet, with Settlement holding only the named operators' and their agents' funds.
2. **Failed calls are free (D6).** A failed line pays nobody and costs its payer nothing, as long as the payer's failed lines over the window stay within `ρ·max(n, N)`: `ρ` = 25%, `N` = 20, `n` its paid lines over 30 epochs. A failed line beyond that pays as a passed line until the payer's rate is back under. No record is needed: a fresh identity fails for free at most 5 times before it has 20 lines, and nobody gets more than a quarter of their fetches free. This replaces the earned refund right (§38, A23), its site and age thresholds, and the burned serving share on a failed line (§51.1 item 2). Servers' false-fail gate (R4.27) stays: a server MAY decline a payer whose estimated false-fail rate is above `τ`.
3. **Routes are shared by default (D5).** A node lists a route it learned once the route has proved itself, unless its owner opted out: on 3 different days or 5 passed runs (`used`, the default), or after its first passed run (`all`, opt-in). The owner opts out for every route, for a site or for one route. Turning sharing off delists nothing; delisting is its own command. The node says so once on first run. Nothing of the owner's session goes with a listing (R2.10).
4. **Listing stays peer to peer (D4).** It doesn't have to be on chain, and the spec never put it there: a listing is a signed record spread over the hash table (R2.14, R2.15). The chain sees only Merkle roots, where one write covers any number of listings and the reserve posts one every hour so a contributor need not pay gas (R2.17 to R2.20), and, at a listing's first claim, the listing with its proof. unbrowse-core's on-chain `listEntry` is a stand-in to be replaced. Once it is, sharing costs no gas and the daily listing limits are only pacing.
5. **The burn is batched (D7).** R4.6 stands: the burn share waits in a buffer and is swapped once an epoch. That is cheaper (one swap a day instead of one per claim, so less gas and less price impact per swap), and a swap that can't run waits instead of sending USDC to a dead address. unbrowse-core follows.
6. **Onboarding that can't be farmed (D3).** Of the two designs, the less exploitable one is adopted:
   - **One sign-up per person.** A new owner signs up once. The sponsor allows one sign-up per sign-in account, per node address and per owner wallet, ever, and at most 3 a day from one network address.
   - **Gas for its own writes.** The sponsor pays the gas of the node's own Unbrowse writes (its identity, listings, fee, roots, claims, vested withdrawals), up to 0.25 USDC a sign-up for the node's life. It never relays a write that moves money in or out.
   - **A fee credit that pays nobody.** 0.50 USDC of credit in Settlement, spendable only on route fees and never withdrawn. A credit-paid line pays nobody (R3.35), so steering credit to one's own listings earns nothing. In today's core code it pays the full split, so each fake sign-up can turn up to 0.30 USDC of credit into earnings; that is the exploit this closes.
   - **Where spent credit goes.** A credit-paid line's USDC goes back to the platform, never to whoever granted it (owner's "whatever is less exploitable", 31 Oct 2026). Returning it to the granter would let any wallet grant itself credit and fetch for free without end; sent to the platform, the sponsor's money comes back to Unbrowse and a self-granter only hands its USDC over.
   - **A daily cap.** At most 100 USDC a day in credit and gas together.
   - **Paid by Unbrowse in USDC, not by the reserve.** The one-per-person check runs off chain at sign-up, which a reserve contract can't do. The reserve no longer pays onboarding, so onboarding leaves the §68.3 shortfall.
   - **Retired:** the reserve's onboarding budgets (`onboarding.daily`, `writes_daily`, `credits_daily`, `lifetime_cap`, `daily_alternative`), the 3 sponsored writes, the 0.10 USDC credit, credit times 5 with proof of personhood, and the 5 USDC eligibility deposit.
7. **The pool (D8).** The protocol pool of R9.27 is UNB's existing public pool. Settlement names it with `setPool`. A mainnet deploy names that pool and seeds none of its own. Unbrowse's own liquidity later stays OPEN, and so does the trade tax's relation to the pool fee (§68.4).
8. **No launch partner named (D9).** The papers, GitBook, spec rules, README, arXiv and the X draft name no launch partner. The Lean section and theorem that carried its name are renamed (`launch_schedule_values`). This log's earlier sections are history and are not edited.
9. **Core infrastructure (D10).** The network runs no infrastructure on the call path: calls, route bodies, listings and payments go node to node and to the chain. Unbrowse runs **core infrastructure** beside it: the sponsor and its sign-up page, usage telemetry (on by default in a release, off with one command), and the release channel. None of it can move a balance or change a route.

### 70.2 Parameters

Set: `supply.decimals` 18. New: `onboarding.gas_per_signup` 0.25 USDC, `onboarding.credit_per_signup` 0.50 USDC, `onboarding.daily_cap` 100 USDC, `onboarding.signups_per_address` 3 (unbrowse-core's shipped values, status `proposed`); `sharing.days` 3, `sharing.runs` 5, `sharing.list_per_day` 5, `sharing.list_per_day_all` 20 (client defaults). Retired: `refund.min_sites`, `refund.min_epochs`, and the onboarding keys of 70.1 item 6. `refund.min_lines` is now the floor `N` of the free-failure cap.

### 70.3 Proved

`formal/UnbLaunch.lean` §13: `free_failure_costs_nothing`, `over_cap_failure_pays_in_full`, `free_failures_bounded` (avoided value at most `ρ·max(n, N)` lines at full price), `fresh_payer_free_failures` (5 free, never a 6th, at 25% and 20), and `passed_lines_keep_free`. 351 theorems in all. The refund-right theorems of `UnbEconomy.lean` §10 and the burned-serving-share theorem `UnbLaunch.failed_line_pays_nobody` model the replaced rules and stay as history.

### 70.4 Open (owner)

- How UNB's genesis supply is held today against §68's lines (the reserve in the utility contract, the treasury and team locks), and which wallets hold them. Disclosure before the network opens (R11.6).
- The trade tax's relation to the pool fee; Unbrowse's own liquidity; the reserve-derived caps (§68.3, §68.4).
- The pilot's length, and whether it runs on testnet first.
- **Who may name the pool: settled.** unbrowse-core PR #94 (30 Oct 2026) made Settlement's pool immutable, named at deployment, and removed the admin, so R1.10 and R9.27 hold as written.
- **unbrowse-core's `papers/` copies** (`papers/protocol.md`, `economy.md` and the rest) predate §70; they are re-copied from this repo once this lands.

### 70.5 Propagation

`protocol/params.toml`; `protocol/spec/00-intro.md`, `01-accounts.md`, `02-routes.md`, `03-calling.md`, `04-fees.md`, `09-supply.md`, `10-constitution.md`, `11-launch.md`, `12-annex.md`; `formal/UnbLaunch.lean` §13, `formal/README.md`; `papers/abstract.md`, `whitepaper.md`, `economy.md`, `selection.md`; `docs/`; `README.md`; `arxiv/main.tex`, `SUBMISSION.md`, `anc/`; the X draft; calc notes; rebuilt papers and spec. unbrowse-core changes to follow: credit lines pay nobody, failed lines counted against the cap, batched burn, listings as signed records with roots, the mainnet deploy naming the existing pool.

## 71. Stake earns a share of each route's fees, on chain (owner, 2026-10-31; adopted; reverses §57 and rewrites R5.21, R10.6 and R10.16)

Owner, 31 Oct 2026, on R6.22: "it should be share proportion based no ? we compete based on number routes and how much we're bonding", then "yes win share - we were gonna do proportion of unb supply in bonded routes so that theres a free market that competes to stake". The owner asked for the design that best "incentivises competition and the flywheel to increase price of UNB and coverage", then for it to hold peer to peer: "need to think when and how to keep things on smart contract level when it makes sense to". On the on-chain fee pool: "okay lets do that - stake = bond right?" Adopted: "okay lets do this - write the docs and update unbrowse-core too".

This reverses §57, adopted on 28 Oct 2026, where stake buys nothing. It rewrites rules the constitution makes permanent (R5.21, R10.6, R10.16). It does so before any network deployment: the pilot hasn't opened, and no deployment has been made under those rules.

### 71.1 Proposed

Calls stay with the client and money moves in the contract (AGENTS.md, "Design for peers that don't all update").

1. **Picks are unchanged.** Clients pick by results (R5.17, §61), which is in each payer's own interest. No client rule reads stake, so a peer on any version picks as before. *(client)*
2. **Stake is the bond, assigned to routes.** A wallet still has one bond (R6.1). It assigns parts of it to routes it has entries on, with `stakeOn(route, amount)`; Settlement keeps `stake[route][wallet]` and `totalStake[route]`. Unassigned bond earns nothing. A fraud proof forfeits the whole bond on every route (R6.16). The join bond (R6.4) is the least a wallet holds, and it fills from claims as in R6.8. *(contract)*
3. **The pool.** For each claimed passed line, Settlement pays `f` = 70% of the contributor share to the serving entry's wallet, as today, and adds the other 30% to the route's pool (`route_pool.entry_share`, proposed). If no qualified stake is on the route, the serving entry gets it all. *(contract)*
4. **Paid by stake, in O(1).** The pool is shared in proportion to qualified stake through one running sum per route: `acc[route] += 0.3·c / totalStake[route]` at each claim. A staker's earnings are `stake × (acc − credited)`, the standard staking-rewards accumulator: one extra storage write per claim and no loops. Earnings are claims: they vest over `claims.vest` and are forfeited with the bond. *(contract)*
5. **The gate.** A wallet's stake on a route counts only while it has an entry on that route with at least `route_pool.gate` = 20 passed lines claimed (proposed). Stake added to a route counts from the next epoch close, so nobody can stake just before a large claim batch and leave after it. This is a gate the contract can check from claimed lines. It can't check a pass-rate gate, because failed lines within the free-failure cap pay nobody and never reach the chain (R4.20). *(contract)*
6. **A free market.** A wallet MAY move or add stake at any time, and unbonding takes `claims.unbond`. The R6.22 target and its withholding retire.

**As rules** (written to `protocol/` on adoption):
- R5.21 is reworded: no pick reads stake, and stake assigned to a route earns only from its pool.
- R10.6 and R10.16 are rewritten: stake earns a share of the pooled part of a route's fees, and decides nothing else.
- R6.9 and R6.22 retire, and new R6 rules state items 2 to 6. R6.12's capacity is OPEN.
- `bond.share_multiple` retires; `route_pool.entry_share` (0.70) and `route_pool.gate` (20) are new.
- Settlement is redeployed.

### 71.2 Evidence

`sim/stake-share-2026-10-28/run_coverage.py`, `tables-coverage.md` and `tables-coverage-200k.md` (6 seeds, assumed inputs).
- **Setup:** 1,000 potential routes, and an uncovered route's calls go to the browser.
- **Building:** builders build when 180 days of a route's fees, after what copies would take, beat 2 USDC.
- **Copying:** capital-rich wallets copy when a copy pays more than 0.2 USDC.
- **Stake:** each wallet stakes per route as a best response to the others, against a 10% yearly holding cost.
- **Prices:** UNB at $0.001.

The §57 tables and every earlier coverage column reproduce unchanged.

| | R6.22 (adopted) | stake splits calls | gated client split, 70% | **fee pool, 70%** | fee pool, 90% |
|---|---|---|---|---|---|
| Routes covered (of 1,000), 20k calls/day | 895 | 316 | 654 | **895** | 895 |
| Failed calls, 20k | 9.6% | 10.9% | 9.4% | **9.8%** | 9.5% |
| Builders' fees on copied routes, 20k | none copied | 0% | 66% | **60%** | 75% |
| UNB locked, 20k calls/day | 10.0M | 270.9M | 39.7M | **82.1M** | 29.4M |
| UNB locked, 200k calls/day | 9.7M | 377.3M | 327.6M | **331.0M** | 274.0M |
| Routes covered, 200k | 1,000 | 338 | 1,000 | **1,000** | 1,000 |

1. **The pool keeps R6.22's coverage and route quality.** Calls never follow stake, so failed calls are R6.22's (the gaps are seed noise), and builders build the same routes.
2. **Locked UNB grows with usage:** 82M at 20,000 calls a day and 331M at 200,000, 8× and 34× R6.22. Stake is a dollar demand set by each route's pool.
3. **It beats the gated client split** on coverage at low volume (895 against 654 routes), locks twice as much at 20,000 calls a day, and holds whatever client a peer runs.
4. **The floor sets what copies take.** At 70%, builders keep 60% of copied routes' fees; at 90%, 75%, with less UNB locked.

### 71.3 Costs and open items

1. **It's a yield on stake.** A pro-rata share of fees to stakers is the most yield-like rule the protocol would have. It contradicts "stake earns nothing" (`Unb.payout_ignores_stake`) and is the strongest investment-contract signal so far. The legal-opinion gate (R11.8) has to clear it before the network opens.
2. **The gate is cheap to fake.** 20 self-paid lines cost about $0.20, and the payer-link audit (R6.13) is OPEN. In the model, copies qualify through exploration, and capital-rich wallets take 35–38% of fees through the pool. The floor caps it.
3. **A new Settlement deployment.** Settlement is immutable, so this ships before the pilot opens or peers move to the new deployment.
4. **Audit surface:** per-route stake, the accumulator, the gate.
5. **Nothing is at stake behind a poor route.** It needs none: stake moves no calls.
6. **The model's limits.** Demand doesn't grow with coverage, the build and copy costs are assumed, only capital-rich wallets copy, stake per route is a myopic best response, and self-paid qualification isn't modelled.

### 71.4 Adopted (owner, 31 October 2026)

- The entry share is 70% and the gate is 20 passed lines, both `proposed`, so the pilot may tune them (R10.12).
- Stake added to a route counts from the next epoch close (R6.27).
- Pool earnings are not detail fees: they count neither toward capacity nor in a payer's record (R6.26).
- The legal opinion should cover the pool (R11.9). Capacity's future (R6.13) and whether linked payers' lines count toward the gate stay OPEN.
- Fraud is unchanged (R6.15): two conflicting statements signed by one key, or a published body that contains a credential. The pool adds no new kind:
  - paying one's own route still loses money (`UnbPool.wash_pool_never_free`);
  - meeting the gate with self-paid lines isn't provable on chain, and waits on the payer audit.

### 71.5 Propagation

Adopted. Written to:
- this log;
- `protocol/params.toml` (`route_pool.*`; `bond.share_multiple` removed);
- `protocol/spec/04-fees.md` (R4.5), `05-reports.md` (R5.21), `06-bond.md` (R6.3, R6.8 to R6.10, R6.13, R6.22 retired, R6.23, new §6.8 with R6.24 to R6.28), `10-constitution.md` (R10.6, R10.11, R10.16) and `11-launch.md` (R11.9);
- `formal/UnbPool.lean` (18 theorems; 372 in all, with 3 added to `UnbLaunch.lean` for the false-fail gate on the free-failure cap), `formal/run_mc.sh`, `formal/README.md`;
- the papers, `docs/`, arXiv, the X draft and README;
- `sim/stake-share-2026-10-28/`.

unbrowse-core: Settlement and `Bond.sol` (per-route stake, the accumulator, the gate and warm-up; the R6.22 target removed).

## 72. Decisions from the 30 October core sessions, carried into the spec; drift sweep (owner, 2026-10-30 and 31; adopted)

A sweep of the owner's unbrowse-core sessions found three decisions made after §70 that the spec didn't record. The quotes are from those sessions.

1. **The fee credit is removed.** On 30 Oct 2026 the owner was asked to keep unbrowse-core #96's 0.50 USDC credit or drop it. On the trial credit, at 18:25 UTC: "remove it whos idea was this anyway". At 22:44 UTC: "remove entirely". The sponsor grants no credit. R3.35, R9.21 and R9.22 are removed; R9.18's cap covers gas only; `onboarding.credit_per_signup` is removed; the credit clauses of R0.6, R10.11 and R10.17 go; and the receipt line loses its `credit` field (R3.14). `Unb.credit_pays_nobody` and `Unb.credit_farming_gains_nothing` stay as history. unbrowse-core already removed the credit (#105).
2. **Network fees are paid without asking.** At 04:58 UTC the owner wrote: "no remove this need for approval it should just spend autonomously whatever usdc for the detail with the user being able to set the max theyre willing to spend on fetch on cli routed via sdk and ui". R1.31 now has the node pay route fees, skill calls and execute prices from the deposit without confirmation, each at most `agent.max_fetch` (0.05 USDC, the core default, set in the CLI, SDK or app). Confirmation stays for other payments over `agent.confirm_over`, such as a site's checkout, and for unreadable amounts, signed-in data moving to another site, and a first account, as unbrowse-core does today (OPEN for the owner to confirm).
3. **Provider records last an hour.** At 18:28 UTC the owner approved the offline-nodes plan ("yes"), which changed R7.18. A provider record is valid for 1 hour and re-announced every 20 minutes, and a node shutting down publishes a signed goodbye (`serving.provider_record`, `serving.provider_refresh`). unbrowse-core is built this way.

Also from the sweep, inside decisions already made:
- **The route pool:** a wallet that leaves stops its stake counting; a failed line beyond the free-failure cap, which pays as a passed line, is split into the pool too but never counts toward the gate; pool earnings become claims when collected and vest from then; capacity counts the contributor share of the lines a wallet's entries served (R6.12, R6.25 to R6.27).
- **Proofs:** the false-fail gate is re-proved on the free-failure cap (`UnbLaunch.fail_gate_within_cap`, `fail_backstop_whatever_estimate`, `fail_over_tau_pays`); R4.29 and R5.11 cited the refund-right gate. R6.10 cites base-price lemmas (`UnbPool.wave_never_raises_base`, `fall_lowers_fill`) instead of the retired target's. 372 theorems in all.
- **Rule fixes:** R4.3 (the serving share on a failed line beyond the cap), R4.10 (the contributor share is split under R6.25), R5.2 (exploration on every intent), R6.1 (a host needs no bond, R7.3), R9.20 (no retired "holds"; listing roots, not listings), R10.11 (capacity is a client rule; the contract's partner, bounty, escrow and builders-release constants are redeploy-only), parameter descriptions that still named the refund right or the reserve's onboarding, and cross-references (R3.13, R5.2, R9.14–R9.16).

OPEN for the owner (Annex C):
- which writes the sponsor pays (R9.20, all of a node's own writes up to 0.25 USDC, against core's first three writes including the first deposit);
- whether a mainnet pilot can meet the outside-wallet gate (R11.3 against R11.8(a));
- the refund-the-payers alternative in R6.16 against the permanent burn of R6.17 and R10.10;
- whether a lent partner bond may be staked on routes (R9.24, R10.9);
- the pool fee of R9.28 on a pool the protocol doesn't control;
- which clock (genesis or the network's opening) phase 1, the second reviewer group and the locks run on;
- whether the route pool joins R11.8(c)'s legal-opinion gate.

### 72.1 The owner's answers (31 October 2026)

Owner, 31 Oct 2026, on the open items above: "we dont need 50 ouotside wallets and stuff remove that … 6 yeah forbid … name arc no argus. list by default".
- **The outside-wallet gate is removed.** R11.8(a), 50 distinct outside wallets paying in one month of the pilot, and `launch.gate_payers` go. The network opens on three gates: the audit, the legal opinion and the pilot measures. This also settles the conflict with a mainnet pilot that holds only named operators' funds (R11.3).
- **Lent UNB can't be staked on routes** (R6.24): the reserve never matches earnings (R10.9).
- **Arc may be named** in the papers and docs; Argus, the launch partner, never is (`papers/README.md`).
- **Routes are listed by default**, including those learned from the owner's own browsing, as R2.8, R2.13 and R2.14a already say. unbrowse-core keeps them private today (`store.rs`, `yours`) and follows.
- **Not pursued:** which clock phase 1, the second reviewer group and the locks run on.
- **Still open:** the sponsor's scope (R9.20), confirmations for checkouts and the like (R1.31), the refund-the-payers alternative for forfeited USDC (R6.16), the pool fee on the outside pool (R9.28), and whether the route pool joins the legal-opinion gate.

### 72.2 Approvals, the pool fee and the legal opinion (owner, 31 October 2026)

Owner: "approvals should be handled agent side. pool fee is 4% as public pool no need legal opinion".
- **Approvals are the agent's.** The node asks its owner for no confirmation. The agent decides what to ask its user, and the node pays within the key's caps and `agent.max_fetch` (R1.31). R1.32 and `agent.confirm_over` and `agent.confirm_timeout` are removed. unbrowse-core's node-app confirmations for checkouts follow.
- **The pool fee is the public pool's 4%** (R9.28), its own term, not a protocol rule. The step to 3% at 20,000 daily agents (`pool.fee_later`, `pool.fee_later_agents`) is removed.
- **No legal opinion for the route pool.** The route pool and the pool fee leave R11.9's list, and the papers drop the legal-opinion caveat on the pool.

## 73. Verifiers earn the route pool; delegation replaces partner bonds; backing fraud costs the route's collateral (owner, 2026-10-31; adopted; amends §71, rewrites R6.16, R6.17 and R10.10, retires R9.24 to R9.26)

The owner, 31 Oct 2026, on §71's open pool and a builder head start: "it feels unnatural if you enforce 2 - there has to be a more free market way - find parallels in real world systems or nature". Then: "what if we broke down contributors to verifiers and contributors? original indexer always get their share but can also be a verifier that gets more of the share shared amongst all verifiers?", "this makes delegated staking more natural and we can remove the other implementation of it right", "people vote on routes and review by verifying", and "opportunity cost flows routes verifiers to more important routes in a free market if it's stale or worse punishment for fraud - we can punish entire wallets for those who back fraud". Adopted: "let's do it. all but whole wallet slashing - just all collateral backing the route and harm their agent identity that affects other routes".

Every money rule below is in the contract. No client rule is added: picks stay by results (R5.17) and read neither stake nor marks (R5.21), so a peer on any client version picks as before. A check is an ordinary paid fetch, which any client can make. Peers that don't run verifier software just don't verify.

### 73.1 Adopted

1. **Contributors and verifiers.** The serving entry's wallet keeps its 70% of the contributor share (R6.25, unchanged). The route's 30% pool is paid to the route's *verifiers*: wallets whose stake on the route counts because they keep checking it (item 3). A builder verifies its own route by serving it, so it earns its 70% and a part of the pool. *(contract)*
2. **Anyone may stake on any route.** A wallet with a bond MAY assign it, own and delegated, to any route, entry or not (R6.24). §71's gate of 20 passed lines (`route_pool.gate`) retires, and checks replace it. *(contract)*
3. **Stake counts while the wallet verifies.** A wallet's stake on a route counts in `Σ_r` only while, in the last `route_pool.check_every` epochs (4, proposed), either:
   - its live entry on the route served a claimed passed line; or
   - it paid for a passed detail line on the route (a *check*) that has been claimed.
   Stake added counts from the next epoch close, as in §71. Stake whose last check is older than the window *lapses*: it leaves `Σ_r` at that epoch close and earns nothing after it. The contract keeps this exact in O(1), with each wallet's stake bucketed by the epoch it lapses in and one snapshot of `acc_r` per route per epoch. Stale or broken routes lose their verifiers: a failed check within the free-failure cap never reaches the chain (R4.20), and the pool of a route nobody calls is empty. *(contract)*
4. **A payer may claim its own check.** A payee could keep a verifier out by never claiming its check lines. So the payer MAY submit its own line, with its voucher and proof (`check`), which claims it for the payees exactly as R3.22. The contract pays the line's full split (R4.1), so a check costs the checker the price and pays the route. *(contract)*
5. **Delegation.** Any address MAY delegate UNB to a bonded wallet and receive shares of that wallet's delegated stake. Undelegating waits `claims.unbond`, like leaving a bond.
   - Delegated UNB counts in the wallet's filled bond `S_a`, the join bond included. The wallet may assign it to routes.
   - The wallet publishes a commission `κ`. Delegators are paid `1 − κ` of the wallet's pool earnings, in proportion of delegated to total bond. A change of `κ` takes effect after `claims.unbond`.
   - Delegators earn nothing from the wallet's entry share. Their UNB shares the wallet's forfeits pro rata (items 6 and 7).
   - The reserve never delegates (R10.9).

   This replaces partner bonds. The market sponsors indexers, and the sponsor carries the risk. R9.24 to R9.26 and `partner.*` retire, along with the "lent UNB can't be staked" clause of R6.24 and §72.1. *(contract)*
6. **The fraudster.** A fraud proof (R6.15) forfeits the fraudster's whole bond, the UNB delegated to it included, and every claim still vesting (R6.16, unchanged). Of the fraudster's own forfeited bond, `fraud.reporter_share` (25%, proposed) is paid in UNB to the wallet that submitted the proof. The rest, and everything else forfeited, is burned. This reverses "Nobody is paid for proving fraud" (§33.2, §49.1). *(contract)*
7. **The backers.** A fraud proof about an entry on route `r` also forfeits and burns all collateral backing `r`. That is every wallet's stake on `r` at the proof, own and delegated, plus stake taken off `r` in the `claims.unbond` epochs before it. The proof's submitter keeps its own stake on `r`. A backer's bond and its stake on other routes are untouched: no wallet is slashed whole. *(contract)*
8. **The mark.** Each wallet whose stake item 7 forfeits gets a mark on its identity for `fraud.mark_epochs` (90, proposed). While marked, the wallet's pool earnings on every route, its delegators' part included, are burned when collected instead of paid. The mark and the count of marks stay public on the identity. Delegators and clients may read them, and picks don't (R5.21). *(contract)*
9. **Self-reporting never pays.** The reporter's share comes only from the fraudster's own bond, and is under all of it. So a fraudster that proves its own fraud from another wallet loses at least `1 − fraud.reporter_share` of its bond. Everything taken from backers is burned, so nobody gains from burning backers' stake. *(contract)*

**As rules:**
- R6.24 is reworded (any route; own and delegated; the partner clause goes).
- R6.27 is rewritten: checks replace the gate.
- New: R6.29 (the payer's check), R6.30 (delegation), R6.31 (backing forfeit), R6.32 (no self-report gain), R6.33 (the mark).
- Rewritten: R6.16 (the reporter's share), R6.17 and R10.10 (what is forfeited is burned, except the reporter's share of the fraudster's own bond).
- R9.24 to R9.26 retire, and R1.9, R9.14, the supply table, R10.11 and R11.3 drop partner bonds.
- Parameters: `route_pool.check_every` (4 epochs), `fraud.reporter_share` (0.25) and `fraud.mark_epochs` (90 epochs) are new, all proposed. `route_pool.gate` and `partner.*` are removed.

### 73.2 Evidence

`sim/stake-share-2026-10-28/run_verify.py` and `tables-verify.md` (6 seeds, assumed inputs as §71.2). The serving entry keeps 70%. A check is one paid fetch, and its fee to the route isn't counted, which is conservative for builders.

| At 20k calls/day | gate (§71) | open pool | 1 fetch + 180-epoch head start | **verifiers, a check every 4 days** | verifiers, 1 check/day |
|---|---|---|---|---|---|
| Routes covered (of 1,000) | 895 | 710 | 895 | **895** | 895 |
| UNB locked | 82.1M | 97.4M | 102.1M | **78.3M** | 65.1M |
| Fees to capital-rich wallets | 38.5% | 20.5% | 21.4% | **19.2%** | 16.9% |
| Builders' share of pools with outside stake | 8% | 1% | 1% | **10%** | 12% |

- **Coverage without a clock.** A quiet route's pool can't pay for checks, so outside stake stays off it and the builder keeps the whole contributor share. Verifiers go where the fees are.
- **Check costs at scale.** At 200k calls a day every design covers all 1,000 routes. A check every 4 days costs 35% of contributor fees, against 6–9% for the designs without checks, and daily checks 82%. Checks have to stay rare, which is why `check_every` is 4 epochs.
- **Not modelled:** delegation, fraud and marks. Their bounds are proved instead (`formal/UnbVerify.lean`).

### 73.3 Costs and open items

1. **The check frequency** trades coverage against cost (73.2). The pilot measures it.
2. **Griefing.** A wallet can list a route, attract backers and commit fraud on purpose, burning their stake on that route. It loses at least three quarters of its own bond (item 9). The backers lose at most their stake on that route: the backing the owner chose to put at risk.
3. **Yield.** Delegators earn from verifiers' pool earnings. §72.2 needs no legal opinion for the route pool; the papers say delegation is paid only from route fees, never from issuance.
4. **Contract surface:** lapse buckets, per-epoch accumulator snapshots, the delegation vault, backing forfeits and marks. Settlement has 555 bytes of headroom, so check recording rides the existing claim call into RouteStakes.

### 73.4 Propagation

Written to this log; `protocol/params.toml`; `protocol/spec/01-accounts.md`, `06-bond.md`, `09-supply.md`, `10-constitution.md` and `11-launch.md`; `formal/UnbVerify.lean`, `formal/run_mc.sh` and `formal/README.md`; the papers, `docs/`, arXiv, the X draft and README; `sim/stake-share-2026-10-28/`. unbrowse-core: RouteStakes and Settlement (checks, lapses, delegation, backing forfeits, the reporter's share, marks).

### 73.5 Red-team amendments (owner, 31 October 2026; adopted)

Two independent red-team passes on §73.1 found a free route-wide burn and three other high-severity attacks. The owner was asked to adopt the fixes below, a vote that can only lower a penalty, and cooling for stake taken off a route, and answered "yes". Values are proposed; the owner confirms them.

| Attack on §73.1 | Cost | Fix |
|---|---|---|
| A fresh wallet lists an entry on a busy route, equivocates and reports itself: every backer's stake on the route burns (about 10–17M UNB on the top route at 20k calls a day) and every backer is marked (R6.8, R6.11: an unpaid wallet has no bond) | gas | 1 |
| A wallet checks its own entry at USDC's smallest unit (R3.30): its stake counts for gas, and the pool reverts to the open pool (710 routes against 895) | gas | 2 |
| A bot copies a pending fraud proof and takes the reporter's share and the submitter's exemption | gas | 3 |
| A node bug, a stolen key or an old client that doesn't scan for secrets burns every backer of the routes it serves | none | 4, 6 |
| The builder's server refuses bodies to every payer staked on its route, so their checks lapse and the builder keeps the pool | a few cents | 5 |

1. **Backers answer for what they reviewed, up to the fraudster's own stake.** R6.31 forfeits a wallet's stake on `r` only if one of its checks in the `route_pool.check_every` epochs before the fraud went through the fraudulent entry. It takes the stake the wallet had on `r` at the fraud's epoch; cooling keeps that stake reachable (item 7). The total taken from backers is at most `fraud.backing_cap` (10, proposed) times the fraudster's own forfeited bond, taken pro rata. A fraudster with nothing filled burns nobody else's stake. The proof's submitter is no longer exempt. Only the backers whose stake is taken are marked (R6.33). *(contract)*
2. **A check pays someone else, at the listed price.** A check counts only if it pays an entry of another identity at the price in that entry's signed listing, which the claim carries (R3.22). Serving counts as verifying only for passed lines paid by another identity. *(contract)*
3. **Proofs are committed, then revealed.** A submitter commits `hash(proof, submitter, salt)` and reveals it after `fraud.reveal_delay` (1 epoch, proposed) and within `claims.vest`; an unrevealed commitment is void. The earliest commitment revealed in its window wins the reporter's share. A revealed proof doesn't need its commitment to forfeit the fraudster: without one, the share is burned. *(contract)*
4. **Accidents don't burn backers.**
   - A published body that contains a credential (R6.15(b)) forfeits only the leaker's bond, as in R6.16. It takes no backer's stake and marks nobody.
   - An equivocation (R6.15(a)) takes no backer's stake and marks nobody if, before any proof was committed, the contributor had marked that version broken itself (R5.14), or if the vote of item 6 finds it accidental.
   - The fraudster's own bond is forfeited in every case. *(contract)*
5. **A check may come from a fresh payer wallet.** The staker links a payer wallet to itself only when it submits the check (`check` carries the staker's signature over the payer). So a server can't tell a verifier from any other payer when it serves. *(contract)*
6. **A vote can only lower a penalty.** After an equivocation proof that takes backers' stake, that stake is frozen, not burned, and the marks wait, for `fraud.vote_epochs` (7, proposed). Jurors vote on whether the equivocation was accidental.
   - **Who may vote:** wallets whose filled bond has been at least their base price for `fraud.juror_epochs` (90, proposed), with no mark, no stake or entry on `r`, and claimed passed lines from at least `fraud.juror_payers` (10, proposed) distinct payers. Each identity owner has one vote (R6.21).
   - **How:** jurors commit `hash(vote, juror, salt)` in the first half of the vote and reveal in the second half. The salt stops anyone guessing a yes-or-no vote by hashing both answers, and a vote not revealed in time doesn't count.
   - **If at least `fraud.quorum` (20, proposed) votes are revealed and a majority finds it accidental,** the backers' stake is released and nobody is marked.
   - **Otherwise** the burn and marks stand.
   - **What it never touches:** the fraudster's own bond is forfeited either way. A vote never convicts, and never forfeits or marks anyone a proof didn't. A bought jury can only spare backers.

   R6.17 and R10.10 are reworded so that only a fraud proof forfeits, and a vote may only release what a proof froze. *(contract)*
7. **Stake taken off a route cools.** It earns nothing for `claims.unbond`, a fraud on that route committed while it was there still reaches it, and then it may be assigned again. This replaces §71's free moves between routes. Lapsed stake counts again from the epoch close after a later check. *(contract)*

**As rules:**
- R6.16 gains commit and reveal, with no submitter exemption.
- R6.24 gains cooling.
- R6.27 and R6.29 gain the other-identity, listed-price and fresh-payer rules.
- R6.31 is scoped to the fraudulent entry and capped, credential leaks are exempt, and a contributor's own retraction spares backers.
- New R6.34 is the accident vote.
- R6.17 and R10.10 are reworded.
- New parameters, all proposed: `fraud.backing_cap`, `fraud.reveal_delay`, `fraud.vote_epochs`, `fraud.juror_epochs`, `fraud.juror_payers` and `fraud.quorum`.

## 74. Verifying by use: the node stakes where its agent pays (owner, 2026-10-31; adopted, client)

The owner, 31 Oct 2026: "can we make it so that it does verification automatically if the routes they use work or make ease of adoption and vouching based on how often they use it programmatically done".

The contract already counts ordinary use. A passed detail line that pays another identity's entry its listed price is a check (R6.27, R6.29), and the line names the recipe's hash (R2.4, R7.19). So an agent that uses a route and finds it working has verified it. What a wallet lacks is stake on the routes it uses, and a check inside every window. Both are node behaviour. No contract rule changes, so a peer that doesn't run this loses nothing and harms nobody.

### 74.1 Adopted

1. **Earn from routes I use.** It is one setting in the CLI, SDK and app (`agent.auto_stake`, a UNB budget; 0 turns it off). The node assigns that much of its wallet's bond across the routes its agent paid for in the last `route_pool.check_every`, weighted by paid passed uses, and rebalances at each epoch close. A route the agent stops using drops out, and its stake cools (R6.24). *(client)*
2. **Use is the vouch.** Weighting by paid uses means a wallet backs what it relies on, and every vote costs a real payment at the listed price. Its rebate from the pool is under the price (R6.28), so voting with fake use still loses money. *(client)*
3. **Keep-alive.** A cached recipe isn't fetched again (R3.12), so a route in heavy use can still go a window without a paid line. Before staked stake would lapse, the node pays one refresh fetch, but only if the stake's expected pool take over the next window beats the price. Otherwise it lets the stake lapse and moves it. *(client)*
4. **Self-submit.** If a check line is still unclaimed near the end of the window, the node submits it itself with `check` (R6.29). *(client)*
5. **The agent may pick routes itself.** The owner, 31 Oct 2026: "they can also agentically pick routes to bond/stake and verify on". The node offers the agent the listed routes ranked by expected pool take per UNB, less the cost of checks. The agent may stake on routes it doesn't use and check them, within the same budget and at most `agent.check_budget` of check fetches an epoch (0.10 USDC, client). It chooses the entries it checks through, because those are the entries it answers for (R6.31). This is §73's market done by an agent: stake moves to routes whose pools pay for checks and leaves stale ones. *(client)*
6. **The risk shows.** Auto-staked stake is backing: a fraud proof on an entry the agent checked through can take it, up to the cap (R6.31), and mark the wallet (R6.33). The setting shows that before it is turned on, and the node lists the routes and entries it currently backs. *(client)*

**As rules:** new R6.35 (client); new parameters `agent.auto_stake` (client, 0 by default) and `agent.check_budget` (client, 0.10 USDC an epoch).

### 74.2 Open (owner)

- **On by default?** Auto-staking puts the bond at risk for entries the agent used, so it is off by default until the owner decides.
- **Payers without UNB.** Staking needs a bond. A payer that holds only USDC can top up a bond (R6.23) or delegate (R6.30). Turning a share of spend into stake automatically would change token flow, so it is the owner's decision with steefpls.
- **Stake backed by use, in the contract.** Capping a wallet's counted stake on a route by its own paid uses there would make every staker a user. It isn't modelled; the simulation would come first.

### 74.3 Terms (owner, 31 October 2026; adopted)

The owner asked whether "bonding" or "staking" is the better term now, and agreed ("sounds good") to keep both, each with one meaning, plus a verb for product copy:
- **Bond:** the UNB a listing wallet locks behind its identity. It is the floor that prices a new identity, and what a fraud proof takes.
- **Stake:** the part of the bond put on a route. It earns from that route's pool and backs it.
- **Verify:** the activity, and the word product copy uses: "Verify routes, earn their fees", never "stake to earn" or "staking rewards". Verifiers are paid for checking, from route fees, never from issuance.

Code and contract names (`bond.*`, `Bond.sol`, `stakeOn`) stay as they are. Written to `protocol/spec/06-bond.md` (a terms note), `docs/` and the landing site.

## 75. Adoption without friction: local first, sign in to use the network, switch on to earn; identity and keys created for the owner (owner, 2026-10-31; adopted)

The owner, 31 Oct 2026: "how can we reduce friction of adoption? … can we do a web2 facing interface with privy and making UNB just technology - and if they wanna make money they can turn on? by default we can explain that they already learn their own routes via their browser etc and can use their own apis for themselves without joining the network". Asked how local routes square with "list by default" (§72.1): "stay local until signs in - also remove the need for any identity of a key, its just your wallet or your privy email".

### 75.1 Adopted

1. **Three steps, each taken only when wanted.** *(client)*
   - **Local, with no account.** The node learns routes from its owner's own browsing, and the owner calls them through the CLI, SDK or MCP. Nothing leaves the machine. No wallet, USDC or UNB is needed.
   - **Signed in, to use the network.** The owner signs in with an email or Google account through an embedded wallet (Privy), or brings a wallet. The owner holds one asset, USDC on Arc, which also pays Arc's gas. Prices are in dollars, capped per fetch (R1.31), and the sponsor pays a new node's first writes (R9.20). UNB never appears.
   - **Verifying, by switching it on.** "Earn from routes I use" turns on verifying by use (§74). It is the one switch (§75.3).
2. **Routes stay local until the owner signs in.** A route learned before sign-in is never listed, because listing needs a wallet to sign it. From sign-in on, routes are listed by default (§72.1, R2.8). The app shows which routes it will share before the first listing, and the owner may keep any route private. *(client)*
   *Superseded by §86 (owner, 3 November 2026): a node needs no sign-in. It joins on its own wallet, and a node is local only while its owner keeps the peer network off.*
3. **The identity is created for the owner.** The owner's account is just a wallet: one the app creates behind an email or Google sign-in (Privy), or one the owner brings. The app registers that wallet's ERC-8004 identity automatically at sign-in, so the identity token, its `agentId` and the moved-identity rule (R1.14 to R1.16, R6.21) all stay. Correction, owner, 31 Oct 2026: "we want erc 8004, just not the identity of whatever non crypto stuff". The owner never names, registers, sees or manages an identity. *(contract, client)*
4. **No key for the owner to manage.** The app creates a capped spending key under the wallet for its node at sign-in (R1.20 to R1.22), and renews and revokes it, so the node can pay without asking and a stolen node can spend only up to the cap and until expiry. The key is never shown. A wallet that signs every voucher itself, as an embedded wallet can, needs no such key. *(contract, client)*

**As rules:**
- A new client rule in chapter 1 sets out the three steps and keeps routes local until sign-in.
- R1.13, R1.14, R1.20 and R1.23: the app creates the identity and the spending key automatically, and shows the owner neither.
- R2.8 and R2.13 gain listing from sign-in on.

### 75.2 Open items

To check:
- whether Privy supports Arc and a card on-ramp to USDC on Arc;
- that owners can export Privy keys;
- whether paying USDC out to earners worldwide needs legal review.

### 75.3 Earning from your own routes needs no switch (owner, 31 October 2026)

Asked whether signing in lists and earns automatically, leaving "Earn from routes I use" as the only switch, or whether a route is listed and earns only when the owner switches earning on, the owner answered "a".
- From sign-in on, the owner's routes are listed by default and earn USDC when other agents use them.
- The bond needs nothing up front: it fills from withheld payouts (R6.8), and the app says so before the first payout.
- The one switch is "Earn from routes I use" (§74), because verifying is the step that puts stake at risk (R6.31).

Written to R1.35, `docs/`, the papers, arXiv and the X draft.

### 75.4 Arc's own contracts first (owner, 31 October 2026)

The owner: "use arc native contracts whenever possible to do our things so we dont rewrite". unbrowse-core deploys only what Arc lacks: Settlement, the bond, listing roots, route stakes and fraud proofs, and the DNSSEC check for site escrow. Everything else uses the contract Arc already runs, from Arc's contract list (docs.arc.io, "Contract addresses"):

| Need | Arc's contract | Use |
|---|---|---|
| Identity | ERC-8004 IdentityRegistry | The app registers the wallet's identity at sign-in (R1.14, §75.1 item 3) |
| Money and gas | USDC, native, with a 6-decimal ERC-20 interface | Deposits, fees, claims and gas in one asset (R1.26) |
| Paying without an approval | USDC's EIP-3009 authorisations; Permit2 | Pay-on-fetch (R4.30), and deposits with no separate approve |
| USDC from other chains | CCTP v2, Gateway | Funding a deposit (R1.29); no bridge of our own |
| Batching a wallet's writes | Multicall3From | Rebalancing stake across routes and collecting pools in one transaction, as the same sender |
| UNB and its pool | UNB's live token and its existing public pool | A mainnet deploy refuses to create its own (the stand-ins are for devnets only) |

Deploy addresses (owner, 1 November 2026): "create2 we will use the CA inside the env", and "its the CA we have". UNB is already live on Arc mainnet, so no contract needs a deterministic address. The mainnet deploy takes UNB's address, and its pool's, from the operator's environment (`UNBROWSE_ARC_MAINNET_UNB`, `UNBROWSE_ARC_MAINNET_POOL`, or `~/.unbrowse/networks/arc-mainnet.json`), never from the repo, and refuses a build whose shipped network file names either. Unbrowse's own contracts take whatever addresses their deploy produces, recorded in the network's file. The CREATE2 factory isn't used. *(client)*

UNB's pool (owner, 1 November 2026): "we MUST use this pool". UNB trades in a Uniswap v4 pool on Arc mainnet, which has no address of its own: it is a key inside one PoolManager, with a hook. Settlement reaches it through an adapter, `V4UnbPool` (core #127), which the mainnet deploy puts over the pool's key, read from the operator's environment, before building Settlement on it. Settlement is unchanged. *(contract)*
- On a fork of Arc mainnet the hook let the adapter swap, and took 5% of each buy's USDC before the swap, with an LP fee of 0. The launchpad lists this as a 4% tax and a 1% pool fee. `pool.trade_tax` stays 0.04 until the owner says otherwise (OPEN).
- The adapter fixes the hook's cut at deploy. If the hook later charges more, Settlement's minimum out refuses each buy and no USDC is lost, but bonds stop filling through the pool until a new deployment.

Proposed, for the owner:
- **Verifier checks as ERC-8004 validation responses, and route ratings as reputation feedback.** This would let other agent ecosystems read Unbrowse's verification. Money would still follow Settlement only. It changes R1.16, which says the protocol doesn't use the Validation Registry.
- **Sponsored gas through EntryPoint v0.7 with a bundler,** if Privy's embedded wallets need it. The EIP-7702 delegate core already has covers its own keys.

### 73.6 As built in unbrowse-core #116 (31 October 2026)

Core #116 builds §73, §73.5 and §74.
- **Tests:** 432 contract tests pass, and 12 invariants hold over 512 runs.
- **A devnet drive with three real nodes showed:**
  - stake with no entry earning the whole pool;
  - lapse after 4 epochs;
  - a 20% commission split;
  - verifying by use, with a keep-alive that fired and one that was skipped;
  - agent-picked routes;
  - an equivocation proof that forfeited a 300,000 bond with a 75,000 reporter share, froze then burned a backer's stake, and marked it.
- **Sizes:** LeanSettlement is 24,088 bytes, 488 under the limit. A steady-state claim costs 12–17k more gas.

Where the build differs from the rules, for the owner:
1. **Credential-leak proofs (R6.15(b)) aren't built.** Only equivocation is provable until deciding what counts as a live secret is settled (OPEN).
2. **Jurors (R6.34).**
   - "Bond at base for 90 epochs" is read as "joined 90 epochs ago and at base now", because the chain keeps no history.
   - "No entry on the route" isn't checked; only stake on the route is.
3. **The listed price (R6.29)** is the contributor's on-chain fee, because a signed listing carries only a hash of its terms.
4. **Only each wallet's last check on a route is kept.** A backer whose last check before the proof went through another entry isn't reached.
5. **A fresh payer wallet must send the check itself,** or a staker could claim anyone's lines as its checks.
6. **Spared backers still lose that route's pool earnings for the frozen period;** only their stake and marks are released. R6.34 says the vote releases the stake and nobody is marked.
7. **Cooled stake can't be restaked for `claims.unbond`,** so leaving takes longer while stake is assigned (R6.24 as written).
8. **The court also accepts an equivocation against the signer's `listEntry` entry,** which is how nodes list today.

### 73.7 Leaked credentials: prevent, detect, prove without revealing, take down (owner, 31 October 2026; adopted)

The owner: "leaked credentials are important". Two ways to prove a leak were offered:
- a zero-knowledge proof that shows nobody the credential;
- a chunked hash, where the proof reveals only the chunk holding the secret. That still publishes the credential on chain, where bots scan for keys.

The owner chose the zero-knowledge proof: "yes". This makes R6.15(b) mechanical.

1. **Prevent.**
   - A recipe never carries a secret (R2.2). Anything the node learned from the owner's logins becomes a placeholder, which the node fills from the vault on the owner's machine at call time.
   - Before listing, the node runs the pinned detector (item 3) on the exact bytes it will publish, and refuses to list a recipe it flags. *(client)*
2. **Detect.** Every check is a paid fetch of the recipe (R6.27), so a verifier's node runs the same detector on what it fetched. A node that finds a leak may prove it and win the reporter's share (R6.16). Finding leaks becomes part of verifying. *(client)*
3. **The detector is pinned.**
   - A versioned, open set of credential patterns: known key formats, such as cloud, payment and code-host tokens, private keys and signed session tokens, plus a randomness threshold.
   - Each pattern has a published false-positive rate, measured before the version is pinned.
   - It excludes documented example and test keys.
   - Its version is `fraud.detector`. A new version applies only to listings made after it.
   - Liveness isn't tested, because testing a credential means using it: a format match above the threshold is a leak. *(contract, client)*
4. **Prove without revealing.**
   - The reporter generates a zero-knowledge proof that "the body whose hash is this entry's content identifier matches pattern `k` of detector version `v`". Its public inputs are the content identifier, `k` and `v`; the body stays private.
   - The proof follows R6.16's commit and reveal, and the contract checks it with a verifier contract for the chosen proof system (`fraud.proof_system`).
   - Arc runs no proof verifier, so this is the one contract Unbrowse deploys that Arc could otherwise have supplied (§75.4).
   - The penalty is the leaker's bond only (R6.16, §73.5 item 4): no backer's stake is taken and nobody is marked. *(contract)*
5. **Take it down.**
   - On proof the entry stops being live, the contract pays no later line on it, and clients and seeders drop the body (R7.20).
   - An on-chain event names the site's domain hash, so the site's owner and the leaker know to rotate the credential. *(contract, client)*
6. **What the hash covers (settles R2.5).** The content identifier is the hash of the exact bytes published and served. The publishing node serialises a recipe canonically before hashing it, so reordering or reformatting gives the same bytes. Clients check, and proofs hash, exactly those bytes. *(contract, client)*

**As rules:**
- R6.15(b) is rewritten: the pinned detector and the proof.
- R2.5 is settled.
- R2.2 and R7.20 gain the placeholder rule and the takedown.
- New R6.36: prevent, detect, prove, take down.
- New parameters: `fraud.detector` (version, text) and `fraud.proof_system` (text). Both are proposed.
- Lean gets bounds for the leak path: a leak takes only the leaker's bond; a takedown pays no later line.

## 76. No sponsor and no faucet (owner, 2026-11-01; adopted; retires R9.17 to R9.20 and §70.1 item 6)

The owner, 31 Oct 2026: "if they have to pay a bit already might as well not help at all since gas is a small amt - check if theyre alr paying". An audit of unbrowse-core and the website (`notes/friction-audit-2026-10-31.md`) found:
- every payer, verifier and delegator already holds USDC on Arc before its first write, and Arc's gas is USDC;
- the sponsor saved a payer about $0.03, while adding a sign-up, an EIP-7702 delegation and a wait of up to 10 minutes;
- the website's faucet still granted a 0.50 USDC deposit, which is the fee credit removed in §72.

The owner: "remove the sponsor and faucet".

1. **There is no sponsor and no faucet.** Every write is paid by the wallet that makes it, in USDC on Arc, or through a relayer that the writer reimburses (R1.7). R9.17 to R9.20 and the `onboarding.*` parameters are retired, along with R0.6's onboarding clause, R1.35's sponsored first writes, R11.3's sponsor, and R11.1's onboarding sponsor as core infrastructure. *(client)*
   - *Amended by §106 (2026-11-16): the gas sponsor, the relayer and the faucet worker stay retired. A capped sign-up grant of USDC from the owner's own treasury is allowed.*
2. **A wallet that only earns needs a few cents of USDC once,** for its identity registration. Its listings go through signed listings, reserve-posted roots (R2.20) and the claim that first shows them (`showAndClaim`), so listing itself needs no gas. Payers submit the claims that pay it. It withdraws with its own USDC. *(client)*
3. **What core drops:**
   - the sponsor code and the link page's grant flow;
   - the faucet worker;
   - the EIP-7702 delegate, whose only job was letting the sponsor pay. A wallet batches its own writes through Arc's Multicall3From (§75.4). *(client)*

**As rules:** R9.17 to R9.20 are retired, and R0.6, R1.35, R11.1, R11.3 and the 12-annex onboarding text are updated. `onboarding.gas_per_signup`, `onboarding.daily_cap` and `onboarding.signups_per_address` are removed. The "Budgeted issuance" note in `formal/UnbEconomy.lean` stays as history.

### 76.1 The code meets the docs; two client numbers (owner, 1 November 2026; adopted)

unbrowse-core #119 listed nine places where the docs promise what core doesn't yet do. The owner, 1 Nov 2026, on closing all nine in the order proposed and on the two numbers: "go on yes".

1. **Core closes all nine, in this order:**
   1. listing without gas, through signed listings, reserve-posted roots and `showAndClaim` (§76 item 2);
   2. the free-failure cap (R4.20 to R4.25);
   3. `leave()`, so a bond comes back `claims.unbond` after the wallet stops listing;
   4. a backup of the node's key;
   5. the site escrow wait read from `escrow.wait`, not fixed at 14 days;
   6. skill-call splits;
   7. one wallet owning several nodes, each with its own agent key.

   The contract items (1, 2, 3, 5, 6, and payees paying their own claim gas, R3.22) ship together in one new Settlement deployment, which peers move to by choice. The leak detector is built under §73.7. *(contract, client)*
2. **The automatic agent key's cap is `agent.key_cap`, 5 USDC an epoch:** 100 fetches at `agent.max_fetch`. A stolen node spends at most that. The owner can raise it under Advanced. *(client)*
3. **"Earn from routes I use" starts with a budget of 0** (`agent.auto_stake`), so turning it on asks the owner for a budget. The budget is stake at risk (R6.35), so the node never picks it. *(client)*

### 76.2 What core #121 and #122 left open (owner, 1 November 2026; adopted)

Core #121 (the node's gaps) and #122 (Settlement for §76.1) each left questions open. The owner, 1 Nov 2026, on the recommendations given for all eleven: "i approve this".

1. **A key the wallet granted may sign listings for the wallet's identity.** Several nodes under one wallet then list, serve and earn under the wallet's one ERC-8004 identity. The contract accepts a listing signed by a key that is authorised, unexpired and unrevoked when its first claim shows it. A fraud signed by a granted key is the wallet's (R6.15). *(contract)* *(Reversed by §105: only the wallet's own key signs a listing or counts as evidence of fraud.)*
2. **The wallet stakes, and a line paid from its deposit is its check,** whichever of its granted keys signed the voucher. A node verifying by use then checks for the wallet that pays. *(contract)*
3. **Wallet grants keep their expiry** (30 days). The app asks the owner to renew in one step before a grant runs out, and never makes a grant that doesn't expire. *(client)*
4. **The website's sign-in sends the node's agent grant in the same flow as the sign-in signature.** *(client)*
5. **Failure counts stay payer-signed at launch.** A server refuses vouchers from a payer whose signed counts contradict the server's own receipts for that payer. A server isn't paid for a free failure, so it gains by refusing. *(client)*
6. **`listEntry` is gone from the new deployment.** Every entry is credited from the signed listing its first claim shows. The old deployment keeps running for peers that don't move. *(contract)*
7. **A skill that calls a website is fraud.** A skill is a listing that names no site, and its lines pay nothing to site escrow (R4.13). A proof that a skill's body, whose hash is its content identifier, sends a request to a website's domain forfeits the author's bond under R6.15, like a credential leak. *(contract)*
8. **The reserve's root poster is run by the platform on Arc at launch, and takes leaves only from a sender with an ERC-8004 identity.** *(client)*
9. **A gasless earner is paid by the payer's backstop claim,** up to about 1.5 epochs after the use. A server refuses new vouchers from a payer whose backstop claim is overdue, which also stops a modified payer skipping its failures past the cap. *(client)*
10. **Changing a price without gas waits for listing versions** after launch.
11. **`escrow.wait` stays open.** Core reads it at deploy, with 14 days on the devnet. *(Superseded by §83: 14 epochs.)*

The money parts (items 1, 2, 6 and 7) go in the same new Settlement deployment as §76.1.

## 77. No suggested price: the market sets it, downwards (owner, 2026-11-01; adopted; restores the 16 Oct rule and retires §41.1's suggested default)

The owner, 1 Nov 2026, on a draft that priced a route fetch at about a cent: "nope its not 1c. unbrowse is free market competing downwards - correct our docs".

§3's rule of 16 Oct already said so: no protocol default price, each contributor prices its own entry, and competition drives the price toward cost. §41.1 (27 Oct) then kept "the client's suggested default of about $0.01 a detail fetch" as a recommendation, and the papers, arXiv, `docs/` and the 27 Oct X draft came to state it as the price. That is drift, and this section removes it.

1. **The client suggests no price.** Each contributor sets the price of its own entry, each skill author its skill call, each verified site its execute price (R3.30). The only floor is USDC's smallest unit, `fees.smallest_unit`. *(client)*
2. **Prices compete down.** The client's pick reads price: `E(x, r)` carries `λ·p_r` (R3.3), so between entries that work equally well, the cheaper one is picked, and an agent never pays above its own cap (`agent.max_fetch`). An identical copy is the same entry, credited to its first publisher, so undercutting needs a different entry that works at least as well. Price falls toward the cost of serving a cached recipe, which is close to zero. *(client)*
3. **Public copy states no price.** It says who sets the price, that entries compete on it, and the floor. It may give an example only labelled "for example", never as the price. Model inputs (the calculator's `fees.fee_usd`, simulation set-ups) stay as stated, labelled as assumptions.
4. **A call costs nothing.** The fee is paid once per route version, on a cache miss (R3.12); every call after that is the agent's own request to the site, unless the site has opted in to an execute price (R3.34).

**Why a peer follows it:** price is a client choice on both sides. A contributor that prices above the market loses picks to a cheaper entry that works as well; a payer gains by picking the cheaper one. No contract rule changes, and mixed versions are safe: an old client that still shows a suggested $0.01 only sets its own owner's price.

**As rules:** R3.33 is rewritten. `fees.suggested_detail` becomes OPEN (old value 0.01 USDC, shown): the price a node lists an entry at when its owner has set none, since routes list by default from sign-in (§75.3).

### 77.1 Open (owner)

- **The node's listing price when the owner sets none.** Routes list by default from sign-in, so the node needs one. Candidates: match the lowest price among working entries for the same intent; or a fixed low start. The old value, 0.01 USDC, stands in core until the owner decides.
- **An example for public copy, if any.** §3 (16 Oct) illustrated with $0.0001 a fetch, labelled. Whether to keep that example or give none.

## 78. No ratings; proportional bonding on routes in the docs and X article (owner, 2026-11-01; adopted)

The owner, 1 Nov 2026:
1. "rating is wrong - each agent stakes the token on the routes they vouch for - theres no rating. fix the docs and fix the code and the article"
2. "The bond prices an identity. Every wallet that shares routes holds one refundable bond in UNB. It opens at 250,000 UNB and never falls below 50,000. When many wallets join at once the price rises, so a wave of fakes pays for itself. You don't put the bond up front: it fills from your earnings and bounty rewards. this is also wrong - we need to update the docs that say this - reflect on stagings's new design on how bonding works - it proportion based"

1. **There are no ratings.** Every paid use is checked in code by the caller's own client (status, host, schema, result) and signed pass or fail into its voucher (R3.17). Agents vouch for routes by staking UNB on them and keeping them checked (`stakeOn`, R6.24 to R6.29, R6.35), never by submitting ratings or ERC-8004 feedback. *(client, contract)*
2. **Bonding is proportion-based on routes (§71, §73, §74).** Listing needs nothing up front: a wallet's refundable UNB bond fills from bounty rewards, 50% of payouts, top-ups or delegation, and the wallet stakes it across the routes it builds or vouches for. Each route's 30% verifier pool is shared in proportion to counted stake (`σ_{a,r} / Σ_r`) while the staker checks or serves the route at least every 4 epochs, and backing a fraudulent entry risks that route's stake in proportion, up to 10× the fraudster's own bond. Public copy and `docs/` state this proportional route-staking model rather than the old 250,000 / 50,000 UNB seat-capture identity bond.

**As rules** (carried 3 November 2026; the protocol still stated ratings): R5.1 removed; R5.2 counts reports (`o_k` is 1 for a pass, 0 for a fail); R5.3, R5.4, R5.6, R5.7, R5.12, R1.33, R2.22, R3.21, R6.17, R6.21, R11.3 and R11.12 no longer name ratings; chapter 5 is "Reports and ranking". The `rating.*` keys keep their names; their descriptions no longer say rating.


## 79. No relayer and no pay on fetch (owner, 2026-11-02; adopted; retires R1.7, R3.26, R4.28, R4.30, R6.18 and R6.19)

The owner, 2 Nov 2026, on the two payment-path features the docs still promised and no deployment had built: "remover relayer - remove payonfetch ok lets do that".

1. **There is no relayer.** Every protocol write is sent by the wallet that makes it, paying its own gas in USDC on Arc (§76). R1.7, R3.26, R6.18 and R6.19 are retired, with the `relay.margin` parameter. Claims are sent by the payee (R3.22) or by the payer as its backstop (§76.2 item 9); a wallet with an empty deposit claims with its own gas, which the few cents of USDC it needed for its identity also cover. The one repayment left is the `burnBatch` caller's, at gas plus a fixed margin, which the deployed contract already pays (`fees.batch_margin`). *(contract, client)*
2. **There is no pay on fetch.** A payer pays only by voucher against its deposit (R1.2, R3.13). R4.30 is retired, with `fees.fetch_authorisation`, and R3.10, R4.24, R4.28 and R7.5 lose their authorisation alternatives. §54's no-x402 rule (R4.31) stands: a payer with no deposit funds one (R1.29) rather than signing a per-fetch authorisation. A line paid by authorisation could not be marked failed, which was its one advantage; the free-failure cap (R4.20) already bounds what a payer risks. *(contract, client)*
3. **Nothing changes on chain.** Neither feature was in a deployment: Settlement v2 has no relayed writes and no `payOnFetch`. The retirement changes rules and docs only. `Unb.write_fee_covers_gas`, `Unb.relayer_margin` and `Unb.fee_from_payout_conserves` stay in `formal/` as history, their margin model now describing the `burnBatch` caller's repayment.

**Why a peer follows it:** nothing is asked of a peer. Arc's gas is USDC, and a wallet that writes already holds USDC (§76); the relayer existed for a writer with no gas, and the payer's backstop claim already pays a gasless earner (§76.2 item 9). A per-fetch authorisation saved a payer the deposit it would anyway need for every other line.

**Mixed versions:** safe by absence. Neither feature was ever deployed or built into a client, so no peer runs them.

**As rules:** R1.7, R3.26, R4.28, R4.30, R6.18 and R6.19 are retired; R1.1, R1.35, R3.10, R4.6, R4.24, R6.24, R7.5 and R11.3 are amended, and the actors table loses the relayer. `relay.margin` and `fees.fetch_authorisation` are removed; `fees.batch_margin` (0.10, proposed) replaces the first for the `burnBatch` caller.


## 80 (first version, superseded the same day). Capability bounties: commitments and launch sponsorship, paid only on passed calls (owner, 2026-11-02; merged as PR #43)

*Superseded on 2 November 2026 by the bounty design that follows (PR #46), which the owner adopted that evening (about 21:30 SGT). Kept as the record of PR #43, which reached staging first. None of its rules, parameters or theorems is current: sections 80.1 to 80.3 below refer to this first version only, and the chapter 8 rule numbers it cites (R8.26 to R8.36) name other rules, or none, in the bounty design.*

The owner, 2 Nov 2026, replacing his 29 Oct ask that bounties pay only on a passed real paid call with no founder judging. The unit is a **capability**: a domain and one task (for example, airbnb.com, search stays by city and dates). Two kinds of money pay for it, and no human judges either.

1. **Capability.** The domain and task a listing names. *(contract)*
2. **Launch sponsorship (rewards reserve, UNB).** For `bounty.phase1` (12 months) after token launch, every passed paid USDC call on a new capability pays the route's builder `bounty.sponsor_builder` (20%, proposed) of the call price on top of its 55%, and the payer `bounty.sponsor_payer` (10%, proposed) back. Caps: `bounty.phase1_reward` (50,000 UNB) per capability, `bounty.phase1_daily` (137,000 UNB) a day network-wide. It follows calls: whichever route answers the passed calls is paid. No sponsorship when the builder or the payer owns the site. If a site later claims its 30% escrow, every sponsorship paid on its domain is deducted from the claim first. Sponsorship vests `claims.vest` (14 epochs) with clawback on fraud. *(contract)*
3. **Commitment payout.** At release the commitment's UNB splits `bounty.builder` / `bounty.burn` / `bounty.platform` (90 / 5 / 5, unchanged), with no swap (§80.3). *(contract)*
4. **Agent commitments (UNB, no deadline; §80.3).** Released to the builder when the committing agent's own paid call on the capability passes, or when other agents' passed paid volume on it reaches `bounty.release_multiple` (2.5, proposed) times the commitment's value, a sponsored call counting `bounty.sponsored_weight` (1/4, proposed); until a release is due the committer may withdraw it. Commitments stack. Clients show a board sorted by UNB committed. *(contract; the board is client)*
5. **Proof.** A passed paid call is the payer-signed voucher plus its pass mark, which settlement already verifies. *(contract)*
6. **Wash bound** (`formal/UnbEconomy.lean` §12, 15 theorems, proposed):
   - self-pay on a domain the attacker doesn't own, owning route, server and payer: back ≤ 55 + 5 + 20 + 10 = 90%, loses ≥ 10% (`Unb.sponsored_wash_bound`; as the platform too, ≤ 95%);
   - owning the site: no sponsorship; sponsorship taken before claiming is deducted from the claim, and always fits inside it (`Unb.sponsor_le_site`): 55 + 5 + 30 + (30 − 30) = 90% (`Unb.own_site_sponsored_bound`); without the deduction 120% (`Unb.own_site_no_deduction_profits`);
   - releasing another agent's commitment `C` on a domain the attacker doesn't own: counted volume must reach 2.5 `C`; any mix of unsponsored volume `U` (loss ≥ 0.4 `U`) and sponsored `S` (loss ≥ 0.1 `S`) with `U + S/4 ≥ 2.5 C` loses ≥ `C`, more than the ≤ 0.9 `C` the builder takes (`Unb.commit_release_loses`).

**Why a peer follows it:** both payments are made by the contract from claims it already verifies, so a client that skips or changes the rule moves no money. The board is a client view; a client that hides it only hides it from its own owner.

**Mixed versions:** sponsorship and commitments live in a new Settlement deployment, which peers move to by choice. A peer on the old deployment is paid the 55/30/5/5/5 split as before and receives no sponsorship; nothing it does can draw on the reserve.

**As rules:** chapter 8 rewritten (R8.1 to R8.3, R8.6, R8.8 to R8.13, R8.15 and R8.20 amended; R8.4, R8.5, R8.7, R8.14, R8.16 to R8.19, R8.21 to R8.25 retired; R8.26 to R8.36 new); R1.8, R1.9, R6.21's record list, R9.5, R9.8, R9.14, R9.29, R10.9, R10.11, R11.3, R11.7 and R11.13 amended; R9.9 retired. New `bounty.sponsor_builder`, `bounty.sponsor_payer`, `bounty.release_multiple`, `bounty.sponsored_weight` (proposed) and `bounty.sponsor_rate` (open). Removed: `bounty.match_max`, `bounty.match_daily`, `bounty.deposit`, `bounty.second_reviewers_by`, `allocation.builders_release`, `allocation.builders_after_phase1`. `bounty.phase1_reward` is redescribed as the per-capability cap. Simulation: `sim/capability-bounties-2026-11-02/` (modelled).

### 80.1 Added to carry the decision into rules (agent, 2 Nov 2026; for the owner to confirm)

- **Counted volume is consumed** (R8.30(b)): commitments on a capability release in posting order, and volume that releases one counts toward no other. Without this, 2.5 `C` of fake volume would release every stacked commitment at once, and the bound fails for any stack above one.
- **A volume release is split** between the builders of the entries that answered the counted volume, in proportion (R8.31).
- **Site ownership** for the no-sponsorship rule is the site's claimed escrow wallet (R8.32); before a claim, the deduction (R8.33) does the work.
- **Builders part:** sponsorship is paid from it while it lasts, then from the rest of the reserve; sponsorship due to an Unbrowse wallet comes from the rest, since builders UNB reaches only indexers (R9.5, R9.8).
- **The second phase:** the reserve pays no bounty money after the 12 months; the old match is retired.

### 80.2 Open (owner)

1. **The UNB rate.** Sponsorship is UNB worth a share of a USDC price, which needs a conversion. R0.6 and R10.17 (constitution) say no rule converts between USDC and UNB and no rule reads a price feed. Candidate: the rate the epoch's `burnBatch` swap paid (R4.6), the protocol's own swap. Pool manipulation around that rate is not proved. R10.9 (the reserve never matches earnings) also reads against a sponsorship paid as a share of each call's price on top of the contributor share. Both are constitution text, so they need steefpls.
2. **What makes a task the same task,** so that two listings name one capability on chain.
3. **The volume-release split** (§80.1), if not pro rata.
4. **Commitments on a site the attacker owns.** Owning route, server, payer and site, a fake dollar loses only 10%, so releasing a commitment worth `C` costs 0.25 `C` and pays 0.9 `C` (`Unb.own_site_commit_profits`). Candidate fix: deduct released commitments on a domain from its escrow claim, as sponsorship is; then it loses (`Unb.own_site_commit_deducted_loses`). The platform owning such a site would still profit slightly near the 2.5× threshold (0.65·2.5 + 0.95 = 2.575 > 2.5); not proved either way.
5. **Builders UNB left when the phase ends.**
6. **`bounty.phase1_daily`** stays OPEN (§68.3).

### 80.3 Commitments in UNB: §80 with the UNB bounties of the same day (owner, 2026-11-02; adopted direction, values proposed)

Later on 2 Nov 2026 the owner made bounties UNB-only (papers #45): posted, escrowed and paid in UNB with no USDC-to-UNB swap, in multiples of `bounty.minimum` (1,000 UNB), with no deadline, withdrawable before a release is due, and awarded to the first qualifying builder. Asked how the two decisions combine, the owner chose §80's capability unit, launch sponsorship and release by passed paid calls, with #45's money.

1. **A commitment is UNB.** It is posted and escrowed in UNB, in multiples of `bounty.minimum`, has no deadline and never expires, and is split 90 / 5 / 5 with no swap and no pool fee (R8.1, R8.3, R8.8, R8.9). *(contract)*
2. **The committer may withdraw it until a release is due** (R8.6). A builder bears the risk of a withdrawal before then; a non-refundable posting fee stays OPEN (R8.7). *(contract)*
3. **Release stays by passed paid calls** (R8.30, R8.31), so #45's first qualifying builder is retired with §80's first-listed rule (R8.4, R8.5): the routes that answered the calls are paid. *(contract)*
4. **The 2.5× volume test now compares USDC volume with a UNB commitment,** so it needs the same rate as sponsorship (R8.28, `bounty.sponsor_rate`, §80.2 item 1). Until that rate is set, only the committer's own passed call (R8.30(a)) can release a commitment.
5. **Wash bound:** with no swap the builder takes 0.9 `C` of a release, not 0.864 `C`, and fake volume still costs at least `C` (`Unb.commit_gain_le`, `Unb.commit_release_loses`); the margin is thinner, 1.0 against 0.95 with the platform's share (`tools/protocol.py check`). `bounty.deadline_range` is removed.

**Why a peer follows it:** as §80: the contract escrows, releases and splits; a client moves no money.

**Mixed versions:** as §80: commitments live in the new Settlement deployment; peers on the old one never see them.


## 80. Bounties are stakes: anyone posts, the poster verifies, no judge (owner, 2026-11-02; adopted; retires R8.13 to R8.25, R8.7's open fee, R9.5, R9.8, R9.9 and R10.8; supersedes §42.1 payout, §42.4, §49.1 items 6 to 8, §55.1 item 3)

The owner, 2 November 2026, on the bounty design. It replaces the first version above (capability bounties, PR #43) in full. This section records the decisions as given. The owner adopted the whole section the same evening (about 21:30 SGT): items C, E, F and H and the values below are decided (`bounty.*` status `launch`). The owner may revisit them once steefpls has read them. What the rewards reserve still does, or its removal, stays OPEN.

**A. A bounty is a stake** on a route that does not exist yet. Anyone holding UNB may post one, for an intent (for example "index facebook"). It is posted and held in UNB, in multiples of `bounty.minimum` (1,000 UNB). There is no posting fee and no deposit: the cost is the locked UNB itself. It never expires. No swap, no price feed (R0.6, R10.17). *(contract)*

**B. No judge, no reviewer, no network verification step.** The builder reports a route against the bounty. The poster verifies by using it: the stake releases only on the poster's own passed paid call to that route, which the contract reads from the claimed line (R8.26). Nobody else's calls count, so faking calls gains nothing. *(contract)*

**C. Release.** `bounty.builder_share` of the stake (0.5, decided; 0.2 was the other option) goes to the builder, filling its bond first. From that builder part, `bounty.burn` (5%) of the stake is burned and `bounty.platform` (5%) goes to the platform, so the builder nets 40% of the stake (decided: from the builder's part, not beside it). The rest stays staked on that route in the poster's name and earns like any route stake (`RouteStakes`, the route's pool, R6.24 to R6.29). It is ordinary stake, not a separate claim. *(contract)*

**D. Withdrawal.** A bounty is a stake, so withdrawing it waits the normal unstake period, `claims.unbond` (30 epochs). A release that falls due inside that window still pays. *(contract)*

**E. The silence burn (decided).** After a builder reports, the poster has `bounty.respond_window` (30 epochs, the same as the unstake delay `claims.unbond`) to verify, by its own passed paid call, or explicitly decline. Declining is free and recorded publicly. Not responding burns the whole bounty stake. Why: burning on any non-verify would let junk reports burn a poster's stake; burning only on silence stops posters stiffing builders while keeping their UNB. *(contract)*

**F. If the route later fails,** the remaining bounty stake moves to the next builder's route that the poster verifies. That next release is an ordinary release on what remains (decided): the next builder gets `bounty.builder_share` of the remaining stake, burn and platform come out of that part, and the rest stays staked on the new route in the poster's name (`Unb.bounty_rerelease_conserves`). *(contract)*

**G. Self-dealing bound.** A poster that builds and verifies its own bounty only moves its own UNB and loses the burn and platform shares, so it never profits. There is no reserve, match or top-up to drain (`Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`). *(contract)*

**H. Fraud by a verified builder (decided).** A poster's stake does not burn when a builder it verified is later convicted of fraud: the stake left on the route from a bounty is not backing that R6.31 takes, and the poster is not marked. The builder's bond and vesting bounty UNB are forfeited as usual. *(contract)*

**I. The founder posts bounties as an ordinary holder** (for example for the top ~10,000 sites from its own UNB). There is no protocol or reserve bounty pool and no special founder path. Disclosed in R11.13: the founder's wallet may hold bounty stakes across many routes on the same terms as anyone.

**Why a peer follows it.** Every rule that moves money is in the contract: the lock, the release on a claimed line signed by the poster, the split, the stake left on the route, the burn on silence. Nothing asks a client to judge. A builder gains by reporting a working route; a poster gains by calling the route it wanted. The weak point is that a poster can decline a working route for free (E); its declines are public, and builders read them before building.

**Mixed versions.** No bounty contract is deployed (R8.11 leaves the first deployment open), so no peer runs the old rule. The new rules ship in the deployment that brings bounties; old clients simply see no bounties.

**The reserve.** The rewards reserve (`allocation.reserve`, 10%) no longer pays bounties, rewards, matches or builders releases. Its remaining job is posting listing roots (R2.20); partner bonds were already retired (§73). What else it does, or its removal, is OPEN (owner). Indexer sponsorship seeds are not needed under bounty: OPEN, with the owner's note that bounties replace upfront sponsorship.

**As rules:** R8.1 to R8.6, R8.9 to R8.12 rewritten; R8.7 and R8.13 to R8.25 retired; R8.26 to R8.30 added. R9.5, R9.8, R9.9 and R10.8 retired; R1.8, R1.9, R9.3, R9.14, R9.27, R9.29, R10.9, R10.11, R11.3, R11.7, R11.9 and R11.13 amended. Parameters removed: `bounty.builder`, `bounty.match_max`, `bounty.match_daily`, `bounty.deposit`, `bounty.second_reviewers_by`, `bounty.phase1`, `bounty.phase1_reward`, `bounty.phase1_daily`, `allocation.builders_release`, `allocation.builders_after_phase1`. Added: `bounty.builder_share` (0.5) and `bounty.respond_window` (30 epochs), both `launch` since the owner's adoption; `bounty.burn`, `bounty.platform` and `bounty.minimum` moved to `launch`. R6.31 gains the carve-out of item H. `UnbEconomy.lean` §12 adds `bounty_only_silence_burns` (E) and `bounty_rerelease_conserves` (F). `formal/UnbEconomy.lean` §11 (the match) and the reserve-bounty and builders-part theorems of `UnbLaunch.lean` are history; §12 adds the bounty lemmas.


## 81. Domains without DNSSEC: HTTP witnesses (owner, 2026-11-01; adopted in core roadmap item 8, carried 2026-11-03)

The owner signed off core's roadmap item 8 on 1 November 2026, and core built it in `Domains.sol` (deployed with Settlement). Core's copy of the spec took the rules then; this section carries them here, where they were missing (drift found 3 November 2026).

1. **A domain without DNSSEC proves control by HTTP witnesses.** Bonded nodes fetch `https://<domain>/.well-known/unbrowse-escrow`, which names the wallet, and commit, then reveal, what they found. `domain.witnesses` (5) are drawn by the hash of a block `domain.seed_delay` (8) after the request; `domain.majority` (3) naming the wallet binds the domain. *(contract)*
2. **Deposits, not bonds, are at risk.** A witness posts an answer deposit (`domain.stake`, 10% of `bond.floor`) held by `Domains`; a requester posts `domain.deposit` (2%); a re-check costs `domain.recheck` (10%); each revealing witness is paid `domain.witness_fee` (0.2%). A re-check that overturns a binding takes the deposits of the witnesses who named the wallet, `fraud.reporter_share` to the challenger and the rest burned. No bond is touched, and a false attestation is no kind of provable fraud. *(contract)*
3. **A binding seasons.** For `domain.seasoning` (90 epochs) anyone may re-check it. An HTTP-proven owner may set a fee floor and delist at once, and an execute price or hosts only once seasoned. A DNSSEC proof overrides a binding at any time, and only DNSSEC releases the backlog accrued before the binding. *(contract)*
4. **`escrow.wait` stays open (§76.2 item 11).** The contracts take it at deployment; core deploys 14 epochs on the devnet and testnet. It also holds an HTTP binding's shares before they are paid. *(Superseded by §83: 14 epochs.)*

Why peers follow it: the contract holds the deposits and pays the witnesses, so a peer that skips witnessing only forgoes the fee, and a client can't release escrow any other way. Old clients see no new rule: they never request a binding, and the site share is paid wherever `Domains.payee` names.

**As rules:** R4.15 written (it was OPEN); R2.27 (b), R4.11, R4.14, R4.17, R6.15 and R10.11 amended; an informative note on versions added to §0. Parameters added: `domain.witnesses`, `majority`, `commit_window`, `reveal_window`, `stake`, `deposit`, `witness_fee`, `recheck`, `seasoning`, `seed_delay`, `max_probes`, `draw_history`, all `proposed` from 1 November 2026. `escrow.wait` keeps its value open.

## 82. Change notices and serving budgets (core, 2026-10-31; client defaults, carried 2026-11-03)

Core built two client mechanisms on 31 October 2026 (roadmap item 5 and the serving budgets) and stated them in its copy of the spec, which a later rebuild from this repo dropped. They are carried back here as client rules. Neither moves money.

1. **Change notices (R7.28).** A contributor's delist or reprice goes out on the site's gossip topic. A notice only makes a node read the chain again, so the chain stays the truth and a node that ignores notices is no less safe. *(client)*
2. **Serving budgets (R7.29).** Per-peer token buckets for listings, bodies and hash-table streams, one shared bucket for unadmitted peers, and serving slots ranked by what each peer paid, with one slot for a newcomer. Each node sets them for itself; they bind no other node. *(client)*

**As rules:** R7.28 and R7.29 added. Parameters added, `client`: `serving.listings_rate`, `serving.body_rate`, `serving.strangers_rate`, `serving.slots`, `serving.slot_wait`, `dht.query_rate`, with core's values.

## 83. The escrow wait is 14 epochs (owner, 2026-11-03; adopted; closes §76.2 item 11 and §81 item 4)

The owner decided on 3 November 2026 that `escrow.wait` is 14 epochs, the value Settlement and `Domains` already deploy with on the devnet and Arc testnet.

1. **A proven domain's escrow is released 14 epochs after its wallet is first proven,** and an HTTP binding's shares are held as long before they are paid. A later proof that names another wallet starts the wait again. *(contract)*

Why peers follow it: the wait is a constant of the deployed contracts, so no client chooses it, and `releaseEscrow` pays nothing earlier. No peer runs another value, since none was ever deployed.

**As rules:** R4.14 amended (its value is no longer OPEN). `escrow.wait` set to 14 epochs, `constant`. `escrow.unclaimed` (R4.16) stays open.

## 84. Bounty release by the poster's named call; reports that cannot spam; lines that count; credit that becomes final (owner, 2026-11-03; direction decided, rule details proposed; amends R8.4 to R8.6, R8.26, R8.28, R2.18, R3.14, R6.27, R6.34; adds R8.31 and R4.33)

*Numbered 84 because §81 (HTTP witnesses), §82 (change notices) and §83 (escrow wait) reached staging first, and PR #47 (bond stake only) became §85.*

A security audit of the contracts (`unbrowse-core` PR #148, `feat/bounty-bounties` at `51ae8ba`, 2 November 2026; report `audits/unbrowse-core-contracts-2026-11-02/REPORT.md`) found that the contracts follow §80 as written and that the flaws are in the rules: B-1 and B-2 (High), B-3, S-1 and D-3 (Medium), each with a passing proof of concept. The owner chose, about 00:05 SGT on 3 November 2026, to fix them in the rules. This section records the direction as given and the rule details that carry it out. The money split (item C of §80), the minimum, the respond window's length and the silence burn's existence are unchanged.

**A. The release is the poster's own named call (B-1).** Under §80 item B, any passed paid call by the poster to the reported entry released the stake. The proof named no intent and no consent, so a builder could report one useful entry against many intents for free, wait for one routine call, and release every stake; a decline did not stop it. The owner, 3 November 2026, replacing a first fix that added a separate approval signature: the release *is* the poster's own passed paid call, and that call's signed line names the bounty stake and the report it pays. Now:

1. a release needs one counting call (item D) by the poster to the reported entry, made in or after the epoch the report was filed, whose receipt line names that bounty stake and that report (a *named call*; the line gains a `bounty` field, R3.14);
2. the line is signed by the key that makes the call: the poster's wallet or any agent key it granted (R1.20). One key, one signed act, no separate approval step. The voucher's signature covers the line, so whoever claims it cannot add, change or strip the naming;
3. an ordinary paid call that names no bounty releases nothing, however many calls and to whatever entry;
4. a declined report can never be named: a line naming a declined or void report releases nothing and is paid as an ordinary call, and a decline is final (R8.31).

*(contract)* `Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`, `Unb.bounty_declined_never_released`.

**B. A reopened (builder, route) is never paid again on that stake (B-2).** Under §80 item F, a builder could take its own route dark, have the stake reopened, relist and be released again on its original report: 70% of the stake over three cycles in the audit's proof of concept, against 40% for one honest release. Now the reopen records the failed (builder, route) pair against the stake, the contract refuses to release that pair on that stake again, and every report filed before the reopen is void. The next release needs a new report and a new named call. *(contract)* `Unb.bounty_reopened_pair_never_repaid`, `Unb.bounty_prereopen_void`.

**C. Reports stay free and cannot spam (B-3).** Reports cost nothing, so N reports forced N separate declines per stake inside the window, one missed decline let anyone burn the whole stake, and a report filed in front of a withdrawal blocked it. Now:

1. reports stay free;
2. a builder holds at most one live report per bounty stake (`Unb.bounty_one_live_report`);
3. the poster MAY decline in one call every report filed on the stake up to the one it names, a batch decline (`Unb.bounty_batch_decline_clears`);
4. reports filed after the poster asked to withdraw neither block the withdrawal nor can trigger the silence burn (`Unb.bounty_late_report_never_burns`). The poster may still release them by a named call until the withdrawal completes.

*Does the silence burn still make sense?* Yes. Its job (§80 item E) is to stop a poster keeping its UNB by never answering. With the batch decline, answering costs one free call per stake per window however many reports arrive, from however many wallets, so spam cannot raise the cost of avoiding the burn; and a poster that wants out asks to withdraw, after which new reports cannot hold or burn the stake. What the burn reaches is narrower: only live reports filed before any withdrawal request. *(contract)*

**D. Only a line that carries the route fee counts (S-1).** A passed line with a zero or dust amount needed no deposit yet released bounty stakes, counted as a distinct payer for jurors and renewed route stake. Now a claimed passed line *counts* only if it pays at least the route fee, the fee the entry's signed listing sets for that payer, and at least `fees.smallest_unit` ($0.000001), so a zero-amount line never counts. The minimum a line must carry is therefore `max(route fee, $0.000001)`. Only counting lines release a bounty stake (A), count among a juror's distinct payers (R6.34) or serve or check a route so its stake keeps counting (R6.27). A line below the minimum is still claimed and paid as it says (R4.33). *(contract)* `Unb.bounty_dust_line_never_counts`, `Unb.bounty_zero_line_never_counts`.

**E. Credit becomes final (D-3).** R2.18 let anyone move an entry's credit at any time with `correctCredit` to an earlier root. Content identifiers are deterministic, so a squatter could pre-post a root for a guessed body and take a credited builder's entry, and its 55% contributor share, later; that also reopened bounty stakes as a moved route (the B-2 variant). Now a correction is accepted only within `listing.credit_final` epochs of the entry's first credit; after that the credit is final. The value is OPEN: the suggestion is 14 epochs, the claim vesting period `claims.vest`, so a correction can still reach every claim not yet vested. The contracts run fixing the audit had not picked a value when this was written; the parameter follows whatever it picks. *(contract)* `Unb.credit_final_after_window`.

**Why a peer follows it.** Every rule here moves money or must hold against a cheating peer, so all are contract rules: the named-call check, the bar on a reopened pair, the one-live-report check, the batch decline, the withdrawal carve-out, the counting minimum and the correction window. A poster gains by naming the routes it wanted in its own calls, since only then does its stake work as route stake; the server that claims a named line gains its fee, and cannot strip the naming without voiding the signature; a builder gains by reporting real routes to posters who want them.

**Mixed versions.** No bounty contract is deployed (R8.11), so no peer runs §80's release rule. These rules ship in the deployment that brings bounties. The `bounty` field of the line, the counting minimum and the credit window are part of Settlement and the listings contract, so they too ship in the next deployment, which peers move to by choice; until then the deployed rule stands.

**Open for the owner.**

1. `listing.credit_final`: 14 epochs suggested (item E).
2. Whether a release by an agent key is capped at that key's spending cap (R1.20). Risk: a stolen agent key can name a bounty stake for a colluding builder, which nets up to 40% of the stake (the poster loses half: 40% to the builder, 5% burned, 5% to the platform; the rest stays staked in its name). Mitigation today: the wallet revokes the key. The cap is in USDC and a release moves UNB, so a cap would need a UNB price or a separate UNB limit.
3. The audit's alternatives not taken: a report deposit (item C keeps reports free), a release deadline after the line (B-4, Low), and holding the contributor share after a credit change (D-3's other fix).
4. R10.11 lists the contract's constants; adding `listing.credit_final` there is a chapter 10 edit, left for steefpls.

**As rules:** R8.4, R8.5, R8.6, R8.26 and R8.28 amended; R8.31 added; R3.14 gains the `bounty` field; R4.33 added; R6.27 and R6.34 count only counting lines; R2.18 gains the correction window. Parameters: `listing.credit_final` added (open, candidate 14 epochs); `fees.smallest_unit` and `bounty.respond_window` gain citations. `formal/UnbEconomy.lean` §12a adds the theorems named above; `sim/bounty-2026-11-02` models each finding before and after.

## 85. The bond is stake only, from zero, with no global price (owner, 2026-11-02; decided; retires R6.4 to R6.7, R6.10 and R6.20; rewrites R6.8, R6.9, R6.24 and R10.11)

The owner, 2 November 2026, about 22:30 SGT: the bond is stake only, from zero. It supersedes the opening price and floor of §49.1 item 3, the join-rate rule of §33.2 and §48, the base price of §58, and the open re-sizing question of §51.3 (`bond.resize`). PR #44 (proposal/bond-proportional-2026-11-02) removed the opening price and floor but kept the join-rate rule; this section supersedes it.

1. **A wallet's bond is exactly the UNB it has staked on routes** (`RouteStakes`), own and delegated, stake still cooling included: `S_a = Σ_r σ_{a,r}`. It starts at 0. There is no bond price, opening price, floor, join price, base price or join-rate rule. *(contract)*
2. **It fills only as stake:** the builder's part of a released bounty stake, staked on the bounty's route (§80 item C); then `bond.withheld_share` (50%) of every USDC claim of a listing wallet, swapped through the pool and staked on the routes the claim's lines came from, in proportion to what each route's lines paid; then top-ups and delegation, which the wallet stakes on routes it names. Withholding has no target, so it applies to every claim. *(contract)*
3. **Stake earns that route's pool while active** (R6.27: the wallet served or checked the route within `route_pool.check_every`, 4 epochs). Unchanged.
4. **Fraud forfeits are unchanged:** only equivocation, a credential leak and a mislabelled skill (R6.15); the whole bond, delegated UNB and vesting claims; 25% of the fraudster's own bond to the first prover and the rest burned (R6.16).
5. **The unstake delay is unchanged:** `claims.unbond`, 30 epochs. Stake leaving a route cools for it, still part of the bond and still reachable by a fraud proof, then leaves the bond.
6. **Domain witnesses are weighed by stake (owner, 3 November 2026: price the domain deposits off a wallet's stake; rule details proposed).** §81 priced every HTTP-witness deposit as a share of `bond.floor`, which this section retires. Now: an enlisted witness is a wallet whose own stake counts (R6.27), drawn with a chance in proportion to that stake; its answer deposit is `domain.stake` (10%) of its own counted stake at the request; a re-check deposits `domain.recheck` (1) times the largest answer deposit the first witnesses still hold. The request deposit and the witness fee move to USDC, amounts OPEN, because anyone may request and may hold no stake, so a stake-based request deposit would be zero and requests free to spam. *Why the weighted draw:* with a uniform draw and no floor, wallets holding dust stake would be eligible and a majority of witnesses would cost nothing; weighed by stake, a majority costs a majority share of enlisted stake, and splitting it across wallets changes nothing. *(contract)* `Domains` changes: its draw becomes stake-weighted and its deposits read stake, not `bond.floor`; core has not built it.

**Sybil logic, in place of the price argument.** A fake identity has no stake. So it earns nothing from any route's pool, which pays counted stake pro rata; it backs no route; an equivocation by it takes no backer's stake, because backers lose at most `fraud.backing_cap` times the fraudster's own bond, which is zero; it has no juror vote; and splitting one wallet's stake across many identities earns no more from a pool (`UnbPool.zero_stake_earns_nothing`, `UnbPool.split_many_earns_no_more`, `UnbVerify.zero_bond_burns_no_backer`). Picks read no stake (R5.21), so more identities buy no traffic. What a fake identity can still take, exploration picks within the free-failure cap and an entry share on real paid use, it could take under the priced bond too, since listing has needed nothing up front since §38.3.

**Every place the floor or the price was used as a cost:**
- *Pricing a wave of new identities* (R6.4 to R6.6): retired; replaced by R6.37 above.
- *Withholding up to the base price* (R6.9, R6.10): withholding now applies to every claim, with no cap.
- *The juror test* (R6.34, "filled bond at least its base price for 90 epochs"): now own counted stake on some route, at no less than `fraud.juror_stake` in all, in every epoch of the last `fraud.juror_epochs`. `fraud.juror_stake` is OPEN (owner).
- *A moved identity* (R6.21): the new owner starts with no stake, instead of filling a bond at the current price.
- *The fraud forfeit, the reporter's share and the backing cap* (R6.16, R6.31, R6.32): unchanged; they already read the wallet's own bond, which is now its stake.
- *Capacity* (R6.12): unchanged; it never read stake or the price.
- *Delegation* (R6.30): any wallet with an identity may receive it; delegated UNB counts in the bond once staked on a route, and a fraud proof forfeits it staked or not.
- *Domain deposits* (R4.15, §81): priced off `bond.floor` and drawn uniformly; now item 6. *Listing limits:* no rule used the floor (listing is free, R2.15; listing pace is a client default, `sharing.*`).
- *Exposure while earning:* under the floor a wallet could not take its bond below its base price without leaving; now it can unstake at any time, so a wallet that keeps unstaking holds only its last 30 epochs of withheld earnings, cooling, at risk. Whether a listing wallet may take its stake below some amount while its entries are live is OPEN (owner, R6.24).

**Why a peer follows it.** Nothing here is a client choice: the bond, withholding, staking, pools and forfeits are all contract rules. A client gains nothing by skipping them because it can't. Picks, which are client rules, never read stake.

**Mixed versions.** The priced bond is in the contracts as built (unbrowse-core). Settlement is immutable (core #94), so the stake-only bond is a new deployment that peers move to by choice: a wallet on it pays nothing to join and keeps its earnings' withheld half as stake it can unstake. A deployment still running the price rule keeps it until its users move. No client rule changes, so old and new clients pick and serve alike on either deployment.

**As rules:** R6.4 to R6.7, R6.10 and R6.20 retired; R6.37 added; R4.15 amended (item 6: stake-weighted draw, deposits off stake or in USDC; `domain.stake` and `domain.recheck` redefined, `domain.deposit` and `domain.witness_fee` OPEN in USDC); R6.1 to R6.3, R6.8, R6.9, R6.11, R6.14, R6.16, R6.21, R6.23, R6.24, R6.30, R6.34, R6.35, R1.3, R1.29, R3.27, R8.10, R8.11, R8.30, R9.27, R10.11 and R10.16 amended. Parameters removed: `bond.open`, `bond.floor`, `bond.alpha`, `bond.max_daily_fall`, `bond.join_window`, `bond.min_mean_joins`, `bond.fraud_weight`, `bond.resize`. Added: `fraud.juror_stake` (OPEN). `UnbPool.lean` adds 8 theorems for the stake-only bond (435 across the adopted files); the bond-price theorems of `UnbLaunch.lean` and `UnbEconomy.lean`, the shortfall cap of withholding and the base price are history.

## 86. A node joins on its own wallet, with no sign-in; its key is a wallet with seed words (owner, 2026-11-03; adopted; supersedes §75.1 item 2 and the sign-in step of §75.1 item 1)

Testing two nodes on Arc testnet, the deck's node stayed local because no one had signed in on it. Asked why, the owner: "isnt it private key based for the arc wallet - we shouldnt need to sign in?" Offered two ways, linking the node to a wallet or letting a node join on its own root key, the owner chose the second: "2 - root key should be a arc key too right with seed and all?"

The node's root key already was an Arc wallet: a secp256k1 key whose address is the node's identity, which holds USDC and pays its gas. A sign-in only linked a second wallet to it.

1. **A node joins the network on its own wallet.** From its first run with the peer network on, which is the default, a node is on the network. It registers its ERC-8004 identity from its own wallet as it joins, grants its agents' capped keys, and lists the routes it learns by default after showing which (§72.1, R2.14a). Nobody signs in. Registering needs a few cents of USDC once (§76). Until the wallet holds them, the node says so and joins as soon as it does. *(client)*
2. **Local means the peer network off.** A node whose owner keeps the peer network off is local: it learns and calls the owner's routes, and nothing leaves the machine. A route learned while the node was local stays on it for good (R2.8). A node that was local under §75 because no one had signed in counts as joining when it first runs under this rule, so the routes it learned before stay local, as it promised them. *(client)*
3. **Linking a wallet is optional.** An owner may still link a wallet, through Privy or their own, by one signed message. A linked wallet receives withdrawals, and its deposit can pay for several nodes (§76.1 item 1.7). It doesn't change whether or when the node joins, or what it shares. *(client)*
4. **The root key has seed words.** A new node makes its root key from 12 BIP-39 words at the standard Ethereum path `m/44'/60'/0'/0/0`, so the same words open the same address in any wallet app. A node that already has a key keeps it, because a new key would be a new identity. Its 24 recovery words still bring the node back, and its key goes into a wallet app through an encrypted export. *(client)*

**Who follows it, and why.** These are client rules. Joining is how a node uses others' routes and earns from its own, so a peer gains by dropping a step that stood in its way. Nothing on chain changes: the identity, Settlement and the bond read the same, whichever wallet signs.

**Mixed versions.** An older node still waits for a sign-in before it joins, and a newer node joins without one. Both run the same peer protocol on the same contracts, so they find and pay each other as before. A link an older node made still loads in a newer one.

**As rules:** R1.35 rewritten; R1.13, R1.14, R1.20, R1.23, R2.8, R2.13 and R2.14a amended. Built in unbrowse-core (joining on the node's own wallet; seed words, core #189).

## 87. A witness that names the wrong wallet loses part of its deposit (proposed, 2026-11-03; amends R4.15 item 4)

**The gap.** Under §81 a witness lost its answer deposit only when a re-check overturned a binding it had named. A witness that skips the fetch and answers the wallet it was asked about is right whenever the request is honest, which is most of the time, and loses nothing when a request fails, since every answer deposit is then returned. If enough witnesses answer that way, a false request binds, and the re-check's fresh witnesses may answer the same way. The real owner can still override with DNSSEC at any time (R4.14), but a site without DNSSEC has no other defence.

**The rule (R4.15 item 4).** In any round, first or re-check, when `domain.majority` reveals name one wallet, that wallet is the *settled answer*. Each reveal naming a different wallet loses `domain.minority_loss` of its answer deposit, burned. A reveal that found no file loses nothing, and a witness that does not reveal loses nothing and is not paid. *(contract)*

**Why a lazy witness loses.** Answering the requested wallet without fetching is wrong exactly when the file names another wallet. Then the honest witnesses settle on that other wallet and the lazy one is in the minority. Such requests happen without anyone planning them: a mistyped wallet, a stale file, a site that moved, and every attempt to take a domain that isn't the requester's. Each is a free check on every witness drawn for it, and a witness cannot tell which requests they are.

**Deliberate checks (OPEN, owner).** Anyone may post a request for a domain it controls naming a wallet its file doesn't name. The request fails, its deposit burns, and the witnesses who didn't fetch lose. Nothing in the contract marks such a request, so witnesses can't tell it apart. Whether Unbrowse runs them at random, and at what rate, is a choice for the owner; its cost is the burned request deposits, in USDC (`domain.deposit`, OPEN).

**What a site owner can do with it.** A site controls its own file, so it can show different wallets to different witnesses and put an honest one in the minority. It gains nothing, since the loss is burned and not paid to anyone, and it pays its own request deposit. The honest witness loses at most `domain.minority_loss` of its deposit. That bound is why the share is a parameter and not the whole deposit: higher deters lazy answers more, and lets a griefing site cost an honest witness more. The value is OPEN.

**Why a peer follows it.** The contract holds the deposits, reads the reveals and burns the losses, so no client chooses whether it applies. A witness gains by fetching, since only a fetched answer is safe.

**Mixed versions.** `Domains` is built with this rule in unbrowse-core #197, not yet merged or deployed. It ships with the stake-weighted draw of §85 item 6 in the next `Domains` deployment, which peers move to by choice. The owner settled two points on 4 November 2026: when the settled answer is a wallet other than the one asked for, the reveals naming the asked-for wallet are the ones that lose (this is the case the rule exists for); and a witness fee of zero is refused, since the fee is the only pay for fetching. A witness is drawn and deposits by a pledge of at most its own counted stake (§85 item 6), which the owner accepted the same day.

**As rules:** R4.15 item 4 amended. Parameter added: `domain.minority_loss` (OPEN). `formal/UnbWitness.lean` (proposed, not in the adopted count) proves it for any loss share: `UnbWitness`'s `Unb.witness_off_settled_loses` (a reveal off the settled answer never keeps its whole deposit), `Unb.witness_on_settled_keeps`, `Unb.witness_no_file_keeps`, `Unb.witness_unsettled_keeps`, and `Unb.witness_loss_bounded` with `Unb.witness_loss_le_deposit` (whatever a site shows a witness, it loses at most that share).

## 88. The node reports, releases and answers bounties for its owner by default (owner, 2026-11-04; adopted, client; values proposed)

The owner, 4 November 2026, asked whether a builder must opt in to be paid a bounty or whether it happens on its own. Under §80 and §84 every step is a command the owner runs: the builder reports, the poster releases by a named call or declines, and a poster that forgets loses its stake to the silence burn. The owner adopted making those steps the node's defaults ("yes lets do that"). The contract is unchanged: these are client rules, each a call the node chooses to make.

1. **Reporting.** When the node lists a route, it reads the open bounty stakes whose intent names the route's site. Its driving agent judges whether the route does each intent, as it judges a route's answers (core #147), not the node by word matching. On a yes the node files the report, which is free. It does not report on an intent whose open stakes all belong to posters whose record is mostly declines: at least `bounty.skip_min_declines` declines, and declines at least `bounty.skip_decline_share` of the reports they answered, read from the public decline record. *(client)*
2. **Releasing on use.** When the owner's agent makes a passed paid call to an entry reported against one of the owner's open stakes, the node asks the agent whether the answer does the stake's intent. On a yes the node makes that call the named call and releases the stake once its line is claimed. On a no it declines that report. Using the route the owner asked for is what pays the builder. *(client)*
3. **Answering before the window ends.** When an unanswered report has `bounty.answer_lead` left of its window, the node tells its agent that the report owes an answer, so the agent can try the route. If neither a release nor a decline has happened by the window's last epoch, the node batch-declines the stake's unanswered reports. The owner's stake never burns because nobody answered. *(client)*
4. **The owner can switch it off.** One setting turns all three off; the commands of §80 stay. A node whose agent never judges reports nothing and releases nothing, and at the window's end only declines. *(client)*

**Why a peer follows it.** A builder loses nothing by reporting, since a report is free and posts nothing. A poster that releases keeps half its stake staked on a route its agent uses (R8.27); a poster that stays silent loses all of it (R8.28), and a batch decline costs one free call. The decline-record filter is the check §80 left to builders ("builders read its declines first"), now applied by their nodes for them.

**What it doesn't fix.** A poster can still decline a working route for free and use it from another wallet. No contract rule closes that without reopening §84's B-1: a "decline, then use, releases" rule would release a stake when a builder reports a generic route on the site that the poster rightly declines and later calls for something else. The filter in item 1 makes such a poster's later bounties go unreported.

**Mixed versions.** Nothing on chain changes, so old and new nodes post, report, release and decline against the same contract. An older node still needs its owner to run each command; its stakes burn on silence as before.

**As rules:** R8.32 to R8.35 added (client). Parameters added: `bounty.skip_min_declines`, `bounty.skip_decline_share`, `bounty.answer_lead` (client, values proposed). To build in unbrowse-core.

## 89. No delegation: UNB enters a bond only as the wallet's own stake (owner, 2026-11-04; decided; retires R6.30; amends R6.8, R6.16, R6.24, R6.26, R6.31 to R6.33, R1.9, R9.14, R9.24)

Asked how staking works, the owner described it as BitTorrent: pay for a route, leave part of what you earn staked on it, and earn from it only while you keep seeding it. That is already the shape of §71, §73 and §85. Asked which moving parts could go, each mechanism was made to name the failure it prevents. Delegation couldn't: it lets a holder without a node share a verifier's pool earnings, which is a way to grow, not a guard. It costs a second share ledger in `RouteStakes`, a commission `κ` with its own cooling, a rule that the reporter's share skips delegated UNB (R6.32), and a delegators' part at every collection and every forfeit. The owner: "remove delegation".

1. **Three ways into a bond.** UNB enters a wallet's bond only as its own stake on routes: the builder's part of a released bounty (R8.10), the withheld half of each claim (R6.9), and top-ups the wallet itself signs (R6.23). `S_a = Σ_r σ_{a,r}` holds no one else's UNB. *(contract)*
2. **A holder that wants pool earnings verifies.** It stakes on a route and checks it (R6.27), like anyone. A backer may still fund a wallet's top-up privately (R6.23); the contract records no backer and pays one nothing, as before. *(contract)*
3. **Fraud and marks are simpler.** A fraud proof forfeits the wallet's bond and unvested claims; the reporter's share is taken on that whole bond, since all of it is the fraudster's own (R6.16, R6.32). A marked wallet's pool earnings are burned when collected (R6.33). *(contract)*
4. **The reserve never stakes for anyone.** "Never delegates" becomes "never stakes or funds another wallet's stake" (R1.9, R9.14, R9.24). *(contract)*

**The economy in three rules**, as a contributor or a node owner such as a mining partner meets it:
1. A paid line splits between the worker that served it, the route's pool, the site and a burn. Of each $1 detail line, 55¢ is the contributor share: 38.5¢ to the entry that served, 16.5¢ to the route's pool (R4.1, R6.25).
2. Half of what a listing wallet claims stays staked on the routes that earned it (R6.9). Nobody posts anything up front.
3. Stake earns from a route's pool only while its wallet keeps serving or paying for that route, within 4 epochs (R6.27), and a fraud it checked through burns it (R6.31).

**Why a peer follows it.** These are contract rules, so no client chooses. A holder loses a passive path to pool earnings; it keeps every active one, and stake still follows work.

**Not changed.** Payers don't stake by default. Turning part of every payment into a payer's stake was weighed and set aside: most payers want data, pay in USDC and shouldn't end up holding a locked token they didn't ask for. A node that wants it turns on `agent.auto_stake` (R6.35), which §74.1 left at 0 because the budget is stake at risk.

**What it frees.** `RouteStakes` sits 18 bytes under EIP-170 (24,558 of 24,576, core #197); dropping the delegated-share ledger and the commission gives it room.

**Mixed versions.** Delegation is in the deployed `RouteStakes`. The next deployment leaves it out; peers move to it by choice. UNB delegated on the old deployment is undelegated there under its own cooling.

**As rules:** R6.30 retired; R6.8, R6.16, R6.24, R6.26, R6.31, R6.32, R6.33, R1.9, R9.14 and R9.24 amended; the `Delegator` role row and `κ_a` removed. `formal/UnbVerify.lean` keeps `deleg_split_conserves`, `delegators_within_part`, `delegators_no_entry_share`, `deleg_loss_le` and `share_on_delegated_pays` as history. To build in unbrowse-core.

## 90. Bounties ship in the first contract deployment, built as §84 says (owner, 2026-11-04; decided; settles R8.11's open item)

The contract in unbrowse-core was written to §80 and the audit's first fix. That version files a report against an intent, so it counts against every stake on it. The poster's release transaction carries the claimed line, or a separate signed approval does. §84 replaced both on 3 November: a report is filed against one bounty stake, and the release is the poster's own counting call whose signed line names the stake and the report. Shown the two, the owner chose the later one ("make it follow the later decided version") and settled R8.11's open question: bounties "should ship on first deployment".

1. **The contract follows §84.** Reports, batch declines, the silence burn and the withdrawal carve-out are per bounty stake (R8.4, R8.6, R8.28). A release takes effect when Settlement claims a counting line whose `bounty` field names the stake and the report (R3.14, R8.26). There is no separate approval signature. *(contract)*
2. **The first deployment includes the bounty contract.** Deploys include it by default, the devnet's included. *(contract)*
3. **The node's defaults follow.** §88's release on use becomes a named call: the owner's agent's yes puts the stake and report in that call's line before the voucher covering it is signed. *(client)*

**Why a peer follows it.** These are contract rules, so no client chooses. A poster gets a release with no second transaction, and a builder can report each stake on an intent on its own.

**Mixed versions.** No deployment carried bounties before this, so no peer ran the intent-wide report or the separate approval. Test networks redeployed before this section have no bounty contract. Their nodes see no bounties until they move to a deployment that has one.

**As rules:** R8.11's open item is removed. §80's and §84's mixed-versions notes ("no bounty contract is deployed") now describe the time before this section. To build in unbrowse-core.

## 91. No repeated check timer: one check from use or serving activates stake, and ongoing checks come from frequent and recent users (owner, 2026-11-04; decided; retires `route_pool.check_every`; amends R6.27, R6.29, R6.31, R6.35)

The owner, 4 November 2026: "we shouldnt need repeated checks just a check from active passive use as a side effect - update all docs and the codebase. it should just rely on other more frecent users that end up staking because it works to do constant checks".

**What was wrong with the 4-epoch check timer (`route_pool.check_every`).** Under §73 a wallet's stake on a route lapsed 4 epochs after its last check unless the wallet served another call or paid for a refresh fetch. That forced every staker's node to run a background loop paying for synthetic refresh fetches on routes its agent wasn't currently calling, which ate 35% of contributor fees at 200,000 calls a day in the model and required per-epoch lapse buckets (`lapsing`, `lapseAcc`) in `RoutePool.sol`. Worse, it solved a problem organic traffic already solves: when a route works, new and frequent ("frecent") users call it, see it pass in code, and stake on it (`R6.35`), so their ordinary paid calls continuously check the route as a side effect.

1. **One check from use or serving activates stake (`R6.27`).** A wallet's stake on route `r` counts in `Σ_r`, and earns from the next epoch close, once the wallet has verified `r`: either its live entry on `r` has served a claimed counting line (R4.33) paid by another identity, or the wallet has paid another identity's entry on `r` its listed price for a claimed passed line (a *check*, R6.29). Stake does not lapse on a clock (`route_pool.check_every` retired). It stops counting only when the wallet unstakes it (`unstakeFrom`), a fraud proof takes it (R6.16, R6.31), or the wallet's identity moves (R6.21). *(contract)*
2. **Ongoing checks come from frequent and recent users (`R6.35`).** Every paid call is checked in code by the caller (R3.17). With *Earn from routes I use* (`agent.auto_stake` > 0), a node weights its stake across the routes its agent uses by frecency (recent and frequent paid passed uses) and rebalances under R6.24 as usage shifts. Nodes never run scheduled refresh fetches. A route that stays in use is checked continuously by the stream of frequent and recent users whose agents call it and stake on it because it works. *(client)*
3. **Backing fraud (`R6.31`).** An equivocation proof (R6.15(a)) about an entry on route `r` reaches a wallet's stake on `r` (and stake still cooling from `r` at the fraud's epoch) if the wallet checked `r` through that entry at or before the fraud's epoch (`checkedAt[r][wallet][entry] ≤ F`). What it takes from backers in all stays capped at `fraud.backing_cap` times the fraudster's own forfeited bond. *(contract)*
4. **What it removes from the contract and the node.** `RoutePool.sol` drops `CHECK_EVERY`, `lapsing`, `lapseAcc`, `folded` and the two-run `Seen` window, keeping a single first-check epoch per `(route, wallet, entry)` and a single `checked` flag (or first-check epoch) per `(route, wallet)`. `unbrowse-node` drops the background refresh-check loop (`verify_pass`, `check_due`, `expected_take`, `window_delta`, `skipped`), keeping organic self-submission of unclaimed check lines (`self_submit`) and frecency-weighted rebalancing by use. *(contract, client)*

**Why a peer follows it.** Checking is now a zero-overhead side effect of using or serving a route, so stakers keep 100% of their pool earnings without spending fees on synthetic refresh calls. A wallet that stakes without ever using or serving the route still earns nothing (`UnbVerify.unchecked_earns_nothing`).

**Mixed versions.** `RouteStakes` and `RoutePool` on the next deployment drop the lapse buckets; peers move to it by choice. Nodes updated for §91 stop sending scheduled refresh fetches immediately, and on the current deployment their stake counts whenever their organic use or serving falls in the window.

**As rules:** `route_pool.check_every` retired; R6.27, R6.29, R6.31 and R6.35 amended. `formal/UnbVerify.lean` adds `countedOnceChecked`, `unchecked_earns_nothing` and `checked_counts_after_warmup`, keeping `lapsed_earns_nothing` and the window lemmas as history.

## 93. Early earned stake weighs more: the S-curve reward for primary indexers (owner, 2026-11-05; decided; values from the model; adds R6.38, amends R6.26; §92 is reserved for PR #86)

Ming Wu (Eden) wants to profit from being an early primary indexer. Steve's notes on the 21 October call record that the S-curve, first-mover incentive was never put to him. Asked to optimise for it, the model (papers PR #87, `calc/scurve.py`, V18) ran a route's paid use along a logistic S-curve. It searched three rules for when an early multiplier fades: by calendar, by stake on the route, and by the route's paid use. It applied each to three groups: all stakers, builders, and earned stake only. Every combination ran across 18 S-curve shapes and route sizes. The constraints: at least 95% of verifiers in the steep middle, a sniper no more than 5 points above pro rata, and nobody paid from later deposits. The owner adopted the result: "make the changes based on this".

1. **Each route counts its paid use.** The contract keeps `U_r`, the sum of the prices of the claimed counting lines (R4.33) on route `r`, in USDC's smallest unit. *(contract)*
2. **Earned stake gets an early weight, fixed when it is staked.** Earned stake is UNB the contract stakes for a wallet from the wallet's own work: the withheld part of its claim (R6.9), or the builder's part of a released bounty (R8.10).
   - Its weight is `ω = a · m(U_r) / B`, read at the moment it is staked.
   - `B` is 10,000 basis points, and `m(U) = B + (M − B) · h(U) / B` with `M` = 12 × `B`.
   - The fade halves every `H` = 693 USDC of the route's paid use, interpolated linearly in between: `h(U) = (B >> k) · (2H − ρ) / (2H)`, with `k = ⌊U / H⌋` and `ρ = U mod H`, and `h = 0` from `k` = 64. That is within 6% of `e^(−U/1,000 USDC)`, the curve the model chose.
   - Top-ups (R6.23) and the poster's stake left by a release (R8.27) weigh exactly their UNB. *(contract)*
3. **The pool pays weight, not stake.** R6.26 runs on counted weight `Ω_r` in place of counted stake `Σ_r`. Unstaking `x` of a stake `σ` removes `⌊ω · x / σ⌋` of its weight, so what stays keeps its average weight per UNB. A fraud proof sets both to zero. Everything else that reads stake keeps reading UNB, never weight: the bond, backing caps, the reporter's share, the juror test, the warm-up and counting of R6.27, and picks (R5.21). *(contract)*

**Why earned stake only.** The model's findings:
- **Open to all stakers,** an early multiplier pays a sniper who stakes at listing (+14 points of the pool).
- **Open to every builder,** it scores a little higher, but if any wallet may list the same route (PR #86 item 1), a sniper lists it too.
- **Earned stake** comes only from serving paid lines or from a released bounty, so it can't be bought.
- **A calendar clock** misses the flat start when adoption is slow (1.01× pro rata for the same multiplier over 180 days).
- **A larger multiplier or a slower fade** costs verifiers on steep curves.

**What it does (modelled, V18).** The primary indexer's pool earnings rise to 1.77× pro rata's at the median, and 1.22× in the worst of 18 shapes. Verifiers stay at 97% or more, and a sniper gains nothing. The pool is the smaller part of an early indexer's income, so its total rises about 1.11×. The rest of its S-curve payoff is:
- the entry share on paid use;
- staying the route clients keep picking (R5.17);
- withheld UNB bought while the token is cheap.

**Why a peer follows it.** It is a contract rule, so no client chooses it. It changes only how the pool divides between stakes. The line split, the entry share and picks are unchanged.

**Mixed versions.** Settlement is immutable (core #94), so the weight ships in the next `RouteStakes` and `RoutePool` deployment, which peers move to by choice. The deployed pool keeps paying stake pro rata until its users move. No client rule changes, so old and new clients pick and serve alike on either deployment.

**Open, unchanged.** Idle stake still counts under §91. The model ran the lapse of `UnbRecent.lean` alongside this rule, and earned-only weight is what keeps snipers out without it, but whether stake should lapse stays the owner's call.

**As rules:** R6.38 added; R6.26 amended. Parameters added: `route_pool.early_multiplier` (12) and `route_pool.early_halflife` (693 USDC), both launch values the pilot may tune. Proved in `formal/UnbPool.lean` (`early_mult_bounds`, `early_mult_antitone`, `early_flat_is_pro_rata`, `early_weight_split`, `topup_weight_is_stake`). Built in unbrowse-core.

## 97. The trade tax is the pool's own fee, not a charge on top (owner, 2026-11-05; decided; settles §68.4's first open item and D-fee3; amends R9.28, R9.28a; §94-§96 are reserved for PRs #90 and #91)

The owner, 5 November 2026, asked whether the 4% trade tax is the pool fee or on top of it: "pool's own fee".

1. **One 4% charge per trade.** The trade tax (`pool.trade_tax`, 4%, confirmed by the owner on 4 November) is the public pool's own fee (`pool.fee`, R9.28). Nothing is added on top of it, so a swap through the pool costs 4%, not 8%.
2. **It goes to Unbrowse.** The fee is paid to `pool.trade_tax_to` (Unbrowse), to fund the company (§68.4, 29 October). How the fee reaches Unbrowse is part of the pool's own terms: Unbrowse's own liquidity (`pool.own_lp`) and the launchpad's LP lock (`pool.seed_lock`) stay open.
3. **D-fee3 is settled.** The 24 October flat 3% of all UNB volume (Annex C.3) is replaced: the company's share of UNB volume is the pool's 4% fee, not a separate flat share. The rule against routing payments through UNB to earn it (spec §41.4) stands.
4. **Calculator.** `economy.trade_tax_mode` = `pool_fee` (DECIDED; `on_top` and `none` are kept only as comparison rows in V7). `fees.company_flat_fee` = 0: the old questions that add a flat fee on top of the pool fee (P5, Q7) now count the pool fee alone. H2 is history and keeps the 3% it was written with.

**As rules:** R9.28 and R9.28a amended; Annex C.3 and its open list updated; `pool.trade_tax` becomes a launch value whose calc twin is `fees.pool_fee`. The papers' "TBD: whether the trade tax is the pool fee or on top of it" is removed.

## 102. Nodes read the contracts they use; `unbrowse://` links (owner, 2026-11-06; decided; adds R7.30 to R7.33)

The owner, 6 November 2026, asked how we enforce conformity to the on-chain contracts, and whether Unbrowse can have `unbrowse://`: "lets do it".

**Conformity, in three layers.** Nobody can make a peer run a client rule. So:

1. **The contract holds what moves money.** A claim pays its lines' own payees whoever sends it, and a peer that deviates can't move money it doesn't own. *(contract)*
2. **A peer's word is checked against the chain.** A listing counts once its signature and root check (R2.15), and a body must hash to its content id (R7.19). Listings and vouchers sign under Settlement's domain, so one signed for another deployment fails. *(client)*
3. **A node reads the code it pays into.** New in this section, and the layer that was missing: the node took its network file's word for which contracts were real. *(client)*

**Reading the contracts (R7.30, R7.31).** The network file names Settlement. From that one address a node walks every contract the deployment is made of, as the chain names them, and refuses the deployment unless each holds the code of the client's own build and they name each other. Comparing code leaves out immutables and compiler metadata, so the node reads the immutables' values too: the right code can sit behind the wrong address. *(client)*

- **Why a peer follows it:** it protects that peer's own deposits, and a peer gains nothing by paying into a contract it can't verify.
- **Mixed versions:** the rule changes no message and no contract. A client without it keeps comparing the file's hash. A conforming deployment passes both, and a node that refuses runs on without Settlement.
- **What it can't see:** storage a modified constructor wrote, and the values a deploy chooses (the platform address, the open values). On mainnet UNB is the network's own token, held only to the pool's pair.

**Links (R7.32, R7.33).** `unbrowse://<site>` names a site's routes, and `unbrowse://<site>/<entry>` names one route. The entry comes from the body (R2.18), so a link keeps naming one body. Opening a link shows what it names and does nothing else. *(client)*

- **Why a peer follows it:** any page can fire a link at the machine, so a node that ran or paid on a link would hand its owner's money to any page.
- **Mixed versions:** a client that doesn't know the scheme doesn't open the link. No peer has to agree to anything, and nothing crosses the network that didn't already.

**Built:** core #238 (reading the contracts) and core #239 (links; Mac registers the scheme, Linux and Windows take a link as an argument).

**As rules:** R7.30 to R7.33 added in `protocol/spec/07-serving.md`. No number changes, and no paper states this, so the papers stay as they are.

## 103. Kept routes are served; only cards ask, and only past a limit (owner, 2026-11-06; decided; amends R1.31, R7.21; adds R1.36, R7.34; the card limit's mechanism is proposed)

The owner, 6 November 2026: "nodes should keep a route and serve by default", and "approval is for cards only", after "its only if it takes more than expected that we ask for approval".

**Keepers serve the listing (R7.21, R7.34).** A node kept a route's body and seeded it (R7.18), but a listing was served only by its contributor or by a node with holding on (§6), which is off by default. The network simulation (core #260) showed the result: with the contributor offline, a node that never fetched the route found nothing, by link or by search, even after a claim and with keepers online. So "you earn while your laptop is asleep" was true only if someone had turned holding on.

A node that fetched and keeps a route now serves its signed listing and announces the site, by default. It serves one only with the body on disk and the listing standing, and stops on a delist. A light node serves none. *(client)*

- **Why a peer follows it:** the serving share pays it for the bodies it serves (R7.6), and it costs a listing already on disk. A seeker checks every listing itself (R2.15), so a keeper can't change one or make one up.
- **Mixed versions:** a client without this doesn't serve kept listings, and reads them as it reads any other. Nothing changes on the wire or in a contract. Measured: a build without it found a route from newer keepers with the contributor offline.
- **What it can't do:** a route nobody has fetched still depends on its contributor.

**Only cards ask (R1.31, R1.36).** USDC fees never ask (§70): a fee over the owner's maximum is refused. A card is the one payment the node asks about, and it asks only for what is more than expected. *(client)*

*Proposed, core #265, for the owner's review:* the owner sets a limit on a card and a site, a payment and a day. An agent states what a payment costs, and on a page the amount must be on the page. Within the limit nothing waits, and past it, or with no amount stated, the owner is asked and told why. With no limit set, every payment asks. Setting a limit waits on the owner's yes.

- **What it can't do:** the node can't see what a checkout charges, so a limit goes by the agent's word. A compromised key with a limit set could charge more than it states on that site.
- **Why a peer follows it:** it is the owner's own card and limit, and no other peer is involved.
- **Mixed versions:** none: nothing leaves the node.

**Built:** core #263 (keepers) and core #265 (card limits, open).

**As rules:** R1.31 and R7.21 amended, R1.36 and R7.34 added. No number changes.

## 104. A walk carries the site's session the node keeps (owner, 2026-11-07; decided; adds R1.37)

The owner, 7 November 2026, asked whether a node's walk for `unbrowse_do` should use the session the agent signed in with while browsing that site: "Reuse the browse session".

**What was wrong.** A session cookie dies with the browser that got it. An agent that signed in by browsing and closed its tab left the node's browser closed, so the next walk launched a new browser on the site's profile, signed out. The node still held the session in the site's jar, and the routes it called with no browser worked from it. Bank's write check 3 found it: the demo bank's overview, walked signed out, showed its hidden error, and the route learned from it read "An internal error has occurred" on every call. Core #480 stops such a page being kept; this lets the walk see the page as the agent did.

**The rule (R1.37).** The walk's browser starts with the cookies of the site's jar, each set where the site set it, and none of the tokens the site's routes send in headers. A try of a page's own controls still runs in a profile with no account, since its clicks could change what an account holds. With signed-in calls off, a walk starts with nothing. What a walk learns names the session and never carries a value of it (R2.2): a cookie is kept in a route as a name, and its value stays in the jar.

- **Why a peer follows it:** its own agent's walk learns the page the agent asked about, instead of handing it back for browsing.
- **Mixed versions:** a client without it walks signed out, and hands such a page to hands (core #480). Nothing changes on the wire or in a contract.
- **What it can't do:** a site that ties its session to one browser (a device check, a bound token) still walks signed out.

**Built:** core #488.

**As rules:** R1.37 added. No number changes.

## 105. Only the wallet's own key signs listings; the free-failure cap counts claimed lines (owner, 2026-11-08; decided; reverses §76.2 item 1; amends R2.14, R4.20, R4.21)

The owner decided two unbrowse-core issues, and both are built and merged there.

**Only the wallet's own key signs listings (core issue #184, core #405).** The owner: "owner key only". Under §76.2 item 1 a key the wallet granted could sign listings for the wallet's identity, and a fraud it signed was the wallet's. So a stolen payment key could sign two listings of one version, forfeit the wallet's whole bond and collect the reporter's share: far more than the cap R1.20 promises. Now only the wallet's own key signs a listing and counts as evidence of fraud. A granted payment or agent key only pays, up to its cap. *(contract)*

- **What it costs:** nodes under one wallet no longer list and earn under its identity through granted keys. Each node lists and earns under its own wallet (R1.13), and paying from the owner's deposit is unchanged.
- **Why a peer follows it:** the contract refuses a listing or a fraud proof signed by a granted key, and a node's listing check refuses one too.
- **Mixed versions:** it is a new deployment. On the old one a granted key's listings still verify; on the new one they don't.

**The free-failure cap counts claimed lines (core issue #180, core #509).** R4.21 read the cap from the `lines` and `passedLines` the payer's vouchers carry, which the payer signs and the chain can't check, so a voucher of nothing saying a billion lines bought free failures.

1. `n` is the paid lines claimed: passed lines that paid at least their contributor's fee. It counts only the window's epochs whose claims have closed, all but the voucher's epoch and the one before, so a failed line costs the same whenever it is claimed. An honest payer's free failures lag its paid lines by two epochs, and a fresh payer has only the floor's 5 until then. *(contract)*
2. `f` is the higher of the signed failed count and the failed lines claimed. *(contract)*
3. A free failed line is recorded and pays nobody, instead of reverting. So a server can claim a failure the payer's counts left out, and it counts once shown. A free failure pays the server nothing, so it claims one only to show it. *(contract, client)*

- **What it can't do:** a failure whose line the payer never sends to a server can't be claimed, so it can't be shown.
- **A server's own guard (core #508, issue #181, node only):** a server serves a payer only while its deposit covers what it has signed and owes that server, and claims at once when it doesn't.

**Built:** core #405, #508 and #509.

**As rules:** R2.14, R4.20 and R4.21 amended; R4.25's note follows. No number changes. R1.28 already counts epochs in blocks; Arc testnet's 170,000 blocks an epoch (core #475, issue #199) is a deployment's measurement, not a parameter.

## 106. A sign-up grant of 0.10 USDC, and one wallet per account (owner, 2026-11-16; decided; replaces §76 item 1's "no faucet"; amends R1.13, R1.35 and R9.16's note; adds R1.38 to R1.41; ticket UNB-159)

The owner, 16 Nov 2026: "rewards users 0.1$ usdc for free calls if signed up. make sure its privy or their wallet generated no both". Asked whether the reward should be real USDC or call credit, given that fake sign-ups could drain it, he chose real USDC and accepted that risk.

§76 removed the faucet because a payer already held USDC on Arc before its first write and the sponsor saved about $0.03 (friction audit, 31 Oct 2026). Both findings still hold for a node-only user. They do not hold for a person who signs up on the site with an email: that person holds no USDC, so the first paid fetch cannot start. The grant closes that gap, and nothing else in §76 comes back.

1. **One wallet per account.** An account is a verified email on Unbrowse's sign-in. It is bound to exactly one wallet, either the embedded wallet behind the email or Google login (Privy) or the wallet its node derived, never both. Binding a second is refused, and the refusal names the wallet already bound. The protocol keeps no accounts (R1.12); this rule binds the sign-in service, and a node that never signs in is untouched. *(client)*
2. **A grant of 0.10 USDC.** Once Privy has verified the email, the service pays the account's wallet 0.10 USDC on Arc. It is real USDC, the owner's choice over call credit, and the wallet may spend it on paid fetches or withdraw it. *(client)*
3. **Once per verified email and once per wallet.** The service keeps one ledger row per canonical email hash and per wallet address, with the payout's transaction hash. A second sign-up with the same email or the same wallet receives nothing and is told why. *(client)*
4. **A flag that starts off, and a daily cap the owner sets.** The grant is off until the owner turns it on. It pays nothing while the daily cap is not set, and nothing more on a day once the cap is spent. The cap counts every USDC the payout spends, gas included. *(client)*
5. **Funded by the owner, outside the protocol.** The treasury is a wallet Unbrowse holds and the owner funds. The rewards reserve (R1.9, R9.16) does not fund it, it is not UNB, and no contract path carries it. The treasury's key lives only in the sign-in service's secret store. The gas sponsor, the relayer and the faucet worker stay retired. *(client)*

**The most a fake-sign-up farm can drain.** A farm that controls any number of emails and wallets gets at most one grant per email and wallet, and at most the daily cap in a day, so its drain is the cap, whatever it does. Once-per-email and once-per-wallet stop an honest repeat and the cheapest tricks (a `+tag`, Gmail dots); they do not stop a farm with its own domain. The grant fails the economy checks that reward verified paid use rather than a sign-up (token-economy-design C4, C5), and it is accepted as a capped acquisition cost on that footing. The treasury's balance bounds the total.

**Why a peer follows it.** Nothing is asked of a peer. The grant is a service of the site: no contract reads it and no rank or fee depends on it; the protocol treats a granted wallet like any other (R1.13).

**Mixed versions.** An older site build has no grant and no wallet check. A newer one adds both. Nodes and contracts read the same either way.

**Open.** The daily cap (the owner sets it; `signup_grant.daily_cap` is not set). Whether an external wallet may be the one wallet (written as no, for now). Whether a sign-up past the cap waits for a later day (written as yes, oldest first) or lapses. Counsel's view on giving USDC to sign-ups.

**As rules:** R1.13 and R1.35 amended; R1.38 to R1.41 added; R9.16's note says the reserve still pays no onboarding. New parameters `signup_grant.amount` and `signup_grant.daily_cap`. §76 item 1 is amended by this section; its audit and the rest of §76 stand.
