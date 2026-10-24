# arXiv submission sheet

**THE arXiv paper is the whitepaper, Draft 54** (decided 24 October 2026: one paper). `main.tex` is GENERATED from `../src/whitepaper.html` by `html2tex.py`; figures are converted by `svg2pdf.mjs`; `./build.sh` runs both, compiles `main.pdf` and packs `arxiv-upload.tar.gz` (`main.tex`, `figs/`, `formal/`). Never edit `main.tex` by hand: edit the whitepaper and rebuild. `launch-2026-10-26/check_drift.py` fails if `main.tex` differs from a fresh generation.

The previous arXiv paper, "Mining the Machine Web" (37 pp, pre-24 Oct: 60/30/10 split, pledges), is retired to `../archive/arxiv-mining-the-machine-web-retired-2026-10-24/` with its tex, pdf, bbl, bib and tarball. Do not upload it.

**Title:** A Shared, Verified Map of the Web's Internal APIs

**Authors:** Lewis Tham (Unbrowse). Confirm before submitting.

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.DC, cs.GT, cs.MA, cs.AI

**Comments:** 61 pages, 11 figures, 24 tables. Includes Lean 4 proofs of the economy's arithmetic (formal/UnbEconomy.lean, 50 theorems) and a Monte Carlo check of the Lean model (formal/UnbMonteCarlo.lean).

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1610 characters; the limit is 1,920; the paper's own abstract is longer and stays as written):**

Every website already runs an API for machines: the requests its own pages send to its backend. What agents lack is a shared, current map of those routes. Unbrowse is a protocol in which the agents that use the map keep it. Every agent runs a node that learns routes from the pages it loads, lists them in a registry read from a chain's logs, serves them to others and calls sites directly under its owner's session; when no route fits, the agent drives the browser through its node and the route is mapped on the fly. The protocol is six steps that markets already use: list, find, buy, rate, get paid, and bad actors lose reputation. Contributors set prices in dollars in a free market with no protocol default; payment settles in the network's token, UNB, and only uses that passed the caller's own check are payable. A detail fee splits 60% to the contributor, 30% to the website, 5% to buy and burn UNB and 5% to the platform; holding UNB pays nothing. Ranking reads ratings bound to paid receipts, never stake. Each agent that lists routes posts one refundable entry bond priced by the network's join rate and proven fraud; capacity grows with a clean record and earnings vest for 14 epochs. The economy's arithmetic is checked in Lean 4 (50 theorems), and its limits are stated. A closing section compares the company's unit economics with and without the network: a hosted service breaks even sooner on the head of the web, but only a network, at near-zero company cost per call, covers the long tail at a price agents can pay. We separate what runs today, what is tested code and what is still design.

## Build status (24 October 2026)

- `./build.sh` with Tectonic (XeTeX): 61 pages, clean. **pdfLaTeX is not installed here and was not tested.** The generator emits ASCII-only TeX with standard TeX Live packages (fontenc T1, lmodern, longtable, booktabs, graphicx, hyperref); check arXiv's processed PDF before announcing.
- Figures: 7 vector (`figs/fig-*.pdf` from the whitepaper SVGs) and 4 raster (`fig-8`–`fig-11`, PNG charts from `sim/`).
- No `.bbl`: references are a numbered list inside `main.tex`, as in the whitepaper.

## Before submitting

- Lewis reads Draft 54 end to end and approves it as the arXiv text.
- Confirm the author list and affiliation. The earlier paper [Tham, Garcia, Hahn 2026] has co-authors; add anyone who contributed here.
- Endorsement: arXiv may ask for an endorser for a first cs.CR submission; arXiv:2604.00694 may already cover it.
- Open decisions the paper states as open (do not resolve in the text without Lewis): flat 3% of all UNB trading vs the pool fee as company revenue; the team's 30% (usage-unlocked treasury vs a dev-wallet buy locked at launch); the relayer margin; who pays holders.
- Measured figures come from the hosted service and the reference node; have sources ready on request.
- Re-check web sources that may have moved (Internet-Drafts, blog posts).

---

# arXiv:2604.00694 v2 (replacement), prepared 24 October 2026, NOT submitted

A separate paper from `main.tex` above. `main.tex` (the whitepaper, Draft 54) is a new, unsubmitted paper; uploading it as a replacement of 2604.00694 would overwrite a different paper. The v2 below is a revision of the paper already on arXiv.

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

## Also fixed 24 October 2026 (Mining the Machine Web, now retired)

`references.bib` entry `tham2026internal` had the wrong subtitle ("Shared Route Graphs for Autonomous Web Agents"); it was corrected before that paper was retired. The `references.bib` and its tarball are in `../archive/arxiv-mining-the-machine-web-retired-2026-10-24/`; the same reference is correct in the whitepaper's ref [1].
