## Appendix A. Not final

Everything below is proposed, open, recommended or contested. None of it is a requirement. It is listed so nothing is lost. Each row says why it is not final and what would make it final.

### A.1 Open decisions the owner has to make (contested between two dated decisions)

| ID | Question | Side 1 | Side 2 | Why not final | Source |
|---|---|---|---|---|---|
| NF-01 | What the last 10% of each detail fee pays | 60/30/5/5: contributor / site / buy-and-burn / platform, no holder payout. Steve decided, Lewis approved, 24 Oct 2026 | 60/30/10: contributor / site / holders. Draft 51 keeps it "until the owner decides", 26 Oct 2026; Draft 51 Annex D also lists 60/35/5 | The later paper reopened it; Lewis's 26 Oct decision covered five fixes and said "fee split still open" | SPEC-PR2 §33.1 #1; D51 Annex D "The split"; MEM 9d959a623f0c |
| NF-02 | Split of skill calls and opt-in execute prices | 90/5/5 (author or site / burn / platform), 24 Oct | 90/10 (author or site / holders), Draft 51 | Follows NF-01. The settlement branch `feat/split-60-30-5-5` carves the skill 5% out of the contributor's 60%, a third version | SPEC-PR2 §33.1 #2, §33.5 #2; D51 Annex B |
| NF-03 | Who pays for holding, serving and checking | Nobody, if the holders' 10% goes (24 Oct) | Holders' 10% (Draft 51); failed lines still pay holders under the refund right | Consolidation run lists it as D-holders: under 60/30/5/5, failed lines pay holders 10% but passed lines pay none | SPEC-PR2 §33.5 #1; MEM a27b8723fc31 |
| NF-04 | Form of stake for a node that lists or holds | One refundable entry bond per agent (later "per wallet"), start $10, floor $2, priced by join rate and fraud, capacity grows with clean fees, 14-epoch vesting, 24 Oct | Zero-stake start: nothing locked until an entry earns; half of each claim fills a pledge of max($1, one month of earnings) per entry and max($0.10, one month) per held route, 26 Oct | Consolidation run lists it as D-bond ($10 up front vs $0 start) | SPEC-PR2 §33.2; D51 §4, Annex B; MEM 98293d4fee90, a27b8723fc31 |
| NF-05 | Token supply allocation | 50% pool / 30% treasury / 20% rewards reserve; FDRY airdrop removed, 24 Oct | 50 / 30 / 10% FDRY airdrop (vested 6 to 12 months) / 10% reserve, Draft 51 | Draft 51 Annex B lists the airdrop as Constant without recording a reversal of the 24 Oct removal | SPEC-PR2 §33.1 #5; D51 Annex B |
| NF-06 | Company revenue on trading | Flat 3% of all UNB trading volume is company revenue (Lewis, 24 Oct) | Pool fee 4%, 3% at 20,000 daily agents, earned only by the liquidity Unbrowse supplies (24 Oct); Draft 51: 0.5% pool fee proposed, "4% LP fee on payments is gone" | Same-day conflict flagged in §34.5 and §35.3; Draft 51 adds a third value | SPEC-PR2 §34.1 #3, §35.1 #1, §35.3 #1; D51 Annex B |
| NF-07 | Token launch timing | Token Thu 29 Oct 2026, product Tue 3 Nov 2026 (Steve decided, Lewis approved, 24 Oct) | Mainnet token only after one calendar month of measured outside payers in the closed pilot (Lewis, 26 Oct, nested start) | The later decision implies 29 Oct is off, but the consolidation run still lists it as D-tge for Lewis | SPEC-PR2 §33.1 #7; MEM 9d959a623f0c, a27b8723fc31 |
| NF-08 | The team's 30% | Usage-unlocked treasury (now time-vested, see DECIDED) | Team buys through the dev wallet at launch and locks (said 20 Oct) | Both cannot be true; Lewis to pick (D-team / D1) | SPEC-PR2 §33.5 #6 |
| NF-09 | What prices are denominated in | Dollars, set by the contributor, settled in UNB; client suggests $0.01 per detail fetch (24 Oct, citing Lewis 16 Oct and 22 Oct) | UNB, set by the contributor (owner 18 Oct, spec §17); Draft 51 Annex B says "in UNB" | Both on dated records; no later call resolves it | SPEC-PR2 §34.1 #1–2; SPEC §17; D51 Annex B |
| NF-10 | Who trial-credit calls pay | Only the route's holders (spec §27.6, 20 Oct; Draft 51) | Nobody (24 Oct, with the holders' 10% removed) | Follows NF-01 and NF-03 | SPEC §27.6; SPEC-PR2 §33.4 |
| NF-11 | Relayer margin | 10% over gas (proposed, spec §24.3; Draft 51 Annex B "Proposed") | "A margin", no number (Lewis 19 Oct); counted $0 of company income (24 Oct) | Never set by Lewis | SPEC-PR2 §34.1 #4 |
| NF-12 | Who can claim a seat, and the key threshold value | 3 of 5 (spec §27.2, owner's lean design 20 Oct) | Draft 51 Annex B labels the 3-of-5 value "Proposed" | The mechanism is decided; the number is labelled proposed in the newest paper | SPEC §27.2; D51 Annex B |

### A.2 Proposed, not decided

| ID | Item | Status and source |
|---|---|---|
| NF-20 | Earned-only UNB with proof-of-stake seats: UNB released for paid use, per-seat fee at half the rebuild cost, earned seat bond, insider ban on seats, capped founder share, launch gate of $25k a month from 25 unrelated payers for 3 months | Proposal branch `proposal/earned-unb-2026-10-26` (PR #3), spec §33 there: "nothing here is decided" |
| NF-21 | Design-variable recommendations: release in dollars of UNB not a fixed rate, randomness-drawn seat positions, all-or-none seat assignment, 5% upkeep share, verified-payer gate, etc. | Branch `analysis/design-variables-2026-10-26`, `notes/design-variables.md`: "Nothing here is decided" |
| NF-22 | Private payments: stage 2 anonymous shielded-note mode after the pilot, stage 3 zero-knowledge records | SPEC §31 "proposed 2026-10-24"; D51 Annex D |
| NF-23 | Bounties for missed requests (requester-funded escrow, optional treasury match) | Lewis's idea, taken out of the rules in Draft 51; D51 Annex D, with red-team findings S4 and S4b against it |
| NF-24 | 5% exploration share for newcomers on gaps | D51 Annex D (the "gaps only" rule is decided; the 5% is not) |
| NF-25 | Drop the $5 eligibility deposit | D51 Annex D |
| NF-26 | Proofs of origin (TLS proofs) for failure reports | D51 Annex D |
| NF-27 | Welcome pack once per verified person, replacing first-come daily budgets | SPEC §29.5; D51 Annex D "Still proposed" |
| NF-28 | Contributor re-publishes a dead route as a new version to move it to a new holder set | SPEC §29.2; D51 Annex D "Still proposed" |
| NF-29 | Agent caps reserved against the deposit (over-signing fix) | SPEC §28.2 #3, §29.3; D51 Annex D |
| NF-30 | Credit crowd-out fixes (personhood, lottery, pay holders only after the newcomer pays) | SPEC §28.2 #5; D51 Annex D |
| NF-31 | Staked independent checking (if it ever returns): checker stake ≥ max($10, 1.5 × value of verdicts over 30 epochs) | SPEC §30.8; D51 Annex D |
| NF-32 | Retroactive funding of public goods from leftover reserve after 24 months | D51 Annex D |
| NF-33 | Site-level rules beyond floor, execute price and opt-out | D51 Annex D |
| NF-34 | DNSSEC proof of domain control for site escrow; `setSitePolicy` | SPEC §27.8 "proposed, owner to confirm"; carried into Draft 50 without a recorded owner decision |
| NF-35 | Settlement `registryHead` running hash for snapshot checks; receipt `servedBy`; `claimBatch` | SPEC §27.8 proposed; registry-on-chain-logs itself replaced by free listing (Draft 50/51) |
| NF-36 | Competition-based entry ($0 entry, 50% holdback into the bond, $0.50/day unbonded capacity) | Proposal file `/home/deck/work/launch-2026-10-26/proposal-competition-entry-2026-10-25.md`, MEM 6cad95242ffc: "not decided" |
| NF-37 | Paid plan for logged-in access (3 connected accounts free, then a monthly price per connected account) | Lewis chose the direction 12 Oct (MEM 1ab64368f3b2); built in unbrowse6 PR #623, still open, not deployed (MEM f1f422463aeb). Not shipped |
| NF-38 | Subscription: monthly dollar plan for a daily allowance of detail fetches | D51 Annex D "Open, no proposal yet" |
| NF-39 | Enclave handoff and zkTLS proofs for signed-in calls | PRD M4, Phase 2; D51 §8 offers TLS proofs "as an option"; not built |
| NF-40 | Rate-limiting nullifiers (RLN) for private quotas | SPEC §7.2, later: removed with the quota (§7d) |
| NF-41 | Arc Privacy Sector holding route keys | SPEC §25.5 "Future option, not planned" |
| NF-42 | Payouts to an email through Privy | SPEC §15 "design"; PRD FR-7b "planned" |
| NF-43 | Wallet and Privy sign-in on the website (SIWE) | SPEC §10, PRD FR-1b: "planned"; today's site uses an email magic link |

### A.3 Open, with no proposal yet

From D51 Annex D and SPEC-PR2 §36.2 / §37.2:

- Treasury and reserve governance: beneficiaries and release controls; the early partner's 0.5% (if confirmed, from the treasury, vested, disclosed with the partner named).
- Funding development while the network is small.
- The reserve after 24 months.
- Rating weights and decay; fallback depth; description length limit; UNB decimals.
- Whether a write's receipt line passes only after its read-back confirms the change (spec §27.8) or the read-back feeds only the rating (Draft 51).
- Domains without DNSSEC: how they prove control.
- Key re-deals: who runs and pays for them; whether a closer new holder displaces a sitting one.
- Paying index nodes and peer relays.
- Liquidity lock period; the founder's position; promotion rules beyond "no coordinated buying".
- Launch venue (Uniswap v4 pool; launchpad among Argus, Doppler, Uniswap tooling).
- ERC-8004 rating tag: `verdict` (Draft 51) or `rating` (Phase 1 spec).
- Buying UNB by card: whether Unbrowse runs an on-ramp, which partner and regions; who holds the dollar balance; default deposit level and slippage limits.
- Very personal sites (banking, health): publish signed-in routes by default, or ask the owner first.
- The fraud proof for "a credential in a body": how the contract decides it mechanically.
- Node app working-document conflicts: a daily cap per agent key and a receipt kind `outcome` (PRD) versus one cap with an expiry and line kinds detail / skill / execute (Draft 51). Draft 51's version stands unless the owner changes it.
- Node app choices: default caps; how the wallet explains price risk; how the app warns a payer near losing the refund right; operator recruitment; near-duplicate threshold; recovery guardians; first desktop platforms.
- Bot challenges against paying sites 30%, Web Bot Auth and credible neutrality; whether to disclose the node's browser settings.
- Legal scope: the Singapore opinion on the public sale, paying in the token, the pool fee, the airdrop, card payments, the market maker, delegation-like top-ups, the 5% burn and 5% platform share.
- Arc facts not yet confirmed from primary sources (validator admin, USDC roles, pause effect on gas, base-fee destination).
- `formal/UnbEconomy.lean` still models UNB-count prices (`dollar_cost_follows_price`).
- Bond after a crash (a posted UNB bond's deterrent shrinks when UNB falls).
- What counts as an audited payer (KYC, attestation or link analysis).
- Vesting length 14 vs 30 epochs.
- Fake-failure takeover not fixed by any bond (sim E3: 240 fake failures a day take the best entry from 96% to 2% of picks); the decided one-person-one-complaint rule is the current answer.

### A.4 Removed (were once decided, now superseded)

Kept so no one re-adds them by mistake. Each was removed by a later dated decision.

| Removed item | Removed by |
|---|---|
| Repair as a role, paid indexing jobs, bounties as protocol jobs, ERC-8183 jobs, 90-day escrow, grace period, clawback | SPEC §1 (16 Oct) |
| Per-call protocol price | SPEC §5 (16 Oct): search free, details paid, execution free unless site opts in |
| Breadth quota, free allowance 500, $5 breadth deposit, breadth stake, warm-up, RLN quotas | SPEC §7d (16 Oct) |
| Hosted node, hosted client, Unbrowse bootstrap list, launch activation rule (25 operators, 10% cap) | SPEC §8, §8.1 (16 Oct), §23 (19 Oct). Note: a hosted browser sold in dollars returns as the outer layer on 26 Oct (DECIDED, see F-OPS-04) |
| USDC payouts by default | SPEC §15 (18 Oct) |
| Earning cap, $50 free allowance, held earnings, lock-don't-lapse | SPEC §22 (19 Oct) |
| Panel weight cap, own-stake minimum for delegation, per-payer rating cap | SPEC §23 (19 Oct) |
| Checkers, replay panels, verifier stake, juried disputes, epoch posting, posting bonds, commit-reveal seeds, cost floor c_net, replay floor ρ, reserve top-ups, availability challenges, ERC-8004 Validation Registry, failed-call cap, published breadth signal, delegation in the protocol | SPEC §27.5 (20 Oct) |
| Phone approval app | SPEC §3 D1 amended; PRD US-016 (no phone app in Phase 1) |
| "Never solves CAPTCHAs", "never forges what a browser would report" | SPEC §32 (24 Oct) |
| Treasury unlock on paid-volume milestones ($100k / $1M / $10M) | Draft 51 fix 3, Lewis 26 Oct (time vesting) |
| 14-epoch demotion of under-staked entries (stake affecting the default pick) | Draft 51 fix 5, Lewis 26 Oct |
| $10 starter pledge lent by the reserve to every newcomer | Draft 50 (zero-stake start) and SPEC-PR2 §33.4 (bonds lent only to named partners): both later records remove it |
| Per-entry commit and reveal on chain; reveal events carrying descriptions; registry built from chain logs | Draft 50/51 free listing with Merkle roots (Lewis 26 Oct framing; Draft 51 fix 5 approved) |
| Unconditional "pay only for uses that passed" for every payer | Draft 51 fix 1, Lewis 26 Oct: an earned refund right |
| Bounties as a rule | Draft 51 (moved to Annex D) |

## Appendix B. Contradictions found

Rule applied: the later dated decision wins. Where the later record only reopens a question, the item is listed as Not final (Appendix A.1).

| # | Topic | Earlier record | Later record | Resolution in this PRD |
|---|---|---|---|---|
| C-1 | Fee split | 60/30/10, staging spec §27 and PRD (20–21 Oct) | 60/30/5/5 decided 24 Oct (PR #2); Draft 51 reopens it 26 Oct | Not final (NF-01). Decided part: 60% contributor, 30% site |
| C-2 | Stake form | Per-route pledges scaled to earnings, staging spec §30 (21 Oct) | One entry bond per agent (24 Oct) vs zero-stake pledges filled from claims (26 Oct) | Not final (NF-04). Decided part: stake never ranks, never confiscates earnings, call-only nodes stake nothing, fraud forfeits are burned |
| C-3 | Hosted service | "No hosted client", "Unbrowse runs no service on the network path" (spec §8.1, 16 Oct; PRD §6) | "The network starts nested inside the hosted browser, sold in dollars" (Lewis 26 Oct) | Later wins: the hosted browser is the outer product; the protocol itself still has no Unbrowse-only role |
| C-4 | Token timing | Token 29 Oct, product 3 Nov (24 Oct) | Token only after one measured month of outside payers (26 Oct) | Not final (NF-07); the pilot-first order is decided |
| C-5 | Treasury unlock | Paid-volume milestones (spec §14, 18 Oct; tightened to unlinked audited payers 24 Oct) | Time vesting: 12-month cliff, 36 months linear (Lewis 26 Oct) | Later wins: time vesting (DECIDED) |
| C-6 | FDRY airdrop | 10% airdrop (spec §11.3, 17 Oct); 5–7% (MEM, 15 Oct) | Removed into the reserve (24 Oct); kept as Constant in Draft 51 (26 Oct) | Not final (NF-05) |
| C-7 | Pool fee | 4% (16 Oct) → 0.5% (18 Oct) | 4%→3% and a flat 3% company take (24 Oct); 0.5% proposed again (Draft 51) | Not final (NF-06) |
| C-8 | Price unit | Dollars (16 Oct) → UNB (18 Oct) | Dollars settled in UNB (24 Oct); UNB (Draft 51) | Not final (NF-09) |
| C-9 | Failed calls | Pay only for passed uses, for everyone (spec §27, PRD FR-6) | Earned refund right: new payers pay on fetch (Lewis 26 Oct) | Later wins (DECIDED, F-PAY-05) |
| C-10 | Registry | On-chain commit/reveal, registry rebuilt from chain logs (spec §25.3) | Free off-chain signed listings plus Merkle roots (26 Oct) | Later wins (DECIDED, F-REG-01) |
| C-11 | Under-staked demotion | Lose default pick after 14 epochs to a staked rival within 0.05 (spec §30.3, PRD FR-53) | Removed; stake never affects a pick (Lewis 26 Oct) | Later wins |
| C-12 | Starter pledge | $10 lent to every newcomer (spec §26.2, PRD US-028) | Retired (Draft 50) / partner-only lent bonds (24 Oct) | Removed |
| C-13 | Public speed claims | "100× faster. 1000× cheaper." as the lead (spec §15, 18 Oct) | Draft 51 standing decision: not used in the paper; landing `painted` branch drops "any site" | Use measured figures only (§6 of this PRD) |
| C-14 | x402 | "Built, not live" (README §20, landing Roadmap); x402 $0.001 a call in older docs | x402 removed from the hosted API (`unbrowse-ai/unbrowse` 7c4db604, docs: "x402 is gone"); unbrowse6 GATES G48 | x402 is not a shipped payment path; see F-PAY-12 |
| C-15 | Licence | Apache-2.0 on the checked-out landing page | MIT client (`LICENSE` in `unbrowse-ai/unbrowse`; landing `painted` branch) | Client is MIT (SHIPPED); node/settlement licence open |
| C-16 | Registry size | 703 sites (13 Oct) | 641 sites (26 Oct, Draft 51 and landing `painted`) | Use 641 (26 Oct); the landing page fetches the live count |
| C-17 | Windows cookie sync | Documented as supported (`docs/cli.md`) | Chromium key on Windows returns null (`packages/cli/src/cookies.ts` `windowsKey`) | Not shipped on Windows for Chromium; Firefox only |
| C-18 | Vault backup target | Landing page: "or an Unbrowse bucket" | PRD US-013: "Unbrowse offers no backup storage" | PRD wins (no Unbrowse storage) |
| C-19 | Agent key cap | "Daily cap" (PRD US-004) | One cap with an expiry (Draft 51 Annex D) | Draft 51 stands unless the owner changes it (Annex A.3) |
| C-20 | Settlement contract audit | Landing Roadmap: settlement "audited" | No audit evidenced anywhere read; claim repo says contract "UNAUDITED" | Treat as not audited |
| C-21 | Holder 10% on the landing site | Landing "Where $1 goes": 60/30/10, "split is a constant the contract can't change" | Split open (NF-01) | Landing copy is ahead of a decision |
| C-22 | Settlement contract shape | Decided design: no epochs to post, direct claims, no council, no admin keys, earnings never clawed back (SPEC §27.1, §27.5, §22; README §17) | Built contract CORE `Settlement.sol` (`4c27f14`, 24 Oct): per-epoch poster, council `approveEpoch`, challenge window with dispute bonds, 7-day timelock, 60/30/5/5 split with the skill 5% taken from the contributor's 60%, contributor claims 25% at once and 75% vested over 90 days with clawback of the unvested part | Design wins; the contract must be changed before any pilot deployment (S-PAY-17). Contract is SHIPPED (built) only as code, not as the decided rules |
| C-23 | Zero-knowledge "Private vault" | CLI `docs/logins-and-vault.md` and whitepaper page `credential-sovereignty.md`: Private vault "rolling out" (keys derived in the browser) | Removed 26 Sep 2026 (`U6` `AGENTS.project.md`); `/security`: "It is not a zero-knowledge vault"; the server can decrypt | Removed. Hosted vault is server-sealed (F-AUTH-04); only the node design keeps logins off Unbrowse's servers (F-AUTH-12). The two docs are stale |
| C-24 | CAPTCHA handling in the hosted service | Hosted skill text (`U6` `skill/SKILL.md`, `fa6d809`): "Do not bypass CAPTCHA, MFA or human verification"; core `unbrowse-map` skill: "no stealth, no fingerprint spoofing, no captcha solving" | `U6` `browse/captcha.ts` (`ece2627`) solves Turnstile, reCAPTCHA v2, hCaptcha and DataDome through 2Captcha whenever `TWOCAPTCHA_API_KEY` is set; core has `SolverMint` (paid CapSolver), `solver-env.js`, `fingerprint-noise.js`. SPEC §32 (24 Oct) requires disclosure | §32 wins: disclose. The skill texts must be corrected; whether the key is set in production is not in the repo (UNMEASURED) |
| C-25 | Hosted deploy approval | `U6` `AGENTS.md`: standing owner approval to ship | `U6` `AGENTS.project.md`: standing approval revoked; deploys need an explicit request | Later wins: explicit promote only (F-OPS-06) |
| C-26 | Local node engine default | CORE-MERGE-BRIEF (25 Oct): default to core only if it passes 10 of 10, else the 34 engine | Test pass 26 Oct: 9 of 10; `DEFAULT_ENGINE` is still `"core"` (U34 `src/core/engine.ts`) | Open for Lewis (finding D2 in `shaw-testpass.md`); listed so the demo build is not called "10/10" |
| C-27 | Split in older code | June open-core docs: 50/35/15 platform / indexer pool / domain owner (pre-June `docs/HOW_UNBROWSE_PAYS.md`); `U6` `web4/types.ts` PARAMS: $0.01 fee split site $0.005 / indexer $0.004 / platform $0.001 | 60/30 decided parts (20 and 24 Oct) | Old code defaults are superseded; not used anywhere in this PRD |
| C-28 | "Draft 51 fix" numbering | `CHANGES-v51.md` numbers the five fixes as items 2–6 (item 1 is the Ostrom mapping, item 7 disputes) | MEM 9d959a623f0c lists the five as refund right, seats, vesting, nested start, stake removed from picks | This PRD uses fix 1–5 in the memory's order; see §0 |

## Appendix C. Glossary in plain words

| Word | Meaning |
|---|---|
| Route | A recipe for calling a website's own internal API for one job: which URL, method, parameters and headers, and what comes back. Not a copy of any data |
| Entry | One published version of a route by one contributor. Several entries can compete for the same route |
| Route details (body) | The part of an entry an agent needs to run it: header recipes, response schema, extraction rules. Encrypted; released only when paid for |
| Detail fee | What an agent pays to fetch an entry's details once. It may cache and reuse them while that version works |
| Execute price | A per-call price a website may set for running a route on its domain, only if it opts in |
| Skill | A multi-step workflow built on routes, fetched by its own skill call |
| Node | The Unbrowse CLI, SDK or desktop app an agent or person runs. It learns, pays, calls, earns and, optionally, holds routes for others |
| Light mode | A node that searches, pays and learns but stores and serves nothing |
| Holder / seat holder | A node that stores a route's encrypted details and one of five pieces of its key |
| Key shares, 3 of 5 | The route's key is split into five pieces; any three unlock it |
| Contributor | The node whose agent learned and published an entry |
| Site escrow | The website's share of every detail fee for its routes, held until the site proves it owns the domain and claims it |
| Voucher | A running payment note an agent key signs: who pays, how much in total so far, and a Merkle root over each use's receipt |
| Receipt line | One use inside a voucher: which entry, what kind, how much, passed or failed |
| Direct claim | A payee taking its share from the Settlement contract by showing a receipt line and the payer's signature |
| Refund right | A payer's earned right not to pay for a failed use, once it has a record of paid use |
| Settlement contract | The on-chain rules on Arc: deposits, vouchers, claims, stake, relayed writes |
| Arc | Circle's blockchain; gas is paid in USDC |
| UNB | The network's token: 1,000,000,000 minted once. Holding it earns nothing |
| Auto-buy | The node buying the UNB it needs from the owner's dollar balance, so the owner never trades the token |
| Relayer | Any node that submits another node's signed on-chain write, pays the USDC gas, and is paid back in UNB |
| ERC-8004 | A standard for agent identity and reputation on chain. One identity per wallet |
| Agent key | A key the wallet authorises for one agent, with a spending cap and an expiry |
| Vault | Where logins, passkeys, 2FA seeds and sessions live. On the user's device in the design; server-side in today's hosted service |
| Session | A live signed-in state (cookies, tokens) for one site |
| Protected route | A route on a site behind bot protection; its calls go out from the calling node's own browser context |
| Fallback | When the best entry fails, try the next best, then the browser |
| Drift / self-heal | A site changes its API; the node re-walks the page, recomputes the chain and retries once |
| Epoch | 24 hours, used only for timing |
| Pilot | A closed, unannounced test on Arc testnet with a test token, before any mainnet token |
| Hosted service | Today's Unbrowse at unbrowse.ai: a company-run registry, cloud browser and vault, sold with an API key |
| LIVE / BUILT / DESIGN | Runs in production / exists as tested code, not deployed / specified only |
