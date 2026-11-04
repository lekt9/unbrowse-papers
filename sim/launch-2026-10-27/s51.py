# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Spec §51 (28 Oct 2026): with no seats, the founder's handover is measured by its share of listed routes.

Runs S50 (s50.py) and reports the median founder share of listings by month and the first month below 50% and 33%.
The share is founder routes / routes in the map, R(t) from calc's network path (an ASSUMPTION about map growth), so
this is a listing share, not a share of paid picks.

    ~/.local/bin/uv run sim/launch-2026-10-27/s51.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R  # noqa: E402
import s50  # noqa: E402
import sim  # noqa: E402

p = {**R.BASE, **s50.S50}
a = np.array([sim.run(p, s, attacks=False)["founder_listing"] for s in range(24)])
med = np.median(a, axis=0)
first = [lambda thr: [int(np.argmax(x < thr)) if (x < thr).any() else -1 for x in a]][0]
print("median founder share of listings, months 0-12:", " ".join(f"{v:.3f}" for v in med[:13]))
print(f"first month below 50%: median m{np.median(first(0.5)):.0f}; below 33%: median m{np.median(first(1 / 3)):.0f}")

# no founder genesis seats (§51.1 item 5): the 25M stays earmarked and is released through bounties
p51 = {**p, "founder_seats": 0, "handover": False}
for name, q in (("S50 (500 genesis seats)", p), ("S51 (no genesis seats)", p51)):
    rs = [sim.run(q, s, attacks=False) for s in range(24)]
    fd = np.mean([r["founder_dist_share"] for r in rs], axis=0)
    D = rs[0]["_final"]["D_total"]
    print(f"{name}: earmarked pot {D / 1e6:.0f}M UNB; distributed (mean) m12 {100 * fd[12]:.0f}%, "
          f"m48 {100 * fd[48]:.0f}% ({fd[48] * D / 1e6:.0f}M), left {(1 - fd[48]) * D / 1e6:.0f}M")
