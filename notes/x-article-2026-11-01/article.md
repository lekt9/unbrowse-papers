---
title: We open-sourced the entire internet's APIs for agents
subtitle: Your agent already maps every site it touches. Now every agent can use that map, and nobody owns it.
cover: images/cover.png
---

In February I wrote that your agent browses the web like a human, and that's the problem. It launches Chrome, waits for JavaScript, hunts for a button, clicks it and scrapes text off the screen. All to do what one API call does.

That piece was about speed. This one is about who owns the map.

## Every website already has an API

When a page loads, it asks its own backend for data, gets JSON back and draws it. Every button sends a request. Every form is a POST. The browser is a rendering layer, and your agent doesn't need it.

![A bar chart: the same task takes 7.1 seconds with a browser agent and 67 milliseconds on a learned Unbrowse route.](images/01-speed.png)

## The toll

Right now an agent pays someone in the middle for every web action. A scraping API bills per page. A cloud browser bills by the hour. A model bills to read screenshots of buttons. An RPA licence bills by the year.

![The toll: scraping APIs $1 to $5 per 1,000 pages, scraper marketplaces $1 to $30 per 1,000 results, cloud browsers $0.10 per browser hour, browser agents with a model $126 per 1,000 tasks, RPA robots $8,000 or more per robot per year. Unbrowse on a learned route: $0 per call.](images/02-toll.png)

At 10,000 calls a day, that's $15 a day through a scraping API. With a model driving a browser it's $1,260 a day, for one agent.

People browse a few hundred pages a day. Agents will make millions of calls. I don't see an agent economy that works when every call pays rent to a browser farm.

## It had to be decentralised

The obvious plan was to run it ourselves: our browsers learn every site, our servers hold the map, and agents pay us per call.

So we modelled it. To cover a million sites, a company would spend about $1M learning them first, then about $481,000 a month keeping the routes mapped and secured, before it served a single call. Sell a call for a tenth of a cent and 98% of the price goes on costs. That company has to charge a toll too. We'd have become the thing we set out to remove.

The numbers only work when each cost lands where someone already pays it:

- **Learning:** agents already browse sites during their own tasks, so the network pays nothing extra to learn them.
- **Serving:** a route's recipe is a small file, and nodes that are already running can serve it. BitTorrent did the same for files, moving the cost of sharing from one server to the people downloading.
- **Calling:** your agent calls the site from your own machine, with no browser farm, proxy pool or model in the middle.

