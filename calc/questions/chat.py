"""Q1-Q7: Lewis's questions from the 26 Oct 2026 chat."""
import math
import statistics as st

from ..headline import (SPLITS, bond_attack_cost, cold_start, issuance_deadline, issuance_path, pay_swap, pledge_path,
                        price_path, seat_capture, seats_needed)
from ..models.fees import company_revenue
from ..models.identity import id_cost
from ..models.paths import buyer_cost_series, demand_curve, gbm_paths, trigger_month
from ..models.pool import accumulate
from ..fmt import num, pct, table, usd
from ..registry import question, Result
from ..headline import map_peak, map_routes, map_sites
from .map import MAP_PARAMS, POINTS, fmt_month, first_month, growth_note


# ------------------------------------------------------------ Q1
def _q1_rows(P):
    pd, imp, crash = P["attack.p_detect"], P["attack.attack_price_impact"], P["shock.crash"]
    inc = P["attack.route_income_usd"]
    bond_list = max(P["pledge.list_floor_usd"], P["pledge.k_months"] * inc)
    gain_list = P["attack.fraud_gain_months"] * inc
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"])
    seat_bond = m * P["seats.seat_bond_usd"]
    carry = seat_bond * P["identity.capital_apr"] * P["attack.hold_months"] / 12
    ps = P["attack.p_detect_seat"]
    rows = []

    def row(name, bond, p, gain, extra=0.0, note=""):
        c = {u: bond_attack_cost(bond, p, imp, u) + extra for u in ("usdc", "unb")}
        c["hedged"] = bond_attack_cost(bond, p, imp, "unb", True) + extra
        c["crash"] = bond_attack_cost(bond, p, imp, "unb", False, crash) + extra
        rows.append((name, bond, gain, c, note))

    row("Fraud on a paid listing (credential in body, conflicting bodies)", bond_list, pd, gain_list)
    row(f"Seat capture, bond variant ({m} seats)", seat_bond, ps, math.nan, carry,
        "not provable fraud, so nothing burns; cost is carry")
    row("Withholding as a holder", P["pledge.hold_floor_usd"], 0.0, math.nan, 0.0, "breakage is not fraud (§9)")
    row("Self-payment on own route, site, holders", 0.0, 0.0, math.nan, 0.0, "loss 0 (A16, wash_own_everything)")
    row("Sybil identity ($5 deposit)", P["pledge.deposit_usd"], 0.0, math.nan,
        P["pledge.deposit_usd"] * P["identity.capital_apr"] * 30 / 365, "refundable; carry only")
    return rows


@question("Q1", "chat", "Does a native token secure anything a USDC bond does not?",
          "For each attack a bond is meant to stop, what does the attacker pay with the bond in USDC vs UNB, "
          "at today's price and after an 80% fall?",
          ["attack.p_detect", "attack.attack_price_impact", "attack.route_income_usd", "attack.fraud_gain_months",
           "attack.p_detect_seat", "shock.crash", "seats.seat_bond_usd", "seats.honest_seats", "identity.capital_apr"],
          "attacker expected cost with a UNB bond after -80%, divided by the same with USDC (fraud row)",
          "> 1 means UNB secures more", assumptions=[
              "A UNB bond posted before a crash is worth 20% until it refills from the withheld half (S6).",
              "An unhedged attacker also loses `attack_price_impact` on any UNB it still holds when the attack is public; "
              "with a lending market it can short and gain that instead."],
          margin=lambda P: _q1_ratio(P) - 1, knobs=[("attack.attack_price_impact", 0.0, 0.9), ("shock.crash", -0.9, 0.0)],
          source="chat 26 Oct")
