# UNB (whitepaper Draft 22, economy Draft 11, spec Draft 17, plus pool integration): economy review

15 October 2026. Checks from the token-economy-design skill (C1–C15).

## Verdict

The core holds: value comes from paid, verified calls; nothing is minted; wash trading loses money; stake never buys ranking. Three things are missing. Callers still have to hold UNB. Websites and the network are paid in a token they will sell at once. And verifier security is priced in UNB, so it collapses when the price does. The most important fix: **callers pay in dollars, and only bonded roles (contributors, skill authors) are paid in UNB, through one guarded batch swap per epoch.**

## The economy on one page (proposed)

**Units.**
- USDC at the edge: caller credits, website escrow, the network's share, execution fees, index fees.
- UNB inside: contributor and skill payouts, the vesting bond, verifier stake, dispute and skill bonds.
- No oracle. Prices are in dollars, and the swap sets the rate.

**Flows.**
- A caller deposits USDC credits and signs vouchers, priced in dollars.
- At the end of each epoch, each wallet's earnings and spending are netted (net metering).
- The settlement contract then makes one batched, TWAP-guarded swap of USDC to UNB, covering the 60% that pays bonded roles: 55% to the contributor and 5% to the skill author. This UNB vests.
- 30% goes to the website's escrow and 10% to the network share, both in USDC.
- Vested UNB can be held, spent on the wallet's own calls, staked to verify, or auto-sold at settlement (opt-in).

**Participants.**

| Participant | What the network needs | Paid |
| --- | --- | --- |
| Callers | Payment | They pay in USDC |
| Contributors | Mapping and repair | 55%, in vesting UNB |
| Skill authors | Skills | 5%, in vesting UNB |
| Websites | Tolerance and data | 30%, in USDC escrow |
| Verifiers | Replays | Per replay, from the network share; staked in UNB |
| Operator | Storage, audits, council | The network share's remainder |
| Liquidity provider | Liquidity | 3% fee |

## Checks

| # | Check | Result | Why |
| --- | --- | --- | --- |
| C1 | Value source | ✓ | Internal APIs that are invisible to agents become callable; a call costs less than a browser, by (11) |
| C2 | Value before issuance | ✓ | Fixed supply; nothing is minted after launch |
| C3 | Units inside | ✓ with fix | Today: UNB plus a TWAP oracle for dollar prices. With USDC-in, the oracle disappears: one unit inside, conversion at the edge |
| C4 | Paid, verified use | ✓ | Earnings only on paid calls that pass; ranking rests on verdicts and replays |
| C5 | Wash bound | ✓ | A self-dealer on a real site gets back 0.57 per 1 paid; on its own domain, 0.87. **Founder** washing its own domain (route + skill + escrow + operator remainder + LP fees): **0.95**. Below 1, but fake usage metrics are cheap for the founder |
| C6 | Sybil and collusion | ? | Panels drawn by stake defeat splitting. Open: key release to panels, private inputs, no-show, per-verifier route cap. Phase 1 trusts Unbrowse plus the council: acceptable if disclosed |
| C7 | Price falls 80% | ✗ partly | Callers: stable, prices in dollars ✓. Contributors: the 25% paid at once is stable; the 75% vesting loses up to 80%. **Verifier stake falls 80%**, so capturing a third of panels costs 80% less ✗ |
| C8 | Why hold | ✓ with fix | Locks that scale with use: unvested contributor UNB (≈ $62k per $100k of monthly call volume) and verifier stake, whose income scales with replays. Pass-through spending creates no lasting demand, so stop forcing websites and the network through the token |
| C9 | Upkeep | ✓ | Repair weighted above mapping; replays funded from the network share; clawback to repairers |
| C10 | Cold start | ✓ | The launch prices a route stream from day one; the founder's 703 routes seed demand; Unbrowse verifies in Phase 1 |
| C11 | Insider capture | ✗ | The founder earns from routes, the operator remainder **and** 3% LP fees. With a swap every epoch, the LP fee becomes a per-call founder take that grows with usage. Disclose it, and cut the fee on settlement swaps |
| C12 | Legibility | ✓ | Route identity, first claim, repair transfer, ERC-8004 records |
| C13 | Regulatory | ? | Launchpad sale; the network share is not paid to holders ✓. **New:** the protocol converting customers' USDC into UNB may be a digital payment token service in Singapore. Counsel must answer: non-custodial contract swap versus licensed service |
| C14 | Customer friction | ✗ now, ✓ with fix | Today callers deposit UNB. USDC-in removes it |
| C15 | Three rules | ✓ | (1) Fixed supply, launched on a launchpad. (2) A call's dollar price pays its people: 55 / 30 / 5 / 10, bonded roles in UNB. (3) The first to map a route owns it while it works. Plus: stake to verify |

## Numbers

No issuance, so no supply simulation. By hand:

- **Wash.** Recovered per 1 paid: 0.57 on a real site; 0.87 on own domain; 0.95 for the founder on its own domain.
- **Lock.** Unvested UNB ≈ 0.55 × 0.75 × 1.5 months × monthly volume ≈ 0.62 × monthly volume.
- **Crash (−80%).** Caller prices unchanged. A contributor's dollar take on a call: the 25% paid at once is unchanged; the vesting 75% is worth 20%. Verifier security budget: −80%.

## Fix first

1. **USDC-in, UNB only for bonded roles** (C14, C3, C8).
   - Callers, websites, the network, index nodes and hosted clients deal in USDC.
   - The epoch swap buys UNB only for the 60% that vests.
   - Net metering per wallet before the swap; opt-in auto-sell of vested UNB at settlement.
   - The swap is TWAP-limited, with a per-epoch cap; the unswapped remainder carries to the next epoch.
2. **Security gate in dollars** (C7, C6).
   - Verification opens to contributors only while total verifier stake is worth more than k × the monthly value of payouts it guards.
   - Minimum verifier stake and slashes are set in dollars.
   - When the gate fails, Unbrowse plus the council verify, and the network share pays for it.
3. **Founder take** (C11, C5).
   - Settlement swaps use a lower fee tier (≤ 1%), or their LP fees go to the network share.
   - Publish usage with founder- and operator-linked wallets excluded.
   - Disclose all three founder income streams.

Also write in the pending replay rules:
- free keys for drawn panels;
- routine replays on example inputs, the caller's inputs only by consent;
- a per-verifier cap on distinct routes per epoch;
- no-show: a missed replay pays nothing, and repeated misses cut the verifier's draw.

## Cut list

- **The TWAP price oracle for route prices.** Unneeded once callers pay dollars.
- **UNB-denominated website escrow.** Sites are paid in a token they will sell, and their compensation becomes price-exposed.
- **UNB-denominated index fees.** Pass-through spending.
- **"Contributor may fix its price in UNB".** A second pricing path. Dollars only.

## Open numbers and decisions

- k for the security gate.
- The fee tier on settlement swaps.
- The swap cap per epoch.
- Default route price and version fee.
- Replay rate and fee f; panel sizes; η_v.
- Unclaimed escrow.
- Whether websites may choose UNB.
- Singapore opinion: launchpad sale, the 3% fee, protocol-run conversion.
