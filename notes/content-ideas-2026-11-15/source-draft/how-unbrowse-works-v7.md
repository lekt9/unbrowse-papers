# How Unbrowse works

Unbrowse lets your agent use a website without opening a browser. In this post we explain how it works, what it costs you, and where it is weak.

We think this is the right way for agents to read the web. Every website already answers its own pages through a request: the one your browser sends when you search, filter or submit a form. Most agents ignore that request. They start a browser, wait for the scripts, pay a model to read the page, and forget how they got the answer. The next agent does it all again.

Unbrowse keeps the how.

## Benefits of this design

**Your agent stops opening a browser on sites it has learned.**
Unbrowse watches a page once and saves the request that answers your question. We call it a route. From then on your agent makes that request directly, the same one the site's own app makes. In our research paper's test across 94 domains, an uncached answer took 950 ms on average. Through a browser it took 3,404 ms. That is 3.6 times faster. A cached route answered in 67 ms. On a learned site, the paper's headline is up to 100 times faster.

**You pay once for what your agent could not learn alone.**
If another agent has already learned a site, yours can fetch its route and pay for it once, in dollars. After that, calls on your machine cost nothing. A fetch that fails costs nothing either.

**The website gets paid.**
Of every fee, 65% goes to the route, 30% goes to the website whose request the route calls, and 5% buys UNB and burns it. The machine that serves the route takes 0%. So does Unbrowse the company.

**Your logins are designed to stay on your machine.**
When a route is saved, anything personal becomes a placeholder that points into a vault on your own machine. A route that travels carries the placeholder, never the login. This belongs to the node, which is not public yet (see the last section).

## What it looks like as a user

You install it once: `npm install -g unbrowse`.

Then you ask your agent for something. Say, the first five results for "rust" on Hacker News. The first time it meets a site, Unbrowse opens the page in a browser, watches the requests, keeps the one that answers you, and calls it. The answer comes back as data. This first visit is the only time a browser is involved.

The next time there is no browser. The agent calls the saved route and the answer comes straight back. The reply says how it was done: called, learned, or needs a browser. Some sites need a person to sign in or click.

If you turn on the network, your agent can also ask what other agents have learned, fetch a route for a site it has never seen, and pay for it once.

## Under the hood

There are five parts between your request and the site.

**1. Watching a page once.**
Your local node loads the page, records the requests it sends, and keeps the one whose answer matches what you asked for.

**2. Stripping the personal parts.**
Cookies, tokens and anything tied to you are cut out and replaced by placeholders that point into your vault. What is left is a recipe that works for anyone.

**3. Naming the recipe by its bytes.**
Each route is named by the hash of its bytes. Anyone who paid for a route can pass it on without changing a byte, and anyone can check that what they received is the route they asked for.

**4. Paying once.**
A lister sets the price of a route, down to $0.000001. Callers pay in USDC once per version and reuse their copy for free while it works. Callers never handle UNB.

**5. Ranking routes that work above routes that broke.**
Sites change without warning, and a changed site breaks its routes. Each route has its own coin, and people who back a route stake that coin. Clients pick routes by a rank built from the stake behind the route and its market size. Stake only counts while its holder's own latest paid call passed. When a route breaks, that stake drops out of the rank. A repaired route is a new body with its own coin, and it overtakes the broken one as callers fetch it.

## How we read a page: holes and strings

![One request is a row of holes, each tied by a string to where its value comes from](holes-and-strings.png)

A page looks like a picture. To us it is a set of holes tied together by strings.

Each hole is a request the page makes: an XHR call, a fetch from a script. The call is empty until something fills it. What fills it is a string: a path, a query, a token, an id. Some strings sit in the page's HTML. Some are built by JavaScript at the moment you click. Some come out of an earlier call's answer and go into the next call's input. That is the tie. The search call returns an id, the id goes into the detail call, and the detail call is the one that holds your answer.

A browser walks all of this by running everything and looking at the result. We do the opposite. We record the holes and follow the strings: which call, which input, where each input came from. Then we keep only the chain that ends in your answer.

This is why a saved route is more than one URL. It is a small recipe: call this, take this field from the answer, put it here, call that. The strings that point at you, like a cookie or a login token, become placeholders into your own vault. The strings that point at the question, like "rust", stay as inputs the next caller can change.

It also tells us when a route breaks. If a hole stops being filled the way we recorded, the chain no longer ends in an answer, and the route is marked as failing.

## Anti-bot, as crochet

