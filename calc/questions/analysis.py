"""X1-X4: questions proposed by the token-thesis analysis run (26 Oct 2026, ANALYSIS.md 'New questions for
the economy calculator'), renumbered to avoid clashing with Q8-Q14. Its q10, q11, q13 and q14 are covered by
Q11, Q10, Q9 and Q4; q15 (countercyclical bid) is not modelled beyond Q4's locked-UNB column."""

from ..fmt import pct, table, usd
from ..headline import seats_needed, stake_for_capture
from ..models.fees import self_pay_loss
from ..models.identity import id_cost
from ..models.pool import accumulate
from ..models.pos import seat_exit_loss
from ..params import Params
from ..registry import question, Result

SRC = "ANALYSIS.md, unbrowse-token-thesis-2026-10-26"


def _x1_bond(P, revert=None, days=1):
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"])
    r = accumulate(m, P["seats.fixed_bond_usd"], P["pool.depth_usd"], P["fees.pool_fee"], days,
                   P["pool.revert_per_day"] if revert is None else revert, P["pool.twap_days"],
                   hold_months=P["attack.hold_months"])
    carry = P["identity.capital_apr"] * m * P["seats.fixed_bond_usd"] * (30 * P["attack.hold_months"] + P["pos.unbond_epochs"]) / 365
    return r["net_if_sold_back"] + carry, r["paid"]


@question("X1", "analysis", "Exit loss, not purchase cost, as the seat KPI",
          "Attacker's net USD loss to hold 3 of 5 seats on 50% of routes for attack.hold_months, then exit (fixed $50 bond "
          "and pos_seats), against the $10k target.",
          ["seats.fixed_bond_usd", "seats.honest_seats", "pool.depth_usd", "pool.revert_per_day", "fees.pool_fee",
           "attack.p_detect_seat", "attack.hold_months", "pos.honest_stake_usd", "seats.target_cost_usd"],
          "exit loss, fixed $50 bond at default depth", ">= $10,000",
          assumptions=["Capital comes back when the seat is released; only slippage, fees, carry and any slash are lost "
                       "(Gans and Halaburda: an attack is cheap when the capital is recoverable)."],
          margin=lambda P: _x1_bond(P)[0] - P["seats.target_cost_usd"], knobs=[("seats.fixed_bond_usd", 10, 5000)],
          source=SRC + " q8")
def exit_loss_as_kpi(P: Params) -> Result:
    rows = []
    for rv in (0.0, P["pool.revert_per_day"], 1.0):
        loss, paid = _x1_bond(P, rv)
        rows.append(("$50 bond", pct(rv), usd(paid), usd(loss)))
    s = stake_for_capture(P["pos.honest_stake_usd"], P["seats.target_route_share"])
    rows.append((f"pos_seats at {usd(P['pos.honest_stake_usd'])}", "-", usd(s), usd(seat_exit_loss(P, s))))
    loss, paid = _x1_bond(P)
    return Result(
        answer=(f"Purchase cost overstates security. The $50 bond needs {usd(paid)} up front but loses the attacker only "
                f"{usd(loss)} once it sells back (with other traders reverting {pct(P['pool.revert_per_day'])} a day); "
                f"pos_seats at the default stake loses {usd(seat_exit_loss(P, s))} of {usd(s)}. Report the loss, and judge it "
                f"against the gain (Q9), not against $10k."),
        verdict="breaks" if loss < P["seats.target_cost_usd"] else "holds", metric=loss,
        table=table(["design", "others revert a day", "capital paid", "exit loss"], rows))


@question("X2", "analysis", "Slow accumulation premium",
          "Cost over spot value when buying seat collateral over 1, 7, 30, 90 days.",
          ["pool.depth_usd", "pool.revert_per_day", "seats.fixed_bond_usd", "seats.honest_seats"],
          "paid / spot value at N = 30 days, default reversion", ">= 1.25, else drop the 'gets harder as they drive UNB up' claim",
          margin=lambda P: _x2(P, 30, P["pool.revert_per_day"]) - 1.25, knobs=[("pool.depth_usd", 1e3, 1e6)],
          source=SRC + " q9")
def slow_accumulation_premium(P: Params) -> Result:
    rows = [(d, f"{_x2(P, d, 0.0):.3f}", f"{_x2(P, d, P['pool.revert_per_day']):.3f}", f"{_x2(P, d, 1.0):.3f}")
            for d in (1, 7, 30, 90)]
    v = _x2(P, 30, P["pool.revert_per_day"])
    return Result(
        answer=(f"Spread over 30 days the attacker pays {v:.3f}x spot for {usd(seats_needed(P['seats.honest_seats'], 0.5) * P['seats.fixed_bond_usd'])} "
                f"of $50 bonds at {usd(P['pool.depth_usd'])} depth: the 'harder as they drive it up' effect is a one-day "
                f"effect and disappears with patience."),
        verdict="breaks" if v < 1.25 else "holds", metric=v,
        table=table(["days", "no other traders", f"others revert {pct(P['pool.revert_per_day'])}/day", "full reversion"], rows))


