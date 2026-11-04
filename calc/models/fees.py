"""What the fee split pays and to whom: a self-payer's loss (A16), company revenue, supply locked by listing and
holding at a volume (§9), Zipf holder cover (H1/H2) and a copier's income (§10, §14, A8)."""
import math

from ..headline import SPLITS, zipf_norm


def self_pay_loss(split, own_site, own_holders, own_platform=False):
    """Share of a fake fee a self-payer loses (A16; Lean wash_* theorems). The burn share is
    always lost; the platform share too unless the self-payer is the platform (§33.4)."""
    c, s, h, b, f = SPLITS[split]
    return s * (not own_site) + h * (not own_holders) + b + f * (not own_platform)


def zipf_cover(routes, s, pool_usd, thresh_usd, per=1.0):
    """Routes ranked Zipf(s) share `pool_usd` a month; a route is covered when pool x its share / per >= thresh_usd.
    Returns (share of routes covered, share of fetches on covered routes, top route's take / per, median's / per)."""
    n = max(1, int(round(routes)))
    H = zipf_norm(n, s)
    top, med = pool_usd / H / per, pool_usd * (n // 2 + 1) ** -s / H / per
    if pool_usd <= 0:
        return 0.0, 0.0, 0.0, 0.0
    k = n if thresh_usd <= 0 else min(n, math.floor((pool_usd / (per * thresh_usd * H)) ** (1 / s)))
    return k / n, (zipf_norm(k, s) / H if k > 0 else 0.0), top, med


def company_revenue(split, paid_usd_month, cashout_share, pool_fee, flat_fee=0.0, lp_share=1.0, unit="usd_quoted"):
    """Company income a month: platform share of fees, plus LP fee on swaps, plus any flat fee.
    unit 'unb' / 'usd_quoted': buyers buy UNB to pay; earners cash out `cashout_share`.
    unit 'usdc' (spec §41): payments never cross the pool; only the burn share is swapped for
    UNB, and earners, paid in USDC, cash out nothing. Bond buys, onboarding sales and other
    trading are not counted here."""
    c, s, h, b, f = SPLITS[split]
    swaps = paid_usd_month * b if unit == "usdc" else paid_usd_month * (1 + cashout_share)
    return f * paid_usd_month + lp_share * pool_fee * swaps + flat_fee * swaps


def copier_income(route_income_month, draft, eps=0.05, original_short=True, demotion_days=14):
    """A re-encrypted exact copy, month one. Draft 50: newcomer share eps went by
    contributor reputation, and an entry short of pledge for 14 epochs lost the default
    pick to a staked rival within 0.05. Draft 51: exploration only on gaps, no demotion."""
    if draft == 50:
        frac = eps
        if original_short:
            frac = eps * demotion_days / 30 + (30 - demotion_days) / 30
        return route_income_month * frac
    return 0.0


def locked_at_volume(routes, monthly_usd, split="60/30/10", k=1.0, list_floor=1.0, hold_floor=0.1, holders=5):
    c, s, h, _, _ = SPLITS[split]
    listing = max(routes * list_floor, k * c * monthly_usd)
    listing_sum = k * c * monthly_usd + routes * list_floor     # upper: every entry pays floor + scaled
    holding = k * h * monthly_usd + routes * holders * hold_floor
    return {"listing_low": listing, "listing_high": listing_sum, "holding": holding,
            "total_high": listing_sum + holding}
