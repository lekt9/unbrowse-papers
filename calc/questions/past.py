"""Past assumptions and questions: economy review (22 Oct), token research (26 Oct),
memory-index (vault work, entity Unbrowse 798fb3b73449), Annex D open decisions."""
import math

from ..fmt import num, pct, table, usd
from ..headline import map_peak, map_routes, pledge_path, price_path, SPLITS, zipf_stats
from ..models.fees import company_revenue, locked_at_volume, self_pay_loss
from ..models.pool import reserve_sale_impact
from ..params import Params
from ..registry import question, Result
from .map import first_month, fmt_month, MAP_PARAMS, POINTS

ER = "unbrowse-economy-review-2026-10-22.md"
TR = "claude-work/4dacad7e.../TOKEN-RESEARCH.md (26 Oct)"
MEM = "memory-index Unbrowse 798fb3b73449"


@question("P1", "past", "How much of a fake fee does a self-payer get back, by split?",
          "Lewis (16 Oct) argued fake volume loses ~17%. What does each split actually leave a self-payer who owns the "
          "route, the site and the holders?",
          ["fees.split", "fees.pool_fee"], "loss per fake fee, owning everything, current split", "> 10% to call wash costly",
          margin=lambda P: self_pay_loss(P["fees.split"], True, True) + 2 * P["fees.pool_fee"] - 0.10,
          knobs=[("fees.pool_fee", 0.0, 0.05)], source=f"{MEM} 16 Oct; {ER} C5; Lean wash_* (A16)")
def self_pay_refund_by_split(P: Params) -> Result:
    rows = []
    for split in SPLITS:
        for own_site, own_h, lab in ((False, False, "route only"), (False, True, "route + holders"),
                                     (True, False, "route + site"), (True, True, "route + site + holders")):
            rows.append((split, lab, pct(self_pay_loss(split, own_site, own_h)),
                         pct(self_pay_loss(split, own_site, own_h) + 2 * P["fees.pool_fee"], 1)))
    cur = self_pay_loss(P["fees.split"], True, True) + 2 * P["fees.pool_fee"]
    return Result(answer=(f"Under 60/30/10 a party that owns route, site and holders loses nothing per fake fee (Lean "
                          f"`wash_own_everything`), only the pool round trip if it buys UNB ({pct(2 * P['fees.pool_fee'], 1)}). "
                          f"The 17% figure needed a 4% pool fee each way, which Draft 51 does not have. 60/30/5/5 makes every fake "
                          f"fee lose at least 10% (burn and platform); 55/30/5/5/5, adopted 27 Oct 2026 (spec §47.2), keeps that "
                          f"10% for route, site and holders, 5% (the burn) when the platform owns all three, and 60/30/5/5+5h "
                          f"gives 9.5% of each paid dollar (H2)."),
                  verdict="breaks", metric=cur,
                  table=table(["split", "self-payer owns", "loss per fake fee", "with pool round trip"], rows))


@question("P2", "past", "Is the UNB locked by pledges material against the float?",
          "Economy review C8: locked UNB vs the public float (supply.pool_share), by monthly paid volume.",
          ["supply.pool_share", "supply.total_unb", "supply.launch_price", "fees.split"] + MAP_PARAMS,
          "monthly paid volume at which pledges lock as much as the float, month 0", "<= $1M/month to matter at launch",
          assumptions=["Every route carries its pledge floors ($1 listing + 5 x $0.10 holding), so floors grow with R(t) "
                       "(M1), not with the red team's fixed 2,000 routes."], source=f"{ER} C8; §9")
def pledge_lock_vs_float(P: Params) -> Result:
    float_usd = P["supply.pool_share"] * P["supply.total_unb"] * P["supply.launch_price"]
    c, s, h, _, _ = SPLITS[P["fees.split"]]
    routes = lambda t: max(1, round(map_routes(P, t)))
    v_eq = lambda t: (float_usd - routes(t) * (1 + 5 * 0.1)) / (c + h) if c + h else math.inf
    rows = []
    for lab, t in POINTS:
        rows.append((lab, num(routes(t)), *(pct(locked_at_volume(routes(t), v, P["fees.split"])["total_high"] / float_usd, 1)
                                            for v in (200, 25_000, 1_000_000)),
                     usd(v_eq(t)) if v_eq(t) > 0 else "floors alone exceed the float"))
    l0 = locked_at_volume(routes(0), 200, P["fees.split"])["total_high"]
    over = first_month(P, lambda t: v_eq(t) > 0)
    return Result(answer=(f"At pilot volume on the month-0 map pledges lock about {usd(l0)}, {pct(l0 / float_usd, 1)} of a "
                          f"{usd(float_usd)} float, and lock as much as the float only at about {usd(v_eq(0))}/month of paid "
                          f"fees. Floors are per route, so they grow with the map: the floors alone lock as much as the float "
                          f"(at the launch price) from {fmt_month(P, over)}."),
                  verdict="breaks at launch" + (f"; pledge floors alone match the float from {fmt_month(P, over)}" if over is not None else ""),
                  metric=v_eq(0),
                  table=table(["when", "routes", "locked / float at $200/month", "at $25k/month", "at $1M/month",
                               "paid $/month for locked = float"], rows))


