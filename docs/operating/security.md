# Security

Unbrowse holds real things — a wallet, sessions, logins, an identity — on the owner's machine, and it talks to other nodes and a chain. This page gathers how it protects them, and is honest about the limits.

## On the machine

* **The owner door** (`/owner/...`) is authorised by a token in `~/.unbrowse/owner.token` that only the owner's processes can read. The window uses it; agents can't reach it.
* **The agent API** is what agents use. Agent keys have a spending **cap** and **expiry** and can be **revoked**; the node pays within them and a per-fetch maximum, and asks for no confirmation: approvals are left to the agent.
* **The root key** lives in the OS keystore (Keychain / Credential Manager / Secret Service), or a 0600 file on a headless Linux box. Agents never get it — only derived references.
* **The vault** gives agents a *reference* to a login, never the value. Derived passwords are never stored; stored ones live in the Keychain. Session import is **one site at a time, owner-initiated** — never a sweep of every cookie from every browser (see [the guide](../guides/sessions-and-passwords.md) for why).

## On the wire

* **Updates trust a signature, not a server.** A released node installs only what Unbrowse's release key signed; a compromised registry, mirror, or certificate authority (e.g. the October 2026 eMudhra CA key compromise) can at most withhold an update, never install one. Downloads are size-bounded, packages unpack to their own files only, and an old signed release can't roll a node back. See [Updates](../guides/updates.md).
* **Peers are admitted by on-chain identity**, not raw address, so misbehaviour is attributable and rate-limited; peers below the network's minimum version are refused.
* **The replay transport** is shaped like the browser that learned a route, so the node isn't singled out as a bot — it sends what a real browser sends.

## On chain

* **The settlement contract is immutable, and no role can mint UNB or seize a balance**: no owner, no council, no upgrade, not even by Unbrowse. (Fees are in USDC, whose issuer can freeze it.) Payees claim directly from the payer's deposit. There is no admin: the swap pool is named at deployment and never changes, and a site proves its domain with DNSSEC, with no one binding domains by hand.
* **Only provable fraud forfeits a bond**: two conflicting statements signed by one key, or a published route that leaks a credential. The fraudster loses its whole bond, delegated UNB included, and every claim still vesting: 25% of its own bond goes to the first prover to commit, and the rest is burned. Two conflicting statements also burn the stake of backers whose checks went through the fraudulent entry, up to 10 times the fraudster's own bond, unless a juror vote finds an accident; those backers are marked for 90 epochs. A credential leak costs only the leaker's bond. Bad-but-well-formed data is **not** slashed; it's caught off-chain by callers' checks and ratings.
* **The money arithmetic is machine-checked in Lean** (`formal/`), including that a voucher can never be paid twice.

## The limits, stated plainly

* **No one re-runs calls to prove answers.** Wrong-but-well-formed data is caught by checks and ratings, not a proof.
* **If the chain is compromised, settlement is.** Calls to routes a node already holds keep working; the contracts can move chains. Not "solved."
* **App-bound browser encryption** can block importing a site's session from the newest Chrome; the node says so and you sign in through Unbrowse instead.

## Reporting

Security issues go to the contacts in the repository's `SECURITY.md`. Please don't open a public issue for a vulnerability.
