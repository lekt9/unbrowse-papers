# Routes and the registry

## A route

A route is the saved result of a walk: everything needed to make a site's own internal call again, without a browser.

* a **method** and a **URL template**, with your inputs as holes (`/search?q={q}`, `/item/{id}`);
* the **headers and body shape** the site expects;
* the small chain of **setup calls** the winning call depends on (the one that set a cookie, the one that minted a token);
* which parts are **inputs** (your search word) and which are **constants**.

A route is just data. It is signed by the contributor's wallet, so its source is known. It can be kept on one node, or **listed** so other nodes can fetch and use it.

## The registry, on chain

What routes exist, and which nodes pledged to hold each one, is recorded **on chain** — not the routes themselves (they can be large and sometimes sensitive), just their identities and their holders. From that record, any node can compute which nodes hold a given route, the way a hash table computes a bucket, without knowing those nodes personally.

## Where the route bytes live

The registry says a route exists and who holds it; the **bytes** live with the nodes that pledged to hold it. Each route has **five holders**, and a fetcher needs any **three** to agree. A holder that doesn't serve is rated down and skipped, and the next-closest node takes its place. If no holder can serve a route, the agent falls back to the browser and learns it again — the network degrades to "slow," never to "broken."

## Fetching a route someone else learned

1. Your node looks up the route on chain (**free**).
2. It computes the holders and asks them for the encrypted route.
3. It pays a little UNB — **only if the route works**. A route that fails costs nothing, and gets rated down.

You never need to know the contributor personally, or trust them: you check the answer, pay on success, and rate honestly. (See [Search and ranking](search-and-ranking.md).)

Related: [How it works](how-it-works.md) · [The settlement contracts](../architecture/the-settlement-contracts.md).