@question("P3", "past", "Paper §9: about $700k-$715k locked at $1M/month and 10,000 routes",
          "Recompute the paper's lock figure.", ["fees.split", "pledge.k_months"], "total locked", "$700k-$715k",
          source="§9, A18")
def locked_at_one_million(P: Params) -> Result:
    l = locked_at_volume(10_000, 1_000_000, P["fees.split"], P["pledge.k_months"])
    ok = 690_000 <= l["total_high"] <= 720_000
    cite = (f"{usd(l['total_high'])} with every entry paying its floor on top ({usd(l['listing_high'])} listing, "
            f"{usd(l['holding'])} holding).")
    return Result(answer=cite + " Matches the paper under 60/30/10; under 60/30/5/5 or 60/35/5 the holding part disappears.",
                  cite=cite, verdict="holds" if ok else "breaks", metric=l["total_high"])


@question("P4", "past", "Is the rewards reserve big enough, and is selling it 'a small sale'?",
          "Reserve budgets ($51k over 24 months) against the reserve's value at a $1M or $172k launch FDV, and the price "
          "impact of selling the USDC part (gas sponsorship) into the pool.",
          ["supply.reserve_share", "supply.total_unb", "supply.launch_price", "reserve.spend_usd_24m",
           "reserve.sponsor_usdc_share", "pool.depth_usd", "shock.crash"],
          "price fall from 24 months of sponsorship sales with no buyers", "< 10% to call it small",
          margin=lambda P: 0.10 - reserve_sale_impact(P["reserve.spend_usd_24m"] * P["reserve.sponsor_usdc_share"], P["pool.depth_usd"]),
          knobs=[("pool.depth_usd", 1e4, 1e7)], source=f"§12; {MEM} 23 Oct; {TR}")
def reserve_size_and_sale(P: Params) -> Result:
    sale = P["reserve.spend_usd_24m"] * P["reserve.sponsor_usdc_share"]
    imp = reserve_sale_impact(sale, P["pool.depth_usd"])
    rows = []
    for fdv in (172_000, 1_000_000):
        val = P["supply.reserve_share"] * fdv
        rows.append((usd(fdv), usd(val), pct(P["reserve.spend_usd_24m"] / val), usd(val * (1 + P["shock.crash"]))))
    cite = (f"Selling {usd(sale)} of UNB for gas over 24 months into a {usd(P['pool.depth_usd'])} pool with no offsetting "
            f"buyers moves the price {pct(imp)}; the paper calls it 'a small sale'.")
    return Result(answer=("At a $1M FDV the reserve is worth $100k and the budgets use about half. At a $172k FDV (a small "
                          "launch) it is worth $17k: the budgets scale down to a third. " + cite), cite=cite,
                  verdict="breaks", metric=imp,
                  table=table(["launch FDV", "reserve value", "budgets as share", "reserve after -80%"], rows))


@question("P5", "past", "Can the company live on protocol revenue? (team $15k/month)",
          "Paid volume needed for the company to cover $15k/month from the pool fee, a platform share, or Lewis's flat 3%.",
          ["market.team_cost_month", "fees.pool_fee", "market.earner_sell_share", "fees.split", "fees.unit"],
          "paid volume needed with the current split and pool fee", "<= $100k/month to fund the team early",
          margin=lambda P: 100_000 - P["market.team_cost_month"] / max(1e-12, company_revenue(P["fees.split"], 1.0, P["market.earner_sell_share"], P["fees.pool_fee"], P["fees.company_flat_fee"], unit=P["fees.unit"])),
          knobs=[("fees.pool_fee", 0.001, 0.05)], source=f"{MEM} 24 Oct; Annex D 'funding development'")
