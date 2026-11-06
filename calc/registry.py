"""Question registry. Each question is a scenario with the question in plain words,
its assumptions (parameter keys, shown with value and source), a metric, a pass
threshold, a result and a verdict: holds / breaks / depends on X."""
import math
from dataclasses import dataclass, field

REGISTRY = {}

# Questions kept as history: they model a mechanism the spec has since retired. They still run and reproduce their
# past results; the current economy is V1-V10 (questions/economy.py) and D1.
HISTORY = {
    "R1": "ring seats, removed by spec §51", "R2": "ring seats, removed by spec §51",
    "G2": "per-seat fee, seats removed by spec §51", "S2": "key-share seats, removed by spec §51",
    "Q3": "starter grants; no onboarding UNB since spec §70.1 and §76", "Q4": "a sized bond; the bond is stake only since spec §85",
    "Q8": "pos_seats, removed by spec §51", "Q9": "pos_seats, removed by spec §51", "Q10": "pos_seats, removed by spec §51",
    "Q11": "pos_seats, removed by spec §51", "Q12": "pos_seats, removed by spec §51", "Q13": "pos_seats, removed by spec §51",
    "Q14": "pos_seats, removed by spec §51", "X1": "the seat KPI, seats removed by spec §51",
    "X4": "grant farming; no grants since spec §70.1 and §76",
    "F1": "flywheel vs seat security, seats removed by spec §51; the current loops are V9",
    "F2": "flywheel vs seat security, seats removed by spec §51", "F3": "flywheel vs seat security, seats removed by spec §51",
    "F4": "flywheel vs seat security, seats removed by spec §51", "F5": "flywheel vs seat security, seats removed by spec §51",
    "F6": "flywheel vs seat security, seats removed by spec §51",
    "S4": "the Draft 50 bounty match, replaced by spec §80 (D1)",
    "S5": "the earned refund right, replaced by the free-failure cap (spec §70.1)",
    "E4": "the earned refund right, replaced by the free-failure cap (spec §70.1)",
    "S6": "the pledge re-trigger; the bond is stake only since spec §85",
    "E3": "reputation from failure reports; no ratings since spec §78", "E9": "review farms; no ratings since spec §78",
    "E5": "withholding holders, removed by spec §51", "E7": "trial credits, removed by spec §70.1 and §76",
    "H1": "key holders paid on passed lines; seats removed by spec §51, the 5% is the serving share",
    "H2": "key holders paid on passed lines; seats removed by spec §51", "B1": "capacity scaled by a bond price; no bond price since spec §85",
    "N2": "keys left unheld, seats removed by spec §51", "N3": "seat bonds, removed by spec §51",
    "N4": "dollar anchors read by TWAP; none since spec §48 and §85", "P2": "the Draft 56 50% public pool; 67% since spec §68",
    "P3": "pledges; the bond is stake only since spec §85", "P11": "partner allocation, retired by spec §73",
}


@dataclass
class Result:
    answer: str                       # one plain-English paragraph, result first
    verdict: str                      # "holds" | "breaks" | "depends on ..."
    metric: float = math.nan          # the number the threshold is applied to
    numbers: list = field(default_factory=list)   # [(label, formatted value)]
    table: str = ""                   # optional markdown table
    changed: list = field(default_factory=list)   # [(what, old, draft 51)] for the missed pass


@dataclass
class Question:
    id: str
    group: str                        # economy | map | growth | chat | redteam | market | past | new | pos | analysis | flywheel | ring | proposals
    title: str
    ask: str
    params: list                      # parameter keys this question reads
    assumptions: list                 # extra assumptions in words
    metric: str
    threshold: str
    fn: object
    margin: object = None             # P -> float; > 0 means the threshold is met
    knobs: list = field(default_factory=list)   # [(param key, low, high)] plausible range
    slow: bool = False
    source: str = ""


def question(id, group, title, ask, params, metric, threshold, assumptions=(), margin=None, knobs=(),
             slow=False, source=""):
    def deco(fn):
        REGISTRY[id] = Question(id, group, title, ask, list(params), list(assumptions), metric, threshold,
                                fn, margin, list(knobs), slow, source)
        return fn
    return deco


# ------------------------------------------------------------ formatting
def usd(x, d=2):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    if isinstance(x, float) and math.isinf(x):
        return "unbounded (drains the pool)"
    if abs(x) >= 1000:
        return f"${x:,.0f}"
    if abs(x) >= 0.01 or x == 0:
        return f"${x:,.{d}f}"
    return f"${x:.6f}".rstrip("0")


def pct(x, d=0):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a"
    return f"{100 * x:.{d}f}%"


def num(x, d=0):
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:,.{d}f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def load_all():
    from .questions import map, growth, chat, redteam, market, past, new, pos, analysis, flywheel, ring, proposals, bounty, economy, stakebid, psych, scurve, accelerate, system, curation, royalty  # noqa: F401  (registers)
    return REGISTRY
