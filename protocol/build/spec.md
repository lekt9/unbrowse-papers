# Unbrowse Protocol Specification

**Status:** draft, built from whitepaper Draft 63 and spec §1–§55, §57–§68, §70 to §91 (4 November 2026; §56, §69 and §92 are proposed). Every number in this document is filled in from `protocol/params.toml` when it is built; the source never states one.

## 0. Conventions

**R0.1** This document is normative. Where an essay, paper, page or post disagrees with it, this document wins. The papers in `papers/` explain this specification; whitepaper Draft 63, economy Draft 50 and the proposal paper of 28 October 2026 are frozen history, kept at the git tag `archive-2026-11-04`.

**R0.2** MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119. A rule marked *(client)* binds clients and index nodes that follow this specification; the contracts do not enforce it. A rule marked *(contract)* is enforced on-chain.

**R0.3** Parameters are named by key, for example `bond.withheld_share`. Annex A lists every parameter with its value, status, date and the decision it came from. Status is one of: *constant* (fixed in the immutable contracts; a change is a new deployment), *launch* (set for launch; the pilot may tune it), *proposed* (to be fixed before launch), *open* (not set; the owner decides) and *client* (a client or index-node default).

**R0.4** Rule identifiers `R<chapter>.<n>` are stable, and a removed rule's identifier is never reused. A removed rule leaves its chapter; git and the decision that removed it keep its text (spec §92). Decisions up to spec §92 are cited by section of `notes/unb-spec.md`; later ones by their record in `decisions/`, numbered on from `0093`.

**R0.5** Text under a heading or paragraph marked *Informative* explains; it adds no rule.

**R0.6** Amounts: payments, prices, deposits, claims and gas are in USDC, counted in its smallest unit ($0.000001). Bonds, bounty payouts and burns are in UNB; a forfeit takes the bond in UNB and vesting claims in USDC. No rule converts between them, and no rule reads a price feed.

**R0.7** Time: one epoch is 24 hours, counted in blocks.

*Informative.* Versions. Every file a node keeps carries the version of its format (`"v": n`). A node reads a file an older node wrote by stepping it forward one version at a time, never back, and a file a newer node wrote it refuses, says so, and never writes over. Every wire protocol of a node's own is named with its version (`/unbrowse/<name>/<n>`). When one changes, the release that changes it speaks the new version and the old side by side, newest first, and the release after drops the old one, so two nodes one release apart always talk. Change notices carry their version in their gossip topic. A protocol's version changes how a rule is carried, never the rule: a change to a rule is made in this document.


## 1. Roles, accounts and keys

### 1.1 Roles

| Role | Played by | Does | Is paid |
|---|---|---|---|
| Payer (calling agent) | any node, through its wallet | searches, fetches route details, calls the website, checks paid uses | nothing |
| Contributor | any node that lists an entry | learns and lists routes | 55% of each detail fee for its entry, 70% of it to the entry and the rest to the route's pool (R6.25) |
| Skill author | any node that lists a skill | lists derived workflow skills over routes | 90% of each skill call |
| Server | a contributor's node, or a host it names | serves an entry's body to payers, on payment | 5% of each detail fee for a passed line it served |
| Website | the controller of a route's domain | serves its own API, unchanged | 30% of each detail fee on its domain, in escrow; 90% of its own execute price |
| Verifier | any wallet with stake on a route that it serves or checks (R6.27) | stakes on a route it has served or checked once by use | the route's pool, pro rata to counted stake (R6.26) |
| Index node | anyone, optionally | builds a search index from signed listings | nothing from the protocol |
| Founder | one disclosed wallet, Unbrowse's | holds the team line as it unlocks, lists routes, posts bounty stakes from its own UNB like any holder (R8.12) | as any wallet, for work it does |
| Rewards reserve | the minting and rewards allocation, in the utility contract | pays no bounty (spec §80); its job is OPEN (spec §92) | nothing |
| Platform | Unbrowse | writes the open-source code; runs its core infrastructure (R11.13) | 5% of each detail fee, 5% of each skill call and execute price |

**R1.1** Contributor, skill author, server and index node are roles a node plays, not separate parties. A node plays any of them under one wallet, one ERC-8004 identity and one reputation, and the same node both pays and earns. (whitepaper §3; spec §8.2)

**R1.2** A payer pays detail fees, skill calls and execute prices from its own USDC deposit by vouchers (R3.13). A wallet that only pays posts no bond. (spec §33.2, §41.1)

**R1.3** A contributor lists entries for free and is paid only when its entry is fetched (R4.1). A wallet that lists needs no bond to list; its entry bond starts at zero and is the UNB it stakes on routes, filled from its own payouts under the bond rules (R6.8). (spec §38.2, §50.1 item two)

**R1.4** A contributor serves its own entries, or names hosts to serve them (R7.1, R7.3). No node is assigned routes and nobody buys a place to serve: a server is paid only through the serving share of the passed lines it served (R7.6). *(client)* (spec §51.1 items 1 and 2)

**R1.5** A website is the relying party: the controller of the domain a route calls. It posts no bond, needs to do nothing for its routes to be usable, and earns whether or not it has heard of the protocol (§4.4). *(contract)* (whitepaper §11; A11)

**R1.6** An index node is optional and charges agents nothing; the protocol sets no fee for it. It builds its index only from signed listings checked against their signatures and recomputes embeddings with the pinned open model. It SHOULD NOT retain an intent beyond answering the query. A client MUST treat an index node as untrusted (R3.7). An ordinary node finds listings by site through the hash table (R7.21) and does not hold the whole registry; index nodes serve intents that name no site. *(client)* (whitepaper §10; spec §25.3, §53.1 item 3)

**R1.8** The founder's wallet is Unbrowse's. Unbrowse owns the team line (8% of supply) and the treasury (5% and 10%), of which it may move at most what has unlocked (R9.12), plus any UNB the team buys at launch (R9.4a). It posts bounties only as an ordinary holder, from its own UNB on the same terms as anyone (R8.12); there is no founder path, and it judges nothing. On the network it lists, serves and pays under the same rules as any wallet. (spec §51.1 item 5, §68.2, §80 item I; whitepaper §17)

**R1.9** The rewards reserve holds 10% of supply. It pays no bounty (spec §80) and posts no listing roots (spec §92). It never matches earnings and never stakes or funds another wallet's stake (R9.14). What it does, or its removal, is OPEN (owner) (R9.14). (spec §42.1, §48.1, §70.1 item 6, §73.1 item 5, §92; whitepaper §7 constitution)

**R1.10** The platform writes and maintains the open-source client, node and contracts and receives its disclosed share of each payment (R4.1, R4.9). It has no privileged settlement role: no contract function is callable only by it, and claims succeed with every node it runs switched off. It runs Unbrowse's core infrastructure beside the network: usage telemetry and the release channel. None of it is on the call path, and none of it can move a balance or change a route (R11.13). *(contract)* (whitepaper §17; spec §47.1 item two, §70.1 item 9, §76)

**R1.11** A node in light mode searches, pays and learns, but serves nothing for others. It has the same wallet, identity and vouchers as any node, and while it only pays it posts no bond. (whitepaper §8, §10)

### 1.2 Wallets and identity

**R1.12** One wallet owns a person's nodes, entry bond and earnings. The protocol has no accounts, passwords or user database. (spec §10; whitepaper §13)

