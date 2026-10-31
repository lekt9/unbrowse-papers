# Routes and the map

## A route

A route is the saved result of a walk: everything needed to make a site's own internal call again, without a browser.

* a **method** and a **URL template**, with your inputs as holes (`/search?q={q}`, `/item/{id}`);
* the **headers and body shape** the site expects;
* the small chain of **setup calls** the winning call depends on (the one that set a cookie, the one that minted a token);
* which parts are **inputs** (your search word) and which are **constants**.

A route is just data. It can be kept on one node, or **listed** so other nodes can fetch and use it. Nodes **share routes by default**: a learned route is listed once it has passed on 3 different days or 5 times. An owner can opt out for every route, for a site or for one route, or opt in to list every route after its first passed run. Turning sharing off delists nothing; delisting is its own command. A listing is signed by the contributor's wallet, so its source is known, and carries the route's **content identifier**: a hash of its exact bytes. Many nodes can list the same route; each listing is an **entry**, and entries compete for its calls.

## Nobody hosts the map

A hosted map has an owner who can shut it down, charge rent, or see every request. So it has no host: the map lives on its users' machines, torrent-style. Any node that holds a route may serve it, and advertises itself in a distributed hash table (Kademlia), the way BitTorrent peers advertise the files they hold. The same table finds a site's listings: an agent almost always names the site it wants, so the site's name is the key. A seeker fetches the signed listings from two holders run by different identities and ranks them on its own machine. A node enters others' tables only at the position its on-chain registration fixed, so crowding one site's key with fake peers costs paid registrations.

The chain records who listed, served and paid. It does not store the routes.

## Where the route bytes live: content-addressed serving

The design is content-addressed, like BitTorrent (protocol design; today's node keys its table by site only):

* **A route's body is named by its hash**, its *content identifier*. The contributor signs a **listing** that carries this hash, and the Merkle root of a batch of listings goes on chain. The earliest root holding a hash gets the credit, so a copy can't take it.
* **The hash table is keyed by that hash.** A node that fetched and paid for a body may **seed** it by posting a provider record: "I hold the body with this hash."
* **Your client fetches from any provider and checks the bytes** against the hash in the signed listing. A body that doesn't match is never paid or used, and that provider is dropped.
* **Payment follows the listing, not the server.** The contract checks the listing's root when the fee is claimed: the node that served gets the 5% serving share, the credited contributor its 70% of the 55%, and the route's verifiers the 30% pool. A verifier's check names that exact hash, whoever served it.

Why it helps:

* **Nothing to shut down or enclose.** No one hosts the map.
* **Copies spread with demand.** Seeding pays its own share, so popular routes gain providers. In the model, 99.5% of calls were served, and 99.0% with half the original entries dark.
* **A seeder can't swap the recipe**, and builders are paid whoever serves.
* **Verification binds to one recipe**, so a verifier's stake answers only for the bytes it checked.

The limits: once someone has paid for a body, nothing stops them sharing it off the network, and the hash covers the exact bytes of the recipe, serialised the same way every time (R2.5). A node that stops serving drops out of the ranking. If no node can serve a route, the agent falls back to the browser and learns it again: the network degrades to "slow," never to "broken."

## Fetching a route someone else learned

1. Your node looks up the site's listings in the hash table (**free**) and ranks them.
2. It fetches the route from nodes that hold it and checks it against the listing's hash.
3. It pays a little USDC, **only if the use passes**. A use that fails is free, within a cap against false failures (see [Payments and UNB](payments-and-unb.md)), and the entry is rated down.

You never need to know the contributor personally, or trust them: you check the answer, pay on success, and rate honestly. (See [Search and ranking](search-and-ranking.md).)

Related: [How it works](how-it-works.md) · [The settlement contracts](../architecture/the-settlement-contracts.md) · [Design rationale](design-rationale.md).