def _x2(P, days, revert):
    m = seats_needed(P["seats.honest_seats"], P["seats.target_route_share"])
    r = accumulate(m, P["seats.fixed_bond_usd"], P["pool.depth_usd"], P["fees.pool_fee"], days, revert, P["pool.twap_days"],
                   hold_months=0, sell_back=False)
    return r["paid"] / (m * P["seats.fixed_bond_usd"])


def _x3(P, per_paid):
    gas_per_usd = 3 * P["gas.write_usd"] / (P["gas.lines_per_claim"] * P["fees.fee_usd"])
    swap = 2 * P["fees.pool_fee"]
    out = {}
    for name, site, hold in (("{route}", False, False), ("{route, site}", True, False), ("{route, site, holders}", True, True)):
        out[name] = per_paid - self_pay_loss(P["fees.split"], site, hold) - gas_per_usd - swap * (per_paid > 0)
    return out


@question("X3", "analysis", "Issuance wash by role set",
          "Profit per $1 self-paid when issuance (or an earned-only release) pays per paid dollar, for role sets {route}, "
          "{route, site}, {route, site, holders}.",
          ["issuance.per_paid_usd", "fees.split", "gas.write_usd", "gas.lines_per_claim", "fees.fee_usd", "fees.pool_fee"],
          "best profit per $1 self-paid at issuance.per_paid_usd, without attestation", "< 0",
          assumptions=["Self-payment loses only the shares paid to roles the payer does not own (A16; Lean wash_* theorems).",
                       "Draft 51 mints nothing (§7), so the wash pays only under paid_use issuance or Q14's earned-only release."],
          margin=lambda P: -max(_x3(P, P["issuance.per_paid_usd"]).values()),
          knobs=[("issuance.per_paid_usd", 0.0, 2.0)], source=SRC + " q12")
def issuance_wash_by_role(P: Params) -> Result:
    rows = []
    for pp in (0.0, 0.05, 0.1, 0.5, P["issuance.per_paid_usd"]):
        r = _x3(P, pp)
        rows.append((usd(pp),) + tuple(f"{v:+.3f}" for v in r.values()))
    best = max(_x3(P, P["issuance.per_paid_usd"]).values())
    return Result(
        answer=(f"Owning route, site and holders, a self-payer loses nothing, so any issuance per paid dollar is profit: "
                f"{best:+.3f} per $1 at {usd(P['issuance.per_paid_usd'])} of UNB per paid dollar. Draft 51 (no issuance) "
                f"is safe. An earned-only release (Q14) is safe only if it counts dollars from attested unrelated payers."),
        verdict="breaks" if best >= 0 else "holds", metric=best,
        table=table(["UNB issued per paid $", "{route}", "{route, site}", "{route, site, holders}"], rows))


@question("X4", "analysis", "Grant farming: G x P(vest) - entry cost",
          "Farmer profit per identity for a starter grant G, and the largest grant that is not farmed, by identity rule.",
          ["grant.usd", "grant.p_vest_farmer", "pledge.deposit_usd", "identity.personhood_usd", "refund51.min_lines",
           "fees.fee_usd"],
          "farmer profit per identity at grant.usd, self-paid record", "< 0",
          margin=lambda P: -(P["grant.usd"] * P["grant.p_vest_farmer"] - id_cost(P, "refund", True)),
          knobs=[("grant.usd", 0.1, 200), ("grant.p_vest_farmer", 0.05, 1.0)], source=SRC + " q16; Q3")
def grant_farming(P: Params) -> Result:
    rows = []
    for name, c in (("none", id_cost(P, "none")), ("record, self-paid", id_cost(P, "refund", True)),
                    ("record, paid to others", id_cost(P, "refund", False)), ("personhood", id_cost(P, "personhood"))):
        rows.append((name, usd(c), usd(P["grant.usd"] * P["grant.p_vest_farmer"] - c), usd(c / P["grant.p_vest_farmer"])))
    prof = P["grant.usd"] * P["grant.p_vest_farmer"] - id_cost(P, "refund", True)
    return Result(
        answer=(f"A {usd(P['grant.usd'])} grant vesting for the farmer {pct(P['grant.p_vest_farmer'])} of the time earns "
                f"{usd(prof)} per identity with a self-paid record. The largest safe grant is the entry cost over "
                f"P(vest): cents without personhood, about {usd(id_cost(P, 'personhood') / P['grant.p_vest_farmer'])} with it."),
        verdict="breaks" if prof >= 0 else "holds", metric=prof,
        table=table(["identity rule", "entry cost", "farmer profit per id", "largest safe grant"], rows))
