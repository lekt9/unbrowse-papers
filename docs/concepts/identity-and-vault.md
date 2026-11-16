# Identity and the vault

> **In 30 seconds:** Your node creates its own Arc wallet from a local root key and joins the network with zero sign-up. You can run 100% locally by toggling peer networking off, link an external wallet whenever you wish, delegate strictly capped **spending keys** to agents, and store cookies and passwords inside your OS **Keychain** so agents use logins by symbolic reference (`{{session:host}}`) without ever seeing a secret.

---

## Progressive onboarding at your pace

```mermaid
flowchart LR
  S1["Join the peer network<br/>Node's own Arc wallet · zero sign-in<br/>A few cents of USDC once for identity gas"] --> S3["Automatic route coins<br/>Passed fetches buy & stake<br/>coins of routes you use"]
  S0["Local-only mode (optional)<br/>Peer network switched off<br/>Zero bytes leave 127.0.0.1"] -.-> S1
```

| Mode | What you need | What leaves your machine |
| --- | --- | --- |
| **Peer network (default)** | `npm i -g unbrowse` + a few cents of Arc USDC in the node's wallet | Scrubbed route templates (secrets stripped) and signed payment vouchers. |
| **Local-only** | Toggle `peer_network` off in Settings | **Nothing.** All routes and calls stay on `127.0.0.1`. |
| **Linked wallet (optional)** | One signature from your own or email-backed wallet. An account binds one wallet, never two | Nothing extra; directs withdrawals or shared funding. |
| **Route coins** | Automatic on passed fetches; manual buys/sales strictly on your command | On-chain Settlement claim and stake entries. |

---

## Signing up on the site

Signing up is optional and the node never needs it. If you do sign up with an email or Google, your account has one wallet: the embedded wallet behind that login, or the wallet your node derived, never both. Binding a second is refused, and the message names the wallet already bound.

A new sign-up holds no USDC, so Unbrowse can pay a one-time grant of $0.10 in USDC to that wallet once Privy has verified the email. It pays once per email and once per wallet, only while the owner has switched it on, and never more than a daily cap the owner sets. It is real USDC you may spend on paid fetches or withdraw. It comes from Unbrowse's own treasury, not from UNB or the rewards reserve.

---

## Portable identity and capped spending keys

* **Single `ERC-8004` wallet identity:** Registered automatically on Arc when your node first joins, backed by a standard 12-word `BIP-39` mnemonic portable to any Ethereum wallet. One laptop or five cloud workers can share the same identity, deposit and route coins.
* **OS Keychain root isolation:** Your root key lives in macOS Keychain, Windows Credential Manager, or Linux Secret Service (`0600` file on headless Linux) and is never exposed to agent processes.
* **Delegated spending keys (`authorizeAgent`):** Agents sign vouchers using a scoped spending key bounded by an on-chain **per-epoch USDC cap** (`$5` default), a **per-fetch ceiling** (`$0.05` default), and a **block expiry**, revocable in one click.

---

## How the vault keeps credentials out of prompts and recipes

Handing raw cookies or passwords to an LLM agent risks leaking them into model context windows, logs or shared listings. Unbrowse isolates secrets by giving agents **symbolic handles, never literal values**:

```mermaid
flowchart LR
  A["AI Agent"] -- "1. Calls route referencing<br/>{{session:x.com}}" --> N["Your Local Node"]
  V["OS Keychain & Local Jars<br/>jars/x.com.json"] -- "2. Injects cookie at HTTP transport layer<br/>(stripped before any listing is compiled)" --> N
  N -- "3. Direct HTTPS request" --> SITE["Website API"]
```

* **Per-host cookie jars (`jars/<host>.json`):** Captured when you sign in once or [import a single domain's session](../guides/sessions-and-passwords.md).
* **Passwords & TOTP:** Stored in your OS Keychain behind handles like `<login:github>` so plaintext secrets never enter agent memory.
* **Domain-scoped imports:** Browser session imports decrypt cookies solely for **the single domain you named**, never sweeping your entire browser profile.

Next: [Decentralised by design](decentralised.md).
