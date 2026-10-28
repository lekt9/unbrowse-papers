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

**R2.2** The session type `a` names the kind of session a call needs. An entry never carries the secret itself: no cookie, token, password or session value. (A1; whitepaper §5)

**R2.3** A route is identified by `id(e) = H(d ∥ m ∥ u ∥ σ)`. Calls to the same endpoint that return the same shape are one route, whatever parameters they use. Nobody owns a route: any number of entries, from any contributors, compete for one route identity. (A2; whitepaper §5)

**R2.4** An entry is named by the content identifier of its body: the hash of the body with a short prefix naming the hash function. The same body always has the same identifier and any change gives a different one. An exact copy has the same identifier and is credited to the earliest listing (R2.18). A changed copy of a body competes as a new entry, listed later than the original. (whitepaper §5, §6, §10; spec §51.3)

**R2.5** Which bytes the content identifier covers is OPEN (owner): the whitepaper names an entry by the hash of its body "normalised so that reordering or reformatting does not change it" (§5), and has clients check the body they are served against the same `h` (§6). The hash `H` of R2.3, the hash in the content identifier, and the normalisation are not specified. (whitepaper §5, §6)

**R2.6** A version never changes once published. A fixed or changed route is a new entry with a new identifier. A contributor's new version of its own entry records the version it supersedes. Caches MAY keep a version indefinitely. (whitepaper §5, §6)

**R2.7** A route body is data, never code. A client refuses a body that targets a domain other than the route's registered domain or that carries code, and sends a route's request only to its registered domain, with only that domain's cookies. *(client)* (whitepaper §13, §17 step two)

### 2.2 Learning and publishing

**R2.8** A node learns routes only from its owner's own browsing and from its agents' work for its owner, under the owner's own sign-in. It never runs on another person's credentials. The owner MAY pause indexing or exclude a site at any time. *(client)* (whitepaper §8)

**R2.9** A route is a graph. The node traces every value a call sends to its source: an earlier response, a cookie or stored value, a user input, a generated timestamp or ID, or a computation the page runs. A value the page computes in JavaScript or WebAssembly is stored as a derivation that names the site's script by URL and content hash, its entry function and its inputs, and is recomputed in a sandbox at call time. Only an input that needs a real browser runs as a step in the user's own browser. *(client)* (whitepaper §5)

**R2.10** Before publishing, the node removes cookies, tokens and authorisation headers, replaces concrete values with schema types, turns values tied to the contributor's account into parameters, and discards response bodies. *(client)* (whitepaper §5)

**R2.11** A deterministic, open-source compiler turns the node's recording into the route body, so anyone can recompile a recording and check the result. A recording that contains a credential is rejected before publishing; a published body that contains one is provable fraud. *(client)* (whitepaper §8, §9)

**R2.12** The node re-checks each recording in a cookieless context before publishing, using public hosts only and refusing private and loopback addresses. It checks robots rules before and during a run and applies a per-site rate limit. *(client)* (whitepaper §8)

**R2.13** Routes learned behind a sign-in, and routes that change state, are listed like any other. Another user calls a signed-in route under its own sign-in. *(client)* (whitepaper §5, §13)

### 2.3 Listings

**R2.14** A listing is a record signed by its contributor's key, carrying the route identifier, the content identifier of the body, the contributor's `agentId`, the version, the version it supersedes if any, and a commitment to its terms: description, response shape and price schedule (`Listing { routeId, contentId, agentId, version, terms, sig }`). A skill is listed the same way. (whitepaper §6, §17)

**R2.15** Listing is free. It writes nothing to the chain, locks nothing and needs no bond. Nodes spread listings between them over the peer-to-peer network. A client checks each listing's signature against its contributor's ERC-8004 identity and ignores a listing with a bad signature or in no posted root. *(client)* (spec §38.2, §50.1 item two; whitepaper §6, §17 step three)

**R2.16** Listings only accumulate; nothing is overwritten or assigned an owner. A listing is live until its contributor signs a withdrawal, its site delists its routes, or a fraud proof ends it. Clients consider only live listings. Republishing restores a withdrawn listing. A fraud proof ends the listing for claims. *(client; contract for fraud)* (whitepaper §6, §17)

### 2.4 Listing roots and priority

**R2.17** Anyone may post the Merkle root of a batch of listing hashes with `postRoot`, at any time, with no bond. A root `R_t` posted at block `t` proves only that each listing under it existed by block `t`. The poster publishes the root's leaf list, which spreads with the listings. *(contract)* (A21; spec §38.2; whitepaper §6)

**R2.18** For a content identifier `c`, the credited listing is the one in the root with the lowest `t` that holds a listing of `c`, ties broken by leaf order. The contract learns of a listing only at claim time: the first claim for `c` carries the listing, its signature and its proof of inclusion in a root, and records the contributor `c` is credited to. Anyone may show, with `correctCredit`, an earlier root holding a listing of `c`; later claims are then paid to that listing's contributor. *(contract)* (A21; whitepaper §6, §10, §17)

**R2.19** A contributor's node posts a root holding its own listing's hash at first listing, before it spreads the listing, so no copy can precede it. Its write fee is repaid to the relayer from the node's first claim batch. A relayer MAY decline to wait for repayment. *(client)* (spec §38.2; whitepaper §6)

**R2.20** The rewards reserve posts one root every {{listing.reserve_root_interval}}, so a contributor that will not front the gas waits at most that long before it spreads its listing. Any node MAY post more often at its own cost. (spec §38.2; Annex B)

**R2.21** An identical copy is the same entry, and only its first publisher sets its price. *(client)* (whitepaper §10)

*Informative.* Listing priority (A21) is not machine-checked.

### 2.5 Descriptions and search data

**R2.22** A route's description and examples are written by the contributor's own agent. They are claims: clients use them to find candidates for an intent, never as evidence that a route works. Evidence comes only from paid use and its ratings. *(client)* (whitepaper §5, §10)

**R2.23** A description is at most {{routes.description_max}} long, a limit published with the ranking function. The limit is OPEN (owner). (Annex B)

**R2.24** Contributors never supply embeddings. Embeddings are computed with a pinned open model from the descriptions and response shapes in the signed listings, and are never stored or published. Recall indexes the response's field names alongside the description. *(client)* (whitepaper §6, §10)

**R2.25** A client passes a description that contains instructions to a model only as quoted data. *(client)* (whitepaper §17 step two)

**R2.26** An index node, or any node that wants the whole registry, MAY start from a registry snapshot published by any index node, checked against the posted roots and their leaf lists, and then follow new listings and roots. An ordinary node needs no snapshot: it finds listings by site (R7.21). *(client)* (spec §25.3, §53.1 item 3; whitepaper §10)
