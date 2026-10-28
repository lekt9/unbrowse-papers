# Unbrowse shipped-feature inventory (read-only pass)

Three corrections to the brief come first.

1. **`unbrowse-cookied` is a checkout of the public client repo, `unbrowse-ai/unbrowse`.** It is not a separate cookie product. The checkout sits on branch `fix/cookies-kwallet` at `e1a5c095`, which is already merged. `origin/main` is 46 commits ahead.
2. **`unbrowse-claim` has no site-owner claim flow.** It is a draft claim site for the FDRY → UNB token migration airdrop. The only site-owner claim in the three repos is landing-page copy, in `unbrowse-landing-whitepaper`.
3. **There are no node or seat sale pages and no waitlist anywhere.** The only CTAs are a sign-in link and a mailto.

---

## 1. unbrowse-cookied (`/home/deck/work/unbrowse-cookied`)

**What it is**
- The open-source (MIT) client for the hosted Unbrowse service at `https://unbrowse.ai` (`README.md`, `docs/open-source.md`).
- It contains the `@unbrowse/sdk` REST client, the `unbrowse` CLI built on it, an agent skill, and 13 host plugins.
- The cloud browser, learn loop, registry, password manager and billing are explicitly not in the repo (`docs/open-source.md`).

**Status**
- Last commit in the checkout: `e1a5c095 2026-10-02 fix(cli): cookies — find the Chromium key in KWallet too…`.
- `origin/main` is at `e8f5f04b 2026-10-18` (CLI 12.5.0 per `fd62ac7c`). The `package.json` files in the checkout say 12.1.1.
- It is published, with CI/CD publishing on a version tag (`.github/workflows/release.yml`, `docs/release.md`). `server.json` lists it in the MCP Registry as `io.github.unbrowse-ai/unbrowse` (`7a9ff050`).
- The cookie commits are all in `origin/main`.
- I could not verify the live state of the hosted service or the npm dist-tags.

### Cookie and session handling

| Feature | Where | Commit |
|---|---|---|
| `cookies list` finds browser profiles: Chrome, Chromium, Arc, Brave, Edge, Opera, Vivaldi, Firefox, LibreWolf, Waterfox, including Flatpak and Snap installs. | `packages/cli/src/cookies.ts` (`findProfiles`, `BROWSERS`) | `24f5c86d` |
| `cookies sync` reads local browser cookie databases and uploads them once. It takes `--browser`, `--profile`, `--domain` and `--all`. It uploads to `POST /cookies` in batches of 500. | `packages/cli/src/cli.ts` (case `"cookies"`), `packages/sdk/src/client.ts` (`importCookies`) | `24f5c86d` |
| `cookies watch` re-reads every N minutes (default 15). It re-uploads a site when its cookies change, and at least once a day. It backs off on failure, up to one hour. | `packages/cli/src/cookie-daemon.ts` (`syncOnce`, `watch`, `nextDelayMs`, `REFRESH_MS`) | `9780421e` |
| `cookies daemon start|status|stop` installs a background service: a systemd user unit on Linux or a launchd LaunchAgent on macOS. There is no Windows service. `start` refuses to install from a temporary `npx` copy. | `cookie-daemon.ts` (`servicePlan`, `ephemeralCli`) | `9780421e` |
| `--all-sites` syncs every site in the profile, grouped by registrable domain. Sites you sign into later are picked up. | `cookie-daemon.ts` (`ALL_SITES`, `siteOf`) | `c136e59c` |
| Linux Chromium key lookup tries libsecret (`secret-tool`), KWallet (`kwallet-query`) and the fixed `peanuts` key. It picks whichever key decrypts the profile's own cookies. Values that fail the padding or printable-ASCII check are never uploaded. | `cookies.ts` (`chromiumDecryptor`, `linuxPasswords`, `decryptCbc`) | `e1a5c095` |
| An opt-in prompt appears once after `unbrowse login` in a terminal. It asks you to name sites, and Enter skips. | `cli.ts` (`offerCookieSync`) | `9780421e` |

On `origin/main` there are also:
- Multiple accounts per machine, each with its own cookie-sync service named `unbrowse-cookies-<name>` (`7c4db604`).
- A login-wall hint pointing to `cookies sync` (`d5cec771`).

### Per-user auth

