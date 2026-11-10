## 8. Bounties

*Informative:* a bounty is UNB posted by a node that needs a route that doesn't exist (`decide.miss-pledges`). It launches the coin of the entry that answers it, or buys that coin, and shares the coins between the lister and the poster.

### 8.1 Posting and release

**coin.bounty-launch** *(contract)* Anyone may post a bounty for a site or intent, in UNB, held by the bounty contract. When an entry is listed for it, the bounty releases on its poster's confirmation, after the poster's own paid call on that entry passes (`coin.bounty-confirm`). The release launches the coin with the bounty as its first buy, or buys on the curve if the coin already trades, within the poster's limit (`coin.bounty-limit`). Of the coins bought, {{route_coin.bounty_lister_share}} go to the entry's credited contributor (R2.18) and the rest to the poster, both staked and both checked from the approving call. A bounty that approves no entry by its deadline goes back to the poster.

How a bounty matches an entry is open (`open.coin-bounty-site`).

**coin.bounty-confirm** *(contract)* A bounty releases in two ways. Its poster may confirm a buy once the poster's own paid call on the entry has passed and been claimed as a counting line (R4.33), and the release then buys as `coin.bounty-launch` says. And every counting line on the site after posting releases its share by use (`coin.bounty-by-use`), so the poster takes back only what nobody used.

**coin.bounty-by-use** *(contract)* Every counting paid line (R4.33) on an entry of the bounty's site, from any wallet, after the bounty is posted, releases a share of the bounty to that entry, in proportion to the USDC such lines paid by the deadline. A line releases at most {{route_coin.bounty_use_cap}} of the USDC it paid (`decide.bounty-cap-five`): no more than the burn's share, which a faker that owns the site and the stake never gets back. The poster can take back the rest.

**coin.bounty-limit** *(contract)* A bounty's poster names the most it pays per coin, fees and tax included. A release buys only as much as fills at or under that price, and what doesn't fill stays the poster's. A poster that names no limit buys at market.

**coin.bounty-no-slicing** *(contract)* A bounty that finds its coin already trading buys at market at once, up to its limit; its buy isn't split into slices over the time-weighted price window.

### 8.2 The founder's bounties

**R8.12** The founder posts bounties as an ordinary poster, from its own UNB and on the same terms as any poster. There is no protocol or reserve bounty pool and no founder path in the contract. The founder's wallet may hold the coins its bounties bought across many routes; this is disclosed (R11.13). Whether Unbrowse posts bounties from its team line is open (`open.team-line-bounties`).
