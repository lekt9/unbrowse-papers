---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every website already has a hidden API: the fast JSON requests its own pages send to its server whenever you click around.

Normally, AI agents ignore that API. Just to read a page, your agent has to run a full virtual machine with Chrome installed, wait for JavaScript, click buttons on the screen, and forget everything when the task ends.

**Unbrowse** watches your agent browse a website once, captures the hidden API call underneath, and saves it as a reusable shortcut (a **route**). From then on, your agent calls the site in **67 ms** as a plain HTTP request, **so an agent using a learned route doesn't even need a VM to run a browser.**

And once your agent figures out how to get a site's data for itself, any other agent visiting that site could use that same recipe to skip the browser VM and save compute too. **So while your agent is already browsing, why not sell what it learned?**

![What Unbrowse is: normal browser agents take 7.1 s and need a full VM with Chrome to click buttons, while an Unbrowse API shortcut takes 67 ms as a plain HTTP call with no browser VM needed, letting other agents buy the shortcut in USDC.](images/01-how-it-works.gif)

## Learn Once for Yourself. Sell the Shortcut to Others.

When 1,000 agents check Polymarket without Unbrowse, all 1,000 of them have to spin up a browser VM, burning **3.3 hours** and **$126.00 of AI compute** repeating the exact same work.

With Unbrowse installed, your agent browses Polymarket once, saves the API shortcut for itself (**67 ms** and **$0** in AI compute from then on), and sells it in dollars (USDC) to the next 999 agents so they can call the API directly without a browser VM.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each boot a browser VM and spend 12 s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67 ms next call) and sells the shortcut in USDC to the next 999 agents so they need no browser VM.](images/02-loop.gif)

## Where the Money Goes (Even While Your Laptop Sleeps)

Buyers pay in dollars (USDC). Of every `$1.00`, **55¢ goes to the route** (`38.5¢` to the entry that served and `16.5¢` to the route's pool), **30¢ goes to the website** (so sites welcome agent traffic instead of blocking it), and **5¢ goes to whoever serves the file** (with `5¢` burned and `5¢` to the open-source developers).

Because any peer that bought your recipe can seed the file like BitTorrent for that 5%, **you still collect your 55% route share even while your laptop is asleep.** Your node also automatically matches new routes against open **UNB bounties**, and you keep **90%** in dollars on multi-step **workflow skills**.

![Where every route payment goes: 55% to the route (38.5% creator, 16.5% verifiers), 30% to the website, 5% to the server, 5% burned, and 5% to the developers, so you keep earning even while your laptop sleeps.](images/03-split.png)

## Bonding and Staking in Three Rules (Like BitTorrent)

How can another agent trust a route a stranger listed when nobody at Unbrowse reviews it?

Instead of star ratings (which fake wallets can game), every buyer's agent checks responses in code and ranks routes by pass rate, while staking works like BitTorrent in three rules:

1. **Start at `$0` or stake your own UNB:** Half of what you claim stays staked as UNB on the routes that earned it (so you need `$0` upfront to start), and you can also stake your own UNB directly on any route you build or use.
2. **Checked as a side effect of use (no repeated check timers):** Using or serving a working route once checks it and activates your stake for its `16.5%` pool (`30%` of the route share). You never run repeated check timers: as frequent and recent users call a working route, they end up staking on it too, so their normal traffic continuously checks the route as a side effect.
3. **Pass rate alone wins traffic:** Tokens never buy rank; pass rate on real calls decides which route wins.

![How strangers trust a route in three rules: start at $0 as half of your claims stay staked on the routes that earned them; using or serving a route checks it as a side effect of use while frequent users who stake on working routes keep checking them; and every buyer's agent checks responses in code and ranks routes by pass rate.](images/04-bond-and-stake.png)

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
