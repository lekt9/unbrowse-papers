# Unbrowse protocol specification

Written from the design graph (`unbrowse-ai/unbrowse-graph`) on 10 November 2026. It states the current design: every graph node whose status is *adopted* or *chosen*. It adds no rule the graph does not hold.

## 0. Conventions

### 0.1 This document

**R0.1** This document is normative. Where an essay, paper, page or post disagrees with it, this document wins. Where this document disagrees with the design graph, the graph wins and this document has drifted. The papers in `papers/` explain this specification; old drafts in `archive/` are frozen history.

**R0.2** MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119.

**R0.5** Text under a heading or paragraph marked *Informative* explains; it adds no rule.

### 0.2 Rule identifiers

**R0.4** Each rule starts with the id of the graph node it states, in bold. Adopted rules keep their spec ids (`R2.3`), which are stable; the route-coin design uses names such as `coin.fetch-pays` and `rank.score`. A removed rule keeps its id in the graph, marked superseded, and does not appear here.

A rule whose node is *chosen* is Lewis's decision and is not yet in force on the deployed contracts: it ships with the route-coin deployment (`deploy.new`, chapter ten). A rule whose node is *adopted* is in force on main. Where an adopted rule rested on a superseded node, it is written as the chosen design implies, and a *Note* names the superseded node.

### 0.3 Where a rule holds

Each rule says where it holds, from its node's `where` field:

- *(contract)*: the contracts enforce it on chain.
- *(client)*: it binds clients and index nodes that follow this specification; the contracts do not enforce it. The network is peer to peer, so old and modified clients keep running beside new ones. A client rule says why a peer gains by following it, from its node's `why_follow` field. A client rule marked *(client†)* has no `why_follow` in the graph yet; Annex E lists them.
- *(both)*: the contract enforces part and clients the rest.
- A rule with no mark is one whose node does not say where it holds; most are definitions.

### 0.4 Parameters, amounts and time

**R0.3** Parameters are named by key, for example `route_coin.supply`, and every number in a rule is a parameter. Annex A lists every parameter with its value, status, date and source. Status is one of: *constant* (fixed in the immutable contracts; a change is a new deployment), *launch* (set for launch; the pilot may tune it), *proposed* (to be fixed before launch), *open* (not set; Lewis decides) and *client* (a client or index-node default). A token number changes only on Lewis's written word.

**R0.6** Amounts: payments, prices, deposits, claims and gas are in USDC, counted in its smallest unit ($0.000001). Bounties, burns and route coins' curves are in UNB. No rule reads a price feed.

**R0.7** Time: one epoch is 24 hours, counted in blocks.


## 1. Accounts and identity

### 1.1 Roles

**R1.1** Contributor, server and index node are roles a node plays, not separate parties. A node plays any of them under one wallet, one ERC-8004 identity and one reputation, and the same node both pays and earns.

*Note:* the skill author role went with skills (`skills.none`).

**R1.3** A contributor lists entries for free (R2.15). It earns from fetches of its entry as a staker of the entry's coin, like any staker, and is paid the route's part of a line only while no coin is staked and checked (`coin.split`).

*Note:* the entry bond (R6.8) is gone (`bond.none`).

**R1.4** *(client†)* A contributor serves its own entries, or names hosts to serve them (R7.1, R7.3). No node is assigned routes and nobody buys a place to serve. The serving share is 0% (R4.3): a node that serves a route is paid through its own stake in that route (`decide.one-part-to-stake`).

**R1.5** *(contract)* A website is the relying party: the controller of the domain a route calls. It posts no bond, needs to do nothing for its routes to be usable, and earns its share whether or not it has heard of the protocol (R4.13).

**R1.6** *(client†)* An index node is optional and charges agents nothing; the protocol sets no fee for it. It builds its index only from signed listings checked against posted roots and recomputes embeddings with the pinned open model. It SHOULD NOT retain an intent beyond answering the query. A client MUST treat an index node as untrusted (R3.7). An ordinary node finds listings by site through the hash table (R7.21) and does not hold the whole registry; index nodes serve intents that name no site.

**R1.11** A node in light mode searches, pays and learns, but serves nothing for others. It has the same wallet, identity and vouchers as any node.

### 1.2 Unbrowse's own wallets

**R1.8** The founder's wallet is Unbrowse's. Unbrowse owns the team line (8% of supply) and the treasury (5% and 10%), of which it may move at most what has unlocked (R9.12), plus any UNB the team buys at launch (R9.4a). It posts bounties only as an ordinary poster, from its own UNB on the same terms as anyone (R8.12); there is no founder path, and it judges nothing. On the network it lists, serves and pays under the same rules as any wallet.

**R1.9** The rewards reserve holds 10% of supply. It pays no bounty and posts one listing root every 1 hour (R2.20). It never matches earnings and never stakes or funds another wallet's stake (R9.14). Its remaining job beside listing roots, or its removal, is open (Lewis) (R9.14).

**R1.10** *(contract)* The platform writes and maintains the open-source client, node and contracts. It receives its disclosed share of each detail fee (0%, R4.1) and each curve trade's fee (`coin.curve`). It has no privileged settlement role: no contract function is callable only by it, and claims succeed with every node it runs switched off. It is the canary operator at first, a disclosed role. It also runs Unbrowse's core infrastructure beside the network: usage telemetry and the release channel. None of it is on the call path, and none of it can move a balance or change a route (R11.13).

*Note:* R1.10 rested on R4.9 (skill and execute splits), superseded by `skills.none` and `execute.none`. The canary funding of R5.9 went with `fraud.none`, so what the canary role now does is a gap (Annex B).

### 1.3 Wallets

**R1.12** One wallet owns a person's nodes, agent keys, coins and earnings. The protocol has no accounts, passwords or user database.