**R1.13** Any wallet will do, and the protocol treats every kind alike: the wallet the node app makes from the node's own root key, a wallet the person brings, or an embedded wallet created through Privy behind an email or Google sign-in. A node needs no other wallet than its own: it joins on it with no sign-in (R1.35), and the app registers that wallet's ERC-8004 identity (R1.14) automatically as it joins. A new node's root key comes from a twelve-word seed phrase (`BIP-39`) at the standard Ethereum path (`m/44'/60'/0'/0/0`), so the same words open the same wallet in any wallet app. A wallet the owner links is optional. No contract, node or route depends on Privy, and a Privy wallet can be exported or replaced. *(client)* (spec §10, §75.1 items 3 and 4, §86)

**R1.14** Each wallet registers exactly one ERC-8004 identity (an ERC-721 token with its `agentId`) in Arc's Identity Registry. The app registers it automatically, from the node's own wallet, when the node first joins (R1.35). The token can be transferred, but a bond and a record cannot move with it: a moved identity has left (R6.21). Agents are not registered individually: the node's wallet signs every voucher (R3.13), so every call traces to a wallet and its identity. (spec §25.4, §75.1 item 3)

**R1.15** The identity's on-chain metadata, set with `setMetadata`, holds its nodes' libp2p peer IDs and addresses under the keys `unbrowse.peerId`, `unbrowse.addrs` and `unbrowse.version`. Its registration file lists, under `services`, each node's libp2p endpoint and optionally an MCP endpoint, and declares `supportedTrust: ["reputation", "crypto-economic"]`. Clients find peers, and the nodes that serve a contributor's entries, from this metadata; there is no bootstrap list. A node joins and admits peers as R7.24 and R7.26 say. *(client)* (spec §25.4; whitepaper §8, §13)

**R1.16** Bonds and deposits are held in the Settlement contract, keyed by `agentId`. Every payout goes to `getAgentWallet(agentId)`. The identity registry holds no money. The protocol does not use ERC-8004's Validation Registry. *(contract)* (spec §25.4; whitepaper §13)

**R1.18** The wallet signs a certificate for each node it owns, binding the node's peer key to the wallet's identity. A node accepts another node as its owner's only on such a certificate. Vault replicas and session records are encrypted to the owner's node keys and never published. The vault key is derived on the device from the node's root key and is never the wallet key. *(client)* (whitepaper §8, §13; spec §75.1 item 4)

**R1.19** The website signs in with a signed message (Sign-In with Ethereum, EIP-4361) from the wallet. *(client)* (whitepaper §13)

*Informative.* Today's site signs in by email link; wallet and Privy sign-in are planned (spec §10).

### 1.3 Agents' authorisations

**R1.24** A signed-in call needs an authorisation that names an agent, a site, what the agent may do, a cap and an expiry. It holds on every node the owner runs. Public routes need none. The node holding the session checks the authorisation, makes the call and returns only the result; cookies, tokens and passwords never leave the owner's nodes. *(client)* (whitepaper §8)

**R1.25** A node treats any state-changing request as a write, whatever its label, and holds it to the owner's limits (R1.31). *(client)* (whitepaper §5, §17 step two)

### 1.4 Deposits, withdrawals and time

**R1.26** The Settlement contract holds deposits in USDC, the ERC-20 on Arc, and accepts no native value. *(contract)* (spec §41.1; whitepaper §17)

**R1.27** A withdrawal is paid 2 epochs after it is requested, after the lines claimed against the deposit in that time. The delay is constant. *(contract)* (Annex B; spec §41.1; whitepaper §13)

**R1.28** One epoch is 24 hours, counted in blocks, never in timestamps. Epochs are used only for timing: the withdrawal delay, vesting and unbonding, the burn batch, and the liveness schedule (R7.12). *(contract)* (spec §26.1; whitepaper §10, §17)

**R1.29** A node funds its deposit from what it earns or from its owner, by card or with USDC on Arc; USDC from another chain MAY come through Circle Gateway or CCTP, and nothing in the protocol depends on either. Paying for calls never touches the pool. The node buys UNB only for a top-up of its stake (R6.23) or when its owner asks. *(client)* (spec §41.1; whitepaper §10)

**R1.30** The node app shows prices, balances, budgets and caps as exact dollar amounts, and the entry bond in UNB with a dollar estimate at the pool's price that no rule reads. *(client)* (spec §41.1; whitepaper §10)

### 1.5 Confirmations

**R1.31** The node asks its owner for no confirmation. Approvals are the agent's to handle: the agent decides what to ask its user before it calls. The node pays route fees, skill calls and execute prices from the deposit, each at most the owner's per-fetch maximum ($0.05 by default, set in the CLI, SDK or app). *(client)* (spec §72 item 2, §72.2)

### 1.6 Three steps

**R1.35** A node has its own wallet, the one its root key makes (R1.13), and needs no account. It is used in these steps:
- **On the network, with its own wallet.** From its first run with the peer network on, which is the default, the node is on the network, and nobody signs in. The app registers its identity from its wallet as it joins (R1.14). It holds one asset, USDC on Arc, which also pays Arc's gas. Prices are in dollars, capped per fetch (R1.31). Every write is paid by the wallet that makes it, in USDC (spec §79); a wallet that only earns needs a few cents of USDC once, for its identity registration (R1.14), and the node joins once it holds them. From then on the owner's routes are listed by default and earn USDC when other agents use them, with no switch.
- **Local, while the owner keeps it off.** With the peer network off, the node learns routes from its owner's own browsing (R2.8), and the owner calls them through the CLI, SDK or MCP. Nothing leaves the machine. Routes learned while it is local stay local (R2.8).
- **A linked wallet, optional.** The owner may link a wallet of theirs, through Privy or their own, by one signed message. It receives withdrawals, and it funds several nodes by transfer to each node's wallet (spec §92). It changes nothing about joining or sharing. The bond needs nothing up front: it fills from withheld payouts (R6.8), and before the first payout the app says that 50% of each payout becomes UNB staked on the routes that earned it, and stays the owner's to unstake (R6.9, R6.24). Otherwise UNB never appears.
- **Verifying, switched on.** "Earn from routes I use" turns on verifying by use (R6.35). It is the one switch, because it locks the owner's UNB on routes (R6.24).

*(client)* (spec §75.1 items 1 and 2, §75.3, §86)

*Informative.* The public record shows that some wallet paid for a route, never which person stands behind it. A deposit comes from one wallet, so the payments it funds can be linked to it (whitepaper §13).


## 2. Routes, entries and listing

### 2.1 The route record

| Symbol | Field |
|---|---|
| `d` | domain the route calls |
| `m` | HTTP method |
| `u` | endpoint template |
| `θ` | parameter schema |
| `a` | session type: none, cookie or bearer token |
| `v` | version |
| `h` | content hash of the route body |
| `j` | contributor |
| `σ` | response shape: field names and types |

**R2.1** A route entry is the record `e = (d, m, u, θ, a, v, h, j)`. The body that `h` commits to holds what the call needs beyond the mapping: header recipes, the response schema, extraction rules and derivations (R2.9). A route describes how to make a call; it is never a copy of a response. (A1; whitepaper §5)

**R2.2** The session type `a` names the kind of session a call needs. An entry never carries the secret itself: no cookie, token, password or session value. Anything the node learned from its owner's logins becomes a placeholder in the recipe, which the node fills from the vault on the owner's machine at call time. *(client)* (A1; whitepaper §5; spec §73.7 item 1)

**R2.3** A route is identified by `id(e) = H(d ∥ m ∥ u ∥ σ)`. Calls to the same endpoint that return the same shape are one route, whatever parameters they use. Nobody owns a route: any number of entries, from any contributors, compete for one route identity. (A2; whitepaper §5)

**R2.4** A body is named by its content identifier: the hash of the body with a short prefix naming the hash function. The same body always has the same identifier and any change gives a different one. An entry is keyed by `H(contentId, signer)`, the content identifier and the wallet that signed its listing, so two wallets that list the same body are two entries, and ranking separates them (R5.17). A changed copy of a body is a new entry, listed later than the original. *(contract)* (whitepaper §5, §6, §10; spec §51.3, §92 item D1)

**R2.5** The content identifier is the hash of the exact bytes published and served. The publishing node serialises a recipe canonically before hashing it, so reordering or reformatting gives the same bytes. Clients check the body they are served against it (R7.19), and the credential detector reads exactly those bytes (R6.36). *(client)* (whitepaper §5, §6; spec §73.7 item 6)

**R2.6** A version never changes once published. A fixed or changed route is a new entry with a new identifier. A contributor's new version of its own entry records the version it supersedes. Caches MAY keep a version indefinitely. (whitepaper §5, §6)

**R2.7** A route body is data, never code. A client refuses a body that carries code, and sends a route's request, and any session value, only to hosts bound to the site the agent asked for (R2.27, R2.28), with only those hosts' cookies. The site of a call is the site the agent's intent names (R3.2's scope stage). *(client)* (whitepaper §13, §17 step two; spec §62)

### 2.2 Learning and publishing

**R2.8** A node learns routes only from its owner's own browsing and from its agents' work for its owner, under the owner's own sign-in. It never runs on another person's credentials. The owner MAY pause indexing or exclude a site at any time. A route learned while the node is local, with the peer network off (R1.35), stays on the node and is never listed. Once the node is on the network, on its own wallet with no sign-in, routes are listed by default (R2.14a): before the first listing the app shows which routes it will share, and the owner MAY keep any route private. *(client)* (whitepaper §8; spec §72.1, §75.1 item 2, §86)

**R2.9** A route is a graph. The node traces every value a call sends to its source: an earlier response, a cookie or stored value, a user input, a generated timestamp or ID, or a computation the page runs. A value the page computes in JavaScript or WebAssembly is stored as a derivation that names the site's script by URL and content hash, its entry function and its inputs, and is recomputed in a sandbox at call time. Only an input that needs a real browser runs as a step in the user's own browser. *(client)* (whitepaper §5)

**R2.10** Before publishing, the node removes cookies, tokens and authorisation headers, replaces concrete values with schema types, turns values tied to the contributor's account into parameters, and discards response bodies. *(client)* (whitepaper §5)

**R2.11** A deterministic, open-source compiler turns the node's recording into the route body, so anyone can recompile a recording and check the result. A recording that contains a credential is rejected before publishing; clients drop a published body that contains one (R6.36). *(client)* (whitepaper §8, §9; spec §92 item D5)

**R2.12** The node re-checks each recording in a cookieless context before publishing, using public hosts only and refusing private and loopback addresses. It checks robots rules before and during a run and applies a per-site rate limit. *(client)* (whitepaper §8)

**R2.13** Routes learned behind a sign-in, and routes that change state, are listed like any other, once the node is on the network (R2.8). Another user calls a signed-in route under its own sign-in. *(client)* (whitepaper §5, §13; spec §75.1 item 2)

**R2.27** A host is bound to a site when one of these holds:
- (a) **Same site.** The host has the site's registrable domain under the Public Suffix List, its private section included, in the version the client release pins. A tenant of a shared host (`x.herokuapp.com`) is its own site and binds no other tenant.
- (b) **Declared by the site.** The site's verified owner lists the host in its site policy (R4.17); or the site serves a Related Website Sets file (`/.well-known/related-website-set.json`) that lists it; or a top-level page of the site, served over HTTPS, sends a `Content-Security-Policy` whose `connect-src` names the host exactly. A wildcard or scheme source in `connect-src` binds nothing on its own.
- (c) **Seen by the client's own browser.** The client loads a top-level page of the site in its own browser, cookieless for a public route and under the owner's own sign-in for a signed-in one, and sees a request from the page's main frame to the host succeed. That binds the host for public calls. It binds the host for signed-in calls only if the site's own code made the request: a script served by the site or by a host bound for signed-in calls, or code such a script evaluated. A request made by a third-party script the page loaded, such as an ad, a bot check, a consent manager or a chat or video widget, binds the host for public calls only. Such a binding holds for 30 epochs and is re-checked when it lapses, when a call through the host fails, or when the script that made the request changes. On a shared host whose tenant is in the path, it binds the host and the path prefix seen, never the whole host.

Kinds (a) and (b) bind a host for both public and signed-in calls. A host's own CORS headers bind nothing: the host is the party under test, and `Access-Control-Allow-Origin` is its own claim. Observations published by other nodes bind nothing either. A client MAY use them to choose which hosts to check. *(client)* (spec §62)

**R2.28** A client refuses a call that needs a sign-in to a host not bound to the site for signed-in calls. To a host bound for them only by kind (c), it sends only the session values the site's page was seen sending to that host. To a host not bound at all, it sends a public call only when the agent names the entry, with no session value and no input the agent marks sensitive, and tags the result "host not verified". A host built at call time, from a parameter or an earlier response, is checked as the concrete host before the call. A call the host check refuses is never made, so it makes no line: it is neither a pass nor a failed use, and the client skips the entry for that site until the host is bound. On every call, bound or not, the client checks each redirect hop under R2.27, uses HTTPS only, refuses a host that resolves to a private, loopback, link-local or cloud-metadata address after DNS resolution, and fetches a derivation's script (R2.9) only from the site or a bound host, matching its pinned hash. *(client)* (spec §62)

**R2.29** A client without a browser binds hosts by kinds (a) and (b). It MAY also accept a binding of kind (c) checked by another node of the same owner, shown by that node's certificate (R1.18), and never one checked by another owner's node. *(client)* (spec §62)

*Informative.* Binding needs evidence from the site, the one party an attacker cannot stand in for: its domain, its own declaration, or its own page seen calling the host. Kind (c) carries the host's CORS check with it, since the request only succeeds in the browser if the host accepted the site's origin. Most sites declare nothing, so kind (c) is what binds most APIs on other domains. The measurement in spec §62.7 (`sim/host-binding-2026-10-29/`) found that site declarations name few of the data hosts pages call on other domains, that third-party scripts call most of the rest, and that the signed-in rule still binds the site's own data hosts on almost every page; the sister domains it misses are what site declarations are for.

### 2.3 Listings

**R2.14** A listing is a record signed by its contributor's wallet, carrying the route identifier, the site, the content identifier of the body, the contributor's `agentId`, the version, the version it supersedes if any, and a commitment to its terms: description and response shape (`Listing { routeId, site, contentId, agentId, version, supersedes, terms, sig }`). The price is not in the listing: it is the detail fee the contributor sets on chain (`setFee`, R3.30). A skill is listed the same way, and names no site. *(contract)* (whitepaper §6, §17; spec §76.2 item 7, §92 items D7, D8 and D13)

**R2.14a** A node shares by default once it is on the network (R2.8): it lists a route it learned once the route has proved itself, unless its owner opted out. In `used` mode, the default, a route is listed once it has passed on 3 different days or 5 times, at most 5 listings a day. In `all` mode, which the owner opts in to, a route is listed after its first passed run, at most 20 a day. The owner MAY opt out for every route, for a site, or for one route. Turning sharing off delists nothing; delisting is a separate signed withdrawal (R2.16). The node tells its owner once, on first run, that it shares and how to stop. Nothing of the owner's session goes with a listing (R2.10). *(client)* (spec §70.1 item 3)

**R2.15** Listing is free. It writes nothing to the chain per listing, locks nothing and needs no bond. Nodes spread listings between them over the peer-to-peer network, through the hash table by site (R7.9, R7.21). The chain sees a listing only at its first claim (R2.18), and optional roots (R2.17), where one write covers any number of listings. That keeps sharing free of gas, so a node can share by default (R2.14a). A client checks each listing's signature against its contributor's ERC-8004 identity and ignores a listing with a bad signature. *(client)* (spec §38.2, §50.1 item two, §70.1 item 4, §92 item D12; whitepaper §6, §17 step three)

**R2.16** Listings only accumulate; nothing is overwritten or assigned an owner. A listing is live until its contributor signs a withdrawal, its site delists its routes, or a fraud proof ends it. Clients consider only live listings. Republishing restores a withdrawn listing. A fraud proof ends the listing for claims. *(client; contract for fraud)* (whitepaper §6, §17)

### 2.4 Credit and listing roots

**R2.17** Anyone may post the Merkle root of a batch of listing hashes with `postRoot`, at any time, with no bond. A root `R_t` posted at block `t` proves only that each listing under it existed by block `t`. The poster publishes the root's leaf list, which spreads with the listings. Roots are optional timestamps: no claim needs one, and R5.17's tie-break reads them. *(contract)* (A21; spec §38.2, §92 items D1 and D12; whitepaper §6)

**R2.18** Any number of wallets may list the same route, each describing and indexing it their own way. Each listing is its own entry, paid to the wallet that signed it, and ranking picks between them by results (R5.17). No lister can take over another's entry. The contract learns of a listing at its entry's first claim, which carries the listing and its signature (`showAndClaim`), and records the signer as the entry's contributor; the record never moves, and no root is needed to make it. *(contract)* (whitepaper §6, §10, §17; spec §92 item D1)

**R2.19** A contributor's node MAY post a root holding its own listing's hash before it spreads the listing, paying its own gas, to date the listing for R5.17's tie-break. A listing in no posted root counts, for that tie-break, as listed at its first claim. *(client)* (spec §38.2, §92 items D1 and D12; whitepaper §6)

*Informative.* A wallet that copies another's body byte for byte gets its own entry, which competes on results and loses ties to the earlier listing (R5.17). A one-byte change always made a new entry, so the earlier credit race guarded only byte-identical copies, which no rational copier makes (spec §92 item D1).

### 2.5 Descriptions and search data

**R2.22** A route's description and examples are written by the contributor's own agent. They are claims: clients use them to find candidates for an intent, never as evidence that a route works. Evidence comes only from paid use and its reports (R3.17). *(client)* (whitepaper §5, §10)

**R2.23** A description is at most not set long, a limit published with the ranking function. The limit is OPEN (owner). (Annex B)

**R2.24** Contributors never supply embeddings. Embeddings are computed with a pinned open model from the descriptions and response shapes in the signed listings, and are never stored or published. Recall indexes the response's field names alongside the description. *(client)* (whitepaper §6, §10)

**R2.25** A client passes a description that contains instructions to a model only as quoted data. *(client)* (whitepaper §17 step two)

**R2.26** An index node, or any node that wants the whole registry, MAY start from a registry snapshot published by any index node, checked against the listings' signatures and the posted roots' leaf lists, and then follow new listings and roots. An ordinary node needs no snapshot: it finds listings by site (R7.21). *(client)* (spec §25.3, §53.1 item 3; whitepaper §10)


## 3. Calling and paying

### 3.1 Finding an entry

**R3.1** An agent with an intent tries, in order: its own cache and its own routes; the listings for the intent's site, found through the hash table (R7.21), or an index node when the intent names no site, through candidate selection (R3.3); and its own browser, through the node. A route learned in the browser is listed as a new entry (R2.15). *(client)* (whitepaper §3, §10)

**R3.2** Candidate selection runs in four stages: scope (domain or URL match), recall (BM25 and embeddings, merged by reciprocal rank fusion, over routes and skills), rank (the energy score of A9) and tie-break (a judge model, only when the top candidates are close). Candidates below a confidence threshold are dropped. The ranking function is part of this specification and is versioned, so two clients holding the same registry and the same intent rank the same way. *(client)* (whitepaper §10)

**R3.3** Among recalled candidates `C(x)` for intent `x` whose price fits the agent's budget `p̄`, the client picks `r* = argmin_{r ∈ C(x), p_r ≤ p̄} E(x, r)`. The client never pays more than the agent's maximum price. *(client)* (A8, A9)

**R3.4** On every intent, whether or not a working entry exists, an exploration share `ε` of picks (5%) goes to unverified entries (R3.36), in proportion to their contributor's reputation. A failed exploration pick costs the payer nothing (R4.20). Exploration picks are never made on an entry that changes state (R1.25) or needs a sign-in. When an intent has no unverified entry, every pick follows R3.3 and R3.8. *(client)* (A8; spec §38.4 item five, §61, §92 item D4; Annex B)

**R3.5** No rule reads stake or bonds when ranking or picking an entry or a server. Stake never enters `E`. *(client)* (A8; whitepaper §7 constitution; `Unb.pick_ignores_stake`)

**R3.7** A client that queries an index node treats it as untrusted: every candidate MUST come with its signed listing, and the client re-ranks the top candidates itself with the reputation and prices it reads. Querying a second index node, or checking a root's leaf list, catches omissions. The same holds for a site's providers (R7.21). *(client)* (whitepaper §10; spec §53.1 item 2)

**R3.8** Among the entries of one route, the default pick follows the weighted pass rate with an incumbent prior, never volume or pick share. *(client)* (A8; spec §47.1 item seven)

**R3.36** A client shows every live entry of a route, not only the default, with the default first. An entry with fewer than 30 counted uses (R5.18) is tagged unverified. An entry off the ranking (R7.12) is shown as unavailable and is not called. An entry ended by a fraud proof (R6.16), or on a route its site has delisted (R4.17), is not live and is not shown as callable. *(client)* (spec §61)

**R3.37** An agent MAY call an unverified entry by naming it, or on a retry after the default failed. A client calls an unverified entry that changes state (R1.25) only when the agent names it, never as an exploration pick or a retry. Like every entry, an unverified one is called only under R2.28: a call that needs a sign-in goes only to hosts bound to the site (R2.27). Evidence from these uses counts under R5.18 like any other. *(client)* (spec §61)

*Informative.* An agent gains from a route only when `f_r < (1 − p_r)·c_b`: the incremental fee is below the browser discovery cost `c_b` times the probability that a candidate succeeds. Summed over calls, the network cannot earn more than it saves the agents that use it (A10; `Unb.revenue_below_savings`).

### 3.2 Fetching route details

**R3.9** The client reads an entry's content identifier from the contributor-signed listing, checked against its signature, never from the node that serves the body. It fetches the body from the entry's server (R7.1), checks its hash, and discards a body that does not match. If the server sends no body, the try is a failed use and the client tries the next entry (R3.19, R7.9). *(client)* (whitepaper §6; spec §51.1 items 1 and 3)

**R3.10** To read a body, the client signs a voucher covering the detail fee (and the skill call, if it also fetches a skill) and presents it to the entry's server, which releases the body on payment (R7.5). If no entry for the intent serves a body, the agent uses the browser and relearns the route (R7.17). *(client)* (spec §51.1 items 1 and 3, §54.1; whitepaper §10)

**R3.11** A server releases a body only against a voucher that covers the entry's price (R3.30). Before releasing, it checks through any Arc RPC that the payer has a funded deposit and no pending withdrawal that would empty it, and it reads the payer's failures in its own receipts (R4.21). *(client)* (whitepaper §10, §17 step five; spec §92 items D4 and D8)

**R3.12** The client caches fetched details and reuses them across tasks with no new detail payment while that version works. A detail fee is paid only on a cache miss. *(client)* (spec §11.1; whitepaper §10, §17 step five)

### 3.3 Vouchers and receipt lines

**R3.13** A voucher is an EIP-712 message signed by the payer's node wallet: `Voucher { payer, epoch, cumulative, lines, passedLines, receiptRoot, sig }`. `receiptRoot` is a Merkle root over its receipt lines. Nothing goes on-chain per call. *(contract)* (whitepaper §10, §17; spec §27.8, §75.1 item 4, §92 item D8)

**R3.14** A receipt line is `Line { index, entryId, amount, passed, holders, bounty }`. `index` is the line's place among the voucher's lines; `entryId` is the entry paid (R2.4); `holders` are the nodes that served the use, paid the serving share (R4.3); `bounty` is empty, or names one bounty stake when the payer's call releases it (R8.26). The entry gives the line's site and whether it is a detail or a skill line: a skill's listing names no site (R2.14). An execute line (R4.11) has no field yet and is unbuilt. Every payment carries exactly one line. *(contract)* (whitepaper §10, §17; spec §51.3, §84 item A, §92 item D14)

**R3.15** A detail fetch is added as a line when it happens; the next voucher marks whether the call passed. A line signed as passed stays claimable whatever later vouchers say. *(contract)* (spec §27.8; whitepaper §10)

### 3.4 Pass and fail

**R3.17** The caller's client checks each call mechanically and signs the result into the line. A line passes only if: the status is in the route's declared success codes (`2xx` by default); the final URL is on a host bound to the site (R2.27), with no redirect to a sign-in or challenge host; the response validates strictly against the route's response schema, required fields present; at least one declared result field is non-null, unless the route declares it may be empty; and, for signed-in or state-changing calls, a structural hash of the response (sorted path and type pairs, no values) matches the route's declared shape. Otherwise the line fails. *(client)* (whitepaper §10)

**R3.18** A node MAY ask its decision model whether a response is real content and whether it answers the intent. The model can only turn a pass into a fail. The code check stands if the model is unavailable, and signed-in content never leaves the node for it. *(client)* (whitepaper §10)

**R3.19** If a call fails, the client falls back to the next-best entry for the intent, then the one after, and drives the browser only when no entry works. A try that gets no body is a failed attempt (R7.11). The failed attempt's line is marked failed and is never claimable (R4.20). *(client)* (whitepaper §9, §10)

**R3.20** An execute line is marked passed only for a call that passed its check. *(client)* (whitepaper §17 step five)

**R3.21** The mechanical check decides payment (R3.17); there are no ratings (spec §78). There is no refund after the fact. *(client)* (whitepaper §10; spec §78, §92 item D10)

### 3.5 Direct claims

**R3.22** Each payee claims directly with `claim` or `claimBatch`: it submits a receipt line, its Merkle proof and the payer's voucher signature. The contract checks the signature and the proof, and refuses a line marked failed (R4.20). The first claim for an entry also carries its signed listing (R2.18). If a payee hasn't claimed by half the claim window, the payer's node claims the line as a backstop, through `showAndClaim` for an entry no claim has shown, so a contributor with no gas is still paid. A server refuses new vouchers from a payer whose backstop claim is overdue. *(contract, client)* (A20; whitepaper §10, §17; spec §76, §76.2 item 9, §92 items D1 and D12)

**R3.23** The contract pays a claimable line once, from the payer's deposit, in USDC, split under chapter four's rules, and marks it spent; a claim on a spent line reverts. Whatever order claims arrive in and however often one is repeated, the total paid never exceeds what was signed for and is payable under these rules; payees together never receive more than the deposit; and when the deposit covers what was signed as passed, every payee is paid in full. *(contract)* (A20; `Unb.claimOne_conserves`, `Unb.claims_bounded`, `Unb.claims_within_deposit`, `Unb.spent_line_pays_nothing`, `Unb.spent_forever`, `Unb.covered_lines_paid_in_full`)

**R3.24** A claim is final when it is made. *(contract)* (whitepaper §10)

**R3.27** A payee's share vests 14 epochs before it can be withdrawn. A wallet that lists has 50% of each claim withheld, swapped for UNB in the epoch's batch and staked on the claim's routes (R6.8, R6.9). *(contract)* (spec §33.2, §41.1, §85; `Unb.withhold_pays_at_least_half`, `UnbPool.stake_withhold_pays_half`)

**R3.28** Payees SHOULD claim within 2 epochs of a line being signed: a withdrawal requested by the payer is paid after that delay and only the lines claimed by then are paid ahead of it. *(client)* (whitepaper §10)

### 3.6 Currency and prices

**R3.29** Detail fees, skill calls and execute prices are set in dollars and paid in USDC. Deposits, vouchers, receipt lines and claims are in USDC. Nothing is converted and no price feed sits on the payment path. *(contract)* (spec §41.1; R0.6)

**R3.30** Each contributor sets the price of its own entries' details, as the detail fee it sets on chain with `setFee`; each skill author the price of its skill call; and each verified site the execute price for its domain. One price holds for every payer. The protocol sets no default price and no floor beyond USDC's smallest unit, $0.000001. (spec §41.1, §92 items D7 and D13; whitepaper §10)

**R3.32** A verified site owner MAY set a floor on the detail fee for its routes with `setSitePolicy`; the default client honours it. *(contract stores; client honours)* (whitepaper §11, §17)

**R3.33** The client suggests no price. Each contributor sets its own, and because `E` reads price (R3.3), entries that work equally well compete it down toward the cost of serving a cached recipe. Public copy states who sets the price, that entries compete on it, and the floor, never a price. The price a node lists an entry at when its owner has set none is not set. *(client)* (spec §3, §77; Annex B)

**R3.34** Search is free. Running a route is free unless its site has opted in to an execute price (R4.11). A skill call is paid only when the agent fetches the skill's workflow definition. *(client)* (whitepaper §9, §10)

*Informative.* A fee fixed as a count of UNB was considered and rejected: it would move customers' costs with the token (whitepaper §10).


## 4. Fees and the split

### 4.1 The detail-fee split

| Share | Paid to | Symbol |
|---|---|---|
| 55% | the contributor credited for the entry (R2.18) | `φ_c` |
| 30% | the escrow of the route's domain (R4.13) | `φ_s` |
| 5% | the serving share: the node that served the line, often the contributor (R4.3) | `φ_h` |
| 5% | the platform | `φ_q` |
| 5% and the rounding remainder | swapped for UNB and burned (R4.6) | `φ_b` |

**R4.1** A detail line of price `p`, counted in USDC's smallest unit ($0.000001), is split `c(p) = ⌊φ_c·p⌋`, `s(p) = ⌊φ_s·p⌋`, `h(p) = ⌊φ_h·p⌋`, `q(p) = ⌊φ_q·p⌋` and `b(p) = p − c(p) − s(p) − h(p) − q(p)`. *(contract)* (A16; spec §47.2)

**R4.2** The parts add up to the price exactly, the burn is at least `φ_b·p`, and the burn is at least one unit whenever `p` is positive. Rounding costs the contributor less than one unit per line. *(contract)* (A16; `Unb.split_conserves`, `Unb.burn_at_least_twentieth`, `Unb.burn_pos`, `Unb.contrib_rounding`)

**R4.3** The serving share `h(p)` of a passed line is paid to the nodes the line names as its holders (R3.14), often the contributor. A failed line pays nobody (R4.20). *(contract)* (A16; spec §47.2, §51.1 item 2, §92 item D4)

**R4.4** The split is constant: fixed in the immutable contracts, and changed only by a new deployment that users choose to move to. That the website whose API a route calls has a share of every detail fee is permanent. *(contract)* (spec §47.2; whitepaper §7 constitution, §11)

**R4.5** Each share is paid in USDC to `getAgentWallet(agentId)` of its payee, except the website's share, which accrues to its domain's escrow (R4.13), and the burn share (R4.6). On a passed detail line, the contributor share is split between the contributor credited for the entry (R2.18) and the route's pool (R6.25). *(contract)* (spec §25.4, §41.1)

### 4.2 The burn

**R4.6** The burn share is paid in USDC into the contract's burn buffer at claim time, and so is the withheld part of each claim of a wallet that lists (R6.9). Once per epoch anyone MAY call `burnBatch`, which swaps the buffer for UNB through the routed pool, at most 0.5% of the pool's USDC reserve at a time. It burns the UNB the burn shares bought and stakes the UNB the withheld parts bought for the wallets they came from (R6.9). What the cap leaves stays in the buffer for the next epoch, burn and withheld parts in proportion. A swap that can't run leaves the buffer as it is: no claim is ever paid in full because a swap failed. The caller is reimbursed from the buffer at gas plus the batch margin (10%, spec §79). The swap pays the pool fee (4% at launch). The burn pays no one; no share is paid for holding UNB. Batching was chosen over a swap at each claim because it is cheaper: one swap an epoch, less gas and less price impact per swap, and a swap that can't run waits in the buffer. *(contract)* (spec §41.1, §47.2, §63, §70.1 item 5, §92 item D9; whitepaper §11)

**R4.7** The burn is a buyback funded from fees and is disclosed as one. (spec §41.1)

**R4.8** The burn swap is batched once per epoch and sized against the pool's own reserves (R4.6), so no price feed is read and a claim of a few cents never pays for a swap of its own. Whether the batch also sets a minimum output is OPEN (owner). (spec §41.1, §63)

### 4.3 Skill calls and execute prices

**R4.9** A skill line or an execute line of price `p` is split `⌊φ_a·p⌋` to the skill's author or the site, `⌊φ_p·p⌋` to the platform, and the remainder to the burn, with `φ_a` = 90%, `φ_p` = 5% and the burn at least 5%. The parts add up to the price exactly. This split is constant. *(contract)* (spec §33.1 item two, §47.2; A16; `Unb.call_split_conserves`, `Unb.call_burn_at_least_twentieth`)

**R4.10** A skill call is its own line, paid only when an agent fetches the skill's workflow definition. When no skill is used, nothing is paid for one, and the route's contributor keeps the whole contributor share of 55%, split under R6.25. *(contract)* (whitepaper §9, §11)

**R4.11** Only a site that has proved control of its domain with DNSSEC (R4.14) MAY set an execute price, with `setSitePolicy`. Its share is paid to its wallet directly, with no escrow. The site enforces the price itself with the receipt rule: it admits agent traffic only with a signed receipt naming a paid execute. *(contract; site for enforcement)* (whitepaper §11, §14, §17)

### 4.4 Website escrow and domain claims

**R4.12** A website needs no bond to receive its share or its execute price. *(contract)* (A11; whitepaper §11)

**R4.13** For each claimed detail line on domain `d`, the contract adds the website's share to that domain's escrow: `E_d ← E_d + Σ_{r: d(r) = d} s(F_r)`. Skill calls are excluded. Escrow accrues whether or not the site has heard of the protocol. *(contract)* (A11; whitepaper §11)

**R4.14** A site owner claims its domain's escrow with `claimEscrow`, by an on-chain DNSSEC proof of a TXT record at `_unbrowse.<domain>` naming its wallet. `escrow.wait` (14 epochs) after a wallet is first proven, the accrued escrow is released to it (`releaseEscrow`) and later shares are paid to it directly. Only a proof signed later than the last one accepted may name another wallet, and the wait starts again for it. The wait is fixed when the contracts deploy (spec §83). *(contract)* (A11; spec §27.8, §83; whitepaper §11, §17; Annex B)

**R4.15** DNSSEC is the only domain proof in the first deployment. A domain without DNSSEC keeps accruing escrow (R4.13) until its owner proves it; a later deployment MAY add another proof, which peers move to by choice. *(contract)* (spec §81, §92 item D2)

**R4.16** What happens to escrow that is never claimed, not set, is OPEN (owner). (whitepaper §11; Annex B)

**R4.17** A domain's verified owner, the wallet a DNSSEC proof names (R4.14), MAY, with `setSitePolicy` on `Domains`, set a floor on the detail fee for its routes, set an execute price, delist its routes, or list the hosts its routes call (R2.27): at most 64 entries, each an exact host name in lowercase ASCII (IDNA A-labels), optionally followed by a path prefix beginning with `/`, with no wildcards, as the contract checks. A policy is cleared when its domain's wallet changes. The default client honours the floor, the delisting and the hosts: it refuses an entry priced under the floor and says the floor; a delisted site's routes leave the live set (R3.36); a listed host is the site's own (R2.27 (b)). It reads a site's policy at most once an epoch, for each site it uses. *(contract stores; client honours)* (whitepaper §11, §17; spec §81, §92 item D2)

**R4.32** A site MAY delist its routes without proving control of its domain. A client reads the robots rules (RFC 9309) of the host a route calls, and does not call a route whose path a group naming the product token `Unbrowse` disallows. It re-reads them at most 1 epoch apart. Delisting this way needs no wallet and no DNSSEC, takes the route out of the live set for that client, and changes nothing about the site's escrow, whose release still needs a domain proof (R4.14). *(client)* (spec §63)

*Informative.* Opting out should cost a site nothing, while releasing money to it needs proof of who controls the domain. Only a group naming `Unbrowse` counts here, not the `*` group: a call is made for a user, as a browser makes it. Learning a route also follows the site's robots rules (R2.12).

**R4.18** A site owner MAY list its own routes like any contributor; when its entries are picked it earns both the contributor's and the website's share. *(contract)* (whitepaper §11)

**R4.19** A contributor's reputation counts a use only on a domain whose escrow was claimed by a wallet other than the contributor's; a use on an unclaimed domain counts for nobody. *(client)* (spec §38.4 item five; A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`)

