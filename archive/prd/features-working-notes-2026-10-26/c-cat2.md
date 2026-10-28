
### 3.4 Tool surfaces: MCP, CLI, REST API, SDK, host plugins

Hosted features below are read from `U6` `origin/master` (`1998771`). Production was last shipped at `63a3290` (15 Oct). A hosted feature is tagged `SHIPPED (live)` when it is long-standing (gates G0–G25 closed in Sept 2026) or publicly documented in the published CLI 12.5.0; otherwise `SHIPPED (built)` with "hosted master, deploy not checked".

#### F-TOOL-01 Hosted remote MCP server — `SHIPPED (live)`
Source: `U6` `src/lib/unbrowse/mcp.ts` (`6f62957`), `src/routes/mcp.ts`; endpoints `https://unbrowse.ai/mcp` and alias `https://v3.unbrowse.ai/mcp` (`deploy/cloudflare/wrangler.jsonc`); server card `/.well-known/mcp/server-card.json`; MCP Registry entry `io.github.unbrowse-ai/unbrowse` (CLI `server.json`, `fd62ac7c`).
Tool families on master: core (`unbrowse_discover`, `_run`, `_inspect`, `_resume`, `_cancel`, `_scrape`, `_map`, `_sites`, `_usage`, `_credits`, `_forget`, `_learn`, `_index`, `_index_status`, `_connect`, `_import_mcps`); cloud browser (`unbrowse_browse_open/snapshot/act/finish/close`); credentials (`unbrowse_credentials_list/request/status`); session replay (`unbrowse_replay_list/search/get/timeline/ask`); dynamic per-site tools (`my__<site>__<op>`, `org__…`, `skill_…`). `tools/list_changed` is sent after a learn (G65). Tool names use `_`; `unbrowse mcp` rewrites them for strict hosts.

- **S-TOOL-1.** As an agent developer, I want one MCP URL to add to my agent, so that it can use websites without installing a browser.
  - Given Claude Code with the remote MCP added and signed in, when the agent asks for a site's data, then it can call `unbrowse_discover` then `unbrowse_run` and receive structured JSON.
  - Given the agent learns a new site, when the learn finishes, then the client receives `tools/list_changed` and sees the new per-site tool.

#### F-TOOL-02 Runs with `input_required` and resume — `SHIPPED (live)`
Source: `U6` `types.ts` `RunStatus`; `POST /runs/:id/responses`; MCP `unbrowse_resume {runId, answers}`; sign-in elicitation JSON-RPC `-32042` with a one-time save-login URL (`signin-elicitation.test.ts`). CLI exit codes: 0 ok, 1 error, 2 input required, 3 sign-in needed, 4 not verified (CLI 12.5.0).
A run moves through `accepted, working, input_required, succeeded, failed, outcome_unknown, cancelled, expired`. A requirement has a kind (`data, choice, authentication, verification, approval, unsupported`), a revision, the affected action, a schema, options, a sensitivity and an interaction URL. Answers carry the expected revision and an idempotency key. A run is `succeeded` only when the outcome is independently verified (F-VER-01).

- **S-TOOL-2.** As an AI agent, I want a missing input to come back as a question, not a failure, so that I can ask my user and carry on.
  - Given a booking run that needs a date the request did not give, when run, then the status is `input_required` with kind `data`, a schema for the date and the run id.
  - Given the agent answers with `unbrowse_resume` and the current revision, when resumed, then the run continues from the same state without repeating earlier steps.
  - Given an answer carrying a stale revision, when sent, then it is rejected and the current requirement is returned.
- **S-TOOL-3.** As an agent developer scripting the CLI, I want distinct exit codes, so that my script can tell "needs input" from "failed".
  - Given a run that needs sign-in, when `unbrowse run` exits, then the exit code is 3.

#### F-TOOL-03 REST API `/api/v1` with OpenAPI — `SHIPPED (live)`
Source: `U6` `src/lib/unbrowse/openapi.ts` (`2a8b52a`), `http.ts`; served `/openapi.json`, `/llms.txt`, `/docs/*.md`.
Groups: runs (`/runs`, events, responses, cancel), pages (`/scrape`, `/index`), discovery (`/capabilities/search`, `/sites`, `/sites/{host}[/readiness|/official|/mcp|/skill.md|/openapi.json|/call/{tool}]`, `/marketplace`), plain-language queries (`/queries`, `/q/{id}`), connectors, logins and vault (`/logins`, `/vault`, `/accounts/*`), learning (`/learn`, `/learned/*`, `/skills`), orgs, replays, cookies and relay, apps and scopes, workspace and account (`/usage`, `/me`). The workspace is decided from the authenticated principal; a caller-supplied workspace id is never authority (CLI `docs/api.md`).

- **S-TOOL-4.** As an agent developer without MCP, I want a documented HTTP API, so that I can call Unbrowse from any language.
  - Given an API key, when I `POST /api/v1/runs` with an intent, then I get a run id and can poll `/runs/{id}` to a final status.
  - Given a request naming another workspace's id, when sent, then it acts only on the key's own workspace.

#### F-TOOL-04 Public CLI `unbrowse` with MCP parity — `SHIPPED (live)`
Source: CLI `packages/cli/src/cli.ts` (npm `unbrowse` 12.5.0, `fd62ac7c`, 18 Oct); `tests/mcp-parity.test.ts` fails if an exported MCP tool has no command. Licence MIT (CLI `LICENSE`).
Commands: account (`login [--key|--device|--account]`, `accounts`, `logout`, `whoami`, `usage`, `mcp [add]`); runs (`discover`, `run`, `inspect`, `resume`, `cancel`, `scrape`, `index`, `learn`, `learned`); logins and cookies (`logins [remove]`, `cookies list|sync|watch|daemon`, `mcps import`); registry (`registry`, `site`, `openapi`, `call <host> <tool>`); parity commands for every MCP tool (`map`, `sites`, `forget`, `connect`, `credits`, `browse *`, `credentials *`, `replay *`, `tools`, `tool`). Runs go out from the caller's own IP by default (`--from-here`; `--from-unbrowse` to use Unbrowse's egress) (`b24e3417`, `6ba88a84`).

- **S-TOOL-5.** As an agent developer, I want every MCP tool available as a shell command, so that agents without MCP support can use the same features.
  - Given any tool exported by the MCP server, when the CLI test suite runs, then a matching CLI command exists or the build fails.

#### F-TOOL-05 SDK `@unbrowse/sdk` — `SHIPPED (live)`
Source: CLI `packages/sdk/src/client.ts` (`219573de`).
Methods: `run`, `inspect`, `events`, `resume`, `answer`, `wait`, `cancel`, `runOnClient`, `egress*`, `importCookies`, `discover`, `capability`, `skills`, `learn`, `learned`, `harnessYaml`, `skillMd`, `scrape`, `index*`, `usage`, `me`, `logins.*`, `accounts.*`, `connectors.*`, `vault` (returns references and audit data, never secrets), `sites`, `site`, `openapi`, `forSite`, `siteMcpUrl`.

- **S-TOOL-6.** As an agent developer, I want a typed client, so that I don't hand-write HTTP calls and polling.
  - Given the SDK and an API key, when I call `run()` then `wait()`, then I receive the final run with its status and result.
  - Given I call `vault()`, when it returns, then it holds references and audit rows only, with no secret values.

