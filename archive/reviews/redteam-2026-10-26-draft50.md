# UNB Draft 50: red team

Read only. Sources: `whitepaper/v50-ssot` at 1f44d63 (src/whitepaper.html, Draft 50), `origin/staging` (Draft 49), notes/unb-spec.md (spec v4, §27 and §30), sim/RESULTS.md, sim/market_mc.py, verifiers/. Date 26 Oct 2026.
Numbers: `sim/market_mc.py e4 e5 e7` re-run (matches RESULTS.md) and `sim/redteam_sim.py` (new, seeded, standard library), output in `sim/`. Every input not in the paper is an assumption and is labelled.

## Verdict

1. The arithmetic holds (Lean, 54 theorems), but the market around it does not: payment is optional for the payer, holder seats cost nothing, and the treasury's volume gate can be faked for under $100.
2. At today's real volume nothing earns. 1,000 pilot agents at the illustrative $0.0001 fee pay the whole network about $2 a month. The first payer is Unbrowse or nobody.
3. The agent developer wants a browser that works and a price in dollars. Every UNB step is friction and legal exposure they never asked for. Sell the browser in dollars now; ship the token only behind a named paying buyer.

## The 5 worst holes

### 1. The paywall does not hold: payers decide whether they pay, and identities are free (critical)

- **How.** Holders release key shares when a voucher *covers* the fee. The payer's own client then marks the use passed or failed. A failed line is never paid (§10, A20). So a payer can read every route body, mark it failed, and keep it.
- **Defence today.** Public failure rate; contributors "may refuse" (§15, spec §27.3). No protocol cap.
- **Why it fails.** A fresh identity has no record, and the first 3 writes are sponsored ($50 a day, about 2,500 identities). Sim S5: 2,500 sponsored ids a day, 10 free fetches each before refusal, is 25,000 free bodies a day. The whole 2,000-route registry goes in about 2 hours. Unsponsored, it costs about $1.20 (200 ids at $0.006). A careful single wallet that stays under a 25% threshold avoids 18% of its fees; under 50%, 46% (E4 re-run).
- **Bounties inherit it.** The funder's own receipt is the evaluator (§10 Bounties). A funder posts a bounty, gets the route mapped, marks it failed, and takes the bounty back at the deadline. The paper admits this (§19). Contributors will learn not to work for bounties.
- **Cheapest fix.** Adopt the 20 Oct proposal that Draft 50 still leaves in Annex D: *not paying for a failed use is a right of verified payers and payers with a record*. Everyone else pays on fetch. Make the client's default a 25% threshold after 20 lines. Charge the holders' 10% on failed lines (M1) so failing is never free. For bounties: pay on fetch, not on pass.

### 2. Holder seats are free, so 3 of 5 key shares can be bought for pennies (critical)

- **How.** Keys are split 3 of 5 among the five holders closest to H(route ∥ version) (§6). Draft 50 made holding pledges start at zero (§9, Table 7). A holding record locks nothing. Node position by H(agentId) is still only proposed (Annex D).
- **Sim S2** (uniform positions, 2,000 routes): with 20 honest holders, 30 attacker ids ($0.18) capture 69% of routes; 100 ids ($0.60) capture 97%. With 200 honest holders, 1,000 ids ($6) capture 97%. Captured means the attacker can withhold (route dead, E5 targeted row: 100% dead under SKIP) or recombine the key and read the body with no payment at all.
- **"Leaks no more than one paid fetch" (§15) is true per route and false in aggregate.** One attacker on most holder sets reads the whole map for free.
- **Cheapest fix.** Either bond the seat or stop promising secrecy. Option A: a refundable upfront holding bond for key-share seats only (for example $5 per identity, not per route), positions fixed at H(agentId), and a cap of seats per identity per route neighbourhood. Option B (simpler): drop threshold keys; the contributor's node or any holder sells the body directly against a paid-on-fetch voucher, and the paper says plainly that bodies leak and freshness is what is sold.

### 3. The treasury's volume milestones can be faked for about $87 (critical, insider capture)

