## 7. Serving

### 7.1 Who serves

**R7.1** *(client†)* Any node that holds an entry's body MAY serve it: the contributor's nodes, found from the contributor's identity metadata (R1.15), a host the contributor names, or a seeder (R7.18). No node is assigned routes, nothing is re-dealt, and no key is split.

**R7.3** *(client†)* A host or seeder needs no bond and no record to serve, because it cannot alter what it serves (R7.19). It is paid as a server (R7.6), and a provider that answers nothing is dropped from that entry's providers (R7.20).

**R7.6** The node that served a passed line is paid {{fees.server}} of its fee (R4.3). On a failed line within the free-failure cap nobody is paid; beyond it the line pays as a passed line (R4.22). Serving pays nothing else: there is no cost floor and no top-up. An entry whose fees do not cover serving goes dark, drops off the ranking (R7.12), and its route falls back to the next entry or the browser.

**R7.18** *(client†)* A node that holds an entry's body, having fetched and paid for it, MAY seed it by publishing a provider record in the nodes' distributed hash table: the content identifier and the node's identity, signed by the node's key. A record is valid for {{serving.provider_record}} and refreshed every {{serving.provider_refresh}}; a node that shuts down publishes a signed goodbye that withdraws its records; a lookup returns at most {{serving.max_providers:n}} providers; each node rate-limits provider queries per peer. A record from an unregistered node is ignored. A node in light mode does not seed. A node seeds what it keeps whether or not it holds the route's coin (`decide.seeding-natural`).

**R7.22** *(client†)* A peer is a node, not a wallet. One identity MAY run up to {{dht.nodes_per_identity:n}} nodes, each with its own peer ID, position, routing table and connections, all listed in the identity's metadata (R1.15). They share the identity's reputation and payouts, and any of them MAY serve the identity's entries (R7.1).

**R7.34** A node that fetched and keeps a route SHOULD serve the route's signed listing and publish a provider record for its site, by default, so a route stays findable while its contributor is offline. It serves a listing only with the body on disk and the listing standing, and stops when the route is delisted or the body is let go. A light node serves none (R1.11).

### 7.2 Releasing and checking a body

**R7.5** *(client†)* A server releases a body only on payment: against a voucher covering the detail fee, after checking on chain that the payer has a funded deposit, no withdrawal pending that would empty it, an authorised agent key, and whether the payer is within the free-failure cap (R4.20).

**R7.19** *(client†)* A client MUST check every body it is served against the content identifier in the entry's signed listing (R2.4, R2.14). A body that does not match is a failed try of that provider, is never paid, and is never used. So a seeder can serve a recipe but cannot change it.

**R7.20** *(client†)* A provider that answers nothing, or serves a body that does not match, is dropped from that entry's providers in the client on the doubling schedule of R7.12, up to {{liveness.penalty_cap}}. An entry is dark (R7.11) only when none of its providers serves it. A fetcher that flags a credential in a body never runs, keeps, seeds or pays for it (`credential.never`).

*Note:* R7.20's on-chain takedown of a leaked body (R6.15, R6.36) went with `fraud.none`.

**R7.4** *(client†)* The server sees which body a payer fetches. A client MAY fetch through a relay or an index node standing in between. How that is done is open (Lewis) (`privacy.relay`: {{privacy.relay}}).

**R7.15** The protocol does not promise secrecy. Encryption at rest is not a protocol rule. A paid fetch shows the body, and a payer can pass on a body it paid for, so what one leak shows is what one paid fetch shows. An exact copy is the same entry (R2.4); a changed copy is a new entry with its own coin that competes on rank (`decide.capital-copy-accepted`).

### 7.3 Dark entries

**R7.11** *(client†)* A try that gets no body is a failed use, and its receipt line names the unanswered request. An entry is dark for an epoch in which it was tried and served nothing. Clients detect it from receipts and take the entry off the ranking {{liveness.detection_lag}} later. Who reports a dark entry, and how many payers' reports it takes, are open (Lewis) (`liveness.reports`: {{liveness.reports}}). How fast detection is in practice is a pilot measure (R11.10).

**R7.12** *(client†)* On its `k`-th dark epoch an entry is off the ranking for `min(2^(k−1), P)` epochs, with `P` = {{liveness.penalty_cap}}: one epoch, then two, four and so on, doubling to the cap. Callers skip it and try the next entry. It returns to the ranking when its period ends. Whether dark epochs are counted per entry or per contributor, and whether the count ever resets, are open (Lewis).

**R7.13** *(client†)* Silence cannot be proved, so going dark forfeits nothing. It costs the entry its picks, its fees and, through failed uses, its pass rate and its users' counted stake (`rank.counted-stake`).

**R7.16** *(client†)* A default entry that stays dark loses the default. Each try that gets no body is a non-pass in its weighted pass rate (R5.16), so failures only lower that rate, and once it falls more than `δ` below a challenger's bound the challenger becomes the default under R5.17.

**R7.17** *(client†)* Redundancy comes from competing entries for the same route and from relearning. A route that falls back to the browser is relearned and listed again as a new entry (R2.15). Relearning is the product's own fallback, and the network's availability depends on it.

