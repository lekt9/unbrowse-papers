# Decentralised from launch

Unbrowse has no central server on the path. Nodes find each other and pay each other directly; a public chain under every node keeps the ledger. This page describes how that holds together — and where it doesn't, stated plainly.

## Finding each other

Nodes join a **peer network** — a Kademlia distributed hash table **keyed by site**. To find a route for a site, a node computes which nodes should hold it (from the on-chain registry) and asks them. New peers are discovered through the ones already known; there is no directory server.

## Who's allowed in

Open peer networks have a classic problem: a malicious client can flood peers or poison the table. Unbrowse admits peers by **on-chain identity** (ERC-8004), not by raw address, so a peer is a known wallet with a reputation, and misbehaviour is attributable and rate-limited. A peer that can't be admitted, or that's too old a version to speak the current protocol, is refused.

## Changing a decentralised network

A network nobody controls still has to evolve. Two mechanisms let it:

* **Versioned protocols.** Peers tell each other their release; the protocol identifiers carry versions, so old and new nodes can run side by side while a change rolls out. A node older than the network's **minimum version** stays off the peer network until it updates, and its peers refuse it — the closest thing to "forcing" an upgrade that a decentralised network allows. (See [Updates and versions](../guides/updates.md).)
* **Self-updating nodes.** Released nodes fetch newer releases, verify them against Unbrowse's signing key, and restart into them. The update path trusts a **signature**, not a server or a certificate authority: whoever answers for the package registry can at most withhold an update, never install one.

## If the chain is compromised

Honestly:

* **Settlement would be compromised** — ordering and payments are the chain's, and fetching a *new* route needs it to check a voucher.
* **Calls to routes a node already holds keep working** — they go straight to the site and never touch the chain.
* **The contracts can move** to another chain as a new deployment; identities carry over.

We say this plainly and don't call it solved. The chain sits under every node, run by its own validators (today, Arc), not by Unbrowse.

Related: [The node](../architecture/the-node.md) · [The settlement contracts](../architecture/the-settlement-contracts.md).