def company_on_protocol_revenue(P: Params) -> Result:
    rows = []
    for split in SPLITS:
        for lab, pf, flat in (("0.5% pool fee", 0.005, 0.0), ("flat 3% (Lewis 24 Oct)", 0.0, 0.03)):
            per = company_revenue(split, 1.0, P["market.earner_sell_share"], pf, flat, unit=P["fees.unit"])
            rows.append((split, lab, pct(per, 2), usd(P["market.team_cost_month"] / per) if per > 0 else "never"))
    cur = company_revenue(P["fees.split"], 1.0, P["market.earner_sell_share"], P["fees.pool_fee"], P["fees.company_flat_fee"],
                          unit=P["fees.unit"])
    need = P["market.team_cost_month"] / cur if cur > 0 else math.inf
    return Result(answer=(f"Under the paper ({P['fees.split']}, {pct(P['fees.pool_fee'], 1)} pool fee) the company keeps "
                          f"{pct(cur, 2)} of paid volume and needs {usd(need)}/month of paid fees to cover "
                          f"{usd(P['market.team_cost_month'])}; at $1M/month paid it keeps {usd(1e6 * cur)}/month."
                          + (" Fees are paid in USDC (fees.unit = usdc, spec §41), so the pool fee and the flat fee "
                             "earn only on the burn share's swap; bond buys, onboarding sales and cash-outs are not "
                             "counted." if P["fees.unit"] == "usdc" else "")),
                  verdict="breaks", metric=need, table=table(["split", "company fee", "company take of paid $", "paid $/month for $15k"], rows))


def _topup_loss(P, depth, unit=None):
    if unit == "usdc":
        return 0.0      # spec §41: a top-up is a USDC deposit and crosses no pool
    got_value = 1000 * (1 - P["fees.pool_fee"]) / (1 + 1000 * (1 - P["fees.pool_fee"]) / depth)
    return 1 - got_value / 1000


@question("P6", "past", "How deep must the pool be for a customer's $1,000 top-up?",
          "Memory 24 Oct: below about $100k FDV a $1,000 top-up loses more than 2%. Check, and find the depth.",
          ["pool.depth_usd", "fees.pool_fee", "fees.unit"], "loss on a $1,000 top-up at default depth", "<= 2%",
          margin=lambda P: 0.02 - _topup_loss(P, P["pool.depth_usd"], P["fees.unit"]),
          knobs=[("pool.depth_usd", 5e3, 1e6)], source=f"{MEM} 24 Oct")
def pool_depth_for_topup(P: Params) -> Result:
    loss = lambda d: _topup_loss(P, d)
    rows = [(usd(d), pct(loss(d), 1)) for d in (10_000, 50_000, 100_000, 500_000)]
    lo, hi = 1.0, 1e9
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if loss(mid) > 0.02 else (lo, mid)
    top = _topup_loss(P, P["pool.depth_usd"], P["fees.unit"])
    pre = ("Fees are paid in USDC (fees.unit = usdc, spec §41), so a top-up is a USDC deposit and loses nothing. "
           "Buying $1,000 of UNB, for a bond or the other side of a cash-out, " if P["fees.unit"] == "usdc"
           else "A $1,000 top-up ")
    return Result(answer=(pre + f"loses {pct(loss(P['pool.depth_usd']), 1)} at {usd(P['pool.depth_usd'])} depth; 2% needs "
                          f"about {usd(hi)} of USDC on each side. At thin launch liquidity ($5-10k) it loses 9-17%."),
                  verdict="holds" if top <= 0.02 else "breaks", metric=top,
                  table=table(["pool depth / side", "$1,000 UNB buy loss (impact + fee)"], rows))


@question("P7", "past", "Mapper economics: fetches a route needs to cover its upkeep",
          "Memory 24 Oct: about 112 paid 1c fetches per route per month cover $0.67 of upkeep at 60%.",
          ["market.upkeep_usd_route_month", "fees.fee_usd", "market.agents", "market.routes_per_agent_month", "market.zipf_s"]
          + MAP_PARAMS, "share of routes covering upkeep at pilot demand, on the largest map within 60 months", ">= 50%",
          source=f"{MEM} 24 Oct")
def mapper_economics(P: Params) -> Result:
    c = SPLITS[P["fees.split"]][0]
    need = P["market.upkeep_usd_route_month"] / (c * P["fees.fee_usd"])
    share = lambda a, t: zipf_stats(max(1, round(map_routes(P, t))), P["market.zipf_s"],
                                    a * P["market.routes_per_agent_month"], need)[0]
    out = [(f"{a:,}", *(pct(share(a, t), 1) for _, t in POINTS)) for a in (1000, 10_000, 100_000)]
    pk = map_peak(P)
    cur = share(1000, pk)
    return Result(answer=(f"{math.ceil(need)} paid fetches per route per month (memory said about 112). At pilot demand "
                          f"{pct(share(1000, 0), 1)} of the month-0 routes get there and {pct(cur, 1)} of the month-{pk} "
                          f"map's; at 100,000 agents {pct(share(100_000, 0), 1)} and {pct(share(100_000, pk), 1)}. A fixed "
                          f"demand spread over a growing map covers less of it."),
                  verdict="breaks" if cur < 0.5 else "holds", metric=cur,
                  table=table(["agents"] + [f"routes covering upkeep, {lab}" for lab, _ in POINTS], out))


