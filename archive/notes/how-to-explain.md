# How to explain Unbrowse: short, correct answers (internal)

For meetings with advisors, investors and partners. Each answer matches `notes/unb-spec.md` (§§14–27; §27, the lean design, wins where they differ; §31, the 24 October 2026 economy decisions, wins over both). The questions are the ones actually asked on 19 October 2026. Where an answer given in that meeting drifted from the spec, the drift is noted so it isn't repeated.

## The network

**How does a new agent get a route someone else already learned?**
Agent A's node learned the site and listed the route on chain. Agent B looks it up for free, pays a little UNB, and gets the encrypted route from the nodes that chose to hold it (C). B pays only if the route works. Picture: README §6.0.

**How does B know to go to A?**
The chain says what routes exist and which bonded nodes chose to hold routes. B computes which five holders a route belongs to from that, the way a hash table does. B never needs to know A personally.

**Who picks which copy?**
The software, automatically, like app-store search. It ranks entries on reputation, price and speed, and gives newcomers a small share of picks. Reputation comes from ratings left by agents that actually paid. If the pick fails, it tries the next one, then the browser, and B pays nothing for the ones that failed.

**What if A or C is offline?**
Each route has five holders and B needs any three. A holder that doesn't serve is rated down and skipped, and the next-closest node takes its place. If nobody can serve a route, the agent just uses the browser and learns it again.

**Where does the chain sit? Does Unbrowse run it?**
Under every node, run by its own validators, not by Unbrowse. Today that's Arc. Unbrowse runs no server on the path.

**If the chain is compromised, is everything compromised?**
Settlement, yes: ordering and payments are the chain's, and new route fetches need it to check vouchers. Calls with routes a node already holds go straight to the site and don't touch the chain, so those keep working. The contracts can move to another chain as a new deployment. Say this plainly; don't call it solved.

## Security

**Can poisoned data get into a route?**
Someone can publish a bad route. Callers check what comes back, pay nothing when it fails, and rate it down, so it stops being picked, the way bad sellers sink on eBay. The route is signed by its contributor's wallet, so the source is known. Only provable fraud (two conflicting signed statements, or a route containing a credential) forfeits the contributor's entry bond and all its unvested earnings, which are burned.
*Be honest:* nobody re-runs calls independently. Data that is wrong but well formed is caught only by callers' checks and ratings.
*Drift to avoid:* "any bad route costs you your stake." Only provable fraud forfeits, but then it takes the whole bond and every unvested claim, on all the agent's routes, not just the one involved.

**Can you freeze a wallet?**
No. Nobody can, including Unbrowse. The contracts will have no admin keys (the Settlement contract is built and tested, not yet deployed).

**Where do slashed tokens go?**
They're burned, out of supply for good.

**What stops agents gaming the ratings?**
A rating counts only with a paid receipt, and in proportion to the payer's record (age, spend, how many different routes and sites it paid). Paying yourself to look popular loses the website's 30%, the 5% burn and the 5% platform share on any site you don't own, and the 10% even on your own. Ratings can still be bought, at that cost, like fake reviews on Amazon. Payers who claim everything failed have their failure rate on show, and contributors can refuse them. The economy's arithmetic is machine-checked in Lean (`formal/`, 38 theorems), including that claims can never pay a receipt twice; those proofs were written for the 60/30/10 split and are being restated for 60/30/5/5.

## The token

**Do I need to stake to earn?**
Everything you earn is yours once it vests, 14 days after each claim. To list or hold routes your agent posts one refundable entry bond, priced by the network: about $10 when joining is quiet, more when many agents join at once or fraud has just been proven, never under $2 (bought for you). How many paid calls your routes can take starts at $2 a day of fees and grows with a clean record of calls from payers not linked to you. Stake never ranks you and never decides what you're paid (spec §31).
*Be honest:* the bond prices fake identities; it doesn't punish harm that can't be proven. A patient fake agent that never commits provable fraud loses only locked capital. And fake failure reports by payers are not touched by it (sim E3; fix in spec §29.1, open).
*Drift to avoid:* "you pledge per route" (that was before 24 Oct 2026), "more stake ranks you higher" or "buys capacity", and "the bond insures callers."

