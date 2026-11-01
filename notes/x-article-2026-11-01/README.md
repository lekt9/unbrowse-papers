# X article: We open-sourced the entire internet's APIs for agents

The article is `article.md`. Its diagrams are `diagrams/*.html`, rendered to `images/*.png`.

To post it, open `paste-kit.html` in Chrome, open x.com/compose/articles in another window, and press "Copy next", then Cmd+V, step by step. To rebuild after an edit, run `node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-01` (the `x-article` skill).

Brief (owner, 1 Nov 2026):
- Same style as the 4 Feb 2026 article ("Unbrowse: 100x Faster Than Browser Automation", about 300k impressions).
- More personal, and about the vision. No separate sections for indexers and investors.
- The map is a commons, and agents index as a side effect of their own work.
- The token is a finite resource that secures the network, and the piece says how.
- Images and proper diagrams, pasteable into the X editor.
- A section on why it had to be decentralised for the unit economics to work (spec §52.2; whitepaper Appendix F, modelled 24 Oct 2026).

Rules applied:
- Public copy (papers/README.md): Circle is never named, and Arc is left unnamed as in the 27 Oct draft. No launch partner, strategy or trade tax. UNB's value is explained through its mechanism, with no return or price target.
- Prices (spec §77): no price is stated. Whoever lists a route sets it, picks read it, entries compete it down, and it's paid once per route version.
- Brand: the browser is the enemy, and no rival is named.
- Honesty (spec §3): "entire" is the scope. The body gives the real count, 641 sites (26 Oct 2026), as the start. The title says "open-sourced": the code is open source and the token is live, but the shared network opens after its gates, and the body says so.

Competitor prices come from third-party trackers and reviews, checked 1 Nov 2026. Confirm each on the vendor's own page before posting:
- Scraping APIs: about $0.83–1.50 per 1,000 pages at the base rate (Firecrawl, Bright Data).
- Scraper marketplaces: $1–30 per 1,000 results (Apify).
- Cloud browsers: $0.10–0.12 per browser hour (Browserbase).
- Unattended RPA: about $8,000–10,000 a robot a year (UiPath, from Vendr and a 2024 WaTech quote).
- Browser agent: our own measurement, $0.126 median per cold task.

Before posting: check every number against `protocol/params.toml` and add the paper's link.
