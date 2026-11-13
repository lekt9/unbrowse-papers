## 7. Peer-to-peer serving, liveness and the hash table

*Informative:* Nobody hosts a central directory of Unbrowse routes. Nodes find domain listings and fetch content-addressed recipe bodies directly from one another over a Kademlia distributed hash table, seeding cached routes the way BitTorrent peers share files. Because every byte is verified against the listing's cryptographic hash, seeders cannot tamper with recipes and require neither bonds nor serving fees.

### 7.1 Who serves recipes

**R7.1** *(client†)* Any node holding an entry's canonical bytes MAY serve them: the contributor's own nodes discovered via ERC-8004 metadata (R1.15), contributor-designated hosts, or any peer seeder (R7.18). Routes are never centrally assigned, sharded or key-split across operators.

**R7.3** *(client†)* Seeders and designated hosts require zero bond and zero prior reputation to serve because hash verification makes tampering impossible (R7.19). Unresponsive providers are dropped locally by clients (R7.20).

**R7.6** The protocol serving share of a passed detail fee is {{fees.server}} (R4.3), with zero payment on every failed line (`decide.failed-fetch-always-free`) and no protocol subsidy or cost floor. Peers seed routes they use and earn through any staked coins they hold on those routes; an entry with zero online providers simply goes dark, steps off client rankings (R7.12), and yields traffic to competing entries or browser relearning.

**R7.18** *(client†)* Any full node that has paid for and cached an entry's body MAY seed it by publishing a signed provider record (`contentId`, `agentId`, signature) in the distributed hash table, valid for {{serving.provider_record}} and refreshed every {{serving.provider_refresh}} (publishing a signed withdrawal on clean shutdown). Lookups return at most {{serving.max_providers:n}} providers, rate-limited per peer, ignoring unregistered senders. Nodes seed cached entries naturally regardless of whether they hold the entry's coin (`decide.seeding-natural`); light-mode nodes do not seed.

**R7.22** *(client†)* Network peers are individual node processes rather than wallets. A single on-chain identity MAY register up to {{dht.nodes_per_identity:n}} distinct nodes in its metadata (R1.15), each with its own peer ID, routing position and connections, sharing the identity's payouts and coin holdings.

**R7.34** A full node that fetched and keeps a working route serves its signed listing and advertises a domain provider record only when its owner turns that on. By default it serves and announces only its own listings (R1.4), since a provider record tells the network which routes its owner's agents use (`decide.match-plan-answers`). Seeding stays natural for owners who opt in (`decide.seeding-natural`). Light nodes advertise nothing they fetched (R1.11).

### 7.2 Releasing and verifying bytes

**R7.5** *(client†)* Serving peers release recipe bytes strictly against a valid voucher covering the applicable fee, after verifying on chain that the caller holds a funded deposit without a draining withdrawal, and an active spending key within cap. No free-failure headroom is checked: a failed line is always free (`decide.failed-fetch-always-free`).

**R7.19** *(client†)* Clients MUST hash every received body and verify that it matches the content identifier inside the contributor-signed listing (R2.4, R2.14). Any mismatch counts as a failed attempt against that provider, is never paid, and is discarded unexecuted.

**R7.20** *(client†)* Providers that time out or return hash mismatches are locally demoted on R7.12's doubling backoff schedule up to {{liveness.penalty_cap}}; an entry counts as dark (R7.11) only when every known provider fails to serve it. Fetching clients also scan verified bytes for unsourced credentials and refuse to run, cache, seed or pay for flagged recipes (`credential.never`).

*Note:* On-chain leak takedowns (R6.15, R6.36) retired alongside `fraud.none`.

**R7.4** *(client†)* Direct peer fetches reveal to the serving node which content identifier a caller requested; optional relay or indexer-proxied fetches (`privacy.relay`: {{privacy.relay}}) remain open.

**R7.15** Recipe bytes are public commercial goods rather than DRM-encrypted secrets: once paid for, bytes are readable by the buyer. Exact copies map to the same entry and credit (R2.4), while modified copies launch separate curves and compete openly on rank (`decide.capital-copy-accepted`).

### 7.3 Dark entries and availability fallback

**R7.11** *(client†)* A fetch attempt that receives no matching bytes from any provider writes a failed line, which costs nothing (`decide.failed-fetch-always-free`), and the node sets the entry aside in its own picks at once; it sends nothing on chain (`decide.failures-reported-off-chain`). An entry tried during an epoch with zero successful deliveries is dark for that epoch (R7.12). Who reports a dark entry to other nodes, and how many reports it takes ({{liveness.reports}}), stays open and is measured in the pilot (R11.10).

*Note:* R7.11 previously recorded an `unanswered` line and took a dark entry off client rankings a set lag later, read from receipts on chain (`liveness.detection_lag`, Annex B).

**R7.12** *(client†)* On its `k`-th dark epoch, an entry steps off client rankings for `min(2^(k−1), P)` epochs up to `P` = {{liveness.penalty_cap}}, returning automatically afterward while callers route to the next-ranked candidate (whether dark counters track per entry or per contributor, and when they reset, are open).

