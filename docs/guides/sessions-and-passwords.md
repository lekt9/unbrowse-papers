# Import sessions and passwords

Many high-value routes run behind a login. Your node's local vault stores credentials in your operating-system keystore and hands AI agents a symbolic *reference* (`<login:site>` or `{{session:host}}`), never the raw secret. Three owner-initiated, domain-scoped paths bring sessions into the vault.

## 1. Import passwords (`Vault -> Import passwords`)

Export a CSV from your password manager or browser and select it in the app. Each credential is written directly into your OS **Keychain** (macOS), **Credential Manager** (Windows), or **Secret Service** (Linux) behind an opaque reference. Delete the plaintext CSV immediately afterward, as the app reminds you. Nothing is ever read from disk without your explicit file selection.

## 2. Import one site's live session (`Vault -> Import a site's session`)

Name a single domain you are already signed into in your desktop browser. Your node:

1. locates the profile of your configured browser;
2. copies **only** its cookie database into a temporary directory;
3. launches that copy **headlessly** and asks the browser over DevTools for the cookies belonging to **that single host**; and
4. stores only that host's cookies in `~/.unbrowse/jars/<host>.json` and deletes the temporary copy.

Your node never implements custom database decryption, never reads cookies for any other domain, and lets your first API call run signed in without walking a login screen.

### Why imports are strictly one site at a time

Sweeping every open session from your daily browser into a daemon that serves AI agents would turn a single misconfiguration into total account exposure. Scoping imports to **one domain at a time, on your explicit command**, keeps your blast radius minimal.

### Chrome App-Bound Encryption

Recent Windows and macOS Chrome releases bind cookie encryption to the main Chrome binary, preventing temporary profile copies from decrypting cookies. When that occurs, the app tells you plainly and offers a one-time sign-in inside Unbrowse's browser instead (Brave, Chromium, Edge, older Chrome builds and Linux import directly).

## 3. Sign in once inside Unbrowse

You can always open the target site once in Unbrowse's browser and sign in normally; the node captures and reuses that host's session jar automatically.

Related: [Identity and the vault](../concepts/identity-and-vault.md) · [Security](../operating/security.md).
