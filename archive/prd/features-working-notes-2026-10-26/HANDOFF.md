# Handoff: PRD features/use cases/user stories (run 1ada8cf1, part 1 of a hub chain)

Deliverable: ONE file `prd/unbrowse-features-and-user-stories.md` in this worktree
(branch docs/features-and-user-stories-2026-10-26, cut from origin/staging). `.prd-work/` is scratch: do NOT commit it (delete or keep untracked).

## Done
- Read: staging spec notes/unb-spec.md §1–§32 (all), staging PRD (all), staging README §1,7–10,14–20, ref impl table;
  PR #2 branch spec §33–§37 (24 Oct decisions); Draft 51 (whitepaper/v50-ssot 95e0bf7) abstract, §1–5, Annex B/C/D/E;
  proposal/earned-unb §33 (PROPOSED), analysis/design-variables (recommendations). Memory-index decisions (ids cited in drafts).
- Drafted parts (assemble in name order a-, b-, ..., z-):
  - `a-front.md`: title, finality rule, citation key, 3 codebases, §1 what it is, §2 personas.
  - `b-cat1.md`: §3.1 Discovery (F-DISC-01..08), §3.2 Learning (F-LEARN-01..10), §3.3 Replay (F-RUN-01..11).
  - `z-appendix.md`: Appendix A Not final (NF-01..43 + open + removed), B Contradictions (C-1..C-21), C Glossary.
- Code inventories (agent outputs, verified paths): `inventory-u34-demo-build.md` (unbrowse34 core-merge, CORE settlement, pre-June),
  `inventory-cli-claim-landing.md` (public CLI unbrowse-ai/unbrowse = /home/deck/work/unbrowse-cookied, unbrowse-claim, landing).
  Auth-fix commit in CLI = 79dca57b ("authenticate to the REST API, not MCP"); x402 removal = 7c4db604.
- Third inventory DONE: `inventory-hosted-u6-core-cli.md` (unbrowse6 origin/master 1998771 = hosted service; unbrowse-core; npm CLI origin/main e8f5f04b).
  Key: hosted MCP tool list, REST /api/v1, input_required/resume protocol, magic link + OAuth 2.1/PKCE + device flow, ub_live_ keys,
  vault AES-256-GCM (server can decrypt; ZK private vault REMOVED 2026-09-26), Sentinel permissions, sticky residential egress per
  workspace+site, metering (verified successes only, 500 free, Stripe packs, cards OFF via beta.ts), x402 removed a9336a1,
  registry publish gate + quarantine after 3 fails (G106), robots + /.well-known/unbrowse.json owner manifest, 2Captcha when keyed,
  Web Bot Auth, core Settlement.sol 60/30/5/5 + 25%/75% vesting 90d (4c27f14) conflicts with papers (add to Appendix B),
  core Tauri app only Overview+Wallet built. Prod deployed = 63a3290 (15 Oct) vs master 1998771: treat master-only features as
  SHIPPED (built) unless known deployed; long-standing features (G0–G25, Sept) as SHIPPED (live).
- (old note) Third inventory transcript path, no longer needed:
  Its transcript: /tmp/claude-1000/-home-deck-work-unbrowse-papers-features/044f7fc1-2192-4b7e-a273-7d6dbf90d181/tasks/aa3dbd9406543f168.output
  (extract last long assistant text; if absent, re-run a read-only Explore over unbrowse6 docs/GATES.md + src/lib/unbrowse: hosted MCP tools
  unbrowse_discover/run/scrape/browse_*/resume + input_required, password manager src/lib/unbrowse/passwords/manager.ts G38, magic-link
  sign-in deploy/cloudflare/auth.js, kept-session reuse c2bb03e, metering 500 free/$10 per 10k, x402 G48 none, registry Tranco indexer).

## Finality decisions already made (apply consistently)
- staging == main. Later dated Lewis decision wins. 24 Oct (SPEC-PR2 §33–35, Steve decided/Lewis approved) and 26 Oct (Draft 51 five fixes,
  MEM 9d959a623f0c; free-listing framing MEM 98293d4fee90) override staging §27/§30 where they conflict.
- DECIDED both sides agree: 60% contributor, 30% site escrow; search free; details paid per fetch; execution free unless site opts in;
  skill call separate; no protocol default price; settle in UNB; auto-buy from dollars; dollar estimates on screen; stake never ranks;
  call-only nodes stake nothing; fraud = two conflicting signed statements or body with credential, forfeits burned; free listing + Merkle
  roots (no per-listing chain write); earned refund right (20 lines/3 sites/2 epochs/≤25% failure); earned holder seats at H(agentId),
  withholders moved off ring 1,2,4..32 epochs; one verified person one complaint per route per day; exploration only on gaps;
  treasury time vesting (12-mo cliff + 36 mo linear); nested start (USD hosted browser outer layer, closed testnet pilot, token after a
  measured month of outside payers is Lewis 26 Oct but D-tge still flagged → NF-07); supply 1B minted once; no buyback/price floor;
  holding earns nothing; market maker liquidity only; contracts immutable, no admin keys, active from deployment; ERC-8004 one identity
  per wallet, metadata keys, getAgentWallet payouts, ratings bound to receipts; relayed writes paid in UNB (margin open); epoch 24h;
  withdrawals 2 epochs; approvals >$25 / unknown amount / cross-site signed-in data, 5-min timeout, desktop only; sponsored first 3 writes
  $50/day; trial credits $0.10, $20/day (recipient open NF-10); $5 eligibility deposit; starter pledge REMOVED; bot-challenge disclosure §32.