def q1(P):
    rows = _q1_rows(P)
    t = table(["attack", "bond", "attacker gain", "USDC", "UNB today", "UNB hedged", "UNB after -80%", "note"],
              [(n, usd(b), usd(g) if g == g else "-", usd(c["usdc"]), usd(c["unb"]), usd(c["hedged"]), usd(c["crash"]), note)
               for n, b, g, c, note in rows])
    r = _q1_ratio(P)
    fraud = rows[0][3]
    return Result(
        answer=(f"No. The only attack a bond can punish is provable fraud, and there the UNB bond costs the attacker "
                f"{usd(fraud['unb'])} against {usd(fraud['usdc'])} in USDC today (the extra is the attacker's own loss "
                f"on the price drop its attack causes), {usd(fraud['hedged'])} if it can short UNB, and "
                f"{usd(fraud['crash'])} after an 80% fall ({pct(r)} of USDC). Seat capture, withholding, self-payment and "
                f"Sybil deposits burn nothing in either unit, so the unit does not matter there. A native token adds "
                f"price risk to every honest bonder and secures less exactly when the price is low."),
        verdict="breaks", metric=r, table=t,
        numbers=[("UNB/USDC cost after -80%", pct(r)), ("UNB/USDC cost today, unhedged", pct(fraud["unb"] / fraud["usdc"])),
                 ("UNB/USDC cost today, hedged", pct(fraud["hedged"] / fraud["usdc"]))])


def _q1_ratio(P):
    c = _q1_rows(P)[0][3]
    return c["crash"] / c["usdc"] if c["usdc"] else math.nan


# ------------------------------------------------------------ Q2
def _iss(P, **over):
    swap, sell = pay_swap(P)
    kw = dict(months=36, depth_usd=P["pool.depth_usd"], p0=P["supply.launch_price"], schedule="capped_decay",
              monthly0=P["issuance.monthly0_unb"], decay=P["issuance.decay"], cap=P["issuance.cap_unb"],
              per_paid_usd=P["issuance.per_paid_usd"], seller_share=P["issuance.seller_share"],
              demand_start=P["demand.start_usd_month"], arrival=P["demand.arrival_month"],
              growth=P["demand.growth_month"], earner_sell=sell,
              site_unclaimed_share=1 - P["market.site_claim_rate"], fee=P["fees.pool_fee"], swap_share=swap)
    kw.update(over)
    return kw


@question("Q2", "chat", "'A token creates value out of nothing': how much can issuance fund before revenue?",
          "With issuance, how many dollars can earners be paid before paid demand exists, and how long until paid "
          "demand must arrive before holders' selling outruns it? Helium-style failure vs success.",
          ["issuance.monthly0_unb", "issuance.decay", "issuance.cap_unb", "issuance.seller_share", "pool.depth_usd",
           "supply.launch_price", "demand.start_usd_month", "demand.arrival_month", "demand.growth_month",
           "market.earner_sell_share", "fees.unit"],
          "lowest price in 36 months as a multiple of launch", ">= 0.2 (no 80% fall)",
          assumptions=["Issuance is sold into the one UNB/USDC pool; nobody else brings dollars except paid demand. "
                       "With fees.unit = usdc (spec §41) only the burn share of paid demand buys UNB.",
                       "Draft 51's constitution forbids minting after launch (§7); this tests the proposal, not the paper."],
          margin=lambda P: issuance_path(**_iss(P))["min_price"] - 0.2,
          knobs=[("demand.arrival_month", 0, 36), ("demand.growth_month", 0.0, 0.5), ("issuance.monthly0_unb", 1e6, 5e7),
                 ("pool.depth_usd", 1e4, 1e6)], source="chat 26 Oct")
