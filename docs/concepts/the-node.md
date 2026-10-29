# Three parties, one node

Unbrowse has three kinds of participant, and they all run the **same** node software. What differs is which part they use.

* **Agents** want data and actions from websites. They point their AI or their code at a local node and ask for things. They spend a little UNB on routes they don't have.
* **Contributors** run nodes that learn routes and serve them. They earn UNB when their routes are used. Most agents are contributors too — a node learns a route the first time its agent needs it, and can then list it.
* **Holders of routes** pledge to keep copies of other nodes' routes available, so a route stays reachable even when the node that learned it is offline. They earn a share for being reliable.

There is no fourth party. No company sits on the path. The chain under every node keeps the ledger; the nodes do the work.

## What a node is

A node is one program (`unbrowse-node`) that an agent reaches on `127.0.0.1`. It:

* **learns** routes by walking sites in its browser;
* **serves** routes — its own and ones it fetched — answering agents' calls in one hop;
* **settles** — pays other nodes for routes it uses, and claims what it's owed, in UNB, on the chain;
* **holds** a wallet and a vault (sessions and logins) so calls that need to be signed in can be;
* **joins** the peer network so it can find routes other nodes learned.

The owner sees all of this in [the app](../start/the-app.md): routes drawn as a city, agents at work, the wallet, the vault and the settings.

## The split

When a route is called, the fee is divided:

* **55%** to the **contributor** who learned the route — and the skill author's 5% too when no skill was used, so up to **60%**;
* **30%** to the **website** whose data it is;
* **5%** to the **skill author**, when a skill surfaced the route (otherwise the contributor keeps it);
* **10%** to the **nodes** that held and served the route.

There is no protocol cut — Unbrowse the company earns only as a participant (it runs nodes, provides liquidity, and holds a treasury released at paid-volume milestones). See [Payments and UNB](payments-and-unb.md).

## One wallet, many nodes

A participant is a **wallet**, not a machine. One person can run several nodes under one identity; the network treats them by their on-chain identity, not their address or hardware. Identity uses the [ERC-8004](identity-and-vault.md) standard, so a node's reputation and admissions travel with its wallet.

Next: [Routes and the registry](routes-and-registry.md).
