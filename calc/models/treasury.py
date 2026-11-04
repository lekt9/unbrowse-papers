"""Treasury vesting (A24) and the red team's milestone wash (S3)."""


def vested(total, month, cliff=12, linear=36):
    if month < cliff:
        return 0.0
    return min(total, total * (month - cliff) / linear)


def milestone_wash_cost(target, fee, batch, gas, months=3, claimants=3, round_trip=0.01):
    """Red team S3: owner of route, site and holders pays itself to fake a paid-volume gate."""
    lines = target / fee * months
    claims = lines / batch * claimants
    g = claims * gas
    pool = target / 30 * round_trip
    return {"claims": claims, "gas": g, "pool": pool, "total": g + pool, "capital": target / 30}
