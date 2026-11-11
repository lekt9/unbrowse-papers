## 8. Bounties as judge-free limit orders

*Informative:* Per-fetch fees reward routes once traffic arrives, whereas bounties fund discovery on sites nobody has mapped yet (`decide.miss-pledges`). Structuring bounties as price-capped limit orders in UNB eliminates subjective grant committees, protects sponsors from launch front-running, and gives independent builders initial route stake with zero upfront capital.

### 8.1 Posting, limit pricing and dual release

**coin.bounty-launch** *(contract)* Any wallet MAY lock UNB in the bounty contract for an unmapped site or intent (`open.coin-bounty-site` tracks exact domain-matching rules). Once a candidate entry is listed and the sponsor's own paid fetch on that entry passes and settles (`coin.bounty-confirm`), confirming the bounty either launches the entry's coin with the bounty as its opening purchase or buys on its existing curve up to the sponsor's limit price (`coin.bounty-limit`). Purchased coins split {{route_coin.bounty_lister_share}} to the entry's credited contributor (R2.18) and the remainder to the sponsor, both locked in the staking contract and marked verified (`coin.check`). Unreleased bounties return to the sponsor after their deadline.

**coin.bounty-confirm** *(contract)* Bounties unlock without third-party judges through two complementary paths: explicit sponsor confirmation after the sponsor's own counting passed call (R4.33, `coin.bounty-launch`), and automatic proportional release driven by organic site usage (`coin.bounty-by-use`), ensuring sponsors reclaim only what went unused.

**coin.bounty-by-use** *(contract)* Every counting paid line (R4.33) settled on an entry for the bounty's site after the bounty was posted (from any caller wallet prior to the deadline) automatically releases a slice of the bounty to buy and stake that entry's coin, capped at {{route_coin.bounty_use_cap}} of the USDC paid on that line (`decide.bounty-cap-five`). Matching that ceiling to the irreversible {{fees.burn}} burn share guarantees that even a wash caller controlling both the website and all staked coins cannot extract more value from a stranger's bounty than it permanently burns in fees. Unspent balances return to the sponsor.

**coin.bounty-limit** *(contract)* When posting a bounty, the sponsor specifies the maximum UNB price per coin (inclusive of curve fees and any snipe tax) it will accept. Releases fill only up to that ceiling and leave any unfilled UNB with the sponsor, defeating attackers who pre-launch and pump a curve ahead of a public bounty (omitting a limit executes at market).

**coin.bounty-no-slicing** *(contract)* When releasing into an entry whose coin already trades, the bounty executes a single immediate market buy up to its limit price rather than twap-slicing across epochs.

### 8.2 Parity for founder bounties

**R8.12** Unbrowse's founder posts bounties strictly as an ordinary token holder from its own UNB under these exact contract rules, with zero reserve bounty pool and zero privileged contract path. Any route coins acquired by the founder's wallet as the sponsor half of released bounties are publicly disclosed (R11.13; whether founder bounties may draw from unlocked team tokens is tracked under `open.team-line-bounties`).
