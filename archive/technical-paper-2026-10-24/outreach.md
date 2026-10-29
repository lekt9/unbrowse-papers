# Outreach: getting technical readers for the Unbrowse paper

Drafts only. Nothing here has been sent. Send from `lewis@unbrowse.ai` only.

## KPI

| Audience | Deciding number | Baseline | Target | Date | Owner |
|---|---|---|---|---|---|
| Tier A (11 people) | substantive replies (comments on a named section, a correction, or a call) | 0 (no academic outreach on this paper yet; assumed) | **6 of 11** | 2026-11-20 | Lewis |
| Tier A | endorsements: agrees to be named as a reader, offers an arXiv endorsement, invites a talk, or proposes a joint evaluation | 0 | **2** | 2026-11-27 | Lewis |
| Tier B (17) | substantive replies | 0 | **5 of 17** | 2026-11-27 | Lewis |
| Tier C (11) | any reply or public engagement | 0 | **2 of 11** | 2026-12-04 | Lewis |

Track in one table: person, sent date, channel, reply date, reply type (none / polite / substantive / endorsement), section they commented on, next step. Opens and likes do not count.

**The one number to watch:** tier A substantive replies by 2026-11-20. Below 3 means the paper or the ask is wrong, not the list. Fix the paper, not the volume.

**Question for Lewis:** is "2 endorsements by 27 Nov" the right bar, or is the real goal one named co-author on the arXiv version, in which case we send tier A only, slower, with a call ask?

## Before anything is sent (blocking)

1. Fix the paper's TODOs that a reviewer would catch in five minutes: commit `formal/knobs/` and `formal/UnbSettlement.lean` and cite a commit hash; re-run and commit the Tranco top-1,000 probe; commit the 42/100 and 83% coverage scripts. "Sources on request" will not survive an academic reader.
2. Record the 2026-10-22 parameter decisions (USDC settlement, 3-month pledge, 25% holdback) as a spec section, so the paper cites a spec, not a meeting.
3. Decide whether Appendix C (the token) ships in the version we send. Recommendation: send without it; offer it on request.
4. Put the paper at a stable public URL (arXiv, or a PDF on unbrowse.ai with a version number). Attach nothing.

## Rules for every message

- Lead with *their* work and one thing we learned that bears on it. No product tour.
- One number, with its n. Use 950 ms vs 3,404 ms (3.6×, n = 94 domains) or 42 of 100 fresh sites, not "~67 ms" or "~1%".
- Name the open problem we want help with (free fake failures, §9.3). Researchers answer questions they find hard; they ignore pitches.
- The ask is to read a named section and tell us where it is wrong. Never invest, never buy a token, never "partner".
- No token words in the first message: no UNB, no TGE, no airdrop, no "stake to earn".
- Under 150 words. Plain text. One link.
- Disclose relevant conflicts (e.g. Longpre is at Anthropic; Nottingham, Allen and Meunier are at Cloudflare).
- Do not email anyone whose page asks not to be emailed (Dawn Song). Use the route marked in `people.md`.

## Tier A template (personal email, or the public channel in `people.md`)

**Subject:** Your [paper short title] and a question about [their exact topic]

> Dear [Name],
>
> [One sentence that shows we read the work, quoting or paraphrasing a specific claim. Example for the CUPA authors: "Your Dagstuhl report proposes Web-aware agents that observe a site's HTTP requests and invoke them directly."]
>
> We built that and ran it on real sites: reusing a learned route took 950 ms against 3,404 ms for browser automation across 94 domains, and 42 of 100 fresh sites replayed with no browser. The hard part turned out not to be learning a route but keeping it true as sites change, so we wrote up a protocol in which agents share routes, compete on observed quality, and pay the site 30% of each fee. The settlement arithmetic is proved in Lean; the market is only simulated, and one attack (free fake failure reports) still breaks it.
>
> Would you read §[N] ([section title]) and tell us where it is wrong? [One sentence on why their view matters to that section.]
>
> [Link to paper, versioned]
>
> Lewis Tham, Unbrowse

Section to point each tier-A reader at:

| Person | Section | Why them |
|---|---|---|
| Verborgh, Hartig, Hogan | §11 (personal agents over HTTP; interface cost) and §3 | CUPA authors; LDF cost framing |
| Ciortea | §6 and §9.2 | hypermedia MAS: what an agent must know before trusting an affordance |
| Song, Neubig | §10 measurements, and the proposed WebArena evaluation | they own the benchmark and the API-vs-browse result |
| Guha | §7.3 site share | NLWeb depends on publishers opting in; escrow is an opt-in incentive |
| Taelman | §7.3 | agent load on public endpoints |
| Longpre | §7.3 and §12 item 7 | whether paying sites is measurable as consent |
| Meunier | §5 and §7.1 | signed receipts beside Web Bot Auth |
| Farolino | §3.3 and §7.3 | what signal a site should send that agents honour over a learned route |

## Tier B template (shorter; email or public channel)

**Subject:** A question on [their work] from a web-agent protocol

> Dear [Name],
>
> [One sentence on their specific work and the claim we build on or test.]
>
> We run agents that call websites through their own first-party APIs, learned once and shared, instead of driving a browser (3.6× faster on 94 domains). We wrote up how routes compete and get paid, with Lean proofs of the settlement and a simulation that shows where it breaks. §[N] touches [their topic] directly.
>
> If you have ten minutes, I would value one sentence on what we got wrong there.
>
> [Link]
>
> Lewis Tham, Unbrowse

## Tier C template (high-profile or amplifier; X/Bluesky reply or DM, or a public list)

> [Their claim, quoted or paraphrased, one line.] We tested the API side of that on 94 sites: learned routes were 3.6× faster than browsing, and the open problem is keeping them true as sites change. Write-up with Lean-checked settlement and the attack that still breaks it: [link]. Critique welcome.

No ask beyond reading. Do not tag them in launch threads or token posts.

## Follow-up

- One follow-up after 7 days to tier A and B, two lines: "In case this was buried: §[N], one question: [question]." Then stop.
- A substantive reply gets an answer within 24 hours and, if they found a real flaw, a change to the paper with credit in the acknowledgements.
- An endorsement is recorded only if they agree to be named. Never imply endorsement from a reply.