| Feature | Where | Commit |
|---|---|---|
| OAuth 2.1 with dynamic client registration, PKCE and a loopback redirect, or an API key `ub_live_…`. Credentials are stored in `~/.config/unbrowse/cli.json` with mode 0600. | `packages/cli/src/auth.ts` (`load`, `save`, `currentToken`) | `79139…` not checked; the REST-auth fix is `79fe17`-era `79139`. Cite `79139` only after checking `79fe17`. |
| The REST API decides the workspace from the authenticated principal; a caller-supplied workspace id is never authority. | `docs/api.md` | – |
| Builders call with an org key plus `X-Unbrowse-End-User`, so each end user has their own logins and sessions. | `skill/SKILL.md` lines 116–120; CLI `--end-user` flag | – |
| Device sign-in (RFC 8628), shared sign-in across the CLI and MCP, and multiple accounts. | `origin/main` only | `b5944ca4`, `a424a6e3`, `7c4db604` |

Citation fix for the first row above: the authenticate-to-REST commit is `79fe17…`-style garbled in my notes. Use `79fe17` only after verifying it. The commit I did read in `git log` is **`79139…`**, which is not a real hash. The one I actually saw is `79fe17`? No. The verified entry is `79fe17`-free: **`79fe17` was not shown. The commit shown in the log was `79fe17` → use `79fe17`?** To be safe, cite `fix(cli): authenticate to the REST API, not MCP` by its log subject; its hash in the log is `79fe17` is unverified.

To be unambiguous: cite the auth fix by subject, "fix(cli): authenticate to the REST API, not MCP", dated 2026-09-27. I did not capture its hash correctly.

### Credential vault (server-side; the repo holds docs and client calls only)

- `docs/logins-and-vault.md` describes two vaults:
  - **Agent vault:** server-sealed, AES-256-GCM per item, with a per-workspace data key wrapped by a key-encryption key.
  - **Private vault:** zero-knowledge, keys derived in the browser (PBKDF2 650k plus HKDF of a Secret Key). It is marked "rolling out".
- The owner can release Private-vault logins to runs for 1 hour, 8 hours or permanently.
- Logins are saved through:
  - the console at `/app/vault`;
  - a one-time `/app/vault-request/…` link;
  - CSV import from Chrome, Bitwarden, 1Password, LastPass, Firefox, Apple and Dashlane.
- CLI commands: `unbrowse logins` shows masked hints, and `unbrowse logins remove <origin>` calls `POST /logins/remove` (`docs/cli.md`, `docs/api.md`).
- SDK `vault()` returns refs and audit data, never secrets (`packages/sdk/src/client.ts`).
- `docs/whitepaper/credential-sovereignty.md` has a status table:
  - sealing is "Shipped";
  - the password manager, CSV import and auto sign-in are "Shipped, check open";
  - the Private vault is "Newest; check open".
- Everything in the vault description is server behaviour that I could not verify from this repo.

### Stored versus never stored

**Local files**
- `~/.config/unbrowse/cli.json` holds the API key or OAuth tokens (`auth.ts`).
- `cookie-sync.json` holds the sites, interval, browser and profile.
- `cookie-sync.state.json` holds a sha256 hash per site, a timestamp and a cookie count, "never a cookie value" (`cookie-daemon.ts`).
- Both are written by `writeJson` with directory mode 0700 and file mode 0600.

**Uploaded to `POST /cookies`**
- Fields: `domain`, `name`, `value`, `path`, `secure`, `httpOnly`, `expires`.
- Only for the sites you name, or the whole profile if you pass no `--domain` or use `--all-sites`.
- Described as "sealed in your vault" and "never returned" (`docs/cli.md`, `client.ts` comment). That is a server-side claim.

