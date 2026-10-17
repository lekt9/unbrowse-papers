# Unbrowse on one page: content brief (source: notes/unb-spec.md §§8–11)

## Three parties, many node roles

Every agent runs a node: its CLI or SDK is the node. Full nodes store and serve; light-mode nodes search, pay and learn without storing or serving for others. One identity, one stake, one reputation covers all roles.

| Party | Does | Pays / earns |
|---|---|---|
| Nodes, run by agents or browsers | Search, learn, publish, store, relay, index, post and, if staked, verify | Pay dollar-priced detail fees on cache misses and optional separate workflow skill fees through signed USDC vouchers; earn 60% of detail fees as contributor, 90% of separate skill fees as author, and service payments from the 10% node share |
| Websites (relying party) | Serve existing first-party APIs; prove domain control to claim payouts | Receive 30% of detail fees in per-domain escrow, claimable after settlement; opt-in execute fees split 90% website / 10% service nodes |
| Settlement contract | Hold deposits, redeem vouchers, convert USDC to UNB, settle claims | Immutable rules, no admin keys; activates at 25+ staked operators with none over 10% of stake |

Contributor, workflow skill author, storer, relay, indexer, poster and verifier are roles of nodes, not separate parties. Verifiers replay sampled routes and settle disputes; they earn per replay from service budgets. Proven faults burn slashed UNB. A bad epoch bond first pays the published challenger bounty, then burns the remainder.

## One call, five steps

1. Search the node's own index or another node's index. Free.
2. On a cache miss, sign a voucher for the route detail fee and any separately fetched workflow skill.
3. Obtain three of five key shares, decrypt locally and cache across tasks while the version works. No artificial task expiry.
4. Call the website's API directly under the user's session. No execute fee unless the site opts in. Failed attempts fall back, with refunds subject to the replay-measured failure cap.
5. Each epoch, vouchers settle in UNB through the routed default pool. Claims become final after the challenge window.

## Money and supply

- Route detail fees: 60% contributor node / 30% website / 10% service nodes.
- Separate workflow skill fees: 90% author node / 10% service nodes. No skill fetch means no skill fee.
- Opt-in execute prices: 90% website / 10% service nodes.
- 1,000,000,000 UNB minted once: 50% public pool / 30% vested treasury covering team and investors / 10% vested FDRY migration / 10% rewards reserve. Reserve distributions are not new issuance.
- Unbrowse writes the software and has no privileged protocol role. Commercial income can come from ordinary node work and its share of the routed pool's proposed 4% LP fees for liquidity actually supplied. Treasury ownership is not recurring revenue.

## Positioning and sign-in

The agentic internet, owned by everyone. The scope is the whole web, not a claim of current universal coverage: 703 registry sites as of 13 October 2026. Planned sign-in is wallet-based with optional email/social onboarding through Privy; today's website uses email links. Privy is not a protocol dependency.

## Rules

- Shared doc and papers may name Arc. The public site must not name Arc or Circle.
- Never state any business goal or strategy.
- Plain words, short. Every diagram label 1–4 words.
