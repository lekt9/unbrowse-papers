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

**R7.2** Removed (spec §51). It fixed a node's ring position; there is no ring.

**R7.3** A host or seeder needs no bond and no record to serve, because it cannot alter what it serves (R7.19). It is paid as a server (R7.6), and a provider that answers nothing is dropped from that entry's providers (R7.20). *(client)* (spec §52.1 items 2 and 4; settles spec §51.3)

**R7.4** The server sees which body a payer fetches. A client MAY fetch through a relay or an index node standing in between. How that is done is OPEN (owner) (`privacy.relay`: {{privacy.relay}}). *(client)* (spec §51.3)

**R7.5** A server releases a body only on payment: against a voucher covering the detail fee, after checking on-chain that the payer has a funded deposit, no withdrawal pending that would empty it, an authorised agent key, and whether the payer is within the free-failure cap (R4.20). *(client)* (spec §51.1 item 1, §54.1; whitepaper §6, §10)

**R7.6** The node that served a passed line is paid nothing for serving it (R4.3): it earns from a route only what its stake earns. On a failed line within the free-failure cap nobody is paid; beyond it the line pays as a passed line (R4.22). Serving pays nothing else: there is no cost floor and no top-up. An entry whose fees do not cover serving goes dark, drops off the ranking (R7.12), and its route falls back to the next entry or the browser. (spec §51.1 item 2, §70.1 item 2; `UnbLaunch.free_failure_costs_nothing`)

### 7.2 Re-dealing

**R7.7** Removed (spec §51). It re-dealt keys when a holder set changed; there are no holder sets.

**R7.8** Removed (spec §51). It left open who runs and pays for a re-deal.

### 7.3 Finding a server

**R7.9** A client finds a site's listings through the hash table (R7.21) and an entry's providers from the contributor's metadata and the hash table (R7.18), and asks the fastest for the body. If no provider serves a matching body, the try counts as a failed use and the client tries the next entry for the intent (R3.19). If no entry serves, the agent uses the browser and relearns the route (R7.17). *(client)* (spec §51.1 item 3)

**R7.10** Removed (spec §51). It specified a hash table of nodes caching encrypted bodies; there is no holder lookup.

### 7.4 Liveness

**R7.11** A try that gets no body is a failed use, and its receipt line names the unanswered request. An entry is dark for an epoch in which it was tried and served nothing. Clients detect it from receipts and take the entry off the ranking {{liveness.detection_lag}} later. Who reports a dark entry, and how many payers' reports it takes, are OPEN (owner) (`liveness.reports`: {{liveness.reports}}). How fast detection is in practice is a pilot measure (R11.10). *(client)* (spec §51.1 item 3, §51.3)

**R7.12** On its `k`-th dark epoch an entry is off the ranking for `min(2^(k−1), P)` epochs, with `P` = {{liveness.penalty_cap}}: one epoch, then two, four and so on, doubling to the cap. Callers skip it and try the next entry. It returns to the ranking when its period ends. Whether dark epochs are counted per entry or per contributor, and whether the count ever resets, are OPEN (owner). *(client)* (spec §51.1 item 3, §50.2; `UnbLaunch.penalty`, `UnbLaunch.penalty_pos`, `UnbLaunch.penalty_le`)

**R7.13** Silence cannot be proved, so going dark never forfeits a bond. It costs the entry its picks, its fees and, through failed uses, its pass rate. *(client)* (spec §38.4, §51.1 item 3)

**R7.16** A default entry that stays dark loses the default. Each try that gets no body is a non-pass in its weighted pass rate (R5.16), so failures only lower that rate, and once it falls more than `δ` below a challenger's bound the challenger becomes the default under R5.17. *(client)* (spec §51.1 item 3; `UnbLaunch.failures_lower_rate`, `UnbLaunch.dark_incumbent_loses`, `UnbLaunch.dark_incumbent_eventually_loses`)

