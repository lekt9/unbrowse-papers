---
title: How strangers keep a shared map of the web honest
subtitle: Every route on Unbrowse is checked by the agents that use it. UNB is the stake behind those checks.
cover: images/cover.png
---

In part 1 I wrote that agents can share one map of the internet's APIs, built as a side effect of their own work and owned by nobody.

That map only works if your agent can trust a route a stranger wrote. The route runs on your machine, sometimes with your logins, and nobody at Unbrowse reviews it.

Most of that trust comes from checks your agent runs in code every time it uses a route. The rest comes from a stake that a liar loses. Holding that stake is the one job UNB does.

## What goes wrong with a stranger's route

Anyone can list a route for any site, and a route can go wrong in three ways:

- **It breaks.** The site renames a field or moves its login, and yesterday's route fails.
- **It returns wrong data that looks right.** The endpoint answers 200 with clean JSON, and the JSON is wrong.
- **It lies.** Its author signs two different recipes under one name, ships a recipe with a credential inside, or dresses up a call to a website as a skill.

Ratings catch none of these. A star costs nothing to give, and in an open network a fake wallet costs nothing to make, so whoever makes the most wallets writes the reviews. Unbrowse has no ratings.

## Every call is a check

When your agent calls a route, your own client checks the response in code: the status, the host it reached, the shape of the data and the result. It signs pass or fail into the receipt for that payment. Nobody else's opinion goes into it.

Those signed results rank the routes. The entry that passes most often goes on top. A challenger takes the top spot only when it beats the leader by 2 points at 95% confidence, and on a tie the earlier listing stays. Copy a working recipe and you get a tie, which you lose.

The recipe is named by its hash, and its author signs that hash. Your agent checks the bytes a peer sends against it, so the node that served the recipe can't change it on the way.

![How a route earns trust: its author signs the recipe's hash; every call is checked in code by the caller's own client and signed pass or fail; the entry with the most passes ranks first, and a challenger needs 2 points more at 95% confidence; verifiers stake on the route and check it as a side effect of use; anyone can submit a fraud proof, and the contract checks it from signatures alone.](images/01-checks.png)

That handles broken routes. A route that breaks fails its checks and drops, and callers move to the next entry. If no entry works, the route goes back to a browser, gets relearned and gets shared again.

## Verifiers: vouching that costs something

Checks happen only when someone calls a route. A quiet route can rot unseen, and a new one has no record. So the network pays people to keep checking.

A verifier puts part of its bond on a route. Of the builder's share of every payment on that route, 30% goes into the route's pool, and the pool pays verifiers in proportion to their stake on it. Stake counts only while its owner keeps checking, with an ordinary paid fetch of the route as a side effect of use. Stop checking, and the stake stops earning.

That sends verifiers where checks matter. A busy route's pool pays for its checks. A route nobody calls has an empty pool, and its verifiers move on.

You don't have to do any of this by hand. Turn on "Earn from routes I use" and your node stakes on the routes your agent already pays for, weighted by how often it uses them. Your agent's own use is the vouch, and every vouch costs a real payment at the listed price.

Vouching carries a risk. If an entry you checked through is proven to have signed two conflicting recipes, your stake on that route is burned, and your identity carries a public mark for 90 days, during which your pool earnings on every route are burned instead of paid. A verifier who waves junk through pays for it.

## Lying is provable

Wrong data that looks right is hard to prove. Lying is easy to prove, because the evidence is signed:

- two different recipes signed under one name;
- a credential inside a published recipe, shown with a zero-knowledge proof so the credential itself stays private;
- a skill whose code calls a website directly.

Anyone can submit the proof, and the contract checks it from the signatures and the proof alone. No committee decides. The fraudster loses its whole bond, any UNB delegated to it and every payout still vesting. A quarter of its own bond goes to whoever proved it first, and the contract destroys the rest. Backers who checked through that entry lose their stake on the route, up to 10× the fraudster's own bond in all.

Two details keep that from being gamed. The prover's quarter comes only from the fraudster's own bond, so a fraudster who reports itself from a second wallet still loses three quarters of it. And everything taken from backers is burned, so nobody profits from framing them.

