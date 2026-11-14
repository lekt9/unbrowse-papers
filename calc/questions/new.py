"""Failure modes no earlier question covered, found while building and sweeping the calculator."""
import math

from ..fmt import num, pct, table, usd
from ..headline import cp_round_trip, map_peak, map_routes, refund_padding, SPLITS
from ..models.identity import id_cost
from ..models.pool import dump_then_buy_net
from ..params import Params
from ..registry import question, Result


@question("N1", "new", "Self-paid records satisfy every 'record' boundary",
          "Draft 51's boundaries (refund right, key-share seat) need a payer record of 20 paid lines on 3 sites over 2 "
          "epochs. What does a record cost if the lines are paid to yourself?",
          ["refund51.min_lines", "refund51.min_sites", "fees.fee_usd", "identity.domain_usd_year", "gas.write_usd"],
          "cost of one record, self-paid, excluding the shared domains", ">= $0.20 (what the paper assumes)",
          assumptions=["Self-payment on an own route, own site and own holders loses 0 (A16, Lean wash_own_everything).",
                       "A23 and A25 count lines on any 3 sites; only travelling reputation requires domains another wallet claimed."],
          margin=lambda P: id_cost(P, "refund", True, sponsored=False, deposit=0) - P["refund51.min_lines"] * P["fees.fee_usd"],
          knobs=[("fees.fee_usd", 0.0001, 0.1)], source="calculator sweep, 26 Oct")
def self_paid_records(P: Params) -> Result:
    c = id_cost(P, "refund", True, sponsored=False, deposit=0)
    paid = P["refund51.min_lines"] * P["fees.fee_usd"]
    return Result(answer=(f"{usd(c)} per record (one write) plus {usd(3 * P['identity.domain_usd_year'])}/year for 3 domains shared "
                          f"by every identity, against {usd(paid)} if the 20 lines are paid to others. Fix: count only lines on "
                          f"domains whose escrow another wallet claimed, as travelling reputation already does (§10), or require "
                          f"lines paid to at least 3 distinct contributors."),
                  verdict="breaks", metric=c)


@question("N2", "new", "Splits without a holder share make failed lines free and leave keys unheld",
          "60/30/5/5 and 60/35/5 (Annex D) drop the holders' share (§38's 10%; 5% under 55/30/5/5/5, adopted in spec "
          "§47.2). What happens to rules that lean on it?",
          ["fees.split", "fees.fee_usd", "refund51.max_fail_rate"], "holder share under the chosen split", "> 0",
          margin=lambda P: SPLITS[P["fees.split"]][2] - 1e-9, source="calculator, Annex D vs A23/§6")
def splits_without_holders(P: Params) -> Result:
    rows = []
    R = max(1, round(map_routes(P, map_peak(P))))
    for s in SPLITS:
        h = SPLITS[s][2]
        pad = refund_padding(R, P["fees.fee_usd"], h, P["refund51.max_fail_rate"], P["refund51.min_lines"],
                             P["gas.write_usd"], P["gas.lines_per_claim"])
        rows.append((s, pct(h), usd(h * P["fees.fee_usd"]), usd(pad["cost"]), "yes" if h > 0 else "no holders (E6)"))
    return Result(answer=("Under 60/30/5/5 or 60/35/5 a failed line pays nothing (the constitution's 'every failed line pays the holders' "
                          f"share' becomes zero), copying the map's {num(R)} bodies (month {map_peak(P)}) by padding costs only "
                          "gas, and no route attracts a key-share holder (E6). Choosing a fork means redesigning holding and "
                          "the refund right's floor."
                          + (f" Under the chosen split {P['fees.split']} holders take {pct(SPLITS[P['fees.split']][2], 2)} of "
                             f"each line, so a failed line pays them and copying by padding costs {usd(refund_padding(R, P['fees.fee_usd'], SPLITS[P['fees.split']][2], P['refund51.max_fail_rate'], P['refund51.min_lines'], P['gas.write_usd'], P['gas.lines_per_claim'])['cost'])} (H1)."
                             if SPLITS[P["fees.split"]][2] > 0 else "")),
                  verdict="holds" if SPLITS[P["fees.split"]][2] > 0 else "breaks", metric=SPLITS[P["fees.split"]][2],
                  table=table(["split", "holder share", "a failed line pays", f"copy {num(R)} bodies by padding", "holders"], rows))


@question("N3", "new", "Dump-then-buy: when does a borrowed dump make seat bonds free?",
          "With a lending market, an attacker dumps borrowed UNB, others follow, and it buys seat bonds in the dip. "
          "How much panic selling makes it profitable?",
          ["pool.panic_follow", "pool.depth_usd", "seats.seat_bond_usd", "lending.borrow_apr"],
          "attacker net cost at launch depth $10k", "> 0",
          margin=lambda P: dump_then_buy_net(P, 10_000, P["pool.panic_follow"]),
          knobs=[("pool.panic_follow", 0.0, 2.0)], source="calculator, Q5 sweep")
def dump_then_buy(P: Params) -> Result:
    rows = [(pct(f), usd(dump_then_buy_net(P, 10_000, f)), usd(dump_then_buy_net(P, 100_000, f))) for f in (0.0, 0.25, 0.5, 1.0)]
    return Result(answer=("At $10k depth the dump pays for itself once others sell about a quarter as much as the attacker dumped; "
                          "at $100k it costs about the loan interest. Thin launch pools plus any UNB lending market make seat "
                          "bonds cheap or free; a bond is only as strong as the pool it is bought in."),
                  verdict="breaks" if dump_then_buy_net(P, 10_000, P["pool.panic_follow"]) <= 0 else "holds",
                  metric=dump_then_buy_net(P, 10_000, P["pool.panic_follow"]),
                  table=table(["others' panic selling (x attacker dump)", "net cost, $10k depth", "net cost, $100k depth"], rows))


@question("N4", "new", "TWAP manipulation of dollar anchors",
          "Every dollar anchor (pledges, credits, relayer pay) converts at the pool's own TWAP. What does it cost to "
          "double or halve the TWAP for one epoch?",
          ["pool.depth_usd", "fees.pool_fee"], "round-trip cost to double TWAP for a day at default depth",
          "> $10,000", margin=lambda P: _n4(P, P["pool.depth_usd"]) - 10_000, knobs=[("pool.depth_usd", 1e4, 1e7)],
          source="Annex B 'Dollar anchors'; red team row 24")
def twap_manipulation(P: Params) -> Result:
    rows = [(usd(d), usd(_n4(P, d))) for d in (10_000, 100_000, 1_000_000)]
    return Result(answer=(f"Doubling the price takes buying {pct(math.sqrt(2) - 1)} of the pool's USDC; held for an epoch and sold "
                          f"back it costs {usd(_n4(P, P['pool.depth_usd']))} at {usd(P['pool.depth_usd'])} depth (fees only, if "
                          f"nobody trades against it; arbitrage makes it dearer). Doubling TWAP halves every UNB pledge requirement "
                          f"and doubles what a dollar of relayer pay buys in UNB."),
                  verdict="breaks" if _n4(P, P["pool.depth_usd"]) < 10_000 else "holds", metric=_n4(P, P["pool.depth_usd"]),
                  table=table(["depth", "cost to double TWAP for one epoch, sold back"], rows))


def _n4(P, depth):
    value = depth * (1 - 1 / math.sqrt(2))           # UNB worth this much at spot doubles the price
    paid, got = cp_round_trip(value, depth, P["fees.pool_fee"])
    return paid - got
