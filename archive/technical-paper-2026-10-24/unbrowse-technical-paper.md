# Unbrowse: A Peer-to-Peer Map of the Web's First-Party APIs for Software Agents

Lewis Tham · Unbrowse · lewis@unbrowse.ai
Technical paper, draft 1, 24 October 2026. For researchers in the decentralised, semantic and agentic web.

> **Status of this draft.** Written from whitepaper Draft 49 (2026-10-21), spec `notes/unb-spec.md` §27–§30, `sim/RESULTS.md`, and the Lean 4 files `formal/UnbEconomy.lean` (committed, d9a5f5b), `formal/knobs/Knobs.lean` and `formal/UnbSettlement.lean` (both uncommitted working-tree files on 2026-10-24). Three parameter changes decided on 2026-10-22 (settlement in USDC, pledge of three months of earnings, 25% holdback) are not yet in any spec draft; they are marked **[post-D49]**. Everything marked **TODO** needs evidence or a decision before circulation.

---

## Abstract

A purely peer-to-peer map of websites' first-party APIs would let any software agent call any website in one request, without the website publishing an agent interface and without a company in the middle that sees every call. Every modern website is already a client of its own backend: the requests its pages make are an API. Learning one of these *routes* is expensive and calling it again is cheap, so the value lies in shared knowledge of which routes exist and still work. That knowledge decays as sites change, and nobody is paid to keep it true. We describe a protocol in which agents' own nodes learn routes while they work, list them in an append-only registry, and compete for each call on observed quality first and price second. Callers pay only for uses that passed a mechanical check, from a deposit, by signed running receipts that each payee redeems directly; 60% goes to the route's contributor, 30% to an escrow claimable by the website the route calls, and 10% to the nodes that stored and served it. Contributors post a refundable pledge sized to their recent earnings; it is a pass/fail eligibility bar that never enters ranking or payout, and it is forfeited only for fraud a contract can check. We prove in Lean 4, for all prices and all claim sequences, that claims never exceed what passed and was signed for, that the split conserves value to the smallest unit, that self-dealing on a site one does not own loses at least the site's share, that in the contest's lexicographic core stake cannot change which route wins, and, as a stated limit, that self-dealing is free to a party owning the route, the site and its holders. Route reuse is 3.6× faster than browser automation on a 94-domain benchmark, and 42 of 100 fresh sites replayed without a browser. The market's behaviour is simulated, not measured, and we report where the simulation shows the design failing.

---

## 1. Introduction

Software agents mostly reach websites the way people do. A model drives a browser, waits for scripts, reads the rendered page and clicks. On WebArena, a GPT-4 agent completed 14.41% of 812 realistic tasks against 78.24% for humans [Zhou et al. 2024]. The work an agent does to find its way through a site is discarded when the task ends, so the next agent repeats it.

Underneath the page there is usually something better. When a person presses *search*, the page sends a request to the site's own backend and receives structured data. These first-party requests are what an agent needs. Song et al. showed that when a site's APIs are available, API-calling agents outperform browsing agents on WebArena and a hybrid agent reaches 38.9%, 24.0 points above browsing alone [Song et al. 2025]. Their agents had APIs because WebArena's self-hosted applications publish them. Most websites do not.

**Published agent interfaces are rare.** On 1 October 2026 we probed the Tranco top 1,000 domains with GET-only HTTPS requests. Of 726 reachable domains, 37 (5.1%) ran their own MCP server, 9 (1.2%) exposed WebMCP, 6 (0.8%) served an OpenAPI description at a well-known path, and 46 (6.3%) declared any machine interface at all; 96 (13.2%) published `llms.txt`, which describes content rather than callable operations. **TODO:** the probe script and data were kept in `/tmp/readiness/` and are gone; re-run and commit them before citing these figures. The semantic web's agent scenario [Berners-Lee, Hendler, Lassila 2001] assumed that sites would publish machine-readable semantics. Twenty-five years later the largest sites mostly have not; the vision's own authors now argue the destination stands but the path "requires some rerouting" [Hogan, Lassila, Hendler 2026]. The agent-protocol wave (MCP, A2A, ANP, WebMCP [Ehtesham et al. 2025]) repeats the assumption that the site, or a vendor on its behalf, will run a server.

**The interfaces exist; the map does not.** An agent that knows a site's internal route can skip the browser. On a 94-domain benchmark, calling a previously learned route took a mean of 950 ms against 3,404 ms for browser automation on the same tasks, 3.6× faster on the mean and 5.4× on the median [Tham et al. 2026]. The obstacle is not discovery, which any browser agent already performs, but *maintenance*: schemas drift, fields are renamed, endpoints start answering 200 with the wrong body. A route known to be fresh benefits every caller, whoever paid to check it, so freshness is under-supplied [Samuelson 1954], and when a route rots the party who mapped it loses nothing while every caller does.

One way to keep the map is a company that learns routes and makes calls for customers. We run such a service; its limits are structural. It sees every request and response, must hold users' credentials to reach anything behind a sign-in, calls from datacenter addresses that sites distrust, and covers only the domains its budget reaches. A map one company owns can be withdrawn by that company.

**This paper** describes the alternative: a registry in which knowledge of a route is shared while the call stays with the user, and in which the routes that work win, judged by the agents that pay for them. Our contributions:

1. A definition of a *route* as a content-addressed recipe for a first-party request, identified by what it returns (§3), and a learning procedure that publishes the recipe but never the session (§3.2).
2. A six-step protocol (list, find, buy, rate, get paid, lose reputation) in which each step copies a market mechanism people already trust (§4–§8), with no validators, juries or re-execution.
3. A pass/fail pledge sized to recent earnings, proved never to affect ranking or payout (§8).
4. Machine-checked proofs, in Lean 4, of the settlement and incentive arithmetic for every value of every input, including the limits of what they protect (§9, Appendix A).
5. Simulations of selection, rating attacks and network growth that report where the design fails (§9.4, §10), and measurements of the reference implementation (§10).

We separate throughout what runs today (**Live**), what exists as tested code (**Built**) and what is specified only (**Design**).

## 2. Model and notation

