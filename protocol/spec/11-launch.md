## 11. Launch

This chapter fixes the order in which the network starts, the gates before it opens to everyone, what the pilot must measure, and what is disclosed about the founder's role while the network is small. The gates are launch rules set by Unbrowse for its own launch, not contract rules.

| Term | Meaning |
|---|---|
| Pilot | The closed, unannounced run of the whole protocol with named operators, before the network opens. |
| Named operators | The node runners admitted to the pilot, each known to Unbrowse and listed in the pilot's published report. |
| Outside wallet | A paying wallet that neither the founder, Unbrowse nor any named operator runs or funds. |
| Token launch | Genesis of UNB on Arc mainnet (R9.1). It has happened (spec §70.1 item 1). |
| Opening | Admitting everyone to the network and announcing it. |

### 11.1 Phases

**R11.1** The network starts in four phases, in this order: the token (done); the closed pilot; the opening; the handover. No phase after the token starts before the one before it has run with real work. (spec §38.4, §50.1, §70.1 item 1)

**R11.2** Removed (owner, 28 October 2026). It described a product outside the protocol.

**R11.3** The pilot runs the whole protocol end to end: settlement, claims, the free-failure cap, serving and the liveness rule, relays, relayed writes, listing roots, bonds, the sponsor's onboarding, partner bonds, the reserve's builders releases and bounty rewards, site escrow, ratings and ranking with fallback. It MAY run on Arc mainnet with the real token, provided Settlement holds only the named operators' and their agents' funds. Contract tests run on Arc testnet. (spec §38.4, §70.1 item 1; whitepaper §18)

**R11.4** The pilot is closed and unannounced. Its full-node operators are named operators. About {{launch.pilot_agents:n}} agents take part, most in light mode. Its length is {{launch.pilot_length}}, OPEN (owner). Real UNB is not handed out free. (spec §38.4, §70.1 item 1; whitepaper Annex E)

**R11.5** UNB was minted once at genesis (R9.1), before the pilot. The network opens only when all four gates of R11.8 hold, not on a date. The Settlement contract is active from deployment, with no minimum number of operators and no cap on any one operator's share. (spec §50.1, §70.1 item 1; whitepaper §18)

**R11.6** Before the network opens the following MUST be disclosed: how UNB's genesis supply is held against the lines of R9.3, and in which wallets; Unbrowse's team and treasury lines, their locks and wallets; the reserve's wallet in the utility contract; the public pool's terms and its LP lock; the trade tax and its recipient; the team's launch buy (R9.4a), its cap and its wallets; any market maker's terms; the founder's routes and the entries it serves; Unbrowse's core infrastructure (R11.13); and any purchase of UNB by Unbrowse. (whitepaper §17; spec §65.5, §68.2, §70.1 items 1 and 9, §70.4)

**R11.7** The handover runs from the opening. Others' listings take over from the founder's (R11.14), builders UNB is released from the reserve against judged bounties and then as matches (R9.8), a second reviewer group joins the bounty review (R8.24), and founder-judged reserve bounties end with the first phase (R8.13). No contract changes for it. (spec §49.1, §51.1 item 5; whitepaper §12, §18)

### 11.2 Opening gates

**R11.8** The network does not open to everyone until all four hold: (spec §50.1, §70.1 item 1; whitepaper §18)

- (a) in one calendar month of the pilot, at least {{launch.gate_payers:n}} distinct outside wallets paid for route details, with their paid volume measured from claimed receipts and published;
- (b) the distribution, vesting and settlement contracts audited, with findings published and resolved, and checked against the Lean definitions (`formal/launch_defs.json`);
- (c) a legal opinion covering at least the team, treasury and reserve lines and the buy-and-burn;
- (d) the pilot measures of R11.10 reported, at least the first four.

The token launched before (b) and (c) held. That MUST be disclosed as a risk; both stay gates before the opening. (spec §70.1 item 1)

**R11.9** The legal opinion of R11.8(c) SHOULD also cover the public launch pool, the pool fee, card payments, any market maker's terms, the sponsor's onboarding, the route pool's fee share paid to stake (R6.26) and the reserve's bounty rewards, the trade tax, the team's launch buy, the securities exposure of Unbrowse's team and treasury lines and of the reserve's UNB distributed for work, the public description of UNB's value (spec §67), the token's launch before the gates, and automatic bot-challenge passing. (spec §48.3, §70.1 items 1 and 6; whitepaper §17, §18)

### 11.3 Pilot measures

**R11.10** The pilot measures, and reports: *(client)* (spec §47.4, §50.1, §51.3)

- serving cost per route-month;
- how fast an entry that served nothing is detected and taken off the ranking (R7.11);
- payment-graph link recall for self-payers;
- the semantic check's cost and catch rate;
- whether workers learn to spot canaries;
- the share of failure claims that are false;
- how fast contributors relearn a broken route.

**R11.11** Each measure feeds a parameter in Annex A. A parameter that the measures change is republished, with its new value and source, before the mainnet contracts deploy (R10.12). (spec §47.4)

*Informative.* The pilot's proposed go/no-go criteria, beyond the gates (planted faults leaving the top picks, broken entries losing their calls, the cost of bought ratings, the largest operator's share), are in whitepaper Annex E. They are proposals, not rules.

### 11.4 The founder's trust role

**R11.12** Early on, one operator, the founder included, MAY list and serve most routes, and early ratings come from payers with short records. Both MUST be disclosed. (spec §48.1; whitepaper §17)

**R11.13** The founder is the network's main trust point until the handover is well under way, and this MUST be disclosed as such: (spec §48.3, §49.3, §50.3, §55.1, §70.1 item 9; whitepaper §12, §17)

- sole judge of the reserve's bounties in the first phase (R8.14, R8.25);
- holder of the team line ({{allocation.team}}) and the treasury ({{allocation.treasury_1}} and {{allocation.treasury_2}}), all locked at genesis (R9.12), and of up to {{allocation.team_launch_buy_max}} bought at launch (R9.4a);
- judge of the work that releases builders UNB, since only reviewed reserve bounties release it at the full rate (R9.8);
- operator of Unbrowse's core infrastructure beside the network: the onboarding sponsor and its sign-up page (R9.17), usage telemetry (on by default in a release, off with one command) and the release channel. None of it is on the call path; none of it can move a balance or change a route. (spec §70.1 item 9)

**R11.14** The handover is measured by the founder's share of listed routes. That is a listing share, not a share of paid picks; the pilot measures picks. Slow listing by others slows the handover. Both MUST be disclosed. (spec §51.1 item 5)

*Informative.* In the launch simulation, on the calculator's map-growth path (an assumption about how fast others list), the founder's share of listed routes fell below half at about month two and below a third at about month three (spec §51.1 item 5; `sim/launch-2026-10-27/s51.py`). These are modelled on assumed inputs, not forecasts.
