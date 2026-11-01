# What you need to know

This page covers what Unbrowse costs, who pays what, how long things take, what you risk and what you share. Read it before you sign in.

## The journey

You take each step only when you want to. Blue boxes are where your money moves; the others are free.

```mermaid
flowchart LR
  A[Install] --> B[Use it locally<br/>no account, nothing leaves your machine]
  B --> C[Sign in<br/>email, Google or your own wallet]
  C --> D[Add USDC on Arc]
  D --> E[Call other people's routes<br/>pay per fetch]
  C --> F[Your routes are listed<br/>and earn when others use them]
  F --> G[Earnings vest, 14 days]
  G --> H[Withdraw]
  E --> I[Optional: Earn from routes I use<br/>stake on routes you use]
  I --> H
  classDef money fill:#e3ebfa,stroke:#1d4fa8,color:#1d4fa8;
  class D,E,G,H,I money;
```

| Step | What you do | What it costs | Who pays the gas |
|---|---|---|---|
| Use it locally | Browse as usual; your node learns your routes and your agent calls them | Nothing | No transactions |
| Sign in | Email or Google (the app makes a wallet for you), or your own wallet | Nothing | You, once, a few cents of USDC when the app registers your identity; nothing to handle |
| Add USDC | Send USDC on Arc to your account | What you choose to add | You. On Arc, gas is paid in USDC, a fraction of a cent a write |
| Call a route | Your agent pays per fetch, without asking, up to your cap | The route's price, set by its contributor and competed down; capped at $0.05 a fetch by default | Nobody per call; the route's owner claims in batches |
| Earn from your routes | Nothing to do: from sign-in, your routes are listed by default | Nothing up front | No gas: listings are signed off chain, the reserve posts their roots, and payers' claims show them |
| Earn from routes I use | Turn on the one switch, with a budget | Your stake is at risk if a route you checked turns out to be fraud | You, from your USDC |
| Withdraw | Ask for your deposit or vested earnings back | Nothing but gas | You |

## One asset, no free credit

Unbrowse gives no starting balance and no gas grant: everyone who pays for routes already holds USDC, which is also Arc's gas, and a grant would only add a sign-up step and a wait. Anyone who calls the network holds USDC on Arc to pay for routes, and Arc's gas is that same USDC, so you never need another token to use Unbrowse. Using it locally costs nothing and needs no account.

## Where a fee goes

Every passed fetch splits its price:

| Share | Goes to |
|---|---|
| 55% | The route: 70% of it to whoever learned it, 30% to the agents that verify it. On a route nobody verifies, the learner keeps all 55%. |
| 30% | The website the route calls, held for it until it claims, whether or not it has heard of Unbrowse |
| 5% | The node that served the recipe |
| 5% | Bought as UNB and burned |
| 5% | The platform that builds the open-source client and contracts |

## Failed calls

A call that fails is free while your failures stay within 25% of your paid calls. A new account can fail up to 5 calls for free before it has 20. Beyond that a failed call is paid like a passed one. Your node checks each response mechanically before marking it passed, and falls back to the next route, then the browser.

## How long things take

| What | How long |
|---|---|
| Getting your deposit back | 2 days after you ask |
| Earnings becoming withdrawable | 14 days after they're claimed |
| Getting your bond back after you stop listing | 30 days |
| Stake you take off a route being free to use again | 30 days |
| A verifier's stake staying active without a new check | 4 days |

The waits give the network time to catch fraud before the money that backed it leaves.

## The bond

Listing routes needs no UNB up front. Your bond fills from bounty rewards and half of your payouts swapped into UNB (or from UNB you add or have delegated to you), and you stake it on the routes you build or vouch for to earn a proportional share of their 30% verifier pools while you keep checking them. The bond comes back 30 days after you stop listing.

Two things to know:
- **Its value moves with UNB's price.** The bond is counted in UNB, not dollars.
- **Only fraud loses it.** Wrong data, downtime or a broken route never cost your bond; they cost you picks and verifier fees.

## What counts as fraud

Only three things, each provable from data anyone can check:
1. **Signing two different recipes for the same version.** Your node never does this on its own.
2. **Publishing a recipe that contains a credential,** such as a password or session token. Your node replaces anything from your logins with placeholders it fills at call time, and scans the exact bytes for secrets before it shares a recipe. A leak is proven with a zero-knowledge proof that never reveals the credential; the recipe is then taken down and the site is told to rotate it. A leak costs only the leaker's bond ([details](../operating/security.md#leaked-credentials)).
3. **Listing as a skill a recipe that calls a website.** A skill pays the website nothing, so this would keep the website's share. Your node lists a recipe that calls a site as a route. It costs only the author's bond.

A proven fraud costs the wallet that did it its whole bond: a quarter goes to whoever proved it, and the rest is burned. If you verify routes, your stake on a route can be taken only if you checked that exact recipe, and backers lose at most 10 times the fraudster's own bond, shared between them. A credential leak or a mislabelled skill costs only its author. If the fraud was an accident, a vote of long-standing wallets can release the backers' stake, but a vote can never convict anyone.

## What you share, and what stays private

- **Before you sign in, nothing.** Your routes stay on your machine.
- **After you sign in, your routes are listed by default.** The app shows you which ones before it shares the first, and you can keep any route private.
- **A listed route is a recipe:** how to call a site's API, with no credentials in it. Routes behind your logins never leave your node; your agent uses them for you.
- **Payments are public.** Anyone can see that your wallet paid for a route, but not who you are.
- **Copies spread.** Anyone who paid for a recipe can serve it, and Unbrowse can't stop someone sharing it off the network. Payment always follows the signed listing, so you're paid whoever serves the bytes.

## Your account and keys

Your account is your wallet: the one the app makes behind your email or Google sign-in, or one you bring. The app registers your Unbrowse identity and a capped spending key for your node when you sign in, and renews them for you. You never see or manage either. A stolen node can spend at most its cap: $5 a day unless you raise it.

Keep your sign-in safe, and if you use the app's wallet, export a backup of its key.

## Earning from routes you use

"Earn from routes I use" is the one switch. Turn it on with a budget and your node stakes it on the routes your agent already pays for, which earns part of those routes' fees. Every paid use is a check of that exact recipe. You can also let your agent pick routes to verify, spending at most $0.10 a day on checks. The risk is the fraud rule above: you answer for recipes you checked.

You can also delegate UNB to a verifier and share its route fees, after its commission, along with its risk. Holding UNB alone earns nothing.

## Websites

A website earns its 30% whether or not it joins. Its owner claims what has built up by proving the domain through DNS.

## What isn't live yet

UNB has launched on Arc. The paid network opens after a closed pilot, so today you can use Unbrowse locally and on the test network. The [design rationale](../concepts/design-rationale.md) explains why each rule is there, and [Payments and UNB](../concepts/payments-and-unb.md) has the full detail.
