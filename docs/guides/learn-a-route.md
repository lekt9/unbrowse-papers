# Learn a route while browsing

Every step you drive in the node's browser is recorded, and the node distils the walk into a route. You don't run a separate "learn" command — learning is a side effect of browsing through the node, as long as **Map while browsing** is on (Settings).

## Watch it learn

Open the app's **Live** screen while you browse. You'll see:

* every response as it lands, with its size and kind;
* the calls the node weighed as candidates for your goal;
* the one it **kept**, and the reasons it won.

That kept call, with its setup chain and your inputs marked, is the route.

## What makes a good route

* **Reach the thing directly.** A page that shows the result for a specific input teaches a route whose inputs are clear.
* **Do it once, cleanly.** Extra wandering adds noise the node has to discard. A short, direct walk distils best.
* **Let it settle.** The node waits for the page to finish; a call fired after everything has loaded is the one that answered.

## Healing

A route that later fails to replay is **healed**: the node walks the site again, re-learns the call, and updates the route. From your side nothing changes — you ask for the same thing, and it works again. If healing can't recover it, the call falls back to the browser for that run.

## Listing it

A route you learned is **listed** so other nodes can fetch and use it, and pay you the contributor's 55% of each call, in USDC: 70% of it as the entry that served the call, and the other 30% into the route's pool, which pays the wallets staked on that route that keep checking it. Serving other callers counts as checking, so stake on your own route earns from both. Your node does this by default once the route has passed on 3 different days or 5 times. You can list one sooner, or keep one unlisted, from **My routes** in the app; `share_routes` in [Node settings](../reference/node-settings.md) turns sharing off or lists every route after its first passed run. Turning sharing off delists nothing. Listing needs nothing up front: your wallet's one refundable UNB bond fills out of what your routes earn (see [Payments and UNB](../concepts/payments-and-unb.md)).

Related: [Unbrowse a site](unbrowse-a-site.md) · [Routes and the map](../concepts/routes-and-registry.md).
