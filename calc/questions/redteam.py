"""Red team S1-S8 (26 Oct, Draft 50): reproduce, then re-run under Draft 51 rules."""
import math
import pathlib

from .. import legacy
from ..fmt import num, pct, table, usd
from ..headline import map_peak, map_routes, refund_padding, SPLITS
from ..models.identity import id_cost
from ..models.paths import pledge_scenarios
from ..models.pool import reserve_sale_impact
from ..models.treasury import vested
from ..params import Params
from ..registry import question, Result
from .map import POINTS

OUT = pathlib.Path(__file__).resolve().parents[2] / "archive" / "sim" / "redteam_sim.out"
SRC = "archive/reviews/redteam-2026-10-26-draft50.md, archive/sim/redteam_sim.py"


@question("S0", "redteam", "Do the red team's S1-S8 numbers reproduce?",
          "Recompute every S1-S8 table with calc's own models and compare line by line with archive/sim/redteam_sim.out.",
          [], "lines that differ", "0", source=SRC)
def redteam_reproduction(P: Params) -> Result:
    new = legacy.render().strip().splitlines()
    old = [l for l in OUT.read_text().strip().splitlines() if "cargo/env" not in l]
    diff = sum(1 for a, b in zip(new, old) if a != b) + abs(len(new) - len(old))
    return Result(answer=f"{len(new)} lines recomputed, {diff} differ from the recorded output (S2 uses the same seed 2026 "
                         f"and the same ring sampler; the rest are closed forms).",
                  verdict="holds" if diff == 0 else "breaks", metric=diff)


@question("S1", "redteam", "Cold start, re-run at Draft 51's illustrative fee",
          "What does the network pay at pilot size now that the illustrative fee is $0.01 (Draft 50: $0.0001)?",
          ["market.agents", "fees.fee_usd", "market.routes_per_agent_month", "gas.write_usd"],
          "network $/month at the pilot", "no threshold in the paper; Draft 51 answers it with the hosted browser as the "
          "outer layer", source=SRC)
def cold_start_at_cent_fee(P: Params) -> Result:
    old = legacy.s1_rows()[0]
    d = {"gross": P["market.agents"] * P["market.routes_per_agent_month"] * P["fees.fee_usd"]}   # Q6's gross, any map size
    need = 100_000 / (P["fees.fee_usd"] * P["market.routes_per_agent_month"])
    cite = (f"{usd(old['net'])}/month at $0.0001 becomes {usd(d['gross'])}/month at {usd(P['fees.fee_usd'])}: 100x, still "
            f"not a wage for anyone but the founder.")
    return Result(
        cite=cite,
        answer=(cite + " The fee change is a number in a paper, not demand: the same agents pay "
                f"100x more only if they still choose the route over the browser (A10). The retired $100k/month milestone "
                f"would need {num(need)} agents."),
        verdict="depends on agents accepting a 100x higher fee (A10)", metric=d["gross"],
        changed=[("S1 network $/month at 1,000 agents", usd(old["net"]), usd(d["gross"]))])


@question("S2", "redteam", "Key-share seat capture under Draft 51 (seat needs a payer record)",
          "With ring positions fixed at H(agentId) and a payer record per seat, what does taking 3 of 5 seats on most "
          "routes cost?",
          ["seats.honest_seats", "refund51.min_lines", "fees.fee_usd", "pledge.deposit_usd", "identity.capital_apr"],
          "cost of 1,000 seat identities with self-paid records", "> paper's $206",
          assumptions=["A record's 20 paid lines on 3 sites can be paid to the attacker's own routes on its own 3 domains "
                       "with its own holders, which loses nothing (A16, Lean wash_own_everything). Nothing in A23 or A25 "
                       "excludes self-paid lines from a seat record."],
          margin=lambda P: 1000 * id_cost(P, "refund", True, sponsored=False, deposit=P["refund51.min_lines"] * P["fees.fee_usd"]) - 206, source=SRC)