def q2(P):
    base = issuance_path(**_iss(P))
    fail = issuance_path(**_iss(P, arrival=0, growth=0.0))
    succ = issuance_path(**_iss(P, arrival=3, demand_start=2000, growth=0.25))
    none = issuance_path(**_iss(P, schedule="none"))
    dl = issuance_deadline(**_iss(P))
    rows = []
    for name, r in (("default", base), ("Helium-style: demand stays at start", fail),
                    ("success: $2k/mo from month 3, +25%/mo", succ), ("Draft 51: no issuance", none)):
        bound = P["pool.depth_usd"] + r["demand_swapped"] * (1 - P["fees.pool_fee"])
        rows.append((name, usd(r["raised_usd"]), usd(bound), num(r["minted_unb"] / 1e6, 0) + "M",
                     f"{r['min_price']:.2f}x", f"{r['final_price']:.2f}x"))
    t = table(["case", "$ paid to issuance sellers", "ceiling: pool USDC + buyers' $", "UNB minted",
               "lowest price", "price at 36 mo"], rows)
    return Result(
        answer=(f"Issuance moves dollars, it does not make them. Over 36 months sellers of new UNB raise "
                f"{usd(base['raised_usd'])}, and that can never exceed the pool's USDC plus what buyers bring "
                f"({usd(P['pool.depth_usd'] + base['demand_swapped'])}): it is paid by the LP and by later buyers. "
                f"In the Helium-style case (demand stays at {usd(P['demand.start_usd_month'])}/month) the price ends at "
                f"{fail['final_price']:.2f}x launch. With the default schedule, paid demand must start growing by month "
                f"{dl} or the price falls 80% before it arrives."),
        verdict=f"depends on paid demand arriving by month {dl}" if dl >= 0 else "breaks",
        metric=base["min_price"], table=t,
        numbers=[("deadline month for demand", str(dl)), ("raised by issuance", usd(base["raised_usd"])),
                 ("Helium-style final price", f"{fail['final_price']:.2f}x")])


# ------------------------------------------------------------ Q3
@question("Q3", "chat", "Can locked, issued starter grants secure early routes?",
          "Locked starter grants as day-1 bonds: attack cost and gain on never-paid routes, and grant farming by "
          "Sybils with and without a record requirement.",
          ["attack.never_paid_gain_usd", "attack.p_detect", "fees.fee_usd", "refund.min_lines", "identity.personhood_usd",
           "pledge.deposit_usd", "identity.capital_apr", "identity.sponsor_budget_day"],
          "width of the grant window [deter, farm-proof] in dollars", "> 0 (some grant both deters and is not farmed)",
          assumptions=["A grant deters fraud only through what the attacker loses if it burns: its value when it would "
                       "unlock. A grant that never unlocks deters nothing.",
                       "A grant is farmed when its unlock value exceeds the cost of one more identity."],
          margin=lambda P: _q3(P)["window"]["refund_self"],
          knobs=[("attack.never_paid_gain_usd", 0.1, 100), ("attack.p_detect", 0.1, 1.0)], source="chat 26 Oct")
def q3(P):
    r = _q3(P)
    rows = [(k, usd(r["idc"][k]), usd(r["deter"]), "yes" if r["window"][k] > 0 else "no",
             usd(r["farm_day"][k]) + "/day") for k in r["idc"]]
    t = table(["identity rule", "cost of one more id", "grant needed to deter", "window exists",
               "farm income at deter level, sponsored ids"], rows)
    w = r["window"]
    return Result(
        answer=(f"No. To deter a {usd(P['attack.never_paid_gain_usd'])} fraud on a never-paid route the grant must be "
                f"worth at least {usd(r['deter'])} when it unlocks; any grant worth more than one extra identity is farmed. "
                f"An identity with a record costs {usd(r['idc']['refund_self'])} when the record is self-paid (own routes, "
                f"own 3 domains, own holders lose nothing, A16) and {usd(r['idc']['refund_paid'])} when paid to others; only "
                f"personhood ({usd(r['idc']['personhood'])}) leaves a window. A grant that never unlocks costs the attacker "
                f"nothing to burn, so it secures nothing."),
        verdict="breaks" if w["refund_self"] <= 0 else "holds", metric=w["refund_self"], table=t,
        numbers=[("grant to deter", usd(r["deter"])), ("id cost, self-paid record", usd(r["idc"]["refund_self"]))])


def _q3(P):
    deter = P["attack.never_paid_gain_usd"] / P["attack.p_detect"]
    idc = {"none": id_cost(P, "none"), "refund_self": id_cost(P, "refund", True),
           "refund_paid": id_cost(P, "refund", False), "personhood": id_cost(P, "personhood")}
    ids_day = P["identity.sponsor_budget_day"] / (P["identity.sponsored_writes"] * P["gas.write_usd"])
    window = {k: v - deter for k, v in idc.items()}
    farm = {k: max(0.0, deter - v) * ids_day for k, v in idc.items()}
    return {"deter": deter, "idc": idc, "window": window, "farm_day": farm}


