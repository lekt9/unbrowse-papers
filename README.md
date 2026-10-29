# Unbrowse papers

**The protocol specification is the single source of truth** (`protocol/`): every rule in `protocol/spec/`, every number once in `protocol/params.toml`. The papers explain it and fill their numbers from it, so they can't drift. `python3 -I tools/protocol.py check` must pass.

Three papers, one concern each, written short with detail in appendices (`papers/README.md`, 28 October 2026):
- **Whitepaper:** *On Indexing the Entire Internet's APIs for Agents* (`papers/whitepaper.md`), the case and the mechanism.
- **Companion, the money:** `papers/economy.md`.
- **Companion, keeping the map true:** `papers/selection.md`.

Whitepaper Draft 62, economy Draft 49 and the 28 October proposal paper are frozen in `archive/`. Their change notes are in `archive/changes/`. Decisions are logged in `notes/unb-spec.md`; later sections win.

## What is where

One version of each document. Older drafts and PDFs are in `archive/`.

| What | Where | Version |
|---|---|---|
| Protocol specification (source of truth) | `protocol/` (`params.toml` every parameter once; `spec/*.md` the rules; `build/spec.pdf`; `python3 -I tools/protocol.py check`) | Draft 2, 28 Oct 2026 |
| Papers: whitepaper and two companions | `papers/` (`whitepaper.md`, `economy.md`, `selection.md`; built to `papers/build/*.pdf`; `papers/README.md`) | 28 Oct 2026 |
| X article | `notes/x-article-2026-10-27.md` | 28 Oct 2026 |
| Working spec, decision log | `notes/unb-spec.md` | §1–§55; later sections win; §38 the 26 Oct rules, §39 PR #3 (proposed), §40 the consolidation and OPEN list, §41 USDC is the operating currency (27 Oct), §42 ownership through bounties (27 Oct; settles D-own), §43 the proposal paper (27 Oct), §44–§46 rating and gap simulations, §47 C16 and 55/30/5/5/5, §48 limits in pure UNB, §49 launch settings (28 Oct), §50 the four launch decisions and withholder removal (28 Oct; settles D-bond, D-tge), §51 serving is a market: no seats (28 Oct), §52 the map stored peer to peer, torrent-style (28 Oct), §53 finding peers and routes by site: the hash table, joining and admission (28 Oct; values proposed), §54 no x402: pay on fetch is a USDC authorisation the contract splits (28 Oct), §55 UNB where the reading pack says it belongs: a moved identity has left, bounty UNB vests, the earmark pays only for judged work (28 Oct; values proposed) |
| arXiv paper "Mining the Machine Web" | `arxiv/main.tex`, `arxiv/main.pdf`, `arxiv/arxiv-upload.tar.gz`, `arxiv/SUBMISSION.md` | 28 Oct 2026 |
| arXiv:2604.00694 v2 (the published Internal APIs paper, older and separate) | `arxiv/internal-apis-v2/` | v2 replacement |
| Sequel paper "Internal APIs Drift" (maintenance; not part of `papers/`) | `paper/` | draft, its own paper |
| Proofs and Monte Carlo | `formal/` (`UnbEconomy.lean` 81 theorems, `UnbSeats.lean` 19, `UnbDesign.lean` 19, `UnbLaunch.lean` 190, 309 in all (`UnbSeats.lean` kept as history since §51); `UnbMonteCarlo.lean`, `run_mc.sh`, `launch_defs.json`; README inside) | 28 Oct 2026 |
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

- Build a paper: `uv run tools/paper.py papers/whitepaper.md`, then `cd src && npm ci && node render.mjs <abs papers/build/whitepaper.html> <abs papers/build/whitepaper.pdf> "On Indexing the Entire Internet's APIs for Agents"`. render.mjs adds "Unbrowse · " in front of the footer. Protocol spec: `uv run tools/protocol.py build`.
- arXiv paper: `sh arxiv/build.sh` (pdflatex + bibtex); without TeX Live, `tectonic arxiv/main.tex`.
- Launch simulation: `uv run sim/launch-2026-10-27/run.py` (everything, about 11 min), `uv run sim/launch-2026-10-27/s50.py` (§50, about 40 s), `uv run sim/launch-2026-10-27/crosscheck.py` (prints `CROSSCHECK_OK`).
- Proofs and Monte Carlo: `sh formal/run_mc.sh` (Lean 4.35.0, core only; no `sorry`; 0 mismatches).
- Economy calculator (Python 3.11 or later): `python3 -I calc check` (prints `CALC_CHECK_PASSED`), `python3 -I calc ask Q5`, `python3 -I calc run --set pool.depth_usd=10000 Q5`, `python3 -I calc all` (writes `calc/REPORT.md`); open `calc/index.html` for sliders. See `calc/MODULE.md`.
- Market simulation (history, cited in Annex E): `python3 archive/sim/market_mc.py`. Red-team numbers S1 to S8: `python3 -I archive/sim/redteam_sim.py`.

## Writing rules

- Telegraph style: plain words, short sentences, numbers with units, built vs design labelled. No em dashes.
- Public site: never name Arc or Circle. Papers may.
- No business goal or strategy in public or shared material.
- A decision lands in `notes/unb-spec.md`, then in `protocol/` (rule or parameter), then in any paper whose argument it changes, in the same PR. Papers never type a protocol number; they name it (`papers/README.md`).

## Contributing: every proposal is a PR into staging

- Every proposal, draft or sweep is a short-lived branch cut from `staging`, with one PR into `staging`. Open the PR the day the branch starts.
- No long-lived side branches, and no second draft line: the whitepaper has one draft number at a time. Before starting, `git fetch` and branch from `origin/staging`; before asking for review, merge `origin/staging` in again.
- A branch changes the documents it needs and nothing else; it does not archive or rename what another open PR is editing.
- Agents never push to `staging` or `main` and never merge a PR. The owner merges. All proposal work goes on the single branch `dev` (owner, 28 Oct 2026). See `AGENTS.md`.

## How changes land

PRs merge into `staging`, never into `main`. Each push and PR runs the proofs and the Monte Carlo (`sh formal/run_mc.sh`, no `sorry`, 0 mismatches); when they pass on `staging`, `staging` moves to `main` on its own. `main` is protected and refuses any commit without a passing `proofs` check, admins included. If `main` has moved ahead, rebase `staging` on it and push again. Workflow: `.github/workflows/staging.yml`.
