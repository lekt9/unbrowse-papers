# Install

One package brings everything: the app, the node, its browser, the client (`unb`) and the agent skill.

## npm

```sh
npm install -g unbrowse
```

## Python

```sh
pip install unbrowse
```

Either way, npm/pip fetches only the build for the machine you're on. Supported machines: **macOS** (Apple silicon and Intel), **Linux** (x64 and arm64, glibc 2.35+), **Windows** (x64). See [Platforms](../guides/platforms.md).

## Then

```sh
unbrowse app      # open the window (it starts the node if none is running)
# or
unbrowse start    # run the node without the window
```

The node also needs **Foundry's Anvil** for its local chain: install it with `foundryup`.

The node browses in **Chrome** or another Chromium browser on the machine, and downloads **Chrome for Testing** when there's none. Choose which browser it uses in the app's Settings.

## The agent skill

A global install drops the agent skill where an AI agent (such as Claude) looks for skills. To place it yourself:

```sh
unbrowse skill            # into ~/.claude/skills/unbrowse
unbrowse skill <dir>      # anywhere
```

## From a release archive

Each release also attaches the programs directly, per machine: `Unbrowse-<v>-macos-<arch>.zip` (the app), `unbrowse-<v>-linux-<arch>.tar.gz`, and `unbrowse-<v>-windows-x64.zip`. On macOS, clear the download's quarantine before the first launch: `xattr -dr com.apple.quarantine Unbrowse.app`.

Next: [Your first call](your-first-call.md).
