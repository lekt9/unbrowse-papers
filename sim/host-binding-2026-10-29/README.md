# Which hosts real pages call for data, and what binds them (29 Oct 2026, spec §62)

*Measured on 29 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Owner, 29 Oct 2026: "can you measure and fill gaps", on §62's open item: what share of routes call a host on another domain, and how many of those each kind of evidence in R2.27 binds.

**Status:** measured once, on 29 October 2026, from one machine in Singapore. Each page was loaded once, cookieless, so signed-in pages aren't covered.

```
ln -s <a node_modules with playwright-core> node_modules
node measure.mjs sites.json pages.jsonl 4        # 235 pages, about 15 minutes
~/.local/bin/python3.12 -I analyze.py pages.jsonl <public_suffix_list.dat> "29 October 2026"
```

## Method

- **Pages (`sites.json`):** the 35 test-task pages of `sim/rebuild-2026-10-26/`, plus the home pages of the 200 sites in its registry snapshot. Home pages make fewer data calls than task pages, so this undercounts the calls routes are built from.
- **Load (`measure.mjs`):**
  - one headless Chromium page per site, cookieless, main frame only;
  - wait for network idle (at most 8 s), scroll once, then wait 3 s;
  - log every fetch, XHR and EventSource request through the DevTools protocol, with the script that started it (the top stack frame, or async parents);
  - also record the document's CSP header and meta tags, and `/.well-known/related-website-set.json`.
- **Nothing sensitive is kept:** query strings and fragments are dropped before writing, because public pages put API keys in them.
- **A data call** is answered 2xx with a JSON body of at least 300 bytes.
- **Registrable domains** follow the Public Suffix List, private section included: version 2026-10-28_13-15-55_UTC, commit `9dfbe819`, SHA-256 `1f96bae40adfc22c…`. The list isn't committed.
- **Telemetry, ads and consent services** (`TELEMETRY` in `analyze.py`) are counted apart, since their calls aren't routes.

## Results (`tables.md`, `summary.json`)

- **Pages:** 216 of 235 loaded, and 131 made at least one data call. 78 of those called a data host on another registrable domain, not counting telemetry.
- **Data hosts** (page, host pairs): 41% on the page's own registrable domain, 18% telemetry, and 41% on another domain.
- **Declarations are rare:**
  - 74 pages sent a CSP with `connect-src` or `default-src`;
  - an exact entry there names 13% of the other-domain data hosts, and a wildcard or scheme source covers 5% more;
  - only 1 page served a valid Related Website Sets file, and it named none of the hosts.

**How the other-domain data hosts are bound:**

| Kind | Share |
|---|---|
| (b) exact CSP entry | 13% |
| (c) seen, called by the site's own code | 25% |
| Called only by a third-party script the page loaded | 63% |
| …of which ads, bot checks (AWS WAF), consent managers, chat and video widgets | 58% |
| …of which the site's own sister domain or CDN (labelled by hand) | 5% |

The sister-domain cases are Yahoo via `yimg.com`, Alibaba via `alicdn.com`, Seznam via `sdn.cz`, `eventbrite.sg` via `eventbrite.com`, and Bing via `msn.com`.

**Pages whose data calls all go to bound hosts:**

| Binding allowed | Share of pages with data calls |
|---|---|
| (a) same site only | 40% |
| (a) + (b) declarations | 50% |
| (a) + (b) + (c) from the site's own code | 62% |
| The same, counting only the site's own data | 96% |
| (a) + (b) + (c) from any script the page ran | 100% |

**What this means for the rule:**
1. **Declarations alone would refuse half the pages.** Kind (c) is needed, as §62.5a argued.
2. **Third-party scripts account for most of what's left.** Their calls aren't routes an agent wants, and they shouldn't receive the site's session. So R2.27(c) now binds a host for signed-in calls only when the site's own code made the request. A request made by any script the page ran binds the host for public calls only.
3. **The 5% of sister domains** are what site declarations are for. A site's policy or Related Website Sets file binds them for signed-in calls.
4. **Shared hosts.** 4% of the other-domain data hosts are tenants of shared hosts, such as `x.cloudfront.net`. The Public Suffix List's private section keeps tenants apart.

## Limits

- One load per page, cookieless, from one place, with no interaction beyond a scroll. Signed-in pages may call other hosts.
- "Data call" is a heuristic: JSON of at least 300 bytes.
- The telemetry list and the sister-domain labels are hand-made.
- 47 pages answered 4xx or 5xx, many of them bot walls, so their calls are mostly missing.
- Initiators reported as `webpack-internal://` or eval are counted as the page's own code. A real client resolves the script that evaluated them.