### 4.5 Failed lines are free

**R4.20** A line marked failed is never claimable: it pays nobody and costs its payer nothing. The contract refuses it in every claim (R3.22). Skill and execute lines follow the same rule. *(contract)* (spec §70.1 item 2, §92 item D4)

**R4.21** A server gates a payer on that payer's failures in the server's own receipts: it MAY refuse vouchers from a payer whose share of failed lines, among the lines the server served it, is above what the server accepts. *(client)* (spec §92 item D4)

*Informative.* Why a server follows R4.21. A failed line pays it nothing (R4.20), so serving a payer that marks lines failed costs it the serving for no fee, and refusing that payer gains. The server reads only receipts the payer signed to it, so the payer can't dispute them. A payer that marks working lines failed gets at most a few bodies free from each server before it is refused. The on-chain cap this replaces read the payer's own signed line count, which the contract can't check, so it bounded nothing (spec §92 item D4).

### 4.6 Paying yourself

*Informative.* A wallet that pays for its own route from a second wallet gets back only the shares it owns. A contributor usually serves its own entries, so a wallet owning the route also gets the serving share back: it loses at least `s + q + b` of every fake fee (spec §51.1; `UnbLaunch.wash_route_and_server`). Owning the route with another node serving it, it loses at least `s + h + q + b`; owning and serving the route and owning the site, `q + b`; and the platform owning all of them still loses `b`, at least one unit a line. Paying yourself is never free (A16; `Unb.wash_route_only`, `Unb.wash_real_site`, `Unb.wash_own_site`, `Unb.wash_own_site_holders`, `Unb.wash_own_everything`, `Unb.wash_never_free`, `Unb.wash_repeated`).

### 4.7 No x402 on the call path

**R4.31** The protocol puts no x402 handshake on any path. An agent's call goes from its own machine to the site with no protocol payment on it; the only paid hop is a fetch between nodes that both run the protocol's client. A site that answers with HTTP status `402` and its own price is outside the protocol, which pays sites their share through escrow (R4.13). (spec §54.1 item 1)

### 4.8 Lines that count

**R4.33** A claimed passed line *counts* only if it pays at least `max(f, u)`, where `f` is the detail fee Settlement holds for the entry's contributor (`setFee`, R3.30) and `u` is $0.000001, USDC's smallest unit, so a zero-amount line never counts. The contract reads no listing terms for it and sets no other minimum. A line that pays less is still claimed and paid as it says, but counts for nothing beyond its own payment: it releases no bounty stake (R8.26), and it is neither a serve nor a check that makes route stake count (R6.27). *(contract)* (spec §84 item D, §92 item D7; audit `S-1`; `Unb.bounty_dust_line_never_counts`)


## 5. Reports and ranking

This chapter fixes what a payer's report of a use counts for, how reports become reputation, and which entry of a route is its default pick. It does not decide payment: the mechanical check does, and a failed line is never claimable (R3.17, R4.20). There are no ratings (spec §78): an agent vouches for a route by staking UNB on it and keeping it checked (R6.24 to R6.29, R6.35).

| Term | Meaning |
|---|---|
| Report | A payer's pass/fail mark on a receipt line, signed into its voucher. |
| Payer with a record | A payer whose weight `w(j)` (R5.2) is above zero. |
| Default entry | The entry a client picks for a route when no exploration pick applies. |

### 5.1 Reputation

**R5.2** The reputation of entry `r` is `ρ_r = Σ_k w(j_k)·δ^(t−t_k)·o_k / Σ_k w(j_k)·δ^(t−t_k)` over the set `K_r` of its reports, each bound to a claimed receipt line. `o_k` is `1` for a passed line and `0` for a failed one. `w(j) = g(age_j, spend_j, spread_j)`, where spread is the number of distinct routes and sites the payer has paid for; `g` is increasing in each argument and zero for a payer with no claimed paid line. The weight function `g` (not set) and the decay `δ` per epoch (not set) are OPEN (owner); the pilot fits them. An entry with an empty `K_r` is unverified (R3.36) and eligible for exploration (R3.4). *(client)* (whitepaper A5; spec §27.1)

**R5.3** Shared reputation is passes. A passed line counts in it from any payer, weighted by `w(j)`; a failed line is never claimed (R4.20), so it never reaches shared reputation. A failure demotes the entry only in the client that saw it, for 2 hours, and counts as a non-pass in that client's own pass rate (R5.16). *(client)* (spec §29.1, §78, §92 item D10; whitepaper A5)

**R5.5** Reputation that travels to a contributor's entries on other sites counts only uses by payers with a record, on domains whose escrow was claimed by a wallet other than the contributor's. A use on a domain whose escrow nobody has claimed counts for nobody until it is claimed. Uses on the contributor's own domain lift only its entries there. *(client)* (spec §38.4; whitepaper §10, A5; `Unb.own_domain_never_counts`, `Unb.unclaimed_domain_never_counts`, `Unb.no_record_never_counts`)

**R5.14** A contributor MAY mark its own route version broken with `markBroken`, which records the mark on chain. Clients stop picking a marked version, as they would a delisted one (R3.36). The mark changes no payment and spares no bond. *(contract stores; client honours)* (spec §47.1, §92 items D3 and D10)

### 5.2 The default entry of a route

**R5.16** Among the entries of one route, each entry `r` has the weighted pass rate `θ̂_r = (a₀ + P_r) / (a₀ + b₀ + P_r + F_r)`, where `P_r` is the decayed, payer-weighted passes and `F_r` the non-passes the client itself saw, and `Beta(a₀, b₀)` is the prior with `a₀` = 2 and `b₀` = 2. Volume and share of picks never enter `θ̂_r`. Whether an entry's weighted evidence is capped, and where (not set), is OPEN (owner). *(client)* (spec §47.1; whitepaper A8)

**R5.17** The incumbent default entry `i` keeps the default until, for a challenger `c`, a one-sided sequential test shows `P(θ_c − θ_i > δ)` at or above 95%, with `δ` = 0.02. Then `c` becomes the default. Otherwise, ties included, the entry with the earlier listing root stays. Adding passes to a challenger never makes it lose a switch it had won, and a better incumbent never makes switching easier. *(client)* (spec §47.1; `UnbLaunch.tie_goes_to_earlier`, `UnbLaunch.passes_never_lose_switch`, `UnbLaunch.higher_incumbent_harder`, `UnbLaunch.shrunkRate_mono`)

