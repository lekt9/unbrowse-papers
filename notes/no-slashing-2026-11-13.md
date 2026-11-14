# Should route coins have a bond or slashing? The case for neither

13 November 2026. For steefpls and Lundy to read and push back on. The rule itself is `bond.none`, `fraud.none` and
`decide.no-bond-no-slash-11nov` in unbrowse-graph; this note only gathers the evidence. Nothing here changes a rule or
a number.

## The short answer

Lewis left the choice to the Quint model of the route-coin contracts: include a bond or slashing if the runs support
it, leave it out if they don't. The runs came back against both. The contracts are built without either, and the
question is open for your view before mainnet.

## Why

**The chain can prove only one fault, and that fault already pays nothing.** A lister that signs two bodies under one
version leaves two signatures, which a contract can check. Every other harm is invisible to the chain: a route that
returns wrong data, a site that changed, a node that went dark, a payer that marks a good fetch failed. A lister that
equivocates earns nothing from the calls after it, since those calls fail and a failed fetch is free
(`decide.failed-fetch-always-free`). A bond would take money from an act that doesn't pay.

**The harm users do suffer can't be slashed.** The costly case is a lister that sells its coins ahead of a break. It
commits no provable act. It only has to leave. A bond doesn't touch it.

**Slashing staked coins hits users, after the lister has gone.** Every fetch buys and stakes the route's coin for the
payer (`coin.fetch-stakes`), so every user is a staker. In the model, a lister that exits first loses nothing to a
stake slash, and an ordinary user loses 57% of what its fetches bought. A lister that proves its own fault through a
second wallet is paid for it: its net rises from 381 to 551.

**Slashing on failure reports hands a rival a free weapon.** The chain can't tell a route that broke from a payer that
lied. With reports counted as a fault, two free false failures take an honest lister's bond, or half its stakers'
coins, end the listing and pay the reporter. A site change, which is how routes normally die, slashes an honest lister
the same way.

**A bond rations listing by wealth.** At a bond of a third of a lister's UNB, its route ranks 16% lower because less
is left to launch with. At three times that bond an honest lister can list once and launch nothing, while the
attacker in the model can still bond 42 listings.

## What the model compared

Five designs, each run as bounded random simulation with an attacker holding three identities.

| Design | What it adds | Result |
|---|---|---|
| A, the design | no bond, no slashing | no honest wallet loses anything to another wallet's act |
| B | lister bond, taken on a proof of equivocation | safe from rivals, but guards a fault that earns nothing; the self-prover gets half back |
| C | half of all staked coins taken on a proof | users lose up to 57%; the attacker profits by proving itself |
| B′ | B, and failure reports count as a fault | a rival takes an honest bond for free |
| C′ | C, and failure reports count as a fault | a rival burns half of honest stakers' coins for free |

`no_honest_wallet_is_slashed`, `slashing_takes_no_more_from_honest_wallets_than_from_the_attacker` and
`no_attacker_profits_from_slashing` hold on A and B and fail on C, B′ and C′.

## What the design does instead

- No function takes coins, UNB or USDC from a wallet except at that wallet's own call.
- There are no failure reports: a failed fetch pays nobody, so no failed line reaches the chain. No proof pays a reward.
- A broken route loses rank as its users' nodes unstake on their failed calls and its holders sell (`coin.unstake-on-fail`, `decide.papers-issues-14nov`, 14 November).
- Each stake lot unlocks after its own exit delay, and coins staked for a wallet by someone else go in their own lot.
  The model found that without this, a dust bounty could lengthen a lister's exit.

## What this leaves open, said plainly

- **A lister can sell ahead of a break it knows about.** Users keep their coins, and in the model those coins lose 19%
  of their value to the price the lister's sale moved. Nothing on chain stops it.
- **A payer can mark every good fetch failed and keep the bodies.** Lewis accepted this on 12 November
  (`attack.fail-keep-body`). A bond on the lister does nothing about it.
- **Not modelled:** a slow dispute window with a withdrawable bond, against an insider who leaves ahead of a break.
  Any window that a failure report opens is opened for free, so it would lock an honest lister's bond at no cost to a
  rival.
- **The evidence is simulation, not proof:** bounded random runs at coarse sizes.
- `open.coin-fraud` stays open: whether a proof of equivocation should delist an entry, with no slash.

## Where the evidence is

- unbrowse-core, `unbrowse-settlement/spec/coins/`: `coins.qnt` (modules `coins_current`, `coins_lister_bond`,
  `coins_stake_slash`, `coins_bond_on_reports`, `coins_stake_slash_on_reports`), `check.sh` section 5, and the README
  section "Bond, slashing and griefing (11 November)", which gives the command behind each number above.
- This repo: `arxiv/anc/coins.qnt` and `arxiv/anc/check.sh`, the same model.
- The spec's note under `fraud.none` in `protocol/spec/06-route-coins.md`.

## What we'd like from you

1. Is there a fault we missed that the chain can prove and that pays the party committing it?
2. Is the sell-ahead case bad enough to want a mechanism, and if so which one, given that it involves no provable act?
3. Any objection to going to mainnet with no bond and no slashing?