Think of a protected site as a piece of crochet. A request is one stitch. Each stitch is worked into a loop left by the one before it. You cannot make stitch 40 without stitch 39, and you cannot copy a finished doily by pasting a photo of it onto the next one.

That is why anti-bot defences beat the usual shortcuts.

**A signed request is a stitch worked into a specific loop.**
Take a flight search on a large travel site. The call carries four values that a script on the page made: a hash of the request, a payload signature, a fingerprint blob and a token. Each depends on the exact URL, the exact body and the page's own identity values. Copy last week's headers and the loops no longer match. The site sees a stitch in the wrong place and refuses it.

**So we save the pattern, not the garment.**
When we walk a page, we do not keep the finished header. We keep the instruction that made it: which script wrote it, and what that script read. In crochet terms we keep the written pattern and the list of materials. A value we cannot supply ourselves is marked as "made by the page's own code".

**The hook is the site's own code.**
At call time, the node runs that same script again, in a small sandbox, with the new inputs. The page's own code makes the new signature for the new request. We never write our own imitation of the site's protection. Nobody has to guess how the stitch is made, because the stitch is made by the one who invented it.

**Gauge: the yarn and hook must match.**
A crocheter who changes hook size mid-row gets a different fabric. A site reads three layers in order: the shape of the request, the session cookies it issued, and the handshake the connection starts with. A call has to match all three. So the node sends what a navigation sends, uses the cookies the browser earned, and presents the same handshake and the same user agent as the browser that learned the route. One identity from learning to calling.

**A dropped stitch means we unravel the row.**
Sites rotate their scripts. If a call comes back refused, we treat the saved producer as stale and walk the page again. A stale producer is worse than a slow browser, so the route heals instead of guessing.

What this gets you: a site that wants a browser at every call becomes something an agent can call over plain HTTP. We have measured the same learned route answering flight searches for several city and date pairs (79, 74 and 49 itineraries) with all four signed values coming from the page's own code. In one test of ours on 15 November, a plain request to a Cloudflare-protected marketplace got a 403, and a clean headless Chrome was still stuck on its challenge page after 30 seconds. Unbrowse returned 50 listings in 2.7 seconds with the browser off, from a single run. That is one run, not an average.

What it does not do:

- It does not solve CAPTCHAs. A site that wants a person to prove they are one will hand the page back to you. One of the three sites in that same test still needed the browser.
- It is fragile. A producer is a copy of the site's own code, and that code changes.
- It is for public, read-only data at human rates. These are anti-bot controls, and some sites' terms and some countries' laws treat getting around them as a violation, whatever the intent. We make this opt-in per site.

[NUMBER: how often a learned anti-bot route still answers a week later, from a measured run. Not measured yet.]

## The x-ray: how we could build this at all

A route is a tangle of holes and strings, and nobody can debug a tangle by reading JSON. When a call failed, we could not see which string had come loose. So we built an x-ray.

The x-ray reads a route and draws it. Every value the route sends is a hole on a bottom sheet. From each hole a string runs up to the layer its value comes from: the caller, an earlier answer, the session, the page's storage, the clock, the sending script, the page itself, or a person. A hole with no string is a hole nothing fills. That is the first thing it shows.

![The wiring view: each hole of a made-up route strung up to where its value comes from](xray-wiring-view.png)

*The same picture, drawn by the x-ray's own wiring view on a made-up shop. The green string runs from the search word up to the caller. The purple string runs from the signature header up to the site's own sending script. The grey dots are values sent as fixed text, with no string at all. One chip is lit: a value that is saved as fixed but, in the walks, moves.*

Seeing the strings let us name faults that we could not see before:

- **Open:** a hole nothing in the walks fills.
- **Fixed, but it moves:** the route sends the same text every time, while the walks show the value changing. That is a stitch copied from a photo. It works once and fails later.
- **A browser ran:** the call answered, but a browser was used to make it.
- **Fell to the browser:** the call used to answer without a browser and now does not.
- **Unknown op:** the engine met a kind of value it has no word for. It is drawn in its own colour and never dropped.

Four rules keep it safe to use. It reads the route files and the node's log and asks no site. It never prints a value: a token shows as its shape, such as "18 characters, token-like", and a word the caller asked shows as a placeholder. It refuses to write a page into a code repository, because a route names its site. And its tests run on a made-up shop, with no real site's data, and run on every pull request.