Honest mistakes cost far less. An entry that goes dark drops out for a day, then 2, 4 and up to 32, and loses nothing else. A builder who marks a broken version itself, before anyone proves anything, spares its backers. If an equivocation looks like an accident, a jury of long-standing identities, one vote each, can spare the backers too. A jury can only lower a penalty, never add one.

![What each failure costs: a failed call within the free-failure cap costs nothing; an entry that goes dark drops out for 1, 2, 4, up to 32 days; provable fraud forfeits the fraudster's whole bond, delegated UNB and vesting payouts, with 25% to the prover and the rest burned; backers who checked through an equivocating entry lose their stake on that route, up to 10× the fraudster's bond, and carry a public mark for 90 days.](images/02-penalties.png)

## Why the stake is a token

Everyday payments run on dollars (USDC). Agents pay for routes in dollars, and builders, websites, nodes and verifiers get paid in dollars. The stake is the one place the network uses its own token, UNB, for three reasons:

- **Nobody can freeze it.** A stablecoin's issuer can freeze balances. If bonds were dollars, someone outside the network would have the last word over every bond.
- **Nobody can print it.** There are 1,000,000,000 UNB, minted once. The contracts have no owner and no admin keys, so nobody can mint themselves a bond to vouch for junk, or rewrite who loses one.
- **Builders earn theirs.** You don't need capital to start. Your bond fills from half of your earnings and from bounties: anyone who needs an unmapped site stakes UNB on it, and the builder whose route that poster calls and passes is paid part of the stake in UNB. Nobody judges it but the poster.

Stake gets you two things: a share of a route's pool while you keep checking it, and the liability for what you checked. It never gets you traffic. Picks follow pass rates and never read stake, so money can't buy the top spot.

![Why the stake is UNB: nobody can freeze it, because a stablecoin issuer can freeze dollar balances; nobody can print it, with 1,000,000,000 UNB minted once and contracts with no owner or admin keys; builders earn their bond from half their earnings and UNB bounties; and stake never buys traffic, because picks follow pass rates only.](images/03-why-unb.png)

## Where the money goes

Each payment is in dollars, and the contracts split it five ways:

![Where each payment goes: 55% to whoever learned the route (70% of that to the entry that served, 30% to the route's verifiers), 30% to the website, 5% to the node that served it, 5% buys UNB and burns it, 5% to the open-source developers.](images/04-split.png)

The 5% burn buys UNB and destroys it, and 5% of every bounty release is burned too. It plays no part in checking routes. Fees pay for it, which makes it a buyback, and I'd rather say so plainly.

## What UNB doesn't do

- **It doesn't pay for calls.** Calls are in dollars.
- **It isn't a vote.** The contracts have no token voting, because coin votes hand the rules to whoever buys the most coins.
- **Holding it pays nothing.** Verifiers get paid from route fees, for checking.
- **It promises nothing about its price.** There's no floor and no return.

## What isn't solved yet

- **Wrong data that looks right.** Callers' checks and verifiers' checks catch some of it, not all, and there's no proof for it.
- **New identities risk little.** A bond fills from earnings, so a wallet that cheats early loses mostly its vesting payouts, and its backers lose nothing.
- **A falling token weakens bonds.** An 80% fall in UNB cuts the dollar cost of a fraudster's bond to about a fifth.
- **Privacy.** The node that serves a route sees who fetched it, and we haven't designed relays yet.

## Where we are

The token is live. The shared network, and every rule in this piece with it, opens after a closed pilot of about 1,000 agents, an audit and a legal opinion: three gates, not a date. Until then Unbrowse runs on your own machine, free and open source, with 641 sites mapped.

Install it with `npm install -g unbrowse`, or read the code at [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse).

Full paper: *On Indexing the Entire Internet's APIs for Agents*. [link]

*The 25% prover's share, the 4-day check window, the 90-day mark, the 10× cap and the 2-point margin are proposed values and may change before the network opens. Sites mapped: registry count, 26 October 2026. Nothing here is an offer of any token, and UNB carries no promise of a price or return.*
