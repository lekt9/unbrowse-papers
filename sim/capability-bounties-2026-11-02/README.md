# Capability bounties: sponsorship and commitments under steady demand and a UNB fall (2 Nov 2026, spec §80)

*Records the design as of 2 November 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

> **Superseded (2 Nov 2026).** This models the capability bounties of PR #43 (launch sponsorship from the rewards reserve, agent commitments released by volume). The owner replaced that design the same day with bounty stakes (spec §80, PR #46, adopted about 21:30 SGT): no reserve pays bounties, and a stake releases only on its poster's own passed paid call. Kept, not rerun, as the record of #43. The current model is `sim/bounty-2026-11-02/`.


Tests spec §80 (launch sponsorship and agent commitments): how much of the reserve sponsorship draws, whether a farmer faking sponsored calls on capabilities it lists gains, and how a fall in UNB changes both.

```
python3 -I sim/capability-bounties-2026-11-02/sim.py      # about 45 s; writes results.json and tables.md
```

**Status:** modelled on assumed inputs. Nothing is measured, and nothing is a forecast.

- **Protocol numbers** are read from `protocol/params.toml` (sponsorship shares and caps, release multiple, sponsored weight, pool fee, vesting, reserve). Shares and the release terms are proposed (spec §80).
- **From `calc/params.toml`:** UNB at $0.001 (`supply.launch_price`, a planning value) and a call price of $0.01 (`fees.fee_usd`, a model input; the client suggests no price, spec §77).
- **Assumed** (in `ASSUMED` in `sim.py`): two years in daily epochs; 20 new capabilities a day; 20,000 honest paid passed calls a day, spread over capabilities by a Zipf weight (s = 0.9) on listing order, so older capabilities draw more; a farmer listing 200 capabilities on sites it doesn't own and paying itself 200 calls a day on each, all passing; 10 honest commitments of $20 a day on capabilities listed in the last 30 days, 90-day deadline; 8 seeds. `crash80`: UNB falls 80% linearly over the first 180 days, then holds.
- **Not modelled:** the committer's own passed call (R8.30(a)), sites claiming escrow, the UNB rate's source (R8.28, open), pool depth and slippage, demand that grows.

## Results (`tables.md`)

| Scenario | Reserve UNB drawn | Share of the 100M reserve | Farmer's share of sponsorship | Farmer's net |
|---|---|---|---|---|
| flat, honest | 14.8M | 14.8% | – | – |
| flat, farmer | 24.4M | 24.4% | 41.0% | −$106,800 |
| UNB −80%, honest | 39.2M | 39.2% | – | – |
| UNB −80%, farmer | 47.8M | 47.8% | 20.9% | −$109,052 (−$109,675 valued at vest) |

- The daily cap never bound in any run; the per-capability cap did the limiting.
- A fall in UNB raises the UNB paid per sponsored dollar, so the reserve draws more, but the cap per capability is in UNB, so it fills sooner.
- The farmer loses 10% of every fake dollar while sponsored and 40% after its capabilities hit the cap, matching the proved bound (`Unb.sponsored_wash_bound`). It still takes a large share of the sponsorship: losing money doesn't stop a farmer from crowding honest builders out of a reserve that is first come.
- Under this demand assumption, other agents' volume released 9–27 of about 6,300 commitments; the rest were refunded. The assumption sends little demand to new capabilities, and the committer's own call isn't modelled, so this says little about commitments in practice.

The wash and release tables in `tables.md` are arithmetic, not simulation, and repeat `formal/UnbEconomy.lean` §12: per fake dollar, 0.90 back on a foreign site, 0.95 as the platform too, 0.90 owning the site with the escrow deduction and 1.20 without it; releasing a $1 commitment costs $1.00 on a foreign site, sponsored or not, against $0.864 to the builder, and $0.25 on a site the faker owns (the open hole of spec §80.2 item 4).
