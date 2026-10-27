# Unbrowse papers

**The whitepaper is the single source of truth.** `src/whitepaper.html` (Draft 58, 27 October 2026), built to `unbrowse-whitepaper-v58.pdf`. Every rule, number, decision and open question lives there:

- Parameters: Annex B. Decisions and what they replaced: Annex C. Open decisions and proposals: Annex D. Pilot, measurement and Arc operations: Annex E.
- Text marked **Proposed** or **OPEN** is not adopted, on any branch.
- If anything outside the whitepaper disagrees with it, the whitepaper wins.

Draft 58 applies spec §42 (27 October 2026): using the map is paid in USDC, growing it is paid in UNB through bounties that buyers fund (USDC escrow, paid on fetch to the earliest entry, swapped for UNB and split 90 / 5 / 5, a reserve match of at most 5%); D-own is settled. Draft 57 applied spec §41 (27 October 2026): prices in dollars, paid in USDC; UNB is the entry bond, forfeits burned, the buy-and-burn, bounties (since Draft 58) and ownership. Draft 56 merged every branch that was ahead of staging on 26 October 2026 (PR #1, #2, #3, `whitepaper/v50-ssot`, `sim/calculator`, `paper/maintenance`). What came from where, every conflict and how it was settled, and the list of open items for the owner: `CONSOLIDATION.md`.

## What is where

One version of each document. Older drafts and PDFs are in `archive/`.

| What | Where | Version |
|---|---|---|
| Whitepaper (source of truth) | `src/whitepaper.html`, `unbrowse-whitepaper-v58.pdf` | Draft 58, 27 Oct 2026. What changed: `CHANGES-v58.md` (and `CHANGES-v57.md`) |
| Working spec, decision log | `notes/unb-spec.md` | §1–§43; later sections win; §38 the 26 Oct rules, §39 PR #3 (proposed), §40 the consolidation and OPEN list, §41 USDC is the operating currency (27 Oct), §42 ownership through bounties (27 Oct; settles D-own), §43 the proposal paper (27 Oct) |
| Economy paper | `src/economy.html`, `unb-economy.pdf` | Draft 45, 27 Oct 2026 |
| arXiv paper "Mining the Machine Web" | `arxiv/main.tex`, `arxiv/main.pdf`, `arxiv/arxiv-upload.tar.gz`, `arxiv/SUBMISSION.md` | 27 Oct 2026 |
| arXiv:2604.00694 v2 (the published Internal APIs paper, older and separate) | `arxiv/internal-apis-v2/` | v2 replacement |
| Sequel paper "Internal APIs Drift" (maintenance) | `paper/` | draft, its own paper |
| Proofs and Monte Carlo | `formal/` (`UnbEconomy.lean` 81 theorems, `UnbSeats.lean` 19, `UnbDesign.lean` 19, `UnbMonteCarlo.lean`, `run_mc.sh`; README inside) | Draft 58 |
| Economy calculator | `calc/` (`MODULE.md`, `params.toml`, `REPORT.md`, `index.html`) | defaults = Draft 57 Annex B |
| Measured rebuild cost of a route (PR #3) | `sim/rebuild-2026-10-26/` | 26 Oct 2026 |
| Brand | `brand/` (`brand-guide.md`, assets) | v2 |
| Tools | `tools/` (`wpmath.py`, `wp2md.py`, `md2html.py`) | |
| History | `archive/` (old drafts, PDFs, `archive/sim/`, Phase 1 spec, one-pager, PRD, investor memo, reviews, `archive/changes/`) | not current |
| Map of archived docs to Draft 50 sections | `capture-audit.md` | Draft 50 |

## Commands

- Render the whitepaper: `cd src && npm ci && node render.mjs <abs src/whitepaper.html> <abs unbrowse-whitepaper-v58.pdf> "A Drop-in Browser for Agents · Draft 58"`. Economy: same with `src/economy.html`, `unb-economy.pdf`, `"The UNB Economy · Draft 45"`. render.mjs adds "Unbrowse · " in front of the footer.
- arXiv paper: `sh arxiv/build.sh` (pdflatex + bibtex); without TeX Live, `tectonic arxiv/main.tex`.
- Proofs and Monte Carlo: `sh formal/run_mc.sh` (Lean 4.35.0, core only; no `sorry`; 0 mismatches).
- Economy calculator (Python 3.11 or later): `python3 -I calc check` (prints `CALC_CHECK_PASSED`), `python3 -I calc ask Q5`, `python3 -I calc run --set pool.depth_usd=10000 Q5`, `python3 -I calc all` (writes `calc/REPORT.md`); open `calc/index.html` for sliders. See `calc/MODULE.md`.
- Market simulation (history, cited in Annex E): `python3 archive/sim/market_mc.py`. Red-team numbers S1 to S8: `python3 -I archive/sim/redteam_sim.py`.
- Markdown export: `python3 tools/wpmath.py src/whitepaper.html /tmp/wp_m.html && python3 tools/wp2md.py /tmp/wp_m.html /tmp/wp.md`.

## Writing rules

- Telegraph style: plain words, short sentences, numbers with units, built vs design labelled. No em dashes.
- Public site: never name Arc or Circle. Papers may.
- No business goal or strategy in public or shared material.
- A number changes in Annex B, a decision lands in Annex C, a proposal or open item goes in Annex D. Spec, economy paper, arXiv paper and calculator follow the whitepaper in the same PR.

## Contributing: every proposal is a PR into staging

- Every proposal, draft or sweep is a short-lived branch cut from `staging`, with one PR into `staging`. Open the PR the day the branch starts.
- No long-lived side branches, and no second draft line: the whitepaper has one draft number at a time. Before starting, `git fetch` and branch from `origin/staging`; before asking for review, merge `origin/staging` in again.
- A branch changes the documents it needs and nothing else; it does not archive or rename what another open PR is editing.
- Agents never push to `staging` or `main` and never merge a PR. The owner merges.

## How changes land

PRs merge into `staging`, never into `main`. Each push and PR runs the proofs and the Monte Carlo (`sh formal/run_mc.sh`, no `sorry`, 0 mismatches); when they pass on `staging`, `staging` moves to `main` on its own. `main` is protected and refuses any commit without a passing `proofs` check, admins included. If `main` has moved ahead, rebase `staging` on it and push again. Workflow: `.github/workflows/staging.yml`.
