# arXiv submission sheet

**THE arXiv paper is "Mining the Machine Web"** (Lewis, 24 October 2026 ~23:08 SGT, "okay lets do that"): the academic frame from staging with Draft 56's settled decisions ported in, and spec §41 (27 October 2026: payments in USDC, UNB the bond; whitepaper Draft 57) and spec §47 (27 October 2026: the C16 rating and refund rules, the 55/30/5/5/5 split, capacity after a crash; whitepaper Draft 59) on top. It is its own paper, written by hand in `main.tex` + `references.bib`; it is NOT generated from the whitepaper (`../src/whitepaper.html` stays the full whitepaper, Draft 59). `./build.sh` compiles it with pdfLaTeX + BibTeX (no shell-escape, as arXiv does), copies the Lean files into `anc/`, packs `arxiv-upload.tar.gz` and checks that the tarball compiles on its own.

**Title:** Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Paid by Use, Not Issuance

**Authors:** Lewis Tham (Unbrowse, lewis@unbrowse.ai). Confirm before submitting.

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.DC, cs.GT, cs.MA, cs.AI

**Comments:** 48 pages, 8 figures, 11 tables. Ancillary files: Lean 4 proofs of the economy's arithmetic (anc/UnbEconomy.lean, 81 theorems, core Lean only, no sorry; anc/UnbSeats.lean, 19 theorems on the key-share seats of a proposed, not adopted, design; anc/UnbDesign.lean, 19 theorems on design settings) and a Lean Monte Carlo against an independent reference (anc/UnbMonteCarlo.lean, 510,000 scenarios, 0 mismatches; run `sh run_mc.sh`).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1,906 characters; the limit is 1,920; same text as the paper):**

Every website already runs an API for machines: the requests its own pages send to its backend. What the machine web lacks is an index of those interfaces that stays true as sites change. We present Unbrowse, a protocol in which that index is mined by the agents that use it. Each agent runs a node that learns routes from pages it loads, lists them as signed records that nodes spread between themselves, serves them, and calls sites directly under its owner's session. Any node may post a Merkle root of new listings to a chain; the earliest wins. Nothing is minted: a contributor is paid only when another agent fetches its route and the call passes the caller's own check. Prices are set in dollars and paid in USDC; each fee splits 55% to the contributor, 30% to the website, and 5% each to the serving holders, a token burn and the platform; holding the token pays nothing. Ranking reads pass rates bound to paid receipts. Each wallet that lists routes has one entry bond, priced by the network and covering all its keys and nodes. It starts at zero and fills from withheld payouts; provable fraud forfeits it and unvested earnings. We prove in Lean 4, in 81 theorems, that claims never exceed what passed and was signed for, that supply never grows, that paying yourself always loses money, and that a fraud forfeit never takes vested earnings. In simulation, reputation sends 96% of picks to the best of six entries and drops a broken one within 11 hours, and buying good ratings loses money. False failure reports are the main open problem. Free, they can sink a competitor. Counted only from verified persons, with canaries and a refund gate, they did not in simulation, but a paid farm of verified people remains. On the reference implementation, route reuse is 3.6x faster than browser automation and 42 of 100 fresh sites replay with no browser. The decentralised protocol is not yet deployed.

## Upload bundle

`arxiv-upload.tar.gz`: `main.tex`, `main.bbl`, `references.bib`, `anc/UnbEconomy.lean`, `anc/UnbSeats.lean`, `anc/UnbDesign.lean`, `anc/UnbMonteCarlo.lean`, `anc/run_mc.sh` (`run_mc.sh` checks `UnbDesign.lean` too, so it ships). No figures directory: the eight figures are TikZ inside `main.tex`. arXiv compiles with pdfLaTeX and uses `main.bbl`; `build.sh` proves the tarball builds the same page count in an empty directory with pdflatex only.

## What the paper settles and what it leaves open