**R1.13** *(client†)* Any wallet will do, and the protocol treats every kind alike: the wallet the node app makes from the node's own root key, a wallet the person brings, or an embedded wallet created through Privy behind an email or Google sign-in. A node needs no other wallet than its own: it joins on it with no sign-in (R1.35), and the app registers that wallet's ERC-8004 identity (R1.14) and creates any agent key (R1.20) as it joins. A new node's root key comes from a twelve-word seed phrase (`BIP-39`) at the standard Ethereum path (`m/44'/60'/0'/0/0`), so the same words open the same wallet in any wallet app. A wallet the owner links is optional. No contract, node or route depends on Privy, and a Privy wallet can be exported or replaced.

**R1.35** *(client†)* A node has its own wallet, the one its root key makes (R1.13), and needs no account. It is used in these steps:

- **On the network, with its own wallet.** From its first run with the peer network on, which is the default, the node is on the network, and nobody signs in. The app registers its identity from its wallet as it joins (R1.14). It holds one asset, USDC on Arc, which also pays Arc's gas. Prices are in dollars, capped per fetch (R1.31). Every write is paid by the wallet that makes it, in USDC; a wallet that only earns needs a few cents of USDC once, for its identity registration (R1.14), and the node joins once it holds them. From then on the owner's routes are listed by default (R2.14a).
- **Local, while the owner keeps it off.** With the peer network off, the node learns routes from its owner's own browsing (R2.8), and the owner calls them through the CLI, SDK or MCP. Nothing leaves the machine. Routes learned while it is local stay local (R2.8).
- **A linked wallet, optional.** The owner may link a wallet of theirs, through Privy or their own, by one signed message. It receives withdrawals, and its deposit can pay for several nodes. It changes nothing about joining or sharing.

*Note:* R1.35's bond step (withheld payouts, R6.8, R6.9, R6.24) and its verifying switch (R6.35) are superseded by `bond.none` and `coin.stake`. Under the chosen design a paid fetch buys and stakes the entry's coin for the payer (`coin.fetch-buys`, `coin.fetch-stakes`); the graph does not say how the app tells the owner.

### 1.4 Identity

**R1.14** Each wallet registers exactly one ERC-8004 identity (an ERC-721 token with its `agentId`) in Arc's Identity Registry. The app registers it, from the node's own wallet, when the node first joins (R1.35). Agents are not registered individually: every call traces from agent key to wallet to identity.

*Note:* R1.14's clause that a moved identity has left (R6.21) is superseded; the chosen rank reads no identity weight (`rank.score`).

**arc.erc8004** *(contract)* Identity is Arc's ERC-8004 IdentityRegistry: each wallet registers one identity (R1.14), and route coins' checks and counted stake are kept per identity. Unbrowse deploys no identity contract.

**R1.15** *(client†)* The identity's on-chain metadata, set with `setMetadata`, holds its nodes' libp2p peer IDs and addresses under the keys `unbrowse.peerId`, `unbrowse.addrs` and `unbrowse.version`. Its registration file lists, under `services`, each node's libp2p endpoint and optionally an MCP endpoint, and declares `supportedTrust: ["reputation", "crypto-economic"]`. Clients find peers, and the nodes that serve a contributor's entries, from this metadata; there is no bootstrap list. A node joins and admits peers as R7.24 and R7.26 say.

**R1.16** *(contract)* Deposits are held in the Settlement contract, keyed by `agentId`. Every payout goes to `getAgentWallet(agentId)`. The identity registry holds no money. The protocol does not use ERC-8004's Validation Registry.

**R1.18** *(client†)* The wallet signs a certificate for each node it owns, binding the node's peer key to the wallet's identity. A node accepts another node as its owner's only on such a certificate. Vault replicas and session records are encrypted to the owner's node keys and never published.

**R1.19** *(client†)* The website signs in with a signed message (Sign-In with Ethereum, EIP-4361) from the wallet.

**R1.33** *(client†)* Proof of personhood is optional for every participant. One rule uses it: a failure report counts in shared reputation only from a payer verified as a person, at most 1 per route per day (R5.4).

**R1.34** Which proofs of personhood count (spec §25.1 names Gitcoin Passport and World ID), and how a verified person is bound to a wallet, is open (Lewis).

### 1.5 Agent keys

**R1.20** *(both)* The app creates an agent key for its node as the node joins, granted by the wallet: `g = (pk_agent, cap, expiry)`. The node can then pay without asking, and a stolen node can spend only up to the cap ($5.00 an epoch by default, which the owner can raise) and until the expiry. The wallet authorises the grant on chain against its funded USDC deposit with `authorizeAgent(agent, cap, expiryBlock)`, with the expiry counted in blocks, and may revoke it with `revokeAgent`. The key is plumbing, not an identity: the app creates, renews and revokes it and never shows it, and the owner never names or registers a key. A wallet that signs each voucher itself with a plain signing key, as an embedded wallet can, needs no agent key.

**R1.21** *(contract)* Agent keys, like a wallet that signs its own vouchers, are plain signing keys, so the contract and any node check a voucher with one signature recovery.

**R1.22** *(both)* The contract pays no line from a voucher signed by a key beyond the key's cap, after its expiry, or after its revocation. A server MUST reject such a voucher before releasing a body.

**R1.23** *(client†)* The app derives an agent key on the device from the node's root key and never shows it. The vault key is derived from the same root and is never the wallet key.

**R1.24** *(client†)* A signed-in call needs an authorisation that names an agent, a site, what the agent may do, a cap and an expiry. It holds on every node the owner runs. Public routes need none. The node holding the session checks the authorisation, makes the call and returns only the result; cookies, tokens and passwords never leave the owner's nodes.

**R1.25** *(client†)* A node treats any state-changing request as a write, whatever its label, and holds it to the key's caps.

**R1.37** *(client†)* A node that walks a page for its owner's agent starts the walk's browser with the session it keeps for that site, unless the owner keeps signed-in calls off. A try of a page's own controls runs with no session. What the walk learns names the session and never carries it (R2.2).

### 1.6 Deposits and money

**R1.2** A payer pays detail fees from its own USDC deposit by vouchers (R3.13). No wallet posts a bond (`bond.none`).

**R1.26** *(contract)* The Settlement contract holds deposits in USDC, the ERC-20 on Arc, and accepts no native value.

**arc.usdc** *(contract)* Money is Arc's native USDC through its six-decimal ERC-20 interface (R1.26). A deposit or payment that needs no separate approval uses USDC's ERC-3009 authorisations.

**arc.permit2** *(contract)* Token approvals go through Arc's Permit2, so a wallet signs one approval rather than an approve per contract.

**arc.multicall3from** *(contract)* A wallet's batched writes, such as staking a coin and claiming its earnings in one transaction, go through Arc's Multicall3From as the same sender.

**R1.27** *(contract)* A withdrawal is paid 2 epochs after it is requested, after the lines claimed against the deposit in that time. What is left of a deposit after a key is revoked is withdrawable on the same delay. The delay is constant.

**R1.28** *(contract)* One epoch is 24 hours, counted in blocks, never in timestamps. Epochs are used only for timing: the withdrawal delay, the free-failure cap's window (30 epochs), the epoch roots of holders' claims (`coin.claims`), and the liveness schedule (R7.12).

*Note:* R1.28 also named unbonding (`param.stake.unbond`, superseded); unstaking is now set by each staker's exit delay (`rank.exit-delay`).

**R1.29** *(client†)* A node funds its deposit from what it earns or from its owner, by card or with USDC on Arc. USDC from another chain MAY come through CCTP or Gateway (`arc.cctp-gateway`), and nothing in the protocol depends on either. Beyond what a fetch buys for its payer (`coin.fetch-buys`), a node buys, stakes or sells a coin only when its owner asks (`coin.stake`).

*Note:* R1.29 rested on R6.23 (stake top-ups), superseded by `bond.none`. Its clause "paying for calls never touches the pool" contradicts `coin.fetch-buys`, which swaps the route's part of each fee to UNB; it is left out.

**arc.cctp-gateway** *(client)* USDC from another chain reaches a deposit through CCTP v2 or Gateway, with no bridge of Unbrowse's own (R1.29). No route-coin rule moves USDC across chains.
*Why a peer follows it:* a node funding its deposit from another chain gains by using the bridge Arc already runs rather than trusting a new one.

**R1.30** *(client†)* The node app shows prices, balances, budgets and caps as exact dollar amounts, and coin holdings in UNB with a dollar estimate.

*Note:* R1.30 rested on R10.17 (no rule reads the pool's price), superseded by `rank.collateral`, which values stake at a time-weighted price.

**R1.31** *(client†)* The node asks its owner for no confirmation to pay in USDC. Approvals are the agent's to handle: the agent decides what to ask its user before it calls. The node pays route fees from the deposit within the key's caps (R1.22), each at most the owner's per-fetch maximum ($0.05 by default, set in the CLI, SDK or app).

**R1.36** *(client†)* A card is the one payment the node asks its owner about, and it asks only for what is more than expected. With no limit set on a card and a site, every payment with it asks.


## 2. Routes and listings

### 2.1 Entries

**R2.1** A route entry is the record `e = (d, m, u, θ, a, v, h, j)`. The body that `h` commits to holds what the call needs beyond the mapping: header recipes, the response schema, extraction rules and derivations (R2.9). A route describes how to make a call; it is never a copy of a response.

**R2.2** *(client†)* The session type `a` names the kind of session a call needs. An entry never carries the secret itself: no cookie, token, password or session value. Anything the node learned from its owner's logins becomes a placeholder in the recipe, which the node fills from the vault on the owner's machine at call time.

**R2.3** A route is identified by `id(e) = H(d ∥ m ∥ u ∥ σ)`. Calls to the same endpoint that return the same shape are one route, whatever parameters they use. Nobody owns a route: any number of entries, from any contributors, compete for one route identity.

**R2.4** An entry is named by the content identifier of its body: the hash of the body with a short prefix naming the hash function. The same body always has the same identifier and any change gives a different one. An exact copy has the same identifier and is credited to the earliest listing (R2.18). A changed copy of a body competes as a new entry with its own coin (`coin.per-entry`).

**R2.5** *(both)* The content identifier is the hash of the exact bytes published and served. The publishing node serialises a recipe canonically before hashing it, so reordering or reformatting gives the same bytes. Clients check the body they are served against it (R7.19).

*Note:* R2.5's leak proofs (R6.15) went with `fraud.none`.

**R2.6** A version never changes once published. A fixed or changed route is a new entry with a new identifier. A contributor's new version of its own entry records the version it supersedes. Caches MAY keep a version indefinitely.

**R2.7** *(client†)* A route body is data, never code. A client refuses a body that carries code, and sends a route's request, and any session value, only to hosts bound to the site the agent asked for (R2.27, R2.28), with only those hosts' cookies. The site of a call is the site the agent's intent names (R3.2's scope stage).

**R2.9** *(client†)* A route is a graph. The node traces every value a call sends to its source: an earlier response, a cookie or stored value, a user input, a generated timestamp or ID, or a computation the page runs. A value the page computes in JavaScript or WebAssembly is stored as a derivation that names the site's script by URL and content hash, its entry function and its inputs, and is recomputed in a sandbox at call time. Only an input that needs a real browser runs as a step in the user's own browser.

### 2.2 Learning a route

**R2.8** *(client†)* A node learns routes only from its owner's own browsing and from its agents' work for its owner, under the owner's own sign-in. It never runs on another person's credentials. The owner MAY pause indexing or exclude a site at any time. A route learned while the node is local, with the peer network off (R1.35), stays on the node and is never listed. Once the node is on the network, on its own wallet with no sign-in, routes are listed by default (R2.14a): before the first listing the app shows which routes it will share, and the owner MAY keep any route private.

**R2.10** *(client†)* Before publishing, the node removes cookies, tokens and authorisation headers, replaces concrete values with schema types, turns values tied to the contributor's account into parameters, and discards response bodies.

**R2.11** *(client†)* A deterministic, open-source compiler turns the node's recording into the route body, so anyone can recompile a recording and check the result. The node rejects a recording that contains a credential before publishing (`credential.never`).

**R2.12** *(client†)* The node re-checks each recording in a cookieless context before publishing, using public hosts only and refusing private and loopback addresses. It checks robots rules before and during a run and applies a per-site rate limit.

**R2.13** *(client†)* Routes learned behind a sign-in, and routes that change state, are listed like any other, once the node is on the network (R2.8). Another user calls a signed-in route under its own sign-in.

### 2.3 Credentials

**credential.never** *(client)* A credential never reaches a recipe. A secret is an input each caller fills from its own vault, and the node refuses a recipe holding a value for one. Before listing, the node reads the exact bytes it would publish and refuses any value the walk saw no public source for that reads as a credential, and any token in a header, using the pinned credential detector (not set). Session values come from each caller's own jar. Every fetcher scans what it is served and never runs, keeps, seeds or pays for a flagged recipe.
*Why a peer follows it:* each check protects the node running it. A node that lists a credential leaks its own owner's, and one that runs a flagged recipe risks its owner's sessions.

### 2.4 Listings

**R2.14** *(contract)* A listing is a record signed by its contributor's wallet with the wallet's own key, carrying the route identifier, the content identifier of the body, the contributor's `agentId`, the version, the version it supersedes if any, and a commitment to its terms: description, response shape and price schedule (`Listing { routeId, contentId, agentId, version, terms, sig }`). A key the wallet granted (R1.20) only pays: it signs no listing, so a stolen key costs at most its cap.

*Note:* R2.14's fraud evidence (R6.15) and skill listings are gone (`fraud.none`, `skills.none`).

**R2.14a** *(client†)* A node shares by default once it is on the network (R2.8): it lists a route it learned once the route has proved itself, unless its owner opted out. In `used` mode, the default, a route is listed once it has passed on 3 different days or 5 times, at most 5 listings a day. In `all` mode, which the owner opts in to, a route is listed after its first passed run, at most 20 a day. The owner MAY opt out for every route, for a site, or for one route. Turning sharing off delists nothing; delisting is a separate signed withdrawal (R2.16). The node tells its owner once, on first run, that it shares and how to stop. Nothing of the owner's session goes with a listing (R2.10).

**R2.15** *(client†)* Listing is free. It writes nothing to the chain per listing, locks nothing, needs no bond and launches no coin (`coin.launch`). Nodes spread listings between them over the peer-to-peer network, through the hash table by site (R7.9, R7.21). The chain sees only roots (R2.17), where one write covers any number of listings, and a listing itself only at its first claim (R2.18). A client checks each listing's signature against its contributor's ERC-8004 identity and ignores a listing with a bad signature or in no posted root.

**R2.16** *(both)* Listings only accumulate; nothing is overwritten or assigned an owner. A listing is live until its contributor signs a withdrawal or its site delists its routes (R4.17). Clients consider only live listings. Republishing restores a withdrawn listing. A withdrawal removes one listing and nothing else: other nodes keep serving the bytes they hold, and the coin keeps its holders (`decide.delist-not-a-power`).

**R2.21** *(client†)* An identical copy is the same entry, and only its first publisher sets its price.

### 2.5 Roots and credit

**R2.17** *(contract)* Anyone may post the Merkle root of a batch of listing hashes with `postRoot`, at any time, with no bond. A root `R_t` posted at block `t` proves only that each listing under it existed by block `t`. The poster publishes the root's leaf list, which spreads with the listings.

**R2.18** *(contract)* For a content identifier `c`, the credited listing is the one in the root with the lowest `t` that holds a listing of `c`, ties broken by leaf order. The contract learns of a listing only at claim time: the first claim for `c` carries the listing, its signature and its proof of inclusion in a root, and records the contributor `c` is credited to. Anyone may show, with `correctCredit`, an earlier root holding a listing of `c`; later claims then credit that listing's contributor. A correction is accepted only within `listing.credit_final` (14 epochs, open) of the first credit of `c`; after that the credit is final. The credited contributor is the wallet that may make its coin's launch buy (`coin.launch`), takes a bounty's lister coins (`coin.bounty-launch`), and is paid the route's part while no coin is staked and checked (`coin.split`).

**R2.19** *(client†)* A contributor's node posts a root holding its own listing's hash at first listing, before it spreads the listing, so no copy can precede it. It pays the gas of its own `postRoot`; a node that sends its leaf to the reserve's poster (R2.20) spends nothing.

**R2.20** *(client†)* The rewards reserve posts one root every 1 hour, so a contributor that will not front the gas waits at most that long before it spreads its listing. Any node MAY post more often at its own cost. At launch the platform runs the reserve's poster on Arc, and it takes leaves only from a sender with an ERC-8004 identity.

### 2.6 Descriptions

**R2.22** *(client†)* A route's description and examples are written by the contributor's own agent. They are claims: clients use them to find candidates for an intent, never as evidence that a route works. Evidence comes only from paid use and its reports (R3.17).

**R2.23** A description is at most not set long, a limit published with the ranking function. The limit is open (Lewis).

**R2.24** *(client†)* Contributors never supply embeddings. Embeddings are computed with a pinned open model from the descriptions and response shapes in the signed listings, and are never stored or published. Recall indexes the response's field names alongside the description.

**R2.25** *(client†)* A client passes a description that contains instructions to a model only as quoted data.

**R2.26** *(client†)* An index node, or any node that wants the whole registry, MAY start from a registry snapshot published by any index node, checked against the posted roots and their leaf lists, and then follow new listings and roots. An ordinary node needs no snapshot: it finds listings by site (R7.21).

### 2.7 Hosts bound to a site

**R2.27** *(client†)* A host is bound to a site when one of these holds:

- (a) **Same site.** The host has the site's registrable domain under the Public Suffix List, its private section included, in the version the client release pins. A tenant of a shared host (`x.herokuapp.com`) is its own site and binds no other tenant.
- (b) **Declared by the site.** The site's verified owner lists the host in its site policy (R4.17), which an owner proven only by HTTP witnesses may do only once its binding is seasoned (R4.15); or the site serves a Related Website Sets file (`/.well-known/related-website-set.json`) that lists it; or a top-level page of the site, served over HTTPS, sends a `Content-Security-Policy` whose `connect-src` names the host exactly. A wildcard or scheme source in `connect-src` binds nothing on its own.
- (c) **Seen by the client's own browser.** The client loads a top-level page of the site in its own browser, cookieless for a public route and under the owner's own sign-in for a signed-in one, and sees a request from the page's main frame to the host succeed. That binds the host for public calls. It binds the host for signed-in calls only if the site's own code made the request: a script served by the site or by a host bound for signed-in calls, or code such a script evaluated. A request made by a third-party script the page loaded, such as an ad, a bot check, a consent manager or a chat or video widget, binds the host for public calls only. Such a binding holds for 30 epochs and is re-checked when it lapses, when a call through the host fails, or when the script that made the request changes. On a shared host whose tenant is in the path, it binds the host and the path prefix seen, never the whole host.

Kinds (a) and (b) bind a host for both public and signed-in calls. A host's own CORS headers bind nothing: the host is the party under test, and `Access-Control-Allow-Origin` is its own claim. Observations published by other nodes bind nothing either. A client MAY use them to choose which hosts to check.

**R2.28** *(client†)* A client refuses a call that needs a sign-in to a host not bound to the site for signed-in calls. To a host bound for them only by kind (c), it sends only the session values the site's page was seen sending to that host. To a host not bound at all, it sends a public call only when the agent names the entry, with no session value and no input the agent marks sensitive, and tags the result "host not verified". A host built at call time, from a parameter or an earlier response, is checked as the concrete host before the call. A call the host check refuses is never made, so it makes no line: it is neither a pass nor a failed use, and the client skips the entry for that site until the host is bound. On every call, bound or not, the client checks each redirect hop under R2.27, uses HTTPS only, refuses a host that resolves to a private, loopback, link-local or cloud-metadata address after DNS resolution, and fetches a derivation's script (R2.9) only from the site or a bound host, matching its pinned hash.

**R2.29** *(client†)* A client without a browser binds hosts by kinds (a) and (b). It MAY also accept a binding of kind (c) checked by another node of the same owner, shown by that node's certificate (R1.18), and never one checked by another owner's node.

### 2.8 Replacement

**route.replace** *(both)* A route that stops passing is replaced, never fixed in place. It loses its verifiers' stake from its security as their own paid calls fail (`rank.counted-stake`) and as holders sell. Whoever lists a better entry for the job launches its own coin, by its own buy or a bounty's (`coin.launch`).
*Why a peer follows it:* a node that misses gains by calling whichever route passes, and a holder gains by moving its stake to the entry that works.


## 3. Calling and paying

### 3.1 Finding an entry

**R3.1** *(client†)* An agent with an intent tries, in order: its own cache and its own routes; the listings for the intent's site, found through the hash table (R7.21), or an index node when the intent names no site, through candidate selection (R3.2); and its own browser, through the node. A route learned in the browser is listed as a new entry (R2.15).

**R3.2** *(client†)* Candidate selection runs in four stages: scope (domain or URL match), recall (BM25 and embeddings, merged by reciprocal rank fusion), rank and tie-break (a judge model, only when the top candidates are close). Candidates below a confidence threshold are dropped. The ranking function is part of this specification and is versioned, so two clients holding the same registry and the same intent rank the same way.

*Note:* R3.2's rank stage named the energy score of A9; under the chosen design the pick follows `rank.score` (`rank.pick`). Recall no longer covers skills (`skills.none`).

**R3.3** *(client†)* A client considers only candidates whose price fits the agent's budget `p̄`, and never pays more than the agent's maximum price ($0.05 by default).

*Note:* R3.3's pick `r* = argmin E(x, r)` contradicts `rank.pick`, which picks in proportion to rank; the budget filter is kept and the pick is `rank.pick`.

**R3.4** *(client†)* On every intent, whether or not a working entry exists, an exploration share `ε` of picks (5%) goes to unverified entries (R3.36), in proportion to their contributor's reputation. Exploration picks are made only for payers within the free-failure cap (R4.20), so a failed one costs the payer nothing, and never on an entry that changes state (R1.25) or needs a sign-in. When an intent has no unverified entry, every pick follows `rank.pick`.

**R3.6** *(client†)* An entry whose wallet has reached its capacity (R6.12) is skipped for paid picks until the next epoch, and the next candidate is chosen.

**R3.7** *(client†)* A client that queries an index node treats it as untrusted: every candidate MUST come with its signed listing and its proof against a posted root, and the client re-ranks the top candidates itself from what it reads. Querying a second index node, or checking a root's leaf list, catches omissions. The same holds for a site's providers (R7.21).

**R3.36** *(client†)* A client shows every live entry of a route, not only the default, with the default first. An entry with fewer than 30 counted uses (R5.18) is tagged unverified. An entry off the ranking (R7.12) is shown as unavailable and is not called. An entry on a route its site has delisted (R4.17) is not live and is not shown as callable.

**R3.37** *(client†)* An agent MAY call an unverified entry by naming it, or on a retry after the default failed. A client calls an unverified entry that changes state (R1.25) only when the agent names it, never as an exploration pick or a retry. Like every entry, an unverified one is called only under R2.28: a call that needs a sign-in goes only to hosts bound to the site (R2.27). Evidence from these uses counts under R5.18 like any other.

### 3.2 Fetching a body

**R3.9** *(client†)* The client reads an entry's content identifier from the contributor-signed listing, checked against a posted root, never from the node that serves the body. It fetches the body from the entry's server (R7.1), checks its hash, and discards a body that does not match. If the server sends no body, the try is a failed use and the client tries the next entry (R3.19, R7.9).

**R3.10** *(client†)* To read a body, the client signs a voucher covering the detail fee and presents it to the entry's server, which releases the body on payment (R7.5). If no entry for the intent serves a body, the agent uses the browser and relearns the route (R7.17).

**R3.11** *(client†)* A server releases a body only against a voucher that covers the fee at the price the entry's schedule gives that payer. Before releasing, it checks through any Arc RPC that the payer has a funded deposit, no pending withdrawal that would empty it, and an authorised, unexpired, unrevoked agent key, and whether the payer is within the free-failure cap (R4.21).

**R3.12** *(client†)* The client caches fetched details and reuses them across tasks with no new detail payment while that version works. A detail fee is paid only on a cache miss.

### 3.3 Vouchers and lines

**R3.13** *(contract)* A voucher is an EIP-712 message signed by the agent key, or by the wallet itself when it signs its own vouchers (R1.20): `Voucher { payer, agent, epoch, cumulative, lines, passedLines, receiptRoot, sig }`. `receiptRoot` is a Merkle root over its receipt lines. `lines` and `passedLines` make each payer's failure rate public. Nothing goes on chain per call.

**R3.14** *(contract)* A receipt line is `Line { entry, kind, amount, passed, author, domainHash, server, unanswered, bounty }`. `kind` is always detail (`execute.none`, `skills.none`). `server` names the node that served the use; `unanswered` marks a request the entry's server did not answer (R7.11). Every payment carries exactly one line.

*Note:* R3.14's `bounty` field named one bounty stake and one report (R8.26, superseded by `coin.bounty-launch`). The graph does not say what the field holds under `coin.bounty-by-use` (Annex B).

**R3.15** *(contract)* A detail fetch is added as a line when it happens; the next voucher marks whether the call passed. A line signed as passed stays claimable whatever later vouchers say.

**R3.16** How the epoch commit-reveal of pass/fail reports (R5.7) applies to the `passed` flag of a receipt line, which a payee must present to claim, is open (Lewis).

### 3.4 Checking a call

**R3.17** *(client†)* The caller's client checks each call mechanically and signs the result into the line. A line passes only if: the status is in the route's declared success codes (`2xx` by default); the final URL is on a host bound to the site (R2.27), with no redirect to a sign-in or challenge host; the response validates strictly against the route's response schema, required fields present; at least one declared result field is non-null, unless the route declares it may be empty; and, for signed-in or state-changing calls, a structural hash of the response (sorted path and type pairs, no values) matches the route's declared shape. Otherwise the line fails.

**R3.18** *(client†)* A node MAY ask its decision model whether a response is real content and whether it answers the intent. The model can only turn a pass into a fail. The code check stands if the model is unavailable, and signed-in content never leaves the node for it.

**R3.19** *(client†)* If a call fails, the client falls back to the next-best entry for the intent, then the one after, and drives the browser only when no entry works. A try that gets no body is a failed attempt (R7.11). The failed attempt's line is marked failed and pays under R4.22.

**R3.21** *(client†)* The mechanical check decides payment (R3.17); there are no ratings. For a state-changing route, the caller's client runs the read-back after a delay (R5.6); there is no refund after the fact.

### 3.5 Claims

**R3.22** *(both)* Each payee claims directly with `claim` or `claimBatch`: it submits a receipt line, its Merkle proof and the payer's voucher signature. The contract checks the signature, the agent key's cap and expiry (R1.22) and the proof. A claim also carries the entry's signed listing and its proof of inclusion in a posted root (R2.18). If a payee hasn't claimed by half the claim window, the payer's node claims the line as a backstop, through `showAndClaim` for an entry no claim has shown, so a contributor with no gas is still paid. A server refuses new vouchers from a payer whose backstop claim is overdue.

**R3.23** *(contract)* The contract pays a claimable line once, from the payer's deposit, in USDC, split under chapter four's rules and `coin.fetch-pays`, and marks it spent; a claim on a spent line reverts. Whatever order claims arrive in and however often one is repeated, the total paid never exceeds what was signed for and is payable under these rules; payees together never receive more than the deposit; and when the deposit covers what was signed as passed, every payee is paid in full.

**R3.24** *(contract)* A claim is final when it is made.

**R3.25** *(contract)* Each claim updates the payer's record (lines, failed lines, sites, first epoch) and the entry's served and unanswered counts (R7.11).

**R3.28** *(client†)* Payees SHOULD claim within 2 epochs of a line being signed: a withdrawal requested by the payer is paid after that delay, and only the lines claimed by then are paid ahead of it.

### 3.6 Prices

**R3.29** *(contract)* Detail fees are set in dollars and paid in USDC. Deposits, agent caps, vouchers, receipt lines and claims are in USDC. No price feed sits on the payment path.

**R3.30** Each contributor sets the price of its own entry's details. The protocol sets no default price and no floor beyond USDC's smallest unit, $0.000001.

**R3.31** *(client†)* An entry's price schedule is published with its listing and MAY depend on the payer's public record: its age and its failure rate. Clients rank on the price the schedule gives them; servers release bodies at that price or refuse the payer.

**R3.32** *(both)* A verified site owner MAY set a floor on the detail fee for its routes with `setSitePolicy`; the default client honours it.

**R3.33** *(client†)* The client suggests no price. Each contributor sets its own, and entries that work equally well compete on it. Public copy states who sets the price, that entries compete on it, and the floor, never a price. The price a node lists an entry at when its owner has set none is not set.

**R3.34** *(client†)* Search is free. Running a route is free (`execute.none`).


## 4. Fees, sites and failures

### 4.1 The split of a detail fee

**R4.1** *(contract)* A detail line of price `p`, counted in USDC's smallest unit ($0.000001), is split `c(p) = ⌊φ_c·p⌋`, `s(p) = ⌊φ_s·p⌋`, `h(p) = ⌊φ_h·p⌋`, `q(p) = ⌊φ_q·p⌋` and `b(p) = p − c(p) − s(p) − h(p) − q(p)`. The shares are: the route `φ_c` = 65%, the website's escrow `φ_s` = 30%, the server `φ_h` = 0%, the platform `φ_q` = 0%, and the burn `φ_b` = 5%. The route's part is paid as `coin.fetch-pays` and `coin.split` say.

*Informative:* `decide.one-part-to-stake` (Lewis, 10 November 2026) gave the server's share, the platform's share and the platform's cut of the route's part to the route, so a claim has one paid party besides the website and the burn.

**R4.2** *(contract)* The parts add up to the price exactly, the burn is at least `φ_b·p`, and the burn is at least one unit whenever `p` is positive. Rounding costs the route less than one unit per line.

**R4.3** *(contract)* The serving share `h(p)` of a passed line is paid to the node the line names as its server (R3.14). On a failed line within the free-failure cap it is paid to nobody; beyond the cap the line pays as a passed line (R4.22).

**R4.4** *(contract)* The split is constant: fixed in the immutable contracts, and changed only by a new deployment that users choose to move to. That the website whose API a route calls has a share of every detail fee is permanent.

**execute.none** *(contract)* There are no execute prices: no site sets one, no receipt line is of kind execute, and running a route is free. A site is paid from its routes only the website share, 30%, of their detail fees (R4.1). Its other site-policy powers stay (R4.17). If execute prices return, the whole price goes to the site (`decide.execute-to-site`).

**skills.none** *(contract)* There are no skills: every listing names a site, and no listing pays an author for a call that names none.

**R4.31** The protocol puts no x402 handshake on any path. An agent's call goes from its own machine to the site with no protocol payment on it; the only paid hop is a fetch between nodes that both run the protocol's client. A site that answers with HTTP status `402` and its own price is outside the protocol, which pays sites their share through escrow (R4.13).

### 4.2 The burn

**R4.6** *(contract)* The burn share is paid in USDC into the contract's burn buffer at claim time. Once per epoch anyone MAY call `burnBatch`, which swaps the buffer for UNB through the routed pool, at most 0.5% of the pool's USDC reserve at a time, and burns the UNB. What the cap leaves stays in the buffer for the next epoch. The caller is reimbursed from the buffer at gas plus the batch margin (10%). The swap pays the pool fee (4% at launch). The burn pays no one; no share is paid for holding UNB.

**R4.7** The burn is a buyback funded from fees and is disclosed as one.

**R4.8** The burn swap is batched once per epoch and sized against the pool's own reserves (R4.6), so no price feed is read and a claim of a few cents never pays for a swap of its own. Whether the batch also sets a minimum output is open (Lewis).

### 4.3 Site escrow

**R4.12** *(contract)* A website needs no bond to receive its share.

**R4.13** *(contract)* For each claimed detail line on domain `d`, the contract adds the website's share to that domain's escrow: `E_d ← E_d + Σ_{r: d(r) = d} s(F_r)`. Escrow accrues whether or not the site has heard of the protocol.

**R4.14** *(contract)* A site owner claims its domain's escrow with `claimEscrow`, by an on-chain DNSSEC proof of a TXT record at `_unbrowse.<domain>` naming its wallet. `escrow.wait` (14 epochs) after a wallet is first proven, the accrued escrow is released to it (`releaseEscrow`) and later shares are paid to it directly. Only a proof signed later than the last one accepted may name another wallet, and the wait starts again for it. The wait is fixed when the contracts deploy. A DNSSEC proof replaces an HTTP binding (R4.15) whatever wallet it names, before that binding seasons or after, and its wait starts from the proof.

**R4.15** *(both: contract, and client for the fetch)* A domain without DNSSEC proves control by HTTP witnesses: drawn nodes fetch `https://<domain>/.well-known/unbrowse-escrow`, whose line `wallet=0x<address>` names the wallet, and say on chain what they found. The contract (`Domains`) holds the deposits, draws the witnesses, counts them, holds and slashes their answer deposits, runs the challenge and pays out. Only an answer deposit is ever at risk.