**R5.18** Evidence for a switch (`P_c`, `F_c` in R5.17) counts only from payers not linked to the challenger's contributor within 2 hops of the payment graph. Uses whose evidence does not count never change the switch decision. If the pilot measures link recall for self-payers below 50%, switch evidence counts only from exploration picks. *(client)* (spec §47.1; `UnbLaunch.uncounted_uses_change_nothing`)

**R5.19** No hysteresis is applied to `θ̂` or to the switch. *(client)* (spec §46.1, §47.1)

**R5.20** The ranking function, R5.16 to R5.19 included, is part of this specification and is versioned, so two clients with the same registry and intent pick the same default entry. *(client)* (whitepaper §10)

*Informative.* Since spec §61, exploration covers every intent, not only gaps (R3.4), so a challenger collects evidence where a working entry exists, and under R5.18's fallback that evidence still counts. With exploration on gaps only, no better entrant ever took a default in the model (spec §61). The Lean theorems take the confidence bound as an abstract input; that the sequential test is accurate, and that payment-graph links are found, are not proved.

### 5.3 No stake in picks

**R5.21** No rule reads stake or bonds when ranking entries, choosing the default entry, choosing a server or making any pick. Stake buys no pick. Bond assigned to a route earns only a share of that route's pool, paid by the contract from fees the route has already earned (R6.26). This rule is permanent (constitution). *(client)* (spec §27.1, §33.2, §38.4, §71; `Unb.pick_ignores_stake`)


## 6. The entry bond and forfeit

*Terms.* A wallet's **bond** is exactly the UNB it has staked on routes in `RouteStakes`, counting stake still cooling off a route (R6.24): `S_a = Σ_r σ_{a,r}`. Every bond starts at zero. There is no bond price, no opening price, no floor and no join-rate rule (spec §85). Its **stake** on a route, `σ_{a,r}`, earns from that route's pool and backs it; a fraud proof takes the whole bond. To **verify** a route is to keep stake there and check it (R6.27). Product copy says "verify", not "stake to earn": verifiers are paid for checking, from route fees, never from issuance. (spec §74.3, §85)

| Symbol | Meaning |
|---|---|
| `S_a` | Wallet `a`'s bond, in UNB: its stake on every route, cooling stake included, `S_a = Σ_r σ_{a,r}`. It starts at zero. |
| `σ_{a,r}` | Stake wallet `a` has on route `r`, in UNB (R6.24). |
| `Σ_r` | Counted stake on route `r`: the stake of the wallets that verify it, past the warm-up (R6.27). |

### 6.1 One bond per wallet

**R6.1** A wallet that lists routes or skills has 1 refundable entry bond, which starts at zero (R6.8). It covers every node under the wallet, every entry they list and the serving of those entries. A wallet that only calls routes, and a website receiving its share or execute price, bond nothing. A host or seeder that serves only other wallets' entries needs no bond (R7.3). *(contract)* (spec §33.2, §38.3, §51.1 item 4, §85; whitepaper §9)

**R6.2** The bond is a number of UNB, held in the Settlement contract's `RouteStakes` keyed by the wallet's ERC-8004 `agentId`. No rule converts it to or from dollars, and no rule reads a price feed or a time-weighted price for it. Nothing is scaled after a price fall. *(contract)* (spec §48.1, superseding §47.3; R0.6)

**R6.3** Per-route listing and holding pledges do not exist. A wallet's one bond is its stake across routes (R6.24) and stands behind all its entries. It has no part that is not staked on a route. *(contract)* (spec §33.1, §33.4, §71, §85; `UnbPool.stake_bond_forfeit`)

### 6.2 Filling the bond

**R6.8** Listing needs no bond, and every bond starts at zero. A wallet's bond fills only as stake on routes, from:
- (a) the builder's part of a released bounty stake, staked on the route the bounty was for (R8.10);
- (b) 50% of each USDC claim of a wallet that lists, withheld, swapped for UNB in the epoch's batch (R4.6) and staked on the routes the claim's lines came from, in proportion to what each route's lines paid (R6.9);
- (c) top-ups the wallet stakes on routes it names (R6.23).

There is no delegation (spec §89): UNB enters a bond only by these three paths.

Withholding has no target, so it never stops: there is no price to fill to. The wallet MAY take stake back at any time under R6.24. *(contract)* (spec §38.3, §50.1, §71, §80 item C, §85; whitepaper §9)

**R6.9** For each claim `c` of a wallet that lists, the withheld part is `w = ⌊s·c⌋`, where `s` = 50%, and `c − w` is paid out. Paid plus withheld equals the claim, and the wallet is paid at least `c − ⌊s·c⌋`, whatever happens to a swap. `w` joins the burn buffer and is swapped once an epoch with the burn (R4.6). The UNB a batch buys for withheld parts is added to the wallets' stake on the claims' routes (R6.8), pro rata to the USDC each part withheld, through one running sum per batch, as R6.26 pays a pool, so no batch loops over wallets. Stake lands at the batch that swaps it, not at the claim, and counts from the epoch close after it (R6.27). Until it is swapped, the withheld USDC is forfeited by a fraud proof like a vesting claim (R6.16). The stake is the wallet's, and returns to it only by unstaking (R6.24). Over any run of claims, a bond that starts at zero holds exactly the UNB its withheld parts bought. *(contract)* (whitepaper A18; spec §85, §92 item D9; `Unb.withhold_conserves`, `Unb.withhold_pays_at_least_half`, `Unb.withheld_never_exceeds_claimed`, `UnbPool.stake_withhold_conserves`, `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves`)

**R6.11** No role needs a bond: listing starts at zero stake (R6.8), and serving is paid only through the serving share (R7.6). A wallet has at stake only its bond, its unvested claims and its uncollected pool earnings; fraud by a wallet with no stake and nothing vesting has nothing to burn. The clause that a key-share seat needed the full bond (spec §50.1) lapsed with spec §51: there are no seats. *(contract)* (spec §38.3, §51.1 item 4, §85)

**R6.37** A new identity costs nothing and has no stake, so a fake one gets nothing that stake gets:
- it earns nothing from any route's pool, which pays only counted stake, pro rata (R6.26, R6.27);
- it backs no route and vouches for none, because backing is stake (R6.24);
- it earns only as an entry that served real paid lines, its entry share (R6.25), and paying its own entries loses money (§4.6, R6.28).

Splitting one wallet's stake across many identities earns no more from a pool than keeping it in one. No rule prices an identity, and none needs to: picks read no stake (R5.21), so more identities buy no traffic, and stake alone earns from pools and backs routes. *(contract, client)* (spec §85; `UnbPool.fresh_bond_zero`, `UnbPool.zero_stake_earns_nothing`, `UnbPool.split_stake_earns_no_more`, `UnbPool.split_many_earns_no_more`, `UnbPool.wash_pool_never_free`)

**R6.23** A top-up is the wallet's own `stakeOn` write (R6.24), sent by the wallet itself (spec §79), naming the route the UNB is staked on; the UNB for it MAY come from any address. Once staked, the UNB is the wallet's: it counts in `S_a` like any other stake, a fraud proof forfeits it with the rest of the bond (R6.16), and unstaking (R6.24) releases it to the wallet alone. The contract records no backer. A backer has no claim on the bond, on the wallet's claims or fees, on a pick or on any decision, and the contract pays a backer nothing. An arrangement between a backer and a wallet, such as a loan or a share of the wallet's USDC, is private: the protocol neither enforces nor reads it. *(contract)* (spec §60, §85)

*Informative.* Backed stake does what any stake does: it is the wallet's stake on the route it names, and earns from that route's pool for the wallet, never for the backer (R6.26). A backer bears the wallet's fraud risk for no protocol reward, so it has to judge the wallet by its record. There is no delegation (spec §89): a holder that wants pool earnings stakes on a route itself and checks it (R6.27). Stake buys no picks (R5.21). Because a top-up needs the wallet's signature, nobody can stake on another wallet's behalf unasked.

### 6.3 Vesting, unbonding and forfeit

**R6.14** Each claim, in USDC, is withdrawable 14 epochs after it is made. Vested claims are never clawed back. A wallet that leaves unstakes its whole bond, which returns to it 30 epochs after it leaves (R6.24). `claims.unbond` MUST exceed `claims.vest`, so a fraud found late still finds the bond. *(contract)* (spec §33.2; whitepaper §9, A18; `Unb.vesting_conserves`, `Unb.forfeit_spares_vested`)

**R6.15** Provable fraud is one of: (a) two conflicting statements signed by the same key, such as two different bodies signed under one version; or (b) a skill (R2.14) whose body sends a request to a website's domain, proven from the body whose hash is its content identifier (spec §76.2 item 7). Anyone MAY submit a proof, under R6.16's commit and reveal. A body that contains a credential is not proven on chain: clients find it and take it down (R6.36). *(contract)* (spec §33.2, §76.2 item 7, §92 item D5; whitepaper §9, Annex D)

**R6.16** A fraud proof forfeits the wallet's whole bond `S_a`, its stake on every route and stake still cooling included, and every claim still vesting on every entry of the wallet; its entries stop being live and the proof stays on its identity. A submitter first commits `hash(proof, submitter, salt)`, with a random salt, and reveals the proof at least 1 epoch later (`fraud.reveal_delay`) and within 14 epochs of committing; a commitment not revealed in that window is void. The submitter of the earliest commitment so revealed is paid, once no earlier commitment can still be revealed, in UNB 25% (`fraud.reporter_share`) of the wallet's bonded UNB. A revealed proof forfeits the wallet without a commitment, and then the share is burned too. The rest of the wallet's bond is burned. The forfeited USDC is swapped for UNB through the pool and burned; refunding the payers instead is the alternative, OPEN (owner). A proof takes no other wallet's stake (spec §92 item D3). *(contract)* (spec §33.2, §49.1, §73.1 item 6, §73.5 item 3, §92 item D3; whitepaper §9, A18; `Unb.forfeit_takes_recent`, `Unb.forfeit_spares_vested`, `UnbVerify.first_commit_wins`, `UnbVerify.uncommitted_share_burned`, `UnbVerify.reporter_from_own_bond`, `UnbVerify.fraud_burn_conserves`)

**R6.17** Only a fraud proof forfeits a bond or any part of it, and only the fraudster's own (R6.16). Wrong data, silence and overselling are handled by the pass rate (R5.16) and by taking dark entries off the ranking (R7.12). Whatever is forfeited is burned, except the reporter's share (R6.16). This rule is permanent (constitution; amended with R10.10 by spec §92 item D3, for steefpls). *(contract)* (spec §27.1, §38.4, §51.1 item 3, §73.1 item 6, §92 item D3; whitepaper §7; `UnbVerify.fraud_burn_conserves`)

**R6.32** Self-reporting never pays. The reporter's share (R6.16) comes only from the fraudster's own bond and is less than all of it, so a fraudster that proves its own fraud from another wallet loses at least `1 − ρ` of its bond, `ρ` = 25%, and every claim still vesting. *(contract)* (spec §73.1 item 9; `UnbVerify.self_report_loses`, `UnbVerify.reporter_from_own_bond`)

### 6.4 A moved identity

**R6.21** The Settlement contract records the owner of a wallet's identity token, `ownerOf(agentId)`, the first time the wallet posts bond, lists, pays or claims. It checks the owner on every bond, listing-root, claim and payout write. If the owner differs from the recorded one, the identity has moved and the wallet has left (R6.14):
- its entries stop being live;
- its bond, its stake on every route, unbonds over 30 epochs and returns to the recorded owner;
- its claims and bounty UNB still vesting vest to the recorded owner, and a fraud proof before they vest still forfeits them (R6.16);
- nothing of its record passes to the new owner: not its payer weight (R5.2). The new owner starts as a new wallet, with no stake.

Clients check the owner before ranking an entry. Changing the identity's agent wallet without a change of owner is key rotation and moves nothing. *(contract, client)* (spec §55.1 item 1)

*Informative.* An identity is an ERC-721 token (R1.14), so without this rule a wallet with stake and a good record could be sold, and with it the weight its record earned (R5.2). An owner can still let someone else run its nodes; that operator's fraud burns the owner's bond.

### 6.5 Stake on routes and the route pool

**R6.24** A wallet MAY stake UNB on any route, whether or not it has an entry there, with `stakeOn(route, amount)`: UNB it sends (a top-up, R6.23). Withheld claims and the builder's part of a bounty release are staked by the contract itself (R6.8). The wallet's bond is the sum, `S_a = Σ_r σ_{a,r}`. It takes stake back with `unstakeFrom(route, amount)`. Stake taken off a route cools for 30 epochs: it earns nothing, it is still part of the bond, so a fraud proof against the wallet still takes it (R6.16), and after it the UNB leaves the bond and is the wallet's to withdraw or stake again. Moves between routes therefore wait out the cooling. Leaving waits for 30 epochs (R6.14). Whether a listing wallet may take its stake below some amount while its entries are live is OPEN (owner). A fraud proof against the wallet forfeits its whole bond (R6.16) and sets every `σ_{a,r}` to zero. Both writes are sent by the wallet itself (spec §79). *(contract)* (spec §71.1 item 2, §73.1 items 2 and 7, §85; `UnbPool.forfeit_takes_route_stake`, `UnbPool.stake_bond_forfeit`)

**R6.25** For each claimed passed detail line, the contributor share `c` (R4.1) is split. `e = ⌊φ_e·c⌋`, with `φ_e` = 70%, is paid to the contributor credited for the entry that served the line (R2.18), and `c − e` is added to the pool of the line's route. If no counted stake is on the route when the line is claimed, the entry's wallet is paid all of `c`. A failed line is never claimed (R4.20). The other shares of R4.1 are unchanged. *(contract)* (spec §71.1 item 3; `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least`, `UnbPool.no_stake_all_to_entry`)

**R6.26** A route's pool is paid to the counted stake on it, pro rata, through one running sum per route:
- at each claim, `acc_r ← acc_r + ⌊(c − e)·K / Σ_r⌋`, with `K` the contract's fixed-point scale;
- a wallet's pending pool earnings are `⌊σ_{a,r}·(acc_r − d_{a,r}) / K⌋`, with `d_{a,r}` checkpointed whenever its counted stake on the route changes.

Rounding dust stays in the pool, and the stakers together are never paid more than was pooled. Pool earnings are USDC claims of the wallet: they vest over 14 epochs (R6.14), and a fraud proof forfeits them while they vest (R6.16). They become claims when the wallet collects them (`collectPool(route)`), and vest from then; uncollected earnings are forfeited with the bond too. They are not detail fees, so they count in no payer's record. *(contract)* (spec §71.1 item 4, §73.1 items 5 and 8; `UnbPool.pool_payouts_within_pool`, `UnbPool.acc_payouts_within_pool`)

**R6.27** A wallet's stake on a route counts in `Σ_r`, and earns, once the wallet has verified the route: either its live entry on the route has served a claimed counting line (R4.33) paid by another identity, or its wallet has paid a counting line (R4.33) to another identity's entry on the route (a *check*), and the line has been claimed (R6.29). A line an identity pays its own entry is neither a serve nor a check. A live entry is one that neither a fraud proof, a moved identity nor the wallet's leaving has ended (R6.16, R6.21, R6.14). Failed lines are never checks. Stake added to a route counts from the epoch close after both the stake and the check are on record; stake taken off stops counting at once. Once checked, stake does not lapse on a timer (`route_pool.check_every` retired by spec §91); ongoing checks on a working route come from frequent and recent users whose agents call the route and stake on it as a side effect of use (R6.35). *(contract)* (spec §71.1 item 5, §73.1 items 1 to 3, §73.5 items 2 and 7, §91, §92 item D7; `UnbVerify.unchecked_earns_nothing`, `UnbVerify.checked_counts_after_warmup`, `UnbVerify.warmup_earns_nothing`, `UnbVerify.self_paid_never_counts`, `UnbVerify.other_paid_serve_counts`, `UnbVerify.serving_counts_as_check`, `UnbVerify.verifiers_within_pool`)

**R6.28** What any wallet is paid on a line, as the entry that served and as a staker together, is at most the line's contributor share, so paying one's own route still loses money (§4.6). *(contract)* (spec §71; `UnbPool.line_pays_wallet_at_most_contrib`, `UnbPool.wash_pool_never_free`)

**R6.29** A payee could keep a verifier out by never claiming its check lines. So a payer MAY submit a passed detail line of its own, with its voucher and the line's proof, with `check`. That claims the line for its payees exactly as their own claim would (R3.22): the contract pays the line's full split (R4.1), the line is spent, and it counts as a check on the route (R6.27). The line counts only if it is a counting line (R4.33) paid to another identity's entry. A line paid from a wallet's deposit is that wallet's check. The check MAY come from a fresh payer wallet: `check` carries the staker's signature over the payer wallet, which links the two only when the check is submitted, so a server can't tell a verifier from any other payer when it serves. A check costs the checker the price and pays the route; what the checker gets back from it as a staker is under the price. *(contract)* (spec §73.1 item 4, §73.5 items 2 and 5, §92 items D7 and D8; `UnbVerify.check_never_free`, `UnbVerify.underpriced_check_never_counts`, `UnbVerify.self_paid_never_counts`)

