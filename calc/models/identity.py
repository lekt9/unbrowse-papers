"""Dollar cost of one more identity for an attacker that makes many (Sybil cost)."""

from ..params import Params


def id_cost(P: Params, record: str = "none", self_paid: bool = True, sponsored: bool = True, hold_days: int = 30,
            deposit: float | None = None) -> float:
    """Dollar cost of one extra identity for an attacker that makes many.
    record: 'none' | 'refund' (A23: 20 paid lines on 3 sites over 2 epochs) | 'personhood'.
    self_paid: the record is built paying its own routes on its own 3 domains with its
    own holders, which loses nothing (A16 wash_own_everything); else it pays others."""
    write = 0.0 if sponsored else P["gas.write_usd"]
    dep = P["pledge.deposit_usd"] if deposit is None else deposit
    deposit_carry = dep * P["identity.capital_apr"] * hold_days / 365
    rec = 0.0
    if record == "refund":
        rec = 0.0 if self_paid else P["refund51.min_lines"] * P["fees.fee_usd"]
    elif record == "personhood":
        rec = P["identity.personhood_usd"]
    return write + rec + deposit_carry
