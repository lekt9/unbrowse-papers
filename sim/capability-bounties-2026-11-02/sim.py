"""Capability bounties under spec §80: launch sponsorship and agent commitments.

Daily steps (one epoch = one day) over the 12-month sponsorship phase and the year after.
Protocol numbers are read from protocol/params.toml and the UNB planning price and call price
from calc/params.toml, so they cannot drift. Every other input is an ASSUMPTION, listed in
ASSUMED below and in README.md. Nothing here is measured or a forecast.

    python3 -I sim/capability-bounties-2026-11-02/sim.py            # writes results.json, tables.md
"""
import json
import os
import random
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
with open(os.path.join(ROOT, "protocol", "params.toml"), "rb") as fh:
    P = tomllib.load(fh)
with open(os.path.join(ROOT, "calc", "params.toml"), "rb") as fh:
    C = tomllib.load(fh)


def p(sec, key):
    return P[sec][key]["v"]


def calc(sec, key):
    return C[sec][key]["v"]


# protocol (proposed or launch values, spec §80)
CONTRIB, SITE, SERVER, BURN, PLATFORM = (p("fees", k) for k in ("contributor", "website", "server", "burn", "platform"))
SB, SP = p("bounty", "sponsor_builder"), p("bounty", "sponsor_payer")
CAP_CAP, CAP_DAY = p("bounty", "phase1_reward"), p("bounty", "phase1_daily")
PHASE_DAYS = round(p("bounty", "phase1") * 365 / 12)
REL, WEIGHT = p("bounty", "release_multiple"), p("bounty", "sponsored_weight")
B_BUILDER, B_PLATFORM = p("bounty", "builder"), p("bounty", "platform")
POOL_FEE = p("pool", "fee")
VEST = p("claims", "vest")
RESERVE = p("supply", "total") * p("allocation", "reserve")

# calculator inputs (DOCUMENTED there, model inputs only)
UNB0 = calc("supply", "launch_price")      # $ per UNB, planning value
FEE = calc("fees", "fee_usd")              # $ per call, illustrative (spec §77: no suggested price)

ASSUMED = {
    "days": 730,
    "new_caps_per_day": 20,          # new capabilities listed a day, steady
    "paid_calls_per_day": 20_000,    # steady honest paid passed calls a day, network-wide
    "zipf_s": 0.9,                   # demand over capabilities (calc demand.web_zipf_s)
    "farm_caps": 200,                # capabilities a farmer lists on foreign domains (one wallet each)
    "farm_calls_per_cap_day": 200,   # fake sponsored calls per farmed capability a day
    "commit_usd": 20.0,              # each honest commitment
    "commits_per_day": 10,           # honest commitments posted a day, on random new capabilities
    "commit_deadline_days": 90,
    "seeds": 8,
}


def price_path(kind, days):
    """$ per UNB each day. flat; crash = -80% linear over the first 180 days then flat."""
    if kind == "flat":
        return [UNB0] * days
    if kind == "crash80":
        return [UNB0 * (1 - 0.8 * min(1.0, d / 180)) for d in range(days)]
    raise ValueError(kind)


