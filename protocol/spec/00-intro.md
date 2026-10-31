# Unbrowse Protocol Specification

**Status:** draft, built from whitepaper Draft 63 and spec §1–§55, §57–§68, §70 to §72 (31 October 2026; §56 and §69 are proposed). Every number in this document is filled in from `protocol/params.toml` when it is built; the source never states one.

## 0. Conventions

**R0.1** This document is normative. Where an essay, paper, page or post disagrees with it, this document wins. The papers in `papers/` explain this specification; whitepaper Draft 63, economy Draft 50 and the proposal paper of 28 October 2026 are frozen history in `archive/`.

**R0.2** MUST, MUST NOT, SHOULD and MAY are used as in RFC 2119. A rule marked *(client)* binds clients and index nodes that follow this specification; the contracts do not enforce it. A rule marked *(contract)* is enforced on-chain.

**R0.3** Parameters are named by key, for example `bond.floor`. Annex A lists every parameter with its value, status, date and the decision it came from. Status is one of: *constant* (fixed in the immutable contracts; a change is a new deployment), *launch* (set for launch; the pilot may tune it), *proposed* (to be fixed before launch), *open* (not set; the owner decides) and *client* (a client or index-node default).

**R0.4** Rule identifiers `R<chapter>.<n>` are stable. A rule that is removed keeps its identifier, marked removed. Decisions are cited by spec section (`notes/unb-spec.md`) until each becomes an Unbrowse Improvement Proposal.

**R0.5** Text under a heading or paragraph marked *Informative* explains; it adds no rule.

**R0.6** Amounts: payments, prices, deposits, claims, capacity and the sponsor's onboarding are in USDC, counted in its smallest unit ({{fees.smallest_unit}}). Bonds, bounty payouts and burns are in UNB; a forfeit takes the bond in UNB and vesting claims in USDC. No rule converts between them, and no rule reads a price feed.

**R0.7** Time: one epoch is {{time.epoch}}, counted in blocks.
