"""Number formatting shared by every question, the report and the missed-anything pass.

Edge values render the same everywhere: None and NaN are "n/a"; an infinite dollar cost means the pool is drained."""
import math


def usd(x: float | None, d: int = 2) -> str:
    """Dollars: whole dollars from $1,000 up, `d` decimals below, significant digits under a cent."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    if isinstance(x, float) and math.isinf(x):
        return "unbounded (drains the pool)"
    if abs(x) >= 1000:
        return f"${x:,.0f}"
    if abs(x) >= 0.01 or x == 0:
        return f"${x:,.{d}f}"
    return f"${x:.6f}".rstrip("0")


def pct(x: float | None, d: int = 0) -> str:
    """A share as a percentage with `d` decimals; None, NaN and inf are "n/a"."""
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a"
    return f"{100 * x:.{d}f}%"


def num(x: float, d: int = 0) -> str:
    """A count or ratio with thousands separators and `d` decimals; inf is "inf"."""
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:,.{d}f}"


def table(head: list[str], rows: list) -> str:
    """A markdown table: one header row, then one row per item of `rows`."""
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def short(x: object) -> str:
    """An input value for INPUTS.md and the status lines: ints with separators, large floats whole, others to 3
    significant figures (num and usd format a question's own numbers)."""
    if isinstance(x, bool) or isinstance(x, str):
        return str(x)
    if isinstance(x, int):
        return f"{x:,}"
    if x == 0:
        return "0"
    if abs(x) >= 1000:
        return f"{x:,.0f}"
    return f"{x:.3g}"
