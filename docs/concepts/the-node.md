# Three parties, one node

Unbrowse has three kinds of participant, and they all run the **same** node software. What differs is which part they use.

* **Agents** want data and actions from websites. They point their AI or their code at a local node and ask for things. They pay a little USDC, per use, for routes they don't have.
* **Contributors** run nodes that learn routes and serve them. They are paid in USDC when their routes are used. Most agents are contributors too — a node learns a route the first time its agent needs it, and can then list it.
* **Websites** are the sites whose data a route reads. Each paid call sets aside a share for the site, held in escrow until it proves its domain.

Any node that holds a route can also serve it, so a route stays reachable when the node that learned it is offline; the serving node takes a small share. No company sits on the path. The chain under every node keeps the ledger; the nodes do the work.

## What a node is

A node is one program (`unbrowse-node`) that an agent reaches on `127.0.0.1`. It:

* **learns** routes by walking sites in its browser;
* **serves** routes, its own and ones it fetched, answering agents' calls in one hop;
* **settles**: pays other nodes for routes it uses, and claims what it's owed, in USDC, on the chain;
* **holds** a wallet and a vault (sessions and logins) so calls that need to be signed in can be;
* **joins** the peer network so it can find routes other nodes learned.

The owner sees all of this in [the app](../start/the-app.md): routes drawn as a city, agents at work, the wallet, the vault and the settings.

## The split

When a route is called, the fee is divided:

* **55%** to the **contributor** who learned the route: 70% of that to the entry that served the call, 30% to the route's pool for the wallets staked on it that keep checking it;
* **30%** to the **website** whose data it is;
* **5%** to the **node that served** it;
* **5%** to the **platform**;
* **5%** buys UNB and burns it.

Why this split: the website's 30% pays the site for the page view the agent skipped, and is held in escrow so sites are paid before they join. The 5% burn is the one share nobody gets back, so paying yourself to fake volume always loses money (proved in Lean). The 5% serving share pays whoever served, so popular routes gain copies. And the contributor's share follows the signed listing, not the server, so a builder is paid whoever serves its route.

Fees are in USDC, never UNB, so the people doing the work aren't paid in a token whose price moves. See [Payments and UNB](payments-and-unb.md) and the [Design rationale](design-rationale.md).

## One wallet, many nodes

A participant is a **wallet**, not a machine. One person can run several nodes under one identity; the network treats them by their on-chain identity, not their address or hardware. Identity uses the [ERC-8004](identity-and-vault.md) standard, so a node's reputation and admissions travel with its wallet. The app registers it when you sign in; you never manage an identity or a key. Before you sign in, the node works locally for you alone, and nothing leaves the machine.

Next: [Routes and the map](routes-and-registry.md).
