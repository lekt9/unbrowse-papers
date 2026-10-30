# Routes and the map

## A route

A route is the saved result of a walk: everything needed to make a site's own internal call again, without a browser.

* a **method** and a **URL template**, with your inputs as holes (`/search?q={q}`, `/item/{id}`);
* the **headers and body shape** the site expects;
* the small chain of **setup calls** the winning call depends on (the one that set a cookie, the one that minted a token);
* which parts are **inputs** (your search word) and which are **constants**.

A route is just data. It can be kept on one node, or **listed** so other nodes can fetch and use it. Nodes **share routes by default**: a learned route is listed once it has passed on 3 different days or 5 times. An owner can opt out for every route, for a site or for one route, or opt in to list every route after its first passed run. Turning sharing off delists nothing; delisting is its own command. A listing is signed by the contributor's wallet, so its source is known, and carries the route's **content identifier**: a hash of its exact bytes. Many nodes can list the same route; each listing is an **entry**, and entries compete for its calls.

## Nobody hosts the map

The map lives on its users' machines, torrent-style. Any node that holds a route may serve it, and advertises itself in a distributed hash table (Kademlia), the way BitTorrent peers advertise the files they hold. The same table finds a site's listings: an agent almost always names the site it wants, so the site's name is the key. A seeker fetches the signed listings from two holders run by different identities and ranks them on its own machine. A node enters others' tables only at the position its on-chain registration fixed, so crowding one site's key with fake peers costs paid registrations.

The chain records who listed, served and paid. It does not store the routes.

## Where the route bytes live

The **bytes** live with the nodes that hold them. The caller checks each route against the hash in the signed listing, so a node that serves altered bytes is caught at once. A node that stops serving drops out of the ranking. If no node can serve a route, the agent falls back to the browser and learns it again: the network degrades to "slow," never to "broken."

## Fetching a route someone else learned

1. Your node looks up the site's listings in the hash table (**free**) and ranks them.
2. It fetches the route from nodes that hold it and checks it against the listing's hash.
3. It pays a little USDC, **only if the use passes**. A use that fails is free, within a cap against false failures (see [Payments and UNB](payments-and-unb.md)), and the entry is rated down.

You never need to know the contributor personally, or trust them: you check the answer, pay on success, and rate honestly. (See [Search and ranking](search-and-ranking.md).)

Related: [How it works](how-it-works.md) · [The settlement contracts](../architecture/the-settlement-contracts.md).
