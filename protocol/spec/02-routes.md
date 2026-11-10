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

**credential.never** *(client)* A credential never reaches a recipe. A secret is an input each caller fills from its own vault, and the node refuses a recipe holding a value for one. Before listing, the node reads the exact bytes it would publish and refuses any value the walk saw no public source for that reads as a credential, and any token in a header, using the pinned credential detector ({{fraud.detector}}). Session values come from each caller's own jar. Every fetcher scans what it is served and never runs, keeps, seeds or pays for a flagged recipe.
*Why a peer follows it:* each check protects the node running it. A node that lists a credential leaks its own owner's, and one that runs a flagged recipe risks its owner's sessions.

### 2.4 Listings

**R2.14** *(contract)* A listing is a record signed by its contributor's wallet with the wallet's own key, carrying the route identifier, the content identifier of the body, the contributor's `agentId`, the version, the version it supersedes if any, and a commitment to its terms: description, response shape and price schedule (`Listing { routeId, contentId, agentId, version, terms, sig }`). A key the wallet granted (R1.20) only pays: it signs no listing, so a stolen key costs at most its cap.

*Note:* R2.14's fraud evidence (R6.15) and skill listings are gone (`fraud.none`, `skills.none`).

**R2.14a** *(client†)* A node shares by default once it is on the network (R2.8): it lists a route it learned once the route has proved itself, unless its owner opted out. In `used` mode, the default, a route is listed once it has passed on {{sharing.days:n}} different days or {{sharing.runs:n}} times, at most {{sharing.list_per_day:n}} listings a day. In `all` mode, which the owner opts in to, a route is listed after its first passed run, at most {{sharing.list_per_day_all:n}} a day. The owner MAY opt out for every route, for a site, or for one route. Turning sharing off delists nothing; delisting is a separate signed withdrawal (R2.16). The node tells its owner once, on first run, that it shares and how to stop. Nothing of the owner's session goes with a listing (R2.10).

**R2.15** *(client†)* Listing is free. It writes nothing to the chain per listing, locks nothing, needs no bond and launches no coin (`coin.launch`). Nodes spread listings between them over the peer-to-peer network, through the hash table by site (R7.9, R7.21). The chain sees only roots (R2.17), where one write covers any number of listings, and a listing itself only at its first claim (R2.18). A client checks each listing's signature against its contributor's ERC-8004 identity and ignores a listing with a bad signature or in no posted root.

**R2.16** *(both)* Listings only accumulate; nothing is overwritten or assigned an owner. A listing is live until its contributor signs a withdrawal or its site delists its routes (R4.17). Clients consider only live listings. Republishing restores a withdrawn listing. A withdrawal removes one listing and nothing else: other nodes keep serving the bytes they hold, and the coin keeps its holders (`decide.delist-not-a-power`).

**R2.21** *(client†)* An identical copy is the same entry, and only its first publisher sets its price.

### 2.5 Roots and credit

**R2.17** *(contract)* Anyone may post the Merkle root of a batch of listing hashes with `postRoot`, at any time, with no bond. A root `R_t` posted at block `t` proves only that each listing under it existed by block `t`. The poster publishes the root's leaf list, which spreads with the listings.

**R2.18** *(contract)* For a content identifier `c`, the credited listing is the one in the root with the lowest `t` that holds a listing of `c`, ties broken by leaf order. The contract learns of a listing only at claim time: the first claim for `c` carries the listing, its signature and its proof of inclusion in a root, and records the contributor `c` is credited to. Anyone may show, with `correctCredit`, an earlier root holding a listing of `c`; later claims then credit that listing's contributor. A correction is accepted only within `listing.credit_final` ({{listing.credit_final}}, {{listing.credit_final:status}}) of the first credit of `c`; after that the credit is final. The credited contributor is the wallet that may make its coin's launch buy (`coin.launch`), takes a bounty's lister coins (`coin.bounty-launch`), and is paid the route's part while no coin is staked and checked (`coin.split`).

**R2.19** *(client†)* A contributor's node posts a root holding its own listing's hash at first listing, before it spreads the listing, so no copy can precede it. It pays the gas of its own `postRoot`; a node that sends its leaf to the reserve's poster (R2.20) spends nothing.

