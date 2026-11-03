# arXiv submission sheet

**THE arXiv paper is "Mining the Machine Web"** (Lewis, 24 October 2026, "okay lets do that"). Trimmed on 29 October 2026 (branch `docs/restructure-2026-10-29`) from 56 pages and about 30,000 words of prose to 21 pages and about 9,200 words, appendices included (body about 6,700 words of prose), on the structure of `../papers/whitepaper.md`: one mechanism per section, the argument in the body, evidence in the appendices, the token in one section near the end. The design history, the full parameter and open-item tables, the long theorem and simulation tables, the Phase 1 trust table and figure, and the full contract interface were cut; the paper points to the protocol specification for every rule and number, and the protocol wins where they differ. It is its own paper, written by hand in `main.tex` + `references.bib`, not generated from the whitepaper. `./build.sh` compiles it with pdfLaTeX + BibTeX (no shell-escape, as arXiv does), copies the Lean files into `anc/`, packs `arxiv-upload.tar.gz` and checks that the tarball compiles on its own. **Run `./build.sh` before uploading:** the trim was checked with Tectonic only, and the committed `main.bbl` predates it (it still lists references the trimmed text no longer cites).

**Title:** Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Paid by Use, Not Issuance

**Authors:** Lewis Tham (Unbrowse, lewis@unbrowse.ai). Confirm before submitting.

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.DC, cs.GT, cs.MA, cs.AI

