# Consolidation of 26 October 2026

Lewis Tham, 26 October 2026: "there's too many versions across branches, can you consolidate and handle proposals always via PR to staging".

Branch `proposal/unb-consolidated-2026-10-26`, cut from `origin/staging` at 61d43bb (brand guide v2, 24 Oct 23:07 SGT). Every branch ahead of staging was merged into it, by content. Rule for every conflict: **the later dated decision wins; where it is unclear, both readings stay, tagged OPEN** (whitepaper Annex D, spec §40.3, list below). Decision dates from memory-index (Unbrowse 798fb3b73449, Lewis 93b11140254f), CHANGES-v50/v51, spec §31-§37.

Not merged: `analysis/design-variables-2026-10-26` (a run was still working on it; skipped by instruction). Branches are kept, none deleted.

## Result: one version of each document

| Document | File | Version |
|---|---|---|
| Whitepaper (single source of truth) | `src/whitepaper.html`, `unbrowse-whitepaper-v56.pdf` | **Draft 56**, 26 Oct 2026 (next after the highest, 55); `CHANGES-v56.md` |
| Working spec | `notes/unb-spec.md` | §1-§40, no duplicate numbers |
| Economy paper | `src/economy.html`, `unb-economy.pdf` | Draft 43, 26 Oct 2026 |
| arXiv paper "Mining the Machine Web" | `arxiv/main.tex`, `main.pdf`, `arxiv-upload.tar.gz` | 26 Oct 2026 |
| Calculator | `calc/` | defaults = Draft 56 Annex B |
| Proofs | `formal/` | `UnbEconomy.lean` 75, `UnbSeats.lean` 19 theorems, `UnbMonteCarlo.lean`, `run_mc.sh` |
| Sequel paper "Internal APIs Drift" | `paper/` | its own paper, unchanged |
| Superseded drafts, PDFs, changelogs | `archive/` (`archive/pdf/`, `archive/changes/`) | history |

**Current, 27 October 2026.** Whitepaper Draft 58 (`unbrowse-whitepaper-v58.pdf`, `CHANGES-v58.md`; spec §41 USDC is the operating currency, Draft 57, and §42 ownership through bounties, Draft 58); economy paper Draft 45; spec §1–§43 (§43 records the proposal paper); `UnbEconomy.lean` 81 theorems (5 bounty theorems added for §42). The table above is the state at the consolidation. The calculator's defaults are still Draft 57 Annex B and do not model bounties.

## Source branches: what came in

