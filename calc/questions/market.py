"""E1-E9 (market Monte Carlo, 20 Oct): reproduce, then re-run under Draft 51 rules."""
import random

from .. import market51 as m51
from ..fmt import num, pct, table, usd
from ..headline import SPLITS
from ..models.identity import id_cost
from ..params import Params
from ..registry import question, Result

SRC = "archive/sim/market_mc.py, archive/sim/RESULTS.md"


@question("E0", "market", "Do E1-E9 reproduce?",
          "Run the vendored market Monte Carlo and compare each experiment's table with archive/sim/RESULTS.md.",
          [], "experiments that differ", "0", slow=True, source=SRC)
def market_reproduction(P: Params) -> Result:
    res = m51.compare(["e1", "e2", "e3", "e4", "e5", "e6", "e7", "e8", "e9"])
    bad = [n for n, same, _ in res if not same]
    return Result(answer=(f"{9 - len(bad)} of 9 experiments match the recorded tables exactly"
                          + (f"; differ: {', '.join(bad)}" if bad else "") + ". Same seeds, same code."),
                  verdict="holds" if not bad else "breaks", metric=len(bad),
                  table=table(["experiment", "identical", "first difference"], [(n, s, d or "-") for n, s, d in res]))


@question("E1", "market", "Selection and breakage under Draft 51 (exploration only on gaps, verified complaints)",
          "Does reputation still pick the best route and drop a broken one within an epoch with eps = 0 outside gaps and "
          "failure reports counted only from verified persons?",
          [], "hours until a broken popular entry loses 90% of its picks (worst of 12)", "<= 24 (pilot gate)",
          assumptions=["30% of honest payers verified; delta 0.5; six entries 97/93/90/85/75/60%."], source=SRC)
def selection_and_breakage(P: Params) -> Result:
    r = m51.selection_draft51()
    return Result(answer=(f"Yes. {pct(r['best_share'])} of picks go to the best entry (E1 as written: 96%); the broken entry "
                          f"drops in a median {r['median_hours']:.0f} h, worst {r['worst_hours']} h."),
                  verdict="holds" if r["worst_hours"] <= 24 else "breaks", metric=r["worst_hours"],
                  changed=[("E1 picks to best", "96%", pct(r["best_share"]))])


@question("E3", "market", "Fake failures to sink a competitor, under Draft 51",
          "With verified complaints only, and failed lines paying the holders' 10% (refund right) or the full fee (fresh "
          "wallets), what can a rival still gain?",
          ["fees.fee_usd", "identity.personhood_usd"], "colluders' net gain per colluder per day, in fees",
          "<= 0", assumptions=["Attacker owns the 93% entry; v = 30% of honest payers verified; 6 seeds x 10 days."],
          source=SRC)
def fake_failures(P: Params) -> Result:
    rows = m51.fake_failures_draft51()
    t = table(["unverified failures/day", "verified colluders", "attacker wallets", "best entry's picks",
               "attacker gain (fees/day)", "attack cost (fees/day)", "net", "victim's change"],
              [(num(r["unverified_per_day"]), r["colluders"], r["wallets"], pct(r["best_share"]), num(r["attacker_gain"]),
                num(r["cost"], 1), num(r["net"]), num(r["victim_change"])) for r in rows])
    best = max((r for r in rows if r["colluders"]), key=lambda r: r["net"] / r["colluders"])
    per = best["net"] / best["colluders"]
    payback = P["identity.personhood_usd"] / max(1e-9, per * P["fees.fee_usd"])
    return Result(answer=(f"Unverified failures no longer move picks, and from fresh wallets they pay the victim. Verified "
                          f"colluders still work: {best['colluders']} of them net {num(best['net'])} fees a day, "
                          f"{num(per)} per colluder ({usd(per * P['fees.fee_usd'])} a day at {usd(P['fees.fee_usd'])}); a "
                          f"{usd(P['identity.personhood_usd'])} personhood pays back in {payback:.0f} days."),
                  verdict="breaks", metric=per, table=t,
                  changed=[("E3 free fake failures", "~1,220 fees/day to attacker", f"0 unverified; {num(per)}/colluder/day verified")])


@question("E4", "market", "Payers marking uses failed, under the earned refund right",
          "How many honest payers lose the right, and what can a cheater avoid?",
          ["refund51.max_fail_rate", "refund51.min_lines", "fees.split"], "share of fees a payer with the right can avoid",
          "<= 25% (Lean bound, A23)", source=SRC + "; Lean refund_avoidance_bounded")
def refund_fail_marking(P: Params) -> Result:
    r = m51.fail_marking_draft51(T=P["refund51.max_fail_rate"], min_lines=P["refund51.min_lines"],
                   holder_share=SPLITS[P["fees.split"]][2])
    a, b, c = r["honest_lose_right_at_20_50_500"]
    return Result(answer=(f"Fresh wallets get nothing free. Honest payers losing the right: {pct(a, 1)} at 20 lines, {pct(b, 1)} at 50, "
                          f"{pct(c, 1)} at 500. Shading just under 25% avoids {pct(r['B_share_avoided'])} (paper: about 17%). "
                          f"Padding with free self-paid lines avoids {pct(r['C_share_of_foreign_fees_avoided'])} of what it owes "
                          f"others: the bound holds on its own lines, not on others'."),
                  verdict="breaks", metric=r["C_share_of_foreign_fees_avoided"],
                  changed=[("E4 careful cheater avoids", "18% (T=25%, no M1)", f"{pct(r['B_share_avoided'])} shading, "
                                                                                f"{pct(r['C_share_of_foreign_fees_avoided'])} padding")])