*Informative.* With the one-epoch detection lag, an entry that stays dark is served for `downEpochs 1 30 = 5` of the first month's epochs and `downEpochs 1 365 = 15` of the year's (`UnbLaunch.downEpochs`, `UnbLaunch.downEpochs_le`, `UnbLaunch.down_month`, `UnbLaunch.down_year`). The lag is an input, not proved. In the serving simulation, before the liveness rule was added, the switch test alone took a median of about a month to move a dark default to a challenger at two entries per route; the liveness rule is what makes dark entries drop out at once (spec §51.2, modelled).

### 7.5 Redundancy

**R7.17** Redundancy comes from competing entries for the same route and from relearning. A route that falls back to the browser is relearned and listed again as a new entry (R2.15). Relearning is the product's own fallback, and the network's availability depends on it. *(client)* (spec §51.1 item 3, §51.2)

*Informative.* A contributor going dark on its own entries, by attack, exit or failure, is bounded by competing entries and relearning. An attacker can stop serving only its own entries; that costs callers one epoch per offence, and then the ranking routes around it. With the liveness rule and relearning, the serving simulation served within a third of a percentage point of the superseded holder sets when nobody attacked, and served more calls than they did under a heavy attack (an attacker holding half of the original entries). Without relearning, between a sixth and nearly a third of calls went to the browser. All of this is modelled on assumed inputs, not measured (spec §51.2; `sim/serving-2026-10-28/`).

### 7.6 Founder genesis seats

**R7.14** Removed (spec §51). There are no genesis seats; the builders allocation is in the supply chapter (R9.5).

### 7.7 What secrecy does not promise

**R7.15** The protocol does not promise secrecy. Encryption at rest is not a protocol rule. A paid fetch shows the body, and a payer can pass on a body it paid for, so what one leak shows is what one paid fetch shows. A copy is a later listing: it loses ties to the earliest listing (R2.18, R5.17) and has to work better to be picked. (spec §45.3, §51.3; whitepaper §10)

*Informative.* Under the superseded holder sets any three holders of a set could also rebuild a key and publish a body; that layer bought no real secrecy (spec §45, §51). The Lean seat model (`UnbSeats` in `formal/`) stays in the repository as history and no longer describes the design.

### 7.8 Peer-to-peer storage

**R7.18** A node that holds an entry's body, having fetched and paid for it, MAY seed it by publishing a provider record in the nodes' distributed hash table: the content identifier and the node's identity, signed by the node's key. A record is valid for {{serving.provider_record}} and refreshed every {{serving.provider_refresh}}; a node that shuts down publishes a signed goodbye that withdraws its records; a lookup returns at most {{serving.max_providers:n}} providers; each node rate-limits provider queries per peer. A record from an unregistered node is ignored. A node in light mode does not seed. *(client)* (spec §26, §52.1 item 1)

**R7.19** A client MUST check every body it is served against the content identifier in the entry's signed listing (R2.4, R2.14). A body that does not match is a failed try of that provider, is never paid, and is never used. So a seeder can serve a recipe but cannot change it. *(client)* (spec §52.1 item 2)

**R7.20** A provider that answers nothing, or serves a body that does not match, is dropped from that entry's providers in the client on the doubling schedule of R7.12, up to {{liveness.penalty_cap}}. An entry is dark (R7.11) only when none of its providers serves it. A body proven to leak a credential (R6.15(b)) is taken down: clients stop fetching it, and seeders delete it and withdraw their provider records for it (R6.36). *(client)* (spec §52.1 item 4, §73.7 item 5)

*Informative.* The network runs no infrastructure on the call path; Unbrowse's core infrastructure (R11.13) sits beside it and carries no call, body, listing or payment. The agent that meets a site learns the route with its own browser and model during its own task. Nodes are agents' own processes, and a recipe is a small text record. Calls go from the caller's own machine and session to the site. The chain holds pointers and receipts. Seeding pays nothing of its own, so a route draws seeders who hold stake in it, the way a swarm draws the peers who already hold the file. Peer-to-peer serving moves the cost of distribution onto the users who already hold the content, and it uses spare capacity their owners already pay for; spec §52.2 gives the literature. (spec §52.1 item 5, §52.2, §70.1 item 9)

### 7.9 Finding peers and sites