**Parties.** *Nodes*, *websites* and a *Settlement contract*. Every agent runs a node: the command-line client or SDK it uses, holding its owner's keys, logins and browser. Contributor, holder, skill author, relay and indexer are roles a node plays under one identity. A website is a domain whose first-party API a route calls; it need not know the protocol exists. The Settlement contract holds deposits and pledges and pays claims; it has no owner and no admin key. Unbrowse writes code and is not a party.

**Trust assumptions.** (i) Signatures and hashes are secure. (ii) The settlement chain provides ordering and liveness; censorship resistance is the chain's (§12). (iii) A caller's client is *not* trusted by payees: it may mark working calls failed (§9.3). (iv) A route body cannot be kept secret once fetched; the protocol prices copying, it does not prevent it. (v) Any party may create many identities.

**Conventions.** Amounts are natural numbers in the settlement asset's smallest unit (for USDC, 10⁻⁶ dollars). Shares are basis points and round down, as contracts do. An *epoch* is 24 hours, used only for timing. $H$ is a collision-resistant hash.

**Definitions** (the whitepaper's Annex A numbering in brackets):

- **D1 Route entry [A1].** $e = (d, m, u, \theta, a, v, h, j)$: domain, HTTP method, endpoint template, parameter schema, session type (none, cookie or bearer; never the secret), version, hash of the encrypted body, contributor.
- **D2 Route identity [A2].** $\mathrm{id}(e) = H(d \,\|\, m \,\|\, u \,\|\, \sigma)$, where $\sigma$ is the response shape (field names and types). Entries with the same identity compete for the same calls.
- **D3 Receipt line.** $\ell = (\mathit{id}, e, \mathit{kind}, a, \mathit{payees}, \mathit{passed})$ with amount $a$ and a boolean set by the caller's mechanical check.
- **D4 Voucher.** An EIP-712 signature by an agent key over (payer, agent, epoch, cumulative amount, Merkle root of receipt lines).
- **D5 Split [A16].** $c(p) = \lfloor 0.6p \rfloor$, $s(p) = \lfloor 0.3p \rfloor$, $h(p) = p - c(p) - s(p)$.
- **D6 Reputation [A5].** $\rho_r = \dfrac{\sum_{k \in K_r} w(j_k)\,\delta^{t-t_k}\,o_k}{\sum_{k \in K_r} w(j_k)\,\delta^{t-t_k}}$, $w(j) = g(\mathrm{age}_j, \mathrm{spend}_j, \mathrm{spread}_j)$, over rated paid uses and failed lines $K_r$, rating $o_k \in [0,1]$ (0 for a failed line), decay $\delta<1$, and a payer weight $g$ increasing in the payer's age, spend and number of distinct routes and sites paid; $g = 0$ for a payer with no record.
- **D7 Ranking energy [A9].** $E(x,r) = -w_1\,\mathrm{sim}(x,d_r) - w_2\,\mathrm{fit}(x,\sigma_r) - w_3\,\rho_r\varphi_r + \lambda p_r + w_4\,\mathrm{gap}(d_r,\sigma_r) - w_5\log(1+n_r) + w_6\ell_r$. Stake does not appear.
- **D8 Pledge [A18].** $P_{\mathrm{list}}(e) = \max(F, k\,E_W(e))$, with $E_W(e)$ the contributor's claims from $e$ over the last $W$ epochs valued at each epoch's price, floor $F$, multiplier $k$.
- **D9 Holdback.** For a claim $a$ on an entry whose backing $S_e$ is below $P$: withheld $w = \min(\lfloor s\,a \rfloor, P - S_e)$, paid $a - w$.

Parameters, their sources and their status are in Appendix B.

## 3. Routes

### 3.1 What a route is

A route maps an intent to a first-party endpoint. It describes how to make a call; it is not a copy of any response. The registry entry (D1) is public. The body, encrypted and held off-chain, carries what the call needs beyond the mapping: header recipes, the response schema and extraction rules.

Identity follows *what a route returns*, not how it is asked (D2). Calls to the same endpoint that return the same shape are one route, whatever their parameters. Nobody owns a route: anyone may publish an entry for it. An entry is named by the hash of its normalised body, so an exact copy has the same name and is credited to whoever committed it first; a newcomer earns only by doing better.

A route is a dependency graph, not a single request. The node traces every value a call sends to its source: an earlier response, a cookie, a user input, a generated timestamp, or a computation the page runs itself. A value computed in the page's JavaScript or WebAssembly is stored as a derivation naming the site's own script by URL and content hash, so the node recomputes it at call time and the route stays plain HTTP. (Responses, cookies, inputs and generated values: **Live** in the hosted learner. Recomputing page computations: **Design**.)

### 3.2 Learning without leaking

Routes are learned on the contributor's own node while its agent uses a browser. Before anything is published the node removes cookies, tokens and authorisation headers, replaces concrete values with schema types, turns account-specific identifiers into parameters, and discards response bodies; it then re-verifies the route in a clean, cookieless context with an input that was neither recorded nor probed. A route learned behind a sign-in is shared like any other, because what is published is the recipe, never the session; another user calls it under their own sign-in, from their own machine. (**Live** in the hosted service for every public route.)

### 3.3 Why the agent is not disguised

The client runs a site's own scripts unmodified, under the user's own session, and never forges what a real browser would report. Contributors' clients respect `robots.txt` and rate-limit per domain, and a verified site owner can delist its routes (§7.3). We return to whether this is sufficient in §12.

## 4. The registry

The registry is an append-only log of signed entries, kept as events of the Settlement contract. Publication is commit-then-reveal: a contributor commits $H(h \,\|\, \mathit{salt})$ and reveals later; the earliest valid commit of a given content decides credit, which prevents front-running. The contract keeps a running hash over the log, updated with every reveal, so any copy of the log up to a block can be checked against the hash at that block, as Certificate Transparency checks logs against signed tree heads [Laurie et al. 2013].

A reveal carries the entry's description and response shape, so the whole *searchable* registry is in the chain's logs and an index node cannot serve a stale or missing description. Only encrypted bodies stay off-chain. The registry grows with the number of distinct routes on the web, not with agents or calls: at an assumed 500 bytes per entry, a million entries is about 500 MB. Only entries backed by a locked pledge (§8) are *live*, and clients consider only live entries.

**Holders.** Nodes choose which routes to hold. A route version's decryption key is split 3-of-5 among the five pledged holders closest to $H(\mathit{id} \,\|\, v)$ in a Kademlia-style space [Maymounkov, Mazières 2002]; they also store the body, so a client computes whom to contact from chain data. Holders release key shares against a voucher covering the fee. A client fetches from the three fastest holders plus a hedged fourth.

## 5. Calling and checking

An agent with an intent checks its local cache, then searches the registry (free), ranks candidates (§6), fetches the top entry's body and key shares, signs a voucher line for the detail fee, decrypts, caches, and calls the website directly from the user's machine. The response never leaves that machine.

**The mechanical check.** The caller's client checks each call: did it succeed, return the shape the route promised, and return something non-empty? A status of 200 is not success. The client signs the result into the receipt line as *passed* or *failed* (D3). **A passed line can be claimed; a failed line cannot.** This decides payment, and nothing else does. Ratings never decide payment: if they did, callers could rate everything poorly and get details for free.

**Fallback.** If a call fails its check, the client tries the next-best entry for the same intent, then the next, and drives the browser only when none works; it pays only for the attempt that passed. When no entry works, the node learns the route while the agent browses and publishes it: a miss becomes a route.

**Outcomes that take time.** A state-changing route (a booking, an order) names a read-back route; after a delay the client runs it and folds the result into the rating. There is no refund after the fact: the mechanical check decided payment.

**Why an agent would pay.** Nothing obliges it. Let $c_b$ be the cost of browser discovery, $f$ the fee and $q$ the probability that every candidate fails. Paying is rational only when $f < (1-q)\,c_b$ [A10]. Summed over calls, the network cannot earn more than it saves the agents that use it (`revenue_below_savings`, Appendix A).

## 6. Selection: a contest on quality, then price

Every entry for a route competes for every call. Nobody is assigned to maintain a route; when a site changes, entries that relied on the old behaviour fail, their reputation drops at once, callers fall back, and any agent that meets the change leaves a new entry behind. Competition for each call pays for freshness, the good that usage fees alone under-supply.

**Ranking.** Recall merges BM25 and embedding search over descriptions and response field names by reciprocal rank fusion; the client then picks the lowest-energy candidate within the agent's budget (D7), with a small share of picks reserved for entries without a record, allocated by their contributor's reputation so a better newcomer can overtake an incumbent. A *gap* term penalises descriptions that claim fields the response shape lacks, so stuffing a self-written description worsens its rank. Embeddings are recomputed by every index from the on-chain text with a pinned open model; contributors never supply them. The ranking function is versioned, so two clients with the same registry and intent rank alike.

**The contest abstraction.** For proofs we reduce D7 to its lexicographic core: entry $a$ beats $b$ iff $a$'s pass rate is higher, or equal at a lower price. Stake enters only as an eligibility predicate.

> **Proposition 1 (quality first; stake never ranks).** For any entrants: a strictly higher pass rate wins at any price (`quality_first`); no price undercut beats a strictly better pass rate (`price_cannot_beat_quality`); price breaks exact ties (`price_breaks_ties`); and for any two fields of entrants that differ only in stake, with each entrant's eligibility unchanged, the winner has the same pass rate and price (`pick_ignores_stake`). — `formal/knobs/Knobs.lean` lines 253, 257, 263, 307; proof of the last by structural induction through `pick_key` (line 292).

The full energy D7 has unvalidated weights; Proposition 1 covers only the lexicographic rule. **TODO:** prove stake-independence for D7 itself (trivial, since stake is not an argument) and, more usefully, a robustness bound on how far a fraction of false failure reports can move $\rho$.

## 7. Settlement

### 7.1 Vouchers and direct claims

A payer deposits into the Settlement contract and authorises each agent key with an on-chain cap and expiry. The agent key signs a running voucher (D4) whose Merkle leaves are receipt lines. Nothing goes on-chain per call. There are no epochs to post: each payee claims directly by submitting a line, its Merkle proof and the voucher signature; the contract checks signature, cap, expiry and proof, pays the line from the payer's deposit and marks it spent. Claims can be batched through a relayer. Withdrawals from a deposit wait two epochs, so a payer cannot leave ahead of what it signed. This is a one-way payment channel [Poon, Dryja 2016] with card-style settlement: the buyer signs, the merchant presents the slip, the bank pays.

> **Proposition 2 (no over-payment).** For every list of receipt lines and every sequence of claims, in any order, with repeats and nonexistent indexes: total paid ≤ the sum of lines that passed and were signed (`claims_bounded`); a failed line is never paid (`failed_lines_pay_nothing`). Across running vouchers, including conflicting ones signed by the same payer, payees together never receive more than the deposit (`claims_within_deposit`), a line id once paid is never paid again from any voucher (`spent_line_pays_nothing`, `spent_forever`), and when the deposit covers what was signed as passed every payee is paid in full (`covered_lines_paid_in_full`). — `formal/UnbEconomy.lean` lines 140, 145, 192, 199, 220, 235.

Proposition 2's last clause needs live agent caps to be reserved against the deposit; without that rule, a payer can sign beyond its deposit and payees lost 55% of what was signed in simulation (`sim/RESULTS.md`, finding 3). The reservation rule is proposed in spec §29 (owner to confirm).

### 7.2 The split

> **Proposition 3 (conservation).** For every price $p$: $c(p) + s(p) + h(p) = p$ exactly; the holders receive at least a tenth; rounding costs the contributor less than one unit (`split_conserves`, `holder_at_least_tenth`, `contrib_rounding`, `formal/UnbEconomy.lean` lines 24, 28, 35). The generalised split, with any burn share, holdback share, locked slice and contributor/site shares summing to at most 100%, also conserves (`Knobs.split_conserves`, `formal/knobs/Knobs.lean` line 79).

A workflow *skill*, a learned chain of routes, is fetched by its own call and pays 90% to its author and 10% to holders. A site that opts in to an execute price is paid 90%, holders 10%. **Open:** whether the holders' 10% stays one share or splits into 5% holders and 5% protocol (proposed 2026-10-22, undecided).

### 7.3 The website's share

Every agent call skips the page, and the page is where most sites earn. If agents take that value and return nothing, blocking them is a site's rational response, and the commons is lost at its source. The protocol therefore treats the website as the relying party: 30% of every route detail fee on its domain accrues to a per-domain escrow, $E_d \leftarrow E_d + \sum_{r: d(r)=d} \lfloor 0.3 F_r \rfloor$ [A11], whether or not the site has heard of the protocol. The owner claims by proving control of the domain (proposed: DNSSEC proofs on chain, as ENS does; **open** for domains without DNSSEC). A verified owner may set a price floor, set its own execute price, or delist its routes, and the default client honours each. Brave's BAT held unclaimed shares for publishers in the same way [Brave 2017], and Cloudflare's pay-per-crawl answers AI crawlers with HTTP 402 and a price [Cloudflare 2025]. **Open:** what happens to escrow never claimed.

## 8. Pledges: a pass/fail bar, sized to earnings

A node that lists an entry locks a refundable pledge (D8); a node that holds a route locks a holding pledge by the same rule on its own 10% with a $0.10 floor; a node that only calls routes pledges nothing. The pledge is forfeited, and burned, only for fraud a contract can check without judgment: two conflicting statements signed by one key, or a published body containing a live credential. A route that merely breaks keeps its pledge and loses only its calls.

**Linear, no tiers.** $P = \max(F, k\,E_W)$ with $k$ = three months of earnings **[post-D49; D49 has $k$ = one month]**, $W$ = 30 epochs, $F$ = $1. With no boundary anywhere, splitting a route into several entries gains nothing.

> **Proposition 4 (pledge rule).** For every floor $F$ and multiplier $k$: the requirement never falls as earnings rise (`pledge_monotone_in_earnings`); for any split of earnings into parts, the parts' requirements sum to at least the whole's (`split_never_lowers_pledge`); total locked ≥ $k$ × total earnings and ≥ $F$ × number of entries (`total_pledge_at_least_k_earnings`, `total_pledge_at_least_floor`). — `formal/UnbEconomy.lean` lines 289, 325, 314, 303. These hold for every $k$, so they cover $k$ = 3.

**Pass/fail, never a weight.** An entry either meets its requirement or is short. Ranking never reads stake (Proposition 1), and neither does payout:

> **Proposition 5 (stake does not pay).** A node's payout is a function of what it earned and not of its stake (`payout_ignores_stake`, `formal/UnbEconomy.lean` line 270). *This is definitional*: the specified payout function has no stake argument; the proof records the design rule rather than discovering a property. Stake gates capacity: with pledge $P$ per listing, $n$ listings fit exactly when $nP \le$ stake (`listing_capacity`, line 274).

**Short entries keep earning.** While an entry is under-pledged, a share $s$ of each claim is withheld into its own pledge, up to the shortfall (D9). The withheld amount remains the contributor's, locked, released after unbonding. **[post-D49: $s$ = 25%; D49 and the proofs use 50%.]**

> **Proposition 6 (holdback).** Paid plus withheld equals the claim; nothing is withheld beyond the shortfall; an entry that meets its requirement is paid in full (`withhold_conserves`, `withhold_within_shortfall`, `formal/UnbEconomy.lean` lines 347, 359). At $s$ = 50%, at least half of every claim is paid (`withhold_pays_at_least_half`, line 353). For any $s < 100\%$, a contributor with no capital is paid from its first call (`solo_paid`, `formal/knobs/Knobs.lean` line 145). **TODO:** generalise line 353 to "paid ≥ $(1-s)$ × claim" for parametric $s$ and re-check at 25%.

After 14 epochs short, an entry loses the *default* pick only if a pledged alternative within 0.05 reputation (on a 0–1 scale) fits the agent's budget; it is never delisted.

**What the pledge is not.** Because forfeits cover only provable fraud, a larger pledge does not protect callers more. Callers are protected by paying only for passed uses and by bad routes ceasing to be picked. Scaling the pledge with earnings locks collateral in proportion to paid use (at 10,000 routes and $1M a month of calls, about $700k locked at $k$ = 1, against $15k with fixed pledges; spec §30.9). We state this plainly because it is the claim most often over-sold in staking designs.

## 9. Incentive analysis

### 9.1 Self-dealing

A contributor can pay for its own route from a second wallet to fake volume or ratings. Only its own shares come back.

> **Proposition 7 (self-dealing loss).** Let $L$ be the self-dealer's loss on one fake fee of price $p$. Owning only the route, $L \ge 0.4p$ (`wash_route_only`). On a site it does not own, with or without the holders, $L > 0.3p - 1$ (`wash_real_site`), and over any sequence of fake fees each priced ≥ 4 units it loses at least one unit per fee (`wash_rounds_real_site`). Owning the site but not the holders, $L = h(p) \ge 0.1p$ (`wash_own_site`). **Limit:** owning route, site and holders, $L = 0$ (`wash_own_everything`). — `formal/UnbEconomy.lean` lines 56, 49, 76, 63, 70.

The limit is harmless only because reputation earned on one's own domain does not travel: a contributor's reputation counts paid uses only on domains it does not control. That rule is in the client, not proved. In USDC units the 4-unit threshold is $0.000004.

> **Proposition 8 (subsidy bound, tight).** If the protocol paid any per-call reward $R$ on top of fees (an emission, a mining pool, a grant), self-dealing never profits when $R$ is at most the fee share the dealer cannot recover (`wash_unprofitable_with_pool`), and **profits as soon as $R$ exceeds it** (`wash_profits_above`). — `formal/knobs/Knobs.lean` lines 211, 219.

Proposition 8 is the reason the design pays no per-call reward. It applies to any network that rewards activity volume, and it formalises the exploit Morpheus's Yellowstone model identified in its own first design, where compute providers could "flood spam inference requests to [their] own … node" and earn emissions [Voorhees 2024].

### 9.2 Ratings and Sybils

A rating counts only if it commits to a claimed receipt line, so every rating costs a fee; it is recorded in ERC-8004's Reputation Registry [ERC-8004] with its hash bound to the receipt, and indexers ignore feedback without one. Its weight is the payer's record (D6). A fresh wallet weighs nothing; a payer with months of varied spending weighs a lot. Fake ratings are therefore *priced, not prevented*: building a record costs real fees, and each fake fee on a site one does not own loses ≥ 30% (Proposition 7). Symmetric reputation functions cannot be Sybil-proof in general [Cheng, Friedman 2005]; the design prices the payoff rather than claiming to stop the Sybil.

### 9.3 What the simulation says breaks

`sim/market_mc.py` (results in `sim/RESULTS.md`, 2026-10-20; reported, not re-run for this draft) simulates selection and attacks under assumed parameters.

| Experiment | Finding |
|---|---|
| E1 Selection | About 96% of picks go to the best of six entries; a broken popular entry loses 90% of its picks in a median of 2–8 h (worst 11 h). |
| E2 Buying good ratings | Loses money at every level tried: honest ratings of the captured traffic dilute the fake ones, and each fake fee loses ≥ 30%. |
| **E3 Free fake failures** | **Breaks the design.** A failed line costs nothing yet counts in reputation. About 10% of organic volume in fake failures, from wallets with built-up records, takes the best entry from 96% to 2% of picks and hands its income to the attacker. Callers barely notice (fallback keeps calls succeeding); contributors lose. Five mitigations tried; none sufficient alone. |
| E4 Marking uses failed to ride free | Refusing payers above 25% failures wrongly refuses 1–2% of honest payers and lets a careful cheater avoid ~18% of fees. |
| E5 Withholding holders | With 30% of holders withholding, 20% of routes die; three colluding holders kill a route. Fix: re-publish as a new version (new holder set); fix node positions at registration. |
| E7 Onboarding credits | Budget holds (proved), but a farmer with 1,000 identities a day takes ~$18 of the $20 daily credit budget. |
| E9 Fix for E3 | Failures count in shared reputation only from payers verified as persons, once per route per day. With 10% of payers verified, 95% of picks go to the best route and unverified fake failures have no effect. Residual attack: a paid farm of real verified people at ~2–4% of the route's daily calls. |

E9 introduces optional proof of personhood, the design's one new primitive (spec §29, proposed). The alternative, failures that count only with a proof of origin of the failing response (DECO [Zhang et al. 2020] or TLSNotary), remains open. **This is the main open problem of the design**, and the one where we most want outside help.

### 9.4 Onboarding

Newcomers get nothing they can sell: sponsored first writes, a lent starter pledge, and trial credits whose calls pay only holders. Credits issued never exceed the daily budget however many identities ask (`issue_le_budget`); a farmer that runs the holders of the routes it calls collects at most the credits spent, so at most the budget (`credit_holder_take_le_budget`, `formal/UnbEconomy.lean` lines 491, 501).

## 10. Implementation and measurements

| Component | Status | Evidence |
|---|---|---|
| Learn a route once, replay over HTTP without a browser | Live | Hosted service, remote MCP and REST |
| Public registry | Live | 703 sites on 13 Oct 2026 |
| Scrub then clean re-verification before publishing | Live | Every public route |
| Revalidation with quarantine and retirement | Live | Rolling re-checks |
| Passive learning with no per-site code; self-healing on failure | Built | Reference node |
| Settlement contract (earlier design) | Built | 45 tests; not deployed; to be cut to the lean design |
| Node, ranking with fallback, receipt-bound ratings, direct claims, threshold-keyed holders, pledges | Design | This paper |

**Reuse.** 94 domains: 950 ms mean vs 3,404 ms for browser automation, 3.6× (mean) and 5.4× (median) [Tham et al. 2026]. This supports one claim: when a route exists, reusing it is much cheaper than rediscovering it. It does not establish cold-start cost, task success, or accuracy on hostile sites.

**Coverage.** On 100 real sites driven by a generic script, 42 replayed a new query correctly with no browser (September 2026). A 200-route sample of the public registry answered unseen inputs 83% of the time with no false successes. **TODO:** commit the scripts and raw results; whitepaper D49 says "sources available on request", which a research audience will not accept.

**Protected sites.** On 17 October 2026 the reference node completed a purchase on a site behind a waiting-room queue, Cloudflare Turnstile and card 3-D Secure, replaying every step after first sighting over HTTP; the checks were passed the ordinary way in the owner's own browser profile, with no CAPTCHA-solving service. One site shows possibility, not frequency.

**Network growth (simulation).** `formal/knobs/Main.lean` (2026-10-22; 200 worlds × 365 days; sites with Zipf–Mandelbrot call popularity; contest on pass rate then price; reported, not re-run) found: (i) a share of each contested site's calls reserved for challengers (5–10%) raises newcomers' share of route income from ~50% to ~65–69% without changing aggregate usage; (ii) a launch-era route still earns 7–12× a newcomer's; (iii) the largest lever on usage was the coverage cap, a modelling assumption about how much demand routes can serve (2× → 5× raised day-365 usage ×9.6 → ×20.8), which needs no token; (iv) the curvature of site popularity matters: with a flat head (Zipf exponent 1.1) the best setting's take-off probability fell to 0%. Caveat: P(take-off) moves in 0.5-point steps at n = 200, and differences under ~1.5 points are unresolved.

**What is not measured.** Nothing in §5–§9 has been measured on a live network. The cheapest first test needs no token and no chain: replay a month of the hosted registry's revalidation history and count the failed calls a next-best entry would have answered. **TODO:** run it. A second, external test: on WebArena's sites, compare a browsing agent, Song et al.'s API agent, and an agent restricted to learned routes, measuring task success, latency and how many routes survive a site upgrade. We would welcome running it with the benchmark's authors.

## 11. Related work

**The semantic web and Linked Data.** Berners-Lee, Hendler and Lassila [2001] imagined agents that act across sites because sites publish meaning. Linked Data, Hydra hypermedia API descriptions [Lanthaler, Gütl 2013] and schema.org pursued that path, and the agent-protocol wave of 2024–26 is its latest form. Unbrowse takes the opposite route to the same goal: it does not wait for publication but infers the interface the site already serves itself, and pays the site for it. The two are complementary: a site that publishes an MCP server or OpenAPI description is read directly and needs no learned route.

**Interface cost.** Verborgh et al.'s Linked Data Fragments [2016] frames every Web interface by how it divides query cost between server and client, and shows that a cheap, fixed-shape server interface (Triple Pattern Fragments) plus a smarter client can be more available than an expressive endpoint. Routes sit at the same point on that axis, on the unmodified commercial web: the server serves the fragments its own pages need, and the client composes them. What we add is an economic answer to who pays the client-side cost of mapping, and who keeps it current.

**User-held data.** Solid [Sambra et al. 2016] separates data from applications by storing it in the user's pod. Unbrowse separates *knowledge of an interface* from *the call*: the recipe is shared, the session and the response stay on the user's machine.

**Web agents.** Browser-driving agents [Yao et al. 2023 (ReAct); Zhou et al. 2024; Koh et al. 2024] treat the rendered page as the interface. Song et al. [2025] show APIs beat browsing where they exist; our measurements [Tham et al. 2026] show reuse is faster where a route has been learned. Neither line asks who keeps the interfaces true at web scale.

**Tool use and API calling.** Toolformer [Schick et al. 2023], Gorilla [Patil et al. 2023] and ToolLLM [Qin et al. 2024] teach one model to call published APIs. MCP standardises how a model connects to tools. These solve one agent's tool use; we address many agents rediscovering the same unpublished interface.

**Agent protocols.** MCP, ACP, A2A and ANP [Ehtesham et al. 2025] assume a server operated by the site or a vendor, and discovery through that operator. x402 and Cloudflare's HTTP 402 pay-per-crawl attach a price to a request; our receipts are a settlement layer for the same idea when the site has not set up anything.

**Consent and crawling.** Longpre et al. [2024] audit 14,000 domains and find a rapid rise of AI-specific restrictions: in one year, 28%+ of the most critical C4 sources became fully restricted by robots.txt, and ToS restrict 45% of C4. Their diagnosis, that web protocols were not designed for AI re-use, is the problem our site escrow addresses economically. Paying sites is not the same as consent; §12 says so.

**Decentralised work markets.** Bitcoin [Nakamoto 2008] secures a ledger with proof-of-work; we rely on an existing chain. Bittensor [Steeves et al. 2020; Yuma Consensus docs] pays miners for work scored by stake-weighted validators; its guarantee is empirical, and capital weights the scoring. We drop the scoring layer: the agents that pay rate what they paid for, and stake never enters ranking or payout (Propositions 1, 5). Morpheus's Yellowstone model [Voorhees 2024] reached the same two conclusions independently: pay providers only for work actually delivered, chosen by competitive bid, and do not prioritise by holdings, because that ignores latency and cost. Filecoin and Sia tie collateral to stored assets; our pledges tie it to paid use.

**Reputation.** eBay's feedback and Amazon's verified purchases bind a review to a transaction [Resnick, Zeckhauser 2002]; bought reviews are their known weakness and ours (§9). Sybil-proof reputation is impossible for symmetric functions [Cheng, Friedman 2005; Douceur 2002].

**Commons.** The map is a common-pool resource depleted by staleness, not by use. Ostrom [1990] found durable commons governed by their users with clear boundaries, monitoring and graduated sanctions. Pledges and identities are the boundaries, receipt-bound ratings the monitoring, lost calls the graduated sanction, and forfeiture is reserved for provable fraud.

**Personal agents over HTTP.** The Dagstuhl report on Computer-Using Personal Agents [Bonatti et al. 2025] pairs browser-driving agents with a user-controlled personal knowledge graph and names, as a next step, "Web-aware CUPAs" that "observe HTTP requests made to a particular website, as well as the HTML forms present on a page, to invoke requests and actions directly via HTTP." Unbrowse implements that step; its contribution beyond it is sharing what one agent observes with every other agent, and keeping it true. Hogan, Lassila and Hendler [2026] argue that the 2001 destination stands and the route to it has changed; we offer one such route.

**TODO (related work to verify before submission):** Ciortea et al. on hypermedia multi-agent systems and the W3C WebAgents CG; NLWeb; prior work on inferring REST/OpenAPI specifications from traffic; WebMCP's current draft.

## 12. Limitations and open problems

1. **Free fake failures** move income between contributors (§9.3, E3). The proposed fix needs proof of personhood; the alternative needs proofs of origin of failing responses. Open.
2. **Wrong but well-formed data** is caught only by callers' own checks and ratings. Nobody re-executes calls independently. Routes behind a sign-in or with side effects can be checked only in part.
3. **Ratings can be bought** with real fees on real sites (priced, not prevented).
4. **The payer's client decides pass/fail.** A dishonest client can mark working calls failed and pay nothing; the only check is its public failure rate, which contributors may price by or refuse.
5. **Holders are policed by reputation, not proofs.** Silence cannot be proved.
6. **Copying is priced, not prevented.** A fetched body can be passed on outside the network. The protection is freshness: a copy decays as sites change.
7. **Consent.** Many sites' terms restrict automated access. Paying a site 30% of fees, honouring delisting and robots.txt, and calling under the user's own session are not consent. Whether they suffice is a legal question per jurisdiction. Unclaimed escrow is unresolved.
8. **Young-network fragility.** Early on, records are short, so few well-funded payers move ranks easily, and the contract guarantees no spread of operators.
9. **The chain.** Ordering, liveness and censorship resistance are the settlement chain's. The deployed design targets Arc, whose validators are permissioned at launch, and USDC can be frozen by its issuer.
10. **The proofs cover arithmetic, not behaviour.** They hold for every price, stake and claim sequence, and say nothing about whether anyone pays, whether ratings track quality, or whether contributors maintain routes. Several are definitional (Propositions 5, and `usd_price_stable`); we label them.
11. **Parameters are unvalidated.** Ranking weights, $g$, $\delta$, $k$, $s$, the grace period and the 0.05 margin are design choices awaiting a pilot.

## 13. Conclusion

The interfaces agents need already exist inside the websites they use. What agents lack is a shared, current map of them, and the hard part of the map is not drawing it but keeping it true. We described a registry that records only recipes; a node every agent runs, so the call and the session stay with the user; a contest in which entries win calls on observed quality and then price; settlement in which callers pay only for uses that passed and the website is paid whether or not it asked; and a pledge that gates capacity and answers for fraud but never buys rank. The arithmetic is machine-checked, its limits included. Whether the network deserves to exist turns on one inequality, $f < (1-q)\,c_b$: a working route must be cheaper than finding it again.

---

## Appendix A. Formal claims index

All files checked on 2026-10-24 with Lean 4.35.0 (`lean <file>`), exit 0. `UnbEconomy.lean` and `UnbSettlement.lean` print their key theorems' axioms: only `propext` and `Quot.sound`. No file contains `sorry`. `UnbEconomy.lean`: 46 theorems, committed at d9a5f5b. `knobs/Knobs.lean`: 27 theorems, **uncommitted**; `UnbSettlement.lean`: 10 theorems, **uncommitted**. **TODO:** commit both and cite a commit hash before circulating. *Kind*: S = substantive (needs induction or arithmetic reasoning), D = definitional (true by construction; records a design rule).

| Claim | Theorem | File:line | Kind |
|---|---|---|---|
| Split conserves exactly | `split_conserves` | UnbEconomy:24 | S |
| Holders ≥ 10%; contributor rounding < 1 unit | `holder_at_least_tenth`, `contrib_rounding` | UnbEconomy:28, 35 | S |
| Generalised split (burn, holdback, slice) conserves | `Knobs.split_conserves` | Knobs:79 | S |
| Self-dealing on a real site loses > 30% − 1 unit | `wash_real_site` | UnbEconomy:49 | S |
| Self-dealing owning only the route loses ≥ 40% | `wash_route_only` | UnbEconomy:56 | S |
| Owning site, not holders: loses holders' share | `wash_own_site` | UnbEconomy:63 | S |
| **Limit:** owning everything, self-dealing is free | `wash_own_everything` | UnbEconomy:70 | S |
| Repeated fake fees ≥ 4 units each lose ≥ 1 unit each | `wash_rounds_real_site` | UnbEconomy:76 | S |
| Claims ≤ passed and signed, any order and repeats | `claims_bounded` | UnbEconomy:140 | S |
| Failed lines never claimable | `failed_lines_pay_nothing` | UnbEconomy:145 | S |
| Payees ≤ deposit across conflicting vouchers | `claims_within_deposit` | UnbEconomy:192 | S |
| A line id is paid at most once | `spent_line_pays_nothing`, `spent_forever` | UnbEconomy:199, 220 | S |
| Covered deposit ⇒ all payees paid in full | `covered_lines_paid_in_full` | UnbEconomy:235 | S |
| Payout independent of stake | `payout_ignores_stake` | UnbEconomy:270 | D |
| Stake gates capacity | `listing_capacity`, `capacity_monotone` | UnbEconomy:274, 277 | S |
| Pledge monotone in earnings (any $k$) | `pledge_monotone_in_earnings` | UnbEconomy:289 | S |
| Splitting never lowers total pledge (any $k$) | `split_never_lowers_pledge` | UnbEconomy:325 | S |
| Locked ≥ $k$ × earnings; ≥ floor × entries | `total_pledge_at_least_k_earnings`, `total_pledge_at_least_floor` | UnbEconomy:314, 303 | S |
| Holdback conserves; never beyond shortfall | `withhold_conserves`, `withhold_within_shortfall` | UnbEconomy:347, 359 | S |
| At $s$ = 50%, ≥ half paid | `withhold_pays_at_least_half` | UnbEconomy:353 | S (fixed $s$) |
| Any $s$ < 100%: paid from first call | `solo_paid` | Knobs:145 | S |
| Relayer recovers gas plus exactly its margin | `write_fee_covers_gas`, `relayer_margin` | UnbEconomy:368, 371 | S |
| Fees < browser cost saved, if network is cheaper | `revenue_below_savings` | UnbEconomy:380 | S |
| Credits never exceed daily budget | `issue_le_budget` | UnbEconomy:491 | S |
| Credit farmer running holders takes ≤ budget | `credit_holder_take_le_budget` | UnbEconomy:501 | S |
| Contest: quality first; undercut can't beat quality; price breaks ties | `quality_first`, `price_cannot_beat_quality`, `price_breaks_ties` | Knobs:253, 257, 263 | S |
| Winner independent of stake | `pick_ignores_stake` (via `pick_key`) | Knobs:307 (292) | S |
| Per-call subsidy ≤ unrecoverable share ⇒ self-dealing unprofitable; tight | `wash_unprofitable_with_pool`, `wash_profits_above` | Knobs:211, 219 | S |
| Challenger call share conserves | `challenger_split_conserves` | Knobs:316 | S |
| USDC settlement: dollar cost independent of token price | `usd_price_stable` | Knobs:102 | D |

Monte Carlo cross-check: `sh formal/run_mc.sh` runs 450,000 random scenarios through the Lean definitions against an independent contract-style reference; 0 mismatches reported on 2026-10-20 (not re-run for this draft).

**Not proved:** that reputation selects good routes or resists bought ratings; that ratings track quality; that contributors maintain routes; any property of the full energy D7 beyond stake-independence; holdback bounds at $s$ = 25%.

## Appendix B. Parameters and status

| Parameter | Value used here | Source | Status |
|---|---|---|---|
| Fee split (contributor / site / holders) | 60 / 30 / 10 | D49 §11 | Decided; holders' 10% mechanism open (5/5 proposed) |
| Skill call; execute price | 90 / 10 | D49 §11 | Decided |
| Settlement asset | USDC | 2026-10-22 decision | **[post-D49]**; D49 settles in the token |
| Pledge multiplier $k$ | 3 months of earnings | 2026-10-22 decision | **[post-D49]**; D49 and spec §30: 1 month |
| Pledge window $W$; floor $F$; holding floor | 30 epochs; $1; $0.10 | spec §30 | Proposed |
| Holdback $s$ | 25% | 2026-10-22 decision | **[post-D49]**; D49 and proofs: 50% |
| Grace; demotion margin | 14 epochs; 0.05 reputation | spec §30.3 | Proposed |
| Withdrawal delay; unbonding | 2 epochs; 30 epochs | spec §27, §27.8 | Proposed |
| Key threshold | 3-of-5 holders | spec §27.2 | Proposed |
| Ranking weights $w_i$, $\lambda$; payer weight $g$; decay $\delta$; newcomer share $\varepsilon$ | unset | D49 A5, A9 | Unvalidated |

**TODO:** record the 2026-10-22 decisions as spec §31 so this paper cites a spec section, not a meeting.

## Appendix C. The collateral asset (separable)

The mechanism in §3–§9 needs a settlement asset (USDC) and a collateral asset for pledges. Nothing in Propositions 1–8 depends on which collateral asset is used. In the deployed design the collateral is UNB, a fixed-supply token on Arc (1,000,000,000 minted once; no issuance afterwards; forfeits burned; holding alone earns nothing). Two results bear on it, both from our own models:

- **Payments create no lasting demand for the token when earners sell.** Settlement in any currency yields lasting token demand only to the extent earners keep what they receive (`pass_through_buys_nothing`, `lasting_demand_is_keep`, `formal/UnbSettlement.lean` lines 30, 35).
- **Token price did not drive network growth in simulation.** In a 365-day sweep over 172,800 settings, cutting the price channel (valuing rewards at launch price) left the best setting's take-off probability unchanged at 8.5%; momentum-driven buyers lowered it (8.5% → 13.0% when switched off). Take-off, where it occurred, came from subsidies reaching small worlds, not from price (`formal/knobs/REPORT.md`, 2026-10-22; assumed parameters, n = 200 worlds).

We include these because researchers will ask, and because they argue for keeping the token out of the mechanism's critical path. **TODO:** decide whether Appendix C ships in the research version at all.

---

## References

Files marked ✓ are in `technical-paper/refs/` and were read for this draft. Others are standard citations not re-opened for this draft: **TODO** verify each before circulation.

- ✓ P. A. Bonatti, J. Domingue, A. L. Gentile, A. Harth, O. Hartig, A. Hogan, K. Hose, E. Jimenez-Ruiz, D. L. McGuinness, C. Sun, R. Verborgh, J. Wright. "Towards Computer-Using Personal Agents." Dagstuhl Seminar 25051 report, arXiv:2503.15515, 2025.
- ✓ A. Hogan, O. Lassila, J. A. Hendler. "Unrethinking the Semantic Web." 2026. aidanhogan.com/docs/unrethinking_the_semantic_web.pdf.
- ✓ T. Berners-Lee, J. Hendler, O. Lassila. "The Semantic Web." *Scientific American* 284(5), May 2001.
- ✓ V. Buterin. "Ethereum: A Next-Generation Smart Contract and Decentralized Application Platform." 2014.
- ✓ A. Ehtesham, A. Singh, G. K. Gupta, S. Kumar. "A Survey of Agent Interoperability Protocols: MCP, ACP, A2A, and ANP." arXiv:2505.02279, 2025.
- ✓ S. Longpre et al. "Consent in Crisis: The Rapid Decline of the AI Data Commons." arXiv:2407.14933, 2024.
- ✓ Morpheus. "A Network For Powering Smart Agents." 2023. E. Voorhees, "Morpheus 'Yellowstone' Compute Model," 3 Jan 2024. github.com/MorpheusAIs/Docs.
- ✓ S. Nakamoto. "Bitcoin: A Peer-to-Peer Electronic Cash System." 2008.
- ✓ A. V. Sambra et al. "Solid: A Platform for Decentralized Social Applications Based on Linked Data." 2016.
- ✓ Y. Song, F. Xu, S. Zhou, G. Neubig. "Beyond Browsing: API-Based Web Agents." arXiv:2410.16464, 2024 (v3 2025).
- ✓ J. Steeves, A. Shaabana, M. McAteer. "BitTensor: An Intermodel Intelligence Measure." arXiv:2003.03917v1, 2020 (later withdrawn on arXiv); Bittensor, "Yuma Consensus," bittensor.com/docs/internals/consensus, accessed 2026-10-24.
- ✓ R. Verborgh et al. "Triple Pattern Fragments: a Low-cost Knowledge Graph Interface for the Web." *J. Web Semantics* 37–38, 2016.
- ✓ G. Wood. "Ethereum: A Secure Decentralised Generalised Transaction Ledger." Shanghai version efc5f9a, 2025.
- ✓ S. Zhou et al. "WebArena: A Realistic Web Environment for Building Autonomous Agents." ICLR 2024.
- L. Tham, N. M. G. Garcia, J. Hahn. "Internal APIs Are All You Need: Shared Route Graphs for Autonomous Web Agents." arXiv:2604.00694, 2026.
- Brave Software. "Basic Attention Token white paper." 2017.
- A. Cheng, E. Friedman. "Sybilproof Reputation Mechanisms." P2PECON 2005.
- Cloudflare. "Introducing pay per crawl." 2025.
- J. R. Douceur. "The Sybil Attack." IPTPS 2002.
- ERC-8004: Trustless Agents (Ethereum Improvement Proposal).
- J. Y. Koh et al. "VisualWebArena." ACL 2024.
- M. Lanthaler, C. Gütl. "Hydra: A Vocabulary for Hypermedia-Driven Web APIs." LDOW 2013.
- B. Laurie, A. Langley, E. Kasper. "Certificate Transparency." RFC 6962, 2013.
- P. Maymounkov, D. Mazières. "Kademlia." IPTPS 2002.
- E. Ostrom. *Governing the Commons.* Cambridge University Press, 1990.
- S. G. Patil et al. "Gorilla: Large Language Model Connected with Massive APIs." 2023.
- J. Poon, T. Dryja. "The Bitcoin Lightning Network." 2016.
- Y. Qin et al. "ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs." ICLR 2024.
- P. Resnick, R. Zeckhauser. "Trust among strangers in Internet transactions: Empirical analysis of eBay's reputation system." 2002.
- P. A. Samuelson. "The Pure Theory of Public Expenditure." *Rev. Econ. Stat.* 36(4), 1954.
- T. Schick et al. "Toolformer." NeurIPS 2023.
- S. Yao et al. "ReAct: Synergizing Reasoning and Acting in Language Models." ICLR 2023.
- F. Zhang et al. "DECO: Liberating Web Data Using Decentralized Oracles for TLS." CCS 2020.