def seat_capture_with_records(P: Params) -> Result:
    dep = P["refund51.min_lines"] * P["fees.fee_usd"]       # a call deposit big enough for its own 20 lines
    seat = lambda self_paid: id_cost(P, "refund", self_paid, sponsored=False, deposit=dep)
    self_paid = 1000 * seat(True) + 3 * P["identity.domain_usd_year"] / 12
    paid = 1000 * seat(False)
    rows = [(f"{N:,}", f"{M:,}", pct(c), usd(M * seat(True) + 3 * P["identity.domain_usd_year"] / 12),
             usd(M * seat(False)))
            for N, M, c in [(r["N"], r["M"], r["cap"]) for r in legacy.s2_rows()]]
    t = table(["honest seats", "attacker ids", "routes captured (S2)", "cost, self-paid records",
               "cost, records paid to others"], rows)
    cite = (f"Self-paid records cost {usd(self_paid)} for the same 1,000 ids (one unsponsored write each, a month of three "
            f"domains, carry on a {usd(dep)} call deposit), so S2 is back at its Draft 50 price.")
    return Result(
        cite=cite,
        answer=(f"Draft 51 prices 1,000 seat identities at about $206 (20 real fees each). {cite} Records paid to others: "
                f"{usd(paid)}. Capture shares are unchanged: positions are still uniform."),
        verdict="breaks", metric=self_paid, table=t,
        changed=[("S2 cost of 1,000 seat ids", "$6 (Draft 50)", f"{usd(self_paid)} self-paid (paper says $206)")])


@question("S3", "redteam", "Treasury unlock: faked milestone vs Draft 51 time vesting",
          "Can insiders still move the treasury's unlock by paying themselves?",
          ["treasury.cliff_months", "treasury.linear_months", "supply.treasury_share", "supply.total_unb"],
          "UNB unlocked by fake volume", "0", source=SRC + "; Lean vest_ignores_volume (A24)")
def treasury_unlock(P: Params) -> Result:
    T = P["supply.treasury_share"] * P["supply.total_unb"]
    rows = [(m, num(vested(T, m, P["treasury.cliff_months"], P["treasury.linear_months"]) / 1e6) + "M") for m in (6, 12, 24, 36, 48)]
    return Result(answer=("Closed. Vesting reads only time (Lean `vest_ignores_volume`), so self-paid volume unlocks nothing. "
                          "The $87 fake (S3) no longer buys anything."),
                  verdict="holds", metric=0.0, table=table(["month", "treasury vested (UNB)"], rows),
                  changed=[("S3 cost to unlock a treasury third", "$87 + $3.3k recycled", "not possible (time only)")])


@question("S4", "redteam", "Bounties and treasury match (Draft 50; retired by spec §80, see D1)",
          "If the owner's bounty proposal is adopted as written in Draft 50, is it still farmable?",
          ["gas.write_usd"], "attacker gain / cost, 100 bounties with $5 caps", "< 1",
          margin=lambda P: 1 - (500 / (100 * 4 * P["gas.write_usd"] + 50 * 3 * P["gas.write_usd"])), source=SRC)
def draft50_bounties(P: Params) -> Result:
    cost = 100 * 4 * P["gas.write_usd"] + (50_000 / 1000) * 3 * P["gas.write_usd"]
    return Result(answer=(f"Yes, unchanged: 100 matched bounties with $5 caps cost {usd(cost)} in gas and pay $500; the funder can "
                          f"still mark its own use failed and take the bounty back (S4b), unless bounties pay on fetch. Draft 51 "
                          f"removed bounties from the rules; spec §80 (2 Nov 2026) replaced them with bounty stakes that pay nothing from a "
                          f"reserve or match, so this design is history (D1 checks the bounty rules)."),
                  verdict="breaks (retired design)", metric=500 / cost)


def _routes(P, t=None):
    return max(1, round(map_routes(P, map_peak(P) if t is None else t)))


