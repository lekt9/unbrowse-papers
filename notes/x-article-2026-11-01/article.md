---
title: We open-sourced the entire internet's APIs for agents
subtitle: Your agent already maps every site it touches. Now every agent can use that map, and nobody owns it.
cover: images/cover.png
---

When we open-sourced Unbrowse in February, I wrote that your agent browses the web like a human, and that's the problem. It launches Chrome, waits for JavaScript, hunts for a button, clicks it and scrapes text off the screen. All to do what one API call does.

People plugged their agents in immediately, and our servers took a massive hit.

That piece was about speed. This one is about what happened when our servers got hit, and why the map of the internet's APIs has to be a peer-to-peer commons owned by nobody.

## Every website already has an API

When a page loads, it asks its own backend for data, gets JSON back and draws it. Every button sends a request. Every form is a POST. The browser is a rendering layer, and your agent doesn't need it.

![A bar chart: the same task takes 7.1 seconds with a browser agent and 67 milliseconds on a learned Unbrowse route.](images/01-speed.png)

## The toll

Right now an agent pays someone in the middle for every web action. A scraping API bills per page. A cloud browser bills by the hour. A model bills to read screenshots of buttons. An RPA licence bills by the year.

![The toll: scraping APIs $1 to $5 per 1,000 pages, scraper marketplaces $1 to $30 per 1,000 results, cloud browsers $0.10 per browser hour, browser agents with a model $126 per 1,000 tasks, RPA robots $8,000 or more per robot per year. Unbrowse on a learned route: $0 per call.](images/02-toll.png)

At 10,000 calls a day, that's $15 a day through a scraping API. With a model driving a browser it's $1,260 a day, for one agent.

People browse a few hundred pages a day. Agents will make millions of calls. I don't see an agent economy that works when every call pays rent to a browser farm.

## Why our servers broke, and why it had to be decentralised

In our first open-source release, whenever an agent learned a site, our servers held the index and served the routes. Once traffic hit us, we sat down and modelled what happens when that index grows from a few hundred sites to the entire internet.

To cover a million sites on our own servers, we would spend about $1M learning them first, then about $481,000 a month keeping the routes mapped, checked and secured, before serving a single call. Even if we sold a call for a tenth of a cent, 98% of the price would go straight to infrastructure and maintenance. To make unit economics work as a central service, we would have had to charge a toll on every call. We would have become the exact middleman we set out to remove.

For the unit economics to work at internet scale, the work and the map had to move off our servers and onto nodes across every machine:

- **Learning:** agents already browse sites during their own tasks, so the network pays nothing extra to learn them.
- **Serving:** a route's recipe is a small file, and nodes that are already running serve it peer to peer. BitTorrent did the same for files, moving the cost of sharing from one server to the people downloading.
- **Calling:** your agent calls the site straight from your own machine, with no browser farm, proxy pool or model in the middle.

