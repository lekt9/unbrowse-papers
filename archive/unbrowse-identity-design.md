# Identity, credentials and access

Design note, 15 October 2026. Status: design; nothing here is built unless marked.

One root, one vault, one executor, and keys for everything else. Secrets never travel; only signed requests and their results do.

## 1. The root: one passkey

- A single passkey, hardware-backed and synced by the platform (iCloud Keychain or Google Password Manager), is the root of everything.
- It controls a smart wallet on Arc, registered as the user's ERC-8004 identity. There is no seed phrase.
- Recovery: a second passkey on another device, and optionally a guardian who can approve a key reset.

## 2. Keys: one root, separate jobs

The encryption key is **not** the wallet key. Both come from the same passkey, so one tap unlocks both, but they are separate keys with separate jobs.

| Key | Derived how | Used for |
| --- | --- | --- |
| Wallet key | The passkey itself, as the smart wallet's signer | Payments, the identity's UNB stake, granting agents |
| Vault key | HKDF of the passkey's PRF output (WebAuthn PRF extension, salt "unbrowse-vault-v1") | Encrypting the vault |
| Password seed | HKDF of the vault key, label "passwords" | Generating site passwords: HKDF(seed, domain ‖ counter), shaped to each site's rules |
| Agent keys | Issued by the wallet, each with a spending cap and an expiry | Agents signing vouchers and requests |

Why the vault key is separate:

- **Signatures can't be keys.** A passkey's signatures are different every time, so no stable key can be derived from them. The PRF extension returns the same secret for the same salt on every device the passkey syncs to.
- **Rotation without moving money.** The vault key can be rotated (a new salt, then re-encrypt) without touching the wallet, and the wallet can be recovered without exposing the vault.
- **Blast radius.** A leaked agent key spends within its cap and cannot read the vault.

## 3. The vault

What it holds:

- **Passwords** for existing accounts.
- **Sessions:** cookies and tokens.
- **Website passkeys** the node creates for sites that support them.
- **Per-site authorisations** (§7).

Logins are recorded in order of preference:

1. **Website passkey.** Nothing to phish or reuse.
2. **Derived password,** for accounts the node creates or resets. Nothing needs storing; any device with the passkey regenerates it, and rotating means bumping the counter.
3. **Stored password,** for existing accounts.

The agent's model sees only references to credentials, never their values. The hosted service already works this way (live).

## 4. Where the vault is stored

| Copy | Where | Why |
| --- | --- | --- |
| Primary | The home node's disk, encrypted; unlocked only while the node runs | Signed-in calls run there, so it needs the sessions |
| Replicas | The user's other devices | A passkey tap unlocks them when the user switches device or the home node is down |
| Backup | One encrypted file in object storage: the user's own iCloud or Google Drive, or an Unbrowse bucket (R2) | Survives losing every device. The host sees only ciphertext, its size and when it changed |
| On-chain | Only the vault's version number and hash, under the user's ERC-8004 identity | Proves which copy is current and catches a stale or tampered copy. Holds no data |

**Never** on-chain or on IPFS. Both are public and permanent: anyone can copy the ciphertext and try to crack it later, and it can never be deleted. Object storage can be deleted and its key rotated.

Defaults:

- **Backup location:** the user's own cloud if they have one. Otherwise an Unbrowse bucket, which cannot read the vault because the key comes from the user's passkey.
- **Live sessions** stay on the home node only and are not backed up by default; logging in again recreates them. Passwords and website passkeys are backed up.

## 5. Sync

1. The node changes the vault, re-encrypts it, uploads it, and records the new version and hash on-chain.
2. Other devices pull the file and check it against the chain before trusting it.
3. Conflicts merge per entry; the newest change to an entry wins.

## 6. The home node runs signed-in calls

- The home node holds unlocked sessions and runs every signed-in call. Sessions never leave it.
- It can be the user's own machine, a home server, or a cloud machine in a secure enclave the user controls.
- Public routes need no sessions and run wherever the agent is.
- The extension relay for calls through the user's own browser already exists (built, off in production); the home node extends it.

## 7. Per-site access to the user's logins

- An authorisation reads: "agent X may use my login at site Y, until a date, up to a spending cap". The wallet signs it and the home node enforces it.
- **Payments over the agent key's threshold** ($25 by default), payments whose amount the node can't read, and signed-in data crossing to another site need a passkey tap on the user's phone. Other writes run within the key's caps without approval. These are the client safety rules, applied remotely.
- **Revoking** takes one action: kill the agent's key or the authorisation.
- This list governs only the user's own logins. Agents still use any public route in the registry without asking; agent grants carry no scope.

## 8. Remote agents

1. An agent anywhere (a cloud agent, another app, the user's laptop) signs a request with its agent key.
2. The request goes through an encrypted relay to the home node.
3. The home node checks the authorisation for that site, injects the session, makes the call, and returns only the result.
4. The agent never sees a password or a cookie.

## 9. When the home node is offline

- **A standby node** on a second machine, holding a replica and taking over.
- **A short handoff to an enclave (opt-in, per site).** The node hands one site's session, for minutes, to an executor in a secure enclave that proves it only sends to that domain and deletes the session afterwards.
- **Split-key TLS** (the agent composes the request, the node adds the cookie inside a jointly encrypted connection) keeps the cookie at home but still needs the node online. It is only worth it when a call must come from the agent's own network.

## 10. Proofs: zkTLS on signed-in calls

- A signed-in call can carry a zkTLS proof (TLSNotary, Reclaim, Opacity) that the response came from the site, under a session the user authorised, with the promised response shape. It reveals no cookie, user or data.
- Used for:
  - verifying signed-in routes, which replays cannot re-run;
  - proving write outcomes (the read-back);
  - disputes;
  - proving one fact without revealing anything else.
- Proofs add seconds and megabytes, so they are attached to sampled calls, read-backs and disputes, not to every call.

## 11. Risks and guards

| Risk | Guard |
| --- | --- |
| Root passkey lost | Second passkey or guardian recovery; the vault backup survives |
| Root passkey stolen | Hardware-backed key; a passkey tap is needed to unlock the vault on any new device; the guardian can freeze the wallet |
| Home node compromised | Disk encryption; the vault is unlocked only while the node runs; enclave mode for high-value sites; rotate the vault key and sessions after an incident |
| An agent misbehaves | Spending cap, expiry, phone approval for big payments and cross-site data, instant revoke |
| Phishing and reuse | Website passkeys and derived passwords are unique per domain; the client sends only to the route's own domain |
| The backup host is breached | It holds ciphertext only; the key never leaves the user's passkey |
| A stale or tampered vault is served | Every device checks the version and hash on-chain |

## 12. Build order

1. Passkey wallet on Arc and agent keys.
2. Vault with PRF encryption, backup and sync.
3. Home node relay, extending the existing extension relay.
4. Per-site authorisations and phone approvals.
5. Derived passwords and website passkeys.
6. zkTLS proofs and enclave handoff.

Steps 1–4 make it usable; 5–6 harden it.

## 13. Open questions

- **PRF support.** Which platforms return the same secret across synced devices (Chrome and Android; Safari on iOS 18 and later; Windows Hello), and what the fallback is where PRF is missing (a vault password, or a hardware key).
- **Guardian recovery.** Who can be a guardian, and how long a reset waits before it takes effect.
- **Relay transport and reachability** for home nodes behind home routers.
- **Enclave provider** for the handoff, and whether its proof of what code it runs is good enough for banking-grade sites.
- **Sites' terms.** Some sites' terms restrict shared or automated sessions; the design keeps each user on their own sessions, but counsel should confirm.
