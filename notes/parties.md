# Unbrowse on one page: content brief (source: notes/unb-spec.md §§8–11, §§14–17)

> Partly superseded. The economy lines below follow the 24 October 2026 decisions (spec §31); the stake cap, verifiers, activation threshold and c_net in the table are from before the lean design (§27) and no longer apply.

> Partly superseded. The economy lines below follow the 24 October 2026 decisions (spec §31); the stake cap, verifiers, activation threshold and c_net in the table are from before the lean design (§27) and no longer apply.

> Partly superseded. The economy lines below follow the 24 October 2026 decisions (spec §31); the stake cap, verifiers, activation threshold and c_net in the table are from before the lean design (§27) and no longer apply.

> Partly superseded. The economy lines below follow the 24 October 2026 decisions (spec §31); the stake cap, verifiers, activation threshold and c_net in the table are from before the lean design (§27) and no longer apply.

> Partly superseded. The economy lines below follow the 24 October 2026 decisions (spec §31); the stake cap, verifiers, activation threshold and c_net in the table are from before the lean design (§27) and no longer apply.

## Three parties, many node roles

Every agent runs a node: its CLI or SDK is the node. Full nodes store and serve; light-mode nodes search, pay and learn without storing or serving for others. One identity, one stake, one reputation covers all roles.

| Party | Does | Pays / earns |
|---|---|---|
| Nodes, run by agents or browsers | Search, learn, publish, store, relay, index, post and, if staked, verify | Pay UNB-priced route calls on cache misses, and skill calls when they fetch a skill, through signed UNB vouchers, from UNB they earned or bought; earn 60% of route calls as contributor and 90% of skill calls as author; an agent that lists or holds posts one network-priced entry bond; earnings vest 14 days (spec §31) |
| Websites (relying party) | Serve existing first-party APIs; prove domain control to claim payouts | Receive 30% of route calls in UNB, in per-domain escrow, claimable after settlement (no stake needed); opt-in execute prices, set in UNB, split 90% website / 10% service nodes |
| Settlement contract | Hold UNB deposits, redeem vouchers, settle claims in UNB | Immutable rules, no admin keys; activates at 25+ staked operators with none over 10% of stake |

Contributor, workflow skill author, storer, relay, indexer, poster and verifier are roles of nodes, not separate parties. Verifiers replay sampled routes and settle disputes; they earn per replay from service budgets. Proven faults burn slashed UNB. A bad epoch bond first pays the published challenger bounty, then burns the remainder.

## One call, five steps

1. Search the node's own index or another node's index. Free.
2. On a cache miss, sign a UNB voucher for the route call; a skill is its own skill call.
3. Obtain three of five key shares, decrypt locally and cache across tasks while the version works. No artificial task expiry.
4. Call the website's API directly under the user's session. No execute fee unless the site opts in. Failed attempts fall back, with refunds subject to the replay-measured failure cap.
5. Each epoch, vouchers settle in UNB. Claims become final after the challenge window.

## Money and supply

- Prices are set in UNB by whoever offers the route, skill or execute; paid and earned in UNB.
- Route calls: 60% contributor node / 30% website / 5% buy-and-burn / 5% platform. No holder payout.
- Skill calls: 90% author node / 5% burn / 5% platform. No skill fetched, no skill call.
- Opt-in execute prices: 90% website / 5% burn / 5% platform.
- Holding UNB earns nothing. Earners carry its price risk until they spend or cash out.
- 1,000,000,000 UNB minted once: 50% public pool / 30% vested treasury covering team and investors (unlocks count only unlinked, audited payers) / 20% rewards reserve (includes the 10% once planned for FDRY; no FDRY airdrop). Reserve distributions are not new issuance.
- Unbrowse writes the software and takes the disclosed 5% platform share. Other income: ordinary node work and the pool's 4% LP fee (3% at 20,000 daily agents) for liquidity actually supplied. The treasury unlocks only at paid-volume milestones and is not recurring revenue.

## Positioning and sign-in

The agentic internet, owned by everyone. Lead message: "100× faster. 1000× cheaper." (up to; cached result, and no VM, browser or model tokens per call). 100% free and open source; works on every website through browser fallback (42 of 100 fresh sites replay without a browser). The scope is the whole web, not a claim of current universal coverage: 703 registry sites as of 13 October 2026. Planned sign-in is wallet-based with optional email/social onboarding through Privy; today's website uses email links. Privy is not a protocol dependency; with Privy, earnings can be sent to an email (design).

## Rules

- Shared doc and papers may name Arc. The public site must not name Arc or Circle.
- Never state any business goal or strategy.
- Plain words, short. Every diagram label 1–4 words.