# ------------------------------------------------------------ Q4
def _q4(P, reprice=None):
    out = {}
    rp = P["fees.reprice_days"] if reprice is None else reprice
    for kind in ("crash", "pump", "crash_recover"):
        path = price_path(kind, crash=P["shock.crash"], pump=P["shock.pump"])
        for mode in ("usd_anchored", "unb_proportional"):
            for quote in ("unb", "usd_quoted"):
                r = pledge_path(path, mode, quote, P["pledge.k_months"], P["pledge.list_floor_usd"],
                                P["pledge.withheld_share"], P["attack.route_income_usd"] / 30, rp,
                                P["attack.fraud_gain_months"])
                base = r["liquid_usd"][0]
                after = r["liquid_usd"][30:90]
                out[(kind, mode, quote)] = {
                    "min_ratio": min(r["ratio"]), "short_days": r["short_days"],
                    "liquid_60d": sum(after) / (base * len(after)) if base else math.nan,
                    "locked_x": r["locked_unb"][-1] / r["locked_unb"][0], "released": r["released_unb"]}
    return out


@question("Q4", "chat", "Bond = k x trailing 30-day UNB earnings, all in UNB",
          "Does a bond sized in UNB from trailing UNB earnings keep attack cost/gain above 1 across price paths, remove "
          "the S6 re-trigger, and lock more UNB in a crash when buyers are quoted in USD?",
          ["pledge.k_months", "pledge.withheld_share", "pledge.list_floor_usd", "fees.reprice_days", "shock.crash",
           "shock.pump", "attack.route_income_usd", "attack.fraud_gain_months"],
          "lowest bond/gain ratio after a crash, proportional bond, contributors repricing", ">= 1",
          assumptions=["Gain = one month of the route's income at current prices; ratio ignores detection odds "
                       "(multiply by p_detect for expected cost).",
                       "UNB-quoted fees are repriced to the price `reprice_days` ago (the paper's recovery mechanism)."],
          margin=lambda P: _q4(P)[("crash", "unb_proportional", "unb")]["min_ratio"] - 1,
          knobs=[("pledge.k_months", 0.5, 10), ("fees.reprice_days", 1, 120), ("shock.crash", -0.95, -0.1)],
          source="chat 26 Oct")
def q4(P):
    r = _q4(P)
    frozen = _q4(P, reprice=10 ** 6)
    rows = []
    for (kind, mode, quote), v in r.items():
        rows.append((kind, mode, quote, f"{v['min_ratio']:.2f}", v["short_days"], pct(v["liquid_60d"]),
                     f"{v['locked_x']:.2f}x"))
    t = table(["price path", "bond rule", "fee quote", "lowest bond/gain", "days short (half withheld)",
               "liquid pay, 60 days after move", "UNB locked, end vs start"], rows)
    pc = r[("crash", "unb_proportional", "unb")]
    pf = frozen[("crash", "unb_proportional", "unb")]
    pq = r[("crash", "unb_proportional", "usd_quoted")]
    da = r[("crash", "usd_anchored", "unb")]
    lo, hi = 0.5, 50.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if _q4(P.with_({"pledge.k_months": mid}))[("crash", "unb_proportional", "unb")]["min_ratio"] < 1:
            lo = mid
        else:
            hi = mid
    k_need = hi
    return Result(
        answer=(f"Only if contributors never reprice. With fees in UNB and no repricing the ratio never moves "
                f"({pf['min_ratio']:.2f}) and nothing is withheld ({pf['short_days']} days). But the paper's answer to a "
                f"crash is repricing, and once contributors restore their dollar income the trailing UNB earnings jump 5x, "
                f"the bond is short again for {pc['short_days']} days at half pay, and bond/gain dips to "
                f"{pc['min_ratio']:.2f} (dollar-anchored Draft 51: {da['short_days']} days, {da['min_ratio']:.2f}). "
                f"With USD-quoted buyers it is the same ({pq['short_days']} days) and it is countercyclical in UNB: "
                f"{pq['locked_x']:.1f}x the UNB is locked after the crash. k must be about {k_need:.1f} months of earnings "
                f"(paper: 1) to keep the ratio above 1 through the crash, and a bigger k is short for longer."),
        verdict="depends on contributors not repricing (they will)", metric=pc["min_ratio"], table=t,
        numbers=[("min ratio, proportional, repricing", f"{pc['min_ratio']:.2f}"),
                 ("days short, proportional, repricing", str(pc["short_days"])),
                 ("days short, Draft 51 rule", str(da["short_days"])),
                 ("UNB locked after crash, USD quotes", f"{pq['locked_x']:.1f}x")])


