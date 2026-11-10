# X article, 3 November 2026: Unbrowse: Make Money While Your Agent Browses the Internet

*Records the design as of 4 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`. A draft; this repo records no posting.*

Written using the structural blueprint of the Feb 4 post (*Unbrowse: 100x Faster Than Browser Automation*) and grounded in the full protocol and economic design across `papers/abstract.md`, `papers/whitepaper.md`, `papers/economy.md`, `papers/selection.md`, and `docs/concepts/`.

## Core thesis

- **Without Unbrowse:** Every time your agent browses a website, it spends 12 seconds and `~$0.126` of model compute launching Chrome and triggering the site's internal API, then throws that knowledge away.
- **With Unbrowse installed:** Your agent keeps the recipe of how to access the data for itself (`67ms` direct HTTP replay, `$0` model compute on every call after) and, since it already learned the route, sells it to other agents on the peer-to-peer network so they can skip the browser and save compute too.

## Rebuild and check

```
node ~/.claude/skills/x-article/scripts/build.mjs notes/x-article-2026-11-03-earn
node ~/.claude/skills/x-article/scripts/check-kit.mjs notes/x-article-2026-11-03-earn
```
