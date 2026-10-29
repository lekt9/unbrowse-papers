# Unbrowse papers

**The whitepaper is the single source of truth.** `src/whitepaper.html` (Draft 63, 28 October 2026), built to `unbrowse-whitepaper-v63.pdf`. Every rule, number, decision and open question lives there:

- Parameters: Annex B. Decisions and what they replaced: Annex C. Open decisions and proposals: Annex D. Pilot, measurement and Arc operations: Annex E.
- Text marked **Proposed** or **OPEN** is not adopted, on any branch.
- If anything outside the whitepaper disagrees with it, the whitepaper wins.

Draft 63 applies spec §57 (28 October 2026): stake backs the market share a wallet earns. Picks still go by results; a wallet's bond target is `B · max(1, m·F_a/F̄)`, so above one bond each its share of the required stake equals its share of clean fees, and a shortfall is withheld from claims, never skipped for picks (`UnbShare.lean`; 335 theorems in all). Spec §58 settles R6.10 (a wallet's target uses the lowest bond price since it joined, so a join wave's price falls on the wallets in it) and the reference (clean fees per filled bond, so wallets that haven't posted stake move nobody's target). Spec §59 counts a claim toward the target when it is made, before its own withholding, so claiming in batches can't get around withholding. Spec §60 lets anyone supply the UNB for a wallet's top-up: it becomes the wallet's, is burned with the bond on fraud, and gives the backer no claim on anything. Spec §61 keeps unverified entries visible and usable, tagged, and gives exploration picks on every route, not only gaps; spec §62 binds the hosts a route may call to the site asked for: same site, declared by the site, or seen by the client's own browser on the site's own page; a host's CORS headers alone bind nothing. Spec §63 cuts the friction found in a payment and adoption review: capacity grows from claimed fees, sites opt out by robots rule, burn swaps are batched and the bounty deposit is gone. Letting stake buy share was modelled and rejected (`sim/stake-share-2026-10-28/`). Spec §56, contests on results, is proposed and not adopted. Draft 62 applied spec §51 (28 October 2026): serving is a market. No holder sets, no key shares; each entry is served by its contributor or hosts it chooses, the 5% serving share goes to the node that served a passed line, and an entry that serves nothing drops out of the ranking for 1, 2, 4 … 32 epochs. Draft 61 applied spec §50 (28 October 2026): the founder's remaining 41% is all earmarked for indexers (its own stake comes from the team share of the 29%); listing needs no bond and a holder seat needs the full bond (settles D-bond); the token launches on four gates, not a date (settles D-tge); onboarding is at most 50,000 UNB a day and 20M UNB in all; removal of withholding holders is modelled. Draft 60 applied §48–§49: limits in pure UNB, the launch settings, allocation 51 / 20 / 29. Draft 59 applied §47: the C16 rating and refund rules and the 55 / 30 / 5 / 5 / 5 split. Draft 58 applied spec §42 (27 October 2026): using the map is paid in USDC, growing it is paid in UNB through bounties that buyers fund (USDC escrow, paid on fetch to the earliest entry, swapped for UNB and split 90 / 5 / 5, a reserve match of at most 5%); D-own is settled. Draft 57 applied spec §41 (27 October 2026): prices in dollars, paid in USDC; UNB is the entry bond, forfeits burned, the buy-and-burn, bounties (since Draft 58) and ownership. Draft 56 merged every branch that was ahead of staging on 26 October 2026 (PR #1, #2, #3, `whitepaper/v50-ssot`, `sim/calculator`, `paper/maintenance`). What came from where, every conflict and how it was settled, and the list of open items for the owner: `CONSOLIDATION.md`.

## What is where

One version of each document. Older drafts and PDFs are in `archive/`.

| What | Where | Version |
|---|---|---|
| Whitepaper (source of truth) | `src/whitepaper.html`, `unbrowse-whitepaper-v63.pdf` | Draft 63, 28 Oct 2026. What changed: `CHANGES-v63.md` (and `CHANGES-v57.md` to `CHANGES-v62.md`) |
| Protocol specification (proposed to replace the whitepaper as the source of truth) | `protocol/` (`params.toml` every parameter once; `spec/*.md` the rules; `build/spec.pdf`; `python3 -I tools/protocol.py check`) | Draft 2, 28 Oct 2026 |
| Working spec, decision log | `notes/unb-spec.md` | §1–§51; later sections win; §38 the 26 Oct rules, §39 PR #3 (proposed), §40 the consolidation and OPEN list, §41 USDC is the operating currency (27 Oct), §42 ownership through bounties (27 Oct; settles D-own), §43 the proposal paper (27 Oct), §44–§46 rating and gap simulations, §47 C16 and 55/30/5/5/5, §48 limits in pure UNB, §49 launch settings (28 Oct), §50 the four launch decisions and withholder removal (28 Oct; settles D-bond, D-tge), §51 serving is a market: no seats (28 Oct), §56 contests on results, a reason to stake more than the bond (28 Oct; proposed), §57 stake backs the market share a wallet earns (28 Oct; adopted), §58 where UNB demand comes from, the target's price (settles R6.10), what's missing (28 Oct) |
| Economy paper | `src/economy.html`, `unb-economy.pdf` | Draft 49, 28 Oct 2026 |
| Proposal paper "On Indexing the Entire Internet for Agents" (public) and X article | `src/proposal.html`, `unbrowse-proposal.pdf`, `notes/x-article-2026-10-27.md` | 28 Oct 2026 |
| arXiv paper "Mining the Machine Web" | `arxiv/main.tex`, `arxiv/main.pdf`, `arxiv/arxiv-upload.tar.gz`, `arxiv/SUBMISSION.md` | 28 Oct 2026 |
| arXiv:2604.00694 v2 (the published Internal APIs paper, older and separate) | `arxiv/internal-apis-v2/` | v2 replacement |
| Sequel paper "Internal APIs Drift" (maintenance) | `paper/` | draft, its own paper |
| Proofs and Monte Carlo | `formal/` (`UnbEconomy.lean` 81 theorems, `UnbSeats.lean` 19, `UnbDesign.lean` 19, `UnbLaunch.lean` 190, `UnbShare.lean` 26 (§57–§60), 335 in all (`UnbSeats.lean` kept as history since §51); `UnbContest.lean` 13, proposed (§56), not counted; `UnbMonteCarlo.lean`, `run_mc.sh`, `launch_defs.json`; README inside) | Draft 62 |
| Economy calculator | `calc/` (`MODULE.md`, `params.toml`, `REPORT.md`, `index.html`) | defaults = Draft 57 Annex B |
| Launch simulation (spec §48–§50) | `sim/launch-2026-10-27/` (`run.py`, `s50.py`, `crosscheck.py` against `formal/launch_defs.json`; README inside) | 28 Oct 2026 |
| Serving simulation: seats vs a serving market (spec §51) | `sim/serving-2026-10-28/` | 28 Oct 2026 |
| Contest simulation: contests on results (spec §56, proposed) | `sim/contest-2026-10-28/` | 28 Oct 2026 |
| Stake and market share: today, stake buys share, stake backs share (spec §57) | `sim/stake-share-2026-10-28/` | 28 Oct 2026 |
| Rating and refund mechanism simulation (spec §44–§47) | `sim/rating-2026-10-27/` | 27 Oct 2026 |
| Measured rebuild cost of a route (PR #3) | `sim/rebuild-2026-10-26/` | 26 Oct 2026 |
| Brand | `brand/` (`brand-guide.md`, assets) | v2 |
| Tools | `tools/` (`wpmath.py`, `wp2md.py`, `md2html.py`) | |
| History | `archive/` (old drafts, PDFs, `archive/sim/`, Phase 1 spec, one-pager, PRD, investor memo, reviews, `archive/changes/`) | not current |
| Map of archived docs to Draft 50 sections | `capture-audit.md` | Draft 50 |

## Commands

- Render the whitepaper: `cd src && npm ci && node render.mjs <abs src/whitepaper.html> <abs unbrowse-whitepaper-v63.pdf> "A Drop-in Browser for Agents · Draft 63"`. Economy: same with `src/economy.html`, `unb-economy.pdf`, `"The UNB Economy · Draft 49"`. render.mjs adds "Unbrowse · " in front of the footer.
- arXiv paper: `sh arxiv/build.sh` (pdflatex + bibtex); without TeX Live, `tectonic arxiv/main.tex`.
- Launch simulation: `uv run sim/launch-2026-10-27/run.py` (everything, about 11 min), `uv run sim/launch-2026-10-27/s50.py` (§50, about 40 s), `uv run sim/launch-2026-10-27/crosscheck.py` (prints `CROSSCHECK_OK`).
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
- Agents never push to `staging` or `main` directly. They merge their own PR into `staging` when the task is done and its checks pass, then remove the task's worktree (owner, 28 Oct 2026). See `AGENTS.md`.

## How changes land

PRs merge into `staging`, never into `main`. Each push and PR runs the proofs and the Monte Carlo (`sh formal/run_mc.sh`, no `sorry`, 0 mismatches); when they pass on `staging`, `staging` moves to `main` on its own. `main` is protected and refuses any commit without a passing `proofs` check, admins included. If `main` has moved ahead, rebase `staging` on it and push again. Workflow: `.github/workflows/staging.yml`.
