---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every website already has a hidden API: the fast JSON requests its own pages send to its server whenever you click around.

Normally, AI agents ignore that API. Just to read a page, your agent has to run a full virtual machine with Chrome installed, wait for JavaScript, click buttons on the screen, and forget everything when the task ends.

**Unbrowse** watches your agent browse a website once, captures the hidden API call underneath, and saves it as a reusable shortcut (a **route**). From then on, your agent calls the site in **67ms** as a plain HTTP request, **so an agent using a learned route doesn't even need a VM to run a browser.**

And once your agent figures out how to get a site's data for itself, any other agent visiting that site could use that same recipe to skip the browser VM and save compute too. **So while your agent is already browsing, why not sell what it learned?**

![What Unbrowse is: normal browser agents take 7.1s and need a full VM with Chrome to click buttons, while an Unbrowse API shortcut takes 67ms as a plain HTTP call with no browser VM needed, letting other agents buy the shortcut in USDC.](images/01-how-it-works.png)

## Learn Once for Yourself. Sell the Shortcut to Others.

When 1,000 agents check Polymarket without Unbrowse, all 1,000 of them have to spin up a browser VM, burning **3.3 hours** and **$126.00 of AI compute** repeating the exact same work.

With Unbrowse installed, your agent browses Polymarket once, saves the API shortcut for itself (**67ms** and **$0** in AI compute from then on), and sells it in dollars (USDC) to the next 999 agents so they can call the API directly without a browser VM.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each boot a browser VM and spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call) and sells the shortcut in USDC to the next 999 agents so they need no browser VM.](images/02-loop.png)

## How the Network Runs (Live Animation)

Here is the whole loop in motion, from one browse on your machine to peer seeding, 5-way dollar settlement, and your $0-start UNB bond:

![How the Unbrowse network runs: 1. Browse once and capture the hidden API (67 ms, no browser VM); 2. Peer seeders serve the recipe while your laptop sleeps so buyers call with no VM; 3. Every passed call splits USDC 5 ways; 4. Half of payouts fill your $0-start UNB bond while verifiers check every 4 days.](images/network-how-it-works.gif)

## Where the Money Goes (Even While Your Laptop Sleeps)

Buyers pay in dollars (USDC). **55% goes to the route**, **30% goes to the website** (so sites welcome agent traffic instead of blocking it), and **5% goes to whoever serves the file**.

Because any peer that bought your recipe can serve the file like BitTorrent for that 5%, **you still collect your 55% route share even while your laptop is asleep.** You can also chain steps into a **workflow skill** (keeping **90%** in dollars) or claim **UNB bounties** for mapping requested sites.

![Where every route payment goes: 55% to the route (70% creator, 30% verifiers), 30% to the website, 5% to the server, 5% burned, and 5% to the developers, so you keep earning even while your laptop sleeps.](images/03-split.png)

## How Strangers Trust Your Route: Bonding, Staking, and Checks

How can another agent trust a route a stranger listed when nobody at Unbrowse reviews it?

Instead of star ratings (which fake wallets can game), trust comes from **code checks on every call** and **a UNB bond you earn as you go**:

- **Start at `$0`:** You don't buy tokens upfront. Half of what you earn automatically builds your refundable UNB bond.
- **Checked in code:** Each buyer's agent checks that the response worked and signs pass or fail. Pass rate ranks routes; tokens never buy rank.
- **Paid to keep checking:** Your bond is staked on routes. Turn on *Earn from routes I use*, and your agent's normal calls verify that routes still work and earn a share of their **30% verifier pool** in dollars.

![How strangers trust a route: start at $0 as your bond fills from half your earnings; every buyer's agent checks responses in code and ranks routes by pass rate; verifiers stake on routes and earn 30% of the route share while checking every 4 days; and lying forfeits the bond.](images/04-bond-and-stake.png)

## Honest Bugs Cost $0. Fraud Loses the Bond.

If a website changes its layout or your laptop closes its lid, **you lose $0.** Failed calls are free for the buyer, and your route simply pauses until Unbrowse relearns it.

You only lose your bond for **provable fraud**: signing two conflicting files, leaking a password in a recipe, or hiding a website call to skip the website's 30% cut. And **fake-volume fraud** automatically loses **40% on every dollar** (30% to the website, 5% burned, 5% developers).

![Mistakes vs fraud: website changes and laptop downtime lose $0 and leave your bond safe; provable fraud burns the bond (25% to the prover); and fake-volume fraud loses 40% on every dollar.](images/05-penalties.png)

## Try It Today (Open Source)

Unbrowse runs locally on your machine today, MIT licensed, with 641 sites already mapped. The token is live, and the shared mainnet network opens after our 1,000-agent pilot, contract audit, and legal opinion:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API shortcuts your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Measurements ($0.126 median cold task cost, 67 ms cached vs 7.1 s browser) and protocol rules are in the papers; nothing here is an offer of any token or a promise of income or return.*