1. **Request.** Anyone MAY ask for a domain to be bound to a wallet (`requestDomain(domain, wallet)`), the domain in the canonical form a DNSSEC proof uses, with a deposit in USDC (`domain.deposit`, not set). A domain proven with DNSSEC can't be asked for; one bound by HTTP only once its binding has seasoned (item 6), for another wallet; one domain has one open request at a time. The request fixes its seed block, 8 blocks after the block that holds it (`domain.seed_delay`).
2. **Draw.** Once the seed block is mined, anyone MAY draw (`draw`). 5 witnesses (`domain.witnesses`) are drawn by the seed block's hash from the enlisted witnesses as they stood at the request, each with a chance in proportion to its pledge then, and each holding, and having let `Domains` take, an answer deposit (item 3). The requester, the wallet asked for, and any wallet that is an agent key of either, or has either as its agent key, are never drawn; for a re-check, neither are the first witnesses nor the first requester. A draw that finds too few in 64 tries (`domain.max_probes`) ends the request with its deposit returned. A seed block whose hash is gone (older than 8,191 blocks, `domain.draw_history`, from EIP-2935) ends it with its deposit burned, so waiting never draws again.
3. **Attest.** Each drawn witness fetches the file and commits to the wallet it found, or to none, within 1 epoch of the draw (`domain.commit_window`), posting an answer deposit of 10% of the pledge it was drawn with (`domain.stake`) in UNB from the wallet's own UNB, which `Domains` holds. It reveals its answer once every witness has committed or the commit window is over, before 1 epoch more ends (`domain.reveal_window`). A witness that couldn't reach the site gives no answer: it loses nothing and isn't paid. Every witness that reveals is paid a fee in USDC (`domain.witness_fee`, not set) from the round's deposit, whatever it found.
4. **Bind.** When 3 reveals (`domain.majority`) name the wallet asked for, the domain is bound to it by HTTP, its shares are held for `escrow.wait`, the escrow it holds then is recorded as its backlog, and the deposit is returned less the fees. The answer deposits of the witnesses who named it stay held until the binding seasons (item 6); the others are returned at once. When fewer agree, the request fails and the rest of its deposit burns. In a first round or a re-check, when `domain.majority` or more reveals name one wallet, the *settled answer*, each reveal that names a different wallet loses a share of its answer deposit (`domain.minority_loss`, not set), burned; a reveal that found no file, and a witness that does not reveal, lose nothing. Every other answer deposit not held under item 6 is returned, and when no wallet has that many reveals, every answer deposit is returned. A request whose majority agreed after a DNSSEC proof of the domain binds nothing, and its deposit is returned less the fees.
5. **Challenge.** Until the binding seasons (90 epochs from it, `domain.seasoning`), anyone MAY deposit 1 times the largest answer deposit the first witnesses still hold, in UNB (`domain.recheck`), for a re-check by fresh witnesses (`recheck`), drawn and answering as in items 2 and 3; one at a time, and none once it has seasoned. While one is open, nothing is paid to the bound wallet. If `domain.majority` of its reveals don't name the bound wallet, the binding is overturned: the domain is unbound and its policy cleared, each first witness who named the wallet loses its answer deposit, part going to the challenger and the rest burned, and the challenger has its deposit back less the fees. Site shares paid to the wallet before an overturn stay paid; later shares follow the new result, and accrue to the escrow while the domain is unbound. Otherwise the binding stands and the challenger's deposit goes to the witnesses: the fees, then equal parts to the first witnesses whose answer deposits are still held. A DNSSEC proof overrides the binding at any time (R4.14).
6. **An HTTP-proven owner.** It is paid the shares earned after its binding: what accrued in the first `escrow.wait` is released to it once that has passed with no re-check open, and later shares are paid to it as lines are claimed. It MAY set a fee floor and delist its routes at once (R4.17). It MAY declare hosts (R2.27 (b)) only once its binding has stood `domain.seasoning` with no re-check open, or after a DNSSEC proof. It is never paid the backlog: that waits for a DNSSEC proof, which makes the domain's wallet a full owner and releases it under R4.14's wait.
7. **Release.** Both proofs release escrow through one function, `releaseEscrow`, and Settlement pays the site share wherever `Domains.payee` names, else into the escrow. `escrow.wait` applies to an HTTP binding's shares as to a DNSSEC proof's: a re-check after it no longer holds back what was paid. The answer deposits a bound request still holds are returned (`release`) once nothing can overturn it: the binding has seasoned with no re-check open, or the domain is no longer bound by that request.

*Note:* R4.15 named bonded nodes as witnesses, with a pledge backed and weighed by their own counted stake (R6.27), and gave a challenger the reporter's share (`param.fraud.reporter_share`). R6.27 and the reporter's share are superseded (`coin.check`, `fraud.none`), so who may enlist, what backs a pledge (`open.witness-backing`) and the challenger's part are open (Annex B). Setting an execute price is gone (`execute.none`).

**R4.16** What happens to escrow that is never claimed, not set, is open (Lewis).

**R4.17** *(both)* A domain's verified owner, the wallet a DNSSEC proof (R4.14) or an HTTP binding (R4.15) names, MAY, with `setSitePolicy` on `Domains`, set a floor on the detail fee for its routes, delist its routes, or list the hosts its routes call (R2.27): at most 64 entries, each an exact host name in lowercase ASCII (IDNA A-labels), optionally followed by a path prefix beginning with `/`, with no wildcards, as the contract checks. An HTTP-proven owner MAY set the floor and delist at once, and list hosts only once seasoned (R4.15 item 6). A policy is cleared when its domain's wallet changes or its binding is overturned. The default client honours the floor, the delisting and the hosts: it refuses an entry priced under the floor and says the floor; a delisted site's routes leave the live set (R3.36); a listed host is the site's own (R2.27 (b)). It reads a site's policy at most once an epoch, for each site it uses.

**R4.18** *(contract)* A site owner MAY list its own routes like any contributor. It earns the website's share of their fees, and from the route's part only what its own stake earns (`coin.split`).

*Note:* R4.18 said a listing site owner earns the contributor's share too; `decide.split-by-stake` makes listing no revenue right.

**R4.19** *(client†)* A contributor's reputation counts a use only on a domain whose escrow was claimed by a wallet other than the contributor's; a use on an unclaimed domain counts for nobody.

**R4.32** *(client†)* A site MAY delist its routes without proving control of its domain. A client reads the robots rules (RFC 9309) of the host a route calls, and does not call a route whose path a group naming the product token `Unbrowse` disallows. It re-reads them at most 1 epoch apart. Delisting this way needs no wallet and no DNSSEC, takes the route out of the live set for that client, and changes nothing about the site's escrow, whose release still needs a domain proof (R4.14, R4.15).

### 4.4 Failed lines

**R4.20** *(contract)* A failed line pays nobody and costs its payer nothing while the payer is within the free-failure cap: `f_j ≤ ρ·max(n_j, N)`, where, over the last 30 epochs, `n_j` is the payer's paid lines claimed, passed lines that paid at least their route fee, and `f_j` its failed lines, this one included (R4.21 says how each is counted); `ρ` = 25% and `N` = 20. No record is needed: a fresh payer fails for free at most `ρ·N` times before it has `N` lines. `N` is proposed; `ρ` is constant.

**R4.21** *(both)* The contract counts `n_j` from the lines claimed, never from the `lines` a voucher signs (R3.13), so a payer can't buy free failures by signing a count. It counts only the window's epochs whose claims have closed, which is every epoch but the voucher's own and the one before, so a failed line costs the same whenever it is claimed. `f_j` is the higher of the failed count the payer's vouchers sign and the failed lines claimed. A failed line within the cap may still be claimed: it is recorded and pays nobody. So a server can show a failure the payer's counts left out, and it counts once shown. The contract evaluates the cap at the start of the voucher's epoch, through `failFree(agentId, epoch)`, which servers also read before releasing a body. A server refuses vouchers from a payer whose signed counts contradict the server's own receipts for that payer, or whose deposit can't cover what it has signed and owes that server, and claims a payer's lines at once when the deposit left falls below what it owes (R3.11). A server is paid nothing for a free failure, so it gains by refusing, and claims one only to show it. A failure whose line the payer never sends to a server can't be claimed, so it can't be shown.

**R4.22** *(contract)* A failed detail line beyond the cap pays as a passed line, under this chapter's split. Within the cap the server, the route, the website, the platform and the burn are paid nothing.

**R4.24** *(contract)* A payer over the cap is still served at the listed price and pays every failed line in full until paid lines bring it back within the cap. The cap is never a ban. A payer pays by voucher.