def run(kind, farmer, seed, a=ASSUMED):
    rng = random.Random(seed)
    days = a["days"]
    price = price_path(kind, days)
    caps = []                # per capability: [born, sponsored_unb, honest_weight, is_farm]
    out = dict(reserve_unb=0.0, honest_sponsor_usd=0.0, honest_sponsor_unb=0.0, farm_sponsor_unb=0.0,
               farm_sponsor_usd_at_pay=0.0, farm_sponsor_usd_at_vest=0.0, farm_spent_usd=0.0,
               farm_back_usd_fees=0.0, days_daily_cap_bound=0, caps_hit_cap=0, sponsored_calls=0,
               calls=0, commits=0, released=0, refunded=0, released_usd=0.0)
    commits = []             # [cap index, usd, posted, deadline, counted]
    by_cap = {}              # cap index -> open commitments on it
    farm_ids = []
    cum = []                 # cumulative honest demand weight
    honest_rank = 0
    def add(cap):
        caps.append(cap)
        cum.append((cum[-1] if cum else 0.0) + cap[2])
    for d in range(days):
        for _ in range(a["new_caps_per_day"]):
            honest_rank += 1
            add([d, 0.0, 1.0 / honest_rank ** a["zipf_s"], False])
        if farmer and d == 0:
            for _ in range(a["farm_caps"]):
                farm_ids.append(len(caps))
                add([d, 0.0, 0.0, True])
        # honest calls: Zipf weight by listing order (earlier capabilities draw more demand)
        n = len(caps)
        day_left = CAP_DAY if d < PHASE_DAYS else 0.0
        sponsored_unb_per_call = (SB + SP) * FEE / price[d]
        # sample honest calls in bulk: multinomial via expected counts + Poisson noise
        calls_by_cap = {}
        for i in rng.choices(range(n), cum_weights=cum, k=a["paid_calls_per_day"] // 20):
            calls_by_cap[i] = calls_by_cap.get(i, 0) + 20
        if farmer:
            for i in farm_ids:
                calls_by_cap[i] = calls_by_cap.get(i, 0) + a["farm_calls_per_cap_day"]
        order = list(calls_by_cap.items())
        rng.shuffle(order)   # claims arrive in random order against the daily cap
        for i, k in order:
            cap = caps[i]
            out["calls"] += k
            if cap[3]:
                out["farm_spent_usd"] += k * FEE
                out["farm_back_usd_fees"] += k * FEE * (CONTRIB + SERVER)
            room_cap = max(0.0, CAP_CAP - cap[1])
            n_sp = 0
            if day_left > 0 and room_cap > 0:
                n_sp = min(k, int(min(room_cap, day_left) // sponsored_unb_per_call))
            unb = n_sp * sponsored_unb_per_call
            cap[1] += unb
            day_left -= unb
            out["reserve_unb"] += unb
            out["sponsored_calls"] += n_sp
            if cap[1] >= CAP_CAP - sponsored_unb_per_call and room_cap > 0 and cap[1] - unb < CAP_CAP - sponsored_unb_per_call:
                out["caps_hit_cap"] += 1
            if cap[3]:
                out["farm_sponsor_unb"] += unb
                out["farm_sponsor_usd_at_pay"] += unb * price[d]
                out["farm_sponsor_usd_at_vest"] += unb * price[min(days - 1, d + VEST)]
            else:
                out["honest_sponsor_unb"] += unb
                out["honest_sponsor_usd"] += unb * price[d]
            # counted volume toward commitments on this capability (others' calls)
            if by_cap.get(i):   # only the oldest open commitment counts it (R8.30: volume is consumed)
                by_cap[i][0][4] += (n_sp * WEIGHT + (k - n_sp)) * FEE
        if day_left <= 0 and d < PHASE_DAYS:
            out["days_daily_cap_bound"] += 1
        # commitments: honest agents commit to random young capabilities
        for _ in range(a["commits_per_day"]):
            lo = max(0, n - a["new_caps_per_day"] * 30)
            i = rng.randrange(lo, n)
            if caps[i][3]:
                continue
            c = [i, a["commit_usd"], d, d + a["commit_deadline_days"], 0.0]
            commits.append(c)
            by_cap.setdefault(i, []).append(c)
            out["commits"] += 1
        still = []
        for c in commits:
            # posting order on a capability: counted volume above one release carries to the next (R8.30)
            if c[4] >= REL * c[1]:
                out["released"] += 1
                out["released_usd"] += c[1]
                rest = c[4] - REL * c[1]
                by_cap[c[0]].remove(c)
                if by_cap[c[0]]:
                    by_cap[c[0]][0][4] += rest
            elif d >= c[3]:
                out["refunded"] += 1
                by_cap[c[0]].remove(c)
            else:
                still.append(c)
        commits = still
    out["farm_net_usd_at_pay"] = out["farm_back_usd_fees"] + out["farm_sponsor_usd_at_pay"] - out["farm_spent_usd"]
    out["farm_net_usd_at_vest"] = out["farm_back_usd_fees"] + out["farm_sponsor_usd_at_vest"] - out["farm_spent_usd"]
    out["reserve_share"] = out["reserve_unb"] / RESERVE
    out["farm_share_of_sponsorship"] = out["farm_sponsor_unb"] / out["reserve_unb"] if out["reserve_unb"] else 0.0
    return out


def wash_table():
    """Per fake dollar, what each attacker gets back (USDC at the value paid). Mirrors formal/UnbEconomy.lean §12."""
    rows = []
    foreign = CONTRIB + SERVER + SB + SP
    rows.append(("sponsored self-pay, foreign domain (route + server + payer)", foreign, 1 - foreign))
    rows.append(("same, attacker is also the platform", foreign + PLATFORM, 1 - foreign - PLATFORM))
    own = CONTRIB + SERVER + (SB + SP) + (SITE - (SB + SP))
    rows.append(("own site, sponsored before claiming, escrow netted (R8.33)", own, 1 - own))
    rows.append(("own site, no deduction (counterfactual)", CONTRIB + SERVER + SB + SP + SITE, 1 - (CONTRIB + SERVER + SB + SP + SITE)))
    gain = (1 - POOL_FEE) * B_BUILDER
    rel = []
    lu = 1 - CONTRIB - SERVER
    ls = 1 - CONTRIB - SERVER - SB - SP
    rel.append(("release C, unsponsored fake volume, foreign domain", REL, REL * lu, gain))
    rel.append(("release C, sponsored fake volume, foreign domain", REL / WEIGHT, REL / WEIGHT * ls, gain))
    lo = 1 - CONTRIB - SERVER - SITE
    rel.append(("release C, own site, unsponsored (OPEN hole)", REL, REL * lo, gain))
    rel.append(("release C, same with released commitments netted from escrow (not adopted)", REL, REL * lo + min(REL * SITE, 1.0), gain))
    return rows, rel


def summarize(xs):
    xs = sorted(xs)
    m = sum(xs) / len(xs)
    return {"mean": m, "p5": xs[max(0, int(0.05 * len(xs)))], "p95": xs[min(len(xs) - 1, int(0.95 * len(xs)))]}


def main():
    res = {"assumed": ASSUMED, "protocol": {"sponsor_builder": SB, "sponsor_payer": SP, "cap_per_capability_unb": CAP_CAP,
           "cap_per_day_unb": CAP_DAY, "phase_days": PHASE_DAYS, "release_multiple": REL, "sponsored_weight": WEIGHT,
           "pool_fee": POOL_FEE, "vest_epochs": VEST, "reserve_unb": RESERVE},
           "calc_inputs": {"unb_price_usd": UNB0, "call_price_usd": FEE}, "scenarios": {}}
    for kind in ("flat", "crash80"):
        for farmer in (False, True):
            name = f"{kind}|{'farmer' if farmer else 'honest'}"
            runs = [run(kind, farmer, s) for s in range(ASSUMED["seeds"])]
            res["scenarios"][name] = {k: summarize([r[k] for r in runs]) for k in runs[0]}
    rows, rel = wash_table()
    res["wash"] = [{"case": c, "back_per_dollar": b, "loss_per_dollar": l} for c, b, l in rows]
    res["release"] = [{"case": c, "fake_volume_per_C": v, "loss_per_C": l, "builder_gain_per_C": g} for c, v, l, g in rel]
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    L = ["# Capability bounties: tables (generated by sim.py; modelled on assumed inputs, not measured)", ""]
    L.append(f"UNB at ${UNB0} (calc planning value), call price ${FEE} (calc model input), {ASSUMED['paid_calls_per_day']:,} honest paid passed calls a day, {ASSUMED['new_caps_per_day']} new capabilities a day, {ASSUMED['seeds']} seeds. crash80 = UNB falls 80% linearly over days 0-180.")
    L.append("")
    L.append("| Scenario | Reserve UNB drawn (mean) | Share of reserve | Days daily cap bound | Sponsored calls | Farm share of sponsorship | Farm net $ at pay | Farm net $ at vest | Commitments released / refunded |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for name, sc in res["scenarios"].items():
        g = lambda k: sc[k]["mean"]
        L.append(f"| {name} | {g('reserve_unb'):,.0f} | {g('reserve_share'):.1%} | {g('days_daily_cap_bound'):.0f} | {g('sponsored_calls'):,.0f} of {g('calls'):,.0f} | {g('farm_share_of_sponsorship'):.1%} | {g('farm_net_usd_at_pay'):,.0f} | {g('farm_net_usd_at_vest'):,.0f} | {g('released'):.0f} / {g('refunded'):.0f} |")
    L += ["", "| Wash case (per fake dollar) | Back | Lost |", "|---|---|---|"]
    for c, b, l in rows:
        L.append(f"| {c} | {b:.2f} | {l:.2f} |")
    L += ["", "| Commitment release case (per $1 committed) | Fake volume | Attacker's loss | Builder gain | Net |", "|---|---|---|---|---|"]
    for c, v, l, g in rel:
        L.append(f"| {c} | {v:.2f} | {l:.3f} | {g:.3f} | {g - l:+.3f} |")
    with open(os.path.join(HERE, "tables.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