@question("S5", "redteam", "Free-riding by fail-marking under the earned refund right",
          "Fresh ids now pay on fetch. Can a copier still take the map cheaply?",
          ["refund51.max_fail_rate", "refund51.min_lines", "fees.fee_usd", "gas.write_usd", "gas.lines_per_claim", "fees.split"],
          "cost to copy the whole map (its largest size within 60 months) as a share of paying for it",
          ">= 75% (the paper's 25% bound)",
          assumptions=["The copier builds the refund right with self-paid lines (free, A16) and keeps padding with "
                       "self-paid lines so its failure rate stays at 25% while every foreign line is marked failed.",
                       "The map is R(t) routes (M1), not the red team's fixed 2,000; the result is shown at each checkpoint."],
          margin=lambda P: (1 - refund_padding(_routes(P), P["fees.fee_usd"], SPLITS[P["fees.split"]][2], P["refund51.max_fail_rate"],
                                               P["refund51.min_lines"], P["gas.write_usd"], P["gas.lines_per_claim"])["avoided_share"]) - 0.75,
          knobs=[("refund51.max_fail_rate", 0.05, 0.5), ("fees.fee_usd", 0.0001, 0.1)], source=SRC)
def fail_mark_free_riding(P: Params) -> Result:
    pad = lambda n: refund_padding(n, P["fees.fee_usd"], SPLITS[P["fees.split"]][2], P["refund51.max_fail_rate"],
                                   P["refund51.min_lines"], P["gas.write_usd"], P["gas.lines_per_claim"])
    R = _routes(P)
    r = pad(R)
    rows = [(lab, num(_routes(P, t)), usd(pad(_routes(P, t))["cost"]), usd(pad(_routes(P, t))["full_price"]),
             pct(pad(_routes(P, t))["avoided_share"], 1)) for lab, t in POINTS]
    cite = (f"But one id with a self-paid record copies all {num(R)} bodies of the month-{map_peak(P)} map for "
            f"{usd(r['cost'])} instead of {usd(r['full_price'])} ({pct(r['avoided_share'])} avoided), padding with "
            f"{num(r['padding_lines'])} free self-paid lines; it takes 2 epochs instead of 2 hours. The 25% bound "
            f"(Lean `refund_avoidance_bounded`) is true of all its lines, self-paid ones included, not of what it owes others.")
    return Result(
        table=table(["when", "routes", "copy cost by padding", "paying for every body", "avoided"], rows),
        cite=cite,
        answer=("Fresh ids get nothing free now. " + cite + " Under the current rule (decide.failed-fetch-always-free, "
                "12 Nov 2026) a failed fetch is always free and the contract keeps no count of failures, so no padding is "
                "needed: a payer that signs every fetch failed copies every body for nothing, and nothing on chain bounds "
                "it. The owner accepted that cost; this question's figures describe the retired refund right."),
        verdict="breaks", metric=1 - r["avoided_share"],
        changed=[("S5 copy the map", "2,000 routes free in ~2 h (2,500 sponsored ids)",
                  f"{num(R)} routes (month {map_peak(P)}) for {usd(r['cost'])} in 2 epochs, one id")])


@question("S6", "redteam", "UNB falls 80%: pledge re-trigger under Draft 51",
          "Draft 51 kept the dollar-anchored scaled pledge. Does an 80% fall still put every entry short?",
          ["pledge.k_months", "pledge.withheld_share", "fees.reprice_days", "shock.crash"],
          "contributor liquid pay in the 60 days after -80%, share of before", ">= 80%", source=SRC)
def crash_pledge_retrigger(P: Params) -> Result:
    r = pledge_scenarios(P)[("crash", "usd_anchored", "unb")]
    return Result(answer=(f"Yes, unchanged from Draft 50: the requirement jumps 5x in UNB, the entry is short for {r['short_days']} "
                          f"days and keeps {pct(r['liquid_60d'])} of its dollar pay over the next 60 days."),
                  verdict="breaks", metric=r["liquid_60d"],
                  changed=[("S6 days at half pay after -80%", "~60 (Draft 50)", f"{r['short_days']} (unchanged rule)")])


