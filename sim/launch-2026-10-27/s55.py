# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "scipy>=1.13"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Spec §55.3 (28 Oct 2026): the earmark releases 1 for 1 only against reviewed reserve bounty rewards; on
buyer-funded parts it pays the match first, within m. Compares S51 (every bounty UNB counts) with S55 on the
earmark's distribution, the founder's listing share, price and the reserve, and checks the self-funded bounty.

    ~/.local/bin/uv run sim/launch-2026-10-27/s55.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R  # noqa: E402
import s50  # noqa: E402
import sim  # noqa: E402

p51 = {**R.BASE, **s50.S50, "founder_seats": 0, "handover": False}
p55 = {**p51, "judged_only": True}
for name, q in (("S51 (every bounty UNB counts)", p51), ("S55 (judged bounties only)", p55)):
    rs = [sim.run(q, s, attacks=False) for s in range(24)]
    fd = np.mean([r["founder_dist_share"] for r in rs], axis=0)
    D = rs[0]["_final"]["D_total"]
    print(f"{name}: pot {D / 1e6:.0f}M UNB; distributed (mean) m12 {100 * fd[12]:.0f}%, m24 {100 * fd[24]:.0f}%, "
          f"m48 {100 * fd[48]:.0f}% ({fd[48] * D / 1e6:.0f}M), left {(1 - fd[48]) * D / 1e6:.0f}M")

# A builder that funds its own bounty part of B USDC, at pool fee f: it gets back, in USDC at the swap's price,
# builder 90% + match m (+ the old earmark release of 1 per bounty UNB delivered, 90%).
f, m, B = 0.04, 0.05, 1.0
x = B * (1 - f)
old = 0.90 * x + m * x + 1.0 * 0.90 * x
new = 0.90 * x + m * x
print(f"self-funded part of $1 at a {f:.0%} pool fee: S51 returns ${old:.4f} (profit {old - B:+.4f}); "
      f"S55 returns ${new:.4f} (loss {new - B:+.4f})")