| Branch | Commits | What came in | Merge |
|---|---|---|---|
| `docs/econ-network-2026-10-24` (PR #2, contains all of `docs/economy-2026-10-24` = PR #1) | 23 | Whitepaper Drafts 51-55 (24 Oct), economy Draft 42, arXiv "Mining the Machine Web" reinstated, Phase 1 spec Draft 46, spec §33-§37: split 60/30/5/5, one entry bond per wallet (25 Oct), 4% pool fee, supply 50/30/20, flat 3% company fee, $15k/mo costs, FDRY 12-month reference | f96e508 |
| `whitepaper/v50-ssot` (no PR) | 3 | Its own Draft 50 (drop-in browser positioning, free listing with Merkle roots, zero-stake start, whitepaper as single source of truth, companion docs archived) and Draft 51 (Lewis-approved red-team fixes as rules, Ostrom framing) | 95d0356 |
| `sim/calculator` (pushed state, ba4f95e) | 6 new (+3 shared with v50-ssot) | `calc/`: every paper number, Lewis's questions Q1-Q14, red-team and market re-runs, flywheel F1-F6, map growth, measured rebuild cost; `index.html` sliders | 10961a0, then 6916ec0 (defaults to Draft 56) |
| `proposal/earned-unb-2026-10-26` (PR #3) | 5 | Spec "earned-only UNB with proof-of-stake seats" (proposed), `formal/UnbSeats.lean` (19 theorems), seat checks S1-S4, `sim/rebuild-2026-10-26/` (rebuild cost measured on 35 live sites) | 062e21d |
| `paper/maintenance` (local) | 1 | `paper/`: sequel paper "Internal APIs Drift" (21 pp), no content merge | 7c0c259 |

## Conflicts and how each was resolved

**Draft numbers.** Both lines called themselves Draft 50 and 51 (PR #2's of 24 Oct, v50-ssot's of 26 Oct). Result is Draft 56. Old PDFs: PR #2's v49-v54 sat in `archive/pdf/`; the 26 Oct Drafts 50/51 PDFs went to `archive/pdf/unbrowse-whitepaper-v5{0,1}-ssot-2026-10-26.pdf` (names clashed); v55 to `archive/pdf/`; `CHANGES-v50.md`, `CHANGES-v51.md` to `archive/changes/`.

**Whitepaper (80 conflict hunks: 15 merged word by word, 65 resolved by content).** By topic:

| Topic | 24 Oct line (PR #2, Draft 55) | 26 Oct line (v50-ssot, Draft 51) | Draft 56 |
|---|---|---|---|
| Title, positioning | old title | "A Drop-in Browser for Agents, and a Shared Map..." | 26 Oct (Lewis) |
| Registry count | 703 / 633 | 641 (26 Oct) | 641; the 633 breakdown dropped (not re-measured) |
| Detail fee split | 60/30/5/5, no holder payout on passed lines; skills/execute 90/5/5 (Steve, Lewis approved, 24 Oct) | 60/30/10 kept "open" | 24 Oct: Draft 51 left it open, which is not a decision |
| Failed lines | pay nothing | pay the holders 10% (refund-right rule) | 26 Oct rule kept; interplay **OPEN D-holders** |
| Stake per route | per-route pledges gone; one refundable entry bond per wallet (24/25 Oct) | per-entry listing and holding pledges, starting at zero | one bond per wallet; the 26 Oct zero-stake start fills it from the withheld half of payouts; **OPEN D-bond** |
| Listing | bond-gated listing | free listing: signed listings, Merkle roots, earliest root wins | 26 Oct |
| Refund right, seats, reputation, failure reports, exploration on gaps, stake out of picks | older text | 26 Oct rules | 26 Oct |
| Treasury | paid-volume milestone unlock (24 Oct) | 12-month cliff + 36 months linear (26 Oct, permanent) | 26 Oct beats 24 Oct; team share **OPEN D-team** |
| Supply | 50 / 30 / 20, FDRY 10% folded in, no airdrop | 50/30/10/10 with FDRY airdrop | 24 Oct (26 Oct kept base wording, no new decision) |
| Pool fee, company revenue | 4% (3% at 20,000 DAU); flat 3% of UNB volume | 0.5% (base) | 24 Oct; mechanism **OPEN D-fee3** |
| Prices | dollars, settled in UNB, ~$0.01 suggested, no default | UNB, ~$0.01 illustration | dollars (Lewis 16 and 24 Oct); paid in USDC from 27 Oct (spec §41, Draft 57) |
| Costs, unit economics | §20 "Who pays for the map" ($15k/mo, FDRY reference) | none | kept as §20; fits 26 Oct nested start |
| Cold start, dates | token launch Thu 29 Oct, product 3 Nov | nested start; mainnet token after one measured month of outside payers | product 3 Nov; token date **OPEN D-tge** |
| Token story | routes paid in UNB, a refundable UNB pledge per entry (Draft 56) | "UNB is just a staking token, stakers paid in USDC" (Lewis to Joe Kawai, 26 Oct, verbal) | **OPEN D-story**: one story for paper, landing and talk. **Settled by spec §41 (27 Oct):** prices in dollars, paid in USDC; UNB is the entry bond, forfeits burned, the buy-and-burn and ownership. Wording: "workers are paid in USDC, and lock UNB to be allowed to work", never "stakers paid in USDC" |
| Trial credits | pay nobody | pay holders (base) | 24 Oct |
| Annexes | parameters in §18 | Annexes A-E | 26 Oct structure; 24 Oct values carried into Annex B, decisions into Annex C, OPEN items into Annex D |
| Bounties | in the rules | moved to Annex D as proposal | 26 Oct |
| Earned-only UNB (PR #3) | none | none | Annex D, proposed; spec §39 |

The full per-hunk log was kept in the working notes of the merge; every OPEN tag in the text points to Annex D.

**Companion documents.** v50-ssot archived the spec, the economy paper and every other companion doc ("whitepaper is the single source of truth"). Kept the archive for the Phase 1 spec, one-pager, investor memo, PRD, notes and old sims (`archive/sim/`, including PR #2's `sim/price_market` and `sim/unit_econ`), but restored `notes/unb-spec.md`, `src/economy.html` and `unb-economy.pdf` to live paths, because Lewis asked for one spec and one economy document. The whitepaper still wins where they differ. Restoring any other archived doc: OPEN item 9.

**Economy paper.** Draft 42 (24 Oct) swept to Draft 43 (26 Oct rules, Draft 56 numbers, Lean counts, archived sim paths).

**arXiv paper.** PR #2 retired "Mining the Machine Web" on 24 Oct, then reinstated it the same day (769ada8: "make it the arXiv paper with Draft 55's decisions"); the retired copy stays in `archive/arxiv-mining-the-machine-web-retired-2026-10-24/`. Live `arxiv/main.tex` swept to 26 Oct (641 sites, free listing with roots, zero-stake bond, refund right, seats), Lean table extended with the Draft 50/51 theorems, ancillary files now include `UnbSeats.lean`.

**Spec numbering.** PR #2 had §33, §35, §34, §36, §37 out of order; PR #3 added a second §33; §13 stood before §12. Now: §33 economy decisions 24 Oct, §34 price and market, §35 $15k/3%/FDRY, §36 drift sweep, §37 Draft 55 sweep, §38 the 26 Oct Draft 50/51 rules (new), §39 PR #3 earned-only UNB (was §33; subsections 33.x -> 39.x, references in `formal/`, `calc/`, `sim/rebuild-2026-10-26/` updated), §40 this consolidation and the OPEN list. §12 before §13.

**Lean.** `UnbEconomy.lean`: union of the 24 Oct restatement and the Draft 50/51 additions, 75 theorems. §4b `withheld`/`paidNow` restored so the zero-stake start fills the per-wallet bond; `holderShare` restored for failed lines only; Draft 51's treasury `vested` renamed `treasuryVested` (clashed with claim vesting; also in `UnbMonteCarlo.lean` T9). `UnbMonteCarlo.lean`: PR #3's seat checks S1-S4 appended after T1-T9. `run_mc.sh` checks both proof files. `formal/README.md`: both tables, merged history.

**Brand.** Staging's brand guide v2 (61d43bb, 24 Oct 23:07) is later than PR #2's sweep (22:59), so v2 was kept and PR #2's numbers ported into it: 641 sites (26 Oct), split 60/30/5/5 and 90/5/5, prices in dollars settled in UNB, "no buybacks" replaced (5% is bought and burned). `diagram-fee-split.svg` redrawn as four parts, `diagram-five-step-call.svg` updated, both PNGs re-rendered.

**Calculator.** Defaults were Draft 51 (60/30/10, 0.5% pool fee, no company fee, reserve 10% + FDRY 10%, prices in UNB). Set to Draft 56 Annex B: 60/30/5/5, 4%, flat 3%, reserve 20%, FDRY 0, prices in dollars; each entry keeps the Draft 51 value in `was`. `REPORT.md` and `INPUTS.md` regenerated. The per-route pledge inputs (`pledge.*`) predate the per-wallet bond: OPEN item 10.

**README.** v50-ssot's short README kept as the base, rewritten as a what-is-where map, with a Contributing section: every proposal is a short-lived branch off staging with one PR into staging; agents never push staging or main.

## OPEN: for Lewis to decide

1. **D-holders.** Passed lines pay holders nothing (24 Oct split); failed lines pay holders 10% (26 Oct). Nothing pays holding and serving on passed lines. Calculator N2/E6: with no holder share, keys go unheld. Options: unpaid duty paid from the contributor's 60%; a holding price of its own; a holder share back in the split.
2. **D-bond. Settled 28 Oct by spec §50 (Draft 61):** listing needs no bond (zero-stake start); a holder seat needs the full bond posted (Lean `seats_stake_ge`). A listing wallet short of its bond still has only unvested earnings and withheld claims at stake. Was: post the wallet bond up front ($10 reference, 24 Oct) or start at zero and fill from payouts (26 Oct). Zero start: fraud by a never-paid wallet has no bond to burn; joining-wave costs not measured under it.
3. **D-team. Narrowed 28 Oct by spec §50:** the founder's personal stake comes from the team share of the 29% treasury and investors allocation, vesting 12 + 36; the founder's other 41% is all earmarked for indexers. The team/investor split of the 29% is a cap-table matter. Was: team's 30% = the time-vested treasury, or a dev-wallet purchase at launch, locked.
4. **D-fee3.** Flat 3% of all UNB volume as company revenue vs the pool fee paid pro rata to liquidity providers. Break-even at $0.001 a fetch: 158M fetches flat, 138M at 4% with 100% of liquidity, 217M at 30%. **Narrowed 27 Oct (spec §41), not settled:** with payments in USDC, the pool fee and the flat 3% earn only on bond buys, burns, onboarding sales, cash-outs and trading, not on every call; the company's main income is the 5% platform share, in USDC. The break-even figures above count every payment as pool volume, which no longer happens. Conflict of interest, recorded: a fee on UNB volume must never be a reason to route payments through UNB.
5. **D-tge. Settled 28 Oct by spec §50 (Draft 61):** the token launches on four gates, not a date: 50 or more distinct outside paying wallets in one calendar month, with volume published from claimed receipts; contracts audited and checked against the Lean definitions; a legal opinion on the founder distribution and the buy-and-burn; the §47.4 pilot measures in. Was: token launch Thursday 29 Oct 2026 (24 Oct plan) vs mainnet token only after one measured month of outside payers (26 Oct rule).
6. **Skill split in code.** Settlement branch `feat/split-60-30-5-5` takes a skill's 5% from the contributor's 60%; the paper says 90/5/5.
7. **Bond details.** Re-pricing posted bonds after a UNB crash; what counts as an audited, unlinked payer; claim vesting 14 vs 30 epochs.
8. **PR #3 itself.** Earned-only UNB with proof-of-stake seats (spec §39): proposed, not decided. Would replace 50/30/20 and the "no mint after launch" constitution rule.
9. **Archived companion docs.** Phase 1 spec (Draft 46), one-pager, investor memo, PRD: keep archived (Draft 50) or restore any.
10. **Calculator bond model.** `calc/` still models per-route listing/holding pledges; a per-wallet bond model is not written.
11. **Review.** Economy Draft 43 and the arXiv sweep were written by agents on 26 Oct and are not yet read by Lewis. Known soft spots: economy §9 worked example ($290, $675k) is Draft 42 arithmetic on the 24 Oct up-front bond, unmeasured under the zero-stake start; arXiv says `market_mc.py` was "rerun on 24 October 2026" (not rerun since); `wash_rounds_real_site`, cited in economy Draft 42, never existed in the Lean files and was replaced by `wash_never_free`, `wash_repeated`.
12. **Failed-line pay in Lean.** `claims_bounded` and `failed_lines_pay_nothing` model a failed line as unclaimable; the holders' 10% on failed lines lives in `failedLinePays`, outside that claims model. The papers reconcile the two in prose only. Settles with D-holders.
13. **Treasury vs company burn.** With a 12-month cliff and network break-even at 29 to 54 months in §20's base growth case (10,000 fetches a month growing 25% a month; month 4 on the top-x402-seller anchor), whether the treasury or equity funds the $15k/month is not stated.
14. **D-own (opened 27 Oct by spec §41; settled 27 Oct by spec §42, Draft 58).** Settled: using the map is paid in USDC; growing it is paid in UNB through bounties that buyers fund in USDC, paid out in UNB (90 / 5 / 5) with a reserve match of at most 5%, bounded by the burn as `wash_bound` requires. Still open (§42.3): the match rate, the daily match budget, the deadline range, a minimum bounty, a funder that never fetches, and (found by the Lean proofs) measuring the match on the UNB bought rather than the dollars posted. PR #3's earned-only release stays a proposal.

15. **Spec §50 (28 Oct), still open** (the sabotage part superseded by §51). Onboarding at 50,000 UNB a day or 20,000 (same 20M cap; 20k halves the modelled price effect). Sabotage CoC/PfC below 1.5 from about month 17 even with withholders removed (§50.2); a 200k-UNB floor holds to about month 33. Detection lag of one epoch is assumed.
16. **Spec §51 (28 Oct): serving is a market.** Holder sets, key shares and founder seats are gone, so the §50 sabotage gap no longer applies. Open: re-size the bond (it was sized for seat capture), privacy (the server sees fetches), hosts (bond or record, how named), how fast liveness is detected.
17. **Spec §53 (28 Oct): finding peers and routes by site.** An ordinary node finds a site's listings through the nodes' hash table, keyed by registrable domain, and no longer holds the whole registry; index nodes serve intents that name no site. Peers join from ERC-8004 metadata, enter routing tables only when their identity lists them, and have table positions fixed by their identity's registration (`dht.position_bits`). Values proposed. Open: privacy (a site's providers see who looked it up), load on the peers nearest a popular site, and the grinding cost as `dht.position_bits` changes. The reference node checks admission against a devnet stand-in until it has ERC-8004 identities.
18. **Spec §54 (28 Oct): no x402.** Calls go straight to the site with no protocol payment; the only paid hop is a fetch between nodes, so the protocol has no x402 handshake. Pay on fetch is a USDC EIP-3009 `receiveWithAuthorization` to the Settlement contract, submitted by the server through `payOnFetch` and split at once (R4.30); the payer needs no deposit. Verified on Arc testnet's USDC on 28 Oct. Open: gas per `payOnFetch` against a $0.01 line; R4.28 (whether a server may demand it of a payer with the right) stays OPEN.
19. **Spec §55 (28 Oct): UNB where the reading pack says it belongs.** An identity that changes owner has left: its bond unbonds to the seller and its record stays behind (R6.21). Bounty UNB beyond the bond vests like a claim and fraud forfeits it (R8.11). The earmark releases 1 for 1 only against reviewed reserve bounties; on buyer-funded parts it pays only the match, inside the wash bound, and each release rides on its recorded payout (R9.8). Counting buyer-funded parts paid a self-funding builder $1.776 per $1. Modelled cost: the earmark is 14% distributed by month 48 instead of 75%. Open: whether judged bounties funded from the earmark continue after the first phase (`allocation.earmark_after_phase1`).
20. **Spec §56 (28 Oct; proposed): contests on results.** A reason to stake more than the bond: contest stake, apart from the bond, that a contributor puts against another entry of the same public route; both are re-run and R5.17's test decides; the winner takes the loser's matched stake less a 5% burn. The verdict moves no default. Lean `UnbContest.lean` (13 theorems); `sim/contest-2026-10-28/`. To decide: adopt or not; R5.21's wording ("More stake than the bond does nothing"); who re-runs and the re-run fee (R5.15); barring the site's escrow claimant. In the model, winnings follow skill rather than stake: the most skilled wallets earn about the same at 400k as at 50k.
21. **Spec §57 (28 Oct; adopted, Draft 63): stake backs the market share a wallet earns.** Picks stay by results. A wallet's bond target is `B · max(1, m·F_a/F̄)`: above one bond each, its share of the required stake equals its share of clean fees. A shortfall is withheld (R6.9) and never skipped. Letting stake buy share instead was modelled and rejected: capital-rich wallets with weaker routes took 71% of fees, failed calls rose from 9.2% to 11.0%, and funded copiers took original builders' traffic. Lean `UnbShare.lean` (11 theorems); `sim/stake-share-2026-10-28/`. Adopted with `m` = 1 (proposed; 0.5 is the fallback). Still open: the reference for `F̄` (mean now, or a fee-weighted median, `bond.share_reference`).
22. **Spec §58 (28 Oct; Draft 63).** Settled R6.10: a wallet's target uses the lowest bond price since it joined (Lean `wave_never_raises_target`). Settled the reference: clean fees per filled bond, where each wallet counts as the share of its bond it has filled, at most one (Lean `empty_bond_never_raises_target`, `excess_never_counts`). In a modelled join wave from zero stake, incumbents had 3.1% of claims withheld, against 36% under the mean. Proportionality matches the mean, which the fee-weighted median broke. Documented where UNB demand comes from: the burn scales with calls, and bonds with indexing wallets. The gap list is in §58.4: net UNB flow unmodelled (treasury assumed never to sell), identity sale fix only on `dev` (#11), pool impact of withholding swaps, excess unbonding when the price falls, and the epoch-close recompute and its gas.
23. **Spec §59 (29 Oct; Draft 63): fees count toward the target when claimed.** Owner, 29 Oct 2026: "okay fix it". Counted only once vested, the target trailed claims by a vesting window, so a wallet claiming in large, infrequent batches was judged against its old target. Now a claim counts in `φ_a` when it is made and before its own withholding (R6.22, R6.9), and at each epoch close `B_a` is updated before `φ̄`. Capacity's clean fees still count once vested. Lean: 4 theorems (`batch_never_withholds_less_target`; `UnbShare.lean` 23, 332 in all). Modelled (`run_claims.py`): batching every 30 epochs cut the batching wallets' withholding from 8.1% to 2.2% under the old reading, and raises it to 11.8% under the new one.
24. **Spec §60 (29 Oct; Draft 63): backing another wallet's bond.** Owner, 29 Oct 2026: "o solv it too". New R6.23: a top-up is the wallet's own signed write, and the UNB for it may come from any address. Once posted it is the wallet's: it counts in `S_a`, a fraud proof forfeits it (R6.16), and unbonding releases it to the wallet alone. The contract records no backer and pays a backer nothing; private arrangements are neither enforced nor read. Lean: 3 theorems (`backer_part_forfeited`; `UnbShare.lean` 26, 335 in all).
25. **Spec §61 (29 Oct; Draft 63): unverified entries stay visible and usable; exploration on every route.** Owner, 29 Oct 2026: "what if routes are still visible and usable just tagged unverified". R3.4 now gives `ε` of picks to unverified entries on every intent (it was gaps only), for payers with the refund right, never on state-changing or signed-in entries. New R3.36 (every live entry shown, tagged) and R3.37 (agents may name or retry on unverified entries; a signed-in unverified entry only on same-site hosts). New `ranking.unverified_uses` = 30. Modelled: gaps-only exploration let no better entrant take a default; 5% on every route, 33% within 60 days, failed calls 11.0% to 9.2%.
26. **Spec §62 (29 Oct; adopted, Draft 63): which hosts a route may call for a site.** New R2.27–R2.28; R2.7, R3.37 and R4.17 amended; `routes.binding_window` = 30 epochs. A host's own CORS headers bind nothing (the host is the party under test). Same site under the Public Suffix List, declared by the site (on-chain policy, Related Website Sets, CSP `connect-src`), or seen in use by the client's own browser on the site's own page; observations from other nodes are hints only. Signed-in routes to unbound hosts are refused.
27. **Spec §62.7–§62.9 (29 Oct): host binding measured on 235 pages, gaps filled.** Other-domain data hosts: exact CSP entry 13%, the site's own code 25%, third-party scripts 63%. Declarations alone cover 50% of pages with data calls; the signed-in rule covers 96% of pages counting only the site's own data. R2.27(c) and R2.28 amended, new R2.29, R4.17's host list encoded, new `routes.site_hosts_max`.
28. **Spec §63 (29 Oct; Draft 63): payment points, friction and adoption.** Capacity grows from claimed clean fees (R6.12); sites opt out by robots group `Unbrowse` without DNSSEC (R4.32); burn swaps batched per epoch (R4.6, R4.8); `relay.margin` 10%; no up-front bounty deposit (R8.21). Hosts named by contributors (`hosts.rule`) proposed, awaiting the owner. The calculator's capacity model is known drift.

## Branches folded into `dev`, 28 October 2026

Lewis Tham, 28 October 2026: "reconcile all worktrees and branches and make sure that we have the most latest work in a branch called dev and other branches deleted".

`dev` is `proposal` (c439e12) plus everything no other branch held. Every other branch was then deleted. Their history stays reachable from `dev`, or by commit below.

| Source | What came in | Where |
|---|---|---|
| `notes/arc-standards-protocol-2026-10-28` (PR #10) | Arc standards plan on the protocol spec | `notes/arc-standards-plan.md`, merged |
| local `staging` (ac1ccfd) | Pomerado reuse plan | `notes/pomerado-reuse-plan.md` |
| `docs/features-and-user-stories-2026-10-26` (PR #5, 24cb75e) | Features PRD, written on Draft 51 | `archive/prd/unbrowse-features-and-user-stories-2026-10-26.md` |
| `salvage/2026-10-27-unbrowse-papers` (682f3b9) | Technical paper draft 1 and its refs, outreach and people lists (24 Oct); `UnbSettlement.lean` currency study and the knobs sweep (22 Oct); red team of 20 Oct | `archive/technical-paper-2026-10-24/`, `archive/formal/`, `archive/reviews/redteam-2026-10-20.md` |
| `salvage/…-features` (0ddb027) | PRD working notes | `archive/prd/features-working-notes-2026-10-26/` |
| `salvage/…-econ-1024`, `…-prop`, `…-sim` (89a1b9a, af3ac3d, 862502f) | Agent handoff notes | `archive/handoffs-2026-10-27/` |
| main checkout: stash on 7cf0360 (24 Oct 22:53) and untracked `brand/assets/diagram-peer-network.svg` | "Protocol-first positioning" brand guide draft; brand guide v2 (61d43bb, 23:07) replaced it | `archive/brand/protocol-first-draft-2026-10-24/` |

Not brought in: `notes/arc-standards-2026-10-28` (PR #9, closed); PR #10's note replaces it. `analysis/design-variables-2026-10-26`, `docs/econ-network-2026-10-24`, `docs/economy-2026-10-24`, `sim/calculator`, `whitepaper/v50-ssot` and local `arxiv-mining-machine-web` were already contained in `proposal`. Archived files are history; `protocol/` and `notes/unb-spec.md` win where they differ.

## Checks

Run 26 October 2026 on this branch (Lean 4.35.0 at `~/.elan/bin/lean`, Python 3, node for the JS parity test):

```
$ grep -nwE 'sorry|admit' formal/*.lean
(none)
$ sh formal/run_mc.sh
proofs: UnbEconomy.lean checks (75 theorems)
proofs: UnbSeats.lean checks (19 theorems)
T1 split            200000 prices: 0 mismatches
T2 self-payment     200000 cases: 0 violations; fake fetches of 1 unit or more that cost nothing: 0
T3 one voucher      20000 random vouchers and claim orders: 0 mismatches with the reference
T4 running vouchers 20000 payers (20% signing conflicting vouchers): 0 violations
T5 supply           5000 random sequences of payments, bonds, forfeits and cash-outs: 0 violations
T6 onboarding       5000 days of identities asking for credits: 0 violations
T7 zero-stake start 20000 entries starting at pledge 0: 0 violations; 16500 reached their requirement
T8 refund right     20000 payer records: 0 violations; 4665 held the right
T9 vesting          20000 schedules: 0 violations
S1 ring, exact      105 (N, A) pairs, N = 5..14, all 2^N placements each: 0 mismatches with the proved hypergeometric count
S2 ring, simulated  0 mismatches with the exact law (|z| > 4) or seat sums other than 5R
S3 ground ids       30 ground ids read all 10 target routes in 200 of 200 rings; 0 violations of the fee bound
S4 exact law        from N = 20 up: lowest (A/H)/c = 1.9963, highest c/p = 1.2410
run_mc exit 0
$ python3 -I calc check
CALC_CHECK_PASSED (47 tests, 1 skipped)      # skipped: E1-E9 reproduction, needs CALC_SLOW=1 (~70 s)
$ python3 -I calc all
61 questions re-run; at defaults 33 break, 19 hold, the rest depend.
```

Documents built: `unbrowse-whitepaper-v56.pdf` 87 pages (no `@@` placeholder left); `unb-economy.pdf` 30 pages; `arxiv/main.pdf` 45 pages, 8 figures, 11 tables, no undefined references, abstract 1,897 characters, `arxiv-upload.tar.gz` compiles alone (tectonic; no pdflatex on this machine); `paper/internal-apis-maintenance.pdf` 21 pages. Spec: no duplicate `## N.` section numbers (§1-§40). S3 is a finding, not a failure: ground ids defeat ring placement; the per-seat fee bound holds.