@question("S6b", "redteam", "Unbonding sell wall, after a crash and after a pump",
          "Locked pledges release 30 epochs after they fall: what does that do to a thin pool?",
          ["pool.depth_usd", "shock.crash", "shock.pump"], "further price fall from a crash exit wave at default depth",
          "< 25%", margin=lambda P: 0.25 - reserve_sale_impact(700_000 * (1 + P["shock.crash"]) * 0.5, P["pool.depth_usd"]),
          knobs=[("pool.depth_usd", 1e4, 1e7)], source=SRC)
def unbonding_sell_wall(P: Params) -> Result:
    crash_unlock = 700_000 * (1 + P["shock.crash"]) * 0.5
    i1 = reserve_sale_impact(crash_unlock, P["pool.depth_usd"])
    # pump: dollar-anchored pledges need 1/(1+pump) of the UNB; the rest is released
    lock_after = 700_000 * (1 + P["shock.pump"])
    rel = lock_after * (1 - 1 / (1 + P["shock.pump"]))
    depth_after = P["pool.depth_usd"] * math.sqrt(1 + P["shock.pump"])
    i2 = reserve_sale_impact(rel, depth_after)
    return Result(answer=(f"After -80% and half the contributors leaving, {usd(crash_unlock)} unlocks into a {usd(P['pool.depth_usd'])} "
                          f"pool: a further {pct(i1)} fall if sold at once. New: after a {1 + P['shock.pump']:.0f}x pump, "
                          f"dollar-anchored pledges need a fifth of the UNB, so {usd(rel)} of UNB is released 30 epochs later "
                          f"into a pool about {usd(depth_after)} deep: a {pct(i2)} fall if sold. The pledge rule sells the top."),
                  verdict="breaks", metric=i1)


@question("S7", "redteam", "Sell pressure from 100M UNB vesting over 6-12 months (Draft 51 sizes)",
          "Re-run S7 with 6 and 12 month vests (S7 used 9). A stress test of a block size, not a plan.",
          ["pool.depth_usd", "supply.launch_price"], "price after the vest, $100k depth, $2k/mo demand, 30% sold", ">= 0.8x",
          source=SRC + "; no such block is planned")
def vesting_sell_pressure(P: Params) -> Result:
    rows = []
    for months in (6, 9, 12):
        for s in (0.3, 0.7):
            for d in (2_000, 50_000):
                p = legacy.s7_price(100_000, s, d, months=months) / 0.001
                rows.append((months, pct(s), usd(d), f"{p:.2f}x"))
    key = legacy.s7_price(100_000, 0.3, 2000, months=12) / 0.001
    return Result(answer=(f"Vest length barely matters: what is sold is the same 100M UNB. At $2k/month of paid demand the price "
                          f"ends at {key:.2f}x (12-month vest, 30% sold); at $50k/month it rises. Demand decides, not the vest."),
                  verdict="depends on paid demand above ~$10k/month", metric=key,
                  table=table(["vest months", "sold", "paid demand/mo", "price at end of vest"], rows))


@question("S8", "redteam", "Listing priority race under Draft 51",
          "Each node posts its own root at first listing; the reserve posts hourly. Can a copier take credit?",
          ["gas.write_usd"], "copier window when the contributor waits for the reserve root", "<= 1 hour", source=SRC)
def listing_priority_race(P: Params) -> Result:
    return Result(answer=(f"Mostly closed: posting its own root costs the contributor {usd(P['gas.write_usd'])} from its first claim. "
                          f"A contributor whose relayer will not wait and who spreads before the hourly reserve root is exposed for up "
                          f"to an hour (was 24). Re-encrypted copies remain separate entries; Draft 51 gives them no exploration "
                          f"share outside gaps and no stake demotion, so a copy earns only on price."),
                  verdict="holds", metric=1.0,
                  changed=[("S8 copier window", "24 h (daily reserve root)", "1 h (hourly), 0 if the node posts its own root")])