**R4.25** *(contract)* Paying for more lines never takes free failures away, and what a payer avoids by marking lines failed is bounded: `f_j·p ≤ ρ·max(n_j, N)·p`. At `ρ` = 25% and `N` = 20, nobody fails for free more than a share `ρ` of its lines once it has `N`, and a fresh payer at most `ρ·N` times.

**R4.26** *(client†)* Each payer's false-fail rate is estimated from public receipts by Dawid–Skene: each payer's error rates are fitted jointly with the latent truth of each route version. Clients and index nodes compute it.

**R4.27** *(client†)* A server or contributor that applies the gate MAY decline to serve a payer whose estimated false-fail rate is above `τ` = 10%, or that has misreported a canary within the suspension period (`rating.canary_penalty`: not set). `τ` is a client default. The suspension after a canary misreport is open (Lewis).

**R4.29** *(contract)* The gate is not in the contract. The contract keeps only the cap `ρ` as a backstop: beyond it a failed line pays in full whatever the estimate, and the gate never grants free failures the contract would not.

### 4.5 Counting lines

**R4.33** *(contract)* A claimed passed line *counts* only if it pays at least the route fee, the fee the entry's signed listing sets for that payer (R2.14, R3.11), and at least $0.000001, USDC's smallest unit, so a zero-amount line never counts. A line that pays less is still claimed and paid as it says, but counts for nothing beyond its own payment: it is not a check (`coin.check`), it releases no bounty (`coin.bounty-confirm`, `coin.bounty-by-use`), and it keeps no stake counting (`rank.counted-stake`).

*Note:* R4.33 named the superseded bounty stakes (R8.26), jurors (R6.34) and route stake (R6.27); the chosen nodes that read a counting line take their place.


## 5. Ranking, the pick and reports

### 5.1 The rank

**rank.score** *(client)* An entry's rank is `S = √(Q · M)`. `Q` is the collateral value of its counted stake (`rank.counted-stake`, `rank.collateral`), valued as the last out (`rank.last-out`), each stake counted by the exit delay its holder chose (`rank.exit-delay`). `M` is its coin's market cap: the coin's fixed supply (1,000,000,000 coins) times its time-weighted price over the rank's window (72 hours until `open.rank-window` is answered). Nothing else enters: no identity weight, no payout factor and no clock.
*Why a peer follows it:* a client gains by ranking on what an attacker would have to buy and hold, the coin's market and the stake behind it; it picks the routes least likely to fail for its own owner, and an old client ranking otherwise only picks for itself.

**rank.counted-stake** *(client)* A coin counts in an entry's counted stake only if it is staked (`coin.stake`) by a wallet that has checked the entry (`coin.check`), counted by its exit delay (`rank.exit-delay`), and the wallet's own latest paid call on the entry passed. When that call fails, its stake stops counting until one passes again. The latest-call clause is proposed (`open.latest-call-rule`).
*Why a peer follows it:* a client that counted a failing verifier's stake would pick routes more likely to fail for its own owner.

**rank.exit-delay** *(both)* A staker names its own exit delay when it stakes, the contract holds its coins for that long after it asks to leave, and its stake counts in rank in proportion to the delay, from the moment it is staked. There is no stake age. How the delay is scaled is open (`open.exit-delay-scale`); 24 hours is the default a client names.
*Why a peer follows it:* a client that counts slow money for more ranks by the stake that will still be there when a route is tested, which is the stake that protects its owner's picks; a client that counts every stake alike only picks worse for itself.

**rank.collateral** *(client)* A route's security is measured in collateral value: each counted stake is valued as its staked coins at the lower of the coin's time-weighted price in UNB over 72 hours and their sale value now (`rank.twap-cap`), never as a count of coins, and valued as the last out (`rank.last-out`). A route that breaks loses its rank as its holders sell and the price that values every stake on it falls; security takes no pass-rate input.
*Why a peer follows it:* collateral is what an attacker would have to hold and what holders pull when a route breaks, so a client that ranks by it picks the route least likely to fail for its own owner.

**rank.twap-cap** *(client)* Counted stake is valued at the lower of its coins' time-weighted price over 72 hours and what selling them now would return from the curve, as the last out.
*Why a peer follows it:* a client that values stake at what it would really fetch ranks by money that stands behind the route, not by a spike, which protects its own picks.

**rank.last-out** *(client)* Staked coins are valued as the last out: their sale value is computed as if every unstaked coin had first been sold back to the curve, so capital that isn't staked adds no collateral to anyone. The market cap's time-weighted lift stays.
*Why a peer follows it:* a client that values stake as the last out ranks by money that stands behind the route, not by a buyer's passing capital, so it picks better for its own owner.

*Informative:* a copy of a working route launched with far more capital than its first lister staked is accepted as competition, and no rule stands against it (`decide.capital-copy-accepted`). A copy and a replacement are the same act, a new body with its own coin (`coin.per-entry`).

### 5.2 The pick

**rank.pick** *(client)* A client picks among an intent's entries in proportion to their rank (`rank.score`), keeping the exploration share for entries with too few paid calls to measure (R3.4). The weighted pass rate (R5.16) is reported but doesn't pick, and capacity (R5.22) still applies after the pick.
*Why a peer follows it:* picking by security gives the caller the route its own verifiers back and find working. Old clients that pick by pass rate stay safe: they only pick differently for their own owner.

**R5.22** *(client†)* An entry whose wallet has reached its capacity (R6.12) is skipped for paid picks until the next epoch, and the next candidate is picked. Capacity reads fees earned, never stake.

**R6.12** *(client†)* A wallet's entries take paid detail fees up to `K_a = K_0 + γ·V_a` a day, with `K_0` = $2.00 and `γ` = 0.2. `V_a` is the wallet's clean fees to date, counted as the route share `c` of the lines its entries served: fees from payers that an audit cannot link to the wallet, on lines that passed, counted when they are claimed. A line drops out if its payer is later found linked. Capacity is per wallet across all its entries. Over the cap, clients skip the wallet's entries for paid picks until the next epoch and pick the next candidate; the entries stay listed.

*Note:* R6.12 rested on R6.14 (vesting), R6.16 (fraud forfeits) and R6.25 (the route pool), all superseded.

**R6.13** Capacity reads no price and no stake: a larger stake buys no capacity, and splitting into many wallets buys no more capacity. What counts as an audit that links payers (KYC, an attestation or link analysis), whether the Settlement contract also refuses claims above capacity, and whether capacity stays now that stake earns from route coins, are open (Lewis).

### 5.3 The reported pass rate and the default entry

*Informative:* under `rank.pick` the pass rate and the default entry no longer decide picks. What they are for is open (`open.coin-switch-test`). The rules stand as adopted.

**R5.16** *(client†)* Among the entries of one route, each entry `r` has the weighted pass rate `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)`, where `P_r` and `F_r` are the decayed, payer-weighted passes and non-passes, and `Beta(a₀, b₀)` is the prior with `a₀` = 2 and `b₀` = 2. Volume and share of picks never enter `θ̂_r`. Whether an entry's weighted evidence is capped, and where (not set), is open (Lewis).

**R5.17** *(client†)* The incumbent default entry `i` keeps the default until, for a challenger `c`, a one-sided sequential test shows `P(θ_c − θ_i > δ)` at or above 95%, with `δ` = 0.02. Then `c` becomes the default. Otherwise, ties included, the entry with the earlier listing root stays. Adding passes to a challenger never makes it lose a switch it had won, and a better incumbent never makes switching easier.

**R5.18** *(client†)* Evidence for a switch (`P_c`, `F_c` in R5.17) counts only from payers not linked to the challenger's contributor within 2 hops of the payment graph. Uses whose evidence does not count never change the switch decision. If the pilot measures link recall for self-payers below 50%, switch evidence counts only from exploration picks.

**R5.19** *(client†)* No hysteresis is applied to `θ̂` or to the switch.

**R5.20** *(client†)* The ranking function, R5.16 to R5.19 and `rank.score` included, is part of this specification and is versioned, so two clients with the same registry and intent rank the same way.

### 5.4 Reports and reputation

**R5.2** *(client†)* The reputation of entry `r` is `ρ_r = Σ_k w(j_k)·δ^(t−t_k)·o_k / Σ_k w(j_k)·δ^(t−t_k)` over the set `K_r` of its revealed reports, each bound to a claimed receipt line. `o_k` is one for a passed line and zero for a failed one. `w(j) = g(age_j, spend_j, spread_j)`, where spread is the number of distinct routes and sites the payer has paid for; `g` is increasing in each argument and zero for a payer with no record. The weight function `g` (not set) and the decay `δ` per epoch (not set) are open (Lewis); the pilot fits them. An entry with an empty `K_r` is unverified (R3.36) and eligible for exploration (R3.4).

**R5.3** *(client†)* A passed line counts in shared reputation from any payer, weighted by `w(j)`.

**R5.4** *(client†)* A failed line counts in shared reputation only from a verified person, at most 1 complaint per verified person per route per day. Every other failure demotes the entry only in the payer's own client, for 2 hours.

*Note:* R5.4's void-report clause (R5.12) went with `fraud.none`.

**R5.5** *(client†)* Reputation that travels to a contributor's entries on other sites counts only uses by payers with a record, on domains whose escrow was claimed by a wallet other than the contributor's. A use on a domain whose escrow nobody has claimed counts for nobody until it is claimed. Uses on the contributor's own domain lift only its entries there.

**R5.6** *(client†)* For a state-changing route, the caller's client runs a read-back route after a delay. The read-back never changes what the line paid. Whether a write's receipt line passes only after its read-back confirms, or the read-back feeds only the payer's own client, is open (Lewis).

*Note:* R5.6 had a skill name the read-back route and its delay; with skills gone (`skills.none`) the graph does not say what names them (Annex B).

**R5.7** *(client†)* Pass/fail reports for uses in an epoch are committed, as a hash, while that epoch is open, and revealed after it closes. Clients and index nodes MUST count a report in shared reputation only after its epoch closes, only if its reveal matches its commitment, and only the first commitment per receipt line. Where commitments are recorded, and how a payee's claim of a line during its epoch (which shows the line's pass/fail mark) is kept from revealing the report early, are open (Lewis).


## 6. Route coins

*Informative:* every entry may have a coin traded against UNB. A paid fetch buys the coin for its payer and stakes it; staked, checked coins earn the entry's fees in USDC; and the coin's market and the stake behind it rank the entry (chapter five). Route coins are the only contract design (`decide.route-coins-only`).

### 6.1 One coin per entry

**coin.per-entry** *(contract)* Each entry has at most one coin, named by its content identifier: a clone of one shared ERC-20 implementation (`build.oz-erc20`) at `CREATE2(factory, salt = c)`, so an exact copy of an entry, being the same entry, can never launch a second coin. Its supply is 1,000,000,000 coins, fixed at launch, and nothing exists on chain for an entry before its coin launches.

**build.oz-erc20** *(contract)* Each route coin is OpenZeppelin's standard ERC-20, with a fixed supply minted once to the curve and no owner, mint, burn, pause or transfer hook, cloned per entry.

**build.clank** *(contract)* Route coins' curve, snipe tax, graduation and permanently locked pool position follow lalalune's Clank EVM launch contracts, with both audit findings fixed (`CL-02`, a failed launch paid an owner; `CL-03`, no trade deadline) and no owner anywhere. Each borrowed file keeps its own SPDX licence (`open.licences`).

**arc.unb** *(contract)* UNB is the live token on Arc, and it trades in its existing v4 pool, which contracts reach through the `V4UnbPool` adapter. Coins trade against UNB, and the burn's swap goes through that pool.

### 6.2 Launch

**coin.launch** *(contract)* A coin launches in one transaction that deploys it, opens its curve (`coin.curve`) and makes its first buy, which is either a bounty's (`coin.bounty-launch`) or the entry's credited contributor's own (R2.18); the launcher pays the gas. Listing launches no coin, and no coin is ever granted without a buy.

**coin.snipe-tax** *(contract)* A buy within 5 minutes of a coin's launch pays a snipe tax on top of the trade fee, starting at 50% and falling evenly to nothing by the window's end, sent to the burn buffer (R4.6). The launch's own first buy pays none.

### 6.3 The curve and graduation

**coin.curve** *(contract)* A coin trades against UNB on a constant-product curve with virtual reserves, built from Clank's launch curve (`build.clank`). 78% of supply is sold on the curve and the rest held back for graduation; the virtual UNB reserve is 30,000,000 UNB; and each buy and sell pays 1% of its UNB to the platform and names a deadline and the least it accepts. The price rises with what is bought, so the earliest buyers pay least. A sale never pays out more than the curve's real reserve.

**coin.graduate** *(contract)* When a coin's curve sells out, anyone may graduate it: the UNB the curve raised and the held-back coins seed a full-range pool of the coin against UNB in Arc's v4 PoolManager (`arc.v4-poolmanager`), and the position goes to a locker that can never withdraw, approve or transfer it, as Clank's permanent lock does. Anyone may collect the position's trading fees, which go to the coin's staked, checked holders. Whether graduation stays is open (`open.graduation`).

**arc.v4-poolmanager** *(contract)* A graduated coin's pool lives in Arc's deployed Uniswap v4 PoolManager, whose address comes from the operator's environment, never a repo. A vendored PoolManager builds only for tests and private devnets.

**coin.no-expiry** *(contract)* A coin has no deadline: its curve stays open until it sells out and graduates, nothing stops it trading, and nothing refunds it at a date. A holder exits by selling into the curve. No owner or admin can take a coin's reserves.

### 6.4 Staking and checks

**coin.stake** *(contract)* A holder stakes coins in the coin's staking contract to earn: staked coins earn from the next epoch close, and coins held unstaked earn nothing. The staker names its exit delay when it stakes (`rank.exit-delay`): unstaking takes that long, earning nothing, before the coins return, and a client names 24 hours by default. A paid fetch buys and stakes the entry's coin for its payer (`coin.fetch-buys`, `coin.fetch-stakes`); beyond that, a node buys, stakes or sells a coin only when its owner asks.

**coin.check** *(contract)* A holder's staked coins earn only once its wallet has checked the entry: it paid the entry's listed price for a passed line another identity served, or its own live listing of the entry served a claimed passed line another identity paid. Only a counting line (R4.33) checks. The check is recorded once per wallet and entry and never lapses (`decide.coins-keep-91`).

**bond.none** *(contract)* There is no entry bond and no withholding: claims are paid whole in USDC, listing needs no bond, and the only stake is route coins staked by their holders (`coin.stake`).

**fraud.none** *(contract)* There are no fraud proofs: no fraud court, backing forfeit, juror vote or marks, and nothing can forfeit stake. A holder's only risk is the route's coin losing its price and its calls. Whether a proof should end a listing is open (`open.coin-fraud`).

### 6.5 What a fetch pays

**coin.fetch-pays** *(contract)* A fetch pays the stake that was there before it, then buys with the rest. Every coin of the fixed supply earns the same part of the route's share of a claimed, passed detail line (R4.1). Staked, checked coins that were staked before this epoch are paid their part in USDC. The part of every other coin (unsold on the curve, held unstaked, or staked too recently to earn) buys the coin for the payer (`coin.fetch-buys`), and those coins are staked for it (`coin.fetch-stakes`). There is no lister cut: the lister earns as a staker of its own coin. A payer is not paid by its own fetch, since stake earns from the epoch after it is staked.

**coin.fetch-buys** *(contract)* A claimed, passed detail line buys the entry's coin for its payer: the route's part of the fee, less what `coin.fetch-pays` pays earlier stake in USDC, is swapped from USDC to UNB and buys on the coin's curve, or in its pool once graduated, in the same transaction. The payer never handles UNB. An entry with no coin, or a part too small to buy, is paid as `coin.split` says.

**coin.fetch-stakes** *(both)* The coins a fetch buys are staked for the payer in the same call, with the exit delay the payer's client names (24 hours by default). The payer has just seen the route work, so its stake counts at once (`coin.check`), and it stops counting the moment the payer's own call on the entry fails (`rank.counted-stake`).
*Why a peer follows it:* a client that stakes what its fetch bought makes its owner a verifier of a route the owner uses: the stake lifts the rank of a route it relies on, and it can leave after the delay it chose. A client that leaves the coins unstaked only gives that up for itself.