- **How.** Team and investors' 30% unlocks at $100k, $1M and $10M a month of paid detail fees, each held 3 months (§12). The paper also proves that a party owning route, site and holders pays itself for free (A16, `wash_own_everything`). Nothing excludes self-paid fees from the milestone count.
- **Sim S3.** $100k a month for 3 months: at a $0.01 fee, about 9,000 claims, $54 gas plus $33 pool round trip; at a self-set $100 fee, the same $87. Capital about $3.3k, recycled daily (deposit, pay, claim, redeposit). If the faker is also the pool's LP (the company is, §12) the pool fee comes back to it.
- **Why it matters.** The milestones are the paper's main answer to "insiders get paid only if the network is used" (C11). A gate that costs $87 is not a gate. A buyer or regulator reading "unlocks at $100k a month of paid use" would be misled.
- **Cheapest fix.** Replace volume unlocks with plain time vesting (for example 12-month cliff, 36-month linear), disclosed. If a usage gate is wanted, count only USDC that entered from outside (card or USDC top-ups by unaffiliated payers), attested off-chain, and say who attests.

### 4. Cold start: at real volume nobody earns, not even their gas (critical for the token, high for the business)

- **Numbers (S1, assumption: each agent uses 20 routes a month, details fetched about once a month per route because they are cached).**

  | agents | fee | network per month | contributors (60%) | per route (2,000 routes) |
  |---|---|---|---|---|
  | 1,000 (pilot size) | $0.0001 | $2 | $1.20 | $0.0006 |
  | 1,000 | $0.01 | $200 | $120 | $0.06 |
  | 10,000 | $0.001 | $500 | $300 | $0.15 |
  | 100,000 | $0.01 | $50,000 | $30,000 | $15 |

- A claim costs $0.006 of gas. At $0.0001 a fee a contributor needs 100 lines in one batch to break even. A route earning $0.0006 a month never makes a claim worth sending. So no pledge fills, no write fee is paid "from the first claim batch", and the $1 floor takes 3,333 days at $0.0006 a day (S1c).
- The first treasury milestone ($100k a month) needs 50 million agents at $0.0001 and 20 routes each; 500,000 at $0.01 (S1b).
- Detail fees are charged on a cache miss only. Revenue scales with distinct agents times routes times breakage, not with calls. That is a small number for a long time.
- **Cheapest fix.** Keep the hosted service (USD, $10 per 10,000 calls, already announced) as the product and the first revenue. Set the illustrative protocol fee near what A10 allows (browser discovery cost, cents, not hundredths of a cent). Run the pilot without a token (Annex E already says test token) and gate mainnet on a measured month of outside payers, not on a launch date.

### 5. Copies win: re-encrypt, relist, take the newcomer share and then the default pick with capital (high)

- **How.** Content-id priority only stops *identical* copies (§9, A21). A copier pays one detail fee ($0.0001), re-encrypts the body under a new key, gets a new content id and lists it free. It works exactly as well, so its reputation converges to the original's. Three things then hand it revenue:
  - The proposed 5% newcomer share goes "in proportion to the contributor's reputation" (§10, A8). A copier with a record elsewhere takes it; an honest newcomer with no record gets close to nothing.
  - Reputation can be laundered. It counts only uses "on domains the contributor does not control" (§10), but the chain only knows control once a site claims its escrow. A party that self-pays on its own domain and never claims the escrow builds reputation that travels, then claims the 30% later.
  - Stake as a tie-breaker. After 14 epochs a short entry loses the default pick to a *staked* rival within 0.05 reputation (§9). An exact copy is by construction within 0.05. The copier tops up its pledge with refundable capital. The original, growing fast and short, loses its default. Capital beats originality, which the paper says it never does.
- **Root front-running.** Listings are protected only if their hash is in a root before they spread. The reserve posts about one root a day. A contributor that will not pay $0.006 to post its own root waits up to 24 hours, or spreads early and can be front-run for $0.006 (S8). Ties inside one root go by leaf order, which the poster picks (A21).
- **Cheapest fix.** (a) Exploration only on gaps: intents where no entry has passed in the last epoch. (b) Reputation counts only on domains whose escrow was claimed by a different wallet, or on an outside top-sites list. (c) Drop the demotion rule; stake stays out of picks entirely. (d) The node posts its own root on first listing, paid from its first claim like other write fees; reserve roots hourly ($0.15 a day).

## Cut list (attack surface with no paying buyer behind it)