# ------------------------------------------------------------ Q5
def _q5_grid(P):
    rows = []
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"], P["seats.threshold"], P["seats.holders"])
    for depth in (10_000, 100_000, 1_000_000):
        for label, kw in (("fast, 1 day", dict(days=1)), ("1 month", dict(days=30)), ("3 months", dict(days=90)),
                          ("12 months", dict(days=360)), ("fast, borrowed", dict(days=1, lend=True)),
                          ("dump then buy (borrowed)", dict(days=1, lend=True, dump_first=True))):
            r = accumulate(m, P["seats.seat_bond_usd"], depth, P["fees.pool_fee"], revert_per_day=P["pool.revert_per_day"],
                           twap_days=P["pool.twap_days"], borrow_share=P["lending.max_borrow_share_of_pool"],
                           borrow_apr=P["lending.borrow_apr"], hold_months=P["attack.hold_months"],
                           panic_follow=P["pool.panic_follow"], **kw)
            rows.append((depth, label, r))
    return m, rows


def _q5_bond_for_target(P, depth):
    lo, hi = 0.0, 1e6
    for _ in range(80):
        mid = (lo + hi) / 2
        c = seat_capture(P["seats.honest_seats"], P["seats.target_route_share"], mid, depth, P["fees.pool_fee"])["paid"]
        if c < P["seats.target_cost_usd"]:
            lo = mid
        else:
            hi = mid
    return hi


@question("Q5", "chat", "'If they attack, it gets harder as they drive UNB up'",
          "Cost to capture 3 of 5 key-share seats on 50% of routes when each seat needs a bond bought in the pool: "
          "pool depth $10k/$100k/$1M, fast vs slow, with and without lending, dump-then-buy, selling the bond back.",
          ["seats.honest_seats", "seats.seat_bond_usd", "seats.target_route_share", "seats.target_cost_usd", "pool.depth_usd",
           "pool.revert_per_day", "pool.twap_days", "pool.panic_follow", "lending.borrow_apr",
           "lending.max_borrow_share_of_pool", "attack.hold_months", "fees.pool_fee"],
          "capital to capture at launch depth ($10k), fast", "> $10,000 (Lewis's target)",
          assumptions=["Seat bonds are dollar-pegged at the pool's TWAP (§9 converts every dollar anchor this way).",
                       "Other holders sell into a rise and buy a dip, closing `revert_per_day` of the gap each day.",
                       "Draft 51 itself has no seat bond: a seat needs a payer record, priced separately below."],
          margin=lambda P: seat_capture(P["seats.honest_seats"], P["seats.target_route_share"], P["seats.seat_bond_usd"],
                                        10_000, P["fees.pool_fee"])["paid"] - P["seats.target_cost_usd"],
          knobs=[("seats.seat_bond_usd", 1, 200), ("seats.honest_seats", 20, 2000)], source="chat 26 Oct")