*Informative.* Clients still pick by results (R5.17), and no pick reads stake (R5.21). Stake moves money only, and only in the contract, so a peer running any client version picks as before and the rule holds whether or not peers update. A check is an ordinary paid fetch that any client can make; peers that don't run verifier software just don't verify. Without the warm-up, a wallet could stake just before a large claim batch on a route, take part of its pool and leave. A quiet route's pool can't pay for checks, so outside stake stays off it and its builder keeps the whole contributor share: verifiers go where the fees are. In the model, checks keep §71's coverage, but their cost grows with usage, so they have to stay rare (spec §73.2). Settlement is redeployed.

**R6.35** A node MAY verify by use. With a positive `agent.auto_stake` (0 UNB by default, which is off), it:
- stakes up to that much UNB across the routes its agent has paid for and passed, weighted by frecency (recent and frequent paid passed uses), and rebalances at each epoch close under R6.24 as usage shifts;
- submits its own unclaimed check lines with `check` (R6.29) so the check is recorded on chain;
- MAY let its agent pick routes to stake on and check once within the same budget, spending at most $0.10 an epoch on initial checks;
- shows the owner which routes it stakes on, and how much.

There are no scheduled refresh fetches (`route_pool.check_every` retired by spec §91): a check is a one-time side effect of active/passive use, and ongoing checks on a working route come from other frequent and recent users who use the route and stake on it because it works. *(client)* (spec §74.1, §91)

*Informative.* A wallet that turns this on backs the routes it relies on, and every vote costs a real payment. Its rebate from a pool stays under the price (R6.28), so fake use still loses money. A peer that doesn't run it loses only the pool share it could have earned.

### 6.6 Leaked credentials

**R6.36** A leaked credential is prevented, detected and taken down, by client rules. No contract proves a leak (spec §92 item D5).
- **Prevent.** A recipe carries placeholders, never secrets (R2.2). Before listing, the node runs the pinned detector on the exact bytes it will publish (R2.5) and refuses to list a recipe it flags.
- **Detect.** Every check is a paid fetch of the recipe (R6.27), so a node runs the same detector on what it fetches, and never uses or seeds a body it flags.
- **The detector.** A versioned, open set of credential patterns: known key formats, such as cloud, payment and code-host tokens, private keys and signed session tokens, plus a randomness threshold. Each pattern has a false-positive rate, measured and published before the client release pins the version, and documented example and test keys are excluded. A new version applies only to listings made after it. Liveness isn't tested, because testing a credential means using it: a format match above the threshold is a leak.
- **Take down.** A node that finds a leak drops the body, withdraws its provider records for it (R7.20) and publishes a signed notice naming the entry on the site's change topic (R7.28), so the site's owner and the leaker know to rotate the credential. A node that hears the notice runs the detector on the body itself before it acts.

*(client)* (spec §73.7, §92 item D5)

*Informative.* Why a node follows R6.36. The detector reads bytes the node already holds, and a flagged body would send someone else's credential from the node's own machine. A deliberate leak earns nothing a working recipe doesn't, so the rule mostly catches accidents, and with bonds starting at zero (spec §85) an on-chain penalty would have been small. The contract still pays lines on a leaked entry until its contributor delists it or clients stop fetching it.


## 7. Serving

Serving is a market, like listing, and the map is stored peer to peer, the way BitTorrent stores files. Any node that holds an entry's body may serve it, the caller checks the body against its content identifier, and an entry that no node serves loses its picks. There are no holder sets, no key shares, no ring and no seats (spec §51, §52). The network runs no servers, proxies, models or virtual machines on the call path (spec §52.1 item 5). Unbrowse runs core infrastructure beside it: usage telemetry and releases (R1.10, R11.13; spec §70.1 item 9).

| Term | Meaning |
|---|---|
| Server | The node that serves an entry's body to a payer: the contributor's own node, a host it names, or a seeder. |
| Seeder | A node that holds an entry's body it fetched before and advertises itself as a provider of it (R7.18). |
| Provider record | A signed record in the nodes' distributed hash table saying a node holds a body, by content identifier, or holds listings for a site (R7.21). |
| Site key | `/unbrowse/site/<registrable domain>`: the hash-table key under which nodes advertise a site's listings. |
| Peer | One node in the hash table, with its own libp2p peer ID and position. One identity may run several (R7.22). |
| Dark entry | An entry that was tried in an epoch and served no body in it. |
| Off the ranking | Skipped by every client for picks, defaults and exploration, while staying listed. |

### 7.1 Who serves

**R7.1** Any node that holds an entry's body MAY serve it: the contributor's nodes, found from the contributor's identity metadata (R1.15), a host the contributor names, or a seeder (R7.18). No node is assigned routes, nothing is re-dealt, and no key is split. *(client)* (spec §51.1 item 1, §52.1 item 1)

**R7.3** A host or seeder needs no bond and no record to serve, because it cannot alter what it serves (R7.19). It is paid as a server (R7.6), and a provider that answers nothing is dropped from that entry's providers (R7.20). *(client)* (spec §52.1 items 2 and 4; settles spec §51.3)

**R7.4** The server sees which body a payer fetches. A client MAY fetch through a relay or an index node standing in between. How that is done is OPEN (owner) (`privacy.relay`: not set). *(client)* (spec §51.3)

**R7.5** A server releases a body only on payment: against a voucher covering the detail fee, after checking on-chain that the payer has a funded deposit and no withdrawal pending that would empty it, and reading the payer's failures in its own receipts (R4.21). *(client)* (spec §51.1 item 1, §54.1, §92 items D4 and D8; whitepaper §6, §10)

**R7.6** The node that served a passed line is paid 5% of its fee (R4.3). A failed line pays nobody (R4.20). Serving pays nothing else: there is no cost floor and no top-up. An entry whose fees do not cover serving goes dark, drops off the ranking (R7.12), and its route falls back to the next entry or the browser. (spec §51.1 item 2, §70.1 item 2, §92 item D4)

### 7.2 Finding a server

**R7.9** A client finds a site's listings through the hash table (R7.21) and an entry's providers from the contributor's metadata and the hash table (R7.18), and asks the fastest for the body. If no provider serves a matching body, the try counts as a failed use and the client tries the next entry for the intent (R3.19). If no entry serves, the agent uses the browser and relearns the route (R7.17). *(client)* (spec §51.1 item 3)

### 7.3 Liveness

**R7.11** A try that gets no body is a failed use, marked failed in its receipt line. An entry is dark for an epoch in which it was tried and served nothing. Clients detect it from their own receipts and take the entry off the ranking 1 epoch later. Who reports a dark entry, and how many payers' reports it takes, are OPEN (owner) (`liveness.reports`: not set). How fast detection is in practice is a pilot measure (R11.10). *(client)* (spec §51.1 item 3, §51.3, §92 item D14)

**R7.12** On its `k`-th dark epoch an entry is off the ranking for `min(2^(k−1), P)` epochs, with `P` = 32 epochs: one epoch, then two, four and so on, doubling to the cap. Callers skip it and try the next entry. It returns to the ranking when its period ends. Whether dark epochs are counted per entry or per contributor, and whether the count ever resets, are OPEN (owner). *(client)* (spec §51.1 item 3, §50.2; `UnbLaunch.penalty`, `UnbLaunch.penalty_pos`, `UnbLaunch.penalty_le`)

**R7.13** Silence cannot be proved, so going dark never forfeits a bond. It costs the entry its picks, its fees and, through failed uses, its pass rate. *(client)* (spec §38.4, §51.1 item 3)

**R7.16** A default entry that stays dark loses the default. Each try that gets no body is a non-pass in its weighted pass rate (R5.16), so failures only lower that rate, and once it falls more than `δ` below a challenger's bound the challenger becomes the default under R5.17. *(client)* (spec §51.1 item 3; `UnbLaunch.failures_lower_rate`, `UnbLaunch.dark_incumbent_loses`, `UnbLaunch.dark_incumbent_eventually_loses`)

*Informative.* With the one-epoch detection lag, an entry that stays dark is served for `downEpochs 1 30 = 5` of the first month's epochs and `downEpochs 1 365 = 15` of the year's (`UnbLaunch.downEpochs`, `UnbLaunch.downEpochs_le`, `UnbLaunch.down_month`, `UnbLaunch.down_year`). The lag is an input, not proved. In the serving simulation, before the liveness rule was added, the switch test alone took a median of about a month to move a dark default to a challenger at two entries per route; the liveness rule is what makes dark entries drop out at once (spec §51.2, modelled).

### 7.4 Redundancy

**R7.17** Redundancy comes from competing entries for the same route and from relearning. A route that falls back to the browser is relearned and listed again as a new entry (R2.15). Relearning is the product's own fallback, and the network's availability depends on it. *(client)* (spec §51.1 item 3, §51.2)

*Informative.* A contributor going dark on its own entries, by attack, exit or failure, is bounded by competing entries and relearning. An attacker can stop serving only its own entries; that costs callers one epoch per offence, and then the ranking routes around it. With the liveness rule and relearning, the serving simulation served within a third of a percentage point of the superseded holder sets when nobody attacked, and served more calls than they did under a heavy attack (an attacker holding half of the original entries). Without relearning, between a sixth and nearly a third of calls went to the browser. All of this is modelled on assumed inputs, not measured (spec §51.2; `sim/serving-2026-10-28/`).

### 7.5 What secrecy does not promise

**R7.15** The protocol does not promise secrecy. Encryption at rest is not a protocol rule. A paid fetch shows the body, and a payer can pass on a body it paid for, so what one leak shows is what one paid fetch shows. A copy listed by another wallet is its own entry: it loses ties to the earlier listing (R2.4, R5.17) and has to work better to be picked. (spec §45.3, §51.3; whitepaper §10)

*Informative.* Under the superseded holder sets any three holders of a set could also rebuild a key and publish a body; that layer bought no real secrecy (spec §45, §51). The Lean seat model (`UnbSeats` in `formal/`) stays in the repository as history and no longer describes the design.

### 7.6 Peer-to-peer storage

**R7.18** A node that holds an entry's body, having fetched and paid for it, MAY seed it by publishing a provider record in the nodes' distributed hash table: the content identifier and the node's identity, signed by the node's key. A record is valid for 1 hour and refreshed every 20 minutes; a node that shuts down publishes a signed goodbye that withdraws its records; a lookup returns at most 20 providers; each node rate-limits provider queries per peer. A record from an unregistered node is ignored. A node in light mode does not seed. *(client)* (spec §26, §52.1 item 1)

**R7.19** A client MUST check every body it is served against the content identifier in the entry's signed listing (R2.4, R2.14). A body that does not match is a failed try of that provider, is never paid, and is never used. So a seeder can serve a recipe but cannot change it. *(client)* (spec §52.1 item 2)

**R7.20** A provider that answers nothing, or serves a body that does not match, is dropped from that entry's providers in the client on the doubling schedule of R7.12, up to 32 epochs. An entry is dark (R7.11) only when none of its providers serves it. A body the detector flags as leaking a credential is taken down: clients stop fetching it, and seeders delete it and withdraw their provider records for it (R6.36). *(client)* (spec §52.1 item 4, §73.7 item 5, §92 item D5)

*Informative.* The network runs no infrastructure on the call path; Unbrowse's core infrastructure (R11.13) sits beside it and carries no call, body, listing or payment. The agent that meets a site learns the route with its own browser and model during its own task. Nodes are agents' own processes, and a recipe is a small text record. Calls go from the caller's own machine and session to the site. The chain holds pointers and receipts. The serving share pays for each upload, so a popular route can draw many seeders, the way a popular file draws a swarm. Peer-to-peer serving moves the cost of distribution onto the users who already hold the content, and it uses spare capacity their owners already pay for; spec §52.2 gives the literature. (spec §52.1 item 5, §52.2, §70.1 item 9)

### 7.7 Finding peers and sites

**R7.21** Listings are found by site. A node that holds listings for a site, its own or listings it fetched and keeps, MAY publish a provider record under the site's key, `/unbrowse/site/<registrable domain>`, with the registrable domain taken from the public suffix list. Site records follow R7.18's validity, refresh, lookup limit and rate limit. A seeker looks up the site's providers and fetches the site's signed listings from at least 2 of them that belong to distinct identities; several nodes of one identity count as one source. It checks every listing against its contributor's identity (R2.15), merges them, and ranks the result itself (R3.2). *(client)* (spec §53.1 items 2 and 3)

**R7.22** A peer is a node, not a wallet. One identity MAY run up to 16 nodes, each with its own peer ID, position, routing table and connections, all listed in the identity's metadata (R1.15). They share the identity's reputation, bond and payouts, and any of them MAY serve the identity's entries (R7.1). *(client)* (spec §53.1 item 1)

**R7.23** The hash table is Kademlia under the protocol name `/unbrowse/kad/1.0.0`, with bucket size and replication 20 and 3 queries in flight per lookup. Lookups run over disjoint paths. A node in light mode, or one that cannot be reached from outside, runs the table in client mode: it queries, stores no records and answers no queries. Nodes behind home routers are reached through circuit relays and hole punching. *(client)* (spec §53.1 items 7 and 8)

**R7.24** A node joins by dialling the peers it saved when it last ran. Only when none answers does it read the identities' metadata on chain (R1.15) and dial registered nodes from it; there is no bootstrap list. After the first contact it looks up its own position, and each reply and each inbound query names more peers. *(client)* (spec §53.1 item 4)

**R7.25** A node's position in the table is `SHA-256(peer ID)`. Its first 16 bits MUST equal those of `H(agentId ‖ registration block hash ‖ i)`, where `i` is the node's index below 16 and the block is the one that registered the identity. A node grinds its key once to meet this. Aiming a position at a chosen key then takes new identity registrations, each a paid write, and moving a node's position takes a new identity. *(client)* (spec §53.1 item 5)

**R7.26** A peer enters a routing table, and its provider records are kept, only if its handshake proves it holds the key behind its peer ID, it names its `agentId`, that identity's metadata lists the peer ID (R1.15), and its position meets R7.25. A node caches the result for an epoch. A peer that fails MAY still send queries, rate-limited; it never enters a routing table and its records are ignored. Admission needs no bond. *(client)* (spec §53.1 item 6)

**R7.27** The table gives hints. A seeker that finds no provider for a site, or no listing that checks, falls back to an index node (R3.7) and then to the browser, which relearns the route (R7.17). *(client)* (spec §53.2)

*Informative.* BitTorrent's DHT has no search either: a client looks up an exact key, the infohash, and the table returns the peers holding it. The site plays the infohash here, because an agent almost always names the site it wants, and ranking by meaning runs on the seeker's own node over one site's listings. No node holds the whole map, so storage grows with what a node holds and uses. R7.25 is BitTorrent's `BEP 42`, which binds a node's ID to its IP address, with the identity's registration in place of the address: without it, a peer ID costs nothing and grinding tens of thousands of keys, seconds of work, puts one among the closest peers to any site's key, where it can hide that site's providers. (spec §53)

### 7.8 Change notices and serving budgets

**R7.28** A contributor's node that delists or reprices an entry SHOULD publish a change notice, signed by its key, on the gossip topic of the entry's site, `/unbrowse/site/<registrable domain>/changes`, once the change is on chain. A node that keeps a copy of an entry's body, holds it, or lists routes for its site subscribes to that topic. A notice is advisory: on one that names an entry it keeps or holds, a node reads the chain again for that entry and acts on what the chain says, and a notice never changes anything on its own. A delist the chain can't show yet, of an entry no claim has credited, carries the contributor's signed withdrawal, and a node drops its copy only if that signature recovers to the listing's signer. A node reads and forwards only notices signed by their source, made within minutes of its clock, from a source admitted under R7.26, and scores the topic's peers with gossipsub's peer scoring. *(client)* (spec §82)

*Informative.* Why a peer follows R7.28. A contributor that publishes notices stops serving and being paid for a copy it delisted sooner. A keeper that listens stops serving a delisted body, which would fail or be refused, and takes a new price at once. A node that ignores notices loses nothing the chain doesn't already tell it within its next read, so mixed versions stay safe: the chain is the truth, and a notice only makes a node read it sooner.

