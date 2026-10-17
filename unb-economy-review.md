# UNB closed loop: economy review

Reviewed 2026-10-14 with the `token-economy-design` skill (checks C1–C15, `scripts/loop_sim.py`).

## Verdict

The closed loop holds up better than anything we designed before it. It passes the checks that sink most token economies: no issuance ahead of paid use, one unit inside, rewards only for paid calls, fake demand loses money, and contributors' dollar income survives an 80% price crash. Pre-launch routes are Lewis's own work, ported to his own node, and earn under the same rules as anyone's (owner's decision, 2026-10-14). That is legitimate if it is disclosed and visibly on the same terms; the conditions are under Fix first.

## The economy on one page

**Units inside:** UNB only. USDC appears only at the edge, where outside buyers come in.

**Three rules:**
1. Calls burn UNB at the route's price. The default route price is reset each epoch to a dollar target.
2. For each UNB burned on a route, 0.9 is minted back: 0.6 to the route's contributor, 0.3 to the website's escrow. It vests 25% now and 75% over 90 days, with clawback if the route breaks unrepaired. The other 0.1 stays burned.
3. Buyers who pay in USDC (card, hosted client, x402) put it in a desk reserve. The desk buys UNB from holders selling vested rewards and burns it for their calls. Contributors who call spend their own UNB directly.

**Participants:**
- **Callers:** pay per call, in UNB or USDC.
- **Contributors:** map and repair routes; earn 0.6 per UNB burned on their routes.
- **Websites:** earn 0.3, claimable by DNS proof.
- **Unbrowse:** runs the checks, posts epochs and runs the first hosted client.

## Checks

| # | Check | Result | Why |
|---|---|---|---|
| C1 | Value source | ✓ (unproven) | Latent site APIs and idle home browsers become verified, callable routes. Agents pay because a route beats a browser: 3.6× faster on 94 domains, versus about $0.10–0.53 to rediscover a route. Revenue is $0 today, so the value is real in tests, not yet in the market. |
| C2 | Value before issuance | ✓ strong | Minting is 0.9 × what was burned for paid calls. Nothing is minted ahead of use, and there's no schedule to front-run. |
| C3 | Units inside | ✓ | One unit. USDC is converted only at the desk. The one dollar reference is the default-price retarget. |
| C4 | Rewards for paid use | ✓ | Rewards scale with UNB burned on a route. Unused routes earn nothing, and duplicates share an identifier. |
| C5 | Wash bound | ✓ with a caveat | An attacker who owns the route, the site claim and the paying wallet gets 0.9 back per 1 burned, losing 10% per cycle. **Caveat:** if minting uses a price the attacker can push down, they get more units per dollar; see C7. |
| C6 | Sybil and collusion | ? (accepted for Phase 1) | Splitting identities gains nothing, since pay scales with burn. Checks and epoch posting are trusted to Unbrowse in Phase 1, under a challenge window. Who decides challenges is still open. |
| C7 | 80% price crash | ✓ income, ✗ a manipulation path | Simulated: contributors' steady-state income stays at **$1,200/day at $2,000/day of demand** after an 80% crash, because rewards are minted at the current price. The cost is dilution: supply held is 5× higher (307M vs 61M units). **Risk:** minting at "the last desk price" lets a seller push the price down with one cheap sale, which inflates every reward that epoch. Use a median over several epochs. |
| C8 | Holding demand | ✓ (modest) | Holding comes from vesting and a structural shortfall: buyers bring 10% more dollars than holders have units to sell. In the simulation the reserve backlog grows about $200/day at flat demand, so the real price drifts up with use. There are no locks, so holding demand is only as strong as usage. |
| C9 | Upkeep | ✓ if added | A repair takes over a route's 0.6 stream. Clawed-back vesting should go to the repairer, which needs stating in the spec. |
| C10 | Cold start | ✗ (soft) | Vesting means contributors get only 25–60% of steady-state income for the first ~90 days ($300/day on day 1, $742/day averaged over the first 90). Early contributors carry the wait, and nothing else pays them during it except requests for indexing. |
| C11 | Insider and genesis capture | ✓ with disclosure | The 703 pre-launch sites are Lewis's own work, run from his own node as a contributor, not a company allocation. They earn only when paid for and verified, under the same vesting and clawback as anyone's, so this is earned, not premined. It stays legitimate only if it is disclosed and visibly on equal terms (see Fix first). |
| C12 | Ownership | ✓ | Each route is credited to one contributor and moves on repair. Each site's share is per domain and claimed by DNS proof. |
| C13 | Regulatory | ? | No sale, no promised returns, and every earner is a worker: all good. **Hotspot:** the desk converts customers' USDC into a token. If Unbrowse runs it or holds the funds, that's likely a digital payment token service in Singapore. The desk should be an ownerless contract, with counsel's opinion before mainnet. |
| C14 | Customer friction | ✓ | Customers pay USDC or card and never hold UNB. Credits are burned on use. |
| C15 | Three rules | ✓ | Three rules, plus the desk at the edge. |