**R7.9** *(client†)* A client finds a site's listings through the hash table (R7.21) and an entry's providers from the contributor's metadata and the hash table (R7.18), and asks the fastest for the body. If no provider serves a matching body, the try counts as a failed use and the client tries the next entry for the intent (R3.19). If no entry serves, the agent uses the browser and relearns the route (R7.17).

### 7.4 The hash table

**R7.21** *(client†)* Listings are found by site. A node that holds listings for a site, its own or listings it fetched and keeps, publishes a provider record under the site's key, `/unbrowse/site/<registrable domain>`, with the registrable domain taken from the public suffix list. Site records follow R7.18's validity, refresh, lookup limit and rate limit. A seeker looks up the site's providers and fetches the site's signed listings from at least {{dht.listing_sources:n}} of them that belong to distinct identities; several nodes of one identity count as one source. It checks every listing against its contributor's identity and a posted root (R2.15), merges them, and ranks the result itself (`rank.score`).

**R7.23** *(client†)* The hash table is Kademlia under the protocol name `/unbrowse/kad/1.0.0`, with bucket size and replication {{dht.k:n}} and {{dht.alpha:n}} queries in flight per lookup. Lookups run over disjoint paths. A node in light mode, or one that cannot be reached from outside, runs the table in client mode: it queries, stores no records and answers no queries. Nodes behind home routers are reached through circuit relays and hole punching.

**R7.24** *(client†)* A node joins by dialling the peers it saved when it last ran. Only when none answers does it read the identities' metadata on chain (R1.15) and dial registered nodes from it; there is no bootstrap list. After the first contact it looks up its own position, and each reply and each inbound query names more peers.

**R7.25** *(client†)* A node's position in the table is `SHA-256(peer ID)`. Its first {{dht.position_bits:n}} bits MUST equal those of `H(agentId ‖ registration block hash ‖ i)`, where `i` is the node's index below {{dht.nodes_per_identity:n}} and the block is the one that registered the identity. A node grinds its key once to meet this. Aiming a position at a chosen key then takes new identity registrations, each a paid write, and moving a node's position takes a new identity.

**R7.26** *(client†)* A peer enters a routing table, and its provider records are kept, only if its handshake proves it holds the key behind its peer ID, it names its `agentId`, that identity's metadata lists the peer ID (R1.15), and its position meets R7.25. A node caches the result for an epoch. A peer that fails MAY still send queries, rate-limited; it never enters a routing table and its records are ignored. Admission needs no bond.

**R7.27** *(client†)* The table gives hints. A seeker that finds no provider for a site, or no listing that checks, falls back to an index node (R3.7) and then to the browser, which relearns the route (R7.17).

**R7.28** *(client†)* A contributor's node that delists or reprices an entry SHOULD publish a change notice, signed by its key, on the gossip topic of the entry's site, `/unbrowse/site/<registrable domain>/changes`, once the change is on chain. A node that keeps a copy of an entry's body, holds it, or lists routes for its site subscribes to that topic. A notice is advisory: on one that names an entry it keeps or holds, a node reads the chain again for that entry and acts on what the chain says, and a notice never changes anything on its own. A delist the chain can't show yet, of an entry no claim has credited, carries the contributor's signed withdrawal, and a node drops its copy only if that signature recovers to the listing's signer. A node reads and forwards only notices signed by their source, made within minutes of its clock, from a source admitted under R7.26, and scores the topic's peers with gossipsub's peer scoring.

**R7.29** *(client†)* What a node does for its peers is bounded per peer. Each peer has a token bucket for the listings it asks for ({{serving.listings_rate}}, `serving.listings_rate`), the bodies it asks for ({{serving.body_rate}}, `serving.body_rate`) and the hash-table streams it opens ({{dht.query_rate}}, `dht.query_rate`). Peers that failed admission share one more bucket per protocol on top of their own ({{serving.strangers_rate}}, `serving.strangers_rate`). A peer past its budget is refused at once with a reason, never left to time out. Listings and bodies are each answered in a fixed number of slots ({{serving.slots}}, `serving.slots`); an ask waits at most {{serving.slot_wait}} (`serving.slot_wait`) for one and is then refused. A free slot goes to the waiting peer that paid this node for the most bodies within the hour, and the newcomer's slot to a waiting peer that hasn't paid, in turn.

### 7.5 The deployment and links

**R7.30** A node MUST read the deployment it uses from the chain. From the Settlement its network file names, it walks every contract the deployment is made of, as the chain names them, and refuses the deployment unless each holds the code of the node's own build, leaving out immutables and compiler metadata. A node MUST NOT take a network file's record of the code as proof of it. A node that refuses keeps running, and only what needs Settlement says why it can't.

**R7.31** Each contract the node walks MUST name the others back. Code that matches behind the wrong address is refused.

*Note:* R7.31 also required the leak verifier to be the proof system's own (`fraud.proof_system`) and unbonding to be the deployment's fixed value; both are superseded (`fraud.none`, `bond.none`).

**R7.32** `unbrowse://<site>` names a site's routes and `unbrowse://<site>/<entry>` names one route, where `<site>` is a plain ASCII domain and `<entry>` is an entry id (R2.18). A node MUST refuse any other link, including one with a port, a login, a query or a fragment.

**R7.33** Opening a link MUST show what it names and do nothing else. A node MUST NOT call a route, pay or use a login because a link was opened. It shows other nodes' routes only as they check under R2.15, and says when it can't check them.