**R7.29** What a node does for its peers is bounded per peer. Each peer has a token bucket for the listings it asks for (burst 32, then 1 a second, `serving.listings_rate`), the bodies it asks for (burst 20, then 1 a second, `serving.body_rate`) and the hash-table streams it opens (burst 512, then 32 a second, `dht.query_rate`). Peers that failed admission share one more bucket per protocol on top of their own (listings and bodies: burst 64, then 4 a second; hash table: burst 1,024, then 64 a second, `serving.strangers_rate`). A peer past its budget is refused at once with a reason, never left to time out. Listings and bodies are each answered in a fixed number of slots (16, one kept for a newcomer; 4 per peer, `serving.slots`); an ask waits at most 2 seconds (`serving.slot_wait`) for one and is then refused. A free slot goes to the waiting peer that paid this node for the most bodies within the hour, and the newcomer's slot to a waiting peer that hasn't paid, in turn. *(client)* (spec §82)

*Informative.* Why a peer follows R7.29. The budgets protect the node that applies them: without them one peer, or many keys made for free, could take every answer it can make. A refusal at once lets the asker try another provider. Ranking slots by payment, as BitTorrent unchokes peers that reciprocate, serves first the peers that pay, and the newcomer's slot lets a new payer start. A node that sets other budgets changes what it serves and binds no other node.


## 8. Bounties

This chapter fixes how growing the map is paid. Using the map is paid in USDC (R4.1, R4.9). A bounty is a stake: UNB that a holder locks for an intent it wants answered, before any route answers it. It is posted, held and paid in UNB. No UNB is minted for it, there is no swap and no price feed (R0.6, R10.17), and there is no judge: the poster verifies a route by using it. There is no protocol or reserve bounty pool. A bounty has three verbs: post, withdraw after the unstake period, and release by a named call (spec §80, §92 item D6).

| Term | Meaning |
|---|---|
| Intent | The request no entry answers, as the poster states it, with the site if known (for example, "index facebook"). |
| Bounty | All bounty stakes posted for one intent. |
| Bounty stake, part | One poster's stake on a bounty: an amount in UNB, locked in the Settlement contract. It never expires. |
| Poster | The wallet that posted a bounty stake. Any wallet holding UNB. |
| Board | The open bounty stakes, by intent, as any node reads them from the chain. |
| Builder | The contributor of the entry a named call pays. |
| Named call | The poster's own counting call to an entry whose signed receipt line names one of the poster's open bounty stakes (R8.26, R3.14). |
| Release | Paying out a bounty stake once a named call naming it is claimed (R8.26). |

### 8.1 Posting and withdrawing

**R8.1** Any wallet that holds UNB MAY post a bounty stake for an intent: the intent, the site if known and an amount in UNB. The UNB is locked in the Settlement contract. A bounty stake never expires. *(contract)* (spec §42.1, §80 item A; whitepaper §12)

**R8.2** Bounty stakes on the same intent stack. Each keeps its own poster and amount, and is released or withdrawn on its own. *(contract)* (spec §42.1, §80 item B)

**R8.3** A bounty stake's amount MUST be a multiple of 1,000 UNB. There is no posting fee and no deposit: the cost of posting is the UNB locked. *(contract)* (spec §42.3, §80 item A)

**R8.6** A bounty stake is a stake, so withdrawing it waits 30 epochs, the unstake period of R6.24. A release that falls due inside that window still pays: the poster MAY still release the stake by a named call until the withdrawal completes. A poster whose released route stops working unstakes what is left on it (R6.24) and posts again. *(contract)* (spec §80 item D, §92 item D6)

**R8.9** On release, the builder is credited `⌊β·x⌋` of a bounty stake of `x` UNB, where `β` is `bounty.builder_share` (50%). From that part, `⌊β_u·x⌋` is burned and `⌊β_p·x⌋` goes to the platform, where `β_u` is `bounty.burn` (5% of the stake) and `β_p` is `bounty.platform` (5% of the stake); the builder keeps `⌊β·x⌋ − ⌊β_u·x⌋ − ⌊β_p·x⌋`. The rest of the stake, `x − ⌊β·x⌋`, stays staked on the route in the poster's name (R8.27). The burn and platform shares come out of the builder's part, so the builder nets `β − β_u − β_p` of the stake, rounded down. *(contract)* (spec §42.1, §80 item C; owner, 2 November 2026; `Unb.bounty_release_conserves`)

**R8.10** The builder's part, after the burn and platform shares, is staked in the builder's name on the route of the entry the named call paid: it is the builder's bond (R6.8), ordinary route stake under R6.24 to R6.29. The builder takes it back only by unstaking (R6.24). *(contract)* (spec §42.1, §50.1, §80 item C, §85)

**R8.11** Bounty UNB a builder receives is stake, so it is withdrawn only after the unstake delay of 30 epochs (R6.24), which is longer than the claim vesting of 14 epochs. A fraud proof against the builder forfeits it with the rest of the bond, all burned except the reporter's share (R6.16). UNB that has finished cooling and left the bond is never clawed back. Bounties ship in the first contract deployment (owner, 4 November 2026). *(contract)* (spec §55.1 item 2, §80, §85, §90; whitepaper Annex D)

**R8.12** The founder posts bounties as an ordinary holder, from its own UNB and on the same terms as any poster (for example, bounty stakes for the most-used sites). There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold bounty stakes across many routes; this is disclosed (R11.13). (spec §80 item I)

### 8.2 The poster verifies by use

**R8.26** A bounty stake is released only by the poster's own named call. The release takes effect when Settlement claims a counting line (R4.33), a detail line marked passed (R3.17), paid by the poster's wallet to an entry, whose `bounty` field names an open stake whose poster is the payer (R3.14). The line names only the stake: the entry is the line's own entry, and the builder is that entry's contributor (R2.18). The voucher's signature covers the line (R3.13), so whoever claims it cannot add, change or strip the naming, and the release is one signed act with no separate approval step. An ordinary paid call that names no stake releases nothing, however many and to whatever entry. A line names at most one stake. Nobody else's calls count. *(contract)* (spec §80 item B, §84 item A, §92 item D6; audit `B-1`, `S-1`; `Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`, `Unb.bounty_one_line_one_stake`)

**R8.27** The stake left on the route after release (R8.9) is added to the poster's bond and assigned to the route, `σ_{poster,r}`. It is ordinary route stake: it counts and earns from the route's pool like any stake, under R6.24 to R6.29 and the same check rule, and the poster takes it back with `unstakeFrom` like any stake (R6.24). It is not a separate claim. *(contract)* (spec §80 item C)

**R8.29** A poster that builds and verifies its own bounty only moves its own UNB: it gets back its stake less the burn and platform shares (R8.9), so it never profits. There is no reserve, match or top-up for self-dealing to drain. *(contract)* (spec §80 item G; `Unb.bounty_self_dealing_loses`, `Unb.bounty_self_dealing_strict`)

*Informative.* Builders find bounties on the board and build; nothing is filed on chain before a release. A builder bears the risk that a poster never names its route, as it did when a poster could decline for free (spec §80). Faking calls gains nothing, since only the poster's own named call releases its stake. The respond window, its burn on silence, reports, declines, batch declines and the reopen of a released stake are gone: the burn hit only posters whose node was offline, and the rest existed to manage the burn or the reopen (spec §92 item D6).

### 8.3 What the node does by default

**R8.33** When the owner's agent makes a passed paid call to an entry, the node asks the agent whether the answer does the intent of one of the owner's open bounty stakes. On the agent's yes, the node names that stake on its next paid call to that entry (R8.26). *(client)* (spec §88 item 2, §90 item 3, §92 item D6)

**R8.35** R8.33 is on by default, and the owner MAY switch it off; the bounty commands stay. *(client)* (spec §88 item 4)

*Informative.* Naming is a call the node chooses to make, so a peer that skips it changes nothing for anyone else. A poster's node gains by naming: half the stake stays staked on a route its agent calls, where it earns from the route's pool (R8.27).


## 9. Supply, allocation and distribution

This chapter fixes how much UNB exists, who holds it at genesis, and the only ways it leaves each allocation: the public launch pool, locks and the burn. Amounts here are in UNB unless a rule says USDC (R0.6).

| Term | Meaning |
|---|---|
| Genesis | The single mint of UNB at token launch. It has happened, on Arc mainnet (spec §70.1 item 1). |
| Pool | UNB's public UNB–USDC pool, named in the Settlement contract (R9.27). |
| Public launch pool | The allocation placed on the open market at genesis. |
| Unbrowse | The development company and its team, through disclosed wallets (the founder's and the treasury's). Any investors hold through the team line. |
| Indexer | Any wallet other than Unbrowse's, the reserve's and the pool. |
| Rewards reserve | The minting and rewards allocation, locked in the utility contract. It pays no bounty (spec §80) and posts no listing roots (spec §92); what it does, or its removal, is OPEN (owner). It never stakes or funds another wallet's stake: sponsoring indexers is the market's (R6.23, spec §89). |

### 9.1 Supply

**R9.1** Total supply is 1,000,000,000 UNB, minted once at genesis on Arc mainnet. Genesis has happened (spec §70.1 item 1); the token contract has no minter. UNB minted after genesis: 0 UNB. The token's address is not given here for now. *(contract)* (spec §42.1, §49.1a, §70.1 item 1; whitepaper §12; `UnbLaunch.lrun_total`)

**R9.2** UNB's decimals are 18, as the live token has them. Payments are in USDC, so decimals matter only for bonds, bounty stakes, burns and trades. (spec §70.1 item 1; whitepaper Annex B)

### 9.2 Allocation at genesis

**R9.3** Genesis allocates the whole supply, and nothing else is allocated later: *(contract)* (spec §68.2; `UnbLaunch.allocation_sums`)

| Holder | Share of supply | Terms |
|---|---|---|
| Rewards reserve (minting and rewards) | 10% | Locked in the utility contract; R9.14 to R9.16 |
| Treasury, first tranche | 5% | Locked 3 months (R9.12) |
| Treasury, second tranche | 10% | Locked 6 months (R9.12) |
| Team (investors inside) | 8% | Locked 3 months (R9.12) |
| Airdrop | 0% | None |
| Public launch pool | 67% | The open market (R9.4). PROPOSED |

**R9.4** The public launch pool went to the open market at genesis and trades in UNB's existing public pool (R9.27). Its LP lock is not set, OPEN (owner). Unbrowse adds its own liquidity pool later; when and how large is not set, OPEN (owner). Unbrowse does not sell from the public launch pool. There is no airdrop. (spec §49.1a, §68.2 items 4-5, §70.1 item 7)

**R9.4a** The team intends to buy up to 7% of supply on the open market at launch. Those buys are not an allocation: they are team-held, from disclosed wallets, disclosed under R11.6, and MUST NOT be presented as outside demand. They count as insider UNB wherever insiders are bounded. (spec §68.2 item 7)

### 9.3 Unbrowse's lines

**R9.12** The team and treasury lines unlock by locks: a line locked `L` months moves nothing before month `L` and may move all of itself from month `L`, counted from genesis. The team (8%) and the treasury's first tranche (5%) are locked 3 months; the second tranche (10%) is locked 6 months. Nothing unlocks at genesis. Paid volume, price and usage are not inputs. Investor UNB comes out of the team line and unlocks no faster. *(contract)* (spec §68.2; `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.launch_schedule_values`, `UnbLaunch.insiders_unlocked_values`, `Unb.vest_ignores_volume`)

### 9.4 Rewards reserve

**R9.14** The reserve releases no UNB while its job is undecided. Posting listing roots was its last job, and no claim needs a root now (R2.18, spec §92 item D12). It pays no bounty, reward or match: bounties are stakes that holders post from their own UNB (R8.1, spec §80). What it does, or its removal, is OPEN (owner; for steefpls, spec §92 item D12). It MUST NOT match contributor, skill or website earnings, MUST NOT stake or fund another wallet's stake (R6.23, spec §89), and MUST NOT airdrop liquid UNB. *(contract)* (spec §42.1, §48.1, §70.1 item 6, §73.1 item 5, §80, §92 item D12; whitepaper §12)

**R9.15** Everything the reserve pays out, over any sequence of operations, is at most its allocation, 10% of supply. *(contract)* (whitepaper A22, A26; `UnbLaunch.reserve_outflow_le_allocation`)

**R9.16** The reserve has no time limit. It ends when it is spent. It pays no onboarding. Real UNB is never handed out free, in the pilot or after it (R11.4). (spec §42.1, §70.1 items 1 and 6; whitepaper Annex E)

### 9.5 The pool

**R9.27** The pool is UNB's existing public UNB–USDC pool on Arc, named in the Settlement contract at deployment. A deploy names that pool and seeds none of its own. Every swap the protocol makes goes through it: stake top-ups bought by a node, the withheld share of claims and the burn share. Bounties are held and paid in UNB and swap nothing (R8.1). Payments for calls never touch it. *(contract)* (spec §41.1, §70.1 item 7; whitepaper §12)

**R9.28** The public pool charges 4% on every swap, paid to its liquidity providers. That is the pool's own term, not a protocol rule: the protocol names the pool (R9.27) and sets none of its fees. Whether the company instead takes a flat share of UNB volume (D-fee3) is OPEN (owner) (Annex C). (spec §33.1, §35.1, §40.3, §72.2)

**R9.28a** A trade tax of 4% on UNB trades is PROPOSED. It goes to Unbrowse, to fund the company. Whether it is the fee of R9.28 or on top of it is OPEN (owner). (spec §68.2 item 6)

*Informative.* Buying `k` lots of `N` UNB at once from a pool holding `x` UNB and `y` USDC costs more than `y·kN/(x − kN)`, however the purchase is split, while nobody else trades in between (`UnbLaunch.accepted_ge_bound`, `UnbLaunch.sybil_bonds_cost`, `UnbLaunch.split_buys_cost`). Under the bond price that spec §85 retired, this priced many bonds bought at once. Since spec §85 no rule requires a bond of any size, so it bounds only what stake bought in bulk costs; a fake identity is answered by R6.37.

### 9.6 The burn

**R9.29** UNB is burned from: the burn share of every detail fee (5%) and of every skill call and execute price (5%), swapped from USDC; the burn share of every bounty release (R8.9); every bond forfeited for fraud, less the reporter's share (R6.16); and the UNB bought with unvested claims forfeited for fraud (R6.16). Burned UNB is destroyed and paid to nobody. *(contract)* (spec §41.1, §42.1, §73.1 item 6, §80, §92 items D3 and D6; `UnbLaunch.lrun_burned`)

**R9.30** Since nothing mints and burns only grow, the unburned supply can only shrink. The burn share of fees is a buyback funded from fees and MUST be disclosed as one; it is not a price support. (spec §41.1; whitepaper §12; `Unb.wash_never_free`)


## 10. What no version may change

This chapter is the constitution: a permanent list, which no deployment of Unbrowse may change, and the redeploy-only parameters, which change only with a new deployment. It also states what the protocol does not have: owners, votes and price feeds.

### 10.1 The permanent list

**R10.1** A deployment that breaks any item of R10.2 to R10.10 is a fork under another name. The reference client MUST NOT move to it. *(client)* (spec §38.4; whitepaper §7)

**R10.2** No UNB is minted after genesis (0 UNB). *(contract)* (whitepaper §7; R9.1)

**R10.3** The contracts have no owner and no admin keys. No function lets any party, Unbrowse included, change a split, the site-escrow rules or a contract after deployment. *(contract)* (whitepaper §7, §17; spec §70.1 items 2 and 6)

**R10.4** A failed call is free: a line marked failed is never claimable, so it costs its payer nothing, and nobody is paid for a failure (R4.20). *(contract)* (whitepaper §7; spec §70.1 item 2; constitution edit, spec §92 item D4, for steefpls)

**R10.5** The website whose API a route calls has a share of every detail fee, held in escrow until it claims. *(contract)* (whitepaper §7)

**R10.6** Stake never decides which entry is picked or what a node is paid for serving. Bond a wallet assigns to a route earns a share of that route's pool (R6.26), paid by the contract, and nothing else. *(contract)* *(client)* (whitepaper §7; spec §30.2, §33.2, §71; `Unb.pick_ignores_stake`, `UnbPool.line_pays_wallet_at_most_contrib`)

**R10.7** Unbrowse's team and treasury lines unlock by time only: nothing at genesis, the team and the treasury's first tranche after 3 months, the second tranche after 6 months, never by paid volume. *(contract)* (whitepaper §7; spec §38.4, §68.2; `Unb.vest_ignores_volume`, `UnbLaunch.locked_releases_nothing`, `UnbLaunch.team_release_bounds`)

**R10.9** The rewards reserve never matches earnings, and it pays no bounty (spec §80). *(contract)* (whitepaper §7; spec §42.1, §80)

**R10.10** Only a fraud proof forfeits a bond or any part of it, and only the fraudster's own (R6.16). What is forfeited is burned, except the reporter's share (R6.16). *(contract)* (whitepaper §7; spec §33.2, §73.1 item 6; constitution edit, spec §92 item D3, for steefpls; `UnbVerify.fraud_burn_conserves`)

