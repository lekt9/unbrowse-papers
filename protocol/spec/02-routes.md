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

**R2.4** An entry is named by the content identifier of its body: the hash of the body with a short prefix naming the hash function. The same body always has the same identifier and any change gives a different one. An exact copy has the same identifier and is credited to the earliest listing (R2.18). A changed copy of a body competes as a new entry, listed later than the original. (whitepaper §5, §6, §10; spec §51.3)

**R2.5** The content identifier is the hash of the exact bytes published and served. The publishing node serialises a recipe canonically before hashing it, so reordering or reformatting gives the same bytes. Clients check the body they are served against it (R7.20), and leak proofs hash exactly those bytes (R6.15). *(contract, client)* (whitepaper §5, §6; spec §73.7 item 6)

**R2.6** A version never changes once published. A fixed or changed route is a new entry with a new identifier. A contributor's new version of its own entry records the version it supersedes. Caches MAY keep a version indefinitely. (whitepaper §5, §6)

**R2.7** A route body is data, never code. A client refuses a body that carries code, and sends a route's request, and any session value, only to hosts bound to the site the agent asked for (R2.27, R2.28), with only those hosts' cookies. The site of a call is the site the agent's intent names (R3.2's scope stage). *(client)* (whitepaper §13, §17 step two; spec §62)

### 2.2 Learning and publishing

**R2.8** A node learns routes only from its owner's own browsing and from its agents' work for its owner, under the owner's own sign-in. It never runs on another person's credentials. The owner MAY pause indexing or exclude a site at any time. A route learned while the node is local, with the peer network off (R1.35), stays on the node and is never listed. Once the node is on the network, on its own wallet with no sign-in, routes are listed by default (R2.14a): before the first listing the app shows which routes it will share, and the owner MAY keep any route private. *(client)* (whitepaper §8; spec §72.1, §75.1 item 2, §86)

**R2.9** A route is a graph. The node traces every value a call sends to its source: an earlier response, a cookie or stored value, a user input, a generated timestamp or ID, or a computation the page runs. A value the page computes in JavaScript or WebAssembly is stored as a derivation that names the site's script by URL and content hash, its entry function and its inputs, and is recomputed in a sandbox at call time. Only an input that needs a real browser runs as a step in the user's own browser. *(client)* (whitepaper §5)

**R2.10** Before publishing, the node removes cookies, tokens and authorisation headers, replaces concrete values with schema types, turns values tied to the contributor's account into parameters, and discards response bodies. *(client)* (whitepaper §5)

**R2.11** A deterministic, open-source compiler turns the node's recording into the route body, so anyone can recompile a recording and check the result. A recording that contains a credential is rejected before publishing; a published body that contains one is provable fraud. *(client)* (whitepaper §8, §9)

**R2.12** The node re-checks each recording in a cookieless context before publishing, using public hosts only and refusing private and loopback addresses. It checks robots rules before and during a run and applies a per-site rate limit. *(client)* (whitepaper §8)

**R2.13** Routes learned behind a sign-in, and routes that change state, are listed like any other, once the node is on the network (R2.8). Another user calls a signed-in route under its own sign-in. *(client)* (whitepaper §5, §13; spec §75.1 item 2)

**R2.27** A host is bound to a site when one of these holds:
- (a) **Same site.** The host has the site's registrable domain under the Public Suffix List, its private section included, in the version the client release pins. A tenant of a shared host (`x.herokuapp.com`) is its own site and binds no other tenant.
- (b) **Declared by the site.** The site's verified owner lists the host in its site policy (R4.17), which an owner proven only by HTTP witnesses may do only once its binding is seasoned (R4.15 item 6); or the site serves a Related Website Sets file (`/.well-known/related-website-set.json`) that lists it; or a top-level page of the site, served over HTTPS, sends a `Content-Security-Policy` whose `connect-src` names the host exactly. A wildcard or scheme source in `connect-src` binds nothing on its own.
- (c) **Seen by the client's own browser.** The client loads a top-level page of the site in its own browser, cookieless for a public route and under the owner's own sign-in for a signed-in one, and sees a request from the page's main frame to the host succeed. That binds the host for public calls. It binds the host for signed-in calls only if the site's own code made the request: a script served by the site or by a host bound for signed-in calls, or code such a script evaluated. A request made by a third-party script the page loaded, such as an ad, a bot check, a consent manager or a chat or video widget, binds the host for public calls only. Such a binding holds for {{routes.binding_window}} and is re-checked when it lapses, when a call through the host fails, or when the script that made the request changes. On a shared host whose tenant is in the path, it binds the host and the path prefix seen, never the whole host.

