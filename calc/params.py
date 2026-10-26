"""Load calc/params.toml into a flat dict of values and a dict of sources."""
import pathlib
import tomllib

PATH = pathlib.Path(__file__).with_name("params.toml")


class Params(dict):
    """Flat 'section.key' -> value. P['fees.fee_usd']. Attribute-free on purpose."""

    def __init__(self, values, sources):
        super().__init__(values)
        self.src = sources

    def but(self, **kw):
        """Copy with overrides; keys use '__' for '.', e.g. but(fees__fee_usd=0.001)."""
        p = Params(dict(self), self.src)
        for k, v in kw.items():
            key = k.replace("__", ".")
            if key not in p:
                raise KeyError(key)
            p[key] = v
        return p

    def with_(self, d):
        p = Params(dict(self), self.src)
        for k, v in d.items():
            if k not in p:
                raise KeyError(k)
            p[k] = v
        return p


def load(path=PATH):
    raw = tomllib.loads(pathlib.Path(path).read_text())
    vals, srcs = {}, {}
    for sec, table in raw.items():
        for key, ent in table.items():
            vals[f"{sec}.{key}"] = ent["v"]
            srcs[f"{sec}.{key}"] = ent["src"]
    return Params(vals, srcs)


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