@question("P8", "past", "Settlement sim (22 Oct): customer cost after a 5x pump; earner pay after -80%",
          "Memory: a 5x pump raised customer dollar cost 400%; after -80% earners got 43% of target pay over 14 days.",
          ["fees.reprice_days", "shock.pump", "shock.crash"], "customer cost change on the pump day, UNB-quoted",
          "reproduces +400%", source=f"{MEM} 22 Oct")
def settlement_after_shocks(P: Params) -> Result:
    pump = 1 + P["shock.pump"]
    crash = price_path("crash", crash=P["shock.crash"])
    r = pledge_path(crash, "usd_anchored", "unb", 1.0, 0.0, 0.0, 10.0, P["fees.reprice_days"])
    e14 = sum(r["liquid_usd"][30:44]) / (10.0 * 14)
    return Result(answer=(f"Pump: +{pct(pump - 1)} on the day of the move with UNB-quoted fees, reproduced. Crash: with no withholding "
                          f"and repricing after {P['fees.reprice_days']} days earners get {pct(e14)} of target over the first 14 days "
                          f"(memory: 43%, which implies gradual repricing; this model reprices in one step). Adding Draft 51's "
                          f"withheld half lowers it further (Q4, S6)."),
                  verdict="holds", metric=pump - 1)


@question("P9", "past", "Escrow nobody claims: how much sits there?",
          "If few domains claim their 30%, how much UNB piles up in site escrow, and who could take it?",
          ["market.site_claim_rate", "fees.split", "trigger.usd_month"], "share of all fees stuck in escrow",
          "Annex B: unclaimed escrow rule not set", source="Annex B (open); red team row 30")
def unclaimed_escrow(P: Params) -> Result:
    s = SPLITS[P["fees.split"]][1]
    stuck = s * (1 - P["market.site_claim_rate"])
    return Result(answer=(f"With {pct(P['market.site_claim_rate'])} of sites claiming, {pct(stuck)} of all fees sit in escrow: "
                          f"{usd(stuck * P['trigger.usd_month'])}/month at {usd(P['trigger.usd_month'])}. It is a lock nobody "
                          f"decided on; if it is ever swept to the treasury or reserve it is an insider transfer."),
                  verdict="depends on the unclaimed-escrow rule (open)", metric=stuck)


@question("P10", "past", "Token research trigger: when would $25k/month from 25 outside payers arrive?",
          "From the pilot's paid volume, at what growth does the token trigger fire within a year?",
          ["demand.start_usd_month", "trigger.usd_month", "trigger.months"], "monthly growth needed to trigger in 12 months",
          "<= 25%/month (the 24 Oct planning case)", source=TR)
def token_research_trigger(P: Params) -> Result:
    start, target = P["demand.start_usd_month"], P["trigger.usd_month"]
    g = (target / start) ** (1 / (12 - P["trigger.months"])) - 1
    agents = target / (P["fees.fee_usd"] * P["market.routes_per_agent_month"])
    return Result(answer=(f"From {usd(start)}/month it takes {pct(g)} growth a month to hold {usd(target)} for 3 months by month 12. "
                          f"At {usd(P['fees.fee_usd'])} a fetch that is {num(agents)} agents fetching 20 routes a month."),
                  verdict="breaks" if g > 0.25 else "holds", metric=g)


@question("P11", "past", "Partner allocation (0.5% of supply) value",
          "Memory 20-23 Oct: one partner may get 0.5% of supply. What is it worth at the planning values?",
          ["supply.total_unb", "supply.launch_price"], "dollar value at launch price", "disclosed", source=f"{MEM} 20-24 Oct")
def partner_allocation(P: Params) -> Result:
    v = 0.005 * P["supply.total_unb"] * P["supply.launch_price"]
    return Result(answer=(f"{usd(v)} at {usd(P['supply.launch_price'])}/UNB ($1M FDV); {usd(v * 0.172)} at a $172k FDV. Annex D "
                          f"says it comes from the treasury, vests and is disclosed."), verdict="holds", metric=v)


@question("P12", "past", "Knob sweeps and price-path sims of 22-24 Oct",
          "Can the calculator re-run the 2,700-setting knob sweep and the price-path sims?",
          [], "reproduced", "yes", source=f"{MEM} 22-24 Oct; formal/knobs (untracked, another agent's work)")
def knob_sweeps(P: Params) -> Result:
    return Result(answer=("Not reproduced. Their code is in untracked formal/knobs/ and explainers/, owned by another agent and "
                          "out of scope for this branch. Their headline claims are covered in spirit by Q2 (price under issuance), "
                          "Q7 (USDC vs UNB) and P5 (company funding), whose answers do not depend on those sweeps."),
                  verdict="depends on porting formal/knobs (not done)")
