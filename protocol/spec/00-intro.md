# Unbrowse Protocol Specification

**Status:** draft, built from whitepaper Draft 63 and spec §1–§55, §57–§68, §70 to §91 (4 November 2026; §56, §69 and §92 are proposed). Every number in this document is filled in from `protocol/params.toml` when it is built; the source never states one.

## 0. Conventions

**R0.1** This document is normative. Where an essay, paper, page or post disagrees with it, this document wins. The papers in `papers/` explain this specification; whitepaper Draft 63, economy Draft 50 and the proposal paper of 28 October 2026 are frozen history, kept at the git tag `archive-2026-11-04`.

**R0.2** MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119. A rule marked *(client)* binds clients and index nodes that follow this specification; the contracts do not enforce it. A rule marked *(contract)* is enforced on-chain.

**R0.3** Parameters are named by key, for example `bond.withheld_share`. Annex A lists every parameter with its value, status, date and the decision it came from. Status is one of: *constant* (fixed in the immutable contracts; a change is a new deployment), *launch* (set for launch; the pilot may tune it), *proposed* (to be fixed before launch), *open* (not set; the owner decides) and *client* (a client or index-node default).

**R0.4** Rule identifiers `R<chapter>.<n>` are stable, and a removed rule's identifier is never reused. A removed rule leaves its chapter; git and the decision that removed it keep its text (spec §92). Decisions up to spec §92 are cited by section of `notes/unb-spec.md`; later ones by their record in `decisions/`, numbered on from `0093`.

**R0.5** Text under a heading or paragraph marked *Informative* explains; it adds no rule.

**R0.6** Amounts: payments, prices, deposits, claims and gas are in USDC, counted in its smallest unit ({{fees.smallest_unit}}). Bonds, bounty payouts and burns are in UNB; a forfeit takes the bond in UNB and vesting claims in USDC. No rule converts between them, and no rule reads a price feed.

**R0.7** Time: one epoch is {{time.epoch}}, counted in blocks.

*Informative.* Versions. Every file a node keeps carries the version of its format (`"v": n`). A node reads a file an older node wrote by stepping it forward one version at a time, never back, and a file a newer node wrote it refuses, says so, and never writes over. Every wire protocol of a node's own is named with its version (`/unbrowse/<name>/<n>`). When one changes, the release that changes it speaks the new version and the old side by side, newest first, and the release after drops the old one, so two nodes one release apart always talk. Change notices carry their version in their gossip topic. A protocol's version changes how a rule is carried, never the rule: a change to a rule is made in this document.