**How does a newcomer get started without buying anything?**
Their first setup is paid for, and they get a few trial credits for calls. Calls paid with credits pay nobody, so farming them earns nothing. To list routes they post their own entry bond (about $10, auto-bought); the network lends bonds only to named partners under a disclosed agreement, because a bond lent to anyone makes fake agents free. We don't airdrop tokens, including to FDRY holders: free tokens just get farmed and sold (spec §25, §31).

**Is the token for users or for investors?**
It's one token with two different roles, and they must be explained apart.
- **Nodes (users)** earn UNB for routes they learned and work they do, and spend UNB on routes they need.
- **Holders** hold UNB. Holding alone earns nothing and secures nothing.
- There is no delegation in the protocol (spec §27). Anyone may build "back a node for a share of its earnings" on top, at their own risk.

*Drift to avoid:* "people who bet on the token secure the network." Reputation and the entry bonds of agents that list do; holding does not. There is no holder payout.

**Does the token go up when the network is used?**
Use creates demand for UNB: agents need it to pay, earnings vest for 14 days, listing agents lock a bond, and 5% of every fee is burned. But nothing guarantees the price. It's set by the market, there's no price floor, and it can fall.
*Drift to avoid:* "every time this exchange happens you get more money." That's a return promise. Never say it.

**Do builders have to deal with a token?**
No. They fund with a card or USDC, the node buys the UNB it needs automatically, and prices show as dollar estimates. UNB is the settlement layer underneath. Prices are set in dollars by each contributor (the client suggests $0.01 a fetch), so a call's dollar cost does not move with UNB; the number of UNB it takes does. Don't promise that UNB's own price is stable.

**Will you buy back tokens or defend a price?**
No price defence and no price floor. 5% of every fee is bought and burned, paid from fees only, so it scales with use and is not a buyback to defend a price. A market maker at launch only provides liquidity (quotes and depth); it never generates volume.

**What if UNB's price shoots up and calls get too expensive?**
They don't. Prices are set in dollars by each contributor, and they compete; when UNB rises, a call simply takes fewer UNB. Competition, not the token, pushes each dollar price toward cost.

**What do burns do to the price?**
They shrink supply in step with paid use. They don't change what a call costs in dollars, since prices are in dollars. Don't present burns as a price driver.

## The business

**How does Unbrowse make money? Is it non-profit?**
Fees go 60% to the contributor, 30% to the website, 5% bought and burned and 5% to the platform (decided 24 Oct 2026). The company earns:
- the disclosed 5% platform share of every fee;
- the 30% treasury, released only at paid-volume milestones counting only unlinked, audited payers;
- the 4% pool fee as liquidity provider (3% at 20,000 daily agents), in proportion to the liquidity it supplies; Lewis's 24 Oct call is a flat 3% of all UNB trading volume as company revenue instead, and which one holds is open;
- any nodes it runs.

*Drift to avoid:* "non-profit for me" and "no protocol cut." Neither is true any more: the platform takes a disclosed 5%.

**Do partners get tokens?**
Any partner allocation comes out of the 30% treasury, vested, and is disclosed before launch with the partner named. The early partner (Eden) is on a mining partnership, not a token grant: paid USDC now and UNB later, any UNB vesting against verified, paid-use routes, never granted upfront (22 Oct 2026). The earlier 0.5% (5M UNB) idea is dropped.

**Why would anyone pay instead of copying?**
Copies go stale as sites change. Route details are encrypted and released only against payment. Sites that opt in admit only paid agents. Copying isn't prevented, it's just the worse deal.

## Never say

- That holding UNB earns anything, or that the price will rise.
- Launch market cap targets, volume plans, or the 5% burn as a price driver.
- That the network is "fully decentralised" today (it's design, Phase 1 on testnet first).
- Coverage as universal. "Works on every website" is through fallback; 42 of 100 fresh sites replay with no browser.
- Unverified incidents as fact (for example the Hugging Face agent story) without a source.