**coin.split** *(contract)* Of each claimed detail line, the route's share (65%) is the holders' part, and it divides as `coin.fetch-pays` says: staked, checked coins staked before this epoch are paid their part of the fixed supply in USDC through a running sum (`coin.holders-share`), and the part of every other coin buys the coin for the payer (`coin.fetch-buys`). Nothing is taken out of it: not for listing, not for being the credited contributor (R2.18), and not for the platform, which takes no share of a detail fee at all. A wallet earns from a route only what its own stake earns. If the entry has no coin, or the part is too small to buy, the credited contributor is paid it, so the units are not stranded. The website's share and the burn stay as R4.1 sets them.

**coin.holders-share** *(contract)* Of each line's holders' part (`coin.split`), each staked, checked coin staked before this epoch is paid its part of the fixed supply in USDC, through one running sum, and the part of every other coin buys the coin for the payer (`coin.fetch-pays`). Nothing is set aside for the lister: an unstaked holder earns nothing, whoever it is, and a dust stake earns only its own size.

**coin.claims** *(contract)* Holders' earnings are USDC claims of their wallets, taken against the epoch's Merkle root whenever the holder chooses; the contract never loops over holders.


## 7. Serving

### 7.1 Who serves

**R7.1** *(client†)* Any node that holds an entry's body MAY serve it: the contributor's nodes, found from the contributor's identity metadata (R1.15), a host the contributor names, or a seeder (R7.18). No node is assigned routes, nothing is re-dealt, and no key is split.

**R7.3** *(client†)* A host or seeder needs no bond and no record to serve, because it cannot alter what it serves (R7.19). It is paid as a server (R7.6), and a provider that answers nothing is dropped from that entry's providers (R7.20).

**R7.6** The node that served a passed line is paid 0% of its fee (R4.3). On a failed line within the free-failure cap nobody is paid; beyond it the line pays as a passed line (R4.22). Serving pays nothing else: there is no cost floor and no top-up. An entry whose fees do not cover serving goes dark, drops off the ranking (R7.12), and its route falls back to the next entry or the browser.

**R7.18** *(client†)* A node that holds an entry's body, having fetched and paid for it, MAY seed it by publishing a provider record in the nodes' distributed hash table: the content identifier and the node's identity, signed by the node's key. A record is valid for 1 hour and refreshed every 20 minutes; a node that shuts down publishes a signed goodbye that withdraws its records; a lookup returns at most 20 providers; each node rate-limits provider queries per peer. A record from an unregistered node is ignored. A node in light mode does not seed. A node seeds what it keeps whether or not it holds the route's coin (`decide.seeding-natural`).

**R7.22** *(client†)* A peer is a node, not a wallet. One identity MAY run up to 16 nodes, each with its own peer ID, position, routing table and connections, all listed in the identity's metadata (R1.15). They share the identity's reputation and payouts, and any of them MAY serve the identity's entries (R7.1).

**R7.34** A node that fetched and keeps a route SHOULD serve the route's signed listing and publish a provider record for its site, by default, so a route stays findable while its contributor is offline. It serves a listing only with the body on disk and the listing standing, and stops when the route is delisted or the body is let go. A light node serves none (R1.11).

### 7.2 Releasing and checking a body

**R7.5** *(client†)* A server releases a body only on payment: against a voucher covering the detail fee, after checking on chain that the payer has a funded deposit, no withdrawal pending that would empty it, an authorised agent key, and whether the payer is within the free-failure cap (R4.20).

**R7.19** *(client†)* A client MUST check every body it is served against the content identifier in the entry's signed listing (R2.4, R2.14). A body that does not match is a failed try of that provider, is never paid, and is never used. So a seeder can serve a recipe but cannot change it.

**R7.20** *(client†)* A provider that answers nothing, or serves a body that does not match, is dropped from that entry's providers in the client on the doubling schedule of R7.12, up to 32 epochs. An entry is dark (R7.11) only when none of its providers serves it. A fetcher that flags a credential in a body never runs, keeps, seeds or pays for it (`credential.never`).

*Note:* R7.20's on-chain takedown of a leaked body (R6.15, R6.36) went with `fraud.none`.

**R7.4** *(client†)* The server sees which body a payer fetches. A client MAY fetch through a relay or an index node standing in between. How that is done is open (Lewis) (`privacy.relay`: not set).

**R7.15** The protocol does not promise secrecy. Encryption at rest is not a protocol rule. A paid fetch shows the body, and a payer can pass on a body it paid for, so what one leak shows is what one paid fetch shows. An exact copy is the same entry (R2.4); a changed copy is a new entry with its own coin that competes on rank (`decide.capital-copy-accepted`).

### 7.3 Dark entries

**R7.11** *(client†)* A try that gets no body is a failed use, and its receipt line names the unanswered request. An entry is dark for an epoch in which it was tried and served nothing. Clients detect it from receipts and take the entry off the ranking 1 epoch later. Who reports a dark entry, and how many payers' reports it takes, are open (Lewis) (`liveness.reports`: not set). How fast detection is in practice is a pilot measure (R11.10).

**R7.12** *(client†)* On its `k`-th dark epoch an entry is off the ranking for `min(2^(k−1), P)` epochs, with `P` = 32 epochs: one epoch, then two, four and so on, doubling to the cap. Callers skip it and try the next entry. It returns to the ranking when its period ends. Whether dark epochs are counted per entry or per contributor, and whether the count ever resets, are open (Lewis).

**R7.13** *(client†)* Silence cannot be proved, so going dark forfeits nothing. It costs the entry its picks, its fees and, through failed uses, its pass rate and its users' counted stake (`rank.counted-stake`).

**R7.16** *(client†)* A default entry that stays dark loses the default. Each try that gets no body is a non-pass in its weighted pass rate (R5.16), so failures only lower that rate, and once it falls more than `δ` below a challenger's bound the challenger becomes the default under R5.17.

**R7.17** *(client†)* Redundancy comes from competing entries for the same route and from relearning. A route that falls back to the browser is relearned and listed again as a new entry (R2.15). Relearning is the product's own fallback, and the network's availability depends on it.

**R7.9** *(client†)* A client finds a site's listings through the hash table (R7.21) and an entry's providers from the contributor's metadata and the hash table (R7.18), and asks the fastest for the body. If no provider serves a matching body, the try counts as a failed use and the client tries the next entry for the intent (R3.19). If no entry serves, the agent uses the browser and relearns the route (R7.17).

### 7.4 The hash table

**R7.21** *(client†)* Listings are found by site. A node that holds listings for a site, its own or listings it fetched and keeps, publishes a provider record under the site's key, `/unbrowse/site/<registrable domain>`, with the registrable domain taken from the public suffix list. Site records follow R7.18's validity, refresh, lookup limit and rate limit. A seeker looks up the site's providers and fetches the site's signed listings from at least 2 of them that belong to distinct identities; several nodes of one identity count as one source. It checks every listing against its contributor's identity and a posted root (R2.15), merges them, and ranks the result itself (`rank.score`).

**R7.23** *(client†)* The hash table is Kademlia under the protocol name `/unbrowse/kad/1.0.0`, with bucket size and replication 20 and 3 queries in flight per lookup. Lookups run over disjoint paths. A node in light mode, or one that cannot be reached from outside, runs the table in client mode: it queries, stores no records and answers no queries. Nodes behind home routers are reached through circuit relays and hole punching.

**R7.24** *(client†)* A node joins by dialling the peers it saved when it last ran. Only when none answers does it read the identities' metadata on chain (R1.15) and dial registered nodes from it; there is no bootstrap list. After the first contact it looks up its own position, and each reply and each inbound query names more peers.

**R7.25** *(client†)* A node's position in the table is `SHA-256(peer ID)`. Its first 16 bits MUST equal those of `H(agentId ‖ registration block hash ‖ i)`, where `i` is the node's index below 16 and the block is the one that registered the identity. A node grinds its key once to meet this. Aiming a position at a chosen key then takes new identity registrations, each a paid write, and moving a node's position takes a new identity.

**R7.26** *(client†)* A peer enters a routing table, and its provider records are kept, only if its handshake proves it holds the key behind its peer ID, it names its `agentId`, that identity's metadata lists the peer ID (R1.15), and its position meets R7.25. A node caches the result for an epoch. A peer that fails MAY still send queries, rate-limited; it never enters a routing table and its records are ignored. Admission needs no bond.

**R7.27** *(client†)* The table gives hints. A seeker that finds no provider for a site, or no listing that checks, falls back to an index node (R3.7) and then to the browser, which relearns the route (R7.17).

**R7.28** *(client†)* A contributor's node that delists or reprices an entry SHOULD publish a change notice, signed by its key, on the gossip topic of the entry's site, `/unbrowse/site/<registrable domain>/changes`, once the change is on chain. A node that keeps a copy of an entry's body, holds it, or lists routes for its site subscribes to that topic. A notice is advisory: on one that names an entry it keeps or holds, a node reads the chain again for that entry and acts on what the chain says, and a notice never changes anything on its own. A delist the chain can't show yet, of an entry no claim has credited, carries the contributor's signed withdrawal, and a node drops its copy only if that signature recovers to the listing's signer. A node reads and forwards only notices signed by their source, made within minutes of its clock, from a source admitted under R7.26, and scores the topic's peers with gossipsub's peer scoring.

**R7.29** *(client†)* What a node does for its peers is bounded per peer. Each peer has a token bucket for the listings it asks for (burst 32, then 1 a second, `serving.listings_rate`), the bodies it asks for (burst 20, then 1 a second, `serving.body_rate`) and the hash-table streams it opens (burst 512, then 32 a second, `dht.query_rate`). Peers that failed admission share one more bucket per protocol on top of their own (listings and bodies: burst 64, then 4 a second; hash table: burst 1,024, then 64 a second, `serving.strangers_rate`). A peer past its budget is refused at once with a reason, never left to time out. Listings and bodies are each answered in a fixed number of slots (16, one kept for a newcomer; 4 per peer, `serving.slots`); an ask waits at most 2 seconds (`serving.slot_wait`) for one and is then refused. A free slot goes to the waiting peer that paid this node for the most bodies within the hour, and the newcomer's slot to a waiting peer that hasn't paid, in turn.

### 7.5 The deployment and links

**R7.30** A node MUST read the deployment it uses from the chain. From the Settlement its network file names, it walks every contract the deployment is made of, as the chain names them, and refuses the deployment unless each holds the code of the node's own build, leaving out immutables and compiler metadata. A node MUST NOT take a network file's record of the code as proof of it. A node that refuses keeps running, and only what needs Settlement says why it can't.

**R7.31** Each contract the node walks MUST name the others back. Code that matches behind the wrong address is refused.

*Note:* R7.31 also required the leak verifier to be the proof system's own (`fraud.proof_system`) and unbonding to be the deployment's fixed value; both are superseded (`fraud.none`, `bond.none`).

**R7.32** `unbrowse://<site>` names a site's routes and `unbrowse://<site>/<entry>` names one route, where `<site>` is a plain ASCII domain and `<entry>` is an entry id (R2.18). A node MUST refuse any other link, including one with a port, a login, a query or a fragment.

**R7.33** Opening a link MUST show what it names and do nothing else. A node MUST NOT call a route, pay or use a login because a link was opened. It shows other nodes' routes only as they check under R2.15, and says when it can't check them.


## 8. Bounties

*Informative:* a bounty is UNB posted by a node that needs a route that doesn't exist (`decide.miss-pledges`). It launches the coin of the entry that answers it, or buys that coin, and shares the coins between the lister and the poster.

### 8.1 Posting and release

**coin.bounty-launch** *(contract)* Anyone may post a bounty for a site or intent, in UNB, held by the bounty contract. When an entry is listed for it, the bounty releases on its poster's confirmation, after the poster's own paid call on that entry passes (`coin.bounty-confirm`). The release launches the coin with the bounty as its first buy, or buys on the curve if the coin already trades, within the poster's limit (`coin.bounty-limit`). Of the coins bought, 50% go to the entry's credited contributor (R2.18) and the rest to the poster, both staked and both checked from the approving call. A bounty that approves no entry by its deadline goes back to the poster.

How a bounty matches an entry is open (`open.coin-bounty-site`).

**coin.bounty-confirm** *(contract)* A bounty releases in two ways. Its poster may confirm a buy once the poster's own paid call on the entry has passed and been claimed as a counting line (R4.33), and the release then buys as `coin.bounty-launch` says. And every counting line on the site after posting releases its share by use (`coin.bounty-by-use`), so the poster takes back only what nobody used.

**coin.bounty-by-use** *(contract)* Every counting paid line (R4.33) on an entry of the bounty's site, from any wallet, after the bounty is posted, releases a share of the bounty to that entry, in proportion to the USDC such lines paid by the deadline. A line releases at most a capped share of the USDC it paid (`route_coin.bounty_use_cap`: not set, open under `open.use-match-after-split`). The poster can take back the rest.

**coin.bounty-limit** *(contract)* A bounty's poster names the most it pays per coin, fees and tax included. A release buys only as much as fills at or under that price, and what doesn't fill stays the poster's. A poster that names no limit buys at market.

**coin.bounty-no-slicing** *(contract)* A bounty that finds its coin already trading buys at market at once, up to its limit; its buy isn't split into slices over the time-weighted price window.

### 8.2 The founder's bounties

**R8.12** The founder posts bounties as an ordinary poster, from its own UNB and on the same terms as any poster. There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold the coins its bounties bought across many routes; this is disclosed (R11.13). Whether Unbrowse posts bounties from its team line is open (`open.team-line-bounties`).


## 9. Supply

### 9.1 The token

**R9.1** *(contract)* Total supply is 1,000,000,000 UNB, minted once at genesis on Arc mainnet. Genesis has happened; the token contract has no minter. UNB minted after genesis: 0 UNB. The token's address is not given here for now.

**R9.2** UNB's decimals are 18, as the live token has them. Payments are in USDC, so decimals matter only for bounties, burns and trades, coin trades included.

### 9.2 Allocation and locks

**R9.3** *(contract)* Genesis allocates the whole supply, and nothing else is allocated later:

| Holder | Share of supply | Terms |
|---|---|---|
| Rewards reserve (minting and rewards) | 10% | Locked in the utility contract; R9.14 to R9.16 |
| Treasury, first tranche | 5% | Locked 3 months (R9.12) |
| Treasury, second tranche | 10% | Locked 6 months (R9.12) |
| Team (investors inside) | 8% | Locked 3 months (R9.12) |
| Airdrop | 0% | None |
| Public launch pool | 67% | The open market (R9.4); proposed |

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's existing public pool (R9.27). Its LP lock is not set, open (Lewis). Unbrowse adds its own liquidity pool later; when and how large is not set, open (Lewis). Unbrowse does not sell from the public launch pool. There is no airdrop.

**R9.4a** The team intends to buy up to 7% of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded.

**R9.12** *(contract)* The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team (8%) and the treasury's first tranche (5%) are locked 3 months; the second tranche (10%) is locked 6 months. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster.

### 9.3 The reserve

**R9.14** *(contract)* The reserve releases UNB only for the listing roots it posts (R2.20). It pays no bounty, reward or match: bounties are posted by holders from their own UNB (`coin.bounty-launch`). Its remaining job beside listing roots, or its removal, is open (Lewis). It MUST NOT match contributor or website earnings, MUST NOT stake or fund another wallet's stake, and MUST NOT airdrop liquid UNB.

**R9.15** *(contract)* Everything the reserve pays out, over any sequence of operations, is at most its allocation, 10% of supply.

**R9.16** The reserve has no time limit. It ends when it is spent. It pays no onboarding. Real UNB is never handed out free, in the pilot or after it (R11.4).

