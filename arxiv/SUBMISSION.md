# arXiv submission sheet

Upload `arxiv-upload.tar.gz` (built by `./build.sh`; the `.bbl` is included). The source is written for arXiv's pdfLaTeX (ASCII only, standard TeX Live packages) but was test-compiled here with Tectonic (XeTeX), since pdfLaTeX isn't installed; check arXiv's processed PDF before announcing. All three figures are drawn in TikZ inside `main.tex`, so the tarball needs no figure files. The tarball also carries `formal/UnbEconomy.lean`, `formal/UnbMonteCarlo.lean` and `formal/run_mc.sh`, copied from the repository's `formal/` by `build.sh` at each build. They are UTF-8 (Lean syntax) and not part of the TeX build. `lean formal/UnbEconomy.lean` checks the proofs (Lean 4 core, tested with 4.35.0); `sh formal/run_mc.sh` checks them and runs the 450,000-scenario Monte Carlo.

**Title:** Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Paid by Use, Not Issuance

**Authors:** Lewis Tham

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.DC, cs.GT, cs.MA, cs.AI

**Comments:** 37 pages, 3 figures, 10 tables. Includes Lean 4 proofs of the economy's arithmetic (formal/UnbEconomy.lean, 50 theorems) and a Monte Carlo check of the Lean model against an independent reference (formal/UnbMonteCarlo.lean).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1870 characters; the limit is 1,920):**

Every website already runs an API for machines: the requests its own pages send to its backend. What the machine web lacks is an index of those interfaces that stays true as sites change. We present Unbrowse, a protocol in which that index is mined by the agents that use it. Each agent runs a node that learns routes from pages it already loads, lists them in an append-only registry on a chain, holds and serves them for others, and calls sites directly under its owner's session. Mining here is useful work with no issuance. Nothing is minted; a node is paid only when another agent fetches its route and the call passes the caller's own check, split 60% to the node that learned it and 30% to the website it calls; 5% is burned and 5% goes to the software's developer. Ranking reads ratings bound to paid receipts, never stake. A node that lists routes posts one refundable bond priced by the network's join rate; capacity grows with a clean record, not stake; earnings vest for 14 epochs, so the locked token meters the index's paid, working use, not its size. We prove in Lean 4, in 50 theorems, that claims never exceed what passed and was signed for, that supply never grows, that paying yourself is never free (at least 40% lost on a site you do not own), and that a fraud forfeit never takes vested earnings, and we state where each bound stops. In simulation, reputation sends 96% of picks to the best of six entries and drops a broken one within 11 hours, and buying good ratings loses money; free false failure reports, however, can sink a competitor, which we report as the main open problem with the rule we are testing. On the reference implementation, route reuse is 3.6x faster than browser automation, 42 of 100 fresh sites replay with no browser, and a purchase behind bot protection replays over HTTP. The decentralised protocol is not yet deployed.

## Before submitting

- Confirm the author list and affiliation. Reference [Tham, Garcia, Hahn 2026] lists co-authors on the earlier paper; add anyone who contributed here.
- Endorsement: arXiv may ask for an endorser for a first submission to cs.CR. Your earlier paper (arXiv:2604.00694) may already cover it.
- Measured figures in Section 11 come from the hosted service and the reference node; the paper says sources are available on request. Have them ready, along with `sim/market_mc.py`, which the paper says reproduces Table 7 exactly.
- Proposed rules the paper presents as proposed, not adopted: the personhood-gated complaint rule and the other fixes in Section 9 (spec §29), and private payments in Section 5.5 (spec §31). Confirm or change them before submitting, or keep them labelled as proposed.
- The bibliography's web sources were checked on 24 October 2026. Re-check any that may have moved, especially the Internet-Drafts and blog posts.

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
- Ancillary file `anc/coverage_model.py`: standard-library Python, a self-contained subset of the repository's `sim/unit_econ/unit_econ.py` with the same inputs and formulas and no payment-network terms; it asserts its numbers match `unit_econ.py`'s `out.json` when run inside the repository.

## Before replacing

- Co-author sign-off (Garcia, Hahn).
- The 37/726 MCP probe and the 425-site survey are unpublished authors' measurements; have the raw rows ready if a reader asks.
- Check arXiv's pdfLaTeX output of v2 before announcing; it was compiled here with Tectonic only.

## Also fixed 24 October 2026 (Mining the Machine Web)

`references.bib` entry `tham2026internal` had the wrong subtitle ("Shared Route Graphs for Autonomous Web Agents"); now the real title. `main.pdf` and `main.bbl` were rebuilt with Tectonic directly; `arxiv-upload.tar.gz` was deliberately not regenerated, so it still carries the old `.bbl`. Run `./build.sh` (no argument) to refresh it before that paper is submitted.
