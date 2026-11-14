"""Bounties, spec §80 (owner, 2 Nov 2026; adopted the same evening). Replaces the Draft 50 bounty and treasury
match of S4: a bounty is a stake in UNB, released only by the poster's own counting call to the entry whose signed
line names the stake and the report (spec §84, 3 Nov 2026), with no reserve, match or swap. Each release after a failed route
goes to a different (builder, route), which the chain below assumes."""
from ..fmt import num, pct, table
from ..models.bounty import bounty_chain, bounty_release, bounty_window
from ..params import Params
from ..registry import question, Result

SRC = "spec §80 (notes/unb-spec.md), protocol/spec/08-bounties.md R8.5, R8.9, R8.26 to R8.30; formal/UnbEconomy.lean §12"
KEYS = ["bounty.builder_share", "bounty.burn", "bounty.platform", "bounty.minimum_unb", "bounty.respond_window_epochs"]


def _self_back(P, x, owns_platform=False):
    r = bounty_release(x, P["bounty.builder_share"], P["bounty.burn"], P["bounty.platform"])
    return r["builder_net"] + r["left"] + (r["platform"] if owns_platform else 0)


@question("D1", "redteam", "Bounties: does self-dealing, stiffing or a failed route move UNB it shouldn't?",
          "Under spec §80 (adopted 2 Nov 2026), can a poster that builds its own bounty profit, can a poster keep its UNB "
          "by ignoring a builder, and does a failed route's stake stay conserved as it moves on?",
          KEYS, "self-dealer's UNB back per UNB staked, owning everything but the burn", "< 1",
          margin=lambda P: 1 - _self_back(P, 20 * P["bounty.minimum_unb"], True) / (20 * P["bounty.minimum_unb"]),
          source=SRC)
def bounty_stakes(P: Params) -> Result:
    b, u, p = P["bounty.builder_share"], P["bounty.burn"], P["bounty.platform"]
    x = 20 * int(P["bounty.minimum_unb"])
    back, back_all = _self_back(P, x), _self_back(P, x, True)
    rows = []
    for share in (b, 0.2) if b != 0.2 else (b,):
        r = bounty_release(x, share, u, p)
        rows.append([pct(share), num(x), num(r["builder_net"]), num(r["burn"]), num(r["platform"]), num(r["left"])])
    chain = bounty_chain(x, b, u, p, 4)
    for c in chain:
        if c["builder_net"] + c["burn"] + c["platform"] + c["left"] != c["stake"]:
            raise ValueError(f"bounty release {c['release']} does not conserve its stake: {c}")
    burned = sum(c["burn"] for c in chain)
    w = P["bounty.respond_window_epochs"]
    t = table(["builder share", "stake", "builder nets", "burned", "platform", "left staked for the poster"], rows)
    t += "\n\n" + table(["release after k-1 failures", "stake", "builder nets", "burned", "platform", "left"],
                        [[c["release"], num(c["stake"]), num(c["builder_net"]), num(c["burn"]), num(c["platform"]),
                          num(c["left"])] for c in chain])
    return Result(
        answer=(f"No. A poster that builds and verifies its own {num(x)} UNB bounty gets back {num(back)} UNB "
                f"({pct(back / x)}); owning the platform too, {num(back_all)} ({pct(back_all / x)}): it always loses the "
                f"burn, and no reserve, match or top-up pays it anything (Unb.bounty_self_dealing_loses). A poster that "
                f"stays silent past {w:g} epochs loses all {num(bounty_window(x, 'silence'))} UNB to the burn; a decline "
                f"burns {bounty_window(x, 'decline')} (Unb.bounty_only_silence_burns), so the open weak point is a poster "
                f"declining a working route for free, checked only by its public record of declines. After 4 releases "
                f"on routes that each failed, {num(chain[-1]['left'])} UNB is still staked for the poster and "
                f"{num(burned)} has been burned; every release conserves the stake (Unb.bounty_rerelease_conserves)."),
        verdict="holds", metric=back_all / x,
        numbers=[("builder nets per release", pct(b - u - p)), ("self-dealer back", pct(back / x)),
                 ("respond window", f"{w:g} epochs")],
        table=t,
        changed=[("bounty farming (S4)", "100 matched bounties pay $500 for gas", "self-dealing returns 90% of stake")])
