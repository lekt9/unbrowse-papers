"""Load calc/params.toml into a flat dict of values and a dict of sources."""
import pathlib
import tomllib

PATH = pathlib.Path(__file__).with_name("params.toml")


class Params(dict):
    """Flat 'section.key' -> value. P['fees.fee_usd']. Attribute-free on purpose."""

    def __init__(self, values, sources, meta=None):
        super().__init__(values)
        self.src = sources
        self.meta = meta or {}          # key -> {cls, lo, hi, alts, settle, was}

    def but(self, **kw):
        """Copy with overrides; keys use '__' for '.', e.g. but(fees__fee_usd=0.001)."""
        p = Params(dict(self), self.src, self.meta)
        for k, v in kw.items():
            key = k.replace("__", ".")
            if key not in p:
                raise KeyError(key)
            p[key] = v
        return p

    def with_(self, d):
        p = Params(dict(self), self.src, self.meta)
        for k, v in d.items():
            if k not in p:
                raise KeyError(k)
            p[k] = v
        return p


def load(path=PATH):
    raw = tomllib.loads(pathlib.Path(path).read_text())
    vals, srcs, meta = {}, {}, {}
    for sec, table in raw.items():
        for key, ent in table.items():
            k = f"{sec}.{key}"
            vals[k] = ent["v"]
            srcs[k] = ent["src"]
            meta[k] = {f: ent[f] for f in ("cls", "lo", "hi", "alts", "settle", "was") if f in ent}
    return Params(vals, srcs, meta)


CLASSES = ("MEASURED", "DOCUMENTED", "DECIDED", "UNMEASURED", "MODEL")


def sweepable(P):
    """Inputs the UNDECIDED pass sweeps: every UNMEASURED input, and MEASURED inputs with a spread (lo / hi).
    Returns {key: [points]} with the default first."""
    out = {}
    for k, m in P.meta.items():
        if m.get("cls") not in ("UNMEASURED", "MEASURED"):
            continue
        if "alts" in m:
            out[k] = [P[k]] + [a for a in m["alts"] if a != P[k]]
        elif "lo" in m and "hi" in m:
            out[k] = [P[k], m["lo"], m["hi"]]
    return out


def parse_set(p, items):
    """Apply CLI --set key=value strings, casting to the default's type."""
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        k = k.strip()
        if k not in p:
            raise SystemExit(f"unknown parameter {k!r}; see calc/params.toml")
        d = p[k]
        if isinstance(d, bool):
            val = v.strip().lower() in ("1", "true", "yes")
        elif isinstance(d, int) and not isinstance(d, bool):
            f = float(v.replace("_", ""))
            val = int(f) if f == int(f) else f
        elif isinstance(d, float):
            val = float(v.replace("_", ""))
        else:
            val = v
        out[k] = val
    return p.with_(out)