**R2.20** *(client†)* The rewards reserve posts one root every {{listing.reserve_root_interval}}, so a contributor that will not front the gas waits at most that long before it spreads its listing. Any node MAY post more often at its own cost. At launch the platform runs the reserve's poster on Arc, and it takes leaves only from a sender with an ERC-8004 identity.

### 2.6 Descriptions

**R2.22** *(client†)* A route's description and examples are written by the contributor's own agent. They are claims: clients use them to find candidates for an intent, never as evidence that a route works. Evidence comes only from paid use and its reports (R3.17).

**R2.23** A description is at most {{routes.description_max}} long, a limit published with the ranking function. The limit is open (Lewis).

**R2.24** *(client†)* Contributors never supply embeddings. Embeddings are computed with a pinned open model from the descriptions and response shapes in the signed listings, and are never stored or published. Recall indexes the response's field names alongside the description.

**R2.25** *(client†)* A client passes a description that contains instructions to a model only as quoted data.

**R2.26** *(client†)* An index node, or any node that wants the whole registry, MAY start from a registry snapshot published by any index node, checked against the posted roots and their leaf lists, and then follow new listings and roots. An ordinary node needs no snapshot: it finds listings by site (R7.21).

### 2.7 Hosts bound to a site

**R2.27** *(client†)* A host is bound to a site when one of these holds:

- (a) **Same site.** The host has the site's registrable domain under the Public Suffix List, its private section included, in the version the client release pins. A tenant of a shared host (`x.herokuapp.com`) is its own site and binds no other tenant.
- (b) **Declared by the site.** The site's verified owner lists the host in its site policy (R4.17), which an owner proven only by HTTP witnesses may do only once its binding is seasoned (R4.15); or the site serves a Related Website Sets file (`/.well-known/related-website-set.json`) that lists it; or a top-level page of the site, served over HTTPS, sends a `Content-Security-Policy` whose `connect-src` names the host exactly. A wildcard or scheme source in `connect-src` binds nothing on its own.
- (c) **Seen by the client's own browser.** The client loads a top-level page of the site in its own browser, cookieless for a public route and under the owner's own sign-in for a signed-in one, and sees a request from the page's main frame to the host succeed. That binds the host for public calls. It binds the host for signed-in calls only if the site's own code made the request: a script served by the site or by a host bound for signed-in calls, or code such a script evaluated. A request made by a third-party script the page loaded, such as an ad, a bot check, a consent manager or a chat or video widget, binds the host for public calls only. Such a binding holds for {{routes.binding_window}} and is re-checked when it lapses, when a call through the host fails, or when the script that made the request changes. On a shared host whose tenant is in the path, it binds the host and the path prefix seen, never the whole host.

Kinds (a) and (b) bind a host for both public and signed-in calls. A host's own CORS headers bind nothing: the host is the party under test, and `Access-Control-Allow-Origin` is its own claim. Observations published by other nodes bind nothing either. A client MAY use them to choose which hosts to check.

**R2.28** *(client†)* A client refuses a call that needs a sign-in to a host not bound to the site for signed-in calls. To a host bound for them only by kind (c), it sends only the session values the site's page was seen sending to that host. To a host not bound at all, it sends a public call only when the agent names the entry, with no session value and no input the agent marks sensitive, and tags the result "host not verified". A host built at call time, from a parameter or an earlier response, is checked as the concrete host before the call. A call the host check refuses is never made, so it makes no line: it is neither a pass nor a failed use, and the client skips the entry for that site until the host is bound. On every call, bound or not, the client checks each redirect hop under R2.27, uses HTTPS only, refuses a host that resolves to a private, loopback, link-local or cloud-metadata address after DNS resolution, and fetches a derivation's script (R2.9) only from the site or a bound host, matching its pinned hash.

**R2.29** *(client†)* A client without a browser binds hosts by kinds (a) and (b). It MAY also accept a binding of kind (c) checked by another node of the same owner, shown by that node's certificate (R1.18), and never one checked by another owner's node.

### 2.8 Replacement

**route.replace** *(both)* A route that stops passing is replaced, never fixed in place. It loses its verifiers' stake from its security as their own paid calls fail (`rank.counted-stake`) and as holders sell. Whoever lists a better entry for the job launches its own coin, by its own buy or a bounty's (`coin.launch`).
*Why a peer follows it:* a node that misses gains by calling whichever route passes, and a holder gains by moving its stake to the entry that works.
