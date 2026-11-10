# Identity and the vault

> **In 30 seconds:** Your node has its own Arc wallet, made from its root key, and joins the network with it: there is no sign-in. Keep it local by switching the network off, and link a wallet of yours if you want. A wallet is a portable identity (`ERC-8004`) across your machines, agents spend only through capped, expiring **spending keys**, and your **vault** keeps cookies and passwords in your OS Keychain so agents use logins by reference (`{{login}}`) without ever seeing a secret.

---

## Three steps, each when you want it

```mermaid
flowchart LR
  S1["On the network<br/>The node's own Arc wallet · no sign-in<br/>A few cents of USDC to register, once"] --> S3["Route coins<br/>Each passed fetch buys and stakes<br/>the route's coin for you"]
  S0["Local (optional)<br/>Peer network off<br/>Nothing leaves your machine"] -.-> S1
```

| Step | What you need | What leaves your machine |
| --- | --- | --- |
| **On the network** | `npm i -g unbrowse`, and a few cents of USDC on Arc in the node's own wallet | Signed route recipes (with secrets stripped) and payment vouchers. |
| **Local** | The peer network switched off | **Nothing.** All routes and calls stay on `127.0.0.1`. |
| **A linked wallet** | Optional: email/Google or your own wallet | Nothing more: withdrawals go to it. |
| **Route coins** | Nothing: each passed fetch buys and stakes the route's coin for you. You buy, stake or sell more only when you ask | The coin buy and stake, settled on chain with the fetch's payment. |

---

## Identity & capped spending keys

* **One wallet identity (`ERC-8004`):** Registered automatically, from the node's own wallet, when it first joins. A new node's wallet comes from 12 seed words that open it in any wallet app. Whether you run one laptop or five servers, they share one reputation, deposit, and set of route coins.
* **Root key in your OS Keychain:** Stored in macOS Keychain, Windows Credential Manager, or Linux Secret Service (`0600` file on headless Linux).
* **Capped spending keys (`authorizeAgent`):** Your agent never touches your root key. The node creates a delegated spending key with a strict **per-epoch USDC cap** (default `5 USDC/epoch`), a **per-fetch price cap** (default `$0.05`), and an **expiry** (counted in blocks). You can revoke it in one click.

---

## How the vault keeps secrets out of prompts and recipes

Many useful routes require a logged-in session. If an AI agent saw your raw password or session cookie, it could leak it into an LLM prompt, a log file, or a published route.

Unbrowse prevents this by giving agents **references, never values**:

```mermaid
flowchart LR
  A["AI Agent"] -- "1. Asks to call route<br/>with ref {{session:x.com}}" --> N["Your Local Node"]
  V["OS Keychain & Vault<br/>jars/x.com.json"] -- "2. Injects cookie at HTTP call time<br/>(stripped before any recipe is shared)" --> N
  N -- "3. Direct HTTPS request" --> SITE["Website API"]
```

* **Sessions (`jars/<host>.json`):** Per-host cookie jars captured when you walk a site once or import that single site's cookies from your browser.
* **Logins & 2FA:** Passwords and TOTP keys live in your OS Keychain. Agents reference `<login:github>` and never read the plaintext string.
* **Scoped 1-site import:** When you import a session from Chrome/Brave/Edge, the node copies and decrypts cookies for **that one domain you named**, never sweeping all your open accounts.

Next: [Decentralised by design](decentralised.md).
