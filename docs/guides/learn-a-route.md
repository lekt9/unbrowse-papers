# Learn a route while browsing

Every step you drive in the node's browser is recorded, and the node distils the walk into a route. You don't run a separate "learn" command: learning happens automatically while browsing through the node whenever **Map while browsing** is on in Settings.

## Watch it learn

Open the app's **Live** screen while you browse to watch the pipeline in real time:

* every response as it arrives, with its size and content type;
* the candidate calls the node evaluated against your goal;
* the winning request it **kept**, and why it beat the others.

That kept request, together with its setup chain and extracted input holes, becomes your saved route.

## What makes a clean route

* **Navigate straight to the target view.** Opening a page that already shows results for a concrete query teaches clear input parameters.
* **Keep the walk direct.** Extra clicks and unrelated tabs add background traffic the learner has to filter out.
* **Let the page finish loading.** Waiting for asynchronous requests to settle ensures the data-bearing JSON call is captured completely.

## Relearning when a site changes

Published route versions never mutate in place. When a website changes its backend and a cached route stops passing, your node falls back to its browser, walks the updated page, learns a fresh route entry, and uses the new version automatically. From your agent's perspective nothing changes: you ask for the same goal and get JSON back.

## Sharing and earning on the network

Once your node is on the peer network, proven routes list automatically after passing across 3 distinct days or 5 runs (adjustable via **My routes** or `share_routes` in [Node settings](../reference/node-settings.md); turning future sharing off leaves existing listings untouched). Listing requires $0 upfront and zero gas. Each listed route body can launch its own fixed-supply coin via its credited lister's opening UNB purchase (1% of wallet UNB by default once credited, configurable down to 0; bounties never launch a coin), and **65%** of every passed fetch fee goes to that coin: verified prior stakers earn USDC, and the rest buys and stakes the coin for the caller (until a coin launches, you receive the 65% directly as credited lister; see [Payments and UNB](../concepts/payments-and-unb.md)).

Related: [Unbrowse a site](unbrowse-a-site.md) · [Routes and the map](../concepts/routes-and-registry.md).