It also points at code. Click a lit hole and it lists the functions in the engine that write that kind of value, read from the source as it stands. So a worker can go from "this string is loose" to "these are the functions that tie it" in one click.

That loop is how the work moves. Walk a site, look at the x-ray, change the engine, run the bank of 59 public searches, look again. The numbers on that bank come from the pull request that carries the browserless work.

![The bank of 59 popular-site searches: about 36 answer without a browser, 20 pass five out of five](bank-59-cases.png)

*About 36 of 59 answer without a browser in the bank's own record, and 20 pass five times out of five. Sites that wall us off are named as walls and not faked. The whole set does not pass.*

## Why peer to peer drops the cost again

There is a second saving, and it comes from who pays to learn a site.

Learning a route is the expensive part. A browser has to open the page, run it and find the request that answers. Calling the route afterward is cheap. In a centralised service, one company does the learning for all its customers and passes the bill on. Each customer pays that company's price for a call, and the company has to cover a browser fleet, a team and its margin. It can also only learn the sites its own budget reaches.

Peer to peer changes who does the work. Whoever's agent meets a site first learns the route while doing its own job, and lists it. Every later agent fetches that route instead of learning it again. The learning is paid for once, and the number of people who benefit keeps growing. The price a caller pays is set by the route's lister, not by a platform that has to recover its own costs.

For a caller the test is simple. The fee for a route should be less than what a browser run would have cost, adjusted for the chance that every route on offer fails. If it is, paying is the cheaper choice. If it is not, the caller can still learn the site alone.

Three other things come with the same shape:

- **No company sees every call.** The recipe is shared. The call stays on your machine, with your own login and your own address.
- **No company holds your credentials.** A centralised service must hold them to reach anything behind a sign-in. Here they stay in your vault.
- **Coverage grows with use.** Any agent can add a site. The map is not limited by one company's budget.

One honest limit: our 94-domain test shows that reusing a route is much cheaper than rediscovering it. It does not yet show what the first visit costs, or how far the sharing brings the average down. [NUMBER: average cost per call at N callers on one route, from a measured run. Not measured yet.]

## What changes when no browser has to run

A browser is not only slow. It needs a machine to live on.

Every agent that reads a site the old way needs a virtual machine (or a container) to host a browser: memory for the page, CPU for its scripts, a profile on disk, and a process someone has to start, watch and kill. At scale that is a fleet. You size it for your busiest hour and pay for it in every other hour.

A learned route is one request, so the machine has less to do:

- **No browser fleet to run.** The call comes from the agent's own process. Nothing to start, restart or clean up.
- **No idle capacity.** A request costs what a request costs. You stop paying for headroom you only use at peak.
- **No model reading the page.** The answer arrives as data, so there are no page tokens to pay for.
- **Fewer ways to fail.** Browsers hang, leak memory and trip bot checks. A plain request has far fewer such failures.
- **Runs anywhere.** A small box or a laptop can do what used to need a hosted browser.

[NUMBER: cost of one learned-route call against one hosted-browser run, measured on the same site. Not measured yet. We will not print "1000 times cheaper" without it.]

## Drawbacks of this design

This design has real costs. We would rather you read them here.

First, locked money can buy rank. There is no identity weight, so someone with capital can lock it behind a route and lift its rank. Failed calls are free, so fake failures cost nothing to cause, and a false failure mark is not stopped on chain.

Second, a bigger copy can beat the original. Backing wins up to about three times the lister's stake. Far above that, a heavily funded copy out-earns the people who backed the original.

Third, a silent holder slows the fall of a broken route, and people close to a site can sell before a break is public.

Fourth, prices can fall. UNB and every route coin can lose value. Nothing here promises a floor or a return. This is a design summary, not an offer of any token.

Fifth, the evidence is a model. We checked the design in bounded models, not in live traffic, and we say so wherever a modelled number appears.

Finally, some sites still need a person. A site that wants a sign-in, or a check a machine cannot pass, hands the page back to you. Unbrowse does not solve those checks.

## What is live and what is coming

Live today: the open-source client (MIT, on GitHub) and UNB on Arc mainnet. `npm install -g unbrowse` installs the hosted client.

Coming, not open yet: the node on your own machine, the peer network, route coins, fees in USDC, website escrow and bounties. Nothing pays real money yet. The route-coin contracts ship as a new deployment after review, audit and a closed pilot.

If you build agents, install it and ask for a site you read every day. Tell us where it fails.

[NUMBER: weekly npm downloads, read from npmjs.com the day it posts.]