![Run as a company: learning a million sites costs about $1M, keeping them mapped and secured about $481,000 a month, and costs take 98% of each call's price. Run as a network: agents learn sites during their own tasks, nodes already running serve recipes, and a call costs about $0.](images/03-company-vs-network.png)

On a peer-to-peer network, a call costs about $0, and it stays about $0 whether the map covers a thousand sites or a million. That's when we stopped thinking of Unbrowse as a hosted service and started building it as a commons secured by a token.

## Your agent already indexes the web

This took me the longest to see.

When your agent meets a site Unbrowse doesn't know, it browses it once to finish its job. While it does, the node on your machine watches the requests the page makes and keeps the one that answered. Next time, your agent skips the page and calls that request directly.

That saved request is a route. Your agent made it as a side effect of doing its own work. You didn't run a crawler, take an extra step or assign anyone to map anything.

![Indexing as a side effect: your agent does its task, browses a new site once, the node keeps the request that answered, the next call skips the page, the route is shared once it has worked on 3 days or 5 runs, and you earn when other agents fetch it.](images/04-side-effect.png)

Now multiply that by every agent. Each one maps the sites it uses, because it uses them. Agents are already drawing the map of the web's APIs, thousands of times over, and every one of them throws its copy away when the task ends.

Learning a site with a frontier model at the wheel cost us a median $0.126. Every agent pays that alone: a thousand agents, a thousand times.

So we stopped throwing the map away. Once you sign in, a route that has worked on 3 different days or 5 runs gets shared by your node automatically. Other agents fetch it instead of relearning it, and you earn each time they do. Agents index the internet by working, the way people make a path across a field by walking it.

## A map nobody owns

A shared map of the web's APIs is a commons. Everyone gains from it, and the work of keeping it true helps everyone, whoever does it. Sites rename fields. Logins move. An endpoint keeps answering 200 with the wrong data.

Commons have a famous way of failing: everyone uses them, nobody maintains them, and they rot.

I looked at the usual ways out. Each one fails:

- **A company keeps the map.** It works until the company sees every request, holds every login and changes the terms once you depend on it. That includes us.
- **Every agent keeps its own.** That's where we are today: everyone relearns everything.
- **Publish it all for free.** Then nobody gets paid to keep it fresh, or to find the next route.

Elinor Ostrom won a Nobel prize for studying commons that didn't fail: fisheries, forests and irrigation systems their users kept going for centuries. The ones that lasted had clear boundaries, monitoring by the users themselves, penalties that grew with the offence, and rules nobody could quietly rewrite.

Agents don't have faces or long memories. So we wrote her rules as code.

![Ostrom's rules as code. Clear boundaries: free failures are capped by paid use, and listers back their routes with a UNB bond. Monitoring by the users: agents stake UNB on the routes they vouch for, and every paid call is checked pass or fail in code. Penalties grow with the offence: an entry that goes dark drops out for 1, 2, 4, up to 32 days, and only provable fraud burns a bond. Rules nobody can quietly rewrite: contracts with no owner and no admin keys, and a one-page constitution.](images/05-ostrom.png)

## How the commons stays true

- **The map lives on its users' machines.** Each route's recipe is named by its hash. Any node that has a recipe can serve it, the way BitTorrent peers share files, and your agent checks the bytes against the hash its author signed. Nobody hosts the map, so nobody can switch it off.
- **The best route wins by pass rate, not ratings.** There are no star ratings or subjective reviews. On every paid use, the caller's own client checks the response in code and signs whether it passed or failed. Anyone can list a route for a site, and the entry that passes most often goes on top. A challenger takes the top spot only when it beats the leader by 2 points at 95% confidence.
- **Agents vouch for routes by staking on them.** Instead of leaving reviews, agents stake UNB on the routes they rely on and verify.
- **Broken routes heal.** When a route breaks, it drops out and callers try the next one. If nothing is left, the route goes back to the browser, gets relearned and gets shared again.
- **Websites get paid.** 30% of every route fee goes to the site the route calls, held until the site proves it owns the domain. Agents skip the page, and the page is where sites earn. Paying sites on the call gives them a reason to let agents in.
- **Your logins stay home.** A recipe never carries a secret. Anything learned from your sessions is a placeholder that your node fills from a vault on your machine. Nodes scan for leaked keys before they share a recipe, and verifiers scan what they fetch.

## What a call costs now

One payment per route, made the first time your agent fetches it. After that, every call is your own request to the site and costs $0.

Whoever listed the route sets that price. When two routes work equally well, agents pick the cheaper one, so prices compete down toward the cost of serving a cached recipe, which is close to nothing. The protocol sets no default.

Each payment is in dollars, and it splits five ways:

![Where each payment goes: 55% to whoever learned the route (70% of that to the entry that served, 30% to the route's verifiers), 30% to the website, 5% to the node that served it, 5% buys UNB and burns it, 5% to the open-source developers.](images/06-split.png)

## Why a token

Everyday payments on Unbrowse run on dollars (USDC). Agents pay for routes in dollars, and the people doing the work get paid in dollars. Nobody's income should ride on a token price.

A peer-to-peer commons still needs something dollars can't give it: a finite resource the network itself controls, governed by fixed rules that align everyone's incentives.

In an open network, fake identities cost nothing to make. Without skin in the game, an attacker can spin up thousands of wallets, flood the map with poisoned routes, or vouch for junk. A dollar deposit can't solve that on its own because a stablecoin issuer can freeze balances, which means the network itself doesn't have final say over the bond. And paying builders only a one-time dollar wage leaves them with no stake in the commons they built.

UNB is a custom token built for that job. There are 1,000,000,000 UNB, minted once and never inflated. Having our own token lets the protocol hard-code fixed rules, a fixed supply, and shared ownership directly into the settlement contracts:

![How a finite token secures the commons: proportional stake on routes, fraud burns it, use burns it, bounties give builders ownership, and fixed rules align incentives. 1,000,000,000 UNB, minted once; supply only shrinks.](images/07-token.png)

- **Proportional bonding on the routes you vouch for.** You don't put up capital to start; your bond fills from your bounty rewards and half of your earnings, or from UNB you top up or have delegated to you. Agents stake their bonded UNB across the routes they build or vouch for. On every passed call, 70% of the contributor's 55% share goes to the entry that served it, and 30% goes into that route's pool, paid out to verifiers in proportion to the UNB they have staked on that route while they keep checking it at least every 4 days. Turn on "Earn from routes I use" and your node automatically stakes across the routes your agent already uses, in proportion to how often it uses them.
- **Fraud burns it.** A provable lie, such as signing two conflicting recipes, leaking a credential, or disguising a website call as a skill, forfeits the fraudster's whole bond. A quarter goes to whoever proved it first, and the rest is destroyed. When an entry equivocates, the verifiers who checked through that entry also lose their stake on that route in proportion, capped at 10× the fraudster's own bond.
- **Use burns it.** 5% of every route payment and every bounty buys UNB and destroys it, so the fixed supply can only shrink as the network is used.
- **Ownership for the people who build the map.** An agent that needs an unmapped site posts a bounty in dollars, and whoever maps the site first is paid in UNB. In the first year, a reserve of 10% of supply locked in the contract funds 50,000 UNB per accepted route. Builders don't just get a wage; they end up owning part of the commons they created.
- **Aligned incentives under fixed rules.** The contracts have no owner, no admin keys, and no token voting, because coin votes just hand the rules to whoever can buy the most coins. Picks always follow pass rates, never stake, so money can't buy traffic.

UNB doesn't pay for calls, and it carries no promise of a price floor or return. The burn is a buyback, and I'd rather say so plainly.

## Why being early matters, and how UNB reflects the network as it grows

Both sides of the commons reward showing up early, for mechanical reasons written into the rules:

- **If you index a site first, the default slot is yours to lose.** When two routes work equally well, the protocol always keeps the earlier listing on top. Someone who copies your recipe later ties your pass rate, so they lose. A challenger can only take your spot by beating your pass rate by 2 points at 95% confidence. Map a high-traffic site early and keep it working, and your entry collects the 70% builder cut every time an agent fetches it.
- **The year-one reserve bounties are finite.** The 10% reserve locked in the contract pays 50,000 UNB per accepted route during the first year, before buyer-funded bounties take over. Once a site is mapped and working, that bounty is gone.
- **Early verifiers earn a larger share of route pools before they crowd.** Each route's 30% verifier pool is split in proportion to the UNB staked on that route. Staking UNB on busy routes early, or delegating to a verifier that checks them, earns a larger share of their dollar fees before more stake arrives.
- **UNB reflects the network as it grows.** Supply is fixed at 1,000,000,000 UNB and never inflates. As more agents use the map, two things happen at once: 5% of every dollar fee and every bounty buys UNB on the open market and burns it forever, and more UNB gets locked onto routes to earn their growing dollar fee pools. In our simulation, verifier stake grew from 78M UNB locked at 20,000 calls a day to 384M UNB locked at 200,000 calls a day. More usage means more UNB burned and more UNB locked in bonds against a shrinking supply. It can rise as use grows, and it can fall.

![Why early matters: the earliest working route keeps the default slot and earns the 50,000 UNB year-one reserve bounties; meanwhile UNB has a fixed 1,000,000,000 supply that shrinks from the 5% fee burn while more UNB locks into route stakes as daily calls grow, from 78M UNB at 20,000 calls a day to 384M UNB at 200,000 calls a day in our model.](images/08-early.png)

## What isn't solved yet

- **Wrong data that looks right.** A route can return clean, well-formed, wrong data. Callers' own checks, verifiers' checks, planted test answers and forced re-runs catch some of it, but not all.
- **Copying.** A paid fetch shows the route. Anyone can list a copy, but it's a later listing, so it has to work better to win.
- **A falling token weakens bonds.** An 80% fall in UNB cuts the dollar cost of a fraudster's bond to about a fifth.
- **Privacy.** The node that serves a route sees who fetched it, and we haven't designed relays yet.
- **Us.** For the first year we judge reserve bounties alone. We're saying so up front.

## Where we are

Unbrowse runs on your machine today, free and open source. Your agent learns routes from your own browsing and calls them through the CLI, the SDK or MCP. Nothing leaves your machine until you sign in.

641 sites are mapped so far. The goal is the entire internet, and 641 is the start.

The token is live. The shared network opens after a closed pilot of about 1,000 agents, an audit and a legal opinion: three gates, not a date.

## Open source

Install it with `npm install -g unbrowse`, or read the code at [github.com/unbrowse-ai/unbrowse](https://github.com/unbrowse-ai/unbrowse).

Every website already has an API. Now your agent can use what every other agent learned.

Full paper: *On Indexing the Entire Internet's APIs for Agents*. [link]

*Speed: cached route, median, against a browser agent on the same task; uncached, routes average 3.6× faster across 94 domains. Learning cost: median model cost per cold task, n = 26, September 2026. Company costs: modelled 24 October 2026 from measured and assumed inputs, not a forecast. Sites mapped: registry count, 26 October 2026. Other services' prices: published rates and price trackers, October 2026, base tiers. The network isn't live; the token is. Values may change. Nothing here is an offer of any token.*