def q5(P):
    m, rows = _q5_grid(P)
    b10 = _q5_bond_for_target(P, 10_000)
    t = table(["pool depth / side", "accumulation", "capital paid", "net cost if never proven and sold back",
               "peak price"],
              [(usd(d), lab, usd(r["paid"]), usd(r["net_if_sold_back"]),
                f"{r['peak_price']:.2f}x" if math.isfinite(r["peak_price"]) else "-") for d, lab, r in rows])
    fast10 = [r for d, lab, r in rows if d == 10_000 and lab.startswith("fast, 1")][0]
    slow10 = [r for d, lab, r in rows if d == 10_000 and lab == "12 months"][0]
    dump10 = [r for d, lab, r in rows if d == 10_000 and lab.startswith("dump")][0]
    dep = P["refund.min_lines"] * P["fees.fee_usd"]
    rec_self = m * id_cost(P, "refund", True, sponsored=False, deposit=dep) + 3 * P["identity.domain_usd_year"] / 12
    rec_paid = m * id_cost(P, "refund", False, sponsored=False, deposit=dep)
    honest = seat_capture(P["seats.honest_seats"], 0.5, b10, 10_000, P["fees.pool_fee"])["paid"]
    return Result(
        answer=(f"Only a little, and only if they rush. {m} seats at {usd(P['seats.seat_bond_usd'])} cost "
                f"{usd(fast10['paid'])} bought in one day from a $10k pool, {usd(slow10['paid'])} spread over 12 months "
                f"(a dollar-pegged bond needs fewer UNB as the price rises), and an attack nobody proves costs "
                f"{usd(fast10['net_if_sold_back'])} once the bond is sold back. With a lending market, dumping first then "
                f"buying in the dip "
                f"{'earns the attacker ' + usd(-dump10['net_if_sold_back']) if dump10['net_if_sold_back'] < 0 else 'costs ' + usd(dump10['net_if_sold_back'])} "
                f"(if others sell half as much into the dump). Reaching $10k at $10k depth needs a seat bond "
                f"of about {usd(b10)} with {P['seats.honest_seats']} honest seats, and then the honest seat-holders pay the same (about "
                f"{usd(honest)} for their {P['seats.honest_seats']} seats from that pool): a bond prices both sides alike. Draft 51's actual rule (a payer record per "
                f"seat) costs {usd(rec_self)} for all {m} seats when the record is self-paid, {usd(rec_paid)} if paid to others."),
        verdict="breaks", metric=fast10["paid"], table=t,
        numbers=[("seats needed", str(m)), ("fast cost, $10k depth", usd(fast10["paid"])),
                 ("net if sold back, $10k depth", usd(fast10["net_if_sold_back"])),
                 ("bond per seat for $10k target", usd(b10)), ("Draft 51 record seats, self-paid", usd(rec_self))])


# ------------------------------------------------------------ Q6
@question("Q6", "chat", "Cold start as the map grows: who earns what, and does any claim pay its gas?",
          "1,000 / 10,000 / 100,000 agents, fees $0.0001 / $0.001 / $0.01, on the map at months 0 / 6 / 12 / 24 / 36 / 48 / 60 and at "
          "the ceiling: monthly income per role, and the share of routes and sites whose monthly claim covers one claim's gas.",
          MAP_PARAMS + ["market.routes_per_agent_month", "market.zipf_s", "gas.write_usd", "market.contributors",
                        "market.founder_share", "market.holder_nodes", "market.agents", "fees.fee_usd", "fees.split"],
          "share of routes whose monthly contributor income pays one claim (default agents and fee), on the largest map "
          "within 60 months", ">= 50%",
          assumptions=["Each agent fetches each route it uses once a month (cache miss); route traffic is Zipf over R(t) "
                       "routes, so the same demand spreads thinner as the map grows.",
                       "The founder holds `founder_share` of the traffic; the other contributors split the rest equally."],
          margin=lambda P: _q6(P, P["market.agents"], P["fees.fee_usd"], map_peak(P))["routes_paying_gas"] - 0.5,
          knobs=[("fees.fee_usd", 0.00001, 0.05), ("market.agents", 100, 1_000_000)], source="chat 26 Oct")
