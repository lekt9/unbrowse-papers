"""Load calc/params.toml into a flat dict of values and a dict of sources.

Library code raises ParamError for an unknown parameter or a value that cannot be read; only calc/__main__.py turns
it into an exit status."""
import pathlib
import tomllib

CALC_DIR = pathlib.Path(__file__).resolve().parent     # calc/, where params.toml, REPORT.md and INPUTS.md live
PATH = CALC_DIR / "params.toml"
HISTORICAL = CALC_DIR / "historical.toml"   # parameters of retired rules, read only by historical questions (retired.py)


def write_atomic(path: pathlib.Path, text: str) -> pathlib.Path:
    """Write text to path through a temporary file and a rename, so a killed run never leaves half a report."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)
    return path


class ParamError(KeyError):
    """An unknown parameter key, or a --set value that does not parse. A KeyError, so `except KeyError` still works."""

    def __str__(self):
        return str(self.args[0]) if self.args else "parameter error"


class Params(dict):
    """Flat 'section.key' -> value. P['fees.fee_usd']. Attribute-free on purpose."""

    def __init__(self, values, sources, meta=None):
        super().__init__(values)
        self.src = sources
        self.meta = meta or {}          # key -> {cls, lo, hi, alts, settle, was}

    def with_(self, d: dict) -> "Params":
        """Copy with the dotted keys of `d` overridden, e.g. with_({"fees.fee_usd": 0.001}). Unknown keys raise
        ParamError, so a typo never adds a parameter nobody reads."""
        p = Params(dict(self), self.src, self.meta)
        for k, v in d.items():
            if k not in p:
                raise ParamError(f"unknown parameter {k!r}; see calc/params.toml")
            p[k] = v
        return p

    def but(self, **kw) -> "Params":
        """with_() for keyword arguments, which cannot hold dots: '__' stands for '.', e.g. but(fees__fee_usd=0.001)."""
        return self.with_({k.replace("__", "."): v for k, v in kw.items()})


def _read(path: pathlib.Path, vals: dict, srcs: dict, meta: dict) -> None:
    raw = tomllib.loads(pathlib.Path(path).read_text())
    for sec, table in raw.items():
        for key, ent in table.items():
            k = f"{sec}.{key}"
            if k in vals:
                raise ParamError(f"{k} is in both {PATH.name} and {HISTORICAL.name}")
            vals[k] = ent["v"]
            srcs[k] = ent["src"]
            meta[k] = {f: ent[f] for f in ("cls", "lo", "hi", "alts", "settle", "was", "retired") if f in ent}


def load(path: str | pathlib.Path = PATH, historical: bool = True) -> Params:
    """Read a params.toml: every [section] key has a value `v`, a source `src`, and optionally cls, lo, hi, alts,
    settle and was. With `historical` (the default) calc/historical.toml is read too: the parameters of retired rules,
    each with `retired` (why), which only historical questions read; historical=False leaves them out, so a current
    question that reads one raises ParamError (tests/test_retired.py)."""
    vals, srcs, meta = {}, {}, {}
    _read(pathlib.Path(path), vals, srcs, meta)
    if historical and pathlib.Path(path) == PATH:
        _read(HISTORICAL, vals, srcs, meta)
    return Params(vals, srcs, meta)


def is_retired(P: Params, key: str) -> bool:
    """True for a parameter of calc/historical.toml (a retired rule's value, pinned)."""
    return "retired" in P.meta.get(key, {})


CLASSES = ("MEASURED", "DOCUMENTED", "DECIDED", "UNMEASURED", "MODEL")


def sweepable(P: Params) -> dict[str, list]:
    """Inputs the UNDECIDED pass sweeps: every UNMEASURED input, and MEASURED inputs with a spread (lo / hi).
    Returns {key: [points]} with the default first."""
    out = {}
    for k, m in P.meta.items():
        if m.get("cls") not in ("UNMEASURED", "MEASURED") or "retired" in m:
            continue
        if "alts" in m:
            out[k] = [P[k]] + [a for a in m["alts"] if a != P[k]]
        elif "lo" in m and "hi" in m:
            out[k] = [P[k], m["lo"], m["hi"]]
    return out


def _cast(default, v: str):
    """A --set value read as the default's type: bool, int (kept a float if it has a fraction), float or str."""
    if isinstance(default, bool):
        return v.strip().lower() in ("1", "true", "yes")
    if isinstance(default, int):
        f = float(v.replace("_", ""))
        return int(f) if f == int(f) else f
    if isinstance(default, float):
        return float(v.replace("_", ""))
    return v


def parse_set(p: Params, items: list[str] | None) -> Params:
    """Apply CLI --set key=value strings, casting to the default's type. Raises ParamError on an unknown key or a
    value that does not parse as the default's type."""
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        k = k.strip()
        if k not in p:
            raise ParamError(f"unknown parameter {k!r}; see calc/params.toml")
        try:
            out[k] = _cast(p[k], v)
        except ValueError:
            raise ParamError(f"--set {k}={v}: expected a {type(p[k]).__name__}") from None
    return p.with_(out)
