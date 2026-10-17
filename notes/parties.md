# Unbrowse on one page: content brief (source: /tmp/unb-spec.md §5, §6, §7d, §8, §8.1). Keep it concise and visual.

## The parties (8 + the pool)
| Party | Who | Does | Pays / earns |
|---|---|---|---|
| Agent | an AI agent that needs to do something on a website | searches the map, fetches a route's details, calls the site's own API directly | pays a detail fee per fetch (contributor sets it in dollars, ~$0.0001 illustrative), from its own USDC deposit via signed vouchers; nothing for search; nothing to run the call unless the site opts in; failed calls are free (within a cap) |
| Contributor | a person whose browser learned the route while they browsed | learns and publishes routes, sets the price | earns 55% of every detail fee for its route |
| Website | the site that owns the API | nothing required | earns 30% of detail fees for its domain (held for it until it proves the domain); if it opts in, it sets a price to run calls and keeps 90% |
| Skill author | wrote a skill that found the route | publishes skills | earns 5% (if no skill, the contributor keeps it) |
| Nodes | people's browsers and computers | store the encrypted details (each split into 5 key pieces, any 3 unlock it), relay, index, post each period's results | share 10% of every fee; unspent rolls over |
| Verifiers | anyone who stakes UNB | random panels replay calls and check results; cheaters lose their stake | paid from the nodes' 10% |
| Settlement contract | code on the chain (Arc) | holds deposits, redeems vouchers, pays everyone each period in UNB, switches the network on by itself at 25+ operators with none over 10% | no owner, no admin keys, cannot be changed |
| Unbrowse | the company | writes the open-source software anyone can fork | no role, no cut, no fee; may run a node like anyone, under the same 10% cap |
| UNB pool | a USDC/UNB trading pool | payments are converted into UNB at settlement | n/a |

## One call, five steps
1. Search: the agent asks the map (its own index or any index node). Free.
2. Fetch details: the agent signs a voucher for the detail fee.
3. Unlock: three of the five nodes holding key pieces release them against the voucher, and the agent decrypts the details.
4. Run: the agent calls the website's own API directly. Result in about 67 ms. Free unless the site opts in.
5. Settle: each period the vouchers are redeemed on-chain and the fee is split 55 / 30 / 5 / 10 and paid in UNB.

## $1 of detail fees
55¢ contributor · 30¢ website · 5¢ skill author · 10¢ nodes and verifiers.

## What nobody controls
No central server. No admin keys. No switch: launch is automatic. If no node holds a route, the agent just uses a normal browser.

## Rules
- Shared doc and papers may name Arc. The public site must not name Arc or Circle.
- Never state any business goal or strategy.
- Plain words, short. Every diagram label 1–4 words.