**R7.13** *(client†)* Because network unreachability cannot be cryptographically distinguished from caller censorship, going dark never forfeits stake; it costs only lost picks, missed fees, and declining rank as callers fail or migrate (`rank.counted-stake`).

**R7.16** *(client†)* Under diagnostic default tracking (R5.16, R5.17), unanswered tries count as non-passes and eventually hand default status to working challengers.

**R7.17** *(client†)* Availability relies on competing entries, peer seeding, and automatic browser relearning: whenever all network entries for an intent fail or go dark, the caller's node walks the site in its own browser, completes the task, and lists the newly learned entry (R2.15).

**R7.9** *(client†)* Clients resolve domain listings via the hash table (R7.21), resolve body providers via contributor metadata and hash-table provider records (R7.18), query the lowest-latency peers first, step through ranked fallbacks on failure (R3.19), and fall back to browser relearning when none answers (R7.17).

### 7.4 Domain-keyed Kademlia hash table and eclipse defence

**R7.21** *(client†)* Listings are indexed by registrable domain under `/unbrowse/site/<registrable domain>` (using the pinned Public Suffix List), following R7.18's TTL, refresh and rate limits. A searching client fetches signed listings from providers controlled by at least {{dht.listing_sources:n}} distinct ERC-8004 identities, verifies signatures and Merkle roots (R2.15), merges the union, and computes `rank.score` locally.

**R7.23** *(client†)* Peer routing uses Kademlia (`/unbrowse/kad/1.0.0`) with bucket size and replication factor {{dht.k:n}}, {{dht.alpha:n}} concurrent queries per lookup across disjoint paths, client-only mode for light or NAT-unreachable nodes, and libp2p circuit relays plus hole punching for home networks.

**R7.24** *(client†)* Returning nodes bootstrap from previously cached peers, falling back to dialling registered multiaddresses read directly from on-chain ERC-8004 metadata (R1.15) with zero reliance on central bootstrap servers.

**R7.25** *(client†)* Each node's Kademlia coordinate is `SHA-256(peer ID)`, constrained so its leading {{dht.position_bits:n}} bits equal `H(agentId ‖ registrationBlockHash ‖ i)` for node index `i <` {{dht.nodes_per_identity:n}}. Nodes mine a compliant peer key once at setup; targeting a specific domain's neighbourhood to eclipse its listings therefore requires roughly `2^16` paid on-chain identity registrations.

**R7.26** *(client†)* Routing tables admit a peer and store its provider records only after its handshake proves possession of its peer key, cites an `agentId` whose on-chain metadata lists that peer ID (R1.15), and satisfies R7.25's coordinate prefix (cached for at most one epoch, `decide.match-plan-answers`). Unadmitted peers may still issue rate-limited lookups without entering routing buckets.

**R7.27** *(client†)* Hash-table lookups are untrusted hints: if no verified listing is returned, the client falls back to an index node if one runs (R1.6, R3.7), and otherwise to local browser relearning (R7.17).

**R7.28** *(client†)* Contributors delisting or repricing an entry SHOULD broadcast a signed advisory notice on gossipsub topic `/unbrowse/site/<registrable domain>/changes`; subscribed peers treat gossip strictly as a wakeup to re-verify on-chain state or check a signed withdrawal against the listing's wallet key, scoring peers via gossipsub rules.

**R7.29** *(client†)* Every node enforces strict per-peer resource bounds: token buckets cap listing queries ({{serving.listings_rate}}, `serving.listings_rate`), body fetches ({{serving.body_rate}}, `serving.body_rate`), and DHT streams ({{dht.query_rate}}, `dht.query_rate`), with unadmitted strangers sharing an aggregate pool ({{serving.strangers_rate}}, `serving.strangers_rate`) and excess requests rejected immediately rather than left hanging. Concurrent serving uses fixed worker slots ({{serving.slots}}, `serving.slots`) with a maximum queue wait of {{serving.slot_wait}} (`serving.slot_wait`), prioritising peers that paid for the most bodies in the past hour while reserving a dedicated slot for newcomers.

### 7.5 Contract deployment verification and `unbrowse://` links

**R7.30** On startup, a node MUST verify its configured Settlement deployment directly against Arc bytecode, walking every linked contract address on chain and refusing settlement operations if runtime code (excluding immutables and compiler metadata) differs from the node's own audited build, while continuing local non-settlement operation.

**R7.31** Every contract in the deployment graph MUST cross-reference its sibling contracts reciprocally; matching bytecode behind mismatched cross-references MUST be rejected.

*Note:* Earlier bytecode checks for zero-knowledge leak verifiers (`fraud.proof_system`) and fixed bond timers retired with `fraud.none` and `bond.none`.

**R7.32** Deep links follow `unbrowse://<site>` (all listings for an ASCII domain) and `unbrowse://<site>/<entry>` (one credited entry ID, R2.18); links carrying ports, credentials, query strings or fragments MUST be rejected.

**R7.33** Opening an `unbrowse://` link MUST be strictly read-only: it inspects and displays verified metadata (R2.15) and MUST NEVER trigger an HTTP call, spend USDC or touch stored sessions.
