## 11. Launch

### 11.1 Phases

**R11.1** The network starts in four phases, in this order: the token (done); the closed pilot; the opening; the handover. No phase after the token starts before the one before it has run with real work.

**R11.3** The pilot runs the whole protocol end to end: settlement, claims, the free-failure cap, serving and the liveness rule, listing roots, route coins, bounties and their release (`coin.bounty-confirm`), site escrow, reports and ranking with fallback. It MAY run on Arc mainnet with the real token, provided Settlement holds only the named operators' and their agents' funds. Contract tests run on Arc testnet. Whether and how the pilot runs route coins is open (`open.pilot-coins`).

*Note:* R11.3 named bonds (superseded by `bond.none`) and release by the poster's own call (R8.26, superseded by `coin.bounty-launch`).

**R11.4** The pilot is closed and unannounced. Its full-node operators are named operators. About {{launch.pilot_agents:n}} agents take part, most in light mode. Its length is {{launch.pilot_length}}, open (Lewis). Real UNB is not handed out free.

**R11.5** UNB was minted once at genesis (R9.1), before the pilot. The network opens only when all three gates of R11.8 hold, not on a date. The Settlement contract is active from deployment, with no minimum number of operators and no cap on any one operator's share.

**R11.10** *(client†)* The pilot measures, and reports:

- serving cost per route-month;
- how fast an entry that served nothing is detected and taken off the ranking (R7.11);
- payment-graph link recall for self-payers;
- the semantic check's cost and catch rate;
- whether workers learn to spot canaries;
- the share of failure claims that are false;
- how fast contributors relearn a broken route.

**R11.11** Each measure feeds a parameter in Annex A. A parameter that the measures change is republished, with its new value and source, before the mainnet contracts deploy (R10.12).

### 11.2 Gates

**R11.8** The network does not open to everyone until all three hold:

- (a) the distribution, vesting and settlement contracts audited, with findings published and resolved, and checked against the Lean definitions (`formal/launch_defs.json`);
- (b) a legal opinion covering at least the team, treasury and reserve lines and the buy-and-burn;
- (c) the pilot measures of R11.10 reported, at least the first four.

The token launched before (a) and (b) held. That MUST be disclosed as a risk; both stay gates before the opening.

**R11.9** The legal opinion of R11.8(b) SHOULD also cover the public launch pool, card payments, any market maker's terms, bounties, the trade tax, the team's launch buy, the securities exposure of Unbrowse's team and treasury lines and of any UNB the reserve still distributes, the public description of UNB's value, the token's launch before the gates, and automatic bot-challenge passing. Whether staking income on a traded route coin is a security is open for counsel (`open.counsel`).

### 11.3 Disclosure and the handover

**R11.6** Before the network opens the following MUST be disclosed: how UNB's genesis supply is held against the lines of R9.3, and in which wallets; Unbrowse's team and treasury lines, their locks and wallets; the reserve's wallet in the utility contract; the public pool's terms and its LP lock ({{pool.seed_lock}}); the trade tax and its recipient; the team's launch buy (R9.4a), its cap and its wallets; any market maker's terms; the founder's routes and the entries it serves; Unbrowse's core infrastructure (R11.13); and any purchase of UNB by Unbrowse.

**R11.12** Early on, one operator, the founder included, MAY list and serve most routes, and early reports come from payers with short records. Both MUST be disclosed.

**R11.13** The founder is the network's main trust point until the handover is well under way, and this MUST be disclosed as such:

- holder, in its own wallet, of the coins its bounties bought, which may sit across many routes, posted and released on the same terms as anyone's (R8.12); there is no founder bounty path and no reserve bounty pool;
- holder of the team line ({{allocation.team}}) and the treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}), all locked at genesis (R9.12), and of up to {{allocation.team_launch_buy_max}} bought at launch (R9.4a);
- operator of Unbrowse's core infrastructure beside the network: usage telemetry (on by default in a release, off with one command) and the release channel. None of it is on the call path; none of it can move a balance or change a route.

How Unbrowse's staked bounty coins are disclosed is open (`open.treasury-staker`).

**R11.14** The handover is measured by the founder's share of listed routes. That is a listing share, not a share of paid picks; the pilot measures picks. Slow listing by others slows the handover. Both MUST be disclosed.

**R11.7** The handover runs from the opening. Others' listings take over from the founder's (R11.14). Bounties need no handover: anyone posts them and each poster confirms by its own paid call (`coin.bounty-confirm`), with no judge to replace. No contract changes for it.