def q6(P):
    rows = []
    for a in (1000, 10_000, 100_000):
        for f in (0.0001, 0.001, 0.01):
            r = _q6(P, a, f)
            rows.append((f"{a:,}", f"${f}", usd(r["gross"]), usd(r["founder"]), usd(r["other_contributor"]),
                         usd(r["per_holder_node"]), usd(r["sites_total"]), usd(r["top_route_contrib"]),
                         pct(r["routes_paying_gas"]), pct(r["sites_paying_gas"])))
    t = table(["agents", "fee", "network $/mo", "founder", "each other contributor", "each holder node",
               "all sites (escrow)", "top route, contributor", "routes whose claim pays gas, month 0",
               "sites whose claim pays gas, month 0"], rows)
    rows2 = []
    for a in (1000, 10_000, 100_000):
        rows2.append((f"{a:,}", *(pct(_q6(P, a, P["fees.fee_usd"], tt)["routes_paying_gas"], 1) for _, tt in POINTS)))
    t2 = table([f"agents (fee {usd(P['fees.fee_usd'])})"] + [f"routes paying gas, {lab} ({num(map_routes(P, tt))} routes)"
                                                             for lab, tt in POINTS], rows2)
    d = _q6(P, P["market.agents"], P["fees.fee_usd"])
    pk = map_peak(P)
    dp = _q6(P, P["market.agents"], P["fees.fee_usd"], pk)
    below = first_month(P, lambda tt: _q6(P, P["market.agents"], P["fees.fee_usd"], tt)["routes_paying_gas"] >= 0.5,
                        limit=pk)
    return Result(
        answer=(f"At the pilot ({P['market.agents']:,} agents, {usd(P['fees.fee_usd'])} a fetch) the whole network takes "
                f"{usd(d['gross'])} a month whatever the map's size: the founder {usd(d['founder'])}, each other "
                f"contributor {usd(d['other_contributor'])}, each holder node {usd(d['per_holder_node'])}. On the month-0 map "
                f"({num(d['routes'])} routes) {pct(d['routes_paying_gas'])} of routes earn enough in a month to pay one "
                f"{usd(P['gas.write_usd'])} claim; on the month-{pk} map ({num(dp['routes'])} routes, same demand) "
                f"{pct(dp['routes_paying_gas'], 1)}: the same paid fetches spread over more routes. {growth_note(P)} "
                f"At $0.0001 almost no route pays gas until 100,000 agents. Nobody but the founder earns a wage at any size "
                f"tested below 100,000 agents at $0.01."),
        verdict=("holds" if dp["routes_paying_gas"] >= 0.5 else
                 "breaks" + (f" (from {fmt_month(P, below)} as the map grows)" if below else "")),
        metric=dp["routes_paying_gas"], table=t + "\n\n" + t2,
        numbers=[("network $/month", usd(d["gross"])), ("routes paying gas, month 0", pct(d["routes_paying_gas"])),
                 (f"routes paying gas, month {pk}", pct(dp["routes_paying_gas"], 1))])


def _q6(P, agents, fee, t=0):
    return cold_start(agents, fee, map_sites(P, t), P["map.routes_per_site"], P["market.routes_per_agent_month"],
                      P["market.zipf_s"], P["gas.write_usd"], P["market.contributors"], P["market.founder_share"],
                      P["market.holder_nodes"], SPLITS[P["fees.split"]])


# ------------------------------------------------------------ Q7
@question("Q7", "chat", "USDC settlement plus a contribution ledger and a token trigger, vs UNB now",
          "Settle in USDC, keep a contribution ledger, and launch the token only after $25k/month from 25 outside payers "
          "for 3 months; vs UNB now. Buyer dollar-cost volatility, earner pay after -80%, company revenue, trigger date.",
          ["shock.vol_month", "fees.reprice_days", "fees.pool_fee", "shock.crash", "trigger.usd_month", "trigger.months",
           "demand.start_usd_month", "demand.growth_month", "demand.arrival_month", "fees.split", "market.earner_sell_share"],
          "earner pay over 60 days after -80%, UNB now, as share of before", "< 80% (USDC wins: UNB now cannot match it)",
          assumptions=["Price paths: 200 seeded random walks with `vol_month` monthly volatility.",
                       "Company revenue counts protocol revenue only; the hosted browser sells in dollars in every case."],
          margin=lambda P: 0.8 - _q7(P)["earner"]["UNB now, UNB-quoted"],
          knobs=[("fees.reprice_days", 1, 60), ("shock.vol_month", 0.1, 1.5)], source="chat 26 Oct")
