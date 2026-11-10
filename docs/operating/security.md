# Security

> **In 30 seconds:** Security in Unbrowse rests on four boundaries: **local isolation** (separate owner token vs capped agent API, credentials stored in OS Keychain and referenced only by placeholder), **signed P2P & binary updates** (Ed25519 release signatures and `ERC-8004` peer admission), **immutable on-chain settlement** (zero admin keys, Lean 4 proofs), and **credential checks that keep secrets out of every recipe**.

---

## 1. On your machine (`127.0.0.1`)

| Boundary | How it is enforced |
| --- | --- |
| **Owner door (`/owner/…`)** | Protected by `~/.unbrowse/owner.token` (`0600`, readable only by your OS user). Only the desktop app window can call it; AI agents cannot reach it. |
| **Agent API (`/v1/…` & MCP)** | Agents authenticate with scoped keys (`authorizeAgent`) bounded by a per-epoch USDC cap (`5 USDC` default), per-fetch cap (`$0.05` default), and expiry. |
| **Root key** | Stored in macOS Keychain, Windows Credential Manager, or Linux Secret Service (`~/.unbrowse/root.key` `0600` on headless Linux). Never exposed to agents. |
| **The Vault** | Hands agents a reference (`{{session:host}}` or `<login:site>`), **never** the raw cookie or password. Browser session import is strictly **one domain at a time, owner-initiated**, never a full-browser sweep. |

---

## 2. On the wire (P2P & updates)

* **Updates trust an offline Ed25519 signature, not TLS:** A release node installs an update only if signed by Unbrowse's release key. A compromised npm registry, mirror, or Certificate Authority can at most delay an update — never execute code.
* **Sybil-resistant P2P admission:** Peers enter the Kademlia DHT at positions fixed by their paid `ERC-8004` on-chain registration, preventing free peer-ID eclipse attacks on a target domain.
* **Chrome-shaped TLS replay:** Route calls use a patched BoringSSL transport matching the exact TLS handshake of the browser that learned the route.

---

## 3. In recipes

### Credentials never reach a recipe

What if a buggy or modified node tries to publish a route recipe that includes a secret API key or session token? The protection is prevention, built into every node, with no penalty or takedown to wait for:

```mermaid
flowchart LR
  P["1. Placeholders<br/>Secrets are vault inputs<br/>a recipe holding a value is refused"] --> S["2. Scan before listing<br/>Pinned detector refuses<br/>unsourced credential-like values"]
  S --> F["3. Scan after fetching<br/>Every fetcher refuses to run,<br/>keep, seed or pay for a flagged recipe"]
```

1. **Placeholders:** Everything from your vault becomes a `{{placeholder}}` filled only at call time, and a recipe that holds a value for a secret input is refused. Session values come from each caller's own cookie jar.
2. **Scan before listing:** Your node reads the exact canonical bytes it would publish and refuses any value the walk saw no public source for that reads as a credential, and any token in a header, using a pinned credential detector.
3. **Scan after fetching:** Every node scans what it is served and never runs, keeps, seeds or pays for a flagged recipe.

Each check protects the node that runs it: a node that lists a credential leaks its own owner's, and one that runs a flagged recipe risks its owner's sessions.

---

## Honest limits

* **No on-chain re-execution of HTTP calls:** Well-formed but inaccurate data is caught off-chain by callers' client checks, not by an on-chain oracle; a route that fails them loses rank as its users' stake stops counting.
* **Chain liveness:** If Arc halts, new voucher settlements pause while already-cached routes continue working directly against websites.
* **Chrome App-Bound Encryption:** On the newest Windows/macOS Chrome builds where app-bound encryption blocks profile cookie copy, the app tells you plainly and lets you sign in once inside Unbrowse's browser instead.

To report a vulnerability privately, follow `SECURITY.md` in the repository rather than opening a public issue.
