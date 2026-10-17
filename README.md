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

## Reference implementation

The papers describe the protocol; the [monorepo](https://github.com/lekt9/unbrowse) is what runs today, and this table is kept in step with it:

| Piece | Where | Status |
|---|---|---|
| Route learning (capture → trace → graph, zero per-site code) | `unbrowse-node/crates/learn` | Runs: mechanical graphs over passive captures; values classified Constant / Derived / Minted / Computed / Input; asset exchanges (CSS/JS/fonts/images) are never value origins |
| Passive capture sidecar | `unbrowse-browser` (fork of vercel-labs/agent-browser) | Runs: JSON-lines log of finished requests + agent actions with `UNBROWSE_CAPTURE_DIR`; POST bodies fetched back from Chrome; card/OTP/password fields flagged secret |
| Calling harness (`RouteClient`) | `unbrowse-node/crates/learn/src/client.rs` | Runs: plain HTTP first, browser only where the site insists; minted-session jar persists per host; **self-healing routes** — on drift, the browser re-walks the root, the chain is recomputed from that sighting, and the call retries |
| End-to-end purchase proof | SISTIC (Queue-it + Cloudflare Turnstile + Stripe 3DS) | Done 2026-10-17: full chain replayed browserless (rolling `x-csrf-token`, derived seat id, guest mint), order paid SGD 94.00; the bank 3DS OTP was accepted by the issuer's ACS as a plain HTTP form POST |
| Settlement (Phase 1) | `unbrowse-settlement` (Foundry) | 45 tests green incl. the payouts-equal-redeemed-vouchers gate |

Bot protection, as implemented and proven: a protected site is learned in the owner's own browser, where the check has already been passed; the route is marked protected. The node's browser uses a persistent per-site profile (reputation accumulates across mints) and Chrome's own `--disable-blink-features=AutomationControlled`. Calls go out plain-HTTP first with the minted session; if the site challenges, the call runs inside the node's browser and a human challenge goes to the person. The node never solves CAPTCHAs (a paid solver is allowed only when no human is present; spec §12 amendment).