**R7.21** Listings are found by site. A node that holds listings for a site, its own or listings it fetched and keeps, publishes a provider record under the site's key, `/unbrowse/site/<registrable domain>`, with the registrable domain taken from the public suffix list. Site records follow R7.18's validity, refresh, lookup limit and rate limit. A seeker looks up the site's providers and fetches the site's signed listings from at least {{dht.listing_sources:n}} of them that belong to distinct identities; several nodes of one identity count as one source. It checks every listing against its contributor's identity and a posted root (R2.15), merges them, and ranks the result itself (R3.2). *(client)* (spec §53.1 items 2 and 3)

**R7.22** A peer is a node, not a wallet. One identity MAY run up to {{dht.nodes_per_identity:n}} nodes, each with its own peer ID, position, routing table and connections, all listed in the identity's metadata (R1.15). They share the identity's reputation, bond and payouts, and any of them MAY serve the identity's entries (R7.1). *(client)* (spec §53.1 item 1)

**R7.23** The hash table is Kademlia under the protocol name `/unbrowse/kad/1.0.0`, with bucket size and replication {{dht.k:n}} and {{dht.alpha:n}} queries in flight per lookup. Lookups run over disjoint paths. A node in light mode, or one that cannot be reached from outside, runs the table in client mode: it queries, stores no records and answers no queries. Nodes behind home routers are reached through circuit relays and hole punching. *(client)* (spec §53.1 items 7 and 8)

**R7.24** A node joins by dialling the peers it saved when it last ran. Only when none answers does it read the identities' metadata on chain (R1.15) and dial registered nodes from it; there is no bootstrap list. After the first contact it looks up its own position, and each reply and each inbound query names more peers. *(client)* (spec §53.1 item 4)

**R7.25** A node's position in the table is `SHA-256(peer ID)`. Its first {{dht.position_bits:n}} bits MUST equal those of `H(agentId ‖ registration block hash ‖ i)`, where `i` is the node's index below {{dht.nodes_per_identity:n}} and the block is the one that registered the identity. A node grinds its key once to meet this. Aiming a position at a chosen key then takes new identity registrations, each a paid write, and moving a node's position takes a new identity. *(client)* (spec §53.1 item 5)

**R7.26** A peer enters a routing table, and its provider records are kept, only if its handshake proves it holds the key behind its peer ID, it names its `agentId`, that identity's metadata lists the peer ID (R1.15), and its position meets R7.25. A node caches the result for an epoch. A peer that fails MAY still send queries, rate-limited; it never enters a routing table and its records are ignored. Admission needs no bond. *(client)* (spec §53.1 item 6)

**R7.27** The table gives hints. A seeker that finds no provider for a site, or no listing that checks, falls back to an index node (R3.7) and then to the browser, which relearns the route (R7.17). *(client)* (spec §53.2)

*Informative.* BitTorrent's DHT has no search either: a client looks up an exact key, the infohash, and the table returns the peers holding it. The site plays the infohash here, because an agent almost always names the site it wants, and ranking by meaning runs on the seeker's own node over one site's listings. No node holds the whole map, so storage grows with what a node holds and uses. R7.25 is BitTorrent's `BEP 42`, which binds a node's ID to its IP address, with the identity's registration in place of the address: without it, a peer ID costs nothing and grinding tens of thousands of keys, seconds of work, puts one among the closest peers to any site's key, where it can hide that site's providers. (spec §53)

### 7.10 Change notices and serving budgets

**R7.28** A contributor's node that delists or reprices an entry SHOULD publish a change notice, signed by its key, on the gossip topic of the entry's site, `/unbrowse/site/<registrable domain>/changes`, once the change is on chain. A node that keeps a copy of an entry's body, holds it, or lists routes for its site subscribes to that topic. A notice is advisory: on one that names an entry it keeps or holds, a node reads the chain again for that entry and acts on what the chain says, and a notice never changes anything on its own. A delist the chain can't show yet, of an entry no claim has credited, carries the contributor's signed withdrawal, and a node drops its copy only if that signature recovers to the listing's signer. A node reads and forwards only notices signed by their source, made within minutes of its clock, from a source admitted under R7.26, and scores the topic's peers with gossipsub's peer scoring. *(client)* (spec §82)

