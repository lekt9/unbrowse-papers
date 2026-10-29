# Updates and versions

A node installed from a release keeps itself current, and the network can require a minimum release. This is how a decentralised network changes without anyone controlling it.

## How a node updates

A released node checks for a newer release when it starts and every six hours. When there is one, it:

1. fetches the release from the package registry (npm);
2. verifies it against **Unbrowse's release key** — a signature, not a server or a certificate authority;
3. unpacks it into `~/.unbrowse/versions/<version>`;
4. restarts into it **once no call is in flight**.

A node started from an older install runs the newest verified version there. Turn updates off in **Settings** ("Keep up to date"); a node built from source never updates itself.

## Why a signature, not TLS

The update path trusts the **signature on the release**, not whoever answered the network request. So a compromised package registry, a mirror, or a forged TLS certificate (as in the October 2026 eMudhra CA key compromise) can at most **withhold** an update — it cannot install one. The signing key's private half never leaves the release workflow; the public half is in the node, and nothing unsigned is installed.

Other guards: an older signed manifest can't roll a node back below the network's minimum, every download is size-bounded, and a package unpacks to its own files and folders only — no links, nothing outside its directory.

## The network minimum version

To require an upgrade across the network, the minimum version is raised. Then:

* a node **below** it stays off the peer network until it updates;
* peers, which tell each other their release, **refuse** anything older, or anything that doesn't say.

This is the closest a decentralised network comes to forcing an upgrade: old nodes fall off the network until they're current, while versioned protocols let old and new overlap during the roll-out. See [Decentralised from launch](../concepts/decentralised.md).

## What the app shows

Settings states where updates stand: the version you run, the latest, a version waiting to be installed, or that the node is older than the network takes.