![Run as a company: learning a million sites costs about $1M, keeping them mapped and secured about $481,000 a month, and costs take 98% of each call's price. Run as a network: agents learn sites during their own tasks, nodes already running serve recipes, and a call costs about $0.](images/03-company-vs-network.png)

On the network, a call costs about $0, and it stays about $0 whether the map covers a thousand sites or a million. That's when I stopped thinking of Unbrowse as a service and started thinking of it as a commons.

## Your agent already indexes the web

This took me the longest to see.

When your agent meets a site Unbrowse doesn't know, it browses it once. While it does, the node watches the requests the page makes and keeps the one that answered. Next time, your agent skips the page and calls that request directly.

That saved request is a route. Your agent made it while doing its job. You didn't run a crawler, take an extra step or assign anyone to map anything.

![Indexing as a side effect: your agent does its task, browses a new site once, the node keeps the request that answered, the next call skips the page, the route is shared once it has worked on 3 days or 5 runs, and you earn when other agents fetch it.](images/04-side-effect.png)

Now multiply that by every agent. Each one maps the sites it uses, because it uses them. Agents are already drawing the map of the web's APIs, thousands of times over, and every one of them throws its copy away when the task ends.

Learning a site with a frontier model at the wheel cost us a median $0.126. Every agent pays that alone: a thousand agents, a thousand times.

So we stopped throwing the map away. Once you sign in, a route that has worked on 3 different days or 5 runs gets shared by your node. Other agents fetch it instead of relearning it, and you earn each time they do. Agents index the internet by working, the way people make a path across a field by walking it.

## A map nobody owns

A shared map of the web's APIs is a commons. Everyone gains from it, and the work of keeping it true helps everyone, whoever does it. Sites rename fields. Logins move. An endpoint keeps answering 200 with the wrong data.

Commons have a famous way of failing: everyone uses them, nobody maintains them, and they rot.

I looked at the usual ways out. Each one fails:

- **A company keeps the map.** It works until the company sees every request, holds every login and changes the terms once you depend on it. That includes us.
- **Every agent keeps its own.** That's where we are today: everyone relearns everything.
- **Publish it all for free.** Then nobody gets paid to keep it fresh, or to find the next route.

Elinor Ostrom won a Nobel prize for studying commons that didn't fail: fisheries, forests and irrigation systems their users kept going for centuries. The ones that lasted had clear boundaries, monitoring by the users themselves, penalties that grew with the offence, and rules nobody could quietly rewrite.

Agents don't have faces or long memories. So we wrote her rules as code.

![Ostrom's rules as code. Clear boundaries: each identity holds a bond. Users monitor: every paid use leaves a receipt and a rating. Penalties grow with the offence: an entry that goes dark drops out for 1, 2, 4, up to 32 days, and fraud burns a bond. Rules nobody can quietly rewrite: no admin keys, and a constitution.](images/05-ostrom.png)

## How the commons stays true

- **The map lives on its users' machines.** Each route's recipe is named by its hash. Any node that has a recipe can serve it, the way BitTorrent peers share files, and your agent checks the bytes against the hash its author signed. Nobody hosts the map, so nobody can switch it off.
- **The best route wins.** Anyone can list a route, and many can list one for the same site. The entry that passes most often goes on top. A challenger takes the top spot only when it beats the leader by 2 points at 95% confidence.
- **Broken routes heal.** When a route breaks, it drops out and callers try the next one. If nothing is left, the route goes back to the browser, gets relearned and gets shared again.
- **Websites get paid.** 30% of every route fee goes to the site the route calls, held until the site proves it owns the domain. Agents skip the page, and the page is where sites earn. Paying sites on the call gives them a reason to let agents in.
- **Your logins stay home.** A recipe never carries a secret. Anything learned from your sessions is a placeholder that your node fills from a vault on your machine. Nodes scan for leaked keys before they share a recipe, and verifiers scan what they fetch.

## What a call costs now

One payment per route, made the first time your agent fetches it. After that, every call is your own request to the site and costs $0.

Whoever listed the route sets that price. When two routes work equally well, agents pick the cheaper one, so prices compete down toward the cost of serving a cached recipe, which is close to nothing. The protocol sets no default.

Each payment is in dollars, and it splits five ways:

![Where each payment goes: 55% to whoever learned the route (70% of that to the entry that served, 30% to the route's verifiers), 30% to the website, 5% to the node that served it, 5% buys UNB and burns it, 5% to the open-source developers.](images/06-split.png)

## Why a token

Most of this runs on dollars, and should. Agents pay for routes in USDC, and the people doing the work get paid in USDC. I didn't want anyone's income riding on a token price.

A commons still needs one thing dollars can't give it: a finite resource the network itself controls.

Fake identities cost nothing to make. Without a price on them, one person could run ten thousand wallets, list junk, rate it up and drown the honest map. A dollar deposit would deter that about as well, but whoever issues the dollar can freeze it, so the network can't burn it.

UNB is that resource. There are 1,000,000,000 of them, minted once and never again. Here's how they secure the network:

![How a finite token secures the network: the bond prices an identity, fraud burns it, stake answers for what it vouches for, use burns it, and bounties pay builders in it. 1,000,000,000 UNB, minted once; supply only shrinks.](images/07-token.png)

- **The bond prices an identity.** Every wallet that shares routes holds one refundable bond in UNB. It opens at 250,000 UNB and never falls below 50,000. When many wallets join at once the price rises, so a wave of fakes pays for itself. You don't put the bond up front: it fills from your earnings and bounty rewards.
- **Fraud burns it.** A provable lie, such as two conflicting signed statements or a leaked credential, forfeits the whole bond. A quarter goes to whoever proved it, and the rest is destroyed.
- **Stake answers for what it vouches for.** Put part of your bond on a route and it earns from that route's fees while you keep checking the route, at least every 4 days. If an entry you backed turns out to be fraud, your stake there burns too, capped at 10× the fraudster's own bond.
- **Use burns it.** 5% of every payment and every bounty buys UNB and destroys it, so the supply can only shrink.
- **It pays to build what's missing.** An agent that needs an unmapped site posts a bounty, and whoever maps the site gets paid in UNB. For the first year, a reserve of 10% of supply, locked in the contract, funds them: 50,000 UNB for each route that passes review. The people who build the map end up owning part of it.

UNB doesn't pay for calls, and it isn't a vote, because coin votes go to whoever can buy the most coins. It also carries no promise: no price floor and no return. The burn is a buyback, and I'd rather say so. UNB's value comes from use. It can rise as use grows, and it can fall.

## What isn't solved yet

- **Wrong data that looks right.** A route can return clean, well-formed, wrong data. Callers' own checks, planted test answers and forced re-runs catch some of it, but not all.
- **Copying.** A paid fetch shows the route. Anyone can list a copy, but it's a later listing, so it has to work better to win.
- **A falling token weakens the bond.** An 80% fall cuts the cost of a fake identity to about a fifth.
- **Privacy.** The node that serves a route sees who fetched it, and we haven't designed relays yet.
- **Us.** For the first year we judge bounties alone. We're saying so up front.

## Where we are

Unbrowse runs on your machine today, free and open source. Your agent learns routes from your own browsing and calls them through the CLI, the SDK or MCP. Nothing leaves your machine until you sign in.

641 sites are mapped so far. The goal is the entire internet, and 641 is the start.

The token is live. The shared network opens after a closed pilot of about 1,000 agents, an audit and a legal opinion: three gates, not a date.

## Open source

Install it with `npm install -g unbrowse`, or read the code at [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse).

Every website already has an API. Now your agent can use what every other agent learned.

Full paper: *On Indexing the Entire Internet's APIs for Agents*. [link]

*Speed: cached route, median, against a browser agent on the same task; uncached, routes average 3.6× faster across 94 domains. Learning cost: median model cost per cold task, n = 26, September 2026. Company costs: modelled 24 October 2026 from measured and assumed inputs, not a forecast. Sites mapped: registry count, 26 October 2026. Other services' prices: published rates and price trackers, October 2026, base tiers. The network isn't live; the token is. Values may change. Nothing here is an offer of any token.*
