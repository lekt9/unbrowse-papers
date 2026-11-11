# Updates and versions

Release builds of `unbrowse-node` update automatically using offline cryptographic signatures, and the peer network enforces a minimum protocol version during rollouts so peers stay compatible without central servers.

## How automatic updates work

A release node checks for updates at startup and every six hours:

1. downloads the new archive from the configured package registry (npm by default);
2. verifies the archive against **Unbrowse's offline Ed25519 release public key** rather than trusting HTTPS or registry servers;
3. unpacks verified files into `~/.unbrowse/versions/<version>`; and
4. restarts cleanly **only once zero calls are in flight**.

You can disable automatic updates anytime in **Settings** (*Keep up to date*). Nodes compiled from source never self-update.

## Why offline Ed25519 signatures beat TLS trust

Relying solely on HTTPS means a compromised npm account, mirror or certificate authority could push malicious code. Because `unbrowse-node` verifies an offline Ed25519 signature whose private key never touches registry servers, a compromised mirror can at most **delay** an update, never execute untrusted code. Additional guards block version rollbacks below the network floor, cap archive download sizes, and reject symlinks or path traversal outside the target version directory.

## Minimum network version

When a protocol upgrade requires network-wide compatibility:

* nodes below the minimum version continue working locally while staying off the peer DHT until updated; and
* updated peers decline DHT handshakes from outdated or unversioned nodes.

Versioned wire protocols allow adjacent releases to overlap smoothly during rollout: see [Decentralised by design](../concepts/decentralised.md).

## Checking status

The **Settings** screen displays your active version, the latest verified release, any staged update awaiting idle restart, and whether your build meets the peer network's current minimum.
