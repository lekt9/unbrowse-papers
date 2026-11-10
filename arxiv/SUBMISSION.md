# arXiv submission sheet

**Status (11 November 2026): rewritten, not submitted.** `main.tex` was rewritten from scratch on 11 November 2026 for the route-coin design (`protocol/spec/` and `protocol/params.toml` as of 10 November 2026, and `../papers/` rewritten that day). `main.pdf`, `main.bbl` and `arxiv-upload.tar.gz` were rebuilt from it. Nothing has been uploaded, and submitting needs Lewis's word.

**THE arXiv paper is "Mining the Machine Web"** (Lewis, 24 October 2026, "okay lets do that"). The main title stays; the subtitle "Paid by Use, Not Issuance" was replaced, since the new mechanism is that users' stake sets rank. The paper follows the house structure (`../papers/STRUCTURE.md`): problem, model and goals, one mechanism per section, contract or client, threat model and security analysis, evaluation, related work, limits, conclusion, with the evidence in appendices. It is its own paper, written by hand in `main.tex` + `references.bib`, not generated from the whitepaper, and it makes the whitepaper's argument in academic form. Every protocol number matches `protocol/params.toml` (Appendix C lists them with their status); every model number was printed on 11 November 2026 from a named report in module `coins_current` of the Quint model and matches its README's section "The design of 10 November". The protocol specification wins where the paper differs.

`./build.sh` compiles it with pdfLaTeX + BibTeX (no shell-escape, as arXiv does), copies the Quint model into `anc/` from `QUINT_DIR` (default `~/unbrowse-work/quint-coins-2026-11-09/unbrowse-settlement/spec/coins`, core commit 6a6595b80), packs `arxiv-upload.tar.gz` and checks that the tarball compiles on its own. **The rewrite was built with Tectonic 0.17 only** (pdfLaTeX is not installed on the machine it was written on): 24 pages, no undefined references, no overfull boxes. Run `./build.sh` once with real pdfLaTeX before uploading.

**Title:** Mining the Machine Web: A Peer-to-Peer Index of Websites' Internal APIs, Ranked by the Stake of Its Users

**Authors:** Lewis Tham (Unbrowse, lewis@unbrowse.ai). Confirm before submitting.

**Primary category (suggested):** cs.CR (Cryptography and Security)
**Cross-lists (suggested):** cs.DC, cs.GT, cs.MA, cs.AI

**Comments:** 24 pages, 2 figures, 11 tables. Ancillary files: the Quint model of the route-coin contracts and the client's rank (anc/coins.qnt, Quint 0.33.1; module coins_current is the design and nine modules switch one open choice each), the script that runs every reported result (anc/check.sh), and anc/README.md. The evaluation is random simulation of that model: not a proof, not exhaustive model checking, and not a measurement of a live network.

**License (suggested):** CC BY 4.0

**Abstract (plain text for the form, 1,709 characters; the limit is 1,920). It is the abstract of `main.tex`, with `\unb{}` written UNB, `$\times$` written x and `{,}` written as a comma:**

Every website runs an API for machines: the requests its own pages send to its backend. Agents that call it directly skip a slow, costly browser, but a shared map of those APIs rots each time a site changes, and whoever keeps it right pays for everyone. We present Unbrowse, a protocol in which the agents that use the map keep it. Each agent runs a node that learns routes from its owner's browsing and lists them as signed records; a route body is named by its hash, and any node that paid for it may serve it. Agents pay in USDC, once per body, at a price its lister sets, and each passed fee splits 65% to the route, 30% to the website and 5% to buy and burn the UNB token. Each route body has its own coin, traded against UNB on a curve, and every paid fetch buys that coin and stakes it for the payer. A payer's stake counts toward the route's rank only while its own latest paid call on the route passed, so when a site changes, the route's users take their stake out of its rank by using it, and a fix, a new body with its own coin, gains rank with each fetch until it overtakes. Rank is the geometric mean of that counted stake and the coin's market cap. In random simulation of a Quint model, twenty invariants held on ten variants over 2,000 traces of 20 steps, and in a staged scenario with coarse sizes a fix fetched by a broken route's four users overtook it at its sixth fetch; this is simulation, not proof, and no live network has been measured. Rank can be bought by locking capital, and a far larger copy of a working route can out-earn backing it; we state both as accepted costs. A learned route answers 3.6x faster than browser automation. The token is live; the network is not yet open.

