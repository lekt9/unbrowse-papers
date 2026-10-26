# Unbrowse papers

**The whitepaper is the single source of truth.** `src/whitepaper.html` (Draft 51, 26 October 2026), built to `unbrowse-whitepaper-v51.pdf`. Every rule, number, decision and open question lives there:

- Parameters: Annex B. Decisions and what they replaced: Annex C. Proposals not yet decided: Annex D. Pilot, measurement and Arc operations: Annex E.
- Text marked **Proposed** is not adopted, on any branch.
- If anything outside the whitepaper disagrees with it, the whitepaper wins.

`archive/` is history: the working spec (`archive/notes/unb-spec.md`), the economy and Phase 1 papers, the one-pager, the PRD, the investor memo, notes, the market simulation (`archive/sim/`), older drafts and PDFs. Nothing there is current. `capture-audit.md` maps every item in those docs to its place in Draft 50, or says why it is not there. The 26 October red team of Draft 50, whose five fixes Draft 51 made rules, is `archive/reviews/redteam-2026-10-26-draft50.md`.

## Layout

```
src/            whitepaper.html, paper.css, render.mjs (+ package.json)
formal/         Lean 4 proofs and Monte Carlo of the economy (README inside)
calc/           economy calculator: every paper number, Lewis's questions, re-runs, REPORT.md, index.html (MODULE.md inside)
arxiv/          the arXiv paper (main.tex); stale against Draft 50, rewrite pending
brand/          logo, tokens, banners, guide
tools/          wpmath.py, wp2md.py, md2html.py (the full-context builder is archived)
archive/        everything superseded, same paths as before
capture-audit.md  source doc -> whitepaper section map (Draft 50)
CHANGES-v51.md    what Draft 51 changed and why (CHANGES-v50.md: Draft 50)
```

## Commands

- Render: `cd src && npm ci && node render.mjs <abs html> <abs pdf> "A Drop-in Browser for Agents · Draft 51"`. render.mjs adds "Unbrowse · " in front of the footer.
- Proofs and Monte Carlo: `sh formal/run_mc.sh` (Lean 4.35.0, core only; no `sorry`; 0 mismatches).
- Market simulation (history, cited in Annex E): `python3 archive/sim/market_mc.py`. Red-team numbers S1 to S8: `python3 -I archive/sim/redteam_sim.py`.
- Economy calculator: `python3 -I calc ask Q5`, `python3 -I calc run --set pool.depth_usd=10000 Q5`, `python3 -I calc all` (writes `calc/REPORT.md`), `python3 -I calc check` (prints `CALC_CHECK_PASSED`); open `calc/index.html` for sliders. See `calc/MODULE.md`.
- Markdown export: `python3 tools/wpmath.py src/whitepaper.html /tmp/wp_m.html && python3 tools/wp2md.py /tmp/wp_m.html /tmp/wp.md`.

## Writing rules

- Telegraph style: plain words, short sentences, numbers with units, built vs design labelled. No em dashes.
- Public site: never name Arc or Circle. Papers may.
- No business goal or strategy in public or shared material.
- A number changes in Annex B, a decision lands in Annex C, a proposal goes in Annex D.

## How changes land

Push to `staging`, never to `main`. Each push runs the proofs and the Monte Carlo (`sh formal/run_mc.sh`, no `sorry`, 0 mismatches); when they pass, `staging` moves to `main` on its own. `main` is protected and refuses any commit without a passing `proofs` check, admins included. If `main` has moved ahead, rebase `staging` on it and push again. Workflow: `.github/workflows/staging.yml`.