### 9.4 The pool and the trade tax

**R9.27** *(contract)* The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every USDC swap the protocol makes goes through it: the burn share (R4.6) and the route's part that a fetch spends on its payer's coin (`coin.fetch-buys`).

*Note:* R9.27 named stake top-ups and the withheld share (superseded by `bond.none`) and said payments for calls never touch the pool, which `coin.fetch-buys` contradicts.

**R9.28** The public pool charges 4% on every swap. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. The fee is the trade tax of R9.28a; the company takes no flat share of UNB volume beside it.

**R9.28a** A trade tax of 4% on UNB trades goes to Unbrowse, to fund the company. It is the pool's own fee of R9.28, not a charge on top of it, so a swap pays it once. How the fee reaches Unbrowse is part of the pool's terms (`pool.own_lp`, `pool.seed_lock`, both open).

### 9.5 The burn

**R9.29** *(contract)* UNB is burned from: the burn share of every detail fee (5%), swapped from USDC (R4.6); the snipe tax on a coin's early buys (`coin.snipe-tax`); and the deposits and answer deposits an HTTP domain round burns (R4.15). Burned UNB is destroyed and paid to nobody.

*Note:* R9.29's other sources (skill and execute burns, bounty burns, forfeited bonds, backing, unvested claims and escalation bonds) are superseded (`skills.none`, `execute.none`, `coin.bounty-launch`, `bond.none`, `fraud.none`).

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support.


## 10. Constitution

### 10.1 What a deployment must keep

**R10.1** *(client†)* A deployment that breaks any of R10.2, R10.3, R10.4, R10.5, R10.7 or R10.9 is a fork under another name. The reference client MUST NOT move to it.

*Note:* R10.1 also listed R10.6 (stake and price never enter a pick), superseded by `rank.collateral`, and R10.10, superseded by `fraud.none`. Whether steefpls accepts that change to this chapter is open (`open.steefpls-review`).

**R10.2** *(contract)* No UNB is minted after genesis (0 UNB).

**R10.3** *(contract)* The contracts have no owner and no admin keys. No function lets any party, Unbrowse included, change a split, the site-escrow rules or a contract after deployment.

**R10.4** *(contract)* A failed call is free: within the free-failure cap (R4.20) a failed line costs its payer nothing, and nobody is paid for a failure. Beyond the cap it pays as a passed line.

**R10.5** *(contract)* The website whose API a route calls has a share of every detail fee (30%), held in escrow until it claims.

**R10.7** *(contract)* Unbrowse's team and treasury lines unlock by time only: nothing at genesis, the team and the treasury's first tranche after 3 months, the second tranche after 6 months, never by paid volume.

**R10.9** *(contract)* The rewards reserve never matches earnings, and it pays no bounty.

### 10.2 Constants and change

**R10.11** *(contract)* These are constants of the immutable contracts and change only with a new deployment that users choose to move to: the fee split (`fees.contributor`, `fees.website`, `fees.server`, `fees.platform`, `fees.burn`); the withdrawal delay (`time.withdrawal_delay`); the escrow wait (`escrow.wait`); the HTTP domain proof's witnesses, majority, windows, deposits, fee, re-check, seasoning and draw (`domain.*`); the claims' vesting period (`claims.vest`, 14 epochs, whose use is open: `open.claims-vest`); the free-failure cap `ρ`, its floor `N` and its window (`refund.max_fail_rate`, `refund.min_lines`, `refund.window`); and the `burnBatch` caller's margin (`fees.batch_margin`).

*Note:* R10.11 also listed the bond, the withheld share, the route pool's entry share, the fraud court's terms and the bounty minimum, respond window and release split, all superseded. The graph does not say whether the route-coin parameters (`route_coin.*`) are constants of the coin contracts (Annex B).

**R10.12** A redeploy-only parameter whose status is *launch* or *proposed* MAY be tuned in the pilot and is fixed when the mainnet contracts deploy. One whose status is *open* MUST be set before then.

**R10.13** Everything else, prices included, is set by the market or by each client.

**R10.14** Rules change only by a new deployment that users choose to move to. There is no council, no vote and no party that decides disagreements. UNB carries no vote.

**R10.15** The node and contracts are open source and may be forked by anyone. Unbrowse writes the code and is not a party to the protocol.

### 10.3 The route-coin deployment

**deploy.new** *(both)* Route coins ship as a new deployment that peers move to by choice. Settlement is immutable (`core#94`), so on the current deployment the entry share keeps paying the credited lister and route stake keeps its pool, and a node lists, pays and serves on the deployment it runs.
*Why a peer follows it:* a node moves because the coin deployment's routes are ranked by the stake their own verifiers hold, and its own holdings there earn what its routes earn; an old client that stays only picks and earns on the old deployment.


## 11. Launch

### 11.1 Phases

**R11.1** The network starts in four phases, in this order: the token (done); the closed pilot; the opening; the handover. No phase after the token starts before the one before it has run with real work.

**R11.3** The pilot runs the whole protocol end to end: settlement, claims, the free-failure cap, serving and the liveness rule, listing roots, route coins, bounties and their release (`coin.bounty-confirm`), site escrow, reports and ranking with fallback. It MAY run on Arc mainnet with the real token, provided Settlement holds only the named operators' and their agents' funds. Contract tests run on Arc testnet. Whether and how the pilot runs route coins is open (`open.pilot-coins`).

*Note:* R11.3 named bonds (superseded by `bond.none`) and release by the poster's own call (R8.26, superseded by `coin.bounty-launch`).

**R11.4** The pilot is closed and unannounced. Its full-node operators are named operators. About 1,000 agents take part, most in light mode. Its length is not set, open (Lewis). Real UNB is not handed out free.

**R11.5** UNB was minted once at genesis (R9.1), before the pilot. The network opens only when all three gates of R11.8 hold, not on a date. The Settlement contract is active from deployment, with no minimum number of operators and no cap on any one operator's share.

**R11.10** *(client†)* The pilot measures, and reports:

- serving cost per route-month;
- how fast an entry that served nothing is detected and taken off the ranking (R7.11);
- payment-graph link recall for self-payers;
- the semantic check's cost and catch rate;
- whether workers learn to spot canaries;
- the share of failure claims that are false;
- how fast contributors relearn a broken route.

**R11.11** Each measure feeds a parameter in Annex A. A parameter that the measures change is republished, with its new value and source, before the mainnet contracts deploy (R10.12).

### 11.2 Gates

**R11.8** The network does not open to everyone until all three hold:

- (a) the distribution, vesting and settlement contracts audited, with findings published and resolved, and checked against the Lean definitions (`formal/launch_defs.json`);
- (b) a legal opinion covering at least the team, treasury and reserve lines and the buy-and-burn;
- (c) the pilot measures of R11.10 reported, at least the first four.

The token launched before (a) and (b) held. That MUST be disclosed as a risk; both stay gates before the opening.

**R11.9** The legal opinion of R11.8(b) SHOULD also cover the public launch pool, card payments, any market maker's terms, bounties, the trade tax, the team's launch buy, the securities exposure of Unbrowse's team and treasury lines and of any UNB the reserve still distributes, the public description of UNB's value, the token's launch before the gates, and automatic bot-challenge passing. Whether staking income on a traded route coin is a security is open for counsel (`open.counsel`).

### 11.3 Disclosure and the handover

**R11.6** Before the network opens the following MUST be disclosed: how UNB's genesis supply is held against the lines of R9.3, and in which wallets; Unbrowse's team and treasury lines, their locks and wallets; the reserve's wallet in the utility contract; the public pool's terms and its LP lock (not set); the trade tax and its recipient; the team's launch buy (R9.4a), its cap and its wallets; any market maker's terms; the founder's routes and the entries it serves; Unbrowse's core infrastructure (R11.13); and any purchase of UNB by Unbrowse.

**R11.12** Early on, one operator, the founder included, MAY list and serve most routes, and early reports come from payers with short records. Both MUST be disclosed.

**R11.13** The founder is the network's main trust point until the handover is well under way, and this MUST be disclosed as such:

- holder, in its own wallet, of the coins its bounties bought, which may sit across many routes, posted and released on the same terms as anyone's (R8.12); there is no founder bounty path and no reserve bounty pool;
- holder of the team line (8%) and the treasury (5% and 10%), all locked at genesis (R9.12), and of up to 7% bought at launch (R9.4a);
- operator of Unbrowse's core infrastructure beside the network: usage telemetry (on by default in a release, off with one command) and the release channel. None of it is on the call path; none of it can move a balance or change a route.

How Unbrowse's staked bounty coins are disclosed is open (`open.treasury-staker`).

**R11.14** The handover is measured by the founder's share of listed routes. That is a listing share, not a share of paid picks; the pilot measures picks. Slow listing by others slows the handover. Both MUST be disclosed.

**R11.7** The handover runs from the opening. Others' listings take over from the founder's (R11.14). Bounties need no handover: anyone posts them and each poster confirms by its own paid call (`coin.bounty-confirm`), with no judge to replace. No contract changes for it.


## Annex A. Parameters

Every parameter, its value, status, date and source. The values come from the graph's `param.*` nodes.

