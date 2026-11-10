"""Shared helpers for the sim/ experiments: the repo root, both parameter files, averaging over seeds, and writing an
experiment's tables and results.

Experiments run as scripts (`python3 -I sim/<folder>/<script>.py`). Python's -I keeps the script's folder off
sys.path, so a script puts its folder and sim/ on the path once, then imports this module:

    HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path[:0] = [HERE, os.path.dirname(HERE)]
    import simkit
"""
import atexit
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from collections.abc import Callable, Iterable

SIM = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(SIM)


def load_toml(*parts: str) -> dict:
    """A TOML file under the repo root, e.g. load_toml("protocol", "params.toml")."""
    with open(os.path.join(REPO, *parts), "rb") as fh:
        return tomllib.load(fh)


def protocol_params() -> dict:
    """The protocol parameters as they stood before route coins: {section: {key: {v, unit, status, ...}}}.

    The simulations here are of that design (the bond, the bounty shares, the route pool). protocol/params.toml was
    rewritten from the design graph on 10 Nov 2026 and no longer holds those parameters, so they read the copy the
    calculator keeps. Their results describe the earlier design."""
    return load_toml("calc", "protocol-before-route-coins.toml")


def calc_params() -> dict:
    """calc/params.toml as read: {section: {key: {v, src, cls, ...}}}."""
    return load_toml("calc", "params.toml")


def seed_mean(one: Callable[[int], dict], seeds: Iterable[int], skip_nan: bool = False) -> dict:
    """Mean over `seeds` of the flat dict of numbers `one(seed)` returns, summed in seed order as v / len(seeds).
    skip_nan drops a NaN value (a metric with no wallets in that seed) instead of letting it poison the mean."""
    seeds = list(seeds)
    agg = {}
    for s in seeds:
        for k, v in one(s).items():
            if skip_nan and v != v:          # NaN
                continue
            agg[k] = agg.get(k, 0.0) + v / len(seeds)
    return agg


def write_outputs(here: str, tables: str, text: str, results: str, res: dict) -> None:
    """Write the markdown `text` to here/tables and `res` as JSON (indent 1) to here/results."""
    with open(os.path.join(here, tables), "w") as f:
        f.write(text)
    with open(os.path.join(here, results), "w") as f:
        json.dump(res, f, indent=1)


_RAISE = object()


def table_rows(rows: Iterable[tuple[str, str, str]], res: dict, names: list[str], missing=_RAISE) -> list[str]:
    """Markdown rows `| label | cell | cell ... |` for each (key, label, format) in `rows`, one cell per scenario in
    `names`. A key a scenario lacks raises KeyError, unless `missing` is given: a str is shown as is, a number is
    formatted like the others."""
    out = []
    for k, label, fmt in rows:
        cells = []
        for n in names:
            if k in res[n] or missing is _RAISE:
                cells.append(fmt.format(res[n][k]))
            else:
                cells.append(missing if isinstance(missing, str) else fmt.format(missing))
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    return out


def run_copy(where: str, script: str, timeout: int = 300) -> tuple[str, str]:
    """Run sim/<folder>/<script> in a scratch copy of the repo layout (the folder, simkit and both params.toml files),
    so a test never rewrites committed outputs. `where` is the folder's name or any file in it (a test passes its
    __file__). Returns (stdout, path of the copied folder); the copy lives until the interpreter exits."""
    folder = os.path.basename(os.path.dirname(os.path.abspath(where))) if where.endswith(".py") else where
    tmp = tempfile.mkdtemp(prefix="simcopy-")
    atexit.register(shutil.rmtree, tmp, True)
    shutil.copytree(os.path.join(SIM, folder), os.path.join(tmp, "sim", folder))
    shutil.copy(os.path.join(SIM, "simkit.py"), os.path.join(tmp, "sim", "simkit.py"))
    for part in ("protocol", "calc"):
        os.makedirs(os.path.join(tmp, part))
        shutil.copy(os.path.join(REPO, part, "params.toml"), os.path.join(tmp, part, "params.toml"))
    shutil.copy(os.path.join(REPO, "calc", "protocol-before-route-coins.toml"),
                os.path.join(tmp, "calc", "protocol-before-route-coins.toml"))
    out = subprocess.run([sys.executable, "-I", os.path.join(tmp, "sim", folder, script)], capture_output=True,
                         text=True, timeout=timeout, cwd=tmp)
    if out.returncode:
        raise RuntimeError(f"{folder}/{script} exited {out.returncode}: {out.stderr[-2000:]}")
    return out.stdout, os.path.join(tmp, "sim", folder)


def have(*modules: str) -> bool:
    """True when every named module imports (numpy / scipy for the vectorised models)."""
    return all(importlib.util.find_spec(m) is not None for m in modules)