**Comments:** 26 pages, 4 figures, 7 tables. Ancillary files: Lean 4 proofs, core Lean only, no sorry: anc/UnbEconomy.lean (99 theorems: the split, self-payment, claims, the retired bond price, vesting and forfeit, supply, bounty self-dealing, the retired bounty matches, and the retired refund right and onboarding credit), anc/UnbLaunch.lean (209: the launch allocation, the team and treasury locks, the reserve's builders part and bounty budgets (retired), reserve and onboarding budgets, free failures within a cap, the bond in UNB, the off-ranking schedule, serving as a market), anc/UnbPool.lean (26: stake on routes and the route pool of spec §71, and the stake-only bond of spec §85), anc/UnbVerify.lean (49: verifiers, delegation and the backing forfeit of spec §73, with its red-team amendments, §73.5, and the leaked-credential path, §73.7), anc/UnbShare.lean (26: the bond target of spec §57–§60, retired by §71 and kept as history), anc/UnbDesign.lean (19: design settings), anc/UnbSeats.lean (19: seats of an earlier design, kept as history); 447 theorems in all. A Lean Monte Carlo against an independent reference (anc/UnbMonteCarlo.lean, 821,000 scenarios: 510,000 on the economy, 311,000 on the launch rules, some on retired rules; it does not cover the route pool, verifiers or the free-failure cap; 0 mismatches; run `sh run_mc.sh`).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1,897 characters; the limit is 1,920; same text as the paper):**

Every website runs an API for machines: the requests its own pages send to its backend. Agents lack an index of those interfaces that stays true as sites change. We present Unbrowse, a protocol in which the agents that use the index build it. Each agent runs a node that learns routes from the pages it loads, lists them as signed records, and calls sites from its owner's machine under its owner's session. The map lives on the nodes, torrent-style: a hash table keyed by site finds a site's listings, any node that holds a route may serve it, and callers check what they receive against a content hash, so the network runs no servers of its own. Nothing is minted. A contributor is paid only when another agent fetches its route, in USDC, and a failed use is free within a cap of a quarter of the caller's uses. Each fee splits 55% to the contributor, 30% to the website, and 5% each to the serving node, a token burn and the platform. Ranking reads pass rates on paid use, never stake. The token, UNB, prices identities through one bond per wallet, filled from withheld earnings; staked on routes its wallet keeps checking, the bond earns a pooled 30% of their contributor share, and bounties for missing routes pay out in it. We prove in Lean 4, in 439 theorems, that claims never exceed what passed and was signed for, that supply never grows, that paying yourself always loses money, and that a fraud forfeit never takes vested earnings. In simulation, reputation sends 96% of picks to the best of six entries and drops a broken one within 11 hours. False failure reports are the main open problem: counted only from verified persons they did not sink a competitor, but a paid farm of verified people remains. On the reference implementation, route reuse is 3.6x faster than browser automation and 42 of 100 fresh sites replay with no browser. The token is live; the network is not yet open.

## Outline

1 Introduction · 2 System model and goals · 3 Mining routes (Prop. 1, discovery paid once per version) · 4 The map, stored by its users (listings and roots, the site-keyed hash table, seeders, admission, liveness; Figure 2) · 5 Selection (reputation, ranking, the switch test, exploration, checks that need no raters) · 6 Payment (vouchers, the split, Prop. 2 claims, free failures within a cap, Prop. 3 participation; Figure 3) · 7 The token and the entry bond (Eq. 3 price, Eq. 4 the route pool and its verifiers, Prop. 4) · 8 Bounties and launch (Table 1 allocation) · 9 Security analysis (Prop. 5 self-payment, false failures, the client, Table 2 threats) · 10 Evaluation (measurements, simulation with Figure 4, Lean with Table 3) · 11 Related work (Table 4) · 12 Limitations · 13 Conclusion. Appendices: A Measurements (Table 5), B Simulations (Tables 6–7), C Proofs, D Design rationale, E Contract sketch. Figure 1 (system overview) sits in §2.

## Upload bundle

`arxiv-upload.tar.gz`: `main.tex`, `main.bbl`, `references.bib`, `anc/UnbEconomy.lean`, `anc/UnbSeats.lean`, `anc/UnbDesign.lean`, `anc/UnbLaunch.lean`, `anc/UnbShare.lean`, `anc/UnbPool.lean`, `anc/UnbVerify.lean`, `anc/UnbMonteCarlo.lean`, `anc/run_mc.sh` (`UnbLaunch.lean`, `UnbShare.lean` and `UnbPool.lean` import `UnbEconomy.lean`, and `UnbVerify.lean` imports `UnbPool.lean`; the bundled `run_mc.sh` leaves out the repository's proposed `UnbContest.lean`, spec §56). No figures directory: the four figures are TikZ inside `main.tex`.

## Spec decisions the paper reflects

- §41–§51: payments in USDC and UNB as the bond; the 55/30/5/5/5 split, with the serving share burned on a failed line under the refund right (replaced by free failures within a cap, §70); the rating and refund rules (hidden reports, canaries, the Dawid–Skene gate, rebuttal, declared faults, re-runs, shared failures only from verified persons); the bond in UNB with no dollar anchor (floor 50,000, opening 250,000); the 20% reserve (the 51/20/29 allocation of that time is superseded by §65 and §66); the token gates (now gates for opening the network, §70; three since the outside-wallet gate was removed on 31 October 2026); serving as a market with no seats.
- §52–§53: the map stored peer to peer, torrent-style, with seeders checked by content identifier and no network infrastructure; listings found by site through a Kademlia table, positions bound to identity registrations (BEP 42 style), no bootstrap list (§4).
- §54: no x402 (§6). Its pay-on-fetch rule, a USDC EIP-3009 authorisation the settlement contract split at once, was removed by §79 (2 November 2026): a payer pays only by voucher against a deposit.
- §55: a moved identity has left; bounty UNB vests for 14 epochs; the earmark released only against judged reserve bounties (retired by §80, 2 November 2026).
- §65, §66: Unbrowse 40%, builders 30%, liquidity 10% (superseded by §68).
- §68: rewards reserve 10% (since §80 it pays no bounty; its remaining role is open), treasury 5% + 10% locked 3 and 6 months, team 8% locked 3 months, no airdrop, public launch pool 67% (proposed); team launch buy up to 7% disclosed; 4% trade tax proposed, to Unbrowse.
- §57–§60: stake backs earned share, base price the lowest since joining, reference per filled bond, claims counted when made, top-ups with no recorded backer. The bond target was retired by §71; the base price and top-ups stay (§7).
- §71 (adopted 31 October 2026): stake is the bond, assigned to routes; at each claimed passed line Settlement pays 70% of the contributor share to the serving entry and pools 30% for the route's stake, pro rata, gated at 20 passed lines (Eq. 4, Prop. 4(d)); withholding fills only to the base price; picks never read stake. Stake counts from the epoch close after it is added and stops when the wallet leaves; pool earnings become claims when collected. Its costs are stated in §7: Settlement is redeployed. §73 replaces the gate (below).
- §73 (adopted 31 October 2026): the route pool pays verifiers, stake counting only while its wallet served the route or paid a claimed check on it in the last 4 epochs (a payer may claim its own check); anyone may stake on any route; delegation with a commission replaces partner bonds; a fraud proof pays its submitter 25% of the fraudster's own bond and burns the rest, burns all stake backing the route (never a backer's whole bond) and marks the backers for 90 epochs (Eq. 4, Prop. 4(e), Table 2). §73.5 (red-team amendments, adopted the same day): only backers whose checks went through the fraudulent entry lose stake, capped at 10 times the fraudster's own bond, the submitter not exempt; checks must pay another identity's entry its listed price and may come from a fresh payer wallet; proofs are committed, then revealed; a credential leak or a self-retracted version spares backers; a juror vote can only release frozen stake; stake taken off a route cools 30 epochs.
- §74 and §75 (adopted 31 October 2026): a node may verify by use, staking where its agent pays; adoption runs local first, then sign-in with an email, Google or a wallet holding USDC on Arc alone (the app registers the ERC-8004 identity unseen), then earning by a switch, with routes local until sign-in (§2, §4, Appendix D). Content-addressed serving is stated with its reasons and limits (§4), and Appendix D tabulates each mechanism's problem, alternative and evidence.
- §73.7 (adopted 31 October 2026): leaked credentials are prevented (placeholders from the vault, a pinned scan before listing), detected by verifiers, proven by a zero-knowledge proof against a pinned detector without revealing the credential, and taken down with an event naming the site's domain; the leaker's bond is the only penalty; the content identifier hashes the exact canonical bytes, settling R2.5 (§4, §5, Prop. 4(e), Appendix D).
- §76 (adopted 1 November 2026): no sponsor and no faucet; every write is paid by its writer in USDC, which is Arc's gas and which payers already hold; an earner-only wallet needs a few cents once for its identity, and listing needs no gas (§4, §8, Table 2, Appendix D).
- §80 (adopted 2 November 2026): bounties are stakes any UNB holder posts, released only by the poster's own paid call at the route's fee whose signed line names the stake and the report (§84, 3 November 2026, after the contracts audit); half goes to the builder (5% burned and 5% to the platform out of it), the rest stays staked in the poster's name; silence on a report past 30 epochs burns the stake; no judge, no reserve bounty pool, no founder path (§7).
- §85 (owner, 2 November 2026): the bond is stake only, from zero: exactly the UNB a wallet has staked on routes, with no price, opening price, floor or join-rate rule; half of every claim and the builder's part of a bounty are staked on their routes; a fake identity has no stake, so it earns no pool fees and backs nothing (the token section, the bond proposition and the Lean table).
- §79 (adopted 2 November 2026): no relayer and no pay on fetch; every write is sent by its writer, which pays its own gas; the `burnBatch` caller keeps its repayment at gas plus a margin (§6, Appendix E).
- §61: unverified entries shown and tagged, exploration on every intent (§5).
- §62: hosts bound to the site by registrable domain, the site's declaration or the client's own observation; measured on 235 pages (§9.3).
- §63: capacity counted when claimed, the robots opt-out, `burnBatch`, no up-front bounty deposit (§6, §7, §8). Its 10% relayer margin is, since §79, the `burnBatch` caller's repayment margin.
- §67: UNB's value described through its mechanism (stake, burn, fixed supply, use); "holding earns nothing" and "pay never depends on stake" dropped, the rule that stake buys no picks kept (§7).
- §70: UNB live on Arc mainnet in its public pool, 18 decimals, launched before the audit and legal opinion, which now gate opening; failed calls free within a 25% cap of max(n, 20) lines; routes shared by default; onboarding paid by Unbrowse in USDC (later removed: the fee credit in §72, the sponsor in §76); core infrastructure beside the call path; no launch partner named (§6, §7, §9).
- §72: no fee credit; the sponsor paid new nodes' gas in USDC, until §76 removed it (§8). 31 October 2026: the outside-wallet gate is removed, so the network opens on three gates (§8).
- §56 (contests) is proposed and not in the paper.

## Stated as open or as limits

False failure reports by a paid farm of verified people (the main open problem); the unlinked-payer test; serving cost and liveness reporting; a bond's dollar value after a crash (×0.21, modelled under the retired priced bond); the cost of verifiers' checks and the redeploy the pool needs; net UNB flow through the pool; privacy of receipts and fetches; the founder as the main trust point at launch; the permissioned chain and freezable USDC; immutability; site terms and automatic challenge passing (disclosed in §9.3); whether judged bounties continue after year one. The paper points to the protocol specification for the rest (skill split, unclaimed escrow, vesting and other proposed values).

## Before submitting (needs Lewis)

- Lewis reads the trimmed paper end to end and approves it as the arXiv text.
- Run `./build.sh` to regenerate `main.bbl` and the tarball with pdfLaTeX, and check the page count it reports.
- Author list and affiliation. The earlier paper [Tham, Garcia, Hahn 2026, arXiv:2604.00694] has co-authors; add anyone who contributed here.
- arXiv account and endorsement: a first cs.CR submission may need an endorser.
- Confirm the competing-interests wording (the author and Unbrowse may hold UNB).
- Have sources ready for the measurements in Appendix A, which come from the hosted service and the reference node.

---

# arXiv:2604.00694 v2 (replacement), prepared 24 October 2026, NOT submitted

A separate paper from `main.tex` above. `main.tex` ("Mining the Machine Web") is a new, unsubmitted paper; uploading it as a replacement of 2604.00694 would overwrite a different paper. The v2 below is a revision of the paper already on arXiv.

**Upload:** `arxiv-upload-v2.tar.gz` (built by `./build.sh v2`; contains `00README.json`, `unbrowse.tex`, `anc/coverage_model.py`). Use arXiv's *Replace* on 2604.00694, not a new submission. `arxiv-upload.tar.gz` is untouched by this build.

**Source:** `internal-apis-v2/unbrowse.tex`. Base is the v1 source as downloaded from `arxiv.org/e-print/2604.00694v1` on 24 October 2026, kept unmodified as `internal-apis-v2/unbrowse-v1.tex` (`diff internal-apis-v2/unbrowse-v1.tex internal-apis-v2/unbrowse.tex` shows every v2 change). v1 was processed with pdfLaTeX (TeX Live 2025, per `00README.json`); v2 was test-compiled here with Tectonic only: 18 pages (v1: 17), no undefined references. Non-ASCII characters are unchanged from v1 and sit in comments.

**Title (unchanged):** Internal APIs Are All You Need: Shadow APIs, Shared Discovery, and the Case Against Browser-First Agent Architectures

**Authors (unchanged):** Lewis Tham, Nicholas Mac Gregor Garcia, Jungpil Hahn. Confirm both NUS co-authors approve the replacement before uploading.

**Comments field (suggested):** v2: adds Section 4.4, a cost model of coverage for drop-in agent web interfaces (single hosted indexer vs shared discovery); model script as ancillary file. 18 pages.

## v2 changelog

- **New Section 4.4, "Coverage Economics of a Drop-In Interface"** (`\label{sec:coverage}`), with Equation 3 (expected latency as a mix of route hits and browser misses, using v1's 950 ms / 3,404 ms means) and Table 2 (coverage under three discovery models). Argues: a drop-in, browser-replacing interface needs near-total, fresh coverage; publisher-written interfaces cover little (37 of 726 reachable Tranco top-1,000 sites ran an MCP server on 1 Oct 2026; 59.5% of 425 surveyed sites had no official API, 85% none covering the task; authors' measurements, footnoted as not part of the v1 benchmark); a single hosted indexer covers only sites whose demand pays their upkeep (about 4,045 sites and 38% of calls back to the browser at $0.001, 166 sites at $0.0001; $481k a month for 10^6 sites); shared discovery inside agents' own sessions makes coverage follow demand (about 1.5% misses at 31M calls, 0.15% at 10x). All modelled; a "Limits" paragraph lists which inputs are assumptions. Research tone; no token or payment-network content.
- Abstract: one added sentence describing the v2 section. Contributions: one added item.
- `\label{sec:related}` and `\label{sec:design}` added for cross-references.
- Two references added: Le Pochat et al., Tranco (NDSS 2019); Breslau et al., Web caching and Zipf-like distributions (INFOCOM 1999).
- Ancillary file `anc/coverage_model.py`: standard-library Python, a self-contained subset of the repository's `archive/sim/unit_econ/unit_econ.py` with the same inputs and formulas and no payment-network terms; it asserts its numbers match `unit_econ.py`'s `out.json` when run inside the repository.

## Before replacing

- Co-author sign-off (Garcia, Hahn).
- The 37/726 MCP probe and the 425-site survey are unpublished authors' measurements; have the raw rows ready if a reader asks.
- Check arXiv's pdfLaTeX output of v2 before announcing; it was compiled here with Tectonic only.

## Also fixed 24 October 2026 (the first "Mining the Machine Web" draft, retired that day; the title and frame were reinstated the same evening, see line 3)

`references.bib` entry `tham2026internal` had the wrong subtitle ("Shared Route Graphs for Autonomous Web Agents"); it was corrected before that paper was retired. The `references.bib` and its tarball are in `../archive/arxiv-mining-the-machine-web-retired-2026-10-24/`; the same reference is correct in the whitepaper's ref [1].