def q7(P):
    r = _q7(P)
    rows = [(k, pct(r["vol"][k], 1), pct(r["earner"][k]), usd(r["rev"][k]) + "/mo") for k in r["vol"]]
    t = table(["design", "buyer $ cost per fetch, p90 deviation", "earner pay, 60 days after -80%",
               f"company protocol revenue at {usd(P['trigger.usd_month'])}/mo paid"], rows)
    tm = r["trigger_month"]
    return Result(
        answer=(f"USDC wins on both user-facing numbers. Buyers' dollar cost per fetch varies by "
                f"{pct(r['vol']['UNB now, UNB-quoted'], 0)} (p90) with UNB-quoted fees and 0 in USDC; earners keep "
                f"{pct(r['earner']['UNB now, UNB-quoted'])} of their pay in the 60 days after an 80% fall under UNB now vs 100% in "
                f"USDC. UNB now earns the company only the pool fee ({usd(r['rev']['UNB now, UNB-quoted'])}/mo at "
                f"{usd(P['trigger.usd_month'])}/mo paid); USDC earns {usd(r['rev']['USDC + ledger'])}/mo under split "
                f"{P['fees.split']}. From {usd(P['demand.start_usd_month'])}/mo growing {pct(P['demand.growth_month'])}/mo the "
                f"trigger is met in month {tm if tm is not None else 'never (36 mo)'}."),
        verdict="holds" if r["earner"]["UNB now, UNB-quoted"] < 0.8 else "depends on fast repricing",
        metric=r["earner"]["UNB now, UNB-quoted"], table=t,
        numbers=[("trigger month", str(tm)), ("earner pay after -80%, UNB now", pct(r["earner"]["UNB now, UNB-quoted"]))])


def _q7(P):
    paths = gbm_paths(200, 365, P["shock.vol_month"])
    vol = {}
    for name, unit in (("UNB now, UNB-quoted", "unb"), ("UNB now, USD-quoted auto-swap", "usd_quoted"), ("USDC + ledger", "usdc")):
        devs = []
        for p in paths:
            c = buyer_cost_series(p, unit, P["fees.reprice_days"], P["fees.pool_fee"])
            devs += [abs(x - 1) for x in c[::7]]
        devs.sort()
        vol[name] = devs[int(0.9 * (len(devs) - 1))]
    crash = price_path("crash", crash=P["shock.crash"])
    earner = {}
    for name, quote in (("UNB now, UNB-quoted", "unb"), ("UNB now, USD-quoted auto-swap", "usd_quoted")):
        r = pledge_path(crash, "usd_anchored", quote, P["pledge.k_months"], P["pledge.list_floor_usd"],
                        P["pledge.withheld_share"], 10.0, P["fees.reprice_days"])
        after = r["liquid_usd"][30:90]
        earner[name] = sum(after) / (10.0 * len(after))
    earner["USDC + ledger"] = 1.0
    v = P["trigger.usd_month"]
    rev = {"UNB now, UNB-quoted": company_revenue(P["fees.split"], v, P["market.earner_sell_share"], P["fees.pool_fee"],
                                                  P["fees.company_flat_fee"]),
           "UNB now, USD-quoted auto-swap": company_revenue(P["fees.split"], v, P["market.earner_sell_share"],
                                                            P["fees.pool_fee"], P["fees.company_flat_fee"]),
           "USDC + ledger": company_revenue(P["fees.split"], v, 0.0, P["fees.pool_fee"], P["fees.company_flat_fee"],
                                            unit="usdc")}
    path = demand_curve(36, P["demand.start_usd_month"], P["demand.arrival_month"], P["demand.growth_month"])
    return {"vol": vol, "earner": earner, "rev": rev,
            "trigger_month": trigger_month(path, P["trigger.usd_month"], P["trigger.months"])}
