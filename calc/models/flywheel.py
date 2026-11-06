"""Cached runs of headline.flywheel_path that several questions share (F1-F6, Q14, the missed-anything pass), and the
flywheel's response to a price crash (F3)."""
import functools

from ..headline import flywheel_path
from ..params import Params


@functools.lru_cache(maxsize=4096)
def _run(key: tuple, fault: bool) -> dict:
    return flywheel_path(dict(key), fault)


def flywheel_run(P: Params, fault: bool = False) -> dict:
    """headline.flywheel_path(P, fault), memoised on the full parameter set (runs are pure, so a hit is exact).
    The returned path is shared between callers: read it, do not modify it."""
    return _run(tuple(sorted(P.items())), fault)


def clear_cache() -> None:
    """Drop every memoised run (tests that compare fresh runs, or long sweeps that should not keep them)."""
    _run.cache_clear()


def central(P: Params) -> Params:
    """P on the noise-free central path (flywheel.noise_vol = 0), the path every verdict is read on."""
    return P.with_({"flywheel.noise_vol": 0.0})


def crash_response(P: Params, month: int, kind: str) -> dict:
    """The central path with a price crash in `month` (kind 'transient' or 'permanent') against the same path without:
    months until contributors and CoC/PfC recover (None if never), the troughs and the share of contributors, routes
    and agents lost, the ratio at the crash and at the end, and whether contributors stall below half the base."""
    base = flywheel_run(central(P))
    x = flywheel_run(central(P.with_({"flywheel.crash_month": month, "flywheel.crash_kind": kind})))
    M = P["pos.coc_pfc_margin"]
    rel = [a / b for a, b in zip(x["contributors"], base["contributors"])]
    tr = min(range(month, len(rel)), key=lambda i: rel[i])
    rec_c = 0 if rel[tr] >= 0.9 else next((i - month for i in range(tr, len(rel)) if rel[i] >= 0.9), None)
    rec_r = next((i - month for i in range(month, len(x["ratio"]))
                  if x["ratio"][i] >= min(M, 0.9 * base["ratio"][i]) and i > month), None)
    trough_c = min(x["contributors"][month:])
    lost_c = 1 - min(a / b for a, b in zip(x["contributors"][month:], base["contributors"][month:]))
    lost_r = 1 - min(a / b for a, b in zip(x["routes"][month:], base["routes"][month:]))
    lost_a = 1 - min(a / b for a, b in zip(x["agents"][month:], base["agents"][month:]))
    return {"x": x, "base": base, "rec_c": rec_c, "decay": 1 - min(x["maintained"][month:]), "rec_r": rec_r, "trough_c": trough_c, "lost_c": lost_c,
            "lost_routes": lost_r, "lost_agents": lost_a, "r_at": x["ratio"][month], "r_end": x["ratio"][-1],
            "stall": x["contributors"][-1] < 0.5 * base["contributors"][-1]}
