# How to explain Unbrowse: short, correct answers (internal)

For meetings with advisors, investors and partners. Each answer matches `notes/unb-spec.md` (§§14–20). The questions are the ones actually asked on 19 October 2026. Where an answer given in that meeting drifted from the spec, the drift is noted so it isn't repeated.

## The network

**How does a new agent get a route someone else already learned?**
Agent A's node learned the site and listed the route on chain. Agent B looks it up for free, pays a little UNB, and gets the encrypted route from A or from any other node that holds a copy (C). B keeps a copy too, so popular routes gain holders. Picture: README §6.0.

**How does B know to go to A?**
The chain says what routes exist and who counts as a node. The nodes' own hash table says who holds a copy. B never needs to know A personally.

**Who picks which copy?**
The software, automatically. It ranks entries on fit to the task, recent success, ratings, price and speed. If the pick fails, it tries the next one, then the browser, and B pays nothing for the ones that failed.

**What if A or C is offline?**
Any holder can serve it, and B becomes a holder. If nobody can serve a route, the agent just uses the browser and learns it again.

**Where does the chain sit? Does Unbrowse run it?**
Under every node, run by its own validators, not by Unbrowse. Today that's Arc. Unbrowse runs no server on the path.

**If the chain is compromised, is everything compromised?**
Settlement, yes: ordering and payments are the chain's, and new route fetches need it to check vouchers. Calls with routes a node already holds go straight to the site and don't touch the chain, so those keep working. The contracts can move to another chain as a new deployment. Say this plainly; don't call it solved.

## Security

**Can poisoned data get into a route?**
Someone can publish a bad route. It's caught by random replays run by staked verifiers. The route is signed by its contributor's wallet, so the source is known. Proven fraud is slashed and burned, the contributor's reputation drops, and its entries stop being picked.
*Drift to avoid:* "cheating risks the entire stake." Slashes are set per fault: a fraction for a false replay verdict, the dispute fee for a lost dispute.

**Can you freeze a wallet?**
No. Nobody can, including Unbrowse. There are no admin keys.

**Where do slashed tokens go?**
They're burned, out of supply for good. A wrong epoch post first pays a bounty to whoever challenged it.

**What stops agents gaming the checks?**
Panels are drawn at random, commit before they reveal, never check their own work, and are paid only for agreeing with the final outcome. The economy's arithmetic is machine-checked in Lean (`formal/`). That check found one exploit, a reserve drain, which is now fixed (spec §19).

## The token

**Do I need to stake to earn?**
Earnings never depend on stake and are never held back. But listing a route locks a small, refundable pledge (about $1, bought for you), and storing or serving routes locks a smaller one. Stake decides how much work a node can take on, never how much of its earnings it keeps (spec §24).

**How does a newcomer get started without buying anything?**
Their first setup is paid for. The network delegates a small starter stake to their node, which they can't sell and which is taken back if it goes unused. They also get a few trial credits for calls. Calls paid with credits pay no contributor or site, so farming them earns nothing. We don't airdrop tokens: free tokens just get farmed and sold (spec §25).

**Is the token for users or for investors?**
It's one token with two different roles, and they must be explained apart.
- **Nodes (users)** earn UNB for routes they learned and work they do, and spend UNB on routes they need.
- **Holders** hold UNB. Holding alone earns nothing and secures nothing.
- **Delegators** are holders who back a specific working node with their stake (spec §20.2). That stake counts toward how much risky work the node can take on and its weight in verification draws. Delegators get the share of that node's earnings the node publishes, and they are slashed with it if it cheats. They back work and share its risk; there is no guaranteed return.

*Drift to avoid:* "people who bet on the token secure the network." Only stake that backs working, verifying nodes secures it, and it can be slashed.

**Does the token go up when the network is used?**
Use creates demand for UNB: agents need it to pay, and earning needs stake. But nothing guarantees the price. It's set by the market, there's no price floor, and it can fall.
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
Any partner allocation (for example the 0.5% promised to an early partner) comes out of the 30% treasury, vested, and is disclosed before launch with the partner named.

**Why would anyone pay instead of copying?**
Copies go stale as sites change. Route details are encrypted and released only against payment. Sites that opt in admit only paid agents. Copying isn't prevented, it's just the worse deal.

## Never say

- That holding UNB earns anything, or that the price will rise. Delegation earns a share of a working node's earnings and carries its slashing risk; describe it that way, never as yield on holding.
- Launch market cap targets, volume plans or buybacks.
- That the network is "fully decentralised" today (it's design, Phase 1 on testnet first).
- Coverage as universal. "Works on every website" is through fallback; 42 of 100 fresh sites replay with no browser.
- Unverified incidents as fact (for example the Hugging Face agent story) without a source.