## Numbers

`loop_sim.py --epochs 365 --demand 2000` (one-day epochs, $2,000/day of paid calls, starting price $0.001, remint 0.9 split 0.6/0.3, vesting 25% now and 75% over 90 days):

| Scenario | Contributor $/day, first epoch | Contributor $/day, epochs 0–89 avg | Contributor $/day, steady state | Supply held after a year | Reserve backlog after a year |
|---|---|---|---|---|---|
| Flat price | $300 | $742 | $1,200 | 61.4M units | $134k |
| Price −80% over 30 days | $300 | $602 | $1,200 | 307.1M units | $157k |

How to read it:
- **Steady-state income is 60% of what customers pay, in dollars, whatever the price does.**
- **The first 90 days are lean** because of vesting.
- **The growing backlog means buyers want more UNB than holders release.** In reality the price would rise to clear it.
- **These are model outputs, not forecasts.**

## Fix first

1. **Founder routes: disclosed and on equal terms (C11).** Publish at launch which routes are credited to Lewis's node. Publish each epoch the share of UNB his node earns. Apply the same vesting and clawback, so a broken founder route is re-credited to whoever repairs it. Before porting, confirm in writing with Cayden and investors that the company-funded indexing work moves to Lewis's node. The hosted client, which Unbrowse runs as a company, should still earn nothing as a contributor.
2. **Mint at a median price, not the last price (C7, C5).** Value rewards at the median desk price over the last several epochs, so one cheap sale can't inflate them.
3. **Make the desk an ownerless contract, and get the legal opinion before mainnet (C13).** Unbrowse never holds customers' USDC or decides who gets filled.

## Cut list

Already gone or should go:
- **21M cap and halvings:** supply is bounded by use instead.
- **USDC payouts inside the network and the 50/35/10/5 USDC split:** replaced by the remint.
- **Websites paid in dollars:** the site's UNB can be sold to the desk.
- **The separate buyback auction:** it becomes the desk.
- **Validator-reported price oracle**
- **Work-bonded stake and delegation in Phase 1**

Keep:
- **Vesting with clawback:** it's the bond.
- **Requests for indexing:** they pay early contributors.
- **The hosted client:** it's how outside buyers reach the desk.

## Open numbers and decisions

- **Starting unit:** 1 UNB = $0.001 of calls was assumed here.
- **Remint and split:** 0.9 total, 0.6 contributor / 0.3 site.
- **Vesting length:** 90 days is the bond, but it also causes the lean first quarter. 30–60 days would soften cold start at some cost to the bond.
- **Price window** for minting (C7 fix).
- **Unclaimed site escrow:** what eventually happens to it.
- **Who decides challenges in Phase 1.**
- **Desk mechanics as a contract,** and the Singapore legal opinion.
