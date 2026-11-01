# X article, 1 November 2026: We open-sourced the entire internet's APIs for agents

- **`article.md`**: the article, in X-safe markdown (headings, bold, italic, links, lists, quotes, images; no tables, code blocks or dividers).
- **`diagrams/`**: the cover and the 7 diagrams as HTML, styled with Unbrowse's brand tokens (`diagram.css`).
- **`images/`**: the rendered PNGs (cover at 2000×800, 5:2; inline diagrams at 1600 px wide, 2×).
- **`paste-kit.html`**: open this in Chrome (`open notes/x-article-2026-11-01/paste-kit.html`), open `x.com/compose/articles` in another window, and press **Copy next** then **Cmd+V** down the page. Built and tested with the `x-article` skill (`~/.claude/skills/x-article/`).

Rebuild after editing `article.md` or `diagrams/*.html`:

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-01
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-01
```

## Rules applied

- **Public copy** (`papers/README.md`): Circle is never named, and Arc is left unnamed as in the 27 Oct draft. No launch partner, strategy or trade tax. UNB's value is explained through its mechanism (proportional route stake, fraud burn, fee burn, fixed supply, builders' ownership, fixed contract rules), with no return or price target.
- **No ratings, and proportion-based bonding**: callers' clients check pass or fail in code on each paid use, and agents vouch for routes by staking UNB on them (`RouteStakes` / `RoutePool`), earning from each route's 30% verifier pool in proportion to their stake while they keep checking it. There are no user ratings, and the article states no fixed 250k/50k identity bond price.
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
