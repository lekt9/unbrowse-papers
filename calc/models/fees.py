"""What the fee split pays and to whom: a self-payer's loss (A16), company revenue, supply locked by listing and
holding at a volume (§9), Zipf holder cover (H1/H2) and a copier's income (§10, §14, A8)."""
import math

from ..headline import SPLITS, zipf_norm


def self_pay_loss(split: str, own_site: bool, own_holders: bool, own_platform: bool = False) -> float:
    """Share of a fake fee a self-payer loses (A16; Lean wash_* theorems). The burn share is
    always lost; the platform share too unless the self-payer is the platform (§33.4)."""
    c, s, h, b, f = SPLITS[split]
    return s * (not own_site) + h * (not own_holders) + b + f * (not own_platform)


def zipf_cover(routes: float, s: float, pool_usd: float, thresh_usd: float,
               per: float = 1.0) -> tuple[float, float, float, float]:
    """Routes ranked Zipf(s) share `pool_usd` a month; a route is covered when pool x its share / per >= thresh_usd.
    Returns (share of routes covered, share of fetches on covered routes, top route's take / per, median's / per)."""
    n = max(1, int(round(routes)))
    H = zipf_norm(n, s)
    top, med = pool_usd / H / per, pool_usd * (n // 2 + 1) ** -s / H / per
    if pool_usd <= 0:
        return 0.0, 0.0, 0.0, 0.0
    k = n if thresh_usd <= 0 else min(n, math.floor((pool_usd / (per * thresh_usd * H)) ** (1 / s)))
    return k / n, (zipf_norm(k, s) / H if k > 0 else 0.0), top, med


def company_revenue(split: str, paid_usd_month: float, cashout_share: float, pool_fee: float, flat_fee: float = 0.0,
                    lp_share: float = 1.0, unit: str = "usd_quoted", withheld: float = 0.0,
                    entry_share: float = 1.0) -> float:
    """Company income a month: platform share of fees, plus lp_share of the pool fee on swaps, plus any flat fee (the
    trade tax) on swaps.
    unit 'unb' / 'usd_quoted' (history): buyers buy UNB to pay; earners cash out `cashout_share`.
    unit 'usdc' (spec §41, R9.27): payments never cross the pool; the protocol swaps the burn share and the withheld
    share of listing wallets' claims (R6.9), counted here on the entry's part of the contributor share (R6.25:
    entry_share x contributor). Server-share claims, route-pool collections, stake top-ups and cash-outs are not
    counted. withheld = 0 and entry_share = 1 give the earlier rule (burn share only)."""
    c, s, h, b, f = SPLITS[split]
    swaps = paid_usd_month * (b + withheld * entry_share * c) if unit == "usdc" else paid_usd_month * (1 + cashout_share)
    return f * paid_usd_month + lp_share * pool_fee * swaps + flat_fee * swaps


def copier_income(route_income_month: float, draft: int, eps: float = 0.05, original_short: bool = True,
                  demotion_days: int = 14) -> float:
    """A re-encrypted exact copy, month one. Draft 50: newcomer share eps went by
    contributor reputation, and an entry short of pledge for 14 epochs lost the default
    pick to a staked rival within 0.05. Draft 51: exploration only on gaps, no demotion."""
    if draft == 50:
        frac = eps
        if original_short:
            frac = eps * demotion_days / 30 + (30 - demotion_days) / 30
        return route_income_month * frac
    return 0.0


def locked_at_volume(routes: float, monthly_usd: float, split: str = "60/30/10", k: float = 1.0,
                     list_floor: float = 1.0, hold_floor: float = 0.1, holders: int = 5) -> dict:
    c, s, h, _, _ = SPLITS[split]
    listing = max(routes * list_floor, k * c * monthly_usd)
    listing_sum = k * c * monthly_usd + routes * list_floor     # upper: every entry pays floor + scaled
    holding = k * h * monthly_usd + routes * holders * hold_floor
    return {"listing_low": listing, "listing_high": listing_sum, "holding": holding,
            "total_high": listing_sum + holding}
