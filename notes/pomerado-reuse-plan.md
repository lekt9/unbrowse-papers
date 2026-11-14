# Reusing Pomerado: what to port, what to leave, and why

*Records the design as of 27 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

27 October 2026 · Lewis Tham · Planning note, not a spec change

Pomerado's core is MIT at HEAD `848fcda` (package 0.4.0). Versions 0.1.2 and earlier were AGPL-3.0-only, so port from HEAD only. This note records what its repository actually contains against our design, and the order in which to port it.

## The correction to the premise

Pomerado is not a passive reverse-engineering engine, and its open-source anti-bot handling is not a solver.

| Assumed | Actual, from the repo | Consequence |
|---|---|---|
| Passive reverse engineering | The minter is model-driven: it reads the site, writes operation modules under `src/` and runs them live. There is no HAR-to-graph learner. It does record evidence: `stateChangingRequests`, saved HTTP bodies, DOM snapshots | Its reusable parts are page understanding, auth and safety primitives, not a learner |
| Anti-bot handling | `runtime/challenge.ts` defines `waitPastChallenge`, a readiness wait. Guardian's `execution-policy.ts:51` states the native host supplies no automatic CAPTCHA solver. The solver is Kernel's or Pomerado Cloud's managed fleet | We inherit browser hygiene and a challenge-readiness vocabulary, not a bypass |
| Drop-in | Node 24.21+, Effect, an OpenAI key, an MCP job model, Playwright | Port primitives into Rust; do not link the package |

The match we do want: Pomerado's auth shape is a host-mediated, value-free sign-in recorded once and replayed on each call. That is our vault and re-sign-in design, already the subject of the `pomerado-auth` branch.

## Port, in order

### 1. Site identity by public suffix list

`typescript/src/runtime/same-site.ts` and `workspace-origin.ts` derive a site from the public suffix list with tldts, private suffixes included.

Our `site_suffix` (`unbrowse-node/crates/learn/src/walk.rs:14`) hard-codes `["com","co","net","org","gov","edu","ac"]` as second-level TLDs. That is a name list of exactly the kind `CLAUDE.md` forbids, and it is wrong for `co.jp`, `com.br`, and treats every `github.io` user as one site. It has 36 call sites across the node, browser, learn and API paths.

Port the rule, not the list: a host's site is its registrable domain under the public suffix list. `psl` is deterministic's companion crate (thin SaaS classification only); use `psl` or `publicsuffix` and keep one function as the only site comparison in the tree, as Pomerado does with a unit test that refuses hand-written suffix checks elsewhere.

Tests as properties: `a_hosting_suffix_is_its_own_site`, `a_compound_suffix_is_one_site`, `an_ip_or_localhost_is_only_itself`. Fixtures may name `github.io`, `co.uk`, `com.sg`.

Cost: route identity changes. Old route keys in the store need either a migration or a compatibility read. Ship this first because every other port depends on it, and because it is a live correctness bug today.

### 2. Write-effect ledger

`typescript/src/runtime/run-outcome.ts` and `operation.ts` model a write's commit as declared marks with state `not_sent` / `sent` / `confirmed`, and report `possible_commit`, a retry class and a write status. A run is "sent nothing" only when every declared commit stayed unsent.

Our `run.rs::CallResult` has `ok`, `ms`, `data`, `error`, and `client.rs` heals by re-walking the root and retrying once. For a read that is right. For a write route (`store::Route.write`) a retry after a possibly committed send is a double purchase, a double booking or a double message.

Port the model, and derive the marks from the walk rather than from authored code: a write route's target step is its commit, marked immediately before the request goes out; any step a `Set-Cookie`-less POST follows is another candidate. Refuse the heal retry for a write route whose commit may have dispatched, and answer the agent with `possible_commit` and a retry class.

Tests: `a_write_that_may_have_committed_is_not_retried`, `a_write_that_sent_nothing_may_retry`, `a_read_heals_and_retries_as_today`.

This is the largest correctness win per line, and it touches money.

### 3. Finish the auth port

The `pomerado-auth` branch brought `auth.rs` across. Three things are missing from it.

**Marker strength.** `destinations/signed-in-marker.ts` accepts a marker only when it is absent on a page seen signed out, present now, present after a fresh load, and present on a second page. Our `check_signed_in` (`auth.rs:161`) makes one GET, checks a path prefix and matches a selector, and nothing stops a marker a signed-out page also shows. Port the four checks and the refusal reasons.

**Non-blocking check.** `check_signed_in` builds a `reqwest::blocking::Client` at `auth.rs:185` and runs on the node's async path through `replay_with_auth`. Move the check onto the Chrome-shaped transport the replay already holds, which also makes the marker check see what the call would see.

