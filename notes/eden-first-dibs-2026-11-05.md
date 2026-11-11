<!--
Records the design as of 5 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.
DRAFT for Lewis. NOT SENT. Replaces /home/deck/work/launch-2026-10-26/eden/first-dibs.md (22 Oct). That draft
quoted retired rules: a 60% mapper share, the hosted service keeping 100%, and a reserve funding onboarding.
Source of the ask: Steve's notes on the 21 Oct call, "Ming's KPI: profit from being an early primary indexer.
The S-curve / first-mover incentive was never clearly communicated to him" (deck memory, 22 Oct).
Numbers: protocol/params.toml and spec §93, as of 5 Nov 2026. Brackets [ ] are Lewis's to fill or confirm.
Do not promise that UNB will appreciate (memory: token-as-verification, meeting-claims-drift).
-->

# Eden, founding primary indexer: why being first pays

## The one line

The network pays whoever builds a route and keeps it working, and it now pays the builder more for every route it builds before the route is busy. Being an early primary indexer is the asset, so the offer is built around it.

## What an early indexer earns

1. **Every paid call on its routes.** Of each paid call, 55% is the contributor share. 38.5% goes to the entry that served the call, and 16.5% to the route's pool, which its stakers share. A node that serves its own entries also takes the 5% serving share. The website's 30% goes to its escrow, and the platform and the burn take 5% each. Earnings are in USDC.
2. **Half of what it earns stays staked on the routes that earned it** (R6.9). That half is swapped into UNB and staked, and it can be taken back after 30 epochs. The stake earns from the route's pool.
3. **Early stake weighs more (spec §93, adopted 5 Nov).**
   - Stake the indexer earns on a route weighs up to 12× in that route's pool while the route has little paid use. The weight fades by half every 693 USDC of the route's paid use, and it is fixed when staked.
   - So the routes Eden builds first keep paying Eden a larger pool share as they grow.
   - Only earned stake gets this: withheld earnings and a builder's bounty part. Nobody can buy it by staking at listing.
4. **Bounties on the sites Eden needs.** When a bounty is released to Eden's route, 40% of it is staked for Eden as earned stake, with the early weight.
5. **Being the route clients keep picking.** Clients pick routes by their results (R5.17). The first reliable route on a busy site keeps its calls while it stays reliable, and that is the edge price competition doesn't erase.

## What it is worth, honestly

- **The model.** In the model (V18, papers PR #87), the early weight raises an early indexer's pool earnings to about 1.8× pro rata's. Its total income rises about 1.1×, because most of what it earns is the entry share on paid calls.
- **The real payoff.** Early routes carry the volume when paying agents arrive. Being early on the S-curve means owning routes before the curve bends.
- **What we don't promise.** The withheld half is held in UNB, and we make no promise about its price.

## The offer

Name Eden a **founding primary indexer**:
- Eden's agents map the sites its users hit most during the first [30] days. Anyone can still list a competing entry; picks go by results.
- Eden earns the shares above as paid volume arrives, in USDC, with half staked as UNB.
- The founder posts bounty stakes on [the top sites Eden needs] (see `bounty-seeding-plan-2026-11-05.md`), so Eden's first builds are paid when its own agent uses them.
- Public credit at launch: Eden named as a first indexer.
- Advisory and partner allocation: [open, checklist D6. Ming asked for 1% plus 0.5% for Eden; Lewis countered with 0.5% for both. Lundy's call.]

In exchange, Eden runs its fleet on Unbrowse nodes during the first [30] days. Its agents join on their own wallets (§86), and they share the public routes they learn by default (§70.1).

## Say it before Ming finds it

- **Paid volume is small today.** Earnings arrive with paying agents. First dibs is a position on that volume.
- **Signed-in routes stay on Eden's machines.** Only public routes are shared and earn from others.
- **Payouts depend on the contracts.** Payouts are claims on the Settlement contracts on Arc, and they vest for 14 epochs. The §93 weight ships in the next deployment. [Confirm the deployment date and that mainnet payouts are live before sending.]
- **Memory per VM.** The current node's footprint is Ming's constraint from 21 Oct. [State the current figure.]