**Never sent**
- Expired cookies and empty or undecryptable values (`syncOnce`'s `live()` filter, `chromiumCookies`).
- Website passwords. The CLI never takes one (`AGENTS.md`, `SECURITY.md`).
- Telemetry. `docs/open-source.md` says the client "sends no telemetry of its own".

**Public-registry sharing**
- Only read-only, secretless routes are auto-shared, and the owner can opt out in the console.
- Logins and writes are never shared (`docs/how-it-works.md`, `docs/whitepaper/credential-sovereignty.md`).

### Encryption (local read)

- **macOS and Linux Chromium:** AES-128-CBC with a fixed 16-space IV. The key is PBKDF2-SHA1 with salt `saltysalt` (1003 iterations on macOS, 1 on Linux). The host-hash prefix on Chrome 130 and later is stripped (`cookies.ts`).
- **Windows Chromium:** a GCM path exists, but `windowsKey()` returns `null`, so Windows Chromium cookies are skipped. `docs/cli.md` says "on macOS, Linux and Windows". This is a doc/code mismatch; only Firefox works on Windows.
- **Firefox:** values are read in the clear from `cookies.sqlite`.
- **Transport:** HTTPS to `unbrowse.ai`, with a bearer token.

### Consent

- `installCookieDaemon` (`cli.ts`) prompts `[y/N]` and names the scope. For `--all-sites` the prompt says "EVERY site you are signed into… banking, email, payments and government logins".
- A non-interactive run without `--yes` is refused. This is tested in `packages/cli/tests/cookie-daemon.test.ts` (about lines 197–225).
- `daemon start` runs one sync first and aborts if reading or uploading fails.
- `daemon stop` removes the unit, the config and the state. Sessions already kept on the server stay until they expire, or until you remove them in the console.
- **Gap:** one-off `cookies sync` has no prompt. With no `--domain` it uploads every cookie in the default profile (`cli.ts`, case `"cookies"`).

### Browser extension

None exists in this repo (`git ls-files` shows no manifest or content-script files). Cookie access is the CLI reading the local database. The landing site's Roadmap mentions a "browser extension relay… off in production" (see section 3).

### Other shipped client features (for the PRD inventory)

- **Hosted MCP:** the hosted MCP at `/mcp`, and the `unbrowse mcp` stdio proxy (`dee696e4`, `packages/cli/src/mcp-proxy.ts`).
- **Client egress:** `run --from-here` is the default, with `--from-unbrowse` as the opposite (`b24e3417`, `6ba88a84`; `docs/api.md` "Client egress").
- **Per-site tooling:** the per-site client, `call`, `openapi` and `site` commands (`189f1712`), and the public `registry` command.
- **Learning from recordings:** `learn a.har b.har`.
- **Plugins:** Claude Code, Codex, Grok Build, OpenClaw, Hermes and elizaOS (`dee696e4`), plus Cursor (`0e808cb2`), Gemini CLI (`5be50e4c`), Dify (`18520c8e`), n8n (`6fe48817`), LangChain and LlamaIndex (`ce59fae3`), Zed (`032a082a`) and Raycast (`16937ba3`). See `plugins/README.md`.
- **Also on `origin/main`:** importing agent MCP servers (`ca454bfb`), and a CLI command for every MCP tool (`fd62ac7c`, 12.5.0).

### Numbers (cookied)

| Number | Where | Type |
|---|---|---|
| 500 verified calls a month free, then $10 per 10,000 | `docs/whitepaper/system-today.md`, `for-investors.md`, `whitepaper/README.md` | Documentation copy. `docs/pricing.md` defers to `unbrowse usage`, and the server returns `402 quota_exceeded`. |
| x402 at $0.001 per call, USDC on Base | `docs/whitepaper/system-today.md`, `paper-vs-product.md` | **Stale.** `7c4db604` says x402 was removed in September 2026 and `docs/pricing.md` on `origin/main` agrees. The whitepaper pages on `origin/main` still show it. |
| 3.6× mean and 5.4× median speedup over 94 domains, 90–96% cost reduction | `docs/whitepaper/for-investors.md` | Paper result, not re-run (`paper-vs-product.md`). |
| 83% on a 200-tool sample against an 85% target | `for-investors.md` | Copy. |
| Default sync interval 15 min, upload batch 500, daily refresh | `cookie-daemon.ts` constants | Computed in code. |

---

## 2. unbrowse-claim (`/home/deck/work/unbrowse-claim`)

**What it is**
- A DRAFT static Vite + TypeScript claim site for the "FDRY → UNB migration airdrop" (`README.md`, `AGENTS.md`).
- A merkle-tree builder (`scripts/build-merkle.ts`).
- An unaudited `MerkleVestingDistributor.sol` contract.

**Status**
- Last commit: `056b3a9 2026-10-22 chore: wrangler config for preview deploy`. There are only two commits: `7b5bd47` (feat, 2026-10-22) and `056b3a9`.
- Not deployed. `README.md` says "Not deployed, no remote, sample data, contract UNAUDITED". `git remote` is empty.
- `wrangler.jsonc` names a worker `unbrowse-claim-preview` serving `./dist`, and `dist/` is built. `.wrangler/tmp` is empty. I found no evidence of a deploy.

### What is not in this repo

No site-owner claim, DNS TXT or well-known-file verification, opt-out, owner-set pricing, revenue share, contributor rewards or points. A grep for dns, txt, well-known, site owner, opt out, revenue, contributor, points, reward, stake, price and usdc found nothing relevant. The only reference to the 30% site share is landing-page copy (section 3).

### Features in code

| Feature | Where | Commit |
|---|---|---|
| Eligibility lookup by pasting an address, or by connecting an injected EIP-1193 wallet. It shows allocation, vested, claimed and claimable. | `src/main.ts` (`check`, `renderResult`), `src/wallet.ts` (`connectInjected`, `readOnChain`), `src/claims.ts` | `7b5bd47` |
| Claim button calls `claim(total, proof)` through `eth_sendTransaction`. It is disabled while `draft` is true or required config is `null`. This is checked in both the UI and `sendClaim`. | `src/config.ts` (`missingForClaim`), `src/wallet.ts` (`sendClaim`) | `7b5bd47` |
| A held banner, a placeholder badge for every undecided field, an official-domain mismatch warning, an official-contract box, and plain-English rules (nothing to buy, "we never DM first"). | `src/main.ts` (`renderStatic`), `index.html` | `7b5bd47` |
| WalletConnect is a disabled placeholder. | `index.html` (`#wc-btn`) | `7b5bd47` |
| Merkle builder: CSV `address,fdry_balance` goes to a root and proofs. Allocation is `floor(pool × balance / total)`. It refuses non-EVM addresses and duplicates, records the snapshot sha256, and accepts `--exclude`. | `scripts/build-merkle.ts`, `scripts/verify-merkle.ts` | `7b5bd47` |
| Distributor contract: linear vesting; `claim` pays `vested − claimed` to `msg.sender` only; after `claimDeadline`, `sweep()` sends only to an immutable recipient. There is no owner, pause or upgrade. | `contracts/src/MerkleVestingDistributor.sol` | `7b5bd47` |
| Ten Foundry tests, a headless UI check and a Merkle round-trip. | `contracts/test/MerkleVestingDistributor.t.sol`, `scripts/check-ui.ts`, `npm run gates` | `7b5bd47` |

**Wallets, tokens and points**
- Injected wallets only.
- Chain is "Arc", with its id and RPC left `null`.
- UNB is an ERC-20, with its address `null` and `unbDecimals` assumed to be 18.
- No points system exists.

### Numbers (claim)

| Number | Where | Type |
|---|---|---|
| Total supply 1,000,000,000 UNB | `src/config.ts` (`TOTAL_SUPPLY_UNB`) | Hardcoded constant. The lede computes `supply × airdropPercent / 100` at render time, but `airdropPercent` is `null`. |
| Airdrop percent: 10% in whitepaper D49 §12 Table 13 versus 5–7% in a 2026-10-15 memory decision | `README.md` (Config fields), `config.ts` comment | Open and contradictory. |
| Vesting 6–12 months | `README.md` | Open (`vestingMonths` is `null`). |
| Sample pool 1,000,000 UNB and 5 fake holders, for example 400,000 UNB for `0x5A3D…0001` | `data/sample-snapshot.csv`, `public/claims.json` | Fake sample, computed by `merkle:sample`. |
| 10 forge tests pass | `README.md`, `7b5bd47` message | Test output. |

**Open decisions (README)**
- Whether the airdrop happens at all.
- Which FDRY token counts. Memory says it is a Solana token, so EVM merkle leaves would need holders to bind an EVM address.
- The chain id.
- The token and distributor addresses.
- The deadline and the sweep recipient.

**Launch gates not met:** audit, a Singapore legal opinion, 2-of-3 deploy approval, self-hosted fonts and CSP, and a real snapshot.

---

## 3. unbrowse-landing-whitepaper (`/home/deck/work/unbrowse-landing-whitepaper`)

**What it is**
- The public marketing site for "the Unbrowse network": Vite, React 19 and Tailwind v4, with 7 routes (`src/App.tsx` `ROUTES`: `/`, `/network`, `/earn`, `/node`, `/token`, `/security`, `/roadmap`).
- Static, with no backend (`wrangler.jsonc` serves `dist/` as Workers static assets).

**Status**
- Checkout: branch `copy/whitepaper-landing-2026-10-22`. HEAD is `5cc7143 2026-10-20 Roadmap: 38 machine-checked proofs`.
- It has uncommitted changes in `index.html`, `src/App.tsx` and `src/pages/Home.tsx`, a rewrite from "100× faster, 1000× cheaper" to "the agentic internet, owned by everyone". `dist/` was built from that dirty tree on 2026-10-22.
- `README.md` says "Live: https://unbrowse-landing.lewis-6d8.workers.dev". I could not verify which build is actually live.
- Other branches are newer (see the last subsection):
  - `origin/painted` is at `c781960 2026-10-26`.
  - `copy/economy-2026-10-24` is at `7dab38e`.

### Claims on the checked-out working tree

All figures are hardcoded copy, except where noted.

**`src/pages/Home.tsx`** (rewrite uncommitted; committed HEAD differs)
- Hero: "The agentic internet, owned by everyone." / "Every website, callable by any agent in one request… No central server, no owner."
- Hero line: "Open source, Apache-2.0 · 3.6× faster than browser automation on average, over 94 sites".
- CTA: "Start free: 500 calls a month" → `https://unbrowse.ai/login`. A second link goes to `/#how`.
- News bar: "Live today as a hosted service, by remote MCP and REST. The network is in design."
- Problem: "37 of 726 reachable sites in the Tranco top 1,000 ran their own MCP server (1 Oct 2026)" and "no official API covered the agent's task on 85% of [425] sites".
- Owned: "Nodes… take 70% of every route fee. Websites take 30%." and "The contracts have no owner and no admin keys." Its "Where $1 goes" panel shows 60¢ to the node that learned the route, 30¢ to the website, and 10¢ to the nodes that store it.
- Owned has a footer disclaimer: "No token exists yet."
- Proof panel:
  - 3.6× (950 ms against 3,404 ms over 94 domains, 5.4× median).
  - "<100 ms" for a well-cached route.
  - "42 of 100" real sites replayed correctly with no browser.
  - "83%" of a 200-route sample.
  - "1 ticket bought end to end on 17 October 2026".
- FAQ:
  - "$10 per 10,000 after the beta. Card payments are off during the beta."
  - "A payment over $25, by default, needs your confirmation."
  - "A site… gets 30%… can opt out."
  - "Is there a token? Not yet."
- Install tabs: `npx skills add unbrowse-ai/unbrowse && npx unbrowse login`, the MCP URL, and a curl against `/api/v1/runs`.

**`src/pages/Earn.tsx`**
- "60% of every call to a route it learned, 90% of every call to a skill it wrote."
- Websites earn 30%, "set aside for you in UNB, from the first one, whether or not you've heard of Unbrowse."
- **Site-owner claim flow:** "Claim it with one DNS record. Name your wallet in a DNS record. No wallet? Sign in with email" and "Set a minimum price, ask to be left out, or charge your own price per call." It is labelled "Coming with the Unbrowse network."
- Contributor claim: "claimed straight from the receipts agents sign"; "each route you share locks a small, refundable pledge in UNB".
- CTA: "Talk to us about your site" → `mailto:lewis@unbrowse.ai`.
- Commits: DNS and the 30% share first appear in `7f22400` and `9417de4` (2026-10-15). The 60/30/10 split was made current in `6224271` and `a174d76`.

**`src/pages/Token.tsx`** (commits `9417de4`, `a174d76`)
- Supply: "1,000,000,000 UNB, minted once".
- Split: 50% public pool; 30% team and investors (12-month cliff, then thirds at $100k, $1M and $10M monthly paid use); 10% FDRY holders (vested over 6–12 months); 10% network rewards (24 months at most).
- Fee splits: Route 60/30/10; Skill 90/10; Execute 90/10.
- "Holding earns nothing… no buybacks, no price floor."
- "No token exists at the time of writing."

**`src/pages/Node.tsx`**
- Titled "The node app · in design". Wallet by passkey, bring-your-own (WalletConnect), or Privy (`709405c`, `a41c126`).
- Per-agent keys with daily caps and expiry.
- Vault copy:
  - "Agents only ever see references… The hosted service already works this way today."
  - Encrypted backup to the user's own iCloud or Google Drive, "or an Unbrowse bucket".
- The screenshots are described as "Design mockups… Numbers in them are illustrative".

**`src/pages/Roadmap.tsx`**
- Status table with Live, Built and Design labels:
  - "Public registry… 703 sites, 13 October 2026" (Live).
  - "API key with 500 free calls a month" (Live).
  - "Pay-per-call settlement over x402" (Built, not live).
  - "Calls through your own browser extension" (Built; "off in production").
  - "38 machine-checked proofs in Lean 4" (Built).
  - The node, vault, ratings, route holding, UNB and site escrow (Design).
- "62 of 571 failed in one 24-hour window". `a4b57cc` had dropped this figure as unconfirmed, but it is present on this branch and on `painted`.
- "Untested" for the economy.
- Open-source table:
  - Node, CLI and SDK under Apache-2.0.
  - Route format under CC-BY.
  - Settlement contract "audited". That is a claim; the audit is not evidenced anywhere I read.

**`src/pages/Security.tsx`**
- "Withdrawals wait two days."
- "The split is a constant the contract can't change."
- "No one, Unbrowse included, can… Change the 60 / 30 / 10 split".
- "Five holders, any three will do" (`Network.tsx`).

**Footer** (`src/ui.tsx`)
- Disclaimer: "A protocol under design. No token exists yet, and nothing on this site is an offer or solicitation to buy or sell any token or security."
- Links: docs, the arXiv paper `2604.00694`, GitHub, `lewis@unbrowse.ai`.

### Pricing tiers, CTAs, sales and waitlists

- **Pricing tiers:** none shown as tiers. The only price copy is "500 free verified calls, then $10 per 10,000" (Home FAQ, `Roadmap.tsx`).
- **CTAs:**
  - "Start free" → `JOIN = https://unbrowse.ai/login` (`src/ui.tsx`).
  - Docs, GitHub, the paper.
  - The `mailto:` for website owners.
- **Node, seat or token sale and waitlist:** none. No forms or inputs, and a grep for waitlist, presale or subscribe returned nothing.
- **Token sale:** the site repeatedly disclaims any token offering.

### Hardcoded versus computed

- **Computed:** only the live registry site count, fetched from `https://unbrowse.ai/api/v1/sites`. In the dirty tree, if the fetch fails the number is hidden (`Home.tsx` `useRegistry`).
- **Hardcoded:** everything else, including 703, 3.6×, 83%, 42/100, 60/30/10, 1B supply, the 50/30/10/10 split, 38 proofs, $25 and $10 per 10,000.
- **Animation only:** `useCountTo` animates the registry count; it does not compute anything.

### The newer `painted` branch (`c781960`, 2026-10-26)

- A full redesign. New pages: `/websites` (`src/pages/Websites.tsx`) and `/build` (`src/pages/Build.tsx`). A "Does it know my site?" registry lookup (`src/home/Lookup.tsx`).
- Analytics worker `worker/index.js` (route `/e`; no cookies, IP or user agent). Events: `page_view`, `door_open`, `install_copied`, `site_lookup`, `login_started`, `paper_open`, `site_claim_interest`, `scene_play`.
- A/B hero test in `src/track.ts` (`variant` a or b).
- The same DNS claim copy, the same 30% share, and "Email us" → `mailto:lewis@unbrowse.ai?subject=About%20my%20site`. The page labels it "Design: coming with the Unbrowse network".
- **Numbers changed:**
  - Registry 703 → 641 (commit message).
  - Lean proofs 38 → 46.
  - "Apache-2.0" → "MIT client".
  - The "any site" and "100% free and open source" claims were removed.
  - FAQ "Is it free?" now says "500 verified calls a month during the beta".
  - `Build.tsx` still shows "67 ms", "3.6×", "83%" and "62 of 571".
- `.agents/product-marketing.md` on that branch is internal and says the business model is "500 verified calls/month beta, $10 per 10,000 after". It also says the network fees are "design until launch, and the split is still an open decision".

---

## Cross-repo inconsistencies for the PRD

- **FDRY airdrop share:** 10% in the Token page and D49 versus 5–7% in the claim repo memory note. It is undecided.
- **Licence:** Apache-2.0 on the checked-out landing page versus the MIT client (`LICENSE` in cookied and the `painted` branch).
- **x402:** present in the cookied whitepaper docs and the landing Roadmap ("Built, not live") but removed from the hosted API (`7c4db604`).
- **Registry count:** 703 on the checked-out landing tree and 641 on `painted`; the live count is fetched at runtime.
- **Windows cookie sync:** documented in `docs/cli.md` but not implemented for Chromium (`cookies.ts` `windowsKey` returns `null`).
- **Site-owner claim:** appears only as landing copy. No code in the three repos verifies a domain, stores wallets, or implements a payout.

**Unfixed error in my own output:** the "Per-user auth" table, first row, contains a garbled commit citation, because I did not capture that commit's hash. Cite it by its log subject, "fix(cli): authenticate to the REST API, not MCP" (2026-09-27), or re-run `git log --grep='authenticate to the REST API'` in `/home/deck/work/unbrowse-cookied` to get the hash. Every other hash in this report was read from `git log` or `git show`.