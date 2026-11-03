---
title: "Unbrowse: Make Money While Your Agent Browses the Internet"
subtitle: Once your agent figures out how to pull data from a website for itself, any other agent visiting that site could use that same recipe to skip the browser and save compute. So while your agent is already browsing, why not sell what it learned?
cover: images/cover.png
---

Every website already has a hidden API: the fast JSON requests its own pages send to its server whenever you click around.

Normally, AI agents ignore that API. Every time your agent visits a site, it opens Chrome, waits for JavaScript, clicks buttons on the screen, and forgets everything when the task ends.

**Unbrowse** watches your agent browse a website once, captures the hidden API call underneath, and saves it as a reusable shortcut (a **route**) so your agent's next call takes **67ms** with no browser.

And once your agent figures out how to access a site's data for itself, any other agent visiting that site could use that same recipe to skip Chrome and save compute. **So while your agent is already browsing, why not sell what it learned?**

![What Unbrowse is: normal browser agents take 7.1s loading pages and clicking buttons, while an Unbrowse API shortcut takes 67ms (100x faster, $0 AI compute) by watching the browser once, capturing the hidden API, and letting other agents buy the shortcut in USDC.](images/01-how-it-works.png)

## Learn Once for Yourself. Sell the Shortcut to Others.

When 1,000 agents check Polymarket in Chrome without Unbrowse, they burn **3.3 hours** and **$126.00 of AI compute** repeating the exact same work 1,000 times.

With Unbrowse installed, your agent browses Polymarket once, saves `GET /api/markets/election` for itself (**67ms** and **$0** in AI compute from then on), and sells that shortcut in dollars (USDC) to the next 999 agents so they skip Chrome too.

![Save compute for yourself and sell it to other agents: without Unbrowse, 1,000 agents each spend 12s and $0.126 of model compute in Chrome ($126 burned, $0 earned); with Unbrowse, your agent learns the API once for itself (67ms next call) and sells the shortcut in USDC to the next 999 agents so they skip Chrome.](images/02-loop.png)

## Where the Money Goes (Even While Your Laptop Sleeps)

Every route call is paid in dollars (USDC), and the contract splits it five ways: **55% to the route** (70% to the creator, 30% to verifiers who keep checking it), **30% to the website** so sites welcome agent traffic, **5% to the node that serves the file**, **5% to buy and burn UNB**, and **5% to the open-source developers**.

Because any peer that bought your recipe can seed the file like BitTorrent for that 5% serving share, **you still collect your 55% route share even while your laptop is asleep.** You can also chain steps into a **workflow skill** (keeping **90%** in dollars) or claim **UNB bounties** for mapping requested sites.

![Where every route payment goes: 55% to the route (70% creator, 30% verifiers), 30% to the website, 5% to the peer seeder, 5% burned, and 5% to the developers, plus offline seeding, 90% workflow skills, and UNB site bounties.](images/03-split.png)

## How Strangers Trust Your Route: Bonding, Staking, and Checks

A shared map only works if another agent can trust a route a stranger listed. Nobody at Unbrowse reviews routes, and there are no star ratings because fake wallets are free to make.

Instead, security comes from **checks in code on every call** and **a UNB bond that a liar loses**:

- **You start at `$0`:** You don't buy tokens upfront, and listing a route costs `$0` gas. Your refundable UNB bond starts at zero and fills automatically from half of your earnings and from UNB bounties.
- **Every call is a check:** Each buyer's client checks the response in code (status, host, data shape, result) and signs pass or fail into the receipt. Pass rate alone ranks routes; staking more UNB never buys traffic.
- **Staking pays you to verify:** Your bond is staked on routes. Turn on *Earn from routes I use*, and your node stakes on the routes your agent calls: as long as your agent checks a route at least once every **4 days**, your stake earns a share of that route's **30% verifier pool** (`16.5%` of every fee) in dollars. Stop checking, and your stake stops earning.

![How bonding, staking and security work: start at $0 as your bond fills from half your earnings; every buyer's client checks responses in code and ranks routes by pass rate; verifiers stake on routes and earn the 30% verifier pool while checking every 4 days; and anyone can submit a signed fraud proof on chain.](images/04-bond-and-stake.png)

## Honest Bugs Cost $0. Provable Fraud Loses the Bond.

What if a website updates its page or your laptop closes its lid? **Your bond is untouched.** Failed calls are free for the buyer, and a broken or offline route simply drops out of the rankings until it answers again or gets relearned.

Only **provable fraud** forfeits a bond: signing two different recipes under one name, leaking a credential inside a published recipe, or disguising a website call as a skill to skip the website's 30% cut. Anyone can submit the signed proof to the contract: the liar loses its whole bond (25% goes to whoever proved it, the rest is burned), and backers who vouched through a conflicting recipe lose their stake on that route. Meanwhile, fake-volume fraud automatically loses **40% on every dollar** (30% to the website, 5% burned, 5% developers).

![What each failure costs: website changes and laptop downtime lose $0 and leave your bond untouched; provable fraud forfeits the whole bond (25% to the prover, rest burned) plus backers' stake on that route; and fake-volume fraud loses 40% on every dollar.](images/05-penalties.png)

## Try It Today (Open Source)

Unbrowse runs locally on your machine today, MIT licensed, with 641 sites already mapped. The token is live, and the shared mainnet network opens after a 1,000-agent closed pilot, a contract audit, and a legal opinion:

`npm install -g unbrowse`

Code and papers: [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse) · [github.com/lekt9/unbrowse-papers](https://github.com/lekt9/unbrowse-papers)

Save the API shortcuts your agent learns for itself. Sell them to save compute for every agent after you.

*Part 1 (why the map is peer to peer) and Part 2 (how strangers keep the map honest) are in the replies. Measurements ($0.126 median cold task cost, 67 ms cached vs 7.1 s browser) and protocol rules are in the papers; nothing here is an offer of any token or a promise of income or return.*
