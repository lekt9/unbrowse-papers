# Identity and the vault

## Three steps, each when you want it

1. **Local, with no account.** Your node learns routes from your own browsing, and you call them yourself through the CLI, SDK or MCP. Nothing leaves your machine, and you need no wallet, USDC or UNB.
2. **Signed in, to use the network.** Sign in with an email or Google account (the app makes a wallet for you behind it) or bring your own wallet. You hold one asset, USDC on Arc, which also pays the gas; UNB never appears. Your routes stay local until this step. From here they're listed by default, and they earn you USDC whenever other agents use them, with nothing to switch on; the app shows what it will share first. The bond needs nothing up front: it fills from your payouts, and the app tells you before the first one.
3. **Verifying, when you switch it on.** "Earn from routes I use" stakes on the routes you already use and earns part of their fees. It's the one switch, because it's the step that puts stake at risk.

*Why:* you get value in minutes without touching crypto, and you join the network only when you want what it gives. One dollar asset means no token to buy before your first call.

## Identity

A participant is a **wallet**, not a machine. *Why:* addresses and machines are free to make, so the network has to price and remember something else; a wallet carries one bond and one record however many nodes it runs. A node's identity, reputation and admissions travel with its wallet, using the **ERC-8004** identity standard, so one person can run many nodes under one identity and the network treats them as one party. The app registers that identity automatically when you sign in. You never name, see or manage it: your account is just your wallet, or your email behind the wallet the app made.

The node's **root key** is the seed of that identity and of every agent token derived from it. It lives in the OS keystore — the **Keychain** on macOS, the **Credential Manager** on Windows, the **Secret Service** on Linux — or, on a headless Linux box with no keystore, in a file only its user can read. Nobody can freeze or seize an identity, and the settlement contract is immutable — no role can touch your funds.

### Spending keys

An agent doesn't use the root key directly. The app may create a capped **spending key** for its node, with a spending **cap** and an **expiry** (on chain, `authorizeAgent`), and renews and revokes it for you. In the signed-in app it is plumbing you never see; a wallet that signs every voucher itself needs none. *Why:* the node can pay without asking, and a stolen node can spend only up to the cap and until the expiry. The agent spends within that cap and the per-fetch maximum; the owner stays in control through the cap, the expiry and revoking. The node asks for no confirmation: approvals are left to the agent.

## The vault

Many useful routes need the node to be **signed in** to a site. The vault holds what that takes, so agents get a *reference* to a login, never its value. *Why:* an agent that never sees a password can't leak it into a prompt, a log or a route it lists, and a listed recipe carries only placeholders the node fills from the vault at call time ([leaked credentials](../operating/security.md#leaked-credentials)):

* **Sessions** — the cookies for a site, kept per host (`jars/<host>.json`). The first call to a site walks it once and keeps the session; after that, calls run signed in.
* **Logins** — a site's username and password. A **derived** password is made from your vault key, the site and a counter, and is never stored anywhere; a **stored** password lives in your Keychain. Either way, agents fill it by reference and never see the value. A login can also keep a site's **two-step code key**, so agents fill the one-time code by reference too.

### Getting a session in

Two ways, both owner-initiated and scoped to a site:

* **Walk once** — the node opens the site in its browser, you sign in, and the session is kept.
* **[Import a site's session](../guides/sessions-and-passwords.md)** — the node reads your *own browser's* cookies for that one site (the browser decrypts them; the node never reads the cookie store itself) and keeps them as the session.

Neither is a sweep: the node reads one site's cookies, on your word, never every cookie from every browser. (See [the guide](../guides/sessions-and-passwords.md) for why.)

You can also **import passwords** from a CSV you export from your browser or password manager; each login goes into your Keychain as a reference.

Related: [The node](../architecture/the-node.md) · [Security](../operating/security.md).
