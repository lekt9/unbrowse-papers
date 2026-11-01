# Identity and the vault

> **In 30 seconds:** You adopt Unbrowse in three optional stages (**Local → Signed In → Verifying**). Your wallet is your single portable identity (`ERC-8004`) across all your machines, agents spend only through capped, expiring **spending keys**, and your **vault** keeps cookies and passwords in your OS Keychain so agents use logins by reference (`{{login}}`) without ever seeing a secret.

---

## Three stages — take each only when you want it

```mermaid
flowchart LR
  S1["Stage 1: Local Only<br/>No account · No wallet<br/>Learn & call your own routes for $0"] --> S2["Stage 2: Signed In<br/>Email, Google, or wallet · Hold USDC on Arc<br/>Call peers' routes & earn from yours (0 listing gas)"]
  S2 --> S3["Stage 3: Verifying (Optional)<br/>Turn on 'Earn from routes I use'<br/>Stake UNB on routes you vouch for"]
```

| Stage | What you need | What leaves your machine |
| --- | --- | --- |
| **1. Local** | Just `npm i -g unbrowse` | **Nothing.** All routes and calls stay on `127.0.0.1`. |
| **2. Signed in** | Email/Google or wallet + USDC on Arc | Signed route recipes (with secrets stripped) and payment vouchers. |
| **3. Verifying** | Opt-in toggle (`Earn from routes I use`) | On-chain `stakeOn` transactions backing routes you check. |

---

## Identity & capped spending keys

* **One wallet identity (`ERC-8004`):** Registered automatically when you sign in. Whether you run one laptop or five servers, they share one reputation, deposit, and bond.
* **Root key in your OS Keychain:** Stored in macOS Keychain, Windows Credential Manager, or Linux Secret Service (`0600` file on headless Linux).
* **Capped spending keys (`authorizeAgent`):** Your agent never touches your root key. The node creates a delegated spending key with a strict **per-epoch USDC cap** (default `5 USDC/epoch`), a **per-fetch price cap** (default `$0.05`), and an **expiry timestamp**. You can revoke it in one click.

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
