# Unbrowse protocol specification

Normative specification of the Unbrowse network, derived from the Unbrowse design graph (`unbrowse-ai/unbrowse-graph`). This document states every rule and parameter whose graph status is *adopted* or *chosen*, adding no rule outside the graph.

## 0. Conventions

*Informative:* Unbrowse separates peer-to-peer execution from on-chain settlement. Agents discover, serve, validate and call HTTP routes directly peer to peer; smart contracts on Arc hold USDC deposits, settle payment vouchers, manage route coins and stakes, and escrow website revenue. This chapter defines how rules, enforcement boundaries and parameters are written throughout the specification.

### 0.1 Normative authority

**R0.1** This document is normative. Where any paper, guide, article or website page disagrees with this specification, this specification governs. Where this specification disagrees with the Unbrowse design graph, the design graph governs and this document has drifted. The companion papers in `papers/` explain the rationale behind these rules; retired drafts in `archive/` are frozen historical records.

**R0.2** The key words MUST, MUST NOT, SHOULD and MAY are to be interpreted as described in RFC 2119.

**R0.5** Paragraphs or sections marked *Informative* or *Note* provide context and rationale; they add no normative requirement.

### 0.2 Rule identifiers and deployment status

**R0.4** Every rule begins with its bold identifier from the design graph. Adopted rules retain their stable numbered identifiers (`R2.3`); chosen route-coin and ranking rules carry descriptive identifiers (`coin.fetch-pays`, `rank.score`). Retired rules remain archived as *superseded* nodes in the design graph and are omitted here.

Rules whose graph status is *adopted* are in force on the live mainnet contracts today. Rules whose status is *chosen* have been decided by the founder and ship together in a new immutable contract deployment (`deploy.new`, chapter ten) once constitutional review, contract audit and pilot gates conclude. Where an adopted rule previously referenced a superseded mechanism, the rule is stated as updated by the chosen design and accompanied by a *Note* naming the superseded dependency.

### 0.3 Enforcement boundaries in a mixed-version peer network

Because peers upgrade software voluntarily, old and modified clients coexist alongside current releases. Every rule states where it holds:

- *(contract)*: Enforced on chain by immutable smart contracts; no modified client can bypass it.
- *(client)*: Executed off chain by nodes and indexers following this specification. Each client rule is designed to be incentive-compatible for the node running it, and states *Why a peer follows it* from the graph's `why_follow` field. Adopted client rules whose graph node does not yet record `why_follow` are marked *(client†)* and listed in Annex E.
- *(both)*: Enforced partly on chain (for fund movement or state commitments) and partly in the client.
- Unmarked rules state structural definitions or governance commitments rather than runtime checks.

### 0.4 Parameters, currency units and time

**R0.3** Every protocol number is referenced symbolically by parameter key (for example `route_coin.supply`) and resolved from `protocol/params.toml`. Annex A tabulates every parameter with its value, status, date and source. Parameter status is one of: *constant* (compiled into immutable contracts; changeable only via a new deployment), *launch* (set for launch and tunable during the pilot), *proposed* (candidate value to be finalised before deployment), *open* (unset pending founder decision), or *client* (off-chain client default). Token supply, allocation, fee-split and tax numbers change only on explicit written decision recorded in the design graph first.

**R0.6** Monetary amounts (route prices, deposits, voucher caps, claims and Arc gas) are denominated in USDC and counted in its smallest integer unit ({{fees.smallest_unit}}). Bounties, burns and route-coin bonding curves are denominated in UNB. No contract rule reads an external price oracle.

**R0.7** An epoch lasts {{time.epoch}} and is counted in Arc block numbers, never in block timestamps (R1.28). Durations that are not epochs, such as the snipe window (`coin.snipe-tax`), exit delays (`rank.exit-delay`), price windows (`rank.twap-cap`) and bounty deadlines, are measured in seconds of block time.
