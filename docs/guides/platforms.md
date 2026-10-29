# Platforms

Unbrowse runs on macOS, Linux and Windows. Install `unbrowse` and you get only the build for the machine you're on.

| Machine | Install | Programs |
| --- | --- | --- |
| macOS, Apple silicon | `npm i -g unbrowse` / `pip install unbrowse` | the app bundle |
| macOS, Intel | same | the app bundle |
| Linux x64 | same | the window, node, `unb`, browser in `bin/` |
| Linux arm64 (glibc 2.35+) | same | same |
| Windows x64 | same | same (`.exe`) |

On npm, each machine's programs are an optional dependency, so only the one for your machine is fetched. On PyPI, each machine has a platform-tagged wheel; the plain wheel is the client alone, for any other machine.

## Platform seams

The node and its window are the same everywhere; a few things differ underneath:

* **The root key** lives in the OS keystore — the **Keychain** (macOS), the **Credential Manager** (Windows), the **Secret Service** (Linux). A headless Linux box with no keystore keeps it in `~/.unbrowse/root.key`, readable only by its user.
* **The browser daemon**, when the interactive `browse` path uses it, is reached over a **Unix socket** on macOS and Linux, and a **loopback TCP port** on Windows.
* **Finding installed browsers** reads each system the native way: desktop entries on Linux, the registry on Windows, application bundles on macOS — always by what the program *is* (it opens web links and carries Chromium), never a hard-coded brand list.
* **The window** is native on all three; on Linux it needs GTK (4, or 3). The web edition (`--web`) is the macOS one.

## Requirements everywhere

* A **Chromium** browser to walk sites, or the Chrome for Testing the node downloads.
* **Foundry's Anvil** (`foundryup`) for the local chain.
