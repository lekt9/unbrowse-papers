# The browser engine

`unbrowse-browser/` turns an interactive page walk into a deterministic, browserless HTTP call. Implemented in Rust as a library (`agent-browser-core`) with a thin CLI (`agent-browser`), it links directly into `unbrowse-node` in-process.

## Layout

```
unbrowse-browser/
├── core/        agent-browser-core: in-process Rust library
│   └── src/cdp/        DevTools transport, Chrome launch, OS browser discovery
│       capture         passive pre-navigation JSONL network recorder
│       session         MintedSession and mint(): single-call session bootstrap
│       connection      timeouts, browser cache paths, TLS root store
└── cli/         agent-browser: thin standalone CLI wrapper
```

## Core capabilities

* **`mint()`:** Launches Chrome in-process, attaches over CDP, navigates, waits for network settle, and returns a `MintedSession` containing the site's issued cookies and setup tokens in one function call with zero socket daemon round-trips.
* **Pre-navigation capture:** Subscribes to CDP network events *before* navigation begins so every initial handshake, redirect and token-minting request enters the passive log.
* **Delegated cookie reading:** Queries `Network.getAllCookies` over CDP rather than re-implementing browser SQLite decryption, letting the user's own browser decrypt cookies cleanly for [single-site session imports](../guides/sessions-and-passwords.md).
* **Chrome-shaped TLS replay:** Replays learned HTTP routes over a BoringSSL fork patched with the exact TLS handshake extensions captured from live Chrome builds, avoiding false bot-wall blocks triggered by standard HTTP client fingerprints.

## Why link in-process instead of running a browser daemon

Driving a long-lived browser daemon over an IPC socket caused an entire class of subtle bugs: stale environment variables, orphaned processes surviving restarts, and missed pre-navigation headers. Linking `agent-browser-core` directly into the node eliminates that boundary completely, keeping the standalone CLI strictly for human debugging and interactive `browse` steps.

## Cross-platform IPC

On macOS, Linux and Windows, interactive CLI sessions connect over a Unix domain socket (macOS/Linux) or a loopback TCP port recorded beside the session file (Windows). See [Platforms](../guides/platforms.md).

Related: [How it works](../concepts/how-it-works.md) · [The node](the-node.md).
