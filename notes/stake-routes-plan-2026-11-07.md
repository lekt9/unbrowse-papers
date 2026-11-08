<!--
Lewis chose this design on 7 Nov 2026 (core PR #497, docs/STAKE-ROUTES.md); it waits on steefpls. It reverses the credit (R2.18, R6.25) and the route token (spec §96,
papers PR #95), so steefpls was asked once, in core PR #497's description. Modelled as V30
(calc/royalty.py mode "stake", calc/questions/royalty.py, calc/ECONOMY.md §16), servers' bonds as V31 (§17, withdrawn),
the plan as corrected with pledges as V32 (§18), bounties posted on a miss and listers' default stake as V33 (§19),
UNB's fixed supply and the unbond wait as V34 (§20). Sellable positions (rule 9) added the same day; core docs
§9 lists the build phases, and phase 1 of the contracts is a draft core PR.
Numbers in brackets are proposals.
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
2. **Each pledge pays out when its own pledger uses the route.** When a pledger's own paid line on a route for the
   site passes, its part is released: the builder's share as stake on that route, the pledger's rest as stake in its
   own name. A count of [25] payers was dropped on 8 Nov: the builder sets its own price, down to $0.000001, so 25
   fresh wallets paying dust would release the whole bounty. *(contract)*
3. **Builders earn as their routes' first stakers.** The builder's part stays bonded on the route it built, and that
   bond earns the route pool like any stake. A builder keeps earning while the route is used and passes, and unstakes
   when it wants out. *(contract)*

   **Stake is cheaper the earlier it comes on a route.** Every stake, bought or earned, weighs more the less the route
   has been used when it's staked, and the weight is fixed then ([spec §94: up to 4x, halving every 500 USDC of the
   route's paid use]; today only earned stake has one, §93). Lewis, 7 Nov 2026: "it should be when its earlier its
   chepaer for just htat route so people are incentivised to buy earlier". Stake counts only once its owner has checked
   the route (§73), so spreading stake over new routes to collect weight costs a paid fetch on each. *(contract)*

   By default a lister's node also buys UNB with [1%] of its balance and stakes it on each route it lists, so every
   lister owns some of what it lists. A lister can turn it off and rely on bounties. Lewis, 7 Nov 2026: "a default self
   purchase of 1% of balance for whatever the lister lists so they own some by default, but they dont have to".
   *(client default; the stake itself is contract)*
4. **A better route replaces a broken one.** Lewis, 8 Nov 2026: "theres no repairing - no such thing. just another
   person route that doest he same thing but better". A route that stops passing loses its calls to routes that pass.
   Nodes that miss on its site pledge to the site's bounty again (rule 5), whoever lists a better route takes it, and
   stakers unstake from the old route and stake on the new one. Each listing keeps its own pool. There's no repair
   slice, repair bounty or break report. Miss pledges are the bounties' lasting source once Unbrowse's 8% runs down.
   *(contract for the bounty; client default for the pledge)*
5. **A bounty is posted where a route is missing.** When a node needs a site that has no route, its browser walks the
   page (about $0.126 of model compute). By default the node pledges [10%] of that cost, in UNB, to that site's bounty
   each time, so the money lands on the sites agents actually hit (spec §80: a bounty names its site). The part not
   paid to the builder stays staked on the route in the pledgers' name, so a pledge earns the route's pool once it's
   built. Unbrowse's 8% keeps being posted at its own pace and doesn't match pledges: in V32, matching only changed
   when the 8% was spent. Lewis, 7 Nov 2026: "arent bounties intentional if they need to get a route that doesnt
   exist". *(client default for the pledge; contract for the bounty)*

   A node gains by pledging because it keeps paying $0.126 a call until someone builds the route, and its pledge comes
   back as stake. It gains more if others pay, so it pledges less than the route is worth to it: [10%] is a guess at
   that, and V33 sweeps 2-25%.
6. **A route's price is its own use.** Every route shows four numbers, all from sums the contract already keeps:
   - **demand:** fees paid per epoch;
   - **yield:** pool income per staked UNB;
   - **backing:** staked UNB over a month of fees;
   - **pass rate** (R5.17).

   Stakers chase yield, payers prefer backing and their own results, and stakers unstake from a route they expect to die. When a
   route starts breaking, its users stop paying and unstake, and stake falls before pass rate does. *(client, reading
   contract sums)*
7. **Anyone serves, with no bond.** An entry is named by its body's hash (R2.4), and a client checks every body it's
   served against that hash and drops a server whose body doesn't match (R7.19, R7.20). So a server can hand out a
   recipe but can't change it, and needs no bond. Any node that has paid for a recipe can seed it. Fees go to the
   route's pool whoever serves it, and the server of a passed line takes the 5% serving fee, so copying a route earns
   only that fee. *(client)*

8. **No fraud proofs, no bond, no withholding, no skills.** Lewis, 8 Nov 2026: "none of these matter". With no
   credit a lister earns nothing from its entries, so equivocating gains it nothing; a payer gets the recipe the
   listing names (R2.4) and doesn't pay for one that fails; routes rank by pass rate, not stake. The fraud court,
   backing forfeits, the juror vote and marks go. The bond existed only to be forfeited and withholding only filled
   it, so claims are paid whole in USDC. Unstaking takes 1 epoch (Lewis's number; 30 today). The early weight is set
   at a stake's first check, and income earned while no stake counts goes to the route's bounty. *(contract)*

9. **Stake you buy can be a position you sell.** New UNB staked on a route can be held as an NFT (ERC-721) with its
   own wallet, which is the staker of record. Whoever holds it collects its share of the route's fees in USDC, and
   fees not yet collected go with it when sold, as in Uniswap v3. Its value is its backing plus the fees it will earn:
   later stake gets its own, lower early weight and backs nobody else's redemption. A position takes only new UNB: bounty
   stake and the lister's default stake stay with their wallets. A position is stake under every other rule: it counts
   once checked and takes 1 epoch to withdraw, and nothing can forfeit it. Lewis, 7 Nov 2026: "yeah so should od an LP token with fees", then "okay
   lets do that version". *(contract)*

**Why a peer follows these rules.** Rules 1 to 5, 8 and 9 are contract rules, so no client chooses where the money goes.
Under 6 and 7, a client that ignores the numbers picks worse routes and pays more.

**Mixed versions.** Settlement is immutable (core #94). The plan ships as a new deployment that peers move to by choice.
On the current deployment, the entry share keeps paying the credited contributor.

## What the model says (V33)

Ten years, 200 draws in which traction takes off, own-bond fraud everywhere, a junk share of bountied builds drawn from
0-30%, anyone serving with no bond, and no bait and switch: every payer gets the same hash-checked bytes (R7.19), so an
author can't send good recipes to checkers and bad ones to everyone else. Medians:

| | Covered, month 24 | Month 60 | Month 120 | Builders' take vs today | Builders, month 120 | Pledgers' return | UNB, month 120 |
|---|---|---|---|---|---|---|---|
| Today + bounties | 37.8% | 55.2% | 81.5% | 1.14x | 68,400 | | $12.55 |
| Route token, callers buy 10% | 38.5% | 56.5% | 83.9% | 1.20x | 73,350 | | $13.28 |
| The plan, no pledges | 43.4% | 63.6% | 82.1% | 0.60x | 50,987 | | $20.20 |
| **The plan, a miss pledges 10%** | **43.6%** | **64.2%** | **84.2%** | **1.40x** | **81,738** | 111% | $26.10 |
| The plan, a miss pledges 25% | 43.9% | 64.7% | 86.6% | 1.87x | 88,505 | 79% | $27.96 |
| The plan, a miss pledges 10%, no 8% | 39.5% | 56.7% | 83.9% | 1.04x | 74,776 | 116% | $23.61 |
| Route token, a miss pledges 10% | 39.9% | 57.5% | 84.7% | 1.43x | 78,439 | 96% | $17.43 |
| The plan, misses 10%, listers stake 1% | 43.8% | 64.5% | 84.5% | 0.72x | 85,122 | 122% | $27.13 |

- **Bounties posted on a miss are the strongest lever modelled.** At 10% of the browse cost, nodes pledge $609M over
  ten years. Coverage at month 120 rises from 82.1% to 84.2%, and builders' take from 0.60x of today's to 1.40x. About
  82k builders remain against 51k. Pledgers make 111%, because their stake stays on the routes they asked for.
- **They pay builders more than today's credit does,** with no credit: 1.40x of today's model, against 1.14x for today's
  design with bounties.
- **They help late, not early.** Misses follow agents, so only $1M is pledged by month 24. Early coverage still comes
  from Unbrowse's 8%: without it, month 60 falls from 64.2% to 56.7%.
- **They work on every design.** With the same pledges, the route token reaches 84.7% at month 120, ahead of the plan's
  84.2%. The plan stays 6.7 points ahead at month 60.
- **Listers' default stake of 1% changes little.** On a $100 balance it costs about $1 a listing and $240M in all,
  mostly agents' easy listings. Coverage moves 0.1 point. Listers' take is 1.40x today's at the month-120 price but
  0.36x if they all sold at once, so its gain is UNB's rise, not route income: long-tail routes earn little. (It is
  the 0.72x in the last row, at sale value.)

From V32 and V30:

- **The plan covers much more, sooner:** 8.4 points ahead of today's design at month 60, and 7.1 ahead of the token.
  All route income goes to stake, so UNB rises and Unbrowse's 8% pays for more builds.
- **Without pledges, builders earn 0.60x of today's.** The credit paid for every route, including the easy ones agents
  learn for free.
- **Matching pledges from the 8% adds nothing.** The same pledges unmatched cover the same 82.5%. The 8% is all
  posted within ten years either way, so matching changes only when it's posted. Posting the 8% only as matches is
  worse: 93% of it is still unspent at month 120, and coverage at month 60 falls to 55.6%.
- **The repair slice adds nothing once misses pledge.** V30 found that cutting it from 50% to 10% left the plan 3.7
  points behind today's design by year ten, but V30 had no miss pledges. Rerun under V37's corrections (200 draws,
  $0.01, market 300M), the plan covers 80.8% at month 60 and 92.1% at month 120 with no slice, against 80.7% and
  92.0% with 50%, and UNB at month 120 is $220.48 against $126.55, because stakers keep all of the pool. At today's
  traction it covers 53.0% and 75.4% without the slice, against 51.3% and 75.9% with it. A broken route's site is a
  miss again, and its pledges pay for the route that replaces it. Lewis dropped repairs on 8 Nov.
- **Escrow stops $15.7M going to junk builds** (V30, with the 25-payer count). Per-pledger release isn't modelled yet.
- **Bait and switch was a model artefact.** V30 assumed an author could gain about 6 months of fees by sending different
  recipes to checkers and to payers. R7.19 rules that out, and dropping it adds 1.9 points to the plan at month 120 (1.2
  to today's design, 2.2 to the token).
- **The security number** (the author's own bond over a month of fees) was 1.1 at month 120 in V30. Without credit or
  bait and switch, an author has little to gain by signing two versions of a recipe. The client's detector (§73.7)
  catches leaked credentials before a recipe is listed.

### A fixed supply of UNB (V34)

No UNB is minted after launch (§7), so the stake everyone can put on routes is fixed in units. Lewis, 7 Nov 2026:
"limited supply of unb implies limited reputation and only so much everyone in total can allocate to the different
routes of the intrnet".

- **Each UNB backs one route at a time,** so stake on a route is a real signal: it costs the staker the yield it could
  earn elsewhere. Pass rate, the other half of a route's reputation, isn't scarce, since every call adds to it, and it
  alone ranks routes.
- **The cap doesn't bind in ten years.** The plan with misses pledging 10% stakes 40.0% of the supply at month 120
  (49.8% in the busiest tenth of draws). Comparable networks stake 24-68%.
- **The fixed supply shows up as price.** Stake is worth $10.6B at month 120, 94 months of fees. Stakers buy UNB until its
  yield falls to what they accept, so route income sets the dollar backing on all routes, and the supply only sets how
  it's divided. Long-tail routes draw little stake, which is enough: backing is read against each route's own fees.
- **A long wait locks scarce stake on dead routes.** Its idle stake costs little: 30 days instead of 3 lowers UNB by
  2.3% and moves no coverage. If stakers price the risk of being locked in while they want out of UNB (an assumption),
  it costs more: UNB is $22.55 at 3 days, $18.19 at 30 and $16.17 at 90, and builders take 0.94x, 0.87x and 0.83x.
- **What the wait buys is small.** With a fraud worth a month of fees and proofs in a week on average, a 3-day wait lets
  cheaters unstake $281k of bonds ahead of their proofs over ten years, against $2k at 30 days. With proofs in a day, a
  3-day wait lets $7k out.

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
| Junk build: pass once, take the bounty | nothing gained | Each pledge releases only on its own pledger's passed call. |
| Fund your own bounty and claim it | 10% (burn and platform) | It loses money. |
| Sign two versions of one route | no gain: the lister earns nothing from entries | Payers' own checks. |
| Sell a position on a route you know is dying | the buyer loses its future fees | Buyers call the route first and read its numbers. |
| List a recipe carrying a credential | refused before listing; fetchers never run or pay for it | Secrets are vault inputs, and the node refuses unsourced credentials. |
| Copy a route, relist it, dispute its credit | no gain | Nobody owns a route's income. |
| Serve a changed recipe | no gain | The client checks the body against its hash and drops the server (R7.19, R7.20). |

## Open

- **Positions aren't modelled.** V38 is to run the plan with and without them: whether selling stake removes the price
  UNB loses to the unbond lock (V34), and whether holders who never call their routes cost coverage. A sellable share
  of fees also sharpens the securities question.
- Pledging to a site you then build
  yourself is the "fund your own bounty" row of the attack table: it loses the 10% burn and platform share.
- **The pledge default** ([10%] of the browse cost per miss) is a client default, so it's Lewis's call. Nobody has
  measured what nodes would pledge; V33 sweeps 2-25%.
- **With pledges, the plan and the token are close at year ten** (84.2% against 84.7%, builders 1.40x against 1.43x).
  The plan wins the first five years by about 7 points. Which matters more is Lewis's call.
- **Builders' pay** is no longer the plan's weak spot once misses pledge. Without pledges it's 0.60x.
- **The unbond wait is a lock** (a token number), so its length is Lewis's call. V34: 3 days instead of 30 lifts UNB by
  up to 24% if stakers price the lock, and costs $281k of escaped bonds over ten years if proofs take a week. How fast
  proofs land isn't measured.
- **Counsel:** stake that earns route income still needs the securities question answered, though the plan has no
  units.
