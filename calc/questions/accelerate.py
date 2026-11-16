"""Accelerating adoption while staying secure, V19 (PROPOSED analysis). calc/accelerate.py; calc/ECONOMY.md §7."""
from .. import accelerate as A
from ..fmt import table, usd
from ..registry import question, Result

SRC = "calc/accelerate.py (growth core of headline.flywheel_path, fees only); calc/params.toml [growth] (prod telemetry), [accel]"
KEYS = ["growth.churn_month", "growth.share_rate", "growth.referral_month", "growth.inflow_month", "accel.seed_sites",
        "accel.fleet_agents", "accel.calls_mult", "fees.fee_usd"]
LOOPS = {"growth.churn_month": 0.3, "growth.share_rate": 0.8}
STEPS = {"accel.seed_sites": 10_000, "accel.fleet_agents": 1_000}
PLANS = [("baseline (telemetry, 26 Oct 2026)", {}),
         ("retention: churn 92% -> 30% a month", {"growth.churn_month": 0.3}),
         ("sharing by default: 21.7% -> 80% of learns", {"growth.share_rate": 0.8}),
         ("seed 10,000 top sites with bounty stakes", {"accel.seed_sites": 10_000}),
         ("partner fleets: 1,000 agents that stay", {"accel.fleet_agents": 1_000}),
         ("referrals: 1.2% -> 5% a month", {"growth.referral_month": 0.05}),
         ("default web tool: 3x calls per agent", {"accel.calls_mult": 3.0}),
         ("loops: retention + sharing", LOOPS),
         ("steps: seeding + fleets", STEPS),
         ("loops + steps", {**LOOPS, **STEPS}),
         ("loops + steps + 3x calls", {**LOOPS, **STEPS, "accel.calls_mult": 3.0}),
         ("the same with churn at 15%", {**LOOPS, **STEPS, "accel.calls_mult": 3.0, "growth.churn_month": 0.15})]
SECURITY = [
    ("Retention and activation", "product work; no protocol rule changes, so no new attack surface"),
    ("Sharing by default", "decided (spec §70.1); signed-in routes stay local, the detector runs before listing (R6.36), "
                           "a leak forfeits the leaker's bond"),
    ("Seeding top sites with bounty stakes", "the founder posts as an ordinary holder, disclosed (R8.12, R11.13); only the "
     "poster's named call releases (R8.26); self-dealing loses at least 10% (Unb.bounty_self_dealing_loses); no reserve to "
     "drain. 10,000 sites at the 1,000-UNB minimum lock 10M UNB, 1% of supply"),
    ("Partner fleets (primary indexers)", "their calls are real USDC; paying your own routes always loses (V6, "
     "UnbPool.wash_pool_never_free); the S-curve multiplier only on earned stake (V18); picks read results, not stake "
     "(R5.21); watch concentration (R11.14)"),
    ("Default web tool, more calls", "serving budgets and rate limits (spec §82), agent keys under the wallet's caps"),
    ("Referrals", "fund them only from Unbrowse's platform share on the referred wallet's paid use (off chain): a "
     "self-referral then returns at most 5% while paying yourself loses at least 10% (§4.7), so it never pays"),
    ("Not to use", "token faucets, airdrops or subsidised calls (retired, spec §76; the one exception is the owner's capped USDC sign-up grant, spec §106; farmed: up to 66% of airdrops sold, "
     "incentive volume ran 10-100x real demand, COMPARABLES.md §9); FOMO marketing (V14: volatility, no gain in use); "
     "early multipliers open to all stakers (V12, V18: they pay snipers)"),
]


@question("V19", "economy", "Accelerating adoption: which levers pull the S-curve forward, and what each costs in security",
          "On the two-sided growth model calibrated to prod telemetry, with contributors paid from fees only, which levers "
          "bring paid use to $10k and $100k a month soonest, and can each be pulled without opening an attack?",
          KEYS, "months to $100k a month of paid use with loops + steps + 3x calls", "<= 36",
          margin=lambda P: 36 - (A.milestones(A.path(P.with_({**LOOPS, **STEPS, "accel.calls_mult": 3.0})))["to_100k"] or 99),
          source=SRC, assumptions=["$0.01 a call (fees.fee_usd, a model input: the client suggests no price, spec §77); "
                                   "48 months"])
def v19(P):
    rows = []
    res = {}
    for name, o in PLANS:
        p = A.path(P.with_(o))
        r = A.milestones(p)
        pd = p["paid"]
        g = (pd[-1] / pd[11]) ** (1 / (len(pd) - 12)) - 1 if pd[11] > 0 else 0.0
        res[name] = r
        rows.append([name, usd(r["paid_m12"]), usd(r["paid_m24"]), usd(r["paid_m48"]), r["to_10k"] or "never",
                     r["to_100k"] or "never", f"{100 * g:.1f}%"])
    t = table(["lever", "paid m12", "paid m24", "paid m48", "month to $10k/mo", "month to $100k/mo",
               "growth a month, m12-48"], rows)
    t += "\n\n" + table(["lever", "security"], SECURITY)
    best = res["loops + steps + 3x calls"]
    loops, steps = res["loops: retention + sharing"], res["steps: seeding + fleets"]
    return Result(
        answer=(f"Fix the loops first, then add steps. Today 92% of users leave each month, so nothing compounds: paid "
                f"use is {usd(res['baseline (telemetry, 26 Oct 2026)']['paid_m48'])} a month at month 48. Retention and "
                f"sharing change the growth rate (loops alone: {usd(loops['paid_m48'])} at month 48); seeding top sites "
                f"with bounty stakes and partner fleets only lift the level ({usd(steps['paid_m48'])} alone), and referrals "
                f"barely move while churn is high. Together, loops and steps with agents calling 3x as often reach $10k a "
                f"month in month {best['to_10k']} and $100k in month {best['to_100k']}: that is forcing the S-curve. None "
                f"of these levers needs a new incentive that can be farmed: retention and default tools are product work, "
                f"sharing is decided, bounty seeding and fleets run on rules already proved (self-dealing loses, paying "
                f"yourself loses, the multiplier only on earned stake), and referrals stay safe if paid from the platform "
                f"share. The accelerants to avoid are the ones the comparables show get farmed: faucets, airdrops, "
                f"subsidised calls and FOMO."),
        verdict=f"holds with loops + steps + depth reaching $100k a month in month {best['to_100k']}",
        metric=best["to_100k"] or 99, table=t)
