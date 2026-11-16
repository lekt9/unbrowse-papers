# Unbrowse public words (decided 2026-11-16)

The mechanism does not change. Only the words a reader sees change.
Contracts, code identifiers, CLI commands, spec node ids, `protocol/spec/` and `protocol/params.toml` keep their names.

Rule of use, every public page and doc:
1. Lead with the plain word.
2. On a page's first use of a mechanism, add the crypto term once in brackets, e.g. "a stake in the route (its route coin)". After that, plain word only.
3. Never use investment words: shares, dividend, invest/investment, returns, yield, profit, APY, "to the moon", price support. UNB is not an investment (Lewis, 2026-10-30).
4. "token" meaning an LLM's tokens (page tokens, token cost) is not crypto and stays.
5. Commands and code stay literal: `unb stake`, `stakeOn`, `CoinStakes`. Describe them in plain words around them.

## The map

| Mechanism (crypto / spec term) | Public word | One-line plain meaning |
|---|---|---|
| route coin; coin; entry coin | **stake in the route**, **route stake**; units of it are **stake units** | Each route is split into a fixed 1,000,000,000 units. Owning units gives you a slice of what that route earns. |
| holder; staker; verified staker | **stakeholder** | Someone who owns locked stake in a route and has used it. |
| stake (verb), staked | **lock** (stake), **locked stake** | Stake earns only while it is locked behind the route. |
| unstake; exit delay; cooldown | **unlock**; **notice period** (24 hours by default, you choose) | Unlocking stops your earnings after a notice period you pick. No penalty is taken. |
| slashing | "nothing is taken from your stake" (no slashing) | |
| bonding curve; curve against UNB | **price curve** | Each unit costs a little more than the one before, so the first stakeholders pay least. |
| coin launch; launches a coin | **a route's stake opens** | It opens only when someone buys the first units: whoever listed the route, or a bounty. |
| fetch buys and stakes the coin for the caller | **paying makes you a stakeholder** | Part of each fee pays the current stakeholders; the rest buys a stake for the agent that paid. |
| staking yield; USDC payouts | **earnings** (paid in dollars) | |
| epoch | **day** / **daily settlement** (24 hours) | Fees are totalled and paid out once a day. |
| market cap; time-weighted market cap (M) | **market value** (averaged over 24 hours) | |
| counted stake (Q); collateral | **working stake**: stake held by people whose own last paid call worked | |
| rank S = √(Q·M) | **rank**: working stake combined with market value | Agents pick routes in proportion to rank. Formula only in a "the exact rule" aside. |
| buy-and-burn; burn | **destroyed** (a burn) | 5% of each fee buys UNB and destroys it, so UNB's supply only shrinks. |
| snipe tax | **early-buyer fee** | In a route's first 5 minutes, buys pay a fee that starts at 50% and falls to 0, so bots can't grab the cheapest units. Proposed, not final. |
| bounty as a limit order in UNB | **bounty**: a standing offer in UNB | You name a site and what you'll pay; it pays out when the poster confirms the route or it gets used. |
| UNB token | **UNB, the network's own currency** (a token on Arc) | Fixed at 1 billion. Prices route stakes and bounties. Agents never need to hold it. |
| USDC | **dollars (USDC)** | |
| wallet | **wallet**: the account your node makes for itself, no sign-up | |
| gas | **network fee** (gas), a fraction of a cent in USDC | |
| on chain; smart contract | **recorded on Arc**; **the payment contracts** | |
| liquidity pool; public pool | **UNB's public market** | |
| swap | **exchange** | |
| mint / minted | **created** | |
| airdrop | **free allocation** | |
| cliff-locked N months | **locked for N months** | |
| voucher | **signed receipt** | |
| seed (P2P) | **share the file** | |
| lister | **whoever listed it** / **the route's author** | |

## The flywheel, in plain words (for explainer pages)

Customers become owners, like a co-op:
1. An agent learns a site once and keeps the route for itself. Free, and its next call is 67 ms with no browser.
2. Once it has proven itself, the route is listed. Other agents can pay a few cents once, in dollars, instead of running a browser.
3. Each paid fee that works splits: 65% to the route's stakeholders, 30% to the website, 5% destroyed.
4. The route's 65% pays the people already holding stake, and the rest buys a stake for the agent that just paid. So whoever relies on a route ends up owning part of it, and earns when the next agent uses it.
5. When a site changes and the route breaks, its users' failing calls stop counting, its rank drops and the earnings dry up. Someone lists a fix, which opens a fresh stake, and agents move to it.
6. More agents mean more fees, which pay more people to map and fix more of the web, which brings more agents.

State the trade-offs plainly where the mechanism is explained: rank can be bought by locking money; a well-funded copy can out-earn backing an original; a stakeholder who goes quiet keeps a broken route ranked for a while. UNB and every route stake can fall in price; nothing promises a price.

## Status words (unchanged)

Live: UNB on Arc mainnet, the papers, the hosted client (`npm install -g unbrowse`).
Coming: the node on your own machine, the peer network, route stakes, fees in USDC, website escrow and bounties. Contracts ship after review, audit and a closed pilot.