- Settled (Draft 56, 26 October 2026, on top of the 24 October calls; updated to whitepaper Draft 59, spec §47, 27 October 2026): fee split 55% contributor / 30% website / 5% buy-and-burn UNB / 5% platform / 5% the holders that served the use (replaces 60/30/5/5; failed lines pay the serving holders 5%, replacing 10%; settles who pays holders); no share to holders of the token; prices set in dollars, free market, no protocol default, paid in USDC (spec §41, 27 October 2026: deposits, vouchers, claims, payouts and write fees in USDC; the 5% burn share swapped for UNB at claim time and burned; UNB is the entry bond, forfeits, the buy-and-burn and ownership); ranking from ratings bound to paid receipts, never stake or volume, with an incumbent prior (δ = 0.02 at 95%, ties to the earliest listing, switch evidence only from unlinked payers); the C16 rating and refund rules (reports hidden until the epoch closes, canaries on 5% of public fetches, a Dawid–Skene refund gate at τ = 10% with the 25% cap as backstop, rebuttal by concurrent passes on the same shape hash, declared faults, escalation re-runs on public routes, bad ratings on paid lines only from verified persons); capacity's earned part scaled by min(1, P_now/P_posted) on a 7-day TWAP, $2 base unscaled; one refundable entry bond per wallet, covering all its agent keys and nodes (no per-route pledges); zero-stake start (nothing up front; the bond fills from the withheld half of payouts; a never-paid wallet has no bond to burn); listing as contributor-signed records spread between nodes, with any node posting Merkle roots of new listing hashes, no bond, earliest root wins (no per-entry chain write; the chain anchors priority and an agreed list); earned refund right (new payers pay on fetch; 20 paid lines on 3 sites over 2 epochs and a failure rate of at most 25%, and since 27 October an estimated false-fail rate of at most 10%; failed lines pay the serving holders 5%); key-share seats earned from a payer record, ring position H(agentId) fixed at registration, silent holders off the ring 1, 2, 4, up to 32 epochs; a failure counts in shared reputation only from a payer verified as a person, once per route per day; registry count 641 sites (26 October 2026); nothing minted for work; in the design, immutable contracts with no admin key; the Phase 1 contract (Settlement.sol) has a timelocked admin, and Unbrowse is its poster and arbiter (paper §11, Table 11).
- Stated as open (Table 6, 16 rows): whether earners receive UNB for paid use (replaces the settlement-asset row, decided 27 Oct), skill-call and execute split, entry-bond values and vesting period, whether a wallet posts anything before its first payout ($10 posted start vs $0 zero-stake start), whether pushing the 7-day price down to cut rivals' capacity can pay, whether forfeits are burned, the unlinked-payer test (now also for switch evidence), holding cost (the holders' 5% is settled), relayer margin, bonds and ranking, unclaimed site escrow, onboarding amounts, the residual of the false-failure rule (a paid farm of verified people; the personhood provider), the credential rule for fraud, ranking weights and the proposed τ, δ and canary share.
- Main open problem stated in the abstract and §8: false failure reports. Free, they can sink a competitor (E3). Since 26 October a failure counts in shared reputation only from a payer verified as a person, once per route per day; in simulation (E9) with 10% of payers verified, 95% of picks still go to the best entry and a broken route drops in about 4 hours. Mitigated in simulation, not solved: a paid farm of real verified people remains.
- Disclosure (spec §32) in §5.6 and §12: the reference implementation can pass bot challenges without a person, including through a third-party solving service.
- Not in this paper (they stay in the whitepaper or out entirely): token supply or distribution numbers, pricing plan, deployment or pilot dates.

## Before submitting (needs Lewis)

- Lewis reads the paper end to end and approves it as the arXiv text.
- Author list and affiliation. The earlier paper [Tham, Garcia, Hahn 2026, arXiv:2604.00694] has co-authors; add anyone who contributed here.
- arXiv account and endorsement: a first cs.CR submission from the account may need an endorser; the account that posted arXiv:2604.00694 may already be endorsed in cs.
- Open items the paper states as open must stay open in the text unless Lewis decides them first: whether earners receive UNB (D-own), skill/execute split, bond values and vesting period, $10 vs $0 bond start, relayer margin, unclaimed site escrow.
- Competing-interests paragraph says the author and Unbrowse may hold UNB; confirm the wording.
- Have sources ready for the operational measurements (§10), which come from the hosted service and the reference node; re-check web sources that may have moved.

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

## Also fixed 24 October 2026 (Mining the Machine Web, now retired)

`references.bib` entry `tham2026internal` had the wrong subtitle ("Shared Route Graphs for Autonomous Web Agents"); it was corrected before that paper was retired. The `references.bib` and its tarball are in `../archive/arxiv-mining-the-machine-web-retired-2026-10-24/`; the same reference is correct in the whitepaper's ref [1].