## Outline of `main.tex`

1 Introduction (the problem, measured; contributions; status labels) · 2 System model and goals (objects, parties, assumptions A1 to A4, goals G1 to G7; Figure 1, system overview) · 3 Learning and listing routes (Prop. 1, discovery paid once per version; Prop. 2, when an agent uses the network) · 4 Storing and serving the map (the site-keyed hash table, seeders checked by hash, admission, liveness) · 5 Paying once (vouchers, the mechanical check, free failures within a cap, Eq. 1 the 65/30/5 split) · 6 Route coins (one coin per body, launch, curve and graduation, stake and checks) · 7 A fetch pays the stake before it, then buys (Prop. 3) · 8 Rank and the pick (counted stake, valuing stake, Eq. 2 $S = \sqrt{Q \cdot M}$, Prop. 4 splitting buys nothing, the pick) · 9 Breaks and replacement (Figure 2, the fix overtaking) · 10 Bounties · 11 The token (Table 1 allocation) · 12 Contract or client (Table 2) · 13 Threat model and security analysis (Table 3 priced attacks; the accepted costs F4, F18, F13, insider exit, wash-steered release, unlimited bounties) · 14 Evaluation (measurements of real sites; the Quint model and what it is not; invariants; Table 4 properties that fail by design; reachability; Table 5 scenarios; what the evidence supports) · 15 Related work · 16 Limitations · 17 Conclusion · Competing interests · Reproducibility. Appendices: A Measurements (Table 6), B The route-coin model (Table 7 modules, Table 8 the twenty invariants, Table 9 a fetch pays the stake before it, Table 10 the capital copy, F18), C Parameters (Table 11).

## Upload bundle

`arxiv-upload.tar.gz`: `main.tex`, `main.bbl`, `references.bib`, `anc/coins.qnt`, `anc/check.sh`, `anc/README.md`. `anc/coins.qnt` is byte-identical to the model at core commit 6a6595b80 (the comment fixes of 11 November 2026). No figures directory: both figures are TikZ inside `main.tex`. `references.bib` holds only the 46 entries the paper cites.

## Decisions the paper reflects

Graph node ids and spec rule ids, as in `protocol/spec/` of 10 November 2026.