#### F-TOOL-06 Host plugins that redirect the agent's browser to Unbrowse — `SHIPPED (live)` (published in the public repo)
Source: CLI `plugins/*` and `plugins/README.md` (`5f3721f5`, 18 Oct): Claude Code, Codex, Grok Build, Cursor, OpenClaw, Hermes, elizaOS, Dify, n8n, LangChain, LlamaIndex, Zed, Raycast; Gemini CLI extension (`gemini-extension.json`). The Claude Code, Codex, Grok Build, OpenClaw, Hermes and Cursor plugins add a pre-tool hook that denies the host's built-in browser and points the agent to Unbrowse. Positioning as a drop-in browser for agents is Lewis's decision of 26 Oct (MEM 5ebf8f40aa40).

- **S-TOOL-7.** As an agent developer on Claude Code, I want my agent to use Unbrowse instead of its built-in browser, so that I don't have to rewrite prompts.
  - Given the Claude Code plugin is installed, when the agent tries the built-in browser tool, then the hook denies it and names the Unbrowse tool to use.

#### F-TOOL-07 Per-site MCP scopes, per-site OpenAPI and skill files — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `scopes.ts`, `registry/site-pack.ts`, `registry/tools.ts`, `registry/site-api.ts` (`cbb27fa`), `deploy/cloudflare/hosts.js`; OpenAPI 3.1 validated against the official schema (G107).
Each known site gets an MCP scope (`/mcp/<app.domain>`, `<site>-mcp.unbrowse.ai`), a `skill.md`, an OpenAPI 3.1 document and a `/call/<tool>` contract; an agent-skills index is at `/.well-known/agent-skills/index.json`.

- **S-TOOL-8.** As an agent developer who only needs one site, I want an MCP endpoint scoped to that site, so that my agent sees only its tools.
  - Given `/mcp/<host>`, when the agent lists tools, then only that site's tools appear.

#### F-TOOL-08 Local node: CLI, four MCP tools and a localhost HTTP API — `SHIPPED (built)`
Source: U34 `src/cli.ts:634-646` (`resolve`, `execute`, `feedback`, `login`, `skills`, `skill`, `sessions`, `mcp`, `health`, `setup`); `src/mcp.ts` (`ae0738c`, `a058f18`): tools `unbrowse_resolve`, `unbrowse_learn`, `unbrowse_replay`, `unbrowse_routes`, stdio and Streamable HTTP on `127.0.0.1:6980` with an Origin check; Fastify API on `:6969` (`/v1/intent/resolve`, `/v1/skills/:id/execute`, `/v1/auth/login`, `/v1/skills/:id/verify`, `/v1/stats`, `/health`…). Anything else under `/v1/*` answers 404 `not_available_in_local_node`. Known defect: `unbrowse search` needs a backend and fails on the local node.

- **S-TOOL-9.** As an agent developer who wants nothing to leave the machine, I want a local node with an MCP server, so that my agent learns and replays sites locally.
  - Given the node started with no backend URL, when the agent calls `unbrowse_resolve` with an intent and URL, then the node learns or replays locally and makes no call to an Unbrowse server.
  - Given a request from a foreign Origin to the HTTP MCP endpoint, when received, then it is refused.

#### F-TOOL-09 Node interfaces in the protocol: CLI, SDK and desktop app run by the agent — `DECIDED`; desktop shell `SHIPPED (built)` (partial)
Source: SPEC §8.3 (17 Oct, "the agent runs the node"); PRD §3 screens, US-004 (agent setup string or QR); SPEC §25.4 (registration file lists an optional MCP endpoint). Code: CORE Tauri app `unbrowse-node/app` renders only Overview and Wallet; Routes, Vault, Agent access, Activity and Settings show "This area comes in a later slice" (`app/ui/src/App.tsx`, `screens/NotBuilt.tsx`).
The node is the same software whether a person or an agent runs it; the desktop app adds screens for routes, wallet, vault, agent access, activity and settings.

- **S-TOOL-10.** As a node owner, I want to hand an agent a one-time setup string, so that it connects to my node without seeing my root key.
  - Given a new agent key, when created, then the app shows a one-time setup string or QR code and never exports the root key.

#### F-TOOL-10 Never send a write twice: idempotency keys and `outcome_unknown` — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `send-state.ts` (`4786519`).

- **S-TOOL-11.** As an agent developer, I want a retried write not to repeat, so that a timeout can't book two tables.
  - Given a write whose response was lost, when the agent retries with the same idempotency key, then the write is not sent again and the run reports `outcome_unknown` or the first result.

#### F-TOOL-11 Page primitives: scrape and map — `SHIPPED (live)`
Source: `U6` `fallback/scrape.ts`, `fallback/document.ts` (`a66e96e`): Readability plus Turndown, PDF and docx; 45 s fail-fast deadline (G103). MCP `unbrowse_scrape`, `unbrowse_map`; `POST /api/v1/scrape`.

- **S-TOOL-12.** As an AI agent, I want a page as clean markdown when no route exists, so that I can still read it.
  - Given a URL with no learned route, when `unbrowse_scrape` runs, then it returns the page's main text as markdown within 45 s or fails with a reason.

#### F-TOOL-12 Connected apps through one door — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `connectors/service.ts`, `connectors/composio.ts` (`b99d855`, `fc917bb`); about 7,000 apps in `data/connector-apps.json`; MCP `unbrowse_connect`, `unbrowse_import_mcps` (CLI `ca454bfb`).
Apps that publish their own MCP server or API are connected through it; apps without one use a managed sign-in. An agent's existing MCP servers can be imported.

- **S-TOOL-13.** As an agent developer, I want my agent's existing MCP servers usable through Unbrowse, so that I manage one tool list.
  - Given a local MCP config, when I run `unbrowse mcps import`, then those servers' tools appear alongside Unbrowse's.

### 3.5 Auth handling: accounts, logins, sessions, consent