Kinds (a) and (b) bind a host for both public and signed-in calls. A host's own CORS headers bind nothing: the host is the party under test, and `Access-Control-Allow-Origin` is its own claim. Observations published by other nodes bind nothing either. A client MAY use them to choose which hosts to check. *(client)* (spec §62)

**R2.28** A client refuses a call that needs a sign-in to a host not bound to the site for signed-in calls. To a host bound for them only by kind (c), it sends only the session values the site's page was seen sending to that host. To a host not bound at all, it sends a public call only when the agent names the entry, with no session value and no input the agent marks sensitive, and tags the result "host not verified". A host built at call time, from a parameter or an earlier response, is checked as the concrete host before the call. A call the host check refuses is never made, so it makes no line: it is neither a pass nor a failed use, and the client skips the entry for that site until the host is bound. On every call, bound or not, the client checks each redirect hop under R2.27, uses HTTPS only, refuses a host that resolves to a private, loopback, link-local or cloud-metadata address after DNS resolution, and fetches a derivation's script (R2.9) only from the site or a bound host, matching its pinned hash. *(client)* (spec §62)

**R2.29** A client without a browser binds hosts by kinds (a) and (b). It MAY also accept a binding of kind (c) checked by another node of the same owner, shown by that node's certificate (R1.18), and never one checked by another owner's node. *(client)* (spec §62)

*Informative.* Binding needs evidence from the site, the one party an attacker cannot stand in for: its domain, its own declaration, or its own page seen calling the host. Kind (c) carries the host's CORS check with it, since the request only succeeds in the browser if the host accepted the site's origin. Most sites declare nothing, so kind (c) is what binds most APIs on other domains. The measurement in spec §62.7 (`sim/host-binding-2026-10-29/`) found that site declarations name few of the data hosts pages call on other domains, that third-party scripts call most of the rest, and that the signed-in rule still binds the site's own data hosts on almost every page; the sister domains it misses are what site declarations are for.

### 2.3 Listings

**R2.14** A listing is a record signed by its contributor's key, or by an agent key the contributor's wallet granted (R1.20) that is authorised, unexpired and unrevoked when the listing's first claim shows it (spec §76.2 item 1), carrying the route identifier, the content identifier of the body, the contributor's `agentId`, the version, the version it supersedes if any, and a commitment to its terms: description, response shape and price schedule (`Listing { routeId, contentId, agentId, version, terms, sig }`). A skill is listed the same way, and names no site. *(contract)* (whitepaper §6, §17; spec §76.2 items 1 and 7)

**R2.14a** A node shares by default once it is on the network (R2.8): it lists a route it learned once the route has proved itself, unless its owner opted out. In `used` mode, the default, a route is listed once it has passed on {{sharing.days:n}} different days or {{sharing.runs:n}} times, at most {{sharing.list_per_day:n}} listings a day. In `all` mode, which the owner opts in to, a route is listed after its first passed run, at most {{sharing.list_per_day_all:n}} a day. The owner MAY opt out for every route, for a site, or for one route. Turning sharing off delists nothing; delisting is a separate signed withdrawal (R2.16). The node tells its owner once, on first run, that it shares and how to stop. Nothing of the owner's session goes with a listing (R2.10). *(client)* (spec §70.1 item 3)

**R2.15** Listing is free. It writes nothing to the chain per listing, locks nothing and needs no bond. Nodes spread listings between them over the peer-to-peer network, through the hash table by site (R7.9, R7.21). The chain sees only roots (R2.17), where one write covers any number of listings, and a listing itself only at its first claim (R2.18). That keeps sharing free of gas, so a node can share by default (R2.14a). A client checks each listing's signature against its contributor's ERC-8004 identity and ignores a listing with a bad signature or in no posted root. *(client)* (spec §38.2, §50.1 item two, §70.1 item 4; whitepaper §6, §17 step three)

