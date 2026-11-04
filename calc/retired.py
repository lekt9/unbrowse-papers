"""Retired mechanisms: the questions whose rule the protocol spec has since retired, and the values they keep pinned.

The spec (protocol/spec/*.md, rules R*.*) and protocol/params.toml are the source of truth. A question listed in
QUESTIONS models a rule the spec retired (seats, key shares and the ring, pledges, the bond price, the sponsor, starter
grants, earned release, delegation, the earned refund right, ratings). It stays runnable as history: REPORT.md lists it
under "Historical", the UNDECIDED pass and the missed-anything flips skip it, and its verdict is never counted with the
current ones. Every parameter only a retired rule uses lives in calc/historical.toml, pinned at the value it had when
the rule was retired; tests/test_retired.py runs every current question with those parameters removed, so a current
question cannot read one. Where a current parameter's default changed and a historical question needs the old value,
PIN restores it for historical questions only (applied by registry.question, and by headline.pin_historical for the
page). The drift audit that produced this list: calc/DRIFT-2026-11-04.md."""
from typing import Any

SEATS = "spec §51 (28 Oct 2026; R7.1, R7.2, R7.7, R7.14): no holder sets, key shares, ring or seats"
PLEDGE = "spec §85 (2 Nov 2026; R6.3 to R6.7 retired, R6.8): no per-route pledges and no bond price; the bond is the wallet's own stake from zero"
RELEASE = "R9.1 and R9.14 (spec §7, §80): nothing is minted after genesis and the reserve pays no reward, so no UNB is released per paid dollar"
SPONSOR = "spec §76 (1 Nov 2026; R9.17 to R9.21) and R11.4: no sponsor, faucet, trial credit or free UNB"
REFUND = "spec §70.1 item 2 (R4.20 to R4.22): the free-failure cap replaced the earned refund right"
REDTEAM = "reproduction of the archived Draft 50 red team, kept byte-identical"
MARKET = "reproduction of the archived Draft 50 market Monte Carlo, kept byte-identical"

QUESTIONS: dict[str, str] = {
    "R1": SEATS,
    "R2": SEATS,
    "G2": SEATS + " (the per-seat fee priced seat reads)",
    "Q1": PLEDGE + "; " + SEATS,
    "Q2": RELEASE + " (issuance is a counterfactual)",
    "Q3": SPONSOR + "; R9.23 removed the deposit",
    "Q4": PLEDGE,
    "Q5": SEATS + "; " + PLEDGE,
    "Q7": "spec §70.1 item 1 (31 Oct 2026): the token is live on Arc mainnet, so a USDC-first launch with a token trigger is moot",
    "S0": REDTEAM,
    "S1": REDTEAM + "; spec §77 (1 Nov 2026): the client suggests no price, the cold start at today's rules is Q6",
    "S2": REDTEAM + "; " + SEATS,
    "S3": REDTEAM + "; spec §68 (R9.12): the team and treasury lines unlock by 3- and 6-month locks",
    "S4": REDTEAM + "; spec §80 retired the Draft 50 bounty and match (D1 checks the current bounty)",
    "S5": REDTEAM + "; " + REFUND,
    "S6": REDTEAM + "; " + PLEDGE,
    "S6b": REDTEAM + "; " + PLEDGE,
    "S7": REDTEAM + "; spec §68 (R9.3, R9.12) replaced the Draft 51 allocation and vesting",
    "S8": REDTEAM + "; listing order is set by the first root posted (R2.19, R2.20)",
    "E0": MARKET,
    "E1": MARKET + "; ranking is spec §47.1 and §61 (R5.x)",
    "E3": MARKET + "; spec §78 (1 Nov 2026): no ratings",
    "E4": MARKET + "; " + REFUND,
    "E5": MARKET + "; " + SEATS,
    "E6": MARKET + "; " + SEATS + " (the 5% is the serving share, R4.3)",
    "E7": MARKET + "; " + SPONSOR,
    "E9": MARKET + "; spec §78 (1 Nov 2026): no ratings",
    "P2": PLEDGE,
    "P3": PLEDGE,
    "P4": SPONSOR + "; R9.14: the reserve sells nothing for gas",
    "P8": "spec §41 (27 Oct 2026; R0.6): payments are in USDC, so no fee is quoted in UNB",
    "P10": "spec §70.1 item 1 (31 Oct 2026): the token is live, so the token-research trigger is moot",
    "P11": "spec §68 (R9.3): the genesis allocation has no partner line; spec §73 retired partner bonds (R9.24)",
    "P12": "the 22-24 Oct knob sweeps were never ported and describe Draft 51 knobs",
    "N1": SEATS + "; " + REFUND,
    "N2": REFUND + " (a failed line within the cap pays nobody, R4.22); " + SEATS,
    "N3": SEATS + "; " + PLEDGE,
    "N4": "R0.6 and R6.2 (spec §48.1, §85): no rule reads a price feed or a time-weighted price",
    "Q8": SEATS,
    "Q9": SEATS,
    "Q10": SEATS + "; spec §89 (4 Nov 2026): no delegation, so no liquid-staking wrapper",
    "Q11": SEATS,
    "Q12": SEATS,
    "Q13": SEATS,
    "Q14": SEATS + "; " + RELEASE,
    "X1": SEATS,
    "X2": SEATS,
    "X3": RELEASE,
    "X4": SPONSOR,
    "F1": SEATS + "; " + RELEASE,
    "F2": SEATS + "; " + RELEASE,
    "F3": SEATS + "; " + RELEASE,
    "F4": SEATS + "; " + RELEASE,
    "F5": SEATS + "; " + RELEASE,
    "F6": SEATS + "; " + RELEASE,
    "H1": SEATS + " (the 5% is the serving share, R4.3; H2 checks it)",
    "B1": PLEDGE + "; R6.12: capacity never reads stake",
}

# current key -> (current default, value a historical question keeps). Applied only when the key is at its current
# default, so an explicit --set still reaches a historical question.
PIN: dict[str, tuple[Any, Any]] = {
    "flywheel.release_rule": ("none", "paid"),
}


def pin(P):
    """P with PIN's historical values where P holds the current default (P unchanged otherwise)."""
    d = {k: old for k, (cur, old) in PIN.items() if k in P and P[k] == cur}
    return P.with_(d) if d else P