- NOT FINAL: split remainder, stake form (bond vs zero-start pledge), allocation/FDRY, pool fee vs flat 3%, token date, team 30%, price unit
  (USD vs UNB), relayer margin, credit recipient, 3-of-5 value labelled proposed in D51. All in z-appendix.md.
- Tag style: `SHIPPED (live)` = hosted prod users reach; `SHIPPED (built)` = tested code not deployed (U34 demo build is local, not pushed).

## Left to write (sections 3.4 onward), then finish
- §3.4 Tool surfaces (CLI commands list, MCP tools: U34 4 tools resolve/learn/replay/routes; hosted remote MCP tools; local HTTP API;
  SDK @unbrowse/sdk; 13+ host plugins; input_required/resume).
- §3.5 Auth: hosted vault (agent vault AES-256-GCM sealed server-side, master key on Unbrowse server; private vault rolling out),
  password manager + TOTP, CSV import, cookie sync/watch/daemon (consent prompt, --all-sites, Windows Chromium gap), OAuth 2.1+PKCE / API key
  ub_live_, device sign-in RFC 8628 (origin/main), org key + X-Unbrowse-End-User per end user, U34 interactive login + vault + cookie import,
  what is never stored; DECIDED node design: local vault, references not values, derived passwords, passkeys (design, no code), sessions stay
  on node, per-site authorisation, remote agents via libp2p, approvals, backup hash on Arc, programmatic register/login (US-012a, design).
- §3.6 Registry/listing (free listing + roots DECIDED; hosted publish/auto-share read-only SHIPPED live; U34 merge/dedupe SHIPPED built;
  CORE Settlement Merkle roots built).
- §3.7 Verification/quality (no panels — removed; client's own check + ratings; U34 verify scheduler 6h, judge, preflight, evals numbers).
- §3.8 Pricing/payments (detail fee, execute price, skill call, vouchers, direct claims, refund right, withdrawals 2 epochs, auto-buy,
  write fees, onboarding; hosted metering 500 free then $10/10k but card payments OFF "Free while in beta" — LIVE copy; x402 NOT shipped;
  CORE unbrowse-settlement Foundry 45 tests, README says 60/30/5/5 at 4c27f14).
- §3.9 Contributors & rewards (60%, leaderboard US-023 DECIDED, earnings screens).
- §3.10 Site owner controls (30% escrow, floor, execute price + receipt rule, opt-out; domain proof method NOT FINAL; landing DNS-claim copy
  is "coming", no code; PJ CLAIM doc not shipped).
- §3.11 Node capabilities (node = CLI/SDK/app, light mode, libp2p, holding + key shares 3-of-5, earned seats, hedged 3+1 fetch, relays,
  indexing, one wallet many nodes, operator join US-022, concentration published; bonds/fees NOT FINAL).
- §3.12 Drift/maintenance (natural selection, no repair role, self-heal, U34 drift.ts, verification pending on critical drift).
- §3.13 Privacy/security/compliance; §3.14 Observability; §3.15 Admin/ops (U34 logs/traces/health, rate limits; telemetry opt-in DECIDED).
- §4 End-to-end use cases (≥12): table on login site; site owner claims & prices; node operator joins pilot; contributor earns first fee;
  enterprise per-end-user; cloud agent uses home login; newcomer onboarding; fallback on broken route; protected site; drift self-heal;
  refund right earned/lost; site opts out; agent key revoked; programmatic sign-up with passkey.
- §5 NFRs: measured only (67 ms vs 7.1 s; 950 vs 3,404 ms over 94 domains; 42/100 fresh-site browserless Sept 2026; 641 sites 26 Oct;
  replay medians; learn 3.1–23.6 s; 11/11 core sites; 26/35 rebuild sites 74% median 23 s; preflight 9/10; Lean 68 theorems 510k MC;
  Settlement 45 tests; ~$0.006/write Arc; 16/16, 10/10, 0.4 s decisions) else UNMEASURED; PRD targets as TARGET (UNMEASURED).
- Assemble → prd/unbrowse-features-and-user-stories.md; count features/stories/use cases and SHIPPED vs DECIDED vs NF.
- Commit: git -c user.name='Lewis Tham' -c user.email=lewis@unbrowse.ai commit (no AI trailer). Push branch; gh pr create --base staging
  --title 'PRD: Unbrowse features, use cases and user stories (finalized)'. Never merge.
- memory-index add_observation on Unbrowse 798fb3b73449 (vault work): PR link + counts + top contradictions.
- run_report done with PR link, path, counts, contradictions.
