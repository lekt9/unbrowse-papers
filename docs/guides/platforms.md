# Platforms

Unbrowse runs natively on macOS, Linux and Windows. Installing `unbrowse` downloads only the binaries matching your current OS and CPU architecture.

| Platform | Install command | Installed binaries |
| --- | --- | --- |
| macOS (Apple silicon & Intel) | `npm i -g unbrowse` or `pip install unbrowse` | Native `Unbrowse.app` bundle |
| Linux x64 & arm64 (`glibc 2.35+`) | `npm i -g unbrowse` or `pip install unbrowse` | `unbrowse-window`, `unbrowse-node`, `unb`, browser helper in `bin/` |
| Windows x64 | `npm i -g unbrowse` or `pip install unbrowse` | Native `.exe` binaries in `bin/` |

On npm, platform binaries ship as optional architecture-scoped dependencies; on PyPI, platform-tagged wheels include the full runtime while the pure-Python wheel provides the lightweight SDK client alone.

## Platform-specific details

The node, learner and UI behave identically everywhere, adapting to native OS primitives underneath:

* **Root key storage:** Uses **Keychain** on macOS, **Credential Manager** on Windows, and **Secret Service** on Linux (falling back on headless Linux servers to `~/.unbrowse/root.key` with `0600` owner-only permissions).
* **Interactive browser IPC:** Uses a **Unix domain socket** on macOS and Linux, and a **loopback TCP port** on Windows.
* **Browser discovery:** Queries native OS registries (macOS bundle identifiers, Linux `.desktop` entries, Windows registry keys) for installed Chromium browsers rather than relying on hardcoded paths.
* **Desktop UI:** Native window across all three platforms (requiring GTK 4 or GTK 3 on Linux), with `--web` available as an alternative view.

## Shared prerequisites

* Any **Chromium** browser (Chrome, Brave, Edge, Arc, Vivaldi), or automatic download of **Chrome for Testing**.
* **Foundry's Anvil** (`foundryup`) when running local devnet settlement.
