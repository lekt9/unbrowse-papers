# X article, 1 November 2026, part 1: We open-sourced the entire internet's APIs for agents

*Records the design as of 1 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`. A draft; this repo records no posting.*

Part 1 of two (owner, 1 Nov 2026: split the article into one without the token and one with it). This part carries the developer story and never names the token. Part 2, `../x-article-2026-11-01-part-2/`, explains UNB as the stake behind route verification, never as an investment. Post part 1 first and link part 2 in a reply under it.

- **`article.md`**: the article, in X-safe markdown (headings, bold, italic, links, lists, quotes, images; no tables, code blocks or dividers).
- **`diagrams/`**: the cover and 6 diagrams as HTML, styled with Unbrowse's brand tokens (`diagram.css`).
- **`images/`**: the rendered PNGs (cover at 2000×800, 5:2; inline diagrams at 1600 px wide, 2×).
- **`paste-kit.html`**: open this in Chrome (`open notes/x-article-2026-11-01/paste-kit.html`), open `x.com/compose/articles` in another window, and press **Copy next** then **Cmd+V** down the page. Built and tested with the `x-article` skill (`~/.claude/skills/x-article/`).

Rebuild after editing `article.md` or `diagrams/*.html`:

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-01
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-01
```

## Rules applied

- **No token in part 1.** UNB isn't named. Bonds, verifiers and the 5% burn are mentioned only as mechanism, and the split diagram's burn legend points to part 2. The early-mover section ("Why being early matters, and how UNB reflects the network as it grows") and its diagram were removed: they read as a returns pitch.
- **Public copy** (`papers/README.md`): Circle is never named, and Arc is left unnamed as in the 27 Oct draft. No launch partner, strategy or trade tax.
- **No ratings** (spec §78): callers' clients check pass or fail in code on each paid use, and verifiers back the routes they rely on and keep checking them.
- **Prices** (spec §77): no price is stated. Whoever lists a route sets it, picks read it, entries compete it down, and it's paid once per route version.
- **Brand** (`unbrowse-brand`): the browser is the enemy, and no rival is named.
- **Honesty** (spec §3): "entire" is the scope. The body gives the real count, 641 sites (26 Oct 2026), as the start. The code is open source and the token is live; the shared network opens after its three gates, and the body says so.

## Sources to confirm on vendor pages before posting

- Scraping APIs: about $0.83–1.50 per 1,000 pages at the base rate (Firecrawl, Bright Data).
- Scraper marketplaces: $1–30 per 1,000 results (Apify).
- Cloud browsers: $0.10–0.12 per browser hour (Browserbase).
- Unattended RPA: about $8,000–10,000 a robot a year (UiPath, from Vendr and a 2024 WaTech quote).
- Browser agent: our own measurement, $0.126 median per cold task.
- Company vs network: `archive/notes/econ-2026-10-24/` (modelled 24 Oct 2026, 1M sites: $1M learning, $481,375/month maintenance and security, 98% of a $0.001 call on costs).

Before posting: check every number against `protocol/params.toml` and add the paper's link.