| Cut | Why |
|---|---|
| Treasury bounty match | Farmable. S4: 100 bounties with $5 caps cost the attacker $3.30 and pay $500; 10,000 pay $50,000. "Wallets other than the funders" is one more free wallet. |
| Bounties in the protocol | No buyer has asked. Funder can refuse to pay (hole 1). Adds escrow, stacking, deadlines, refunds in a volatile token and a customer-funds question (C13). Keep a "request this site" button in the hosted product, in dollars. |
| Scaled pledge, withheld half, 14-epoch demotion, top-ups | The paper says it is "a lock, not security" (§9, spec §30.6). It forces contributors to hold half their pay in UNB, re-triggers after every repricing (S6), creates an unbonding sell wall (S6b) and gives copies a capital edge (hole 5). Keep a flat fraud bond only where fraud pays (key-share seats). |
| 3-of-5 threshold keys, if not bonded | Secrecy does not survive free seats (hole 2) or fail-marking (hole 1). Either bond it or drop it. |
| 5% newcomer share as a protocol rule | Make it a client choice limited to gaps. As written it pays copiers and incumbents. |
| Retroactive funding from leftover reserve | Opens a discretionary spend surface on 10% of supply. No buyer. |
| Site-level rules beyond floor, execute price, opt-out | No site has asked. Defer until one does. |
| Volume-gated treasury unlock | Fakeable (hole 3). Replace with time vesting. |
| Dropping the $5 eligibility deposit | Do not cut it. It is the only cost on fake identities for credits (E7: a farmer with 1,000 ids a day already takes $18 of $20 and leaves 18% of real newcomers served). |

Keep: the one-page constitution (cheap, reduces trust and legal risk); evidence-based failure reports, but start with "one verified person, one complaint" (E9) and leave TLS proofs for later.

## Full attack table

