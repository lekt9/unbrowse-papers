## 7. Serving

Serving is a market, like listing, and the map is stored peer to peer, the way BitTorrent stores files. Any node that holds an entry's body may serve it, the caller checks the body against its content identifier, and an entry that no node serves loses its picks. There are no holder sets, no key shares, no ring and no seats (spec §51, §52). The network runs no servers, proxies, models or virtual machines of its own (spec §52.1 item 5).

| Term | Meaning |
|---|---|
| Server | The node that serves an entry's body to a payer: the contributor's own node, a host it names, or a seeder. |
| Seeder | A node that holds an entry's body it fetched before and advertises itself as a provider of it (R7.18). |
| Provider record | A signed record in the nodes' distributed hash table saying a node holds a body, by content identifier. |
| Dark entry | An entry that was tried in an epoch and served no body in it. |
| Off the ranking | Skipped by every client for picks, defaults and exploration, while staying listed. |

### 7.1 Who serves

**R7.1** Any node that holds an entry's body MAY serve it: the contributor's nodes, found from the contributor's identity metadata (R1.15), a host the contributor names, or a seeder (R7.18). No node is assigned routes, nothing is re-dealt, and no key is split. *(client)* (spec §51.1 item 1, §52.1 item 1)

**R7.2** Removed (spec §51). It fixed a node's ring position; there is no ring.

**R7.3** A host or seeder needs no bond and no record to serve, because it cannot alter what it serves (R7.19). It is paid as a server (R7.6), and a provider that answers nothing is dropped from that entry's providers (R7.20). *(client)* (spec §52.1 items 2 and 4; settles spec §51.3)

**R7.4** The server sees which body a payer fetches. A client MAY fetch through a relay or an index node standing in between. How that is done is OPEN (owner) (`privacy.relay`: {{privacy.relay}}). *(client)* (spec §51.3)

**R7.5** A server releases a body only on payment: against a voucher covering the detail fee, after checking on-chain that the payer has a funded deposit, no withdrawal pending that would empty it, an authorised agent key, and whether it holds the refund right; or against pay on fetch for a payer without the right. *(client)* (spec §51.1 item 1; whitepaper §6, §10)

**R7.6** The node that served a passed line is paid {{fees.server}} of its fee (R4.3). On a failed line from a payer with the refund right that share is burned and nobody is paid (R4.22). Serving pays nothing else: there is no cost floor and no top-up. An entry whose fees do not cover serving goes dark, drops off the ranking (R7.12), and its route falls back to the next entry or the browser. (spec §51.1 item 2; `UnbLaunch.failed_line_pays_nobody`)

### 7.2 Re-dealing

**R7.7** Removed (spec §51). It re-dealt keys when a holder set changed; there are no holder sets.

**R7.8** Removed (spec §51). It left open who runs and pays for a re-deal.

### 7.3 Finding a server

**R7.9** A client finds an entry's providers from the contributor's metadata and the hash table (R7.18), and asks the fastest for the body. If no provider serves a matching body, the try counts as a failed use and the client tries the next entry for the intent (R3.19). If no entry serves, the agent uses the browser and relearns the route (R7.17). *(client)* (spec §51.1 item 3)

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

**R7.14** Removed (spec §51). There are no genesis seats; the founder's earmark is in the supply chapter (R9.5).

### 7.7 What secrecy does not promise

**R7.15** The protocol does not promise secrecy. Encryption at rest is not a protocol rule. A paid fetch shows the body, and a payer can pass on a body it paid for, so what one leak shows is what one paid fetch shows. A copy is a later listing: it loses ties to the earliest listing (R2.18, R5.17) and has to work better to be picked. (spec §45.3, §51.3; whitepaper §10)

*Informative.* Under the superseded holder sets any three holders of a set could also rebuild a key and publish a body; that layer bought no real secrecy (spec §45, §51). The Lean seat model (`UnbSeats` in `formal/`) stays in the repository as history and no longer describes the design.

### 7.7 Peer-to-peer storage

**R7.18** A node that holds an entry's body, having fetched and paid for it, MAY seed it by publishing a provider record in the nodes' distributed hash table: the content identifier and the node's identity, signed by the node's key. A record is valid for {{serving.provider_record}} and refreshed every epoch; a lookup returns at most {{serving.max_providers:n}} providers; each node rate-limits provider queries per peer. A record from an unregistered node is ignored. A node in light mode does not seed. *(client)* (spec §26, §52.1 item 1)

**R7.19** A client MUST check every body it is served against the content identifier in the entry's signed listing (R2.4, R2.14). A body that does not match is a failed try of that provider, is never paid, and is never used. So a seeder can serve a recipe but cannot change it. *(client)* (spec §52.1 item 2)

**R7.20** A provider that answers nothing, or serves a body that does not match, is dropped from that entry's providers in the client on the doubling schedule of R7.12, up to {{liveness.penalty_cap}}. An entry is dark (R7.11) only when none of its providers serves it. *(client)* (spec §52.1 item 4)

*Informative.* The network runs no infrastructure of its own. The agent that meets a site learns the route with its own browser and model during its own task. Nodes are agents' own processes, and a recipe is a small text record. Calls go from the caller's own machine and session to the site. The chain holds pointers and receipts. The serving share pays for each upload, so a popular route can draw many seeders, the way a popular file draws a swarm. Peer-to-peer serving moves the cost of distribution onto the users who already hold the content, and it uses spare capacity their owners already pay for; spec §52.2 gives the literature. (spec §52.1 item 5, §52.2)

