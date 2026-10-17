# The UNB Economy (Draft 3, launchpad version): economy review

Reviewed 2026-10-14 with the `token-economy-design` skill (checks C1–C15). It replaces the earlier review of the mint-and-burn loop (`unb-economy-review.md`).

## Verdict

The economy is clean: one unit inside, three rules, no minting after launch, no burn, nobody paid except for calls agents paid for, and a verification design that keeps self-written descriptions honest. It has three weaknesses, all fixable without adding machinery:
- **Contributors' dollar income moves with UNB's price.** Route prices are in UNB.
- **Phase 2 validation has no funding source yet.**
- **The launch itself is the legal and legitimacy risk.**

The most important fix is to quote default route prices in dollars, so a price crash doesn't wipe out contributor income.

## The economy on one page

**Units inside:** UNB only. USDC appears at the edge: the launchpad pool, the hosted client's x402 door, the requests-for-indexing budgets.

**Rules:**
1. UNB launches on a launchpad on Arc with a fixed supply. It's never minted again. The pool takes 3% of every trade, paid to the liquidity provider (Lewis).
2. A call transfers its route price in UNB: ⅔ to the contributor (vesting 25% now and 75% over 90 days, with clawback) and ⅓ to the website's escrow.
3. The first to map a route owns it while maintained. A route is identified by its endpoint and response shape. Repair moves the stream.

**Verification:**
- **Caller's signed mechanical check:** decides payment.
- **Caller's agent's verdict:** decides ranking.
- **Replays:** decide clawbacks and disputes, and how much each caller's verdicts weigh.

**Participants:**
- **Callers:** buy UNB, or pay USDC through the hosted client.
- **Contributors:** earn ⅔ of every call on routes they own.
- **Websites:** earn ⅓, in escrow.
- **Liquidity provider (Lewis):** 3% of trades.
- **Hosted-client operators:** an execution fee.
- **Unbrowse (company):** runs replays, epochs and the first hosted client in Phase 1.

## Checks

| # | Check | Result | Why |
|---|---|---|---|
| C1 | Value source | ✓ (unproven) | Latent site APIs and idle home browsers become verified, callable routes. Agents pay because a route beats a browser: 3.6× faster on 94 domains, versus roughly $0.10–0.53 to rediscover a route. Revenue is $0 today. |
| C2 | Value before issuance | ✗ (accepted) | The whole supply exists at launch, before any paid use, and its first price is set by buyers betting on future use. No allocation and no presale keep it fair, but not ahead-of-value-free. This was the owner's choice, made to give mining a reason from day one. The paper says so plainly ("the launch gives that value a price; it does not create it"). |
| C3 | Units inside | ✓ | One unit. Dollars convert only at the edge. |
| C4 | Rewards for paid use | ✓ | The only income is ⅔ and ⅓ of paid calls that passed the caller's own check. No coverage, novelty or volume rewards. |
| C5 | Wash bound | ✓ | Faking calls on your own route moves your own tokens. On any real website, ⅓ of each faked call goes to that site's escrow, so faking costs 0.33 UNB per 1 UNB. The only thing fakes could buy is reputation, and verdicts are weighted by agreement with replays. |
| C6 | Sybil and collusion | ? (accepted for Phase 1) | Splitting identities earns nothing. Replays, disputes and epoch posting are trusted to Unbrowse in Phase 1 under a challenge window. Who decides challenges is still open. |
| C7 | 80% price crash | **✗** | Route prices are quoted in UNB. If UNB falls 80% and call volume holds, contributors' dollar income falls from **$1,333/day to $267/day** (at $2,000/day of calls). That's below many contributors' costs, so routes go unmaintained, which lowers quality and demand. The rest of the system survives a crash: there's no peg and no mint, so no Terra-style spiral. |
| C8 | Holding demand | ✓ (modest) | Vesting locks earnings. At $2,000/day of calls, about **$45,000 of UNB** is locked in vesting on average, and that scales with use. Beyond that, demand is spend-and-gone plus speculation. Expect UNB's price to be mostly expectation in the early months. |
| C9 | Upkeep | ✓ maintenance, **✗ validation** | Repairs take over a route's stream plus the clawed-back earnings, so upkeep pays. But replays have no funding source after Phase 1. The whitepaper defers "a validation share of each call" without saying where it comes from. With ⅔ + ⅓ = 1, it has to come out of one of those shares. |
| C10 | Cold start | ✓ | A market price from day one gives route claims value before usage (the owner's reason for the launchpad). Requests for indexing pay early work in USDC or UNB. Lewis's 703 routes give callers something to buy on day one. |
| C11 | Insider and genesis capture | ? (disclosed) | Lewis earns three ways: owner of 703 pre-launch routes, liquidity provider at 3% of every trade, and (through Unbrowse) the hosted client's execution fee. Each is legitimate if disclosed. Together they make the founder the largest earner by a wide margin early on. Disclose all three at launch, plus any founder purchase. |
| C12 | Ownership | ✓ | Route identity is endpoint plus response shape, so parameter variants can't be farmed. Site shares are per domain and claimed by DNS proof. |
| C13 | Regulatory | **?** | A launchpad launch is a public token sale. The 3% fee to a founder-owned liquidity position is income from trading volume, which counsel will look at. The token is described by its use, and there's no yield, no buyback-to-holders and no presale, all of which helps. A Singapore opinion is needed before launch, not after. |
| C14 | Customer friction | ✓ | Client users deposit UNB credits. Agents without the client pay USDC through the hosted client and never hold UNB. Suggest an in-app card or USDC checkout that buys credits for client users too. |
| C15 | Three rules | ✓ | Three rules plus three checks. Nothing in it can't name the failure it prevents. |

## Numbers

At $2,000/day of paid calls (illustrative):

| | Contributors | Websites |
|---|---|---|
| Income per day | $1,333 | $667 |
| After an 80% UNB crash, prices fixed in UNB | $267 | $133 |
| After an 80% UNB crash, default prices quoted in dollars | $1,333 | $667 |

Average UNB locked in vesting: about $45,000 at the entry price. With prices quoted in dollars, a crash still costs contributors 80% of their vesting balance (about $36,000 of that $45,000), but not their ongoing income.

No simulation was run. There's no issuance or burn to model, and the flows are linear in call volume.

## Fix first

1. **Quote default route prices in dollars (C7).** Convert them to UNB at a time-weighted pool price over several epochs, so one trade can't move them. Contributors can still set their own prices in UNB. This keeps contributor income and customer costs stable through a crash, the property burn-and-mint designs rely on.
2. **Name the validation share now (C9).** For example, ⅔ / ⅓ becomes 60% / 30% / 10% when validators open. Or fund replays from a part of the 3% pool fee. Without it, verification stays dependent on Unbrowse paying for it.
3. **Launch hygiene (C11, C13).**
   - Disclose all three founder income streams and any founder purchase.
   - No coordinated buying or paid volume.
   - Get the Singapore opinion before launch.

## Cut list

Nothing new to cut. Already cut, and staying cut:
- The 21M cap and halvings
- Issuance and the burn
- The buyback auction
- The price oracle (fix 1 needs only a time-weighted pool price, not an oracle)
- USDC payouts inside the network
- Work-bonded stake and delegation

## Open numbers and decisions

- **Default route prices:** in dollars (recommended) or in UNB.
- **The validation share,** and when it starts.
- **Vesting length:** 90 days.
- **Dispute bond size and challenge window.**
- **Who decides challenges in Phase 1.**
- **Which launchpad** (Argus on Arc?), and its fee split and bot protection.
- **Founder disclosures at launch.**
