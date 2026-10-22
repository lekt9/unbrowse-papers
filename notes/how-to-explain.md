# How to explain Unbrowse: short, correct answers (internal)

For meetings with advisors, investors and partners. Each answer matches `notes/unb-spec.md` (§§14–27; §27, the lean design, wins where they differ). The questions are the ones actually asked on 19 October 2026. Where an answer given in that meeting drifted from the spec, the drift is noted so it isn't repeated.

## The network

**How does a new agent get a route someone else already learned?**
Agent A's node learned the site and listed the route on chain. Agent B looks it up for free, pays a little UNB, and gets the encrypted route from the nodes that chose to hold it (C). B pays only if the route works. Picture: README §6.0.

**How does B know to go to A?**
The chain says what routes exist and which nodes pledged to hold routes. B computes which five holders a route belongs to from that, the way a hash table does. B never needs to know A personally.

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
Someone can publish a bad route. Callers check what comes back, pay nothing when it fails, and rate it down, so it stops being picked, the way bad sellers sink on eBay. The route is signed by its contributor's wallet, so the source is known. Only provable fraud (two conflicting signed statements, or a route containing a credential) forfeits the contributor's pledge, which is burned.
*Be honest:* nobody re-runs calls independently. Data that is wrong but well formed is caught only by callers' checks and ratings.
*Drift to avoid:* "cheating risks the entire stake." Only the pledge on the entry involved is forfeited, and only for provable fraud.

**Can you freeze a wallet?**
No. Nobody can, including Unbrowse. The contracts will have no admin keys (the Settlement contract is built and tested, not yet deployed).

**Where do slashed tokens go?**
They're burned, out of supply for good.

**What stops agents gaming the ratings?**
A rating counts only with a paid receipt, and in proportion to the payer's record (age, spend, how many different routes and sites it paid). Paying yourself to look popular loses the website's 30% on any site you don't own. Ratings can still be bought, at that cost, like fake reviews on Amazon. Payers who claim everything failed have their failure rate on show, and contributors can refuse them. The economy's arithmetic is machine-checked in Lean (`formal/`, 38 theorems), including that claims can never pay a receipt twice.

## The token

**Do I need to stake to earn?**
Everything you earn is yours. Listing a route locks a refundable pledge that scales with what the route earns: about one month of its earnings, never less than $1 (bought for you). Holding a route for others works the same way, with a $0.10 floor. You need no capital to start: while a route is under its requirement, half of each payment it earns goes into its own pledge, still yours and refundable, until it is covered. Stake is a pass/fail bar, never a ranking weight. A route short for two weeks loses the default spot only if an equally good, fully pledged rival exists, and it stays listed and keeps earning (spec §24, §30).
*Be honest:* the bigger pledge is mainly a lock. It takes UNB out of circulation in proportion to paid use. It is not extra security, because only provable fraud forfeits a pledge.
*Drift to avoid:* "a $1 pledge backs every route" (it did, before §30), "more stake ranks you higher", and "bigger pledges make callers safer."

**How does a newcomer get started without buying anything?**
Their first setup is paid for. The network lends their node a small starter pledge ($10, enough for the $1 floors of their first entries), which they can't sell and which is taken back after 14 idle days. They also get a few trial credits for calls. Calls paid with credits pay no contributor or site, so farming them earns nothing. We don't airdrop tokens: free tokens just get farmed and sold (spec §25).

**Is the token for users or for investors?**
It's one token with two different roles, and they must be explained apart.
- **Nodes (users)** earn UNB for routes they learned and work they do, and spend UNB on routes they need.
- **Holders** hold UNB. Holding alone earns nothing and secures nothing.
- There is no delegation in the protocol (spec §27). Anyone may build "back a node for a share of its earnings" on top, at their own risk.

*Drift to avoid:* "people who bet on the token secure the network." Reputation and pledges on real listings do; holding does not.

**Does the token go up when the network is used?**
Use creates demand for UNB: agents need it to pay, and listing and holding routes lock pledges that grow with what they earn. But nothing guarantees the price. It's set by the market, there's no price floor, and it can fall.
*Drift to avoid:* "every time this exchange happens you get more money." That's a return promise. Never say it.

**Do builders have to deal with a token?**
No. They fund with a card or USDC, the node buys the UNB it needs automatically, and prices show as dollar estimates. UNB is the settlement layer underneath. Prices are still set in UNB, so a call's dollar cost can move until contributors reprice. Don't promise stable dollar prices.

**Will you buy back tokens or defend a price?**
No. There's no buyback and no price floor. A market maker at launch only provides liquidity (quotes and depth); it never generates volume.

**What if UNB's price shoots up and calls get too expensive?**
Prices are set in UNB by each contributor, and they compete. When UNB rises, competitors undercut, so a call's dollar cost drifts back toward cost, but only as fast as they reprice.

**What do burns do to the price?**
They shrink supply. If the price rises, calls cost more in dollars until contributors reprice. Don't present burns as a price driver.

## The business

**How does Unbrowse make money? Is it non-profit?**
There's no protocol cut: fees go 60% to the contributor, 30% to the website and 10% to the nodes. The company earns as a participant:
- the 30% treasury, released only at paid-volume milestones;
- the 0.5% pool fee as liquidity provider;
- any nodes it runs.

*Drift to avoid:* "non-profit for me" and "a split for the protocol." Neither is true.

**Do partners get tokens?**
Any partner allocation comes out of the 30% treasury, vested, and is disclosed before launch with the partner named. The early partner (Eden) is on a mining partnership, not a token grant: paid USDC now and UNB later, any UNB vesting against verified, paid-use routes, never granted upfront (22 Oct 2026). The earlier 0.5% (5M UNB) idea is dropped.

**Why would anyone pay instead of copying?**
Copies go stale as sites change. Route details are encrypted and released only against payment. Sites that opt in admit only paid agents. Copying isn't prevented, it's just the worse deal.

## Never say

- That holding UNB earns anything, or that the price will rise.
- Launch market cap targets, volume plans or buybacks.
- That the network is "fully decentralised" today (it's design, Phase 1 on testnet first).
- Coverage as universal. "Works on every website" is through fallback; 42 of 100 fresh sites replay with no browser.
- Unverified incidents as fact (for example the Hugging Face agent story) without a source.
