# Import sessions and passwords

Many routes need the node signed in to a site. The vault holds what that takes, so agents get a *reference* to a login, never its value. There are three ways to get a site's credentials and session into the node — all owner-initiated, all scoped.

## Import passwords

**Vault → Import passwords.** Export your passwords as a CSV from your browser or password manager, then choose the file. Each login goes into your **Keychain** (or the OS keystore), as a reference agents fill without ever seeing the value. Delete the CSV afterwards — it holds every password in plain text; the app reminds you.

The import reads the CSV *you* chose. Nothing is read behind your back.

## Import a site's session

**Vault → Import a site's session.** Name a site you're already signed in to in your browser. The node:

1. finds your chosen browser's profile (the one set in Settings);
2. copies **just** its cookie files into a throwaway profile;
3. opens that copy **with no window** and asks the browser, over DevTools, for the cookies it would send to **that one host** — the browser decrypts them, exactly as it does for you;
4. keeps only that host's cookies as the node's session, and deletes the copy.

The node never reads the cookie store itself, never reads another site's cookies, and only touches the browser you chose. Your first call to the site is then already signed in, instead of walking the login page.

### Why one site at a time

A node holding **every** live session from **every** browser — a node that also serves routes to agents and joins a peer network — is one compromise away from leaking every account you're logged in to. So this is deliberately scoped: **one host, on your word**, never a sweep. It is the cookie counterpart of importing one site's password, not a vacuum.

### A limit, stated plainly

The newest Chrome locks its cookies to itself (app-bound encryption), so a copied profile can't decrypt them. When that leaves nothing to import, the node says so and points you to sign in through Unbrowse once instead. Brave, Chromium, Edge, older Chrome, and Linux import fully.

## Walk once

The oldest way, and always available: let the node open the site in its browser, sign in there, and the session is kept. The next call runs signed in.

Related: [Identity and the vault](../concepts/identity-and-vault.md) · [Security](../operating/security.md).
