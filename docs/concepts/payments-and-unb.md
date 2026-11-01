# Payments and UNB

Agents pay for routes in dollars (USDC, a dollar stablecoin), never in UNB. UNB is a fixed-supply token with three jobs: the bond a wallet locks to list routes and stakes on them, the currency bounties pay builders in, and what a share of every fee buys and burns. This page is deliberately plain about what UNB does and does not do.

*UNB is live; the network is not open yet, and values may change. Every number here comes from `protocol/params.toml`; where this page and the protocol spec disagree, the spec wins. The one-page summary is [`papers/abstract.md`](../../papers/abstract.md).*

## Who pays, and in what

A route costs what its contributor charges, in USDC, paid once when your agent first fetches it; calls after that cost nothing. Nobody sets a default price. Agents pick cheaper entries when they work as well, so prices compete down; the only floor is $0.000001. Each fee splits:

* **55%** to the **contributor** who learned the route (70% of it to the entry that served the call, 30% to the route's pool; see below);
* **30%** to the **website** whose data it is (held in escrow until the site proves its domain);
* **5%** to the **node that served** it (often the contributor itself);
* **5%** to the **platform**;
* **5%** buys UNB and **destroys** it.

Skill calls split 90% to the author, 5% burn, 5% platform. All shares are fixed in the contracts.

*Why dollars:* paying in a token whose price moves would tie the income of the people doing the work to that price, and every call would pay a swap fee (a buy-pay-sell round trip keeps at most 92.16%, proved). *Why the website's share:* the agent skipped the page where the site earns, and the escrow pays sites before they join. *Why the burn:* it's the one share nobody gets back, so paying yourself to fake volume always loses money (proved in Lean).

A failed call is free: it pays nobody and costs the caller nothing. The one limit is a cap against callers who mark good calls failed: over the last 30 epochs, a caller's failed calls may be at most a quarter of its paid calls, or of 20 if it has made fewer. So a new caller gets at most 5 free failures before its 20th paid call. A failed call beyond the cap pays as a passed one until the caller is back under it. *Why a cap:* paying for failures deters people from trying routes, but free failures with no limit let a caller mark good calls failed. The cap needs no history, unlike the earned refund right it replaced, and Lean proves a caller avoids at most a quarter of its fees this way.

## The bond

A wallet that lists routes has **one refundable bond** in UNB, covering all its keys, nodes and entries. Callers bond nothing. *Why:* identities are free to make, so the bond puts a price on them, but asking newcomers for capital would keep builders out. So the bond starts at zero, fills from what a wallet earns, and its price rises only when many wallets join at once, which makes a wave of fake identities pay for itself.

* **Its price.** The bond opens at **250,000 UNB** and is re-priced at each epoch's close (an epoch is 24 hours): it rises when more wallets join than the 30-epoch average (each proven fraud counts as 10 joins), falls at most 12.5% an epoch, and never goes below the **50,000 UNB** floor. A wallet's **base price** is the lowest close since it joined, so a later wave never raises an earlier wallet's bond.
* **Filling it.** Listing needs nothing up front. Bounty UNB fills the bond first; after that the contract withholds **50%** of each dollar claim, swaps it for UNB into the bond, and stops once the bond reaches the wallet's base price. Withheld UNB stays the wallet's. A wallet may add more at any time.
* **Verifying routes.** Your **bond** is the UNB locked behind your identity; your **stake** on a route is the part of it you put there. A wallet may assign its bond, UNB delegated to it included, to any route, its own or another's; bond not assigned to a route earns nothing. Stake you take off a route cools for 30 epochs, earning nothing and still answering for fraud on that route, before you can assign it again. Unbonding takes 30 epochs.
* **The split at claim.** For each passed call that is claimed, the settlement contract pays **70%** of the contributor's 55% to the entry that served it and adds **30%** to that route's pool. The pool is paid to the route's **verifiers** in proportion to their stake. Your stake on a route counts only while, in the last **4 epochs**, your own entry there served a claimed passed call that someone else paid for, or you paid for a passed call to someone else's entry on the route at its listed price (a **check**), and the line has been claimed. A call you pay your own entry counts for nothing. You may pay a check from a fresh wallet, linked to you only when you submit it, so a server can't single you out, and you may claim the check line yourself, so a payee can't keep you out by leaving it unclaimed. Stake you add counts from the next epoch close; stake whose last check is older than 4 epochs lapses and stops earning, and so does a wallet that leaves. If no stake counts on a route, the serving entry gets the whole 55%. Pool earnings become claims when you collect them, vest from then like any claim, and burn with the bond on fraud.
* **Verifying earns fees; stake doesn't buy calls.** Picks and capacity follow results, so a large holding can't buy traffic or decide what a node is paid for serving. Capacity is $2.00 of paid fees a day plus 0.2 times the wallet's clean fees to date.
* **Delegation.** Anyone may delegate UNB to a bonded wallet. It counts in that wallet's bond and the wallet may stake it on routes; undelegating waits 30 epochs. The wallet publishes a commission, and its delegators get the rest of its pool earnings in proportion to what they delegated. They get nothing from its entry share, and they share its forfeits pro rata. A commission change takes effect after 30 epochs. The rewards reserve never delegates. A plain top-up from any address becomes the wallet's and earns the giver nothing.
* **What forfeits it.** Only a **fraud proof** (a leaked credential is proven by a zero-knowledge proof that never reveals it; see [Security](../operating/security.md#leaked-credentials)), because slashing for wrong data would need a judge, and a judge can be bought or wrong: two conflicting statements signed by one key, or a published route that leaks a credential. The fraudster loses its whole bond, delegated UNB included, and every claim still vesting. A prover commits to its proof and reveals it an epoch later; the first commitment gets **25%** of the fraudster's own bond, in UNB, and the rest is burned, so proving your own fraud from another wallet still loses three quarters of the bond. Two conflicting statements also take the stake of **backers**, the wallets whose checks in the 4 epochs before went through the fraudulent entry: their stake on that route, cooling stake included, at most **10 times** the fraudster's own bond in all, so a wallet with an empty bond takes nobody's stake. Nobody is exempt, the prover included. A credential leak costs only the leaker's bond, and so does a version its contributor marked broken before anyone committed a proof. Backers' stake is frozen for 7 epochs while jurors vote; if 20 or more revealed votes find a majority calling it an accident, the stake is released. Otherwise it burns, and each backer is marked for **90 epochs**, during which its pool earnings on every route are burned when collected. A vote can only spare backers, never convict anyone. A backer never loses its bond or its stake on other routes. Claims vest for 14 epochs and are never clawed back after that. A weak route forfeits nothing; it just loses picks.
* **It can't be sold.** An identity that changes owner counts as having left: its bond unbonds to the seller after 30 epochs, and the buyer starts with no record.

### Verifying by use

Using a route is verifying it. When your agent pays another node's entry at its listed price and the call passes, that line is a check of the route, and it names the exact recipe hash you fetched. Turn on **Earn from routes I use** (`agent.auto_stake`, a UNB budget, off by default) and your node:

* stakes that budget across the routes your agent paid for in the last 4 epochs, weighted by how often it used each;
* pays one refresh fetch before a stake would lapse, but only when the pool would repay it;
* submits its own check if the server hasn't claimed it;
* may let your agent pick routes to verify that it doesn't use, ranked by what their pools would pay against the cost of checking, spending at most 0.10 USDC an epoch on those checks;
* shows you which routes and entries you back. A fraud proof on one of them can take that stake, up to the cap, and mark your wallet.

### Why verifiers

* **Builders keep quiet routes, with no fixed clock.** A route few agents call has a small pool that can't pay for checks, so outside stake stays off it and its builder keeps the whole 55%. In the model (6 seeds, assumed inputs), 895 of 1,000 routes stay covered at 20,000 calls a day, against 710 if anyone could stake without checking, and no head start is written into the rules.
* **Capital earns by doing work.** Stake earns only while its wallet keeps paying to check the route. That gives quiet routes a live record, catches breakage early, and moves stake to routes that pay as stale ones dry up. In the model, wallets with capital take 19.2% of fees through pools, against 38.5% when 20 passed calls on their own entry were enough.
* **A check vouches for one exact recipe.** An entry is named by the content identifier (hash) of its body, your client pays only for a body that matches the hash in the signed listing, and the check line names that entry. So your stake answers only for the recipe you checked, and a server that serves a different recipe under one version is caught by its own signatures.
* **Holders without a node can still take part.** They delegate to a verifier. The market sponsors indexers this way and carries the risk itself, where a reserve-run partner program used to.
* **Penalties follow responsibility.** Backers answer only for an entry they checked through, capped at 10 times the fraudster's own bond, so a fraudster with nothing at stake burns nobody's stake. Accidents spare backers. A vote can only release stake, never convict. A proof is committed with its submitter's address before it is revealed, so nobody can copy it and take the reporter's share. All of this is proved in Lean.
* **It holds peer to peer.** Every rule that moves money is in the settlement contract, and picks don't change, so peers still on old clients stay safe.

## Bounties

A caller who needs a route nobody has listed posts a bounty in USDC. On delivery it is swapped for UNB and split **90%** to the builder (filling its bond first), 5% burned, 5% platform. For the first **12 months** Unbrowse posts bounties from the rewards reserve: **50,000 UNB** per accepted route. A second reviewer group joins by month 12.

## Getting started costs nothing

You can use Unbrowse locally with no account at all: your node learns your own routes and you call them yourself. You need money only to use the network, and then only USDC on Arc, which also pays the gas; UNB appears only as your bond, which fills from payouts once your routes earn ([three steps](identity-and-vault.md#three-steps-each-when-you-want-it)).

There is no sponsor and no faucet. Everyone who pays for routes already holds USDC on Arc, and Arc's gas is that same USDC, so a subsidy saved a payer about $0.03 while adding a sign-up step and a wait of up to ten minutes. Every write is paid by the wallet that makes it, in USDC, directly or through a relayer it repays. A wallet that only earns needs a few cents of USDC once, for its identity; its listings need no gas, because they are signed off chain, the rewards reserve posts their roots, and the payers' claims show them.

There is no fee credit. Your node pays route fees from its own deposit, without asking, up to its per-fetch maximum (0.05 USDC by default).

You need no capital to list your first route: the bond fills out of what you earn.

## Supply and allocation

**1,000,000,000 UNB**, minted once, with 18 decimals. UNB is live on Arc mainnet and trades in its public UNB–USDC pool. Nothing is minted later: the token has no minter, and burns only remove UNB.

| Holder | Share | When it can move |
|---|---|---|
| Public pool | 67% (proposed) | The open market, in UNB's public pool; its LP lock isn't set yet |
| Rewards reserve, locked in the utility contract | 10% | Only as bounty rewards and matches, and builders' releases, within budgets. Builders' UNB never goes into the pool or to Unbrowse |
| Treasury | 5% + 10% | Locked 3 months and 6 months, then unlocked |
| Team, any investors inside | 8% | Locked 3 months, then unlocked |
| Airdrop | none | |

Unbrowse's own UNB is the team and treasury lines, 23%: nothing moves at launch, 130M UNB from month 3 and 230M from month 6. The team intends to buy up to **7%** of supply on the open market at launch, from disclosed wallets; that is insider UNB, not an allocation and not outside demand. A **4% trade tax** (proposed) goes to Unbrowse to fund the company; whether it is the pool's 4% swap fee or on top of it is open. Unbrowse adds its own liquidity pool later.

| Unlocked, millions of UNB | Launch | Month 3 | Month 6 | Month 48 |
|---|---|---|---|---|
| Public pool | 670 | 670 | 670 | 670 |
| Team and treasury | 0 | 130 | 230 | 230 |
| **At most** | **670** | **800** | **900** | **900** |

The reserve moves only as it's earned. Its first-phase bounty cap was set when it was 20% of supply; at those rates it would run out before month 48, so the new caps are open.

## The honest caveats

* **UNB carries no vote.** Staked on a route the wallet keeps checking, it earns part of that route's fees, in USDC. Held and unstaked, it earns no fees.
* **The fee share to verifiers is the most yield-like rule in the protocol.** Verifiers and their delegators are paid only from route fees, never from new UNB. Checks cost money: in the model, a check every 4 epochs costs 35% of contributor fees at 200,000 calls a day. It needs a new settlement contract.
* **It can rise and it can fall.** Paid use burns UNB and supply only falls, so UNB can appreciate as use grows. Nothing promises a price: there is no price floor, and a thin early pool moves on small swaps. A fall also cuts what a bond costs a cheater.
* **The burn is a buyback, and we call it one.** It grows only with paid use.
* **The team's launch buy is insider UNB.** Up to 7% of supply, bought from disclosed wallets, is never counted as outside demand.
* **USDC's issuer can freeze it.** Fees are in dollars, so that risk is real.
* **The token launched before two of its gates.** UNB went live before the contract audit and the legal opinion. Both still gate opening the network to everyone, with the pilot's measures reported; the network opens on these three gates, not a date.

Nothing here is an offer of any token or a promise of any price or return.

Related: [The settlement contracts](../architecture/the-settlement-contracts.md) · [Search and ranking](search-and-ranking.md).
