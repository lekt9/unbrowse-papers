"""Bounty stakes (spec §80, adopted 2 Nov 2026), in integer UNB rounded down as the contract does: release split,
a failed route's re-release, and the burn when the respond window closes in silence."""


def bounty_release(x: int, beta: float, burn: float, platform: float) -> dict:
    """Release of a bounty stake of x UNB (spec §80 item C, R8.9; integer UNB, rounded down as the contract does).
    The builder is credited floor(beta x); burn and platform come out of that part; the rest stays staked on the
    route in the poster's name. Mirrors formal/UnbEconomy.lean bounty_release_conserves."""
    x = int(x)
    bps = lambda s: round(s * 10_000)                    # shares as basis points, so the floor is exact
    bp, bu, pl = x * bps(beta) // 10_000, x * bps(burn) // 10_000, x * bps(platform) // 10_000
    if not bu + pl <= bp <= x:
        raise ValueError(f"bounty release: burn {bu} + platform {pl} must fit in the builder's part {bp} <= {x}")
    return {"builder_net": bp - bu - pl, "burn": bu, "platform": pl, "left": x - bp}


def bounty_chain(x: int, beta: float, burn: float, platform: float, releases: int) -> list[dict]:
    """A bounty stake through `releases` releases: after each, the route fails and what is left moves to the next route
    the poster verifies, whose builder gets beta of what remains (spec §80 item F, R8.5)."""
    rows, left = [], int(x)
    for k in range(1, releases + 1):
        r = bounty_release(left, beta, burn, platform)
        rows.append({"release": k, "stake": left, **r})
        left = r["left"]
    return rows


def bounty_window(x: int, answer: str) -> int:
    """UNB burned from a bounty stake of x when the respond window closes (spec §80 item E, R8.28)."""
    return int(x) if answer == "silence" else 0
