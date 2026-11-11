# What it costs to rebuild a route (measured 26 Oct 2026)

*Measured on 26 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Spec §39.1 and §39.6 (§33 on the PR #3 branch) priced a map copy at its rebuild cost. The $1.52 a route used there came from assumed inputs (calculator `calc/params.toml` `[mapvalue]`: $0.50 of model per attempt, 3 attempts, 60 browser steps). This folder replaces it with a measurement.

## What was run

- **Engine:** Unbrowse 34 CLI with unbrowse-core underneath (branch `contingency/core-merge` at `db3ad68`), cloned to a scratch folder. 34's browser walks the page first; core walks it when 34 meets a bot wall or sees no data calls, then walks once more if it saw under 2 JSON calls.
- **Sites:** every public, no-login case in the engine's own eval files (`evals/codex-cases.*.json`, de-duplicated): 35 sites. Not chosen for this test. Excluded: login cases, and the Shaw demo sites (bsky, jsdelivr, deps.dev, nominatim, carousell, zara, vinted, uniqlo), so as not to heat their walls before the call.
- **Per site** (`scripts/site_learn.sh`): a fresh node, `unbrowse resolve --intent … --url … --force-capture` (one attempt), then a second fresh node with the browser OFF asks the same task again. **Pass = the browser-off answer carries real data with one of the case's expected fields.** Only then is the route counted as kept.
- Each site ran in its own systemd unit, so CPU time and peak memory cover the node, Kuri, core and Chrome together (`scripts/run_all.sh`). One site at a time, on this Steam Deck (AMD Zen 2 APU), 2026-10-26 12:50–13:08 UTC.
- **Model:** no model key was set. Every chat call in the engine is gated on `OPENAI_API_KEY` or `NEBIUS_API_KEY` (`src/orchestrator/index.ts:24-25`, `src/graph/agent-augment.ts:174-175`), and the logs show 0 model calls. The learn path is a scripted browser walk.

## Results (`sites.jsonl`, `summary.json`, `dollars.json`, `table.txt`)

| | median | p25–p75 | min–max |
|---|---|---|---|
| learn wall time, all 35 | 23.0 s | 10.0–32.1 s | 3.0–58.2 s |
| CPU time per site (whole unit) | 6.8 s | 3.4–15.7 s | 2.0–28.1 s |
| peak memory | 644 MB | 399–819 MB | 275–1,741 MB |
| browser walks per attempt | 3 | 1–3 | 1–3 |

- **Kept: 26 of 35 (74%)** in one attempt. 7 sites showed a bot wall (Cloudflare and similar); core got through on 6 of them.
- **Failed (9).** No usable route, so the browser-off ask fell through to "browser disabled" (5): reddit, foodnetwork, openlibrary, companiesmarketcap, hex.pm. A shortlist of routes and no pick (2): docker hub, merriam-webster. The wrong data (2): pubmed returned a banner feed, npr returned station recommendations.
- **Per kept route, failures included:** 12.3 CPU-seconds, 35.8 s of wall time, 0 model tokens.

**Dollars** (prices fetched 2026-10-26):
- AWS Fargate, Linux x86, us-east-1: $0.000011244 per vCPU-second and $0.000001235 per GB-second (aws.amazon.com/fargate/pricing). Per kept route **$0.00017**; per site median $0.00009 (p25–p75 $0.00005–0.00020).
- Browserbase cloud browser, Startup plan overage: $0.10 per browser-hour (browserbase.com/pricing; Developer plan $0.12). Billing the whole unit's wall time as browser time gives **$0.0010 per kept route**.

**With a frontier model driving** (existing telemetry, not this run): Claude Code headless with Sonnet driving the Unbrowse MCP on a cold task cost a median **$0.126** (n = 26, $0.05–0.25; Claude Code's own `total_cost_usd`), from `~/unbrowse6/docs/eval/agent-2026-09-23*.md`, extracted to `agent_eval_run.jsonl`. That is the cost if each route is learned by an agent instead of a script.

## Registry today (`registry-sites-2026-10-26.json`)

`GET https://v3.unbrowse.ai/api/v1/sites` at 2026-10-26 12:43 UTC (re-read 13:0x, same): **641 sites** (by source: 349 browser, 240 form, 30 OpenAPI, 22 OpenSearch). The listing returns only the first 200 sites, which carry 318 routes (1.59 a site). The total route count is not in the public API: **UNMEASURED**. Each site's tool names, summaries and inputs are public (`/api/v1/sites/<host>/openapi.json`), so the list of what to rebuild costs an attacker nothing.

## What this does not measure

- **Upkeep.** How often a route breaks and must be relearned is not measured. A relearn costs about what a learn costs; the rate is UNMEASURED, so the spec's $0.67 a route a month stays an assumption.
- **Sample.** 35 sites from the engine's eval list lean towards developer and reference sites with JSON APIs. Login sites, POST-only and binary APIs, and hard walls (see the core merge report: etsy, g2, redfin, booking, skyscanner) are not in it. Walls react to repeated walks; one attempt per site was run.
- **Hardware.** CPU-seconds are this Deck's cores, priced at a cloud vCPU rate. The CPU figure also covers node start-up twice and the browser-off check, so it is an upper bound on the learn itself.

Rerun: clone `contingency/core-merge` to `/tmp/unb-measure`, `bun install`, then `systemd-run --user --unit=unbm-orch --collect bash scripts/run_all.sh <rundir>` and `python3 -I scripts/analyze.py <rundir>`.