Severity: critical (breaks the economy or the token's story), high (moves real money or blocks buyers), med, low. "Stopped?" cites Draft 50 sections.

| # | Attack | Attacker | Steps | Cost to attacker | Gain | Stopped? | Sev | Cheapest fix |
|---|---|---|---|---|---|---|---|---|
| 1 | Free-ride by marking uses failed | Any payer, bulk copier | Fresh id, deposit, fetch n bodies, mark failed, rotate id | ~$0 sponsored; $0.006 per id plus refundable deposit | Whole map in ~2 h (S5); 18 to 46% of fees for a careful wallet (E4) | No. §15 row "marks working calls as failed": price or refuse, no cap. §19 admits | crit | Pay on fetch until a payer has a record or is verified; failed lines pay holders 10%; client default T=25% |
| 2 | Holder-seat Sybil capture | Copier, competitor | Register ids, hold records near target hashes, take 3 of 5 | $0.18 to $6 (S2) | Read any captured body free, or kill it | No. Zero holding pledge (§9 Table 7); H(agentId) only proposed (Annex D); §19 admits | crit | Bond the seat per identity, fix positions at H(agentId), or drop threshold keys |
| 3 | Fake treasury milestone | Insiders | Own domain, route, holders; pay self; claim; repeat for 3 months | ~$87 plus $3.3k recycled (S3) | Unlocks a third of 30% of supply early | No. §12 milestones; A16 proves self-pay free | crit | Time vesting, or count only attested outside USDC |
| 4 | Bounty: funder never pays | Requester | Post bounty, get route mapped, mark failed, refund at deadline | $0 | Free mapping work | No. §15 row and §19 admit | high | Pay bounty on fetch; or cut bounties |
| 5 | Bounty self-dealing, requester = contributor | Requester with 2nd wallet | Fund, list junk entry from 2nd wallet, mark own use passed | Gas, pool 1% | ~0 on own part (it is its own money). Real gain only via match (row 6) or as a laundering rail | Partly: own part pays back to self only | low | None needed once match is cut |
| 6 | Treasury match farm | Anyone | Fund bounty, list from wallet B, use from wallet C on own domain | $3.30 per 100 bounties | Up to cap x bounties: $500 to $50,000 (S4) | No. "Wallets other than the funders" is one more wallet. Cap not set (Annex B) | high | Cut the match |
| 7 | Bounty sniping | Copier | List a re-encrypted copy right after the honest contributor | One detail fee | The funder's client may pick the copy and pay it the bounty | No. The funder's client decides which entry "answers the intent" | med | Pay the bounty to the earliest passing entry for the intent, by root order |
| 8 | Root front-run | Copier watching gossip | See listing before its root, post own root next block | $0.006 | All future claims for that content id | Only if the contributor anchors first (§6). Reserve root is daily | high | Node posts its own root at first listing; hourly reserve roots |
| 9 | Leaf-order tie in one root | Root poster plus copier | Put thief's leaf before the original in the same root | $0.006 | Credit for the body | No. A21 breaks ties by leaf order, chosen by the poster | med | Ties go to the earlier signed timestamp, or both lose to a later proof of authorship; simplest: contributor anchors alone |
| 10 | Copy, re-encrypt, undercut | Any payer | Pay one fee, re-encrypt, relist cheaper | $0.0001 | Up to 60% of the route's fees as price wins | No. Only identical copies are blocked (§9, §15 "Copying") | high | Accept and say so; sell freshness; contributor tiers by payer record (§10) |
| 11 | Reputation laundering through unclaimed escrow | Contributor with a domain | Self-pay on own domain, do not claim escrow, build rep, claim 30% later | 0 with own holders | Rep that travels to other domains, newcomer share | No. "Domains it does not control" is unknowable until escrow is claimed (§10) | high | Count rep only on domains claimed by a different wallet or an outside top-sites list |
| 12 | Capture the 5% newcomer share | Copier with laundered rep | List copies under every intent | One fee per route | Up to 5% of all detail fees (about $50k a month at $1M) | No. Share goes by contributor rep (A8) | high | Explore only on gaps; client choice, not protocol |
| 13 | Copy plus top-up steals the default pick | Copier with capital | Copy (row 10), top up its pledge, wait 14 epochs | Refundable capital equal to a month of the route's earnings | Default pick from a short, fast-growing original | No. §9 "Demoted only when there is a staked equal" makes stake decide ties | high | Drop the demotion rule |
| 14 | Fake failures sink a competitor | Rival contributor | Build cheap records on own sites, file failures | ~0 | Best entry 96% to 2% of picks; ~1,220 fees a day to the attacker (E3) | No. Open since 20 Oct (§19, Annex D) | high | One verified person, one complaint per route per day (E9: 95% to best, 10% verified) |
| 15 | Wash demand to inflate D_r and popularity | Contributor on own domain | Self-pay | 0 with own site and holders | Rank on own domain only; D_r is illustrative, not a payout (A3) | Mostly. Rep does not travel (but see row 11) | low | Row 11 fix |
| 16 | Index node omits rivals or front-runs intents | Index operator | Drop competitors from light-client answers; map missed intents it sees and list first | Running a node | Picks; contributor credit for misses | Partly. "Query two nodes" (§10); index nodes unpaid, so few exist | med | Light client queries 2 index nodes by default; intents sent hashed for gap detection |
| 17 | Holders collude with a fail-marker | Holders plus payer | Release shares to a known fail-marker for a side payment | Side deal | Holder sells bodies off-protocol | No | med | Same as row 1 |
| 18 | Over-signing caps beyond deposit | Payer | Authorise agent caps above deposit, spend, withdraw | 0 | Payees lose 55% of signed amounts (T4) | No. Fix still proposed (Annex D) | med | Reserve caps against the deposit (Lean already has `covered_lines_paid_in_full`) |
| 19 | Fraud on zero-stake listings | Malicious contributor | Publish a body with a credential, or conflicting versions, from a throwaway id | $0 | Harm to the credential owner or callers; nothing burned | Partly. Client rules (§15 first four rows); proof removes listing | med | Accept; secret scan stays mandatory in the client; mark the wallet, not just the id |
| 20 | Withheld-half griefing | Rival | Spike a victim's earnings with paid calls to raise its requirement | Fees paid go to victim | Victim gets half pay for ~2 months, locked 30 epochs | Weak attack, attacker pays victim | low | Cut scaled pledge |
| 21 | Withheld half after an 80% crash | Market, not an attacker | UNB falls; contributors reprice 5x in UNB; requirement in UNB jumps; half withheld again | n/a | Contributor liquid pay $300 to $150 a month for ~2 months, after already falling (S6) | No. §9 "if every entry is short none is demoted", but withholding still runs | med | Cut scaled pledge, or freeze requirements in UNB for 30 epochs after a >50% move |
| 22 | Unbonding sell wall | Exiting contributors | Exit after a crash; pledges release 30 epochs later | n/a | $70k unlock into a $100k-deep pool: a further 65% fall if dumped (S6b) | No | med | Cut scaled pledge, or release linearly over 30 epochs |
| 23 | FDRY airdrop sell pressure | Airdrop holders | Sell vesting tranches | n/a | At $2k a month of paid demand and $100k depth: price -31% (30% sell) to -59% (70% sell) in 9 months (S7) | No. Vesting 6 to 12 months only | high | Longer vest, or sell limits per epoch; deepen pool before unlocks |
| 24 | TWAP manipulation in a thin pool | Trader | Move the time-weighted price for an epoch | Capital, at launch depth | Pledge requirements, relayer reimbursements and milestone dollar values all read this one price (Annex B "Dollar anchors") | No external oracle by design | med | Longer TWAP window; cap per-epoch change in anchors |
| 25 | Reserve drain and crowd-out | Farmer | 1,000 ids a day for credits and sponsored writes | $6 a day | $12 a day net; only 18% of real newcomers served (E7) | Budgets hold (Lean); crowd-out does not | med | Credits once per verified person, or lottery; keep the $5 deposit |
| 26 | Price crash, customer side | Market | UNB -80% | n/a | Call prices fixed in UNB: dollar cost falls; earners' dollars fall 80% until repricing; budgets entered in dollars drift | No price floor, stated (§12) | med | Quote detail fees in USD, settle at the edge (see row 27) |
| 27 | MAS exposure: auto-buying UNB with customer dollars | Regulator | Node takes card or USDC and swaps into UNB for the customer | n/a | Whoever runs that on-ramp may be providing a digital payment token service (Payment Services Act); a Singapore entity serving only overseas users falls under FSMA Part 9 (DTSP, since 30 Jun 2025) | Deferred to counsel (§18, §19) | high | Settle detail fees in USDC on Arc (gas is already USDC); keep UNB off the buyer path. Counsel questions below |
| 28 | MAS exposure: bounty escrow | Regulator, customer | Dollars converted to UNB, held, refunded in UNB after price moved | n/a | Customer funds held and returned in a different, volatile asset; complaint and custody questions | No | high | Cut bounties, or escrow in USDC |
| 29 | Securities reading | Regulator | Launchpad sale of 50%; "earns a large stream" (§12); "structural demand", "UNB locked grows with traffic" (§9, §12); treasury tied to network volume | n/a | Expectation of profit from others' work | Partly. No passive yield, no buyback, stated (§12) | med | Strike return-flavoured lines; time vesting; counsel opinion before any sale |
| 30 | Site escrow never claimed | n/a | Most domains lack DNSSEC; escrow waits (§11, Annex D) | n/a | 30% of all fees locked; if later swept to reserve or treasury, a leak to insiders | Open parameter | med | Decide now: unclaimed escrow burns or returns to payers after N months, never to treasury |
| 31 | Bot-challenge passing | Site, prosecutor | Reference node solves challenges, incl. third-party solver | n/a | Computer-misuse and terms claims; undercuts "we pay sites" | Disclosed (§8, §19) | med | Keep challenge passing off the protocol path, as Annex D's alternative says |
| 32 | Paper contradicts itself | Reader, auditor | §6 Storage table still says a write fee to commit, a listing pledge locked, reveal events and a running hash (whitepaper.txt lines 227, 229, 233, 243, 533, 795) | n/a | Trust and audit findings; legal opinion on the wrong text | No | low | Sweep §6 and §10 against Annex C before render |

## C1 to C15 (token-economy-design checks)

| # | Check | Result | Why |
|---|---|---|---|
| C1 | Value source | ✓ | Rediscovery is expensive and reuse is cheap: 950 ms vs 3,404 ms, 94 domains (§16). The buyer pays for a working browser call |
| C2 | Value before issuance | ✓ | Fixed supply, no emissions. But see C11: the treasury is a premine whose gate is fakeable |
| C3 | Units inside | ✗ | UNB plus USDC (gas, deposits on-ramp), credits, pledges, escrow. Converters: pool, TWAP, relayer reimbursement, auto-buy. Detail fees in USDC would remove three |
| C4 | Rewards for paid, verified use | ? | Paid yes. Verified by the payer itself, which also controls whether it pays (hole 1) |
| C5 | Wash bound | ✗ | Own route, site and holders: recovers 1.0 per unit (A16). Harmless for rank, fatal for the treasury milestone (hole 3) |
| C6 | Sybil and collusion | ✗ | Holder seats (S2), fail-markers (S5), fake failures (E3), credit crowd-out (E7), match farm (S4) |
| C7 | 80% crash | ✗ | Earners lose 80% in dollars until repricing; repricing re-triggers withholding (S6); unbonding wall (S6b) |
| C8 | Why hold | ✗ | Demand is pledges, which are contributors' own pay held by force; deposits a few days. Nothing for a buyer to hold |
| C9 | Upkeep | ✓ | Competition plus fallback pays freshness; selection sim E1 holds (96% to best, broken entry drops in 2 to 11 h) |
| C10 | Cold start | ✗ | $2 a month at pilot size and $0.0001 (S1). No side is paid enough to show up |
| C11 | Insider capture | ✗ | 30% treasury with a fakeable gate; company is LP and earns the pool fee; founder may hold most routes at launch (§18) |
| C12 | Ownership | ? | Content-id priority is clear for identical bodies, unclear for copies and roots posted late (holes 5, rows 8, 9) |
| C13 | Regulatory | ✗ | Auto-buy on-ramp, bounty escrow, launchpad sale, return-flavoured lines (rows 27 to 29) |
| C14 | Customer friction | ✗ | Wallet, deposit, $5 eligibility deposit, UNB price drift, 2-epoch withdrawal wait, refusal by failure rate (1 to 14% of honest payers, E4), tax on every swap |
| C15 | Three rules | ✗ | Draft 50 needs about twelve: split, pledge floor, scaled pledge, withheld half, grace, margin, roots, credits, sponsorship, bounties, match, newcomer share |

## Does the buyer notice any of this?

The buyer is an agent developer. They want: drop it in, it works on the sites their agent uses, a price in dollars, an invoice.

What they would notice under Draft 50:
- A wallet and a UNB deposit before the first paid call. "Dollar estimates" that move.
- A $5 eligibility deposit for trial credits.
- Being refused or charged more as a "new wallet" (hole 1's fix makes this worse, not better).
- Routes priced below holding cost falling back to the browser: 1 to 23% of fetches (E6).
- Withdrawals waiting 2 epochs. A swap on every top-up, which their finance team books as a crypto disposal.

What they would never notice: pledges, roots, bounties, the split, exploration share. None of it reaches the buyer's decision. The buyer pays for the browser. The token is a supply-side coordination tool at best. It belongs behind the edge, and not before there is supply worth coordinating.

## Open questions for Lewis

1. **Who is the first payer, by name, this month?** If it is an agent developer paying in dollars for the hosted browser, why does UNB sit on their path at all?
2. **Treasury.** Replace volume-gated unlocks with time vesting? As written, $87 unlocks the first third.
3. **Is route secrecy a promise?** If yes, bond key-share seats and make new payers pay on fetch. If no, drop 3-of-5 keys and holder pledges and say bodies leak.
4. **Bounties.** Park them until a buyer asks? They add the treasury match farm, the never-pay funder and a customer-funds question.
5. **Fee level.** The paper illustrates $0.0001. At that fee a claim needs 100 lines to pay its gas and the first milestone needs 20 to 50 million agents. What fee do you expect a buyer to accept: $0.001, $0.01?
6. **Split.** Memory has a 24 Oct "60/30/5/5" approved with Steve; Draft 50 keeps 60/30/10 and lists 60/35/5 as open. At $2 a month it does not matter yet. Pick the one that names a company revenue line, and disclose it.
7. **Counsel, before any sale or on-ramp.** (a) Does the node app's card or USDC auto-buy make Unbrowse a DPT service provider under the Payment Services Act? (b) Does FSMA Part 9 catch a Singapore company whose users are overseas? (c) Is a bounty escrow refunded in UNB a customer-funds or stored-value issue? (d) Do the launchpad sale, the volume-gated treasury and the "structural demand" lines make UNB a capital markets product? No legal conclusion here; these are the questions.
8. **The 26 Oct proposals.** Recommend: no to 5% protocol exploration share (client choice, gaps only), no to dropping the $5 deposit, yes to evidence-based failures starting with verified persons, yes to a one-page constitution, no to retroactive funding and site-level rules for now.

## Files

- `REDTEAM.md` (this file)
- `sim/redteam_sim.py`, `sim/redteam_sim.out` (S1 to S8)
- `sim/market_mc.py`, `sim/mc_e4e5e7.txt` (re-run of E4, E5, E7; identical to RESULTS.md)
- `src/` read-only exports of the sources at the refs above
