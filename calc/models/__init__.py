"""Pure model functions by domain, beyond the JS-mirrored formulas in calc/headline.py. Seeded randomness only.

pool       constant-product pool with other traders, seat-bond accumulation, reserve sales
identity   cost of one more identity (Sybil)
paths      price and demand paths, buyer cost per unit of account
treasury   vesting and the milestone wash
fees       fee split: self-pay loss, company revenue, locked supply, Zipf holder cover, copier income
capacity   capacity ramp, bond price rule, capacity under a bond scale (B1)
bounty     bounty release, re-release and the respond-window burn (D1)
pos        pos_seats: insider blocks, earned-only halving release, withholding, buying stake (Q8-Q14)
flywheel   memoised headline.flywheel_path runs and the crash response (F1-F6, missed)
ring       ERC-8004 ring placement, register-and-discard grinding, realised capture on one ring (R1, R2)
"""