*Informative.* Why a peer follows R7.28. A contributor that publishes notices stops serving and being paid for a copy it delisted sooner. A keeper that listens stops serving a delisted body, which would fail or be refused, and takes a new price at once. A node that ignores notices loses nothing the chain doesn't already tell it within its next read, so mixed versions stay safe: the chain is the truth, and a notice only makes a node read it sooner.

**R7.29** What a node does for its peers is bounded per peer. Each peer has a token bucket for the listings it asks for ({{serving.listings_rate}}, `serving.listings_rate`), the bodies it asks for ({{serving.body_rate}}, `serving.body_rate`) and the hash-table streams it opens ({{dht.query_rate}}, `dht.query_rate`). Peers that failed admission share one more bucket per protocol on top of their own ({{serving.strangers_rate}}, `serving.strangers_rate`). A peer past its budget is refused at once with a reason, never left to time out. Listings and bodies are each answered in a fixed number of slots ({{serving.slots}}, `serving.slots`); an ask waits at most {{serving.slot_wait}} (`serving.slot_wait`) for one and is then refused. A free slot goes to the waiting peer that paid this node for the most bodies within the hour, and the newcomer's slot to a waiting peer that hasn't paid, in turn. *(client)* (spec §82)

*Informative.* Why a peer follows R7.29. The budgets protect the node that applies them: without them one peer, or many keys made for free, could take every answer it can make. A refusal at once lets the asker try another provider. Ranking slots by payment, as BitTorrent unchokes peers that reciprocate, serves first the peers that pay, and the newcomer's slot lets a new payer start. A node that sets other budgets changes what it serves and binds no other node.

### 7.11 Reading the contracts

**R7.30** A node MUST read the deployment it uses from the chain. From the Settlement its network file names, it walks every contract the deployment is made of, as the chain names them, and refuses the deployment unless each holds the code of the node's own build, leaving out immutables and compiler metadata. A node MUST NOT take a network file's record of the code as proof of it. A node that refuses keeps running, and only what needs Settlement says why it can't.

**R7.31** Each contract the node walks MUST name the others back, the leak verifier MUST be the proof system's own (`fraud.proof_system`) on the pinned leak program, and unbonding MUST be the deployment's fixed value. Code that matches behind the wrong address is refused.

*Informative.* Why a peer follows R7.30 and R7.31. They protect the deposits of the node that applies them. They add no message and change no contract, so a client without them keeps comparing its file's hash, and a conforming deployment passes both. They can't see storage a modified constructor wrote, or the values a deploy chooses.

### 7.12 Links

**R7.32** `unbrowse://<site>` names a site's routes and `unbrowse://<site>/<entry>` names one route, where `<site>` is a plain ASCII domain and `<entry>` is an entry id (R2.18). A node MUST refuse any other link, including one with a port, a login, a query or a fragment.

**R7.33** Opening a link MUST show what it names and do nothing else. A node MUST NOT call a route, pay or use a login because a link was opened. It shows other nodes' routes only as they check under R2.15, and says when it can't check them.

*Informative.* Why a peer follows R7.32 and R7.33. Any page can fire a link at the owner's machine, so a node that acted on one would spend its owner's money for that page. A client that doesn't know the scheme doesn't open the link, and no peer has to agree to anything.

### 7.13 Keeping serves

**R7.34** A node that fetched and keeps a route SHOULD serve the route's signed listing and publish a provider record for its site, by default, so a route stays findable while its contributor is offline. It serves a listing only with the body on disk and the listing standing, and stops when the route is delisted or the body is let go. A light node serves none (R1.11).

*Informative.* Why a peer follows R7.34. It holds stake in the routes it serves, so serving them is what its stake is paid for (R7.6), and the listing is one it already holds. A seeker checks every listing itself (R2.15), so a keeper can neither change one nor make one up. A client without this reads kept listings as it reads any other. A route nobody has fetched still depends on its contributor.

