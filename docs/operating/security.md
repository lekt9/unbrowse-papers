# Security

> **In 30 seconds:** Security in Unbrowse rests on four boundaries: **local isolation** (separate owner token vs capped agent API, credentials stored in OS Keychain and referenced only by placeholder), **signed P2P & binary updates** (Ed25519 release signatures and `ERC-8004` peer admission), **immutable on-chain settlement** (zero admin keys, 421 Lean 4 theorems), and **4-step zero-knowledge credential leak protection**.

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

## 3. On chain

### Leaked credentials

What if a buggy or modified node tries to publish a route recipe that accidentally includes a secret API key or session token?

```mermaid
flowchart LR
  P["1. Prevent<br/>Vault strips logins to {{placeholders}}<br/>Local pinned scanner blocks listing"] --> D["2. Detect<br/>Verifiers scan every recipe<br/>they fetch on paid checks"]
  D --> Z["3. Prove (Zero-Knowledge)<br/>ZK proof shows hash matches pattern k<br/>without revealing the secret on chain"]
  Z --> T["4. Take Down & Rotate<br/>Entry disabled · seeders purge bytes<br/>Domain alerted · leaker's bond slashed"]
```

1. **Prevent:** Everything from your vault becomes a `{{placeholder}}` filled only at call time, and your node scans the exact canonical recipe bytes against a pinned detector before signing a listing.
2. **Detect:** Verifiers scan recipes they fetch during paid checks; finding a leak pays the **25% reporter reward**.
3. **Prove without revealing (ZK):** Publishing a leaked key on a public blockchain would hand it to bots. Instead, the reporter submits a **zero-knowledge proof** that the recipe matching `cid` triggers pattern $k$ of pinned detector version $v$.
4. **Take down:** The contract immediately disables the entry, seeders purge the bytes, an event alerts the domain to rotate the credential, and the leaker loses its bond (while innocent verifiers lose nothing: `leak_takes_only_leaker`).

---

## Honest limits

* **No on-chain re-execution of HTTP calls:** Well-formed but inaccurate data is caught off-chain by callers' client checks and active verifiers, not by an on-chain oracle.
* **Chain liveness:** If Arc halts, new voucher settlements pause while already-cached routes continue working directly against websites.
* **Chrome App-Bound Encryption:** On the newest Windows/macOS Chrome builds where app-bound encryption blocks profile cookie copy, the app tells you plainly and lets you sign in once inside Unbrowse's browser instead.

To report a vulnerability privately, follow `SECURITY.md` in the repository rather than opening a public issue.
