<!--
PROPOSAL for Lewis, 7 Nov 2026. NOT DECIDED. It would reverse the credit (R2.18, R6.25) and the route token (spec §96,
papers PR #95), so once Lewis is for it, it goes to steefpls once, in the PR description. Modelled as V30
(calc/royalty.py mode "stake", calc/questions/royalty.py, calc/ECONOMY.md §16), servers' bonds as V31 (§17). Numbers in
brackets are proposals.
-->

# Stake routes: no credit, builders paid by bounties, routes priced by their own use

## Why

Lewis, 7 Nov 2026:

- "what if made fraud free market based too and removed credit because we have bounties already"
- "they should still make money from stkaing the routes - how about the ability to track health and demand with route
  prices"
- "investors should be verifiers ... when they use it and it works theyll just agentically buy some to become an
  investor as well that is incentivised to use and check"

Today the credit pays the first lister of an entry 70% of its contributor share for as long as anyone uses it. That
pays builders, and it creates everything there is to fight over: copies, credit corrections, relists, variants and rugs.
It also pays rent on easy routes that an agent learned with no work at all.

The plan pays for the work instead. A bounty pays for the build, and the stake that builds up on a route earns its
income. Users who find a route works stake on it, so the people with money at risk are the ones who see whether the
route works.

## The rules

1. **No credit.** The whole contributor share of a line goes to the route's pool, paid pro rata to stake on the route.
   No entry has a credited contributor, so `correctCredit`, the copy rule (R2.4), `listing.credit_final` and royalty
   units (§96) go. *(contract)*
2. **Bounties pay for builds, out of escrow.** A bounty's builder part is released only once [25] distinct paying
   identities have paid for the route (the contract counts them from claimed lines). If a build dies before that, its
   bounty stays open for the next builder. *(contract)*
3. **Builders earn as their routes' first stakers.** The builder's part stays bonded on the route it built, and that
   bond earns the route pool like any stake. If §94's early weight is adopted, it applies here. A builder keeps earning
   while the route is used and passes, and can leave by unstaking. *(contract)*
4. **Each route funds its own repairs.** [50%] of a route's pool income buys UNB into open bounties for uncovered hard
   sites, highest demand first, its own route included once it breaks. This is the bounties' lasting source once
   Unbrowse's 8% runs down. *(contract)*
5. **Demand is money pledged.** Anyone can add to a site's bounty. Unbrowse's 8% matches pledges [1:1, capped] and
   picks no targets itself. *(contract; not modelled yet)*
6. **A route's price is its own use.** Every route shows four numbers, all from sums the contract already keeps:
   - **demand:** fees paid per epoch;
   - **yield:** pool income per staked UNB;
   - **backing:** staked UNB over a month of fees;
   - **pass rate** (R5.17).

   Stakers chase yield, payers prefer backing and their own results, and bounties follow stake leaving a route. When a
   route starts breaking, its users stop paying and unstake, and stake falls before pass rate does. *(client, reading
   contract sums)*
7. **Anyone serves, on their own bond.** Fees go to the route's pool whoever serves it, so copying earns nothing.
   Payers' clients send a route's calls only to servers whose own bond covers [1.5] months of the fees they serve. A
   builder's bonded bounty part counts toward it, and otherwise the server stakes its own UNB on the route. Among
   servers that pass and hold the bond, payers pick the cheapest, so the price falls to serving cost plus the pool's
   share. *(client for the pick; contract for the bond and its forfeit)*

   Lewis, 7 Nov 2026: "they have to pay their own unless theres a bounty". A payer gains by following the rule because a
   server with more at stake has more to lose by cheating it. If the model or the testnet shows payers skipping it to
   save a fraction of a cent, the check moves into the contract: a claim from a server below the line pays nothing.
8. **Fraud: proofs, the cheater's own bond, a fixed burn.** An equivocation or leaked-credential proof forfeits the
   cheater's own bond (papers PR #86 D3), [25%] to whoever proves it and the rest burned, so self-reporting doesn't pay.
   How big a bond to post is the market's call: payers prefer routes with more backing per dollar of fees. Unstaking
   waits [one epoch], so nobody leaves a route just before a break they know is coming. *(contract for the proof, the
   burn and the wait; client for the preference)*

**Why a peer follows these rules.** Rules 1 to 5 and 8, and the bond in 7, are contract rules, so no client chooses where the money goes.
Under 6 and 7, a client that ignores the numbers picks worse routes and pays more.

**Mixed versions.** Settlement is immutable (core #94). The plan ships as a new deployment that peers move to by choice.
On the current deployment, the entry share keeps paying the credited contributor.

## What the model says (V30)

Ten years, 200 draws in which traction takes off, own-bond fraud everywhere, and a junk share of bountied builds drawn
from 0-30%. Medians:

| | Covered, month 60 | Month 120 | Builders' take vs today | Verifiers' stake | Security, month 120 | UNB, month 120 |
|---|---|---|---|---|---|---|
| Today + bounties | 53.4% | 80.3% | 1.15x | $169M | 1.8 | $11.77 |
| Route token, callers buy 10% | 54.5% | 81.7% | 1.25x | $173M | 1.8 | $12.66 |
| **The plan** (escrow, repair 50%) | **62.0%** | **80.2%** | 0.58x | $243M | 1.1 | $17.68 |
| Plan, repair 10% | 62.8% | 76.6% | 0.41x | $355M | 0.3 | $25.73 |
| Plan, no escrow | 61.4% | 79.6% | 0.48x | $241M | 0.9 | $17.65 |

- **It covers much more, sooner:** +8.6 points at month 60. All route income goes to stake, so UNB rises and Unbrowse's
  8% pays for more builds.
- **By year ten it's level, and only because of the repair slice.** With 10%, the plan falls 3.7 points behind today's
  design with bounties. With none, it falls 6.6 points behind.
- **Builders earn about half of what they do today.** The credit paid for every route, including the easy ones agents
  learn for free. The plan pays only for builds and repairs, so about 48k builders remain against 66k.
- **Security is high early and thin late:** 1.1 at month 120 against 1.8. Builders' bonds stop growing once no claims
  fill them, and verifiers' stake isn't at risk under D3.
- **Escrow stops $15.7M going to junk builds** and adds builds.

### With servers' own bonds and generous early bounties (V31)

Lewis, 7 Nov 2026: "yeah they have to pay their own unless theres a bounty. we'll be generous with early bounties".

| | Covered, month 60 | Month 120 | Builders' take vs today | Security, month 24 / 120 | Holds 1.5 from | Servers' UNB bought |
|---|---|---|---|---|---|---|
| The plan (V30) | 62.0% | 80.2% | 0.58x | 13.5 / 1.1 | never | none |
| Servers bond 1 month of fees | 62.0% | 80.1% | 0.56x | 19.9 / 1.8 | month 1 | $73M |
| **Servers bond 1.5 months** | **62.0%** | **80.1%** | 0.55x | 21.3 / **2.2** | **month 1** | $117M |
| Servers bond 3 months | 61.8% | 80.0% | 0.52x | 24.5 / 4.2 | month 1 | $272M |
| 1.5 months, early bounties 3x the size | 61.8% | 80.1% | 0.54x | 24.6 / 2.2 | month 1 | $117M |
| 1.5 months, early bounties posted 3x as fast | 61.6% | 80.0% | 0.53x | 22.2 / 2.2 | month 1 | $117M |

- **Servers' bonds fix late security:** 2.2 at month 120 against 1.1. In nine draws of ten it never falls below 1.6 after month
  12.
- **Serving pays for the bond.** Servers earn 5% of fees, so a bond of 1.5 months of fees earns 40% a year at the line,
  plus about 3% from the pool.
- **The cost is small:** 0.1 point of coverage, and builders take 0.55x against 0.58x because servers' stake shares the
  pool with theirs.
- **Generous early bounties don't add coverage, within the 8%.** Bigger bounties pay more per site and build fewer
  sites, and builders' total doesn't rise. Posting faster spends the 8% while UNB is cheapest. Early coverage is limited
  by builders and demand. Early generosity adds coverage only with money from outside the 8%, such as matched pledges
  (rule 5).

## Attacks, priced

| Attack | What it costs | What stops it |
|---|---|---|
| Fake demand: pay for your own route | 72% of every fake dollar, even as its only staker | The money is spent for real. |
| Fake backing: stake on your own bad route | 4% a year of the stake | Fake stake shows up as low yield. Payers judge by their own calls. |
| Junk build: pass once, take the bounty | nothing without escrow | Escrow: paid only after 25 distinct payers. |
| Fund your own bounty and claim it | 10% (burn and platform) | It loses money. |
| Report your own fraud | the burned share of the forfeit | The burn share stays fixed. |
| Stake, then leave before a known break | nothing without a wait | The unbond wait. |
| Copy a route, relist it, dispute its credit | no gain | Nobody owns a route's income. |
| Serve with no bond, cheat payers | the server's own bond | Payers' clients send calls only to servers bonded to [1.5] months of fees. |

## Open

- **The server bond line** ([1.5] months of fees) is a rule detail. If payers would skip it, it moves into the
  contract.
- **The repair slice is a token number** (the fee split), so its size is Lewis's call. 50% is what kept coverage level at
  year ten.
- **Not modelled yet:** pledge matching (rule 5) and fake pledges, and stakers who leave a breaking route ahead of a
  repair. Pledges are the one way left to make early bounties add coverage.
- **Builders' pay.** If 0.58x is too low to keep builders, raise the bounty markup (`royalty.stake_bounty_markup`, 1.5)
  rather than bring back the credit.
- **Counsel:** stake that earns route income still needs the securities question answered, though the plan has no
  units.