**Submission guard.** `destinations/autofill-submission-guard.ts` refuses a sign-in whose fields or submit control post to another site before anything is typed. That rule needs item 1. It is the difference between a recipe that types a password into a lookalike and one that refuses.

Tests: `a_marker_a_signed_out_page_shows_is_refused`, `a_sign_in_posting_to_another_site_is_refused_before_typing`.

### 4. Credential masking at every edge

`privacy/credential-policy.ts` (618 lines) and `value-forms.ts` are pure, import-free and portable. Our `Secrets` masks only values the agent typed. Capture logs, Activity rows, route briefs and model context can still carry an `Authorization` header, a `Set-Cookie` value or a key the page itself holds.

Port the structural rules, applied at display and model boundaries, never to the capture or the jar, which must keep minted values intact. Carry the unit tests as fixtures; they are the proof the port is faithful.

The policy is explicit that a false positive is worse than a rare miss, which matches the honesty rule better than a broad regex would.

### 5. Step capability contract

`runtime/site-http.ts` declares what a request needs: `chromium-network`, `session-cookies`, `page-environment`, `service-worker`, `streaming`, `buffered-response-v1`, `recorded_replay`.

Our `Fetch` falls over to the browser on a 403 without saying why. Give each `Step` a `requires` list learned from the walk, so a route states why it needs a browser. That is the same information the node needs to choose a remote holder, and it removes browser opens the call did not need.

## Patchright

Keep it where it already lives: the browse and learn browser. Do not put it inside the fork. `FORK.md` promises Chrome's own settings only, and that refusal is a feature.

Two facts narrow what it means here. Pomerado uses Patchright as a dev dependency and test oracle, not its runtime default (`playwright-execute.ts:348` defaults to `playwright`). And Patchright only patches the client side: no `Runtime.enable`, no `Console.enable`, `--enable-automation` removed, `--disable-blink-features=AutomationControlled` added.

For our own browser, match the properties and measure them:

- `--enable-automation` is already absent from our launch (`core/src/cdp/chrome.rs`).
- `--disable-blink-features=AutomationControlled` is allowed by spec §13 as a Chrome setting, not a spoof.
- `Runtime.enable` is the real leak: called at `cli/src/native/browser.rs:967,1118,3614,3620,3626,3761`, `cli/src/native/actions.rs:3989` and `cli/src/native/state.rs:167`. Patchright avoids it by evaluating in isolated worlds, and our a11y module already creates them (`cli/src/native/a11y/mod.rs:552`).

Then remove the name lists the port should have made redundant: `solver.rs:107-109` hard-codes Cloudflare strings and `core/src/session.rs:184` hard-codes `_cf_chl_opt` and "just a moment". The door is already read from the walk by `Trace::door`; use that property.

Spec §32 supersedes the "never solves CAPTCHAs / never forges what a browser would report" lines, and its disclosure wording must appear in the whitepaper §3, §5, §8, §14, §16, §19, the Phase 1 spec, README §8 and §15, PRD US-012a and FR-27/27a, and the investor memo. Adopting Patchright flags and the Chrome-shaped transport is the disclosed path. Legal review is already on the pre-launch list.

## Do not port

`mint/harness.ts` (7,879 lines), `mint/openai.ts`, the Guardian prompts, the `standalone/` job and MCP model, and `execution/playwright-*`. These are the application around the primitives. Vendoring them replaces our node with Pomerado's.

Hold `browser/picker.ts`, `browser/wait.ts` and `form-controls.ts` until there is evidence they are needed. They are 1,533, 1,521 and 36,825 lines of page-side JavaScript behind a Node process.

## Licence

MIT at HEAD. Keep the copyright notice and add `third-party/pomerado/LICENSE` plus a NOTICE naming the commit, the way Pomerado does for Codex and Playwright. `accessible-name.ts` is adapted from Playwright under Apache-2.0; carry that notice if it is ported. Our Apache-2.0 workspace is compatible.

## UX invariant

The chain does not change. Agent calls; a local route over plain HTTP with the Chrome-shaped transport; if none, a network route on another node by voucher; if none, learn, where the browser walks once.

Every item above sits in identity, auth, masking, write safety or step capability. None sits in the call path, so no call opens a browser that did not already.

## The one open decision

Whether to port Pomerado's page algorithms behind a Node/Patchright sidecar. Recommendation: not yet. Measure whether sign-in and write flows actually fail on control location first. If they do, port the page-side JavaScript into an isolated world before adding a Node process, because the sidecar reintroduces the daemon boundary this repository deliberately removed.

## First slice

Items 1 to 4, each with Pomerado's unit tests translated as fixtures, and one Patchright-driven wall fixture. That slice also answers "does our code work": port the tests, then measure.
