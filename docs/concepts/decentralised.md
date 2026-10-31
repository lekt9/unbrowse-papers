# Decentralised by design

The peer-to-peer network is protocol design, still being built; it isn't fully decentralised today. By design, Unbrowse has no central server on the path. Nodes find each other and pay each other directly; a public chain under every node keeps the ledger. This page describes how that holds together — and where it doesn't, stated plainly.

## Finding each other

A company in the middle could see every request, hold users' logins and change the terms once others depend on it. So nodes find each other themselves. 
Nodes join a **peer network** — a Kademlia distributed hash table **keyed by site**. To find a route for a site, a node looks up the site's key and asks the nodes that advertise it, preferring answers from two different identities. New peers are discovered through the ones already known; there is no directory server.

## Serving the bytes

A route's body is named by its hash. Any node that paid for a body may seed it under that hash, the caller checks the bytes against the contributor's signed listing, and the contract pays by the listing, not by who served, so copies can spread with demand without anyone swapping a recipe or taking a builder's pay (protocol design; see [Routes and the map](routes-and-registry.md#where-the-route-bytes-live-content-addressed-serving)).

## Who's allowed in

Open peer networks have a classic problem: a malicious client can flood peers or poison the table. Unbrowse admits peers by **on-chain identity** (ERC-8004), not by raw address, so a peer is a known wallet with a reputation, and misbehaviour is attributable and rate-limited. A peer that can't be admitted, or that's too old a version to speak the current protocol, is refused.

## Peers that don't all update

Nobody can force every peer to run the same version, so the protocol puts each rule where it holds anyway:

* **Rules that move money live in the settlement contract**, which every peer shares and nobody can change. A modified client can't pay itself more than the contract allows.
* **Picks live in the client**, where each peer gains by following them: picking the entry that works is in the caller's own interest. No client rule reads stake, so a peer on an old client picks as well as a new one.

This is an argument, not a measurement: mixed-version networks haven't been simulated.

## Changing a decentralised network

A network nobody controls still has to evolve. Two mechanisms let it:

* **Versioned protocols.** Peers tell each other their release; the protocol identifiers carry versions, so old and new nodes can run side by side while a change rolls out. A node older than the network's **minimum version** stays off the peer network until it updates, and its peers refuse it — the closest thing to "forcing" an upgrade that a decentralised network allows. (See [Updates and versions](../guides/updates.md).)
* **Self-updating nodes.** Released nodes fetch newer releases, verify them against Unbrowse's signing key, and restart into them. The update path trusts a **signature**, not a server or a certificate authority: whoever answers for the package registry can at most withhold an update, never install one.

## Core infrastructure

The network runs no infrastructure on the call path: calls, route bodies, listings and payments go node to node and to the chain. Unbrowse runs **core infrastructure** beside it:

* **The sponsor, for a new owner's start.** A new node holds no gas, and only an off-chain check can stop one person signing up many times, so this part can't live in a contract. A new owner signs in with Privy. The sponsor then pays the gas of the node's own Unbrowse writes (its identity, listing roots, fee, claims) in USDC, within a budget per sign-up. It grants no fee credit. It never moves the owner's money in or out. A node that pays its own gas never touches it.
* **Usage telemetry.** A release node reports how it is used, says so when it starts, and turns off with `unbrowse-node telemetry off`.
* **The release channel.** Signed releases the node updates from (below).

None of it can move a balance or change a route.

## If the chain is compromised

Honestly:

* **Settlement would be compromised** — ordering and payments are the chain's, and fetching a *new* route needs it to check a voucher.
* **Calls to routes a node already holds keep working** — they go straight to the site and never touch the chain.
* **The contracts can move** to another chain as a new deployment; identities carry over.

We say this plainly and don't call it solved. The chain sits under every node, run by its own validators, not by Unbrowse.

Related: [The node](../architecture/the-node.md) · [The settlement contracts](../architecture/the-settlement-contracts.md) · [Design rationale](design-rationale.md).
