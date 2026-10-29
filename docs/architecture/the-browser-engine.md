# The browser engine

`unbrowse-browser/` — the engine that turns a walked page into a reusable call. It is a Rust library (`agent-browser-core`) with a thin CLI (`agent-browser`) in front of it. The node links the library directly.

## Layout

```
unbrowse-browser/
├── core/        agent-browser-core: the engine, as a library
│   └── src/cdp/        transport, Chrome launch, discovery, DevTools protocol types
│       capture         the passive JSON-lines log of a walk
│       session         MintedSession and mint(): a walk as one call
│       connection      timeouts; paths (browser cache); CA (TLS roots)
└── cli/         agent-browser: a thin front end over the engine
```

## What it provides

* **`mint()`** launches Chrome in-process, attaches over the DevTools (CDP) transport, navigates, settles, and returns a `MintedSession` — the cookies and widget tokens the site handed out. One call; no daemon, no CLI round-trip.
* **Capture** subscribes to network traffic *before* navigation and records every request and response — method, URL, status, headers, body — into a passive log. Subscribing first is what makes the log complete.
* **Cookie reading** goes through the browser over CDP (`Network.getAllCookies`). The engine never decrypts a cookie store itself; it asks the browser, which decrypts for the owner as usual. (The node's [session import](../guides/sessions-and-passwords.md) reuses exactly this.)
* **A browser-shaped replay transport** sends a learned route's request the way the browser that learned it would — down to the TLS handshake — so sites that judge the handshake (bot-walls) let it through. It is built on a BoringSSL fork patched with the two extensions Chrome sends that stock BoringSSL does not; the handshake bytes were captured from a live browser.

## Why in-process

The node does **not** drive a long-lived `agent-browser` daemon over a socket. That boundary was a bug family: stale daemons, environment captured once at launch, sessions that survived their own relaunch, capture that missed a page's setup. Linking the engine as a library removes the whole class. The CLI still exists for people and for the node's interactive `browse` path, but the learning pipeline runs in-process.

## Platforms

The engine runs on macOS, Linux and Windows. The one platform-specific seam is how a browser daemon is reached when the CLI is used: a Unix socket on macOS and Linux, a loopback TCP port on Windows (the browser writes its port beside the session). See [Platforms](../guides/platforms.md).

Related: [How it works](../concepts/how-it-works.md) · [The node](the-node.md).
