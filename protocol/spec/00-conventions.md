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

**R0.6** Amounts: payments, prices, deposits, claims and gas are in USDC, counted in its smallest unit ({{fees.smallest_unit}}). Bounties, burns and route coins' curves are in UNB. No rule reads a price feed.

**R0.7** Time: one epoch is {{time.epoch}}, counted in blocks.