| Parameter | Value | Status | Since | Decided in | What it is |
|---|---|---|---|---|---|
| `time.epoch` | 24 hours | launch | 2026-10-19 | spec §26; graph param.time.epoch | one epoch; timing only |
| `time.withdrawal_delay` | 2 epochs | constant | 2026-10-19 | spec Annex B; graph param.time.withdrawal_delay | delay on deposit withdrawals |
| `agent.key_cap` | $5.00 | client | 2026-11-01 | spec §76.1 item 2; graph param.agent.key_cap | cap per epoch on the agent key the app creates for its node as it joins (R1.20): 100 fetches at agent.max_fetch; the owner can raise it |
| `agent.max_fetch` | $0.05 | client | 2026-10-30 | spec §72 item 2; graph param.agent.max_fetch | the owner's maximum for one route fee, skill call or execute price, paid without asking |
| `listing.credit_final` | 14 epochs | open | 2026-11-03 | spec §84; graph param.listing.credit_final | epochs after an entry is first credited during which anyone may move its credit with correctCredit to an earlier root (R2.18); after them the credit is final. Candidate: the claim vesting period (claims.vest), so a correction can still reach every unvested claim. Audit D-3, 2 Nov 2026; the value waits for the owner and the contracts |
| `listing.reserve_root_interval` | 1 hour | launch | 2026-10-26 | spec §38.2; graph param.listing.reserve_root_interval | the rewards reserve posts one listing root this often |
| `routes.binding_window` | 30 epochs | proposed | 2026-10-29 | spec §62; graph param.routes.binding_window | how long a host binding seen by the client's own browser holds before it is re-checked (R2.27) |
| `routes.description_max` | not set | open | 2026-10-19 | spec §25.3; graph param.routes.description_max | description length limit, published with the ranking function |
| `routes.optout_recheck` | 1 epoch | proposed | 2026-10-29 | spec §63; graph param.routes.optout_recheck | most time between a client's reads of a host's robots rules for the Unbrowse token (R4.32) |
| `routes.site_hosts_max` | 64 | proposed | 2026-10-29 | spec §62; graph param.routes.site_hosts_max | most hosts a site's policy may list (R4.17) |
| `sharing.days` | 3 | client | 2026-10-31 | spec §70.1 item 3; graph param.sharing.days | different days a learned route must pass on before the node lists it by default (used mode) |
| `sharing.list_per_day` | 5 | client | 2026-10-31 | spec §70.1 item 3; graph param.sharing.list_per_day | listings a node makes by itself a day in used mode (pacing) |
| `sharing.list_per_day_all` | 20 | client | 2026-10-31 | spec §70.1 item 3; graph param.sharing.list_per_day_all | listings a day in the opt-in all mode (pacing) |
| `sharing.runs` | 5 | client | 2026-10-31 | spec §70.1 item 3; graph param.sharing.runs | or passed runs, whichever comes first (used mode) |
| `fees.batch_margin` | 10% | proposed | 2026-10-29 | spec §79, §63; graph param.fees.batch_margin | margin over the USDC gas a burnBatch caller is repaid, on the contract's fixed BATCH_GAS at the base fee (R4.6); was relay.margin until the relayer was removed (§79) |
| `fees.burn` | 5% | constant | 2026-10-24 | spec §47.2; graph param.fees.burn | detail fee: swapped for UNB and burned; takes the rounding remainder |
| `fees.burn_batch_max_share` | 0.5% | proposed | 2026-10-29 | spec §63; graph param.fees.burn_batch_max_share | most of the pool's USDC reserve one burnBatch swaps (R4.6); the rest waits for the next epoch |
| `fees.contributor` | 65% | constant | 2026-11-10 | spec §47.2; decide.one-part-to-stake; graph param.fees.contributor | detail fee: the route's contributor |
| `fees.platform` | 0% | constant | 2026-11-10 | spec §47.2; decide.one-part-to-stake; graph param.fees.platform | detail fee: platform |
| `fees.server` | 0% | constant | 2026-11-10 | spec §47.2, §51.1 item 2; decide.one-part-to-stake; graph param.fees.server | detail fee: the node that served a passed line (often the contributor); nobody is paid on a failed line within the free-failure cap |
| `fees.smallest_unit` | $0.000001 | constant | 2026-10-27 | spec §41, §84; graph param.fees.smallest_unit | uSDC's smallest unit; the only price floor |
| `fees.suggested_detail` | not set | open | 2026-11-01 | spec §41, §77; graph param.fees.suggested_detail | the price a node lists an entry at when its owner has set none; the client suggests no price (R3.33); old value 0.01 USDC (§41), which core uses until the owner decides |
| `fees.website` | 30% | constant | 2026-10-27 | spec §47.2; graph param.fees.website | detail fee: the website's escrow |
| `refund.false_fail_gate` | 10% | client | 2026-10-27 | spec §47.1 item 3; graph param.refund.false_fail_gate | τ: estimated false-fail rate above which servers and contributors may decline to serve a payer |
| `refund.max_fail_rate` | 25% | constant | 2026-10-26 | spec §70.1 item 2; graph param.refund.max_fail_rate | ρ: failed lines over the window above ρ·max(n, N) pay as passed lines; within it a failed line is free (contract) |
| `refund.min_lines` | 20 | proposed | 2026-10-31 | spec §70.1 item 2; graph param.refund.min_lines | n: the floor of the free-failure cap ρ·max(n, N); a fresh payer fails for free at most ρ·N times |
| `refund.window` | 30 epochs | proposed | 2026-10-26 | spec §70.1 item 2; graph param.refund.window | window over which a payer's paid and failed lines are counted for the free-failure cap |
| `escrow.unclaimed` | not set | open | 2026-10-20 | spec Annex B; graph param.escrow.unclaimed | what happens to site escrow that is never claimed |
| `escrow.wait` | 14 epochs | constant | 2026-11-03 | spec §27.8, §76.2 item 11, §81, §83; graph param.escrow.wait | waiting period before a proven domain's escrow is released to its wallet, and how long an HTTP binding's shares are held before they are paid (R4.14, R4.15); fixed when the contracts deploy, as Settlement and Domains already do on the devnet and testnet |
| `domain.commit_window` | 1 epoch | proposed | 2026-11-01 | spec §81; graph param.domain.commit_window | time from the draw in which a witness commits to its answer |
| `domain.deposit` | not set | open | 2026-11-03 | spec §81, §85 item 6; graph param.domain.deposit | an HTTP domain request's anti-spam deposit, in USDC, since anyone may request and may hold no stake: returned less the fees when bound, burned less them when the request fails (was 2% of the retired `bond.floor`, `Domains.DEPOSIT_BPS`) |
| `domain.draw_history` | 8,191 blocks | proposed | 2026-11-01 | spec §81; graph param.domain.draw_history | how old a seed block may be when drawn, from EIP-2935's history (about 70 minutes on Arc); older, the request ends and its deposit burns |
| `domain.majority` | 3 | proposed | 2026-11-01 | spec §81; graph param.domain.majority | reveals naming the wallet that bind it; in a re-check, reveals not naming it that overturn the binding; `Domains.MAJORITY` |
| `domain.max_probes` | 64 | proposed | 2026-11-01 | spec §81; graph param.domain.max_probes | tries one draw makes on the witness list before it ends the round for too few witnesses (`Domains.MAX_PROBES`) |
| `domain.minority_loss` | not set | open | 2026-11-03 | spec §87; graph param.domain.minority_loss | share of its answer deposit a witness loses, burned, when it names a wallet other than the settled answer that domain.majority reveals agree on; deters answering the requested wallet without fetching, bounded so a site that serves different files to different witnesses can only make an honest witness lose this much |
| `domain.recheck` | 1 | proposed | 2026-11-03 | spec §81, §85 item 6; graph param.domain.recheck | a re-check's deposit, in UNB, as a multiple of the largest answer deposit the first witnesses still hold, so a challenger risks what it can win (was 10% of the retired `bond.floor`, `Domains.RECHECK_BPS`) |
| `domain.reveal_window` | 1 epoch | proposed | 2026-11-01 | spec §81; graph param.domain.reveal_window | time after the commit window in which a witness reveals it |
| `domain.seasoning` | 90 epochs | proposed | 2026-11-01 | spec §81; graph param.domain.seasoning | how long an HTTP binding stands, with no re-check open, before its owner may set an execute price or declare hosts; until then anyone may re-check it (`Domains.SEASONING`) |
| `domain.seed_delay` | 8 blocks | proposed | 2026-11-01 | spec §81; graph param.domain.seed_delay | blocks between a request and the block whose hash seeds its draw (`Domains.SEED_DELAY`) |
| `domain.stake` | 10% | proposed | 2026-11-03 | spec §81, §85 item 6; graph param.domain.stake | a witness's answer deposit, as a share of the pledge it was drawn with, at most its own counted stake (R6.27), in UNB from its own UNB and held by `Domains`, never taken from the bond; lost only when a re-check overturns the wallet it named (`Domains.STAKE_BPS`; was a share of the retired `bond.floor`) |
| `domain.witness_fee` | not set | open | 2026-11-03 | spec §81, §85 item 6; graph param.domain.witness_fee | paid from the round's deposit to each witness that reveals an answer, in USDC, as every fee for work is (was 0.2% of the retired `bond.floor`, `Domains.FEE_BPS`) |
| `domain.witnesses` | 5 | proposed | 2026-11-01 | spec §81; graph param.domain.witnesses | witnesses drawn for an HTTP domain request or a re-check (R4.15); `Domains.WITNESSES` |
| `route_coin.bounty_lister_share` | 50% | proposed | 2026-11-05 | spec fork §101, fork §101 item 2; graph param.route_coin.bounty_lister_share | share of the coins a launching bounty buys that go to the entry's credited contributor; the rest to the poster (R6.3) |
| `route_coin.bounty_use_cap` | not set | open | 2026-11-10 | spec graph param.route_coin.bounty_use_cap | most of a counting paid line's USDC that the line releases from a bounty by use (`coin.bounty-by-use`) |
| `route_coin.curve_share` | 78% | proposed | 2026-11-05 | spec fork §101, fork §101 item 3; graph param.route_coin.curve_share | share of supply sold on the curve; the rest is held back to seed the UNB pool at graduation (R6.4) |
| `route_coin.snipe_start` | 50% | proposed | 2026-11-05 | spec fork §101, fork §101 item 3; graph param.route_coin.snipe_start | snipe tax on a buy at the moment of launch, sent to the burn (R6.6) |
| `route_coin.snipe_window` | 5 minutes | proposed | 2026-11-05 | spec fork §101, fork §101 item 3; graph param.route_coin.snipe_window | after launch, buys pay a snipe tax that falls to zero over this window (R6.6) |
| `route_coin.supply` | 1,000,000,000 | proposed | 2026-11-05 | spec fork §101, fork §101 item 1; graph param.route_coin.supply | coins in each entry's coin, fixed at launch (R6.1) |
| `route_coin.trade_fee` | 1% | proposed | 2026-11-05 | spec fork §101, fork §101 item 3; graph param.route_coin.trade_fee | share of each curve trade's UNB paid to the platform (R6.4) |
| `route_coin.unstake_delay` | 24 hours | proposed | 2026-11-05 | spec fork §101, fork §101 item 4; graph param.route_coin.unstake_delay | unstaking takes this long, earning nothing (R6.7) |
| `route_coin.virtual_unb` | 30,000,000 UNB | proposed | 2026-11-05 | spec fork §101, fork §101 item 3; graph param.route_coin.virtual_unb | virtual UNB reserve of each coin's curve: its depth (R6.4) |
| `rank.identity_window` | 720 hours | proposed | 2026-11-05 | spec fork §101, fork §101 item 6; graph param.rank.identity_window | window over which an identity's record of paid checks is counted (R8.3) |
| `rank.price_window` | 72 hours | proposed | 2026-11-05 | spec fork §101, fork §101 item 6; graph param.rank.price_window | window of the time-weighted price that values stake in security (R8.1) |
| `ranking.evidence_cap` | not set | open | 2026-10-27 | spec A8; graph param.ranking.evidence_cap | cap on an entry's weighted uses in its pass rate (the simulation used 10) |
| `ranking.exploration_share` | 5% | proposed | 2026-10-26 | spec §61, §38.5; graph param.ranking.exploration_share | ε: share of picks given to unverified entries on every intent, only for payers within the free-failure cap (R3.4, §61); the pilot fits it |
| `ranking.link_hops` | 2 | proposed | 2026-10-27 | spec §47.1; graph param.ranking.link_hops | switch evidence counts only from payers not linked to the challenger's contributor within this many hops of the payment graph |
| `ranking.link_recall_min` | 50% | proposed | 2026-10-27 | spec §47.1; graph param.ranking.link_recall_min | if the pilot measures self-payer link recall below this, switch evidence counts only from exploration picks |
| `ranking.prior_a` | 2 | proposed | 2026-10-27 | spec A8; graph param.ranking.prior_a | beta prior a₀ for the weighted pass rate |
| `ranking.prior_b` | 2 | proposed | 2026-10-27 | spec A8; graph param.ranking.prior_b | beta prior b₀ |
| `ranking.switch_confidence` | 95% | proposed | 2026-10-27 | spec §47.1 item 7; graph param.ranking.switch_confidence | confidence of the one-sided sequential test |
| `ranking.switch_margin` | 0.02 | proposed | 2026-10-27 | spec §47.1 item 7; graph param.ranking.switch_margin | δ: pass-rate margin a challenger must show over the default entry |
| `ranking.unverified_uses` | 30 | proposed | 2026-10-29 | spec §61; graph param.ranking.unverified_uses | counted uses (R5.18) below which an entry is tagged unverified and can get exploration picks; the pilot fits it |
| `rating.canary_penalty` | not set | open | 2026-10-27 | spec §47.1; graph param.rating.canary_penalty | how long a payer that misreports a canary has its payer weight cut and MAY be declined by servers applying the gate |
| `rating.canary_share` | 5% | launch | 2026-10-27 | spec §47.1 item 2; graph param.rating.canary_share | share of public-route fetches that are canaries |
| `rating.complaints_per_day` | 1 | launch | 2026-10-27 | spec §47.1 item 8; graph param.rating.complaints_per_day | complaints per verified person per route per day |
| `rating.decay` | not set | open | 2026-10-20 | spec A5, Annex B; graph param.rating.decay | δ: decay of a report's weight per epoch; the pilot fits it |
| `rating.declared_fault` | not set | open | 2026-10-27 | spec §47.1; graph param.rating.declared_fault | how soon after the first failure a declared fault counts, and how much less reputation it loses |
| `rating.escalation_start` | not set | open | 2026-10-27 | spec §47.1 item 6; graph param.rating.escalation_start | starting escalation bond for a re-run |
| `rating.local_demotion` | 2 hours | client | 2026-10-20 | spec §29.1; graph param.rating.local_demotion | a failure that does not count in shared reputation demotes the entry in the payer's own client this long |
| `rating.payer_weight` | not set | open | 2026-10-20 | spec §78, §27.1; graph param.rating.payer_weight | g: a payer's weight on its reports, from its age, spend and spread; the pilot fits it (no ratings since §78; the key keeps its name) |
| `rating.rebuttal_window` | not set | open | 2026-10-27 | spec §47.1 item 4; graph param.rating.rebuttal_window | window for the shape-hash rebuttal (the simulation used 6 hours) |
| `liveness.detection_lag` | 1 epoch | client | 2026-10-28 | spec §51.1 item 3, §51.3; graph param.liveness.detection_lag | epochs before an entry that served nothing is off the ranking; the model assumes the next epoch, the pilot measures it |
| `liveness.penalty_cap` | 32 epochs | launch | 2026-10-28 | spec §51.1 item 3, §38.4, §50.2; graph param.liveness.penalty_cap | longest time an entry that served nothing stays off the ranking (1, 2, 4 … doubling to this) |
| `liveness.reports` | not set | open | 2026-10-28 | spec §51.3; graph param.liveness.reports | who reports that an entry served nothing, and how many payers' reports it takes |
| `dht.alpha` | 3 | client | 2026-10-28 | spec §53.1 item 8; graph param.dht.alpha | queries a lookup keeps in flight |
| `dht.k` | 20 | proposed | 2026-10-28 | spec §53.1 item 8; graph param.dht.k | kademlia bucket size, and the number of closest peers that keep each provider record |
| `dht.listing_sources` | 2 | client | 2026-10-28 | spec §53.1 item 2; graph param.dht.listing_sources | providers of distinct identities a seeker fetches a site's listings from |
| `dht.nodes_per_identity` | 16 | proposed | 2026-10-28 | spec §53.1; graph param.dht.nodes_per_identity | nodes, each with its own peer ID and position, one identity may run |
| `dht.position_bits` | 16 | proposed | 2026-10-28 | spec §53.1 item 5; graph param.dht.position_bits | leading bits of a node's table position that its identity's registration fixes |
| `dht.query_rate` | burst 512, then 32 a second | client | 2026-10-31 | spec §82; graph param.dht.query_rate | hash-table streams one peer may open to a node; one past it is closed unread (R7.29) |
| `serving.body_rate` | burst 20, then 1 a second | client | 2026-10-31 | spec §82; graph param.serving.body_rate | body asks one peer may make of a node (R7.29) |
| `serving.listings_rate` | burst 32, then 1 a second | client | 2026-10-31 | spec §82; graph param.serving.listings_rate | listings asks one peer may make of a node; past it, a refusal at once (R7.29) |
| `serving.max_providers` | 20 | launch | 2026-10-28 | spec §26, §52.1 item 1; graph param.serving.max_providers | providers a hash-table lookup returns, at most |
| `serving.provider_record` | 1 hour | launch | 2026-10-30 | spec §72 item 3; graph param.serving.provider_record | a seeder's signed provider record stays valid this long |
| `serving.provider_refresh` | 20 minutes | client | 2026-10-30 | spec §72 item 3; graph param.serving.provider_refresh | how often a seeder re-announces its provider records |
| `serving.slot_wait` | 2 seconds | client | 2026-10-31 | spec §82; graph param.serving.slot_wait | how long an ask waits for a slot before it is refused (R7.29) |
| `serving.slots` | 16, one kept for a newcomer; 4 per peer | client | 2026-10-31 | spec §82; graph param.serving.slots | listings answers, and body answers, a node makes at once; a free one goes to the peer that paid it for the most bodies within the hour, the newcomer's to a peer that hasn't paid (R7.29) |
| `serving.strangers_rate` | listings and bodies: burst 64, then 4 a second; hash table: burst 1,024, then 64 a second | client | 2026-10-31 | spec §82; graph param.serving.strangers_rate | what every peer that failed admission shares, per protocol, on top of its own budget (R7.29) |
| `privacy.relay` | not set | open | 2026-10-28 | spec §51.3; graph param.privacy.relay | how a payer fetches a body without the server seeing what it fetches (relays or index nodes standing in between) |
| `capacity.base` | $2.00 | proposed | 2026-10-24 | spec §33.2; graph param.capacity.base | fees a day any listing wallet may earn |
| `capacity.clean_share` | 0.2 | proposed | 2026-10-24 | spec §33.2; graph param.capacity.clean_share | γ: added capacity per dollar of clean fees |
| `claims.vest` | 14 epochs | proposed | 2026-10-24 | spec §33.2; graph param.claims.vest | claims vest after this many epochs; vested earnings are never clawed back |
| `fraud.detector` | not set | open | 2026-10-31 | spec §73.7 item 3; graph param.fraud.detector | the pinned credential detector version: open patterns for known key formats plus a randomness threshold, each with a measured false-positive rate; a new version applies to listings after it (R6.15(b), R6.36) |
| `supply.decimals` | 18 | constant | 2026-10-31 | spec §70.1 item 1; graph param.supply.decimals | uNB decimals (the live token on Arc mainnet) |
| `supply.minted_after_launch` | 0 UNB | constant | 2026-10-14 | spec §7; graph param.supply.minted_after_launch | uNB minted after launch |
| `supply.total` | 1,000,000,000 UNB | constant | 2026-10-14 | spec §70.1 item 1, §7, §12; graph param.supply.total | fixed supply, minted once at genesis (done, Arc mainnet, §70.1 item 1) |
| `allocation.airdrop` | 0% | launch | 2026-10-29 | spec §68.2 item 4; graph param.allocation.airdrop | no airdrop: a discretionary one was rejected because without a standard rule it would read as the team airdropping to itself |
| `allocation.public_pool` | 67% | proposed | 2026-10-29 | spec §68.2 item 5; graph param.allocation.public_pool | public launch pool / open market: the rest of supply; in UNB's existing public UNB–USDC pool (pool.seeding) |
| `allocation.reserve` | 10% | launch | 2026-10-29 | spec §73, §89, §80, §68.2 item 1; graph param.allocation.reserve | rewards reserve: locked in the utility contract; posts listing roots (R2.20); it never stakes or funds another wallet's stake (R9.14, §73, §89). Since §80 (owner, 2 Nov 2026) it pays no bounty: bounties are stakes any holder posts. Indexer seeding from it is OPEN (owner said bounties replace upfront sponsorship); its remaining job, or its removal, is OPEN (owner) |
| `allocation.team` | 8% | launch | 2026-10-29 | spec §68.2 item 3; graph param.allocation.team | team (any investors inside it): locked 3 months from genesis, then unlocked in full |
| `allocation.team_launch_buy_max` | 7% | launch | 2026-10-29 | spec §68.2 item 7; graph param.allocation.team_launch_buy_max | most of supply the team intends to buy on the open market at launch; not an allocation; team-held, wallets disclosed, never counted as outside demand |
| `allocation.treasury_1` | 5% | launch | 2026-10-29 | spec §68.2 item 2; graph param.allocation.treasury_1 | treasury, tranche 1: locked 3 months from genesis, then unlocked in full |
| `allocation.treasury_2` | 10% | launch | 2026-10-29 | spec §68.2 item 2; graph param.allocation.treasury_2 | treasury, tranche 2: locked 6 months from genesis, then unlocked in full |
| `vesting.lock_long` | 6 months | launch | 2026-10-29 | spec §68.2 item 2; graph param.vesting.lock_long | lock on treasury tranche 2 |
| `vesting.lock_short` | 3 months | launch | 2026-10-29 | spec §68.2; graph param.vesting.lock_short | lock on the team line and treasury tranche 1: nothing moves before this month, all of it may after |
| `pool.fee` | 4% | launch | 2026-10-24 | spec §72.2, §97, §33; graph param.pool.fee | the public UNB–USDC pool's own fee per trade, not set by the protocol; it is the trade tax (trade_tax), so a swap pays it once (R9.28, §72.2, §97) |
| `pool.own_lp` | not set | open | 2026-10-29 | spec §68.2 item 5, §68.4; graph param.pool.own_lp | unbrowse adds its own liquidity pool after launch; when, and how large |
| `pool.seed_lock` | not set | open | 2026-10-28 | spec §49.1, §65.5, §68.4; graph param.pool.seed_lock | how long the public launch pool's LP position stays locked; the launchpad's term, not yet written down |
| `pool.seeding` | existing public pool | launch | 2026-10-31 | spec §68.2 item 5, §70.1; graph param.pool.seeding | where the public launch pool (allocation.public_pool) trades: UNB's existing public UNB–USDC pool on Arc, named in Settlement by setPool; a deploy seeds none of its own |
| `pool.trade_tax` | 4% | launch | 2026-11-05 | spec §97, §68.2 item 6; graph param.pool.trade_tax | trade tax on every UNB trade; goes to Unbrowse (trade_tax_to); it is the pool's own fee (pool.fee above), not a charge on top (§97) |
| `pool.trade_tax_to` | Unbrowse | launch | 2026-10-29 | spec §68.2 item 6; graph param.pool.trade_tax_to | where the trade tax goes: to Unbrowse, to fund the company (owner, 29 Oct 2026 21:33 SGT) |
| `launch.pilot_agents` | 1,000 | proposed | 2026-10-19 | spec Annex E; graph param.launch.pilot_agents | agents in the closed pilot, most in light mode (about) |
| `launch.pilot_length` | not set | open | 2026-10-26 | spec Annex E; graph param.launch.pilot_length | length of the closed pilot (whitepaper Annex E sketches eight weeks and lists the length as open) |

