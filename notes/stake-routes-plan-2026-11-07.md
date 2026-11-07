<!--
PROPOSAL for Lewis, 7 Nov 2026. NOT DECIDED. It would reverse the credit (R2.18, R6.25) and the route token (spec §96,
papers PR #95), so once Lewis is for it, it goes to steefpls once, in the PR description. Modelled as V30
(calc/royalty.py mode "stake", calc/questions/royalty.py, calc/ECONOMY.md §16), servers' bonds as V31 (§17, withdrawn),
the plan as corrected with pledges as V32 (§18). Numbers in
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
5. **Demand is money pledged.** Anyone can add to a site's bounty, and the part not paid to the builder stays staked on
   the route in their name. Unbrowse's 8% keeps being posted at its own pace and doesn't match pledges: in V32, matching
   only changed when the 8% was spent and added no coverage. *(contract)*
6. **A route's price is its own use.** Every route shows four numbers, all from sums the contract already keeps:
   - **demand:** fees paid per epoch;
   - **yield:** pool income per staked UNB;
   - **backing:** staked UNB over a month of fees;
   - **pass rate** (R5.17).

   Stakers chase yield, payers prefer backing and their own results, and bounties follow stake leaving a route. When a
   route starts breaking, its users stop paying and unstake, and stake falls before pass rate does. *(client, reading
   contract sums)*
7. **Anyone serves, with no bond.** An entry is named by its body's hash (R2.4), and a client checks every body it's
   served against that hash and drops a server whose body doesn't match (R7.19, R7.20). So a server can hand out a
   recipe but can't change it, and needs no bond. Any node that has paid for a recipe can seed it. Fees go to the
   route's pool whoever serves it, and the server of a passed line takes the 5% serving fee, so copying a route earns
   only that fee. *(client)*

8. **Fraud: proofs, the cheater's own bond, a fixed burn.** An equivocation or leaked-credential proof forfeits the
   cheater's own bond (papers PR #86 D3), [25%] to whoever proves it and the rest burned, so self-reporting doesn't pay.
   How big a bond to post is the market's call: payers prefer routes with more backing per dollar of fees. Unstaking
   waits [one epoch], so nobody leaves a route just before a break they know is coming. *(contract for the proof, the
   burn and the wait; client for the preference)*

**Why a peer follows these rules.** Rules 1 to 5 and 8 are contract rules, so no client chooses where the money goes.
Under 6 and 7, a client that ignores the numbers picks worse routes and pays more.

**Mixed versions.** Settlement is immutable (core #94). The plan ships as a new deployment that peers move to by choice.
On the current deployment, the entry share keeps paying the credited contributor.

## What the model says (V32, as corrected)

Ten years, 200 draws in which traction takes off, own-bond fraud everywhere, a junk share of bountied builds drawn from
0-30%, anyone serving with no bond, and no bait and switch: every payer gets the same hash-checked bytes (R7.19), so an
author can't send good recipes to checkers and bad ones to everyone else. Medians:

| | Covered, month 24 | Month 60 | Month 120 | Builders' take vs today | Builders, month 120 | UNB, month 120 |
|---|---|---|---|---|---|---|
| Today + bounties | 37.8% | 55.2% | 81.5% | 1.14x | 68,400 | $12.55 |
| Route token, callers buy 10% | 38.5% | 56.5% | **83.9%** | **1.20x** | 73,350 | $13.28 |
| **The plan** (escrow, repair 50%) | **43.4%** | **63.6%** | 82.1% | 0.60x | 50,987 | $20.20 |
| Plan, callers pledge 5% of what they pay | 43.5% | 63.8% | 82.5% | 0.68x | 54,608 | $20.85 |
| Plan, callers pledge 10% | 43.5% | 63.9% | 82.9% | 0.76x | 57,931 | $21.52 |
| Plan, 8% posted only as matches to pledges | 37.8% | 55.6% | 81.5% | 0.43x | 40,135 | $18.51 |

- **The plan covers much more, sooner:** 8.4 points ahead of today's design at month 60, and 7.1 ahead of the token.
  All route income goes to stake, so UNB rises and Unbrowse's 8% pays for more builds.
- **By year ten the token is ahead,** 83.9% against 82.1%. The plan is 0.6 points ahead of today's design.
- **Builders earn 0.60x of today's.** The credit paid for every route, including the easy ones agents learn for free.
  The plan pays only for builds and repairs, so about 51k builders remain against 68k.
- **Pledges help a little.** Callers pledging 5% of what they pay put in $67M over ten years. That adds 0.4 points at
  month 120 and lifts builders to 0.68x.
- **Matching pledges from the 8% adds nothing.** The same pledges unmatched cover the same 82.5%. The 8% is all
  posted within ten years either way, so matching changes only when it's posted. Posting the 8% only as matches is
  worse: 93% of it is still unspent at month 120, and coverage at month 60 falls to 55.6%.
- **The repair slice is what keeps the plan level late** (V30): with 10% instead of 50%, it falls 3.7 points behind
  today's design by year ten.
- **Escrow stops $15.7M going to junk builds** (V30).
- **Bait and switch was a model artefact.** V30 assumed an author could gain about 6 months of fees by sending different
  recipes to checkers and to payers. R7.19 rules that out, and dropping it adds 1.9 points to the plan at month 120 (1.2
  to today's design, 2.2 to the token).
- **The security number** (the author's own bond over a month of fees) was 1.1 at month 120 in V30. Without credit or
  bait and switch, an author has little to gain by signing two versions of a recipe. The client's detector (§73.7)
  catches leaked credentials before a recipe is listed.

### Servers' own bonds: tested and withdrawn (V31)

V31 made servers bond their own UNB to 1.5 months of the fees they serve. It lifted the security number from 1.1 to 2.2
at month 120, but it guarded against nothing real: a server can't change a recipe (R7.19), so it has nothing to cheat
with. Lewis, 7 Nov 2026: "why do they need to bond to serve? they can just copy and serve for fun to strengthen the
network". The run stays in the model (`royalty.server_bond_months`, default 0) only as a record.

The same run tested generous early bounties. Within the 8%, they don't add coverage: bigger bounties build fewer
sites, and posting faster spends UNB while it's cheapest. Early coverage is limited by builders and demand. Money from
outside the 8%, such as callers' pledges (rule 5), adds a little (V32).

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
| Serve a changed recipe | no gain | The client checks the body against its hash and drops the server (R7.19, R7.20). |

## Open

- **The repair slice is a token number** (the fee split), so its size is Lewis's call. 50% is what kept coverage level at
  year ten.
- **Not modelled yet:** fake pledges, and stakers who leave a breaking route ahead of a repair.
- **The token still wins at year ten** (83.9% against 82.1%) and pays builders twice as much. The plan wins the first
  five years. Which matters more is Lewis's call.
- **Builders' pay.** If 0.60x is too low to keep builders, raise the bounty markup (`royalty.stake_bounty_markup`, 1.5)
  rather than bring back the credit.
- **Counsel:** stake that earns route income still needs the securities question answered, though the plan has no
  units.
