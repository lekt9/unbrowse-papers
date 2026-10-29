# Security

Unbrowse holds real things — a wallet, sessions, logins, an identity — on the owner's machine, and it talks to other nodes and a chain. This page gathers how it protects them, and is honest about the limits.

## On the machine

* **The owner door** (`/owner/...`) is authorised by a token in `~/.unbrowse/owner.token` that only the owner's processes can read. The window uses it; agents can't reach it.
* **The agent API** is what agents use. Agent keys have a spending **cap** and **expiry** and can be **revoked**; spending above a threshold needs the owner's approval in the app.
* **The root key** lives in the OS keystore (Keychain / Credential Manager / Secret Service), or a 0600 file on a headless Linux box. Agents never get it — only derived references.
* **The vault** gives agents a *reference* to a login, never the value. Derived passwords are never stored; stored ones live in the Keychain. Session import is **one site at a time, owner-initiated** — never a sweep of every cookie from every browser (see [the guide](../guides/sessions-and-passwords.md) for why).

## On the wire

* **Updates trust a signature, not a server.** A released node installs only what Unbrowse's release key signed; a compromised registry, mirror, or certificate authority (e.g. the October 2026 eMudhra CA key compromise) can at most withhold an update, never install one. Downloads are size-bounded, packages unpack to their own files only, and an old signed release can't roll a node back. See [Updates](../guides/updates.md).
* **Peers are admitted by on-chain identity**, not raw address, so misbehaviour is attributable and rate-limited; peers below the network's minimum version are refused.
* **The replay transport** is shaped like the browser that learned a route, so the node isn't singled out as a bot — it sends what a real browser sends.

## On chain

* **No role can mint, freeze or seize funds** — not Unbrowse, not the admin, poster, council or arbiter. The Phase 1 contract's admin can only rotate operational roles and tune bond sizes, through a 7-day timelock; the split, the caps and the vesting are constants. The mainnet target (notes §27) is a fully immutable contract with no admin and no council.
* **Only provable fraud forfeits a pledge** — two conflicting signed statements, or a listed route containing a credential — and the pledge is burned. Bad-but-well-formed data is **not** slashed; it's caught off-chain by callers' checks and ratings.
* **The money arithmetic is machine-checked in Lean** (`formal/`), including that a voucher can never be paid twice.

## The limits, stated plainly

* **No one re-runs calls to prove answers.** Wrong-but-well-formed data is caught by checks and ratings, not a proof.
* **If the chain is compromised, settlement is.** Calls to routes a node already holds keep working; the contracts can move chains. Not "solved."
* **App-bound browser encryption** can block importing a site's session from the newest Chrome; the node says so and you sign in through Unbrowse instead.

## Reporting

Security issues go to the contacts in the repository's `SECURITY.md`. Please don't open a public issue for a vulnerability.
