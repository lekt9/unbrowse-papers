# Which binding kind covers the hosts real pages call for data (spec §62)

Measured 29 October 2026: 235 pages, one cookieless headless Chromium load each, main frame only (the 35 test-task pages of `sim/rebuild-2026-10-26/` and the home pages of the 200 registry sites in its snapshot). A data call is a fetch or XHR answered 2xx with a JSON body of at least 300 bytes. Registrable domains follow the Public Suffix List (private section included). Analytics, ads and consent services are counted apart.

## Pages

| | count |
|---|---|
| Pages tried | 235 |
| Failed to load | 19 |
| Answered 4xx or 5xx (bot walls among them) | 47 |
| Made at least one data call | 131 |
| Made a data call to another registrable domain (not telemetry) | 78 |
| Sent a CSP (header or meta) | 103 |
| CSP with connect-src or default-src | 74 |
| Served a Related Website Sets file | 1 |

## Data hosts per page

| | count | share |
|---|---|---|
| Data hosts (page, host) | 346 | |
| On the page's own registrable domain: kind (a) | 142 | 41% |
| Telemetry, ads or consent | 62 | 18% |
| Another registrable domain, not telemetry | 142 | 41% |

## How the other-domain data hosts would be bound

| Kind (first that applies) | pairs | share |
|---|---|---|
| (b) named exactly in the page's CSP connect-src / default-src | 18 | 13% |
| (b) in the site's Related Website Sets file | 0 | 0% |
| (c) seen: called by the page's own code or a script on a bound host | 35 | 25% |
| only if any script the page loaded counts (called by an unbound vendor script) | 89 | 63% |
| of which the site's own sister domain or CDN (labelled by hand) | 7 | 5% |
| of which a third-party service: ads, bot checks, consent, chat or video widgets | 82 | 58% |
| CSP covers the host only by a wildcard or scheme source | 7 | 5% |
| Host is a tenant of a shared host (PSL private section) | 6 | 4% |

## Pages whose data calls all go to bound hosts

| Binding allowed | pages | share of pages with data calls |
|---|---|---|
| (a) same site only | 53 | 40% |
| (a) + (b) declarations | 65 | 50% |
| (a) + (b) + (c) from the site's own code: signed-in calls (R2.27 as amended) | 81 | 62% |
| (a) + (b) + (c) from any script the page ran: public calls (R2.27 as amended) | 131 | 100% |
| signed-in rule, counting only the site's own data (third-party widget calls set aside) | 126 | 96% |

## Most common other-domain data hosts (by registrable domain)

| Host's site | pages | kinds |
|---|---|---|
| adtrafficquality.google | 10 | c-chain-only 10 |
| awswaf.com | 7 | c-chain-only 7 |
| algolia.net | 6 | c 6 |
| qualtrics.com | 5 | c 3, c-chain-only 1, b-csp 1 |
| google.com | 4 | c-chain-only 2, b-csp 1, c 1 |
| openai.com | 4 | c-chain-only 3, c 1 |
| hubapi.com | 4 | c-chain-only 4 |
| jnn-pa.googleapis.com | 4 | c-chain-only 4 |
| github.com | 3 | b-csp 3 |
| yimg.com | 3 | b-csp 2, c-chain-only 1 |
| statuspage.io | 2 | b-csp 2 |
| zi-scripts.com | 2 | c-chain-only 2 |
| rust-lang.org | 2 | b-csp 2 |
| algolianet.com | 2 | c 2 |
| privacymanager.io | 2 | c 1, c-chain-only 1 |
| zdassets.com | 2 | c-chain-only 1, b-csp 1 |
| msn.com | 2 | c-chain-only 2 |
| privacy-mgmt.com | 2 | c-chain-only 2 |
| crwdcntrl.net | 2 | c-chain-only 2 |
| tiktokv.com | 2 | c-chain-only 2 |
