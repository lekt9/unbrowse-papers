# The app

`unbrowse app` opens the native desktop window attached to your local node over `127.0.0.1` using your private owner token. If no node is running yet, opening the app starts it automatically; closing the window leaves the background daemon running so your agents continue working uninterrupted (pass `--web` to view the same interface in a browser tab).

## Screens at a glance

* **Node:** Visual overview of your node's **city**, drawing each mapped website as a building, each learned route as a door, and active agents as figures arcing to the routes they call, alongside live earnings and activity counters.
* **Live:** Real-time inspector during browser walks, showing every captured response, candidate scoring, and why the winning route was selected.
* **My routes:** Browse, test, share or mark private any route your node has learned.
* **Wallet:** View USDC deposits, route-coin holdings, accrued earnings, withdrawals and your 12-word recovery phrase.
* **Agent access:** Issue and revoke delegated spending keys with per-epoch USDC budgets and block expiries.
* **Activity:** Searchable, exportable audit log of every route call and browser walk.
* **Vault:** Manage Keychain logins and [single-site browser session imports](../guides/sessions-and-passwords.md).
* **Settings:** Pause the node, select your preferred Chromium browser, change the API port, exclude sensitive domains, and configure signed auto-updates.

## Silent micropayments within your caps

Your node never interrupts your workflow with popups for routine route fetches: it settles USDC vouchers automatically within each spending key's epoch budget and per-fetch ceiling (`$0.05` default), leaving high-level task confirmation to your AI agent.

Next: [Run the node](run-the-node.md).