## Annex B. Open questions

*Informative.* Nothing here is a rule.

### B.1 Open parameters

| Parameter | What it is | Decided in |
|---|---|---|
| `listing.credit_final` | epochs after an entry is first credited during which anyone may move its credit with correctCredit to an earlier root (R2.18); after them the credit is final. Candidate: the claim vesting period (claims.vest), so a correction can still reach every unvested claim. Audit D-3, 2 Nov 2026; the value waits for the owner and the contracts (candidate: 14 epochs) | spec §84; graph param.listing.credit_final |
| `routes.description_max` | description length limit, published with the ranking function | spec §25.3; graph param.routes.description_max |
| `fees.suggested_detail` | the price a node lists an entry at when its owner has set none; the client suggests no price (R3.33); old value 0.01 USDC (§41), which core uses until the owner decides | spec §41, §77; graph param.fees.suggested_detail |
| `escrow.unclaimed` | what happens to site escrow that is never claimed | spec Annex B; graph param.escrow.unclaimed |
| `domain.deposit` | an HTTP domain request's anti-spam deposit, in USDC, since anyone may request and may hold no stake: returned less the fees when bound, burned less them when the request fails (was 2% of the retired `bond.floor`, `Domains.DEPOSIT_BPS`) | spec §81, §85 item 6; graph param.domain.deposit |
| `domain.minority_loss` | share of its answer deposit a witness loses, burned, when it names a wallet other than the settled answer that domain.majority reveals agree on; deters answering the requested wallet without fetching, bounded so a site that serves different files to different witnesses can only make an honest witness lose this much | spec §87; graph param.domain.minority_loss |
| `domain.witness_fee` | paid from the round's deposit to each witness that reveals an answer, in USDC, as every fee for work is (was 0.2% of the retired `bond.floor`, `Domains.FEE_BPS`) | spec §81, §85 item 6; graph param.domain.witness_fee |
| `route_coin.bounty_use_cap` | most of a counting paid line's USDC that the line releases from a bounty by use (`coin.bounty-by-use`) | spec graph param.route_coin.bounty_use_cap |
| `ranking.evidence_cap` | cap on an entry's weighted uses in its pass rate (the simulation used 10) | spec A8; graph param.ranking.evidence_cap |
| `rating.canary_penalty` | how long a payer that misreports a canary has its payer weight cut and MAY be declined by servers applying the gate | spec §47.1; graph param.rating.canary_penalty |
| `rating.decay` | δ: decay of a report's weight per epoch; the pilot fits it | spec A5, Annex B; graph param.rating.decay |
| `rating.declared_fault` | how soon after the first failure a declared fault counts, and how much less reputation it loses | spec §47.1; graph param.rating.declared_fault |
| `rating.escalation_start` | starting escalation bond for a re-run | spec §47.1 item 6; graph param.rating.escalation_start |
| `rating.payer_weight` | g: a payer's weight on its reports, from its age, spend and spread; the pilot fits it (no ratings since §78; the key keeps its name) | spec §78, §27.1; graph param.rating.payer_weight |
| `rating.rebuttal_window` | window for the shape-hash rebuttal (the simulation used 6 hours) | spec §47.1 item 4; graph param.rating.rebuttal_window |
| `liveness.reports` | who reports that an entry served nothing, and how many payers' reports it takes | spec §51.3; graph param.liveness.reports |
| `privacy.relay` | how a payer fetches a body without the server seeing what it fetches (relays or index nodes standing in between) | spec §51.3; graph param.privacy.relay |
| `fraud.detector` | the pinned credential detector version: open patterns for known key formats plus a randomness threshold, each with a measured false-positive rate; a new version applies to listings after it (R6.15(b), R6.36) | spec §73.7 item 3; graph param.fraud.detector |
| `pool.own_lp` | unbrowse adds its own liquidity pool after launch; when, and how large | spec §68.2 item 5, §68.4; graph param.pool.own_lp |
| `pool.seed_lock` | how long the public launch pool's LP position stays locked; the launchpad's term, not yet written down | spec §49.1, §65.5, §68.4; graph param.pool.seed_lock |
| `launch.pilot_length` | length of the closed pilot (whitepaper Annex E sketches eight weeks and lists the length as open) | spec Annex E; graph param.launch.pilot_length |

### B.2 Open questions in the graph

Each is an `open.*` node, with who must answer it.

| Node | Answers | Question |
|---|---|---|
| `open.claims-vest` | Lewis | Do claims still vest (14 epochs), now that there is no forfeit for vesting to cover? |
| `open.coin-bounty-site` | Lewis | How exactly does a bounty match an entry's site? |
| `open.coin-dev-buy-default` | Lewis | Does a lister's node launch its entry's coin with a default buy, and how large? |
| `open.coin-fraud` | Lewis | Should a proof of equivocation or of a leaked credential end a listing, or are there no proofs at all (`fraud.none`)? |
| `open.coin-miss-bounty` | Lewis | Does a node post a bounty by default when it misses a site? |
| `open.coin-switch-test` | Lewis | What are the default entry and its switch test (R5.16 to R5.19) for, now that rank decides picks? |
| `open.coin-unb-capture` | Lewis | Should part of each call reach UNB stakers or the burn? A token number. |
| `open.coin-wash-calls` | Lewis | Should stakers be paid nothing on calls a holder pays on its own entry? |
| `open.coins-evidence` | Lewis | The model runs so far find route coins cover fewer calls than the alternatives; what evidence settles the design? |
| `open.concentration-fork` | Lewis | Keep a concave identity term, or make rank linear in stake? (`rank.score` is linear.) |
| `open.core-expiry` | core | The node's contracts still carry the coin expiry that `coin.no-expiry` removed. |
| `open.core-handrolled-erc20` | core | The node's coin is a hand-rolled ERC-20; `build.oz-erc20` replaces it. |
| `open.core-lean-imports` | core | The node's coin settlement still imports the bond, route stakes and failure cap. |
| `open.core-vendored-v4` | core | The node vendors a v4 PoolManager; a live network uses Arc's (`arc.v4-poolmanager`). |
| `open.counsel` | counsel | Is staking income on a traded route coin a security (R11.9)? |
| `open.curve-depth` | Lewis | How deep is each coin's curve (30,000,000 UNB of virtual UNB, or shallower)? |
| `open.exit-delay-scale` | Lewis | How does a stake's exit delay scale what it counts for in rank (`rank.exit-delay`)? |
| `open.exposure-gate` | Lewis | Should a route's details be shown only to holders of its coin? |
| `open.fail-keep-body` | Lewis | A payer can mark a fetch failed and keep the body; is the free-failure cap enough of a bound? |
| `open.graduation` | Lewis | Keep graduation (`coin.graduate`)? |
| `open.latest-call-rule` | Lewis | Keep the clause that a verifier's stake stops counting when its own latest paid call fails (`rank.counted-stake`)? |
| `open.leftovers` | Lewis | Which leftovers of the bond, fraud, skills and route pool go from the adopted rules and the contracts? |
| `open.licences` | core | Every file borrowed from the Clank sources must carry its own SPDX licence, checked before reuse. |
| `open.pilot-coins` | Lewis | Does the closed pilot run route coins, and how (R11.3)? |
| `open.rank-window` | Lewis | How long, if at all, does the rank's market-cap term average (72 hours until answered)? |
| `open.signed-in-route` | Lewis | What catches a bad signed-in route kept on top, when nobody else can re-run it? |
| `open.steefpls-review` | steefpls | Does steefpls accept route coins' change to the constitution (R10.1)? |
| `open.team-line-bounties` | Lewis | Does Unbrowse post bounties from its team line? |
| `open.treasury-staker` | Lewis | How is Unbrowse's holding of the coins its bounties bought disclosed (R11.13)? |
| `open.use-match-after-split` | Lewis | Should a line's bounty release by use stay capped at the old value of `route_coin.bounty_use_cap` now that the platform takes no part of a line? The parameter is open. |
| `open.use-to-own` | Lewis | Should a node buy and stake a coin on its own after a route works for its agent, beyond what a fetch buys? |
| `open.witness-backing` | Lewis | Who may enlist as an HTTP domain witness, and what backs and weighs its pledge (R4.15)? |

### B.3 Proposed, not yet rules

- `reputation.scoped-endorsement` (proposed): a stake endorsement names a route version and the endorsing wallet's ownership era, after its own successful use. Its trial is chosen (`decide.scoped-endorsement-trial`).
- `rank.identity_window` (720 hours, proposed) counted an identity's record of paid checks for the identity weight, which `rank.score` removed. No rule names it.

### B.4 Parameters whose rule is gone

These parameters are live in the graph, but every rule that named them is superseded:

- `rating.canary_share` (5%): canaries were funded and checked under R5.9, superseded by `fraud.none`.
- `rating.declared_fault` (not set), `rating.escalation_start` (not set) and `rating.rebuttal_window` (not set): their reports, escalations and rebuttals went with the fraud court (`fraud.none`).

### B.5 What the graph does not yet say

- What a receipt line's `bounty` field holds under `coin.bounty-by-use` (R3.14).
- What names a state-changing route's read-back route and its delay, now that skills are gone (R5.6).
- What the platform's canary role does now that its funding went (R1.10).
- What part of a losing witness's deposit goes to a challenger, now that the reporter's share is gone (R4.15 item 5).
- Whether the route-coin parameters are constants of the coin contracts (R10.11).

## Annex C. Lean names

| Parameter | Lean |
|---|---|
| `listing.credit_final` | `Unb.credit_final_after_window` |
| `fees.contributor` | `Unb.split_conserves` |
| `fees.server` | `UnbLaunch.free_failure_costs_nothing` |
| `fees.smallest_unit` | `Unb.bounty_dust_line_never_counts` |
| `refund.max_fail_rate` | `UnbLaunch.fail_backstop_whatever_estimate`, `UnbLaunch.free_failures_bounded`, `UnbLaunch.over_cap_failure_pays_in_full` |
| `refund.min_lines` | `UnbLaunch.fresh_payer_free_failures` |
| `ranking.prior_a` | `UnbLaunch.shrunkRate_mono` |
| `ranking.switch_margin` | `UnbLaunch.passes_never_lose_switch` |
| `liveness.detection_lag` | `UnbLaunch.downEpochs`, `UnbLaunch.down_month` |
| `liveness.penalty_cap` | `UnbLaunch.penalty`, `UnbLaunch.penalty_le`, `UnbLaunch.downEpochs`, `UnbLaunch.down_month` |
| `allocation.public_pool` | `UnbLaunch.allocation_sums` |
| `allocation.reserve` | `UnbLaunch.allocation_sums`, `UnbLaunch.reserve_outflow_le_allocation` |
| `allocation.team` | `UnbLaunch.team_release_bounds`, `UnbLaunch.launch_schedule_values` |
| `allocation.treasury_1` | `UnbLaunch.treasury1_release_bounds` |
| `allocation.treasury_2` | `UnbLaunch.treasury2_release_bounds` |
| `vesting.lock_long` | `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.locked_releases_nothing` |
| `vesting.lock_short` | `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.locked_releases_nothing` |

## Annex D. Decisions behind the chosen rules

*Informative.* The chosen rules cite these decision nodes: `decide.route-coins`, `decide.route-coins-only`, `decide.route-coins-direction`, `decide.build-on-arc-native`, `decide.fetch-buys`, `decide.users-stake-no-weight`, `decide.one-part-to-stake`, `decide.split-by-stake`, `decide.rank-cap-no-clock`, `decide.rank-collateral`, `decide.capital-copy-accepted`, `decide.quint-round-2`, `decide.quint-round-3`, `decide.quint-fixes-10nov`, `decide.bounty-confirm`, `decide.miss-pledges`, `decide.coins-keep-91`, `decide.coins-never-expire`, `decide.early-cheaper`, `decide.stake-earns`, `decide.no-bond`, `decide.no-fraud`, `decide.no-execute`, `decide.execute-to-site`, `decide.no-repairs`, `decide.no-server-bond`, `decide.no-credential-leak`, `decide.seeding-natural`, `decide.delist-not-a-power`.

## Annex E. Rules whose node lacks a field

*Informative.* Client and both-rules whose graph node has no `why_follow`, so this spec cannot say why a peer follows them: R1.4, R1.6, R1.13, R1.15, R1.18, R1.19, R1.20, R1.22, R1.23, R1.24, R1.25, R1.29, R1.30, R1.31, R1.33, R1.35, R1.36, R1.37, R2.2, R2.5, R2.7, R2.8, R2.9, R2.10, R2.11, R2.12, R2.13, R2.14a, R2.15, R2.16, R2.19, R2.20, R2.21, R2.22, R2.24, R2.25, R2.26, R2.27, R2.28, R2.29, R3.1, R3.2, R3.3, R3.4, R3.6, R3.7, R3.9, R3.10, R3.11, R3.12, R3.17, R3.18, R3.19, R3.21, R3.22, R3.28, R3.31, R3.32, R3.33, R3.34, R3.36, R3.37, R4.15, R4.17, R4.19, R4.21, R4.26, R4.27, R4.32, R5.2, R5.3, R5.4, R5.5, R5.6, R5.7, R5.16, R5.17, R5.18, R5.19, R5.20, R5.22, R6.12, R7.1, R7.3, R7.4, R7.5, R7.9, R7.11, R7.12, R7.13, R7.16, R7.17, R7.18, R7.19, R7.20, R7.21, R7.22, R7.23, R7.24, R7.25, R7.26, R7.27, R7.28, R7.29, R10.1, R11.10.

Rules whose graph node has no `where`: R0.1, R0.2, R0.3, R0.4, R0.5, R0.6, R0.7, R1.1, R1.2, R1.3, R1.8, R1.9, R1.11, R1.12, R1.14, R1.34, R2.1, R2.3, R2.4, R2.6, R2.23, R3.16, R3.30, R4.7, R4.8, R4.16, R4.31, R6.13, R7.6, R7.15, R7.30, R7.31, R7.32, R7.33, R7.34, R8.12, R9.2, R9.4, R9.4a, R9.16, R9.28, R9.28a, R9.30, R10.12, R10.13, R10.14, R10.15, R11.1, R11.3, R11.4, R11.5, R11.6, R11.7, R11.8, R11.9, R11.11, R11.12, R11.13, R11.14.