**R2.16** Listings only accumulate; nothing is overwritten or assigned an owner. A listing is live until its contributor signs a withdrawal, its site delists its routes, or a fraud proof ends it. Clients consider only live listings. Republishing restores a withdrawn listing. A fraud proof ends the listing for claims. *(client; contract for fraud)* (whitepaper §6, §17)

### 2.4 Listing roots and priority

**R2.17** Anyone may post the Merkle root of a batch of listing hashes with `postRoot`, at any time, with no bond. A root `R_t` posted at block `t` proves only that each listing under it existed by block `t`. The poster publishes the root's leaf list, which spreads with the listings. *(contract)* (A21; spec §38.2; whitepaper §6)

**R2.18** For a content identifier `c`, the credited listing is the one in the root with the lowest `t` that holds a listing of `c`, ties broken by leaf order. The contract learns of a listing only at claim time: the first claim for `c` carries the listing, its signature and its proof of inclusion in a root, and records the contributor `c` is credited to. Anyone may show, with `correctCredit`, an earlier root holding a listing of `c`; later claims are then paid to that listing's contributor. A correction is accepted only within `listing.credit_final` ({{listing.credit_final}}, {{listing.credit_final:status}}) of the first credit of `c`; after that the credit is final, so a squatter that pre-posted a root for a guessable content identifier cannot take a credited entry, and its share, long after the builder was credited. *(contract)* (A21; whitepaper §6, §10, §17; spec §84 item E; audit `D-3`; `Unb.credit_final_after_window`)

**R2.18a** An entry's credit is a royalty in units. At the first claim for content identifier `c` the contract mints {{royalty.units:n}} units for `c` to the credited contributor, already staked, and pays `c`'s entry share (R6.25) to `c`'s staked units pro rata through one running sum. Units held without staking earn nothing. Units can't be unstaked or transferred until the credit is final (`listing.credit_final`, R2.18); a correction before then reassigns them with the credit. After that they move freely, in whole or in part. Withholding (R6.9) applies to each holder's royalty claim, staking the UNB it buys on the entry's route for that holder. The contract runs no market for units. *(contract)* (spec §96; `UnbRoyalty.royalty_payouts_within`, `UnbRoyalty.unstaked_earns_nothing`, `UnbRoyalty.transfer_conserves`, `UnbRoyalty.mint_once`, `UnbRoyalty.transfer_or_correct`)

**R2.19** A contributor's node posts a root holding its own listing's hash at first listing, before it spreads the listing, so no copy can precede it. It pays the gas of its own `postRoot`; a node that sends its leaf to the reserve's poster (R2.20) spends nothing. *(client)* (spec §38.2; whitepaper §6)

**R2.20** The rewards reserve posts one root every {{listing.reserve_root_interval}}, so a contributor that will not front the gas waits at most that long before it spreads its listing. Any node MAY post more often at its own cost. At launch the platform runs the reserve's poster on Arc, and it takes leaves only from a sender with an ERC-8004 identity. *(client)* (spec §38.2, §76.2 item 8; Annex B)

**R2.21** An identical copy is the same entry, and only its first publisher sets its price. *(client)* (whitepaper §10)

*Informative.* Listing priority (A21) is not machine-checked.

### 2.5 Descriptions and search data

**R2.22** A route's description and examples are written by the contributor's own agent. They are claims: clients use them to find candidates for an intent, never as evidence that a route works. Evidence comes only from paid use and its reports (R3.17). *(client)* (whitepaper §5, §10)

**R2.23** A description is at most {{routes.description_max}} long, a limit published with the ranking function. The limit is OPEN (owner). (Annex B)

**R2.24** Contributors never supply embeddings. Embeddings are computed with a pinned open model from the descriptions and response shapes in the signed listings, and are never stored or published. Recall indexes the response's field names alongside the description. *(client)* (whitepaper §6, §10)

**R2.25** A client passes a description that contains instructions to a model only as quoted data. *(client)* (whitepaper §17 step two)

**R2.26** An index node, or any node that wants the whole registry, MAY start from a registry snapshot published by any index node, checked against the posted roots and their leaf lists, and then follow new listings and roots. An ordinary node needs no snapshot: it finds listings by site (R7.21). *(client)* (spec §25.3, §53.1 item 3; whitepaper §10)