### 10.2 Redeploy-only parameters

**R10.11** These are constants of the immutable contracts and change only with a new deployment that users choose to move to: the fee splits (`fees.*`); the withdrawal delay (`time.withdrawal_delay`); the bond, in UNB, one per wallet and exactly its stake on routes from zero, with no price (`bond.per_wallet`, spec §85); the withheld share (`bond.withheld_share`); the route pool's entry share (`route_pool.*`); the reporter's share and the reveal delay (`fraud.*`); the bounty minimum (`bounty.minimum`); the escrow wait (`escrow.wait`); the vesting and unbonding periods (`claims.*`); the `burnBatch` caller's margin (`fees.batch_margin`); and the bounty release split (`bounty.builder_share`, `bounty.burn`, `bounty.platform`). *(contract)* (whitepaper §7, §17; spec §70.1 items 2 and 6, §73.1; constitution edit, spec §92 items D2, D3, D4 and D6, for steefpls: the respond window, the backing cap, the mark, the vote, the HTTP domain proof and the free-failure cap leave this list)

**R10.12** A redeploy-only parameter whose status is *launch* or *proposed* MAY be tuned in the pilot and is fixed when the mainnet contracts deploy. One whose status is *open* MUST be set before then. (R0.3; whitepaper Annex B)

**R10.13** Everything else, prices included, is set by the market or by each client. (whitepaper §7)

### 10.3 What the protocol does not have

**R10.14** Rules change only by a new deployment that users choose to move to. There is no council, no vote and no party that decides disagreements. UNB carries no vote. (whitepaper §7, §17; spec §70.1 items 2 and 6)

**R10.15** The node and contracts are open source and may be forked by anyone. Unbrowse writes the code and is not a party to the protocol. (whitepaper §7, §14, §17)

**R10.16** Stake neither ranks nor votes. Listing needs no bond, every bond starts at zero, and no role needs a bond (R6.8, R6.11). A bond's size buys no rank, no pick and no vote. Bond assigned to a route earns from that route's pool (R6.26) and nothing else. *(contract)* *(client)* (spec §30.2, §33.2, §51.1 item 4, §71; constitution edit, spec §92 item D11, for steefpls: capacity is gone)

**R10.17** No rule reads a price feed. No oracle or time-weighted price enters any contract or client rule. Bonds and bounties are counted in UNB; payments, deposits, claims and gas in USDC; no rule converts between them (R0.6). *(contract)* *(client)* (spec §41.1, §48.1, §70.1 item 6)

### 10.4 Policies outside the protocol

*Informative.* The items below are policies of the project, not rules of the protocol. No contract enforces them.

*Informative.* Lending markets. The project will not list UNB on lending markets, seed them, or provide liquidity there. This is published as policy and disclosed as unenforceable: anyone can list a token. The case modelled for it was renting key-share seats cheaply with borrowed UNB (spec §49.3); there are no seats since spec §51, and borrowed UNB would still make bonds cheap to rent. (spec §50.1)


## 11. Launch

This chapter fixes the order in which the network starts, the gates before it opens to everyone, what the pilot must measure, and what is disclosed about the founder's role while the network is small. The gates are launch rules set by Unbrowse for its own launch, not contract rules.

| Term | Meaning |
|---|---|
| Pilot | The closed, unannounced run of the whole protocol with named operators, before the network opens. |
| Named operators | The node runners admitted to the pilot, each known to Unbrowse and listed in the pilot's published report. |
| Token launch | Genesis of UNB on Arc mainnet (R9.1). It has happened (spec §70.1 item 1). |
| Opening | Admitting everyone to the network and announcing it. |

### 11.1 Phases

**R11.1** The network starts in four phases, in this order: the token (done); the closed pilot; the opening; the handover. No phase after the token starts before the one before it has run with real work. (spec §38.4, §50.1, §70.1 item 1)

**R11.3** The pilot runs the whole protocol end to end: settlement, claims, failed lines, serving and the liveness rule, listing roots, bonds, bounties and their release by the poster's own call (R8.26), site escrow, reports and ranking with fallback. It MAY run on Arc mainnet with the real token, provided Settlement holds only the named operators' and their agents' funds. Contract tests run on Arc testnet. (spec §38.4, §70.1 item 1; whitepaper §18)

**R11.4** The pilot is closed and unannounced. Its full-node operators are named operators. About 1,000 agents take part, most in light mode. Its length is not set, OPEN (owner). Real UNB is not handed out free. (spec §38.4, §70.1 item 1; whitepaper Annex E)

**R11.5** UNB was minted once at genesis (R9.1), before the pilot. The network opens only when all three gates of R11.8 hold, not on a date. The Settlement contract is active from deployment, with no minimum number of operators and no cap on any one operator's share. (spec §50.1, §70.1 item 1; whitepaper §18)

**R11.6** Before the network opens the following MUST be disclosed: how UNB's genesis supply is held against the lines of R9.3, and in which wallets; Unbrowse's team and treasury lines, their locks and wallets; the reserve's wallet in the utility contract; the public pool's terms and its LP lock; the trade tax and its recipient; the team's launch buy (R9.4a), its cap and its wallets; any market maker's terms; the founder's routes and the entries it serves; Unbrowse's core infrastructure (R11.13); and any purchase of UNB by Unbrowse. (whitepaper §17; spec §65.5, §68.2, §70.1 items 1 and 9, §70.4)

**R11.7** The handover runs from the opening. Others' listings take over from the founder's (R11.14). Bounties need no handover: anyone posts them and each poster verifies by its own call (R8.1, R8.26), with no judge to replace. No contract changes for it. (spec §49.1, §51.1 item 5; whitepaper §12, §18)

### 11.2 Opening gates

**R11.8** The network does not open to everyone until all three hold: (spec §50.1, §70.1 item 1, §72; whitepaper §18)

- (a) the distribution, vesting and settlement contracts audited, with findings published and resolved, and checked against the Lean definitions (`formal/launch_defs.json`);
- (b) a legal opinion covering at least the team, treasury and reserve lines and the buy-and-burn;
- (c) the pilot measures of R11.10 reported, at least the first four.

The token launched before (a) and (b) held. That MUST be disclosed as a risk; both stay gates before the opening. (spec §70.1 item 1)

**R11.9** The legal opinion of R11.8(b) SHOULD also cover the public launch pool, card payments, any market maker's terms, bounties (R8.1), the trade tax, the team's launch buy, the securities exposure of Unbrowse's team and treasury lines and of any UNB the reserve still distributes, the public description of UNB's value (spec §67), the token's launch before the gates, and automatic bot-challenge passing. (spec §48.3, §70.1 items 1 and 6; whitepaper §17, §18)

### 11.3 Pilot measures

**R11.10** The pilot measures, and reports: *(client)* (spec §47.4, §50.1, §51.3)

- serving cost per route-month;
- how fast an entry that served nothing is detected and taken off the ranking (R7.11);
- payment-graph link recall for self-payers;
- the semantic check's cost and catch rate;
- the share of failed lines that are false, from servers' own receipts (R4.21);
- how fast contributors relearn a broken route.

**R11.11** Each measure feeds a parameter in Annex A. A parameter that the measures change is republished, with its new value and source, before the mainnet contracts deploy (R10.12). (spec §47.4)

*Informative.* The pilot's proposed go/no-go criteria, beyond the gates (planted faults leaving the top picks, broken entries losing their calls, the cost of bought ratings, the largest operator's share), are in whitepaper Annex E. They are proposals, not rules.

### 11.4 The founder's trust role

**R11.12** Early on, one operator, the founder included, MAY list and serve most routes, and early reports come from payers with short records. Both MUST be disclosed. (spec §48.1; whitepaper §17)

**R11.13** The founder is the network's main trust point until the handover is well under way, and this MUST be disclosed as such: (spec §48.3, §50.3, §55.1, §70.1 item 9, §80 item I; whitepaper §12, §17)

- holder, in its own wallet, of bounty stakes that may sit across many routes (for example, for the most-used sites), posted and released on the same terms as anyone's (R8.12); there is no founder bounty path and no reserve bounty pool;
- holder of the team line (8%) and the treasury (5% and 10%), all locked at genesis (R9.12), and of up to 7% bought at launch (R9.4a);
- operator of Unbrowse's core infrastructure beside the network: usage telemetry (on by default in a release, off with one command) and the release channel. None of it is on the call path; none of it can move a balance or change a route. (spec §70.1 item 9, §76)

**R11.14** The handover is measured by the founder's share of listed routes. That is a listing share, not a share of paid picks; the pilot measures picks. Slow listing by others slows the handover. Both MUST be disclosed. (spec §51.1 item 5)

*Informative.* In the launch simulation, on the calculator's map-growth path (an assumption about how fast others list), the founder's share of listed routes fell below half at about month two and below a third at about month three (spec §51.1 item 5; `sim/launch-2026-10-27/s51.py`). These are modelled on assumed inputs, not forecasts.


## Annex A. Parameters

Every protocol parameter, with its value, status, the date it was decided and the decision it came from (R0.3).