Two layers are covered. **Signing in to Unbrowse** (how an agent or developer authenticates to the service or node). **Signing in to websites** (how an agent uses a person's account on another site). The protocol rule that agents get references, never values, holds in both the hosted service today and the node design.

#### F-AUTH-01 Sign in to the hosted service by email magic link — `SHIPPED (live)`
Source: `U6` `deploy/cloudflare/auth.js` (`7a03844`), `turnstile.js`. Links single-use, 15 minutes; 5 per email and 20 per IP per 15 minutes (429 `rate_limited`); Turnstile on the link request. No password; no Google or GitHub sign-in. Wallet and Privy sign-in are planned only (NF-43).

- **S-AUTH-1.** As a new developer, I want to sign in with my email, so that I don't create another password.
  - Given my email, when I request a link, then I receive a single-use link valid for 15 minutes.
  - Given a sixth request for the same email inside 15 minutes, when sent, then it is refused with `rate_limited`.

#### F-AUTH-02 Agent and tool authentication: OAuth 2.1 with PKCE, device sign-in, API keys — `SHIPPED (live)`
Source: `U6` `auth.js` (`@cloudflare/workers-oauth-provider`; dynamic client registration; RFC 9728 metadata; separate audiences for `/api` and `/mcp`); device flow RFC 8628 (`/oauth/device_authorization`, `/device`); API keys `ub_live_…` / `ub_test_…` (console `/app/keys`). CLI: OAuth with loopback redirect or `--key`, `--device` sign-in and named accounts (`b5944ca4`, `a424a6e3`, `7c4db604`, CLI 12.5.0); credentials in `~/.config/unbrowse/cli.json`, mode 0600; the CLI authenticates to the REST API, not MCP (`79dca57b`). Identity reaches the service only as an HMAC-signed edge header; a client-sent copy is stripped.

- **S-AUTH-2.** As an agent developer on a headless server, I want to sign the CLI in from another device, so that I don't need a browser on the server.
  - Given `unbrowse login --device`, when run, then it prints a code and URL, and completes once I approve on my phone or laptop.
- **S-AUTH-3.** As an MCP client, I want standard OAuth, so that I connect without pasting a key.
  - Given an MCP client that supports OAuth 2.1, when it connects to `/mcp`, then it registers itself, runs PKCE and receives a token scoped to `/mcp` only.
- **S-AUTH-4.** As a developer with two accounts, I want named accounts on one machine, so that work and personal usage stay apart.
  - Given `unbrowse accounts use work`, when I run a command, then it uses the `work` credentials and its own cookie-sync service.

#### F-AUTH-03 Organisations with per-end-user isolation — `SHIPPED (built)` (hosted master, deploy not checked; documented in the public skill)
Source: `U6` `orgs.ts` (`ece2627`), `docs/orgs.md`; CLI `skill/SKILL.md` and `--end-user`; service keys mint one workspace per person of another product (`/api/v1/service/workspaces`, G44); one-time `/connect/<id>` links for end users with no account.
A builder calls with an org key plus `X-Unbrowse-End-User`; each end user gets their own workspace, logins and sessions.

- **S-AUTH-5.** As an enterprise buyer, I want each of my customers' logins kept apart, so that one customer's agent can never act in another's account.
  - Given an org key and `X-Unbrowse-End-User: alice`, when a run uses a LinkedIn login, then only Alice's saved login and session are visible to it.
  - Given end user Bob has no Unbrowse account, when his first signed-in run needs a login, then he receives a one-time `/connect/<id>` link to save it.

#### F-AUTH-04 Hosted agent vault (server-sealed) — `SHIPPED (live)`
Source: `U6` `vault.ts` (`c2bb03e`): AES-256-GCM, per-workspace data key wrapped by an scrypt key-encryption key, record bound as associated data; single-use leases that expire within a minute; plaintext only through `redeem()`. Disclosure on `/security` (`src/routes/security.tsx`, `0fec72b`): "It is not a zero-knowledge vault"; the server can decrypt vault passwords and kept sessions. The zero-knowledge "Private vault" was removed on 26 Sep 2026 (`U6` `AGENTS.project.md`); see C-23.

- **S-AUTH-6.** As a developer, I want my saved logins encrypted and released only for one step, so that a leak of the store or a log does not expose them.
  - Given a saved login, when a run needs it, then the run receives a single-use lease that expires within one minute, and the value appears in no trace or result.
  - Given the security page, when read, then it states plainly that Unbrowse's server can decrypt the hosted vault.

#### F-AUTH-05 Password manager with 2FA seeds and CSV import — `SHIPPED (live)`
Source: `U6` `passwords/manager.ts` (`f7d5753`), console `/app/vault` (`4f23ca7`), `passwords/csv.ts` (`73f5719`): import from Chrome, Bitwarden, 1Password, LastPass, Firefox, Apple and Dashlane. A login holds username, email, password and an optional TOTP seed; fields are filled per field (`vault: "username|email|password|totp"`); browser snapshots show `[from vault]` instead of values. Emailed codes need a person once; the session is then kept. CLI `unbrowse logins` shows masked hints; `logins remove <origin>` deletes.

- **S-AUTH-7.** As a developer, I want to import my existing password export, so that my agent can sign in to the sites I use.
  - Given a Bitwarden CSV, when imported, then each row becomes a login and the CLI shows only masked hints.
- **S-AUTH-8.** As an AI agent, I want the 2FA code filled for me, so that sign-in finishes unattended.
  - Given a login with a TOTP seed, when the site asks for a code, then the current code is filled from the vault and the agent never sees the seed.

#### F-AUTH-06 Credential requests and approvals by one-time link; one permission authority — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `unbrowse_credentials_request` returns a one-time link `/app/vault-request/<id>`; approval pages `/app/vault-approve/<id>`; `sentinel.ts` (`0fec72b`): allow / deny / ask, scopes `once/session/hour/day/always`, site-bound, with an audit log; `session_reuse` defaults to allow (opt-out), passwords default to ask. Runs answer `approval_required` plus a link, then `unbrowse_credentials_status`.

- **S-AUTH-9.** As an AI agent that hits a login wall with no saved login, I want to send my user a link to add it, so that I never ask for a password in chat.
  - Given no login for `opentable.com`, when the run needs one, then the agent receives a one-time link and the run waits as `input_required` (kind `authentication`).
  - Given the user saves the login through the link, when the agent checks status and resumes, then the run continues signed in.
- **S-AUTH-10.** As a developer, I want password use to ask me by default, so that an agent can't use my bank login silently.
  - Given the default policy, when a run wants to type a stored password, then it waits for my approval with a choice of scope (once, session, hour, day, always).

#### F-AUTH-07 Sign in on replay and keep the session — `SHIPPED (live)`
Source: `U6` gates G40 and G43; per-site session state active / expired / logged_out (`sites.ts`, `unbrowse_sites`); kept-session reuse (`c2bb03e`); session health score retires a dead session before the next run (`learn/session-health.ts`, `30f9ae3`).

- **S-AUTH-11.** As an AI agent, I want an expired session renewed automatically, so that a 401 doesn't end my task.
  - Given a saved login and an expired session, when a replay gets 401 or a login wall, then the service signs in once in a browser from the vault, caches the session and retries.

#### F-AUTH-08 Session import from the user's own browsers — `SHIPPED (live)`
Source: CLI `packages/cli/src/cookies.ts` (`24f5c86d`, `e1a5c095`), `cookie-daemon.ts` (`9780421e`, `c136e59c`); `POST /api/v1/cookies` in batches of 500; values described as sealed and never returned. Browsers: Chrome, Chromium, Arc, Brave, Edge, Opera, Vivaldi, Firefox, LibreWolf, Waterfox (incl. Flatpak and Snap). `cookies watch` re-reads every 15 minutes by default and re-uploads a site on change and at least daily; `cookies daemon start` installs a systemd user unit or a launchd agent (no Windows service). Consent: the daemon prompts `[y/N]` naming the scope; `--all-sites` warns "EVERY site you are signed into… banking, email, payments and government logins"; non-interactive installs without `--yes` are refused (tested). Local state keeps a hash, time and count per site, "never a cookie value".
Known gaps: one-off `cookies sync` has no prompt and with no `--domain` uploads the whole default profile; Windows Chromium is skipped (`windowsKey()` returns null) though docs say Windows works (C-17).

- **S-AUTH-12.** As a developer, I want my agent to use the sessions I already have in Chrome, so that I don't sign in again.
  - Given I am signed in to a site in Chrome on Linux, when I run `unbrowse cookies sync --domain site.com`, then that site's live cookies are uploaded and nothing else.
  - Given I install the background daemon with `--all-sites`, when prompted, then the prompt names banking, email, payments and government logins, and nothing installs unless I answer yes.
  - Given I stop the daemon, when stopped, then its unit, config and state are removed.

#### F-AUTH-09 Local node logins: interactive sign-in, local vault, references in routes — `SHIPPED (built)`
Source: U34 `src/auth/index.ts` (`interactiveLogin`: visible browser, persistent profile `~/.unbrowse/profiles/<domain>`, 300 s timeout, sign-in redirect table for Google, Microsoft, GitHub, Notion, LinkedIn, X, Slack and others); `src/vault/index.ts` (OS keyring first, else AES-256-CBC file with a 0600 key); manifests carry only `auth_profile_ref` (`execution/index.ts:1156-1167`); HttpOnly cookies read over CDP. Browser-cookie import exists but is off in the node (`UNBROWSE_BROWSER_COOKIE_IMPORT=0`). The login flow was not exercised in the 25–26 Oct tests. Judge check "vault-only secrets" passed 19/19 (U34 `.harness/judge-report.md`).

- **S-AUTH-13.** As a node owner, I want to sign in once in a visible browser, so that my local agent can use the site afterwards.
  - Given `unbrowse login --url https://site.com`, when I sign in within 300 s, then the session is saved to the local vault and routes for that site reference it by name only.

#### F-AUTH-10 Agents receive references to logins, never values — `DECIDED`; `SHIPPED (live)` in the hosted service, `SHIPPED (built)` in the local node
Source: PRD US-011 AC, FR-14; README §7; hosted SDK `vault()` refs only; U34 judge "vault-only secrets".

- **S-AUTH-14.** As a node owner, I want an agent that asks for my password to be refused, so that a prompt injection can't extract it.
  - Given a test agent that requests a login's value, when it asks, then it receives an error and the request is logged.

#### F-AUTH-11 What is never stored or shared — `SHIPPED (live)` (hosted), `SHIPPED (built)` (node)
Source: hosted recorder redacts typed secrets including vault-typed usernames (`worker/recorder.ts` `redactSecrets`, G108); a learned capability never stores a captured token (`learn/seal.ts`, G113); session literals scrubbed before public publish (`registry/scrub.ts`, `registry/secrets-scan.ts`); session recordings mask inputs and store typed values as lengths only, block vault and admin pages, and honour GPC (G89); local-browse results are never published; the CLI never takes a website password and sends no telemetry (CLI `AGENTS.md`, `SECURITY.md`, `docs/open-source.md`); node scrub per F-LEARN-02. Chat redaction of typed passwords is a heuristic, "not a guarantee" (`docs/operations/chat-redaction.md`).

- **S-AUTH-15.** As a site user whose session my agent uses, I want no trace or published route to contain it, so that sharing never leaks my account.
  - Given a run that typed a vault password, when its trace is opened, then the password and username appear redacted.
  - Given a learned capability on a signed-in site, when stored, then it holds no captured token.

#### F-AUTH-12 Node vault on the user's device — `DECIDED`; key storage `SHIPPED (built)`, not wired
Source: PRD US-011, FR-14; D51 §8; README §7. Code: CORE `crates/core` root key (secp256k1) in the OS keychain (`identity.rs`, `keystore.rs`, `4384086`), card vault zeroised in the OS keystore (`vault.rs`, `9067b9b`); nothing in `crates/learn` calls it yet.
Logins are stored as website passkeys, derived passwords or stored passwords; sessions stay on the node where the owner signed in and are never copied to other nodes. Import from Chrome, Safari, Firefox or CSV.

- **S-AUTH-16.** As a node owner, I want my logins to live only on my devices, so that no company can read them.
  - Given a login added to the node, when stored, then it exists only in the device vault and no Unbrowse server receives it.
  - Given a session created on my laptop node, when my desktop node needs that site, then it signs in from the login rather than copying the laptop's session.

#### F-AUTH-13 Derived passwords and website passkeys by default — `DECIDED` (not built)
Source: PRD US-012.

- **S-AUTH-17.** As a node owner, I want new accounts to use a passkey or a generated password, so that a leak at one site can't hurt me elsewhere.
  - Given a new account on a site with password rules, when created, then the node derives a password from the vault key, the domain and a counter, shaped to the rules, and stores nothing.
  - Given a site that supports passkeys, when an account is created, then a website passkey is created and stored in the vault.
  - Given stored passwords that could be upgraded, when I open the vault, then each shows a one-click upgrade.

#### F-AUTH-14 Agents register and sign in to websites by themselves — `DECIDED` (design; not built)
Source: PRD US-012a, M3.
`account.register({site, method: "passkey"|"password", identity})` and `account.login({site})`. The node answers WebAuthn `create()` and `get()` itself or calls the learned sign-up / sign-in route; a TOTP code is added from a stored seed. Passkey private keys are sealed under the relying-party ID and never leave the device. The first account on any site needs the owner's confirmation; email or SMS codes the node can't read go to the owner. Sign-up and sign-in flows are published as routes with every value a parameter.

- **S-AUTH-18.** As an AI agent, I want to create an account on a new site with a passkey, so that I can start work there without my owner typing.
  - Given an authorised agent and a site supporting passkeys, when it calls `account.register` with method `passkey`, then the owner confirms once in the node app and the account is created with a key that never leaves the device.
  - Given the agent later calls `account.login`, when the site challenges, then the node signs the WebAuthn assertion and no confirmation is needed.
  - Given the site sends an SMS code, when the node cannot read it, then the request goes to the owner.

#### F-AUTH-15 Vault backup to storage the owner controls — `DECIDED` (not built)
Source: PRD US-013, FR-15. Unbrowse offers no backup storage (the landing page's "or an Unbrowse bucket" is wrong, C-18).

- **S-AUTH-19.** As a node owner, I want an encrypted backup in my own iCloud or Google Drive, so that losing a device doesn't lose my logins.
  - Given backup on, when the vault changes, then one encrypted file is written to my chosen storage and its version and hash are recorded on Arc under my identity.
  - Given a restore from a copy whose hash doesn't match the latest on Arc, when attempted, then it is refused.
  - Given live sessions, when backed up by default, then they are excluded.

#### F-AUTH-16 Per-site authorisations for each agent — `DECIDED`; hosted analogue `SHIPPED (built)` (F-AUTH-06)
Source: PRD US-014, FR-16.
An authorisation names an agent key, a site, the allowed actions, an optional cap per action and an expiry. Public routes need none.

- **S-AUTH-20.** As a node owner, I want my research agent unable to place orders with my Amazon login, so that a mistake costs nothing.
  - Given the research agent has a read-only authorisation for amazon.com, when it tries a write route there, then the node refuses and logs the refusal.
  - Given no authorisation for a site, when an agent asks to use my login there, then it is refused.

#### F-AUTH-17 Remote agents use home logins through the owner's nodes — `DECIDED`; hosted analogues `SHIPPED (built)`
Source: PRD US-015, FR-18 (libp2p, relayed or hole-punched). Hosted analogues: client egress (`client-egress.ts`, `70340ee`; CLI default `--from-here`), local browse (`client-browser.ts`, `POST /api/v1/browse-local`, results never published), browser relay through the person's own browser (`relay.ts`, off unless `UNBROWSE_RELAY=1`; gates G120–G124 open).

- **S-AUTH-21.** As a node owner whose agent runs in the cloud, I want it to use my LinkedIn without holding my session, so that a compromised agent leaks nothing.
  - Given a cloud agent with an authorisation, when it calls a LinkedIn route, then the request reaches my node holding the session over libp2p, the node injects the session, and only the result returns.
  - Given a packet capture on the agent's machine, when inspected, then it contains no cookie, token or password for LinkedIn.
  - Given none of my nodes is online, when the agent calls, then it receives "home node offline".

#### F-AUTH-18 Approvals for big payments and cross-site data moves — `DECIDED`; policy code `SHIPPED (built)`, not wired
Source: PRD US-016, FR-17; D51 Annex C. Code: CORE `crates/core/approval.rs` ($25 default threshold; `4384086`), not called by any run path.
Any payment over the agent key's threshold ($25 by default), any payment of unknown amount and any cross-site transfer of signed-in data waits up to 5 minutes for the owner's passkey or biometric confirmation in the node app; no answer is a decline. Other writes run without approval. No phone app.

- **S-AUTH-22.** As a node owner, I want any purchase over $25 to wait for me, so that no big order happens without me.
  - Given an agent places a $40 order, when the call is about to run, then a desktop confirmation shows site, action, amount, cap and the read-back that will confirm it.
  - Given I don't answer for 5 minutes, when the window ends, then the payment is declined.
  - Given an agent sends a message (a write with no payment), when run, then no approval is asked.

#### F-AUTH-19 Agent keys with a spending cap and an expiry — `DECIDED` (not built)
Source: PRD US-004; SPEC §25.4; D51 Annex C (one cap with an expiry). Whether the cap is daily is open (C-19).
Each agent gets a secp256k1 key derived from the root key, authorised on chain by the wallet with a cap and expiry. Spending past the cap is rejected by the client before signing and by the contract at claim. Revoking is an on-chain write; vouchers signed before revocation stay claimable.

- **S-AUTH-23.** As a node owner, I want to revoke a misbehaving agent's key, so that it can't spend again.
  - Given I revoke key K, when K signs a voucher afterwards, then the contract honours nothing from it, while vouchers signed before revocation can still be claimed.

#### F-AUTH-20 Sticky egress identity per account and site — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `egress.ts` `stickySession` (`4786519`): residential IP keyed by `sha256(workspace + site [+ country])`; dead exits rotate; the runner derives proxy credentials from its own authenticated workspace and never accepts a proxy URL across the boundary (`egress-intent.ts`, `0e1ae93`). Anonymous reads go direct first. Standing rule: one sticky egress identity per end-user account (`~/.claude/AGENTS.md` lesson 10).

- **S-AUTH-24.** As an enterprise buyer, I want each end user's signed-in traffic to come from one stable IP, so that sites don't flag their accounts.
  - Given two end users on the same site, when each runs, then each keeps their own sticky exit and never shares the other's.

### 3.6 Registry and listing

#### F-REG-01 Free listing; Merkle roots instead of per-listing chain writes — `DECIDED`
Source: Draft 51 fix 5 (Lewis 26 Oct, MEM 9d959a623f0c): "node posts its own listing root at first listing, fee from first claim; reserve roots hourly"; free-listing framing MEM 98293d4fee90 (26 Oct). Supersedes the on-chain commit/reveal and registry-in-chain-logs of SPEC §25.3 and §27.1 step 1 (C-10).
A node lists entries off chain as signed listings. It posts one Merkle root of its listings, paying the write fee from its first claim; the rewards reserve posts roots hourly. Priority between identical entries is set by the earliest root that holds the listing.

- **S-REG-1.** As a new contributor, I want listing to cost nothing up front, so that I can share routes before I've earned anything.
  - Given a node with no UNB, when it lists its first entry, then no fee is charged at listing and the root write fee is taken from its first claim.
  - Given two identical entries, when priority is checked, then the one in the earlier root is credited.

#### F-REG-02 Entries named by the hash of their normalised body; signed by the publisher — `DECIDED`
Source: SPEC §1 (16 Oct); D51 §5; F-LEARN-08.

- **S-REG-2.** As an agent, I want to know an entry wasn't altered after it was listed, so that I run what was rated.
  - Given a fetched body, when its hash differs from the listed name, then the client refuses it.

#### F-REG-03 Encrypted bodies; details released only against payment — `DECIDED`
Source: SPEC §27.6 ("encrypted bodies and 3-of-5 keys"), §27.2; PRD FR-13. Holders release key shares only against a voucher covering the detail fee (F-NODE-06). D51 states secrecy as raising the cost of copying, not as a promise (D51 fix 2).

- **S-REG-3.** As a contributor, I want my route's details hidden until someone pays, so that the map is not free to copy.
  - Given an unpaid client, when it asks a holder for a share, then the holder refuses.

#### F-REG-04 Hosted public registry with a strict publish gate — `SHIPPED (live)`
Source: `U6` `registry/registry.ts` (`028fa04`), `registry/scrub.ts`, `registry/content-policy.ts` (`a892b44`), `data/registry-blocklist.json` (G117). Public endpoints with no auth: `GET /api/v1/sites?q=`, `/sites/:host`, `/readiness`, `/official`, `/marketplace`. Count: 641 sites on 26 Oct (D51 abstract; landing `painted`). 633 on 22 Oct by source: browser-learned 347, form 234, OpenAPI 30, OpenSearch 22 (`drift-fix-2026-10-22.md` row 5).
Only read-only, secretless, one-input lookups are published. A scrubbed copy must answer two probe words and one unseen word with no cookies, and must fail a nonsense query. Adult and piracy sites are excluded.

- **S-REG-4.** As an agent developer, I want only checked tools in the public registry, so that a public tool does what it says.
  - Given a learned tool that needs a cookie, when the publish gate runs, then it is not published.
  - Given a tool that returns the same answer for a nonsense query, when checked, then it is not published.

#### F-REG-05 Auto-share of learned routes; private by default for paid workspaces — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `engine.ts` `sharingState`, `maybePromote`, `POST /api/v1/workspace/sharing` (G104). Free workspaces share by default (opt-out); paid workspaces are private by default. Logins and writes are never shared (CLI `docs/how-it-works.md`). Auto-shared routes carry no payout today (F-CON-07).

- **S-REG-5.** As an enterprise buyer, I want my learned routes private by default, so that my workflows aren't published.
  - Given a paid workspace, when a route is learned, then it is not shared until I turn sharing on.

#### F-REG-06 Index from what sites declare — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `registry/native.ts`, `registry/native-tools.ts` (`bf08ba6`): the site's own MCP server, OpenAPI, OpenSearch, sitemaps, `llms.txt`, JSON-LD, GraphQL introspection and `/.well-known/unbrowse.json`; produces an agent-readiness score. Registry crawl honours robots.txt (`registry/robots.ts`).

- **S-REG-6.** As a site owner with an OpenAPI document, I want Unbrowse to use it, so that agents call my official API.
  - Given a site that declares OpenAPI in `/.well-known/unbrowse.json`, when indexed, then its tools come from that document and are marked official.

#### F-REG-07 Versions, lifecycle and exportable harness files — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/compat.ts` (`34810e0`), `learn/harness.ts` (`e098b55`): lifecycle `observed → candidate → validated` per package digest; `toolVersion`, `newerFirst`, `minVersion` in search; harness YAML (`unbrowse/v1alpha1`) and generated `SKILL.md` at `/learned/:id/harness.yaml` and `/skill.md`.

- **S-REG-7.** As an agent developer, I want to export a learned capability as a skill file, so that I can keep it in my repo.
  - Given a learned capability, when I GET `/learned/:id/skill.md`, then I receive a SKILL.md describing its inputs and outputs.

#### F-REG-08 Local node skill store: merge, dedupe, version bump — `SHIPPED (built)`
Source: U34 `src/marketplace/index.ts` (`mergeEndpoints`, `normalizeTemplate`); one skill per domain; semver bump on re-publish; auto-deprecate when all endpoints are dead. In local-only mode publishing writes only the local cache.

- **S-REG-8.** As a node owner, I want re-learning a site to update one skill, so that I don't collect duplicates.
  - Given a site already learned, when a new endpoint is learned, then it is merged into the same skill and the version is bumped.

#### F-REG-09 Skills are workflow layers on routes with their own fee — `DECIDED`
Source: SPEC §11.2 (17 Oct); SPEC §25.2 (no cap on skill calls).

- **S-REG-9.** As a skill author, I want my multi-step workflow listed apart from the routes it uses, so that I'm paid for the workflow.
  - Given a skill using three routes, when an agent calls it, then a skill-call line is added for the skill and detail fees apply only to route details the caller fetches.

### 3.7 Verification and quality

#### F-VER-01 Success means the outcome was checked, not HTTP 200 — `SHIPPED (live)`
Source: `U6` `learn/verify.ts` (`12fad75`); `types.ts` (a run is `succeeded` only when independently verified); egress probes check content ("a 200 block page is not a working route", `egress-probe.ts`, `dd51623`); CORE `replay.rs` demands the recorded shape (`79c0f71`).

- **S-VER-1.** As an agent developer, I want a block page never reported as success, so that my agent doesn't act on a captcha page.
  - Given a replay returns 200 with a bot-check page, when checked, then the run fails as not verified (CLI exit code 4).

#### F-VER-02 Wrong-but-plausible guards at learn time — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `learn/verify.ts`, `registry/pinned.ts` (G99): `query_ignored`, `typed_input_unused`, nonsense-value probe, pinned-input check. Node equivalent: AF publish gate (F-LEARN-03), which on the agent-fixes branch cut wrong-content passes from 4 to 0 of 10 (AF `.harness/agent-fixes-20261026/RESULTS.md`).

- **S-VER-2.** As an agent, I want a route that ignores my query rejected, so that I don't get the same list for every search.
  - Given a learned search that returns identical results for two different words, when verified, then it is flagged `query_ignored` and not validated.

#### F-VER-03 No checking panels: the caller's own check plus ratings bound to paid receipts — `DECIDED`
Source: SPEC §27.1 step 4, §27.5 (20 Oct; panels, replays, verifier stake removed); PRD US-017 AC, FR-49; SPEC §25.4 (`feedbackHash` commits to the receipt). The rating tag name (`verdict` vs `rating`) is open (Annex A.3).
For each paid use, the node signs a rating from its agent's own check, bound to that receipt, and records it as ERC-8004 feedback. The owner can see and correct it before posting. Ratings without a paid receipt count for nothing.

- **S-VER-3.** As a node owner, I want my agents' ratings to reflect real paid uses, so that reputation can't be faked for free.
  - Given my agent paid for and checked a use, when the result was wrong, then the app posts a failing rating bound to that receipt, which I can correct first.
  - Given a rating with no redeemed receipt behind it, when an indexer reads it, then it is ignored.

#### F-VER-04 Rating weight follows the payer's record; travelling reputation is limited — `DECIDED`
Source: SPEC §27.1 step 4 (age, spend, distinct routes and sites); Draft 51 fix 5 (Lewis 26 Oct): reputation travels only from payers with a record, on domains whose escrow another wallet claimed.

- **S-VER-4.** As a contributor, I want ratings from brand-new wallets to count little, so that a rival can't sink my entry with fresh accounts.
  - Given 100 failing ratings from wallets with no record, when reputation is computed, then their weight is near zero.

#### F-VER-05 One verified person, one complaint per route per day — `DECIDED`
Source: Draft 51 Annex C, adopted with fix 5 (Lewis 26 Oct, MEM 9d959a623f0c); answers sim E3 (SPEC-PR2 §33.5 #4).
A failure report counts in shared reputation only from a payer verified as a person, once per route per day.

- **S-VER-5.** As a contributor, I want fake failure reports capped, so that 240 fake failures a day can't take my entry from first to last.
  - Given one verified person filing ten failure reports on one route in a day, when counted, then one counts.
  - Given failure reports from unverified payers, when shared reputation is computed, then they don't count there (they still affect that payer's own picks).

#### F-VER-06 Local node endpoint verification on a schedule — `SHIPPED (built)`
Source: U34 `src/verification/index.ts` (`verifyEndpoint`, `verifySkill`, `schedulePeriodicVerification`, 6-hour interval registered at `src/server.ts:84`; `15cb8a3`); `POST /v1/skills/:id/verify`. Safe GETs are test-run; status becomes verified, failed or pending; re-verified when older than 24 h. Not exercised in the 25–26 Oct tests.

- **S-VER-6.** As a node owner, I want my saved routes re-checked every few hours, so that a broken one is marked before my agent relies on it.
  - Given a route last verified 25 h ago, when the scheduler runs, then the route's safe GET is re-run and its status updated.

#### F-VER-07 Release gates for the node: judge, preflight, unit tests — `SHIPPED (built)`
Source: U34 `scripts/contingency-judge.sh` (19 checks: params from words, write gate, vault-only secrets, browser-off; 19/19 on 2 runs, 25 Oct); `scripts/shaw-preflight.sh` (marker `SHAW_DEMO_PREFLIGHT_PASSED`); `bun run test` 52 pass / 0 fail at `db3ad68`. Defect F3: the preflight prints PASSED even when the core binary is missing (`.harness/shaw-testpass.md`).

- **S-VER-7.** As a release owner, I want one command to print a pass marker only when every demo site works, so that a demo never starts on a broken build.
  - Given the core binary is missing, when preflight runs, then it must not print `SHAW_DEMO_PREFLIGHT_PASSED` (fails today, F3).

#### F-VER-08 Each payer's failure rate is public; sellers may price or refuse by it — `DECIDED`
Source: SPEC §27.3 (no protocol failure cap); PRD US-021, FR-28.

- **S-VER-8.** As a holder, I want to refuse payers who mark nearly everything failed, so that I'm not serving free riders.
  - Given my limit is 40% and a payer's 30-epoch failure rate is 55%, when it asks for a share, then my node refuses and the client shows the refusal before fetching.

#### F-VER-09 Hosted registry health checks and quarantine — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `registry/revalidate.ts` (`028fa04`, G106): a periodic check with a fresh word; quarantine after 3 consecutive failures (2 if the site answered, 8 if the failure was on Unbrowse's side), auto-restore, retire after 14 days, egress-outage breaker; callers get `tool_quarantined`. Measured: 166 of 200 sampled public tools OK (83%) against an 85% bar, 0 false successes (`docs/eval/registry-sample-latest.json`, 26 Sep).

- **S-VER-9.** As an agent, I want broken public tools hidden, so that I'm not offered a tool that fails.
  - Given a public tool that failed three checks in a row, when an agent discovers tools, then it is withheld unless the query names its site, and calling it returns `tool_quarantined`.

### 3.8 Pricing and payments

The network payment features are `DECIDED` design; none is live. The hosted service meters usage but takes no payment today.

#### F-PAY-01 Detail fee per fetch, set by the contributor; no protocol default — `DECIDED`
Source: SPEC §5 (16 Oct), §27.1 step 3; SPEC-PR2 §34.1 #1 (24 Oct, free market, no protocol default); PRD US-008, FR-12. Whether fees are denominated in dollars or UNB is open (NF-09). Recommended client default $0.01 per fetch is a client suggestion, not a rule (SPEC-PR2 §34.1 #2; D51 fix 4 illustrative fee about $0.01).
Pricing modes: manual, dollar target, beat competitors (floor and ceiling), updated at most once per epoch; a contributor may charge more above a failure rate it sets, or refuse.

- **S-PAY-1.** As a contributor, I want to set my own price, so that I can compete.
  - Given my entry, when I set a fee, then the screen shows the market range of competing working entries and a labelled dollar estimate.
  - Given a fee below a verified site owner's floor, when saved, then it is rejected with the floor named.

#### F-PAY-02 Skill calls priced separately — `DECIDED`
Source: SPEC §11.2 (17 Oct); PRD US-008 AC; split of the remainder open (NF-02).

- **S-PAY-2.** As an agent developer, I want skill prices shown apart from route fees, so that I know what the workflow costs.
  - Given a skill call, when logged, then it shows the skill's price and is never added to a route's detail fee.

#### F-PAY-03 Search free, execution free unless the site opts in — `DECIDED`
Source: SPEC §5 (16 Oct); SPEC-PR2 §34.1 #5 (24 Oct).

- **S-PAY-3.** As an agent developer, I want to run a route I already fetched without per-call charges, so that heavy use stays cheap.
  - Given cached details on a site with no execute price, when called 1,000 times, then no fee is added.
  - Given a site that opted in to an execute price, when its route runs, then each call adds an execute line at the site's price.

#### F-PAY-04 Signed running vouchers with Merkle receipts; payees claim directly — `DECIDED`; contract `SHIPPED (built)` with a different shape
Source: SPEC §27.1 steps 3 and 5 (20 Oct): no epochs to post; each payee claims from the Settlement contract with a receipt line, its Merkle proof and the payer's voucher signature; a claimed line can't be claimed twice; failed lines can't be claimed (amended by F-PAY-05). PRD US-010, US-017. Code: CORE `unbrowse-settlement/src/Settlement.sol` (`4c27f14`) implements EIP-712 running vouchers and Merkle roots but through a per-epoch poster and a council co-sign (C-22).

- **S-PAY-4.** As a contributor, I want to claim my share straight from the receipts, so that nobody stands between me and payment.
  - Given a passed receipt line signed by the payer, when my node claims with its proof, then the contract pays my share from the payer's deposit and marks the line spent.
  - Given the same line claimed again, when submitted, then the contract rejects it.

#### F-PAY-05 Earned refund right — `DECIDED`
Source: Draft 51 fix 1 (Lewis 26 Oct, MEM 9d959a623f0c); supersedes "pay only for uses that passed" for every payer (C-9).
New payers pay on fetch. A payer earns the right not to pay for failed uses after 20 paid lines on 3 sites over 2 epochs with a failure rate of at most 25%. Above 25% the payer steps back to pay-on-fetch; it is never banned.

- **S-PAY-5.** As an agent developer, I want failed calls not charged once I've shown I'm a fair payer, so that broken routes don't cost me.
  - Given a payer with 25 paid lines across 4 sites over 3 epochs and 10% failures, when a fetched route fails, then the line is marked failed and the contributor and site cannot claim it.
  - Given a new payer with 5 paid lines, when a fetched route fails, then the fetch is still charged and the app shows how far the payer is from earning the right.
  - Given a payer's failure rate rises to 30%, when the next fetch happens, then it pays on fetch again until the rate falls.

#### F-PAY-06 Withdrawals wait two epochs — `DECIDED`
Source: SPEC §27.1 step 5 (20 Oct); PRD US-003; epoch = 24 h (SPEC §26.1).

- **S-PAY-6.** As a contributor, I want a payer unable to empty its deposit before I claim, so that signed payments are safe.
  - Given a payer requests a withdrawal, when processed, then funds become available two epochs later and the screen shows the date.

#### F-PAY-07 Fund in dollars; the node buys UNB; dollar estimates on screen — `DECIDED`
Source: SPEC §20.1 (19 Oct); PRD US-003, FR-5a; README launch guardrails.
Card or bank transfer (Stripe or an on-ramp partner), USDC on Arc, or USDC from another chain. Auto-buy keeps the deposit above a level the owner sets and can be switched off; earned UNB is used first. Every balance and price shows a dollar estimate at the pool's time-weighted price, labelled as an estimate; the app never promises stable dollar prices. Who runs the card on-ramp is open (Annex A.3).

- **S-PAY-7.** As an agent developer, I want to fund my agents with a card, so that I never buy a token by hand.
  - Given $20 added by card, when my agent needs to pay, then the node buys UNB through the pool, shows the purchase in Activity, and the agent pays from the deposit.
  - Given auto-buy is off, when the deposit is empty, then the agent's fetch is declined with "deposit empty".

#### F-PAY-08 On-chain writes relayed and paid in UNB — `DECIDED` (margin open, NF-11)
Source: SPEC §24.3 (19 Oct), kept by §27.6; PRD FR-42, US-027.

- **S-PAY-8.** As a node owner, I want never to hold USDC for gas, so that I manage one balance.
  - Given a claim to submit, when signed, then a relayer submits it, pays gas in USDC and is reimbursed in UNB from my deposit, shown as its own row in Activity.

#### F-PAY-09 Newcomer onboarding: sponsored first writes, eligibility deposit, trial credits — `DECIDED` (credit recipient open, NF-10)
Source: SPEC §25.1, §26.2 (owner confirmed 19 Oct); PRD US-028, FR-44, FR-46, FR-47. The starter pledge is removed (Annex A.4). Dropping the $5 deposit is proposed only (NF-25).
The first 3 writes per identity are gas-sponsored within $50 a day network-wide; a $5 deposit, kept as the node's own call deposit, makes the identity eligible; trial credits worth $0.10 per identity, non-transferable, usable only for route calls, within $20 a day. Credit-funded calls pay no contributor or website.

- **S-PAY-9.** As a newcomer, I want to make my first call without buying anything, so that I can try the network.
  - Given a new identity with a $5 deposit, when it registers, then its first 3 writes show "sponsored" and its trial credits are spent before the deposit.
  - Given today's sponsorship budget is used up, when I register, then the screen says so and offers the next epoch or a relayed write paid in UNB.

#### F-PAY-10 The split: 60% contributor, 30% website — `DECIDED` for these two shares; remainder Not final
Source: SPEC §27.1 step 5 (20 Oct) and SPEC-PR2 §33.1 #1 (24 Oct) agree on 60 and 30; D51 Annex D keeps the rest open (NF-01). Skill calls: 90% to the author on every version (NF-02 for the rest).

- **S-PAY-10.** As a contributor, I want 60% of every detail fee for my entry, so that my earnings are predictable.
  - Given a passed (or pay-on-fetch) line of 100 units on my entry, when claimed, then I receive 60 and 30 go to the site's escrow.

#### F-PAY-11 Hosted metering: verified successes only, free allowance, credit packs; card payments off — `SHIPPED (live)`
Source: `U6` `engine.ts` `recordUsage`, `chargeCall` (`763ea01`, G23): failed, refused, challenged, `input_required` and policy-denied runs cost nothing; billed once per run id. `src/routes/pricing.tsx` (`b990556`): "Free while we're in beta"; 500 verified calls a month; "After the beta: $10 per 10,000"; 1 credit = $0.001. Quota returns 402 `quota_exceeded` before any upstream call; two credit buckets with a top-up link (G66). Stripe packs $10 / $50 / $200 for 10k / 50k / 200k credits, granted only by a signature-verified webhook whose amount matches the table (`billing/stripe.ts`, `a9336a1`). Cards OFF: `beta.ts` (`604cf2a`) needs `UNBROWSE_PAYMENTS=on`; a user who runs out books a call with the owner. Rendered runs add the renderer's cost as passthrough (G22). 0 payers (MEM f1f422463aeb).

- **S-PAY-11.** As a developer, I want to pay only for calls that worked, so that failures cost nothing.
  - Given a run that ended `input_required` or failed, when usage is read, then it is not counted.
  - Given I used 500 verified calls this month on the free plan, when I run again, then I get 402 `quota_exceeded` and no upstream request is made.
- **S-PAY-12.** As the business owner, I want card payments switchable on without a deploy of new code, so that charging can start the day it's decided.
  - Given `UNBROWSE_PAYMENTS=on`, when a user buys the $10 pack, then 10,000 credits are granted only after the verified Stripe webhook.

#### F-PAY-12 x402 / USDC per-call payment — not shipped (removed)
Source: removed from the hosted service 26 Sep 2026 (`U6` `a9336a1`, "crypto payments move to a separate company"; G48: an anonymous `POST /api/v1/runs` answers 401, not 402); CLI docs "x402 is gone" (`7c4db604`). Older docs and the landing Roadmap's "Built, not live" are stale (C-14). No story: listed so nobody sells it.

#### F-PAY-13 Organisation billing — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `orgs.ts` (`ece2627`, G77): the org pays for all its end users (free allowance then credits, never billed per end user).

- **S-PAY-13.** As an enterprise buyer, I want one bill for all my end users, so that I don't manage thousands of accounts.
  - Given 50 end users under one org key, when they run, then usage draws from the org's allowance and credits.

#### F-PAY-14 Affiliate share on referred purchases — `SHIPPED (built)` (hosted master, deploy not checked)
Source: `U6` `deploy/cloudflare/affiliates.js` (`1fc78db`): 20% for 12 months by default, 30-day hold, admin payout marking; console `/app/partner`. Pays nothing while cards are off.

- **S-PAY-14.** As a partner who refers developers, I want 20% of their purchases for a year, so that referring is worth it.
  - Given a referred user buys a $50 pack, when 30 days pass, then $10 shows as payable to me.

#### F-PAY-15 UNB unit facts — `DECIDED`
Source: SPEC §27.6 (1B minted once; no buyback, no price floor, no yield for holding; forfeits burned); SPEC §20.3 (market maker liquidity only, never volume, no coordinated buying); SPEC-PR2 §34.1 #6 (holding pays nothing); treasury time vesting 12-month cliff then 36 months linear (Draft 51 fix 3, Lewis 26 Oct). Launch date, allocation and pool fee are Not final (NF-05–NF-07).

- **S-PAY-15.** As a buyer of route details, I want the token unable to be inflated, so that prices aren't diluted.
  - Given the token contract, when deployed, then supply is 1,000,000,000 minted once with no mint function afterwards.
- **S-PAY-16.** As anyone reading product copy, I want no return promised for holding UNB, so that it isn't sold as an investment.
  - Given any page or screen about UNB, when published, then it states that holding earns nothing.

#### F-PAY-16 Settlement contract (testnet-targeted) — `SHIPPED (built)`, not deployed
Source: CORE `unbrowse-settlement/src/Settlement.sol`, `src/lib/Split.sol` (`4c27f14`, 24 Oct); 45 + 2 tests, commit message reports 47 passed; deploy script targets `arc_testnet`. Implements credits deposits, EIP-712 vouchers, Merkle roots, site escrow claimed after owner binding, burn to `0x…dEaD`. Diverges from the decided design (per-epoch poster, council `approveEpoch`, 7-day timelock, contributor vesting 25% now / 75% over 90 days with clawback, 60/30/5/5): see C-22. README "Not built yet": USDC→UNB deposits, voucher pro-rating, poster-liveness fallback, per-root escrow solvency.

- **S-PAY-17.** As a pilot node runner, I want the contract to match the published rules, so that I'm paid as the paper says.
  - Given the contract before pilot deployment, when reviewed, then it has no council, no admin keys, no per-epoch poster and a split matching the owner's final decision (not true today).

### 3.9 Contributors and rewards

#### F-CON-01 Contributors earn 60% of every detail fee for their entries — `DECIDED`
Source: F-PAY-10; PRD US-010.

- **S-CON-1.** As a contributor, I want to see each entry's earnings, so that I know which routes are worth keeping.
  - Given entries with fetches this month, when I open Earnings, then each shows detail fees earned in UNB with a labelled dollar estimate.

#### F-CON-02 Skill authors earn 90% of each skill call — `DECIDED` for the 90%; remainder Not final (NF-02)
Source: SPEC §27.1 step 5; SPEC-PR2 §33.1 #2; D51 Annex B.

- **S-CON-2.** As a skill author, I want 90% of my skill's calls, so that writing workflows pays.
  - Given a skill call of 10 units, when claimed, then 9 units go to me.

#### F-CON-03 No maintenance chores; earnings kept when a route breaks — `DECIDED`
Source: SPEC §1 (16 Oct: no repair role, no clawback, no grace period), §22 (19 Oct: no earning cap, no held amount, no lapse); PRD US-010 AC. How much of a claim is held back while stake is short depends on NF-04.

- **S-CON-3.** As a contributor, I want what I earned to stay mine when the site changes, so that I'm not punished for drift.
  - Given my entry earned 500 units and then broke, when I claim, then all 500 units are claimable and none is clawed back.

#### F-CON-04 First publisher credit — `DECIDED`
Source: F-LEARN-08, F-REG-01.

#### F-CON-05 Contributor leaderboard from on-chain claims — `DECIDED`
Source: PRD US-023, FR-33 (advisor recommendation adopted, SPEC §18).

- **S-CON-4.** As a newcomer, I want to see who earns from contributing, so that I know it's real.
  - Given the leaderboard, when opened, then identities rank by paid uses that passed, with this month's and all-time earnings computed from on-chain claims, and no stake or holdings column.
  - Given the testnet pilot, when shown, then amounts are labelled test-token.
  - Given no data yet, when opened, then the board is empty, never seeded with sample rows.

#### F-CON-06 Earnings claimed automatically and used for the owner's own agents — `DECIDED`
Source: PRD US-010 (claims batched; "Use for my agents"; cash out to USDC through the pool).

- **S-CON-5.** As a contributor, I want earnings to pay my own agents' calls in one tap, so that I don't trade tokens.
  - Given 200 claimable UNB, when I tap "Use for my agents", then they move into my deposit and are spent before any auto-buy.

#### F-CON-07 Hosted service today: no contributor payouts — `SHIPPED (live)` (current rule)
Source: CLI `docs/whitepaper/paper-vs-product.md` (`origin/main`): "Auto-shared routes carry no payout"; Eden's "mapper share on paid calls, USDC now, UNB later" (22 Oct) is a decision without code (drift ledger). Index-queue bounties are points only and flagged off (`U6` `index-queue/MODULE.md`).

- **S-CON-6.** As a developer whose free workspace auto-shares routes, I want to be told sharing earns nothing today, so that I'm not misled.
  - Given the sharing setting, when shown, then it says shared routes carry no payout in the hosted service.