@question("E5", "market", "Withholding holders under Draft 51 (moved off the ring)",
          "Does stepping withholders off the ring keep routes alive, and what does re-entry cost a seat attacker?",
          ["refund51.min_lines", "seats.evict_max_epochs"], "routes dead on day 30, 30% withholding, EVICT rule", "0%",
          source=SRC + " (EVICT rows = Draft 51 rule)")
def withholding_holders(P: Params) -> Result:
    re_entry = 3 * id_cost(P, "refund", True, sponsored=False)
    return Result(answer=(f"Yes in simulation: the EVICT rows of E5 (the Draft 51 rule) keep 100% of routes alive even with 30% "
                          f"withholding or a targeted 3-of-5. A withholder is out for 1, 2, 4 up to 32 epochs; an attacker re-enters "
                          f"with fresh recorded ids (new random positions) for about {usd(re_entry)} per 3 seats when records are "
                          f"self-paid, so eviction slows a seat attacker but does not price it out. E5 used true serve rates; the "
                          f"rule uses receipts, which a 3-withholder set does not produce (stated in RESULTS.md)."),
                  verdict="holds", metric=0.0)


@question("E6", "market", "Holding economics by split",
          "With no cost floor, which routes attract holders under each split?",
          ["fees.split"], "fetches covered by holders at holder cost 0.01 fee units per route-day", ">= 90%", source=SRC)
def holding_by_split(P: Params) -> Result:
    rows = []
    rng = random.Random(600)
    R, s, total = 100_000, 1.1, 1_000_000
    z = [1 / (k ** s) for k in range(1, R + 1)]
    Z = sum(z)
    traffic = [total * x / Z for x in z]
    prices = [rng.lognormvariate(0, 0.7) for _ in range(R)]
    res = {}
    for split in SPLITS:
        h = SPLITS[split][2]
        for cost in (0.001, 0.01, 0.1, 1.0):
            held = cov = 0.0
            for t, p in zip(traffic, prices):
                if t * p * h / 3 * (3 / 5) >= cost:
                    held += 1
                    cov += t
            rows.append((split, cost, pct(held / R), pct(cov / total)))
            res[(split, cost)] = cov / total
    cur = res[(P["fees.split"], 0.01)]
    return Result(answer=(f"Under 60/30/10, 99% of fetches have holders at 0.01 fee units per route-day (E6). Under 60/30/5/5 or "
                          f"60/35/5 the holder share is zero, so no route attracts a holder and threshold keys have nobody to "
                          f"hold them: those splits need a different holding design. Current split {P['fees.split']}: {pct(cur)}."),
                  verdict="holds" if cur >= 0.9 else "breaks", metric=cur,
                  table=table(["split", "holder cost / route-day (fee units)", "routes held", "fetches covered"], rows))


@question("E7", "market", "Trial-credit farming with the $5 deposit",
          "Does the $5 eligibility deposit stop a farmer crowding out newcomers?",
          ["pledge.deposit_usd", "identity.capital_apr"], "farmer net per day at 1,000 ids/day", "<= 0", source=SRC)
def trial_credit_farming(P: Params) -> Result:
    rows = m51.trial_credit_draft51(deposit=P["pledge.deposit_usd"], apr=P["identity.capital_apr"])
    t = table(["farmer ids/day", "honest newcomers served", "farmer collects", "write cost", "capital locked",
               "carry/day", "net/day"],
              [(r["ids_per_day"], pct(r["honest_served"]), usd(r["collects"]), usd(r["cost_writes"]), usd(r["capital"]),
                usd(r["carry_per_day"]), usd(r["net"])) for r in rows])
    top = rows[-1]
    return Result(answer=(f"No. The deposit is refundable, so it costs the farmer only carry: {usd(top['carry_per_day'])} a day on "
                          f"{usd(top['capital'])} locked. It still nets {usd(top['net'])} a day and only {pct(top['honest_served'])} "
                          f"of honest newcomers get credits."),
                  verdict="breaks", metric=top["net"], table=t,
                  changed=[("E7 farmer net/day at 1,000 ids", "$12.17", usd(top["net"]))])


@question("E9", "market", "Review farm price at Draft 51's fee",
          "What is one verified colluder worth to a rival per day, at a cent a fetch? (Paper: about 30 fees, about $0.30.)",
          ["fees.fee_usd"], "fees per colluder per day (E9 range)", "paper says about 30", source=SRC)
def review_farm_price(P: Params) -> Result:
    lo, hi = 1097 / 20, 581 / 10
    lo2 = 585 / 20
    return Result(answer=(f"E9 gives {lo2:.0f} to {hi:.0f} fees per colluder per day ({usd(lo2 * P['fees.fee_usd'])} to "
                          f"{usd(hi * P['fees.fee_usd'])} at {usd(P['fees.fee_usd'])}): the paper quotes the low end. At v = 30% "
                          f"verified, 10 colluders take half the picks, about 58 fees each."),
                  verdict="breaks (paper understates by up to 2x)", metric=hi)
