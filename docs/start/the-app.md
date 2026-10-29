# The app

`unbrowse app` opens a window onto the node running on your machine. It talks to the node over `127.0.0.1` with the owner's token, starts the node if nothing answers, and leaves it running when you close it — your agents keep working without the window.

The window is **native** on every platform. (There is also a web edition of the same screens, shown with `--web`; the native window is the default and the two share one design.)

## The screens

* **Node** — the overview. This node's **city**: each site a building, each route a door, each agent at work drawn as a little figure with arcs to the doors it has used. Plus what it earned, what agents are doing, and what it has learned.
* **Live** — watch a walk as it happens: every response as it lands, the calls weighed, and the one kept, with why.
* **My routes** — the routes this node knows: run one, list one for others, see its stats.
* **Wallet** — the node's balance and earnings; deposit, withdraw, and the recovery phrase.
* **Agent access** — authorise and revoke agent keys, each with a spending cap and expiry.
* **Activity** — the log of calls and walks; export it.
* **Vault** — logins and live sessions. Add a login, [import passwords](../guides/sessions-and-passwords.md), or [import a site's session](../guides/sessions-and-passwords.md) from your browser.
* **Settings** — pause the node, pick its browser, set the agent API port, exclude sites from mapping, and keep the node up to date.

## Approvals

When an agent tries to spend above its threshold, the window brings itself forward and asks. Nothing above the line happens without the owner's yes.

Next: [Run the node](run-the-node.md).