- Route coins are the only contract design (`decide.route-coins-only`, `decide.route-coins`); they ship as a new deployment peers move to by choice (`deploy.new`).
- No bond, no withholding, no fraud proofs, no execute prices, no skills, no server bond, no repairs (`bond.none`, `fraud.none`, `execute.none`, `skills.none`, `decide.no-server-bond`, `route.replace`, `decide.no-repairs`).
- Each passed fee splits 65% route, 30% website, 5% burn; server and platform 0 (R4.1, R4.2, `decide.one-part-to-stake`); the burn is a batched buyback, disclosed as one (R4.6, R4.7); site escrow and its claim (R4.13, R4.14, R4.15); failed lines free within the cap (R4.20, R4.21, R10.4).
- Pay once per body, call free after (R3.12); the mechanical check decides payment, no ratings (R3.17, R3.18, R3.21); listers set prices, no suggested price, floor at the smallest unit (R3.30, R3.33).
- Listing is free and launches no coin; sharing by default after 3 days or 5 runs (R2.15, R2.14a); credit to the earliest root (R2.17, R2.18); a credential never reaches a recipe (`credential.never`, `decide.no-credential-leak`); hosts bound to the site (R2.27, R2.28).
- Serving by anyone who paid, checked against the hash, unpaid and unbonded; liveness by doubling off-ranking (R7.18, R7.19, R7.21, R7.12, `decide.seeding-natural`).
- One coin per body, OpenZeppelin ERC-20, Clank curve, graduation, no expiry, snipe tax (`coin.per-entry`, `build.oz-erc20`, `build.clank`, `coin.launch`, `coin.curve`, `coin.graduate`, `coin.no-expiry`, `coin.snipe-tax`).
- A fetch pays the stake before it in USDC, then buys and stakes the coin for the payer; no lister cut (`coin.fetch-pays`, `coin.fetch-buys`, `coin.fetch-stakes`, `coin.split`, `coin.holders-share`, `decide.fetch-buys`, `decide.split-by-stake`); checks recorded once and never lapsing (`coin.check`, `decide.coins-keep-91`).
- Rank $S = \sqrt{Q \cdot M}$ with counted stake, collateral at the lower of TWAP and sale value, last out, chosen exit delay, no identity weight and no clock (`rank.score`, `rank.counted-stake`, `rank.collateral`, `rank.twap-cap`, `rank.last-out`, `rank.exit-delay`, `decide.users-stake-no-weight`, `decide.rank-cap-no-clock`, `decide.rank-collateral`); the pick in proportion to rank with a 5% exploration share (`rank.pick`, R3.4).
- Bounties as limit orders, released by the poster's confirmation or by use capped at 5% (`coin.bounty-launch`, `coin.bounty-confirm`, `coin.bounty-by-use`, `coin.bounty-limit`, `decide.bounty-cap-five`); the founder posts as an ordinary poster (R8.12).
- A far larger copy of a working route out-earning backing is accepted as competition (`decide.capital-copy-accepted`).
- Supply, allocation, locks, the team's launch buy and the 4% trade tax to Unbrowse (R9.1, R9.3, R9.4a, R9.12, R9.28a); contracts with no owner or admin, change only by redeployment (R10.3, R10.14).

## Stated as open or as limits in the paper

- The evidence is a coarse Quint model under random simulation: no proof, no exhaustive check, no live measurement; the coin contracts are unaudited and unproved; earlier runs found coins covering fewer calls than other designs, not rerun (`open.coins-evidence`).
- The model departs from the spec in four places: no swap fee on its UNB pool (the spec's pool charges 4%), a burn buffer it never swaps, a one-day rank window against `rank.price_window` of 72 hours, and an exit-delay scaling of d/(d + median) where `open.exit-delay-scale` is open.
- Accepted costs: rank bought by locked capital (F4), a far larger copy out-earning backing (F18), a silent holder keeping a broken route ranked (F13), insider exit, wash calls steering release by use, unlimited bounties front-run.
- Open rules: `open.latest-call-rule`, `open.exit-delay-scale`, `open.rank-window`, `open.curve-depth`, `open.graduation`, `open.coin-unb-capture`, `open.coin-wash-calls`, `open.coin-bounty-site`, `open.signed-in-route`, `open.fail-keep-body`; the constitution change awaits review (`open.steefpls-review`).
- Privacy of receipts and fetches; the founder as the main trust point (R11.12, R11.13); securities exposure of staking income on a traded coin (`open.counsel`); the token's launch before the audit and legal opinion that gate opening (R11.8); site terms; immutability.

## Before submitting (needs Lewis)

- Lewis reads the rewritten paper end to end and approves it as the arXiv text, and gives his word to submit.
- Build once with real pdfLaTeX via `./build.sh` (only Tectonic was used for the rewrite), and check the page count it reports against the 24 pages above and the comments line.
- Confirm the competing-interests wording: the 1% coin trade fee goes "to the platform" (`coin.curve`, R1.10), and the spec does not say the platform is Unbrowse.
- Author list and affiliation. The earlier paper [Tham, Garcia, Hahn 2026, arXiv:2604.00694] has co-authors; add anyone who contributed here.
- arXiv account and endorsement: a first cs.CR submission may need an endorser.
- Have sources ready for the measurements in Appendix A, which come from the earlier hosted service and benchmark harness and are internal, except the 94-domain benchmark and WebArena.
- If the model changes again, set `QUINT_DIR` to its directory and rerun `./build.sh`, so `anc/` matches the numbers in the paper.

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
