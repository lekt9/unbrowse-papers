#!/usr/bin/env python3
"""Per-site table and summary for a learn run made by run_all.sh.
Run: python3 -I analyze.py <rundir>   -> <rundir>/sites.jsonl, <rundir>/summary.json, table on stdout.
Pass = the same task, asked again with the browser OFF (UNBROWSE_BROWSER=off), returns data that carries at
least one of the case's expected fields. Only then is the learned route counted as kept."""
import json, os, re, sys, statistics as st

RUN = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
SITES = json.load(open(os.path.join(HERE, "..", "sites.json")))
CHAT = re.compile(r"tokenfactory\.nebius\.com|api\.openai\.com/v1/chat|chat/completions")

def keys(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(k); keys(v, out)
    elif isinstance(x, list):
        for v in x: keys(v, out)
    return out

def load(p):
    """The JSON file at p; None if the run did not write it. A file that is there but does not parse (a run killed
    mid-write) is reported on stderr and also counts as missing, so one broken site does not stop the table."""
    try:
        with open(p) as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError as e:
        print(f"analyze: {p}: not valid JSON ({e}); counted as missing", file=sys.stderr)
        return None

def secs(txt, label):
    m = re.search(label + r": ([0-9.]+)(min|s|ms)", txt)
    if not m: return None
    v = float(m.group(1)); u = m.group(2)
    return v * 60 if u == "min" else v / 1000 if u == "ms" else v

def mem_mb(txt):
    m = re.search(r"Memory peak: ([0-9.]+)([KMG])", txt)
    if not m: return None
    return float(m.group(1)) * {"K": 1 / 1024, "M": 1, "G": 1024}[m.group(2)]

rows = []
for s in SITES:
    d = os.path.join(RUN, s["id"])
    if not os.path.exists(os.path.join(d, "systemd.txt")): continue
    sysd = open(os.path.join(d, "systemd.txt")).read()
    t = dict(l.split("=", 1) for l in open(os.path.join(d, "timing.env")).read().split()) if os.path.exists(os.path.join(d, "timing.env")) else {}
    log = open(os.path.join(d, "node-learn.log"), errors="replace").read() if os.path.exists(os.path.join(d, "node-learn.log")) else ""
    logs_all = log + (open(os.path.join(d, "node-replay.log"), errors="replace").read() if os.path.exists(os.path.join(d, "node-replay.log")) else "")
    tracked = re.findall(r"\[capture\] tracked (\d+) HAR entries, (\d+) intercepted, (\d+) response bodies", log)
    core_walks = len(re.findall(r"engine=core walk \S+ \(attempt \d+\)", log))
    kuri_capture = 1 if re.search(r"\[capture\] (intent-aware wait|early exit|tracked|Cloudflare)", log) else 0
    walled = bool(re.search(r"saw a bot-wall page|Cloudflare challenge detected", log))
    routes = 0
    cache = os.path.join(d, "config", "skill-cache")
    if os.path.isdir(cache):
        for f in os.listdir(cache):
            j = load(os.path.join(cache, f))
            if j: routes += len(j.get("endpoints") or [])
    rep = load(os.path.join(d, "replay.json"))
    lrn = load(os.path.join(d, "learn.json"))
    exp = set(s["expected_fields"])
    def has_data(j):
        if not isinstance(j, dict) or "error" in j: return False
        r = j.get("result")
        if r is None or (isinstance(r, dict) and ("error" in r or "learned_skill_id" in r and len(r) <= 4)): return False
        return bool(exp & keys(r, set())) if exp else bool(r)
    rows.append({
        "id": s["id"], "url": s["url"], "intent": s["intent"],
        "learn_s": int(t["LEARN_MS"]) / 1000 if "LEARN_MS" in t else None,
        "node_start_s": int(t["NODE_START_MS"]) / 1000 if "NODE_START_MS" in t else None,
        "unit_wall_s": secs(sysd, "Service runtime"), "unit_cpu_s": secs(sysd, "CPU time consumed"),
        "mem_peak_mb": mem_mb(sysd),
        "page_calls": max((int(x[1]) + 0 for x in tracked), default=0),
        "har_entries": max((int(x[0]) for x in tracked), default=0),
        "browser_walks": kuri_capture + core_walks, "core_walks": core_walks, "walled": walled,
        "routes_in_cache": routes,
        "learn_returned_data": has_data(lrn), "replay_browser_off_data": has_data(rep),
        "pass": has_data(rep),
        "model_calls": len(CHAT.findall(logs_all)),
    })

with open(os.path.join(RUN, "sites.jsonl"), "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")

def spread(v):
    v = sorted(x for x in v if x is not None)
    if not v: return None
    q = st.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
    return {"n": len(v), "median": round(st.median(v), 2), "p25": round(q[0], 2), "p75": round(q[2], 2),
            "min": round(v[0], 2), "max": round(v[-1], 2), "sum": round(sum(v), 2)}

passed = [r for r in rows if r["pass"]]
summary = {
    "sites": len(rows), "passed": len(passed), "walled_sites": sum(r["walled"] for r in rows),
    "model_calls_total": sum(r["model_calls"] for r in rows),
    "learn_s_all": spread([r["learn_s"] for r in rows]),
    "learn_s_passed": spread([r["learn_s"] for r in passed]),
    "unit_cpu_s_all": spread([r["unit_cpu_s"] for r in rows]),
    "unit_cpu_s_passed": spread([r["unit_cpu_s"] for r in passed]),
    "unit_wall_s_all": spread([r["unit_wall_s"] for r in rows]),
    "mem_peak_mb_all": spread([r["mem_peak_mb"] for r in rows]),
    "browser_walks_all": spread([r["browser_walks"] for r in rows]),
    "page_calls_all": spread([r["page_calls"] for r in rows]),
    "cpu_s_per_kept_route": round(sum(r["unit_cpu_s"] or 0 for r in rows) / len(passed), 2) if passed else None,
    "wall_s_per_kept_route": round(sum(r["unit_wall_s"] or 0 for r in rows) / len(passed), 2) if passed else None,
}
json.dump(summary, open(os.path.join(RUN, "summary.json"), "w"), indent=1)
print(f"{'site':34} {'pass':5} {'learn_s':>7} {'cpu_s':>6} {'memMB':>6} {'walks':>5} {'calls':>5} {'routes':>6} wall")
for r in rows:
    print(f"{r['id']:34} {str(r['pass']):5} {r['learn_s'] or 0:7.1f} {r['unit_cpu_s'] or 0:6.1f} {r['mem_peak_mb'] or 0:6.0f} {r['browser_walks']:5} {r['page_calls']:5} {r['routes_in_cache']:6} {'Y' if r['walled'] else ''}")
print(json.dumps(summary, indent=1))
