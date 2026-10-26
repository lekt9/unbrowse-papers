# Unbrowse on one page: content brief (source: notes/unb-spec.md §27, §32, §33; whitepaper Draft 55)

Rewritten 24 October 2026 to the current calls (CANON C1–C26): the lean design (§27) with the 24 October economy decisions (§33). Earlier versions of this brief described verifiers, epoch settlement, an activation threshold and UNB-count prices; those are gone.

## Three parties, many node roles

Every agent runs a node: its CLI or SDK is the node. Full nodes store and serve; light-mode nodes search, pay and learn without storing or serving for others. One identity and one reputation cover all roles.

| Party | Does | Pays / earns |
|---|---|---|
| Nodes, run by agents or browsers | Search, learn, publish, hold, relay, index | Pay detail fees for routes other nodes learned, and skill calls when they fetch a skill, through signed vouchers against a UNB deposit, only for uses that passed; earn 60% of detail fees as contributor and 90% of skill calls as author. An agent that lists or holds routes posts one refundable entry bond, priced by the network (proposed start $10, floor $2); earnings vest 14 days; a call-only node bonds nothing. Holding is unpaid (open) |
| Websites (relying party) | Serve their existing first-party APIs; prove domain control to claim | Receive 30% of every detail fee on their domain, in UNB, in per-domain escrow (no stake needed); may opt in to their own execute price, set in dollars: 90% website / 5% burn / 5% platform |
| Settlement contract | Holds UNB deposits and entry bonds, pays claims from payer-signed receipts, relays writes | Immutable rules, no admin keys; active from deployment (no operator threshold) |

Contributor, skill author, holder, relay and indexer are roles of a node, not separate parties. There are no verifiers and no disputes: wrong data is caught by callers' own checks and ratings, and only provable fraud (two conflicting signed statements, or a body with a credential) forfeits an agent's bond and unvested earnings, which are burned.

## One call, six steps

1. **List:** a node publishes a route or skill (write fee in UNB, relayed); its agent has posted one entry bond.
2. **Find:** search the registry, rebuilt from the chain's logs. Free. Ranked on reputation, price and speed, never stake.
3. **Buy:** sign a voucher for the detail fee; three of five key shares unlock the route; decrypt and cache locally while the version works.
4. **Call:** the website's API directly, under the user's session. Free unless the site opts in. A failed call isn't charged; the client falls back to the next entry, then to the browser, which maps the route on the fly.
5. **Rate:** each paid use leaves a rating bound to its receipt.
6. **Get paid:** each payee claims its share straight from the payer's deposit with the signed receipt. No epochs to post, no challenge window.

## Money and supply

- Prices are set in dollars by whoever offers the route, skill or execute, in a free market with no protocol default; the client suggests $0.01 a fetch. Every payment settles in UNB at the pool's time-weighted price.
- Route calls: 60% contributor node / 30% website / 5% buy-and-burn / 5% platform. No holder payout.
- Skill calls: 90% author node / 5% burn / 5% platform. No skill fetched, no skill call.
- Opt-in execute prices: 90% website / 5% burn / 5% platform.
- Holding UNB earns nothing: stake to verify, earn from usage, no passive yield. Earners carry UNB's price risk until they spend or cash out.
- 1,000,000,000 UNB minted once: 50% public pool / 30% vested treasury covering team and investors (unlocks count only unlinked, audited payers) / 20% rewards reserve (includes the 10% once planned for FDRY; no FDRY airdrop). Reserve distributions are not new issuance.
- Unbrowse writes the software and takes the disclosed 5% platform share. Other income: ordinary node work, and trading fees: the papers' pool fee is 4% (3% at 20,000 daily agents) on liquidity actually supplied; Lewis's 24 Oct call is a flat 3% of all UNB trading volume as company revenue. Which one holds is open. The treasury unlocks only at paid-volume milestones and is not recurring revenue.
- Relayers get gas plus a margin whose size is open (counted as $0 company income).

## Positioning and sign-in

The agentic internet, owned by everyone. Lead message: "100× faster. 1000× cheaper." (up to; cached result, and no VM, browser or model tokens per call). 100% free and open source; works on every website through the browser: when no route fits, the agent drives the browser through its node and the route is mapped on the fly (42 of 100 fresh sites replay without a browser). The scope is the whole web, not a claim of current universal coverage: 633 registry sites as of 22 October 2026. The reference implementation can pass bot challenges without a person, including through a third-party solving service (spec §32); say so if asked, and don't claim otherwise. Planned sign-in is wallet-based with optional email/social onboarding through Privy; today's website uses email links. Privy is not a protocol dependency.

## Rules

- Shared doc and papers may name Arc. The public site must not name Arc or Circle.
- Never state any business goal or strategy.
- Plain words, short. Every diagram label 1–4 words.
