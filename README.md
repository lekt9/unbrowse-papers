# Unbrowse papers (private)

Protocol paper, Phase 1 spec, economy, node app PRD and investor memo. The agentic internet, owned by everyone. Dated 17 October 2026.

| Doc | Source | PDF |
|---|---|---|
| Whitepaper, Draft 40 | `src/whitepaper.html` | `unbrowse-whitepaper-v40.pdf` |
| One-pager (visual) | `src/onepager.html` | `unbrowse-one-pager.pdf` |
| Phase 1 spec, Draft 34 | `src/mvp.html` | `unb-phase1-mvp.pdf` |
| Economy, Draft 27 | `src/economy.html` | `unb-economy.pdf` |
| Node app PRD | `prd/prd-unbrowse-node-app.md` | `prd/prd-unbrowse-node-app.pdf` |
| Investor memo (private) | `investor/unbrowse-investor-memo.md` | `investor/unbrowse-investor-memo.pdf` |

- `notes/unb-spec.md`: the working spec all papers follow (§8–§11: node architecture, positioning, wallet sign-in, caching and revised economics).
- `notes/`: Arc facts, Arc integration, traction lessons, the one-page brief.
- Render: `cd src && npm ci && npx playwright-core install chromium && node render.mjs <abs html> <abs pdf> "<footer>"`. Set `CHROMIUM_EXECUTABLE_PATH` only to use a custom browser.
- Markdown for the shared doc: `python3 tools/wpmath.py src/whitepaper.html /tmp/wp_m.html && python3 tools/wp2md.py /tmp/wp_m.html /tmp/wp.md`.
- PRD HTML: `python3 tools/md2html.py prd/prd-unbrowse-node-app.md prd/prd-unbrowse-node-app.html`.

`archive/`: every earlier version (old PDFs, draft HTML, superseded splits, reviews, first PRD and memo drafts, old mockups). Current files stay at the top level.
