---
name: unbrowse-writing
description: Mandatory rules and learned corrections for writing Unbrowse X articles, papers, and product docs. Load before drafting or editing any X article, paper, or landing/docs copy in unbrowse-papers or unbrowse-landing.
---

# Unbrowse Writing & Protocol Framing Corrections

Every rule below comes directly from owner corrections. Read this before writing or editing any Unbrowse article, paper, or documentation page.

## 0. The current design is route coins (10 Nov 2026); older sections describe the bond design

On 9 November 2026 Lewis kept route coins as the only contract design ("remove everything about all other contract designs except for the coin based one from the papers - clear them lets rewrite it all", graph `decide.route-coins-only`), and on 10 November he had the papers rewritten from the design graph (`~/work/unbrowse-graph-split`, the source of truth). Sections 3, 5, 7, 8 and 12 below describe the earlier bond, route-pool and fraud-proof design. They are kept as the record of the corrections, marked *pre-route-coin*; never write their mechanics as current. The current design, each point a graph node:

- The lister sets its price; a payer pays a body once, in USDC, and calls it free after (`R3.30`, `R3.12`). Never write a set price.
- A passed fee splits route / website / burn by `fees.contributor`, `fees.website`, `fees.burn`; the server and the platform get nothing (`decide.one-part-to-stake`).
- Each entry (one body, named by its hash) has its own coin on a curve against UNB (`coin.per-entry`, `coin.curve`). A coin launches only with a buy, the lister's or a bounty's (`coin.launch`).
- A fetch pays the stake before it in USDC (staked, checked coins' part of the fixed supply), and the rest buys the coin for the payer and stakes it (`coin.fetch-pays`, `coin.fetch-buys`, `coin.fetch-stakes`). No lister cut: a lister earns as a staker.
- Rank is `S = √(Q·M)`: `Q` the last-out value of counted stake, `M` the coin's fixed supply at a time-weighted price; no identity weight, no clock (`rank.score`). Stake counts once its holder has checked the entry, until it asks to unstake; a node unstakes on its own failed call (`rank.counted-stake`, `coin.unstake-on-fail`). Never write that failed calls are reported or pull stake out by themselves: no failed line reaches the chain. Clients pick in proportion to rank (`rank.pick`).
- A broken route loses rank as its users' calls fail; a fix is a new body with its own coin and overtakes it by natural selection (`route.replace`).
- Bounties are limit orders in UNB, released by the poster's confirmation or by use (`coin.bounty-limit`, `coin.bounty-by-use`). Stakers choose their exit delay (`rank.exit-delay`).
- There is no bond, no withholding, no route pool, no fraud court, no server bond, no execute price and no skill (`bond.none`, `fraud.none`, `decide.no-server-bond`, `execute.none`, `skills.none`).
- State the accepted costs plainly: rank can be bought by locking capital; a far larger copy of a working route can out-earn backing the original (backing wins up to about three times the lister's stake, copying far above it); a silent holder keeps a broken route ranked.
- Modelled numbers come from the Quint spec README ("The design of 10 November"), labelled as modelled with coarse sizes. Before quoting a model figure, check that the model runs the same fee split and rules as the graph (correction of 10 Nov 2026: the model ran 55/30/5/5/5 while the graph had moved to 65/30/5/0/0; the cross-check caught it, and the papers had to drop caveats once the model was rerun).

## 1. Read the entire `unbrowse-papers` before writing public copy

Before writing an X article or summary about how Unbrowse works or how nodes earn, read all four core documents so you do not miss the point of the protocol:
- `papers/abstract.md` (*Unbrowse in one page*)
- `papers/whitepaper.md` (*On Indexing the Entire Internet's APIs for Agents*)
- `papers/economy.md` (*Paying for the Map: The UNB Economy*)
- `papers/selection.md` (*Keeping the Map True: Rank, Checks and Serving*)

## 2. Get the causal hook right (why you install Unbrowse first, and why you sell second)

Never write that a plain browser agent is "mapping the web for free", and never write that other agents "need" your recipe to access a site.

- **Without Unbrowse installed:** An agent does not map the web or learn APIs at all. It spends ~12 seconds and `~$0.126` of model compute launching Chrome, waiting for JavaScript, and triggering the site's internal API, then throws away the knowledge of how to access that data.
- **With Unbrowse installed (value for yourself first):** Your agent captures the website's internal API and keeps that recipe for **itself** so its own next call takes **67ms** (`$0` in model compute) with no browser.
- **Why sell it (value for other agents second):** Once your agent figures out how to pull data from a website for itself, any other agent visiting that site **could use** that same recipe to skip the browser and save compute (they don't *need* it because they could still browse on their own, but buying the shortcut for pennies in USDC is 100x faster and cheaper than burning `$0.126` in Chrome). So while your agent is already browsing, why not sell what it learned?

## 3. Replicate the viral Feb 4 article blueprint

*(Pre-route-coin design: the bond, withholding, route and verifier pools, delegation, fraud forfeits, skills and execute prices named here were dropped on 10 November 2026. Kept as the record of the correction; see section 0 for what is current.)*

When writing an X article for Unbrowse, follow the structural pattern that worked on the Feb 4 viral post (*Unbrowse: 100x Faster Than Browser Automation*):

1. **3-sentence opening hook:** State the expensive work the browser agent already does, what gets thrown away without Unbrowse, and the two-part payoff with Unbrowse (67ms for yourself + sell the recipe to save compute for other agents).
2. **Concrete line-by-line receipt on one real site (e.g., Polymarket):**
   - Show the exact step-by-step cost without Unbrowse (`Launch Chrome: 5s`, `Load page: 3s`, `Wait for JS: 2s`, `Scrape: 2s` -> `12s` and `$0.126` per agent, `$126.00` burned across 1,000 agents) vs. learning `GET /api/markets/election` once with Unbrowse (`67ms` for you, sold to the next 999 agents).
3. **"It's Not Just Reading" (`GET` / `POST` / multi-step workflow skills):**
   - Show that every web action is an API call and introduce the four income streams (`38.5%–60%` USDC on routes, `16.5%` USDC verifier pool on routes your agent checks as a side effect of use, `90%` USDC on workflow skills, `40% + 50%` UNB on judge-free missing-site bounties) and BitTorrent-style seeding (so you earn your `55%` route share even while your laptop is asleep, while `30%` goes to the website's escrow).
4. **"The Numbers" comparison table:**
   - Contrast *For Your Own Agent* vs. *Selling It to Other Agents* (`0 UNB` upfront bond, `0 gas` to list, automatic 12-word wallet with no sign-in, `$0 gas` payer backstop claims).
5. **"The Bigger Picture" 4-step absurdity list:**
   - 1. Launch Chrome (500MB+ RAM) -> 2. Render JSON into HTML -> 3. Burn `$0.126` scraping HTML back into text -> 4. Throw away how it got the data so every agent burns the same compute again.
6. **Open Source close:** `npm install -g unbrowse`, repo links at the very end.

## 4. Cut unnecessary details ruthlessly

- **Never repeat in prose what a diagram right below already shows.** Let the 4 diagrams (`01-loop.png`, `02-four-ways.png`, `03-gas-and-bond.png`, `04-rules.png`) carry the tables and breakdowns.
- **Strip internal spec jargon from public articles:** Do not dump `Kademlia DHT`, `BIP-39 m/44'/60'/0'/0/0`, `Listings.showAndClaim`, `ERC-8004`, `RouteStakes`, `ρ = 25%`, `θ̂`, `Dawid–Skene`, or Lean theorem identifiers (`Unb.wash_never_free`) into an X article when plain English says the same thing in half the words.
- **No em dashes (`—`):** Always check `grep -n '—'` before building. Replace every em dash with a colon, comma, or period.
- **Keep X articles under ~950 words** so every paragraph earns its space without losing hooks or key numbers.

## 5. Verify code vs. spec on gas, payments, and contracts

*(Pre-route-coin design: the bond, withholding, route and verifier pools, delegation, fraud forfeits, skills and execute prices named here were dropped on 10 November 2026. Kept as the record of the correction; see section 0 for what is current.)*

- **Hot path is 100% off-chain (`$0` gas):** Running the node, learning routes, calling websites, fetching recipes with signed vouchers, and listing routes (`0 gas` off-chain leaf posted in an hourly Merkle root by the reserve poster; revealed on first claim via `showAndClaim`).
- **No relayer and no pay-on-fetch (Spec §79):** Both are retired. Every writer pays its own writes in USDC on Arc; `burnBatch` repays its caller's gas plus `fees.batch_margin` (`10%`).
- **Node key gas:** Only needed for one-time `ERC-8004` registration (`~$0.02`) and vested USDC withdrawals (`~$0.0023`, batched with the payout transfer in `withdraw_vested_to`). Payer backstop claims (`§76.2`) ensure gasless earners still get paid at `$0` gas.
- **Document all payment points and contracts together:** Whenever auditing docs or `~/unbrowse-landing`, include route fees (`55/30/5/5/5` + `70/30` entry/pool), skill calls (`90/5/5`), website execute prices (`90/5/5`), verifier checks (as a side effect of use), UNB bounty stakes (`40%` net to builder bond + `5%` burn + `5%` platform + `50%` poster stake), and both Unbrowse's own contracts and Arc-native contracts.

## 6. Write for readers who are new to Unbrowse (ground before you lean)

Most readers on X have never heard of Unbrowse and have not read the whitepapers:
- **Explain what Unbrowse is in the first 2–3 sentences:** Every website already has a hidden API (the JSON requests its own pages send to its server). Unbrowse is an open-source tool that watches your agent browse a site once, captures that hidden API call, and saves it as a direct `67ms` shortcut (a **route**) so your agent never needs Chrome for that task again.
- **Share only what is enough for a newcomer:** Both the prose and the diagram cards must use plain, self-explanatory words (`logins stay local`, `$0 upfront`, `peers seed the file`, `website gets 30%`). Never put unexplained internal terms (`entry`, `RouteStakes`, `Merkle root`, `showAndClaim`, `backstop claim`, `equivocation`, `{{vault}}`, `Unb.wash_never_free`) in public copy or diagram labels.

## 7. Use visuals to explain mechanisms, and say "fraud" instead of "paying yourself"

*(Pre-route-coin design: the bond, withholding, route and verifier pools, delegation, fraud forfeits, skills and execute prices named here were dropped on 10 November 2026. Kept as the record of the correction; see section 0 for what is current.)*

- **Visuals over prose walls:** Whenever a section introduces a pipeline (how Unbrowse captures an API), a fee split (`55 / 30 / 5 / 5 / 5` + offline BitTorrent seeding), an earning breakdown, or a penalty ladder, draw a dedicated visual diagram (with proportional bars, step flows, or ladders) and keep the surrounding prose to 2–3 short sentences.
- **Say "fraud" instead of "paying yourself":** Frame bad-faith behavior as **fraud** (`recipe fraud` for conflicting recipes/leaked keys/disguised skills, and `fake-volume fraud` for faking calls to game rank, which loses 40% on every dollar).

## 8. Explain bonding, staking, and security as one simple 4-step chain (Part 2 pattern)

*(Pre-route-coin design: the bond, withholding, route and verifier pools, delegation, fraud forfeits, skills and execute prices named here were dropped on 10 November 2026. Kept as the record of the correction; see section 0 for what is current.)*

When explaining how strangers trust a route and how UNB bonding/staking works, use the simple 4-step structure from *How strangers keep a shared map of the web honest* (`notes/x-article-2026-11-01-part-2/`):
1. **Start at `$0` (bond fills from earnings):** No tokens to buy upfront and `$0` gas to list; your refundable UNB bond fills automatically from half of your route payouts and from UNB bounties (and UNB is used because a dollar issuer can freeze balances and nobody can print UNB).
2. **Every call is a check in code:** The buyer's own client checks status, host, data shape, and result, signing pass or fail. Pass rate alone ranks routes; stake never buys traffic.
3. **Verifiers earn by checking (the 30% pool):** Your bond is staked on routes. Checking a route at least once as a side effect of use earns a proportional share of its 30% verifier pool (`16.5%` of the fee). Turn on *Earn from routes I use* and your agent's normal calls are the checks.
4. **Honest bugs cost `$0`; provable fraud forfeits the bond:** Website changes and offline laptops leave your bond untouched; only provable fraud (two conflicting recipes, a leaked credential, or a skill calling a website) forfeits the bond (25% to the prover, rest burned) and backers' stake on that route, while fake-volume fraud loses 40% on every dollar.

## 9. Highlight that buying/using a learned route means you don't even need a VM to run a browser

Normally, an agent that interacts with websites needs a heavy VM or container just to run a browser (Chrome + display + RAM). Once a route is learned on Unbrowse, calling it is a plain HTTP request, so agents using learned routes don't even need a browser VM at all (and selling your route lets other agents skip spinning up a browser VM too).

## 10. Use the launch film style (`cinetic` / `unbrowse-launch-film`) for animations, never box diagrams

When generating an animation of how Unbrowse or the network works, never draw a box-and-arrows diagram. Always use the `cinetic` / `unbrowse-launch-film` architecture:
- **Stage & tokens:** `1920×1080` on Night `#04060E`, rounded upper product viewport (`VIEW = { x: 64, y: 44, w: 1792, h: 788, r: 18 }`, Surface `#0A0E1A`, hairline `#232B44`), `Funnel Display Variable` + `Geist Mono Variable`, Paper `#F4F6FB`, Field `#7AA2FF`, and Unbrowse Blue `#1F5EFF` as the single accent (no neon lime `#CCFF00`, no eyebrow/kicker pills).
- **Camera & story device:** Frame real product UI inside the viewport with a 2D camera (`poseAt` on `E.cam` with log-space scale `lmix`), outline the kept route with the `#1F5EFF` `RouteMark` across match cuts, place 1–4 word fragment chains at `COPY_TOP = 900` with `#1F5EFF -> #F4F6FB` recency accent, and close on the U-magnet `ActEnd` lockup (`Unbrowse` + `npm install -g unbrowse`).

## 11. Balance animations and static stills in X articles (don't animate everything)

- **Animate where motion is the point (1–2 clips per article):** Use `cinetic` launch-video animations (`.mp4` + `.gif`) for time-based workflows or races (e.g., `01-how-it-works.{mp4,gif}` showing the terminal command -> Live walk -> `Kept as a route` capture, and `02-loop.{mp4,gif}` showing the split-screen race of 1,000 browser VMs vs. 999 direct HTTP calls). Never repeat the same video twice.
- **Use static 2× retina `cinetic`-styled `.png` stills where scanning at a glance is the point:** Keep fee splits (`03-split.png`), bonding/verifier rules (`04-bond-and-stake.png`), and mistakes-vs-fraud ledgers (`05-penalties.png`) as crisp static `.png` frames on the `#04060E` Night stage so readers can read and bookmark them immediately without waiting for a video loop.
- *Note:* the stills named are from the November 3 article. The bond, verifier and fraud mechanics they draw were dropped on 10 November 2026; the format rule stands.

## 12. Never drop own-UNB staking (`stakeOn`) or re-introduce repeated check timers (§§85, 89, 90)

*(Pre-route-coin design: the bond, withholding, route and verifier pools, delegation, fraud forfeits, skills and execute prices named here were dropped on 10 November 2026. Kept as the record of the correction; see section 0 for what is current.)*

- **Why I got it wrong before:**
  1. **Repeated 4-day checks vs. recipe caching (`R3.12`, `§91`):** I copied the old `route_pool.check_every = 4 epochs` rule mechanically without noticing that it contradicted recipe caching (`R3.12`): once a node fetches a route recipe, it caches it locally and calls the website at `$0` forever after, so forcing the same staker to pay for synthetic "refresh checks" every 4 days made no sense. Under Spec §91, **a user checks a route once as a side effect of using or serving it**, and **constant checking over time comes from other frequent and recent ("frecent") users** who call the route, see that it works, and end up staking on it.
  2. **Staking your own UNB (`R6.23`, `R6.24`, `§§85, 89`):** When summarizing "Nobody posts anything upfront", I wrote as if a bond *only* fills from 50% of claims, dropping the fact that **any wallet can also stake its own UNB directly (`stakeOn`)** on routes it builds or uses (and in `unbrowse-node`, `free_bond` must include `UNB.balanceOf(me)` because under §85 `b.filled == b.bond`). Always state both: you can start at `$0` (from 50% of claims and bounties) **or** stake your own UNB directly.

## 13. Servers can't cheat: never put a bond on serving (R2.4, R7.19)

- **What I got wrong (7 Nov 2026):** in the stake-routes plan I proposed that servers bond their own UNB to 1.5 months of the fees they serve, and modelled it (V31), because the security KPI (a cheater's own bond over a month of fees) was thin. Lewis: "why do they need to bond to serve? they can just copy and serve for fun to strengthen the network".
- **Why it was wrong:** an entry is named by its body's hash (R2.4), and the client checks every served body against that hash and drops a server that doesn't match (R7.19, R7.20). A seeder can serve a recipe but can't change it. Fraud (R6.15: two conflicting statements signed by one key, or a published body with a credential) belongs to the recipe's signer, not to whoever seeds the bytes.
- **Rule:** before adding a bond, a gate or a check to a role, name the fraud that role can actually commit under the spec. If the content is hash-checked by the client, the role needs no bond. Anyone who has paid for a recipe may seed it (R7.18). And don't treat a KPI number (security ratio) as a goal on its own: check which attack it stands for.
- *Note:* the fraud proofs this section names (R6.15) were dropped on 10 November 2026 (`fraud.none`), and the server's fee share is now zero (`decide.one-part-to-stake`): a server earns only through its own stake. The rule stands.

## 14. Stakers unstake; they don't "leave routes" (7 Nov 2026)

- **Why I got it wrong:** In the stake-routes plan I wrote "stake leaving a route", "leave before a known break" and listed "stake that knows a break is coming" as an open problem. Lewis: "why are there leave routes? you should unstake". A route is a staking pool, and the only action is `unstake`. Unstaking from a route you expect to die is the plan working, not a gap to fix.
- **Rule:** Say "unstake" (or "unstakes from the route"), never "leave a route" or "flee". Don't list a staker's rational unstake as an attack or an open point.

## 15. Credentials never reach a recipe; don't write leaks as a residual risk (8 Nov 2026)

- **Why I got it wrong:** When fraud proofs were removed, I wrote that "a credential leaked in a recipe can no longer be taken down on chain; the node's leak check is the only guard". Lewis: "a credential sohuld never be leaked". The protection is prevention by construction in the node, and it never depended on the court:
  - secrets are vault-filled inputs, and a recipe with a value for one is refused;
  - unsourced values that read as credentials are refused before listing;
  - session values come from each caller's jar;
  - fetchers never run, keep, seed or pay for a flagged recipe.
- **Rule:** Describe credential safety as what the node guarantees ("a recipe can't carry a credential"), not as a leak that a later penalty or takedown catches. Check `recipe.rs` and `leak.rs` before writing about it.

## 16. Routes aren't repaired; a better route replaces them (8 Nov 2026)

- **What I got wrong:** the stake-routes plan kept §96's repair machinery: a "repair slice" of [50%] of each route's pool income set aside for "its own repairs", repair bounties (`postRepair`), break reports with a prover's share, and pools keyed on the route identity so "stake carries through a repair". I asked Lewis whether a repair bounty's fund should take the 5% burn and platform cuts. Lewis: "theres no repairing - no such thing. just another person route that doest he same thing but better".
- **Why it was wrong:** a route that breaks or falls behind is just a route that stops passing. Nodes then miss on that site, walk the page and pledge to its bounty (§80), and someone lists a new route that does the job better. It wins on pass rate, and stakers unstake from the old one and stake on the new one. Nothing is "fixed in place", so there is no repair to fund, prove or release. With miss pledges, the repair slice also adds no coverage (V37 rerun, 200 draws: m120 92.1% without it vs 92.0% with 50%), and taking it out raises UNB.
- **Rule:** never write "repair", "repair bounty", "repair slice", "fix the route" or "stake carries through a repair". Write that a new route replaces it, built through the site's ordinary bounty. Competing routes for one site are separate routes with separate stake.
- *Note:* since 10 November 2026 a new route wins on rank, not pass rate, and each body has its own coin (`route.replace`, `rank.score`, `coin.per-entry`); bounties are limit orders (`coin.bounty-limit`). The rule stands.

## 17. Saturation, copies and delisting are not the holes I said (10 Nov 2026)

- **What I got wrong**, in one reply about the route-coin design:
  1. "Saturation kills rank": I said a fully adopted route has no recent payouts, so its rank goes to zero and success zeroes it.
  2. "Copies are the steady state": I said a copy needs one payer to outrank a saturated original, so every coin is eventually replaced by a copy of itself.
  3. "A lister can strand holders by delisting": I repeated `open.delist-staked` as an unprotected power over other holders.
- **Lewis, on each:** "theres always gonna be new users tho"; "copying is for people clonining but theyll usually have less attention and score"; "no need to delist - if user delists someone else will host it peer to peer anyway".
- **Why I was wrong:**
  1. The network grows, so payouts are a flow, not a finite pool. Rank tracks new adoption and that keeps arriving. A route decays only if its site stops needing it, which is the design's own definition of a dead route.
  2. A copy starts with no stake, no market cap, no payers and no identity weight, so it cannot outrank an original that still has users. Copying is a low-attention, low-score activity, not a treadmill. I had assumed the original ranks zero, which is the saturation error again.
  3. Listings only accumulate and anyone who paid may seed the body (R2.16, R7.18). "Delisting" removes one listing, not the route or its coin; other nodes keep serving what they hold. A lister therefore has no power over holders to begin with.
- **Rule:** do not write that adoption saturates into a rank collapse, that copies displace originals, or that delisting strands holders. Treat payouts as a continuing flow, a copy as a weaker newcomer that must earn its rank, and delisting as a listing-level act that cannot remove a body from a peer-to-peer network. If a claim needs a finite pool of users or a delist power to hold, it does not hold.

## 18. Write tastefully with intention, nuance, and causal "why", never like an internal spec dump (11 Nov 2026)

- **What I got wrong (10–11 Nov 2026):** When rewriting `papers/`, `protocol/`, `arxiv/`, and `docs/` from `unbrowse-graph`, I produced clipped, mechanical prose that read like a database dump rather than thoughtful human writing:
  1. I pasted raw internal chat quotes with typos (`"keep this clean. just only tsaked holders get it"`, `"a credential sohuld never be leaked"`, `"doest he same thing"`) directly into public whitepapers.
  2. I stuffed internal graph node IDs (`(`coin.fetch-pays`, `decide.one-part-to-stake`)`), internal GitHub handles (`steefpls`), and internal PR numbers (`core draft PR #540`) into the middle of prose paragraphs.
  3. I wrote staccato, context-free rule summaries (`The server is paid 0% and the platform 0%`, `loses 14`, `Nothing else enters`) that stated formulas before explaining the problem, the economic intuition, or the human motivation.
  Lewis: "rewrite everything tastefully so its understandable with intentnion and nuance without reading autistically ... make sure it reads well and easily for people understand why".
- **Why it was wrong:** Readers of papers and docs were not in the design sessions. When a paper dumps internal IDs, raw chat transcripts, `0%` mail-merge artefacts, and unscaled model integers without motivating *why* each rule exists, it obscures the insight of the protocol and reads robotically.
- **Rules:**
  1. **Always motivate "why" before "what":** Open every section and mechanism with the concrete problem it solves, why simpler or earlier approaches (raters, timers, slashable bonds, in-place repairs, identity weights) fail, and the intuition behind the chosen rule before giving formulas or edge cases.
  2. **Never paste raw chat quotes, typos, internal handles, or internal PR numbers into papers or docs:** Turn founder decisions into clear, reasoned prose. Internal `decided` quotes belong in `unbrowse-graph`, never in published papers.
  3. **Keep body prose free of inline node-ID clutter:** `protocol/spec/*.md` carries bold node IDs (`**R4.1**`, `**coin.fetch-pays**`) on every normative rule. In `papers/*.md`, `arxiv/`, `docs/`, and `README.md`, write uninterrupted English prose and put graph/spec node mappings cleanly in a dedicated appendix table or reference note.
  4. **State trade-offs with nuance and scale model numbers for the reader:** Explain *why* each accepted cost is the flip side of a deliberate benefit (for example, a modified copy and a genuine replacement are indistinguishable on chain, so allowing permissionless fixes also allows well-capitalised copies). In body prose, express coarse Quint simulation outcomes as clear proportions or economic effects rather than bare model integers ("loses 14"), keeping raw unit tables in appendices.
  5. **Write connected, natural prose (`writing-shape` + `stop-slop`):** Ground every concept before leaning on it, vary sentence length naturally instead of chopping ideas into telegraphic fragments, never render `0%` fee rows as awkward prose ("paid 0%"), and keep zero em dashes (`—`) and zero AI contrast clichés ("not X, it's Y").

## 19. A site is a story, and audit the facts before restyling them (Lewis, 6 Nov 2026)

- **What was wrong:** I planned to run the launch film's plates on the website, then to present the site as a manual of parts. Lewis: "dont use this film use the same concept and coding style", then "update any outdated information and make it tell a story".
- **Rule:** carry a style across surfaces by its concept and code, never its content. Each surface gets new pictures for its own job.
- **Rule:** a site tells one story. Every chapter is trouble, what was done, what it costs, and the next trouble, which is also how the whitepaper is built.
- **Rule:** before rewriting public copy, audit every claim against adopted spec sections, `params.toml` and the shipped product. Checking a package exists is not checking what it installs: `npm install -g unbrowse` is the hosted client, and the node isn't public. Label it.
- **Owner calls, 6 Nov 2026:** 1000× only as "up to 1000×" with its reasoning beside it (it is unmeasured); the npm line stays, labelled; the trade tax is named at 4% as the pool's own fee (§97).

## 19. Public words for the economy: plain first, crypto term once in brackets (16 Nov 2026)

- **What Lewis asked (16 Nov 2026):** public pages and docs must stop using coin terminology on readers who do not know crypto, while staying recognisable to crypto readers. The mechanism and the code do not change; only the words a reader sees.
- **Why:** a developer who meets "route coins, staking, epochs, burns, bonding curve" on the Earn, Token or Docs pages reads a crypto scheme before reading the product, and does not install. The plain words describe the same economy in terms people already know: a stake in something you use, earnings in dollars, a price curve, a daily settlement.
- **Rules:**
  1. Use the word map in `plain-words.md` beside this file (landing copy: `docs/PLAIN_WORDS.md`). Core swaps: route coin -> **stake in the route** (route stake, stake units); holder/staker -> **stakeholder**; stake/unstake (verb) -> **lock/unlock**; exit delay -> **notice period**; bonding curve -> **price curve**; coin launch -> **the route's stake opens**; epoch -> **day / daily settlement**; market cap -> **market value**; counted stake (Q) -> **working stake**; burn -> **destroyed**; snipe tax -> **early-buyer fee**; limit-order bounty -> **bounty, a standing offer**; gas -> **network fee**; on chain -> **recorded on Arc**; voucher -> **signed receipt**.
  2. On a page's first use of a mechanism, add the crypto term once in brackets: "a stake in the route (its route coin)". After that, the plain word only.
  3. No investment words, ever: shares, dividend, invest, returns, yield, profit, APY. UNB is not an investment.
  4. "token" meaning a model's tokens is plain English and stays. Commands, contract names, code identifiers, `protocol/spec/` and `protocol/params.toml` keep their names; describe them in plain words around them.
  5. Tell the flywheel as a co-op: paying for a route that works makes you one of its stakeholders, stakeholders earn when the next agent pays, a broken route loses its rank and its earnings until a fix opens a fresh stake.
  6. Check before shipping: in unbrowse-landing, `node scripts/check-plain-words.mjs [paths]` prints `PLAIN_WORDS_OK` when every crypto term on a public page sits in brackets.