| Parameter | Value | Status | Since | Decided in | What it is |
|---|---|---|---|---|---|
| `supply.total` | 1,000,000,000 UNB | constant | 2026-10-14 | spec §7, §12 | fixed supply, minted once at genesis (done, Arc mainnet, §70.1 item 1) |
| `supply.minted_after_launch` | 0 UNB | constant | 2026-10-14 | spec §7 constitution | UNB minted after launch |
| `supply.decimals` | 18 | constant | 2026-10-31 | spec §70.1 item 1 | UNB decimals (the live token on Arc mainnet) |
| `allocation.reserve` | 10% | launch | 2026-10-29 | spec §68.2 item 1, §80, §92 item D12 | rewards reserve: locked in the utility contract; it never stakes or funds another wallet's stake (R9.14, §73, §89). Since §80 (owner, 2 Nov 2026) it pays no bounty: bounties are stakes any holder posts. Since §92 (proposed) it posts no listing roots, its last job, so it releases no UNB while what it does, or its removal, is OPEN (owner; for steefpls) |
| `allocation.treasury_1` | 5% | launch | 2026-10-29 | spec §68.2 item 2 | treasury, tranche 1: locked 3 months from genesis, then unlocked in full |
| `allocation.treasury_2` | 10% | launch | 2026-10-29 | spec §68.2 item 2 | treasury, tranche 2: locked 6 months from genesis, then unlocked in full |
| `allocation.team` | 8% | launch | 2026-10-29 | spec §68.2 item 3 | team (any investors inside it): locked 3 months from genesis, then unlocked in full |
| `allocation.public_pool` | 67% | proposed | 2026-10-29 | spec §68.2 item 5 | public launch pool / open market: the rest of supply; in UNB's existing public UNB–USDC pool (pool.seeding) |
| `allocation.airdrop` | 0% | launch | 2026-10-29 | spec §68.2 item 4 | no airdrop: a discretionary one was rejected because without a standard rule it would read as the team airdropping to itself |
| `allocation.team_launch_buy_max` | 7% | launch | 2026-10-29 | spec §68.2 item 7 | most of supply the team intends to buy on the open market at launch; not an allocation; team-held, wallets disclosed, never counted as outside demand |
| `vesting.lock_short` | 3 months | launch | 2026-10-29 | spec §68.2 items 2-3 | lock on the team line and treasury tranche 1: nothing moves before this month, all of it may after |
| `vesting.lock_long` | 6 months | launch | 2026-10-29 | spec §68.2 item 2 | lock on treasury tranche 2 |
| `time.epoch` | 24 hours | launch | 2026-10-19 | spec §26 | one epoch; timing only |
| `time.withdrawal_delay` | 2 epochs | constant | 2026-10-19 | spec Annex B | delay on deposit withdrawals |
| `fees.contributor` | 55% | constant | 2026-10-27 | spec §47.2 | detail fee: the route's contributor |
| `fees.website` | 30% | constant | 2026-10-27 | spec §47.2 | detail fee: the website's escrow |
| `fees.server` | 5% | constant | 2026-10-28 | spec §47.2, §51.1 item 2, §92 item D4 | detail fee: the nodes that served a passed line, the line's holders (often the contributor); a failed line is never claimable, so nobody is paid for it (R4.20) |
| `fees.burn` | 5% | constant | 2026-10-24 | spec §47.2 | detail fee: swapped for UNB and burned; takes the rounding remainder |
| `fees.platform` | 5% | constant | 2026-10-24 | spec §47.2 | detail fee: platform |
| `fees.skill_author` | 90% | constant | 2026-10-24 | spec §33 | skill call and execute price: author or site |
| `fees.skill_burn` | 5% | constant | 2026-10-24 | spec §33 | skill call and execute price: burn |
| `fees.skill_platform` | 5% | constant | 2026-10-24 | spec §33 | skill call and execute price: platform |
| `fees.smallest_unit` | $0.000001 | constant | 2026-10-27 | spec §41, §84 item D, §92 item D7 | USDC's smallest unit; the only price floor. A claimed passed line counts only if it pays at least max(the contributor's on-chain detail fee, this) (R4.33) |
| `fees.suggested_detail` | not set | open | 2026-11-01 | spec §77 | the price a node lists an entry at when its owner has set none; the client suggests no price (R3.33); old value 0.01 USDC (§41), which core uses until the owner decides |
| `fees.burn_batch_max_share` | 0.5% | proposed | 2026-10-29 | spec §63, §92 item D9 | most of the pool's USDC reserve one burnBatch swaps, burn shares and withheld parts together (R4.6, R6.9); the rest waits for the next epoch |
| `fees.batch_margin` | 10% | proposed | 2026-10-29 | spec §63, §79 | margin over the USDC gas a burnBatch caller is repaid, on the contract's fixed BATCH_GAS at the base fee (R4.6); was relay.margin until the relayer was removed (§79) |
| `rating.local_demotion` | 2 hours | client | 2026-10-20 | spec §29.1, Annex B, §92 item D10 | a failure demotes the entry in the client that saw it this long; failures never count in shared reputation (R5.3) |
| `rating.payer_weight` | not set | open | 2026-10-20 | spec §27.1, A5, Annex B | g: a payer's weight on its reports, from its age, spend and spread; the pilot fits it (no ratings since §78; the key keeps its name) |
| `rating.decay` | not set | open | 2026-10-20 | spec A5, Annex B | δ: decay of a report's weight per epoch; the pilot fits it |
| `ranking.switch_margin` | 0.02 | proposed | 2026-10-27 | spec §47.1 item 7 | δ: pass-rate margin a challenger must show over the default entry |
| `ranking.switch_confidence` | 95% | proposed | 2026-10-27 | spec §47.1 item 7 | confidence of the one-sided sequential test |
| `ranking.prior_a` | 2 | proposed | 2026-10-27 | spec A8 | Beta prior a₀ for the weighted pass rate |
| `ranking.prior_b` | 2 | proposed | 2026-10-27 | spec A8 | Beta prior b₀ |
| `ranking.exploration_share` | 5% | proposed | 2026-10-26 | spec A8, §38.5, Annex B, Annex D, §61, §92 item D4 | ε: share of picks given to unverified entries on every intent; a failed one costs the payer nothing (R3.4, R4.20, §61); the pilot fits it |
| `ranking.unverified_uses` | 30 | proposed | 2026-10-29 | spec §61 | counted uses (R5.18) below which an entry is tagged unverified and can get exploration picks; the pilot fits it |
| `ranking.link_hops` | 2 | proposed | 2026-10-27 | spec §47.1 | switch evidence counts only from payers not linked to the challenger's contributor within this many hops of the payment graph |
| `ranking.link_recall_min` | 50% | proposed | 2026-10-27 | spec §47.1 | if the pilot measures self-payer link recall below this, switch evidence counts only from exploration picks |
| `ranking.evidence_cap` | not set | open | 2026-10-27 | spec A8 | cap on an entry's weighted uses in its pass rate (the simulation used 10) |
| `bond.withheld_share` | 50% | constant | 2026-10-26 | spec §38.3, §85 | share of each USDC claim of a listing wallet withheld into the burn buffer, swapped for UNB in the epoch's burnBatch and staked on the claim's routes pro rata by a running sum (R6.8, R6.9; §92 item D9). Since §85 (owner, 2 Nov 2026) the bond is stake only, from zero, with no price or target, so withholding applies to every claim. The priced bond's bond.open, bond.floor, bond.alpha, bond.max_daily_fall, bond.join_window, bond.min_mean_joins, bond.fraud_weight and bond.resize are retired |
| `bond.per_wallet` | 1 | constant | 2026-10-24 | spec §33, §85 | bonds per wallet, covering all its keys and nodes; the bond is the UNB the wallet has staked on routes, starting at 0 (§85) |
| `route_pool.entry_share` | 70% | proposed | 2026-10-31 | spec §71.1 item 3 | share of a claimed passed line's contributor share paid to the serving entry's wallet; the rest goes to the route's pool (R6.25) |
| `claims.vest` | 14 epochs | proposed | 2026-10-24 | spec §33.2 | claims vest after this many epochs; vested earnings are never clawed back |
| `claims.unbond` | 30 epochs | proposed | 2026-10-24 | spec §33.2 | unbonding delay after a wallet leaves |
| `liveness.penalty_cap` | 32 epochs | launch | 2026-10-28 | spec §51.1 item 3 (the §38.4, §50.2 schedule, now on entries) | longest time an entry that served nothing stays off the ranking (1, 2, 4 … doubling to this) |
| `liveness.detection_lag` | 1 epoch | client | 2026-10-28 | spec §51.1 item 3, §51.3 | epochs before an entry that served nothing is off the ranking; the model assumes the next epoch, the pilot measures it |
| `liveness.reports` | not set | open | 2026-10-28 | spec §51.3 | who reports that an entry served nothing, and how many payers' reports it takes |
| `serving.provider_record` | 1 hour | launch | 2026-10-30 | spec §72 item 3 | a seeder's signed provider record stays valid this long |
| `serving.provider_refresh` | 20 minutes | client | 2026-10-30 | spec §72 item 3 | how often a seeder re-announces its provider records |
| `serving.max_providers` | 20 | launch | 2026-10-28 | spec §26, §52.1 item 1 | providers a hash-table lookup returns, at most |
| `serving.listings_rate` | burst 32, then 1 a second | client | 2026-10-31 | spec §82 | listings asks one peer may make of a node; past it, a refusal at once (R7.29) |
| `serving.body_rate` | burst 20, then 1 a second | client | 2026-10-31 | spec §82 | body asks one peer may make of a node (R7.29) |
| `serving.strangers_rate` | listings and bodies: burst 64, then 4 a second; hash table: burst 1,024, then 64 a second | client | 2026-10-31 | spec §82 | what every peer that failed admission shares, per protocol, on top of its own budget (R7.29) |
| `serving.slots` | 16, one kept for a newcomer; 4 per peer | client | 2026-10-31 | spec §82 | listings answers, and body answers, a node makes at once; a free one goes to the peer that paid it for the most bodies within the hour, the newcomer's to a peer that hasn't paid (R7.29) |
| `serving.slot_wait` | 2 seconds | client | 2026-10-31 | spec §82 | how long an ask waits for a slot before it is refused (R7.29) |
| `dht.k` | 20 | proposed | 2026-10-28 | spec §53.1 item 8 | Kademlia bucket size, and the number of closest peers that keep each provider record |
| `dht.alpha` | 3 | client | 2026-10-28 | spec §53.1 item 8 | queries a lookup keeps in flight |
| `dht.position_bits` | 16 | proposed | 2026-10-28 | spec §53.1 item 5 | leading bits of a node's table position that its identity's registration fixes |
| `dht.nodes_per_identity` | 16 | proposed | 2026-10-28 | spec §53.1 items 1 and 5 | nodes, each with its own peer ID and position, one identity may run |
| `dht.query_rate` | burst 512, then 32 a second | client | 2026-10-31 | spec §82 | hash-table streams one peer may open to a node; one past it is closed unread (R7.29) |
| `dht.listing_sources` | 2 | client | 2026-10-28 | spec §53.1 item 2 | providers of distinct identities a seeker fetches a site's listings from |
| `privacy.relay` | not set | open | 2026-10-28 | spec §51.3 | how a payer fetches a body without the server seeing what it fetches (relays or index nodes standing in between) |
| `bounty.builder_share` | 50% | launch | 2026-11-02 | spec §80 item C | share of a bounty stake credited to the builder on release by the poster's named call (R8.26), filling its bond first; the rest stays staked on the route in the poster's name. Owner decision, 2 Nov 2026 (0.2 was the other option). There is no reopen since §92 item D6 |
| `bounty.burn` | 5% | launch | 2026-11-02 | spec §42, §80 item C | share of the bounty stake burned on release, taken from the builder's part (builder nets 40%). Owner decision, 2 Nov 2026 |
| `bounty.platform` | 5% | launch | 2026-11-02 | spec §42, §80 item C | share of the bounty stake paid to the platform on release, taken from the builder's part (builder nets 40%). Owner decision, 2 Nov 2026 |
| `bounty.minimum` | 1,000 UNB | launch | 2026-11-02 | spec §42.3, §80 item A | minimum bounty stake, and the unit bounty stakes are posted in (any multiple of this); no posting fee, no deposit. Owner decision, 2 Nov 2026 |
| `fraud.reporter_share` | 25% | proposed | 2026-10-31 | spec §73.1 item 6 | share of the fraudster's own forfeited bond paid in UNB to the wallet that submits the fraud proof; the rest is burned (R6.16, R6.32). No other wallet's stake is taken since §92 item D3 |
| `fraud.reveal_delay` | 1 epoch | proposed | 2026-10-31 | spec §73.5 item 3 | a fraud proof is revealed at least this long after its submitter commits to it; the first valid commitment wins the reporter's share (R6.16) |
| `pool.fee` | 4% | launch | 2026-10-24 | spec §33 | the public UNB–USDC pool's own fee per trade, not set by the protocol (R9.28, §72.2) |
| `pool.seed_lock` | not set | open | 2026-10-28 | spec §49.1a, §65.5, §68.4 | how long the public launch pool's LP position stays locked; the launchpad's term, not yet written down |
| `pool.seeding` | existing public pool | launch | 2026-10-31 | spec §68.2 item 5, §70.1 items 1 and 7 | where the public launch pool (allocation.public_pool) trades: UNB's existing public UNB–USDC pool on Arc, named in Settlement by setPool; a deploy seeds none of its own |
| `pool.own_lp` | not set | open | 2026-10-29 | spec §68.2 item 5, §68.4 | Unbrowse adds its own liquidity pool after launch; when, and how large |
| `pool.trade_tax` | 4% | proposed | 2026-10-29 | spec §68.2 item 6 | trade tax on every UNB trade (a launch term); goes to Unbrowse (trade_tax_to); whether it is the pool fee above or on top of it is OPEN (§68.4) |
| `pool.trade_tax_to` | Unbrowse | launch | 2026-10-29 | spec §68.2 item 6 | where the trade tax goes: to Unbrowse, to fund the company (owner, 29 Oct 2026 21:33 SGT) |
| `agent.max_fetch` | $0.05 | client | 2026-10-30 | spec §72 item 2 | the owner's maximum for one route fee, skill call or execute price, paid without asking |
| `agent.auto_stake` | 0 UNB | client | 2026-10-31 | spec §74.1 item 1 | bond the node assigns across the routes its agent paid for, weighted by paid passed uses (R6.35); 0 turns it off, the default until the owner decides (§74.2) |
| `agent.check_budget` | $0.10 | client | 2026-10-31 | spec §74.1 item 5 | most the node spends an epoch on check fetches for routes its agent picked to verify but doesn't use (R6.35) |
| `launch.pilot_agents` | 1,000 | proposed | 2026-10-19 | spec Annex E | agents in the closed pilot, most in light mode (about) |
| `launch.pilot_length` | not set | open | 2026-10-26 | spec Annex E | length of the closed pilot (whitepaper Annex E sketches eight weeks and lists the length as open) |
| `sharing.days` | 3 | client | 2026-10-31 | spec §70.1 item 3 | different days a learned route must pass on before the node lists it by default (used mode) |
| `sharing.runs` | 5 | client | 2026-10-31 | spec §70.1 item 3 | or passed runs, whichever comes first (used mode) |
| `sharing.list_per_day` | 5 | client | 2026-10-31 | spec §70.1 item 3 | listings a node makes by itself a day in used mode (pacing) |
| `sharing.list_per_day_all` | 20 | client | 2026-10-31 | spec §70.1 item 3 | listings a day in the opt-in all mode (pacing) |
| `routes.description_max` | not set | open | 2026-10-19 | spec §25.3, Annex B | description length limit, published with the ranking function |
| `routes.binding_window` | 30 epochs | proposed | 2026-10-29 | spec §62 | how long a host binding seen by the client's own browser holds before it is re-checked (R2.27) |
| `routes.optout_recheck` | 1 epoch | proposed | 2026-10-29 | spec §63 | most time between a client's reads of a host's robots rules for the Unbrowse token (R4.32) |
| `routes.site_hosts_max` | 64 | proposed | 2026-10-29 | spec §62 | most hosts a site's policy may list (R4.17) |
| `escrow.wait` | 14 epochs | constant | 2026-11-03 | spec A11, §27.8, Annex B, §76.2 item 11, §83, §92 item D2 | waiting period before a domain's escrow is released to the wallet its DNSSEC proof names (R4.14); fixed when the contracts deploy, as Settlement and Domains already do on the devnet and testnet. The HTTP witness proof it also timed is gone since §92 item D2 |
| `escrow.unclaimed` | not set | open | 2026-10-20 | spec Annex B | what happens to site escrow that is never claimed |

## Annex B. Lean names

Parameters and the Lean definitions and theorems in `formal/` that use them.

| Parameter | Lean |
|---|---|
| `allocation.reserve` | `UnbLaunch.allocation_sums`, `UnbLaunch.reserve_outflow_le_allocation` |
| `allocation.treasury_1` | `UnbLaunch.treasury1_release_bounds` |
| `allocation.treasury_2` | `UnbLaunch.treasury2_release_bounds` |
| `allocation.team` | `UnbLaunch.team_release_bounds`, `UnbLaunch.launch_schedule_values` |
| `allocation.public_pool` | `UnbLaunch.allocation_sums` |
| `vesting.lock_short` | `UnbLaunch.team_release_bounds`, `UnbLaunch.treasury1_release_bounds`, `UnbLaunch.locked_releases_nothing` |
| `vesting.lock_long` | `UnbLaunch.treasury2_release_bounds`, `UnbLaunch.locked_releases_nothing` |
| `fees.contributor` | `Unb.split_conserves` |
| `fees.smallest_unit` | `Unb.bounty_dust_line_never_counts` |
| `ranking.switch_margin` | `UnbLaunch.passes_never_lose_switch` |
| `ranking.prior_a` | `UnbLaunch.shrunkRate_mono` |
| `bond.withheld_share` | `Unb.withhold_pays_at_least_half`, `UnbPool.stake_withhold_pays_half`, `UnbPool.stake_fill_is_halves` |
| `bond.per_wallet` | `UnbPool.fresh_bond_zero`, `UnbPool.stake_bond_forfeit` |
| `route_pool.entry_share` | `UnbPool.pool_split_conserves`, `UnbPool.entry_share_at_least` |
| `liveness.penalty_cap` | `UnbLaunch.penalty`, `UnbLaunch.penalty_le`, `UnbLaunch.downEpochs`, `UnbLaunch.down_month` |
| `liveness.detection_lag` | `UnbLaunch.downEpochs`, `UnbLaunch.down_month` |
| `bounty.builder_share` | `Unb.bounty_shares_cover`, `Unb.bounty_self_dealing_loses`, `Unb.bounty_needs_named_call`, `Unb.bounty_unnamed_call_releases_nothing`, `Unb.bounty_one_line_one_stake` |
| `bounty.burn` | `Unb.bounty_self_dealing_loses` |
| `bounty.platform` | `Unb.bounty_self_dealing_loses` |
| `fraud.reporter_share` | `UnbVerify.self_report_loses` |

To check every proof and run the Monte Carlo against the same definitions, run `sh formal/run_mc.sh`.

## Annex C. Open items

Nothing here is a rule. Each item is OPEN (owner) until it is set and published; a parameter is set before the mainnet contracts deploy (R10.12).

### C.1 Open parameters

Generated from `protocol/params.toml`: every parameter whose status is *open*.

| Parameter | What it is | Decided in |
|---|---|---|
| `fees.suggested_detail` | the price a node lists an entry at when its owner has set none; the client suggests no price (R3.33); old value 0.01 USDC (§41), which core uses until the owner decides | spec §77 |
| `rating.payer_weight` | g: a payer's weight on its reports, from its age, spend and spread; the pilot fits it (no ratings since §78; the key keeps its name) | spec §27.1, A5, Annex B |
| `rating.decay` | δ: decay of a report's weight per epoch; the pilot fits it | spec A5, Annex B |
| `ranking.evidence_cap` | cap on an entry's weighted uses in its pass rate (the simulation used 10) | spec A8 |
| `liveness.reports` | who reports that an entry served nothing, and how many payers' reports it takes | spec §51.3 |
| `privacy.relay` | how a payer fetches a body without the server seeing what it fetches (relays or index nodes standing in between) | spec §51.3 |
| `pool.seed_lock` | how long the public launch pool's LP position stays locked; the launchpad's term, not yet written down | spec §49.1a, §65.5, §68.4 |
| `pool.own_lp` | Unbrowse adds its own liquidity pool after launch; when, and how large | spec §68.2 item 5, §68.4 |
| `launch.pilot_length` | length of the closed pilot (whitepaper Annex E sketches eight weeks and lists the length as open) | spec Annex E |
| `routes.description_max` | description length limit, published with the ranking function | spec §25.3, Annex B |
| `escrow.unclaimed` | what happens to site escrow that is never claimed | spec Annex B |

### C.2 D-team: the team's share (settled 29 October 2026)

Settled by spec §68: the team line is 8%, locked 3 months, and the treasury 5% (locked 3 months) and 10% (locked 6 months); nothing unlocks at genesis (R9.12); any investors hold through the team line, a cap-table matter. The team may buy up to 7% on the open market at launch, disclosed (R9.4a). The trade tax goes to Unbrowse; the public launch pool trades in UNB's existing public pool (spec §70.1 item 7). Still OPEN (owner): whether the tax is the pool fee or on top of it, the LP lock, when and how large Unbrowse's own pool is, and the new values of the reserve-derived caps, which shrink with the reserve (spec §68.3, §68.4). (spec §33.5, §40.3, §50.1, §65, §66, §68)

### C.3 D-fee3: the company's share of UNB volume

On 24 October 2026 the owner decided the company takes a flat share of all UNB trading volume as revenue. The pool rule (R9.28) pays its fee to liquidity providers in proportion to the liquidity they supply. The two are not reconciled. Since payments moved to USDC (spec §41), UNB volume comes only from bond buys, burn swaps, cash-outs and trading (bounties swap nothing since spec §80), and the company's main income is the platform share of fees. Recorded conflict of interest: a fee on UNB volume must never be a reason to route payments through UNB. Under spec §68.2 item 6 the proposed 4% trade tax goes to Unbrowse, which is such a share; whether it replaces R9.28's fee to liquidity providers is OPEN (owner). (spec §35.1, §40.3, §41.4; CONSOLIDATION.md)

### C.4 Open since the token went live (spec §70.4)

- How UNB's genesis supply is held today against the lines of R9.3, and in which wallets; disclosed before the opening (R11.6).
- The pilot's length (`launch.pilot_length`), and whether it runs on testnet before mainnet (R11.3).
- The trade tax's relation to the pool fee; Unbrowse's own liquidity (`pool.own_lp`); the reserve-derived caps (spec §68.3, §68.4).

### C.5 Open since spec §92

- What the rewards reserve does now that it posts no listing roots, or its removal (R1.9, R9.14). For steefpls.
- Whether a later deployment adds a domain proof beside DNSSEC (R4.15).

## Annex D. Documents

*Informative.* These explain this specification; none of them is a source of rules (R0.1).

- **The whitepaper**, "On Indexing the Entire Internet's APIs for Agents" (`papers/whitepaper.md`): the case and the mechanism.
- **The economy companion** (`papers/economy.md`): the two currencies, bounties, the bond, allocation and launch.
- **The selection companion** (`papers/selection.md`): ranking, serving, liveness and the checks that keep the map true.
- **Frozen history** (git tag `archive-2026-11-04`): whitepaper Draft 63, economy Draft 50 and the proposal paper of 28 October 2026.
- **The arXiv paper**, "Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Paid by Use, Not Issuance" (`arxiv/main.tex`).
- **`formal/`**: the Lean models and theorems named in this specification, and the Monte Carlo that checks them against independent contract-style references (`formal/README.md`).
- **`sim/`**: the simulations behind the values marked as modelled, among them the launch simulation (`sim/launch-2026-10-27/`) and the rating simulation (`sim/rating-2026-10-27/`).
- **The decision log**, `notes/unb-spec.md`, cited here as "spec §NN", ends at §92. Later decisions are records in `decisions/`, numbered on from `0093` (R0.4).
