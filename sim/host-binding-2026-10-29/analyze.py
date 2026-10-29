"""Which binding kind of R2.27 covers the hosts real pages call for data (spec §62).

    ~/.local/bin/python3.12 -I analyze.py <pages.jsonl> <public_suffix_list.dat>

Writes tables.md and summary.json next to this file.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))

# Analytics, ads, consent, error and session-replay services. Their calls are
# not routes, so they are counted apart from data calls.
TELEMETRY = {
    "google-analytics.com", "googletagmanager.com", "doubleclick.net", "googlesyndication.com",
    "googleadservices.com", "sentry.io", "sentry-cdn.com", "segment.io", "segment.com", "mixpanel.com",
    "amplitude.com", "hotjar.com", "hotjar.io", "clarity.ms", "datadoghq.com", "datadoghq.eu",
    "nr-data.net", "newrelic.com", "bugsnag.com", "intercom.io", "facebook.net", "facebook.com",
    "adnxs.com", "criteo.com", "criteo.net", "taboola.com", "outbrain.com", "optimizely.com",
    "launchdarkly.com", "statsig.com", "statsigapi.net", "onetrust.com", "cookielaw.org", "trustarc.com",
    "cookiebot.com", "usercentrics.eu", "quantserve.com", "scorecardresearch.com", "chartbeat.com",
    "chartbeat.net", "parsely.com", "omtrdc.net", "demdex.net", "adobedtm.com", "tiktok.com",
    "snapchat.com", "yandex.ru", "hubspot.com", "hs-analytics.net", "hsforms.com", "cloudflareinsights.com",
    "akstat.io", "fullstory.com", "logrocket.io", "lr-ingest.io", "posthog.com", "rudderstack.com",
    "heap.io", "heapanalytics.com", "pendo.io", "braze.com", "onesignal.com", "branch.io", "appsflyer.com",
    "adsrvr.org", "rubiconproject.com", "pubmatic.com", "casalemedia.com", "amazon-adsystem.com",
    "moatads.com", "doubleverify.com", "adsafeprotected.com", "permutive.com", "permutive.app",
    "bing.com", "linkedin.com", "licdn.com", "pinterest.com", "reddit.com", "redditstatic.com",
    "twitter.com", "ads-twitter.com", "t.co", "hcaptcha.com", "recaptcha.net", "gstatic.com",
    "growthbook.io", "split.io", "kameleoon.eu", "abtasty.com", "vwo.com", "mouseflow.com",
    "contentsquare.net", "quantummetric.com", "dynatrace.com", "elastic-cloud.com", "browser-intake-datadoghq.com",
}


# Labelled by hand after the 29 October run: other-domain hosts called by a
# vendor-hosted script that are the site's own sister domains or CDNs.
SISTER = {("yahoo.com", "yimg.com"), ("alibaba.com", "alicdn.com"), ("seznam.cz", "sdn.cz"),
          ("seznam.cz", "seznamdiskuze.cz"), ("eventbrite.sg", "eventbrite.com"), ("bing.com", "msn.com")}


def load_psl(path):
    rules, exc, wild = set(), set(), set()
    private = set()
    in_private = False
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if "===BEGIN PRIVATE DOMAINS===" in line:
            in_private = True
        if not line or line.startswith("//"):
            continue
        r = line.split()[0].lower()
        if r.startswith("!"):
            exc.add(r[1:])
        elif r.startswith("*."):
            wild.add(r[2:])
        else:
            rules.add(r)
        if in_private:
            private.add(r.lstrip("!*."))
    return rules, exc, wild, private


def registrable(host, psl):
    rules, exc, wild, _ = psl
    labels = host.lower().strip(".").split(".")
    best = 1  # default rule "*": the last label is a suffix
    for i in range(len(labels)):
        cand = ".".join(labels[i:])
        if cand in exc:
            best = len(labels) - i - 1
            break
        if cand in rules:
            best = max(best, len(labels) - i)
        parent = ".".join(labels[i + 1:])
        if parent and parent in wild:
            best = max(best, len(labels) - i)
    if best >= len(labels):
        return host.lower()
    return ".".join(labels[-(best + 1):])


def host_of(u):
    try:
        return (urlsplit(u).hostname or "").lower()
    except ValueError:
        return ""


def csp_sources(rec):
    """connect-src sources, falling back to default-src, from the header and meta tags."""
    out = []
    for pol in [rec.get("csp")] + list(rec.get("metaCsp") or []):
        if not pol:
            continue
        for p in pol.split(","):
            dirs = {}
            for d in p.split(";"):
                parts = d.strip().split()
                if parts:
                    dirs[parts[0].lower()] = parts[1:]
            srcs = dirs.get("connect-src", dirs.get("default-src"))
            if srcs is not None:
                out.append(srcs)
    return out


def csp_kind(host, policies):
    """'exact' if a source names the host exactly; 'wildcard' if only a wildcard or scheme covers it."""
    if not policies:
        return None
    best = None
    for srcs in policies:
        for s in srcs:
            s = s.strip("'\"").lower()
            if s in ("self", "none", "unsafe-inline", "unsafe-eval", "strict-dynamic", "data:", "blob:", "wss:", "ws:") or s.startswith("nonce-") or s.startswith("sha"):
                continue
            if s in ("*", "https:", "http:"):
                best = best or "wildcard"
                continue
            h = s.split("://", 1)[-1].split("/", 1)[0].split(":", 1)[0]
            if h == host:
                return "exact"
            if h.startswith("*.") and host.endswith(h[1:]):
                best = best or "wildcard"
    return best


def rws_sites(rec):
    try:
        d = json.loads(rec.get("rws") or "")
    except ValueError:
        return set()
    out = set()
    for k in ("primary", "associatedSites", "serviceSites", "ccTLDs"):
        v = d.get(k)
        vals = v if isinstance(v, list) else ([v] if isinstance(v, str) else [x for vs in (v or {}).values() for x in vs] if isinstance(v, dict) else [])
        for x in vals:
            out.add(host_of(x) if "://" in str(x) else str(x).lower())
    return out


def main(pages_path, psl_path):
    psl = load_psl(psl_path)
    recs = [json.loads(l) for l in open(pages_path) if l.strip()]
    s = Counter()
    pair_rows = []
    top = Counter()
    top_kinds = defaultdict(Counter)
    tenant_pairs = 0
    page_cov = Counter()
    for rec in recs:
        s["pages"] += 1
        start = host_of(rec.get("final") or rec["url"])
        if rec.get("error") or not start:
            s["pages_error"] += 1
            continue
        if (rec.get("status") or 0) >= 400:
            s["pages_status_4xx5xx"] += 1
        site = registrable(start, psl)
        if rec.get("csp") or rec.get("metaCsp"):
            s["pages_with_csp"] += 1
        pols = csp_sources(rec)
        if pols:
            s["pages_with_connect_or_default_src"] += 1
        rws = rws_sites(rec)
        if rws:
            s["pages_with_rws"] += 1
        ok_calls = [c for c in rec["calls"] if c.get("url") and not c.get("failed") and 200 <= (c.get("status") or 0) < 400]
        data = [c for c in ok_calls if c.get("status", 0) < 300 and "json" in (c.get("mime") or "") and (c.get("bytes") or 0) >= 300]
        s["calls_all"] += len(rec["calls"])
        s["calls_failed_cors"] += sum(1 for c in rec["calls"] if c.get("cors"))
        if not data:
            continue
        s["pages_with_data"] += 1
        # Bound hosts, kinds (a) and (b): fixed per page.
        def kind_ab(h):
            if registrable(h, psl) == site:
                return "a"
            if csp_kind(h, pols) == "exact":
                return "b-csp"
            if registrable(h, psl) in rws or h in rws:
                return "b-rws"
            return None
        bound_strict = {host_of(c["url"]) for c in ok_calls if kind_ab(host_of(c["url"]))}
        # Kind (c), strict: the initiating script is on the site or a bound host.
        # A non-http initiator (webpack-internal://, eval) is the page's own code.
        changed = True
        while changed:
            changed = False
            for c in ok_calls:
                h = host_of(c["url"])
                if h in bound_strict:
                    continue
                ini = c.get("initiator") or ""
                ih = host_of(ini) if ini.startswith("http") else None
                if ih is None or registrable(ih, psl) == site or ih in bound_strict:
                    bound_strict.add(h)
                    changed = True
        hosts = sorted({host_of(c["url"]) for c in data})
        cross = []
        for h in hosts:
            rd = registrable(h, psl)
            tele = rd in TELEMETRY and rd != site
            s["data_hosts"] += 1
            if rd == site:
                s["data_hosts_same_site"] += 1
                continue
            if tele:
                s["data_hosts_telemetry"] += 1
                continue
            cross.append(h)
            ab = kind_ab(h)
            ck = csp_kind(h, pols)
            calls_h = [c for c in data if host_of(c["url"]) == h]
            inis = {host_of(c.get("initiator") or "") if (c.get("initiator") or "").startswith("http") else "(page code)" for c in calls_h}
            via_vendor = all(i != "(page code)" and registrable(i, psl) != site and i not in bound_strict for i in inis)
            row = {
                "page": rec["id"], "site": site, "host": h, "host_site": rd,
                "kind": ab or ("c" if h in bound_strict else "c-chain-only"),
                "csp": ck, "initiators": sorted(inis), "tenant_host": h != rd and rd in psl[3] or h == rd and h.split(".", 1)[-1] in psl[3],
            }
            pair_rows.append(row)
            top[rd] += 1
            top_kinds[rd][row["kind"]] += 1
        # Coverage of the page's data calls under each policy.
        def covered(pol):
            for h in cross:
                k = next(r["kind"] for r in pair_rows if r["page"] == rec["id"] and r["host"] == h)
                if pol == "a" and k != "a":
                    return False
                if pol == "ab" and k not in ("a", "b-csp", "b-rws"):
                    return False
                if pol == "abc" and k not in ("a", "b-csp", "b-rws", "c"):
                    return False
            return True
        if cross:
            s["pages_with_cross_data"] += 1
        for pol in ("a", "ab", "abc", "abc-chain"):
            if pol == "abc-chain" or covered(pol):
                page_cov[pol] += 1
        # The site's own data only: calls by third-party services' scripts set aside.
        own = [r for r in pair_rows if r["page"] == rec["id"] and not (r["kind"] == "c-chain-only" and (r["site"], r["host_site"]) not in SISTER)]
        if all(r["kind"] != "c-chain-only" for r in own):
            page_cov["abc-own"] += 1
    kinds = Counter(r["kind"] for r in pair_rows)
    csp_any = Counter(r["csp"] for r in pair_rows)
    tenant = sum(1 for r in pair_rows if r["tenant_host"])
    sister = sum(1 for r in pair_rows if r["kind"] == "c-chain-only" and (r["site"], r["host_site"]) in SISTER)
    summary = {"counts": dict(s), "pair_kinds": dict(kinds), "pair_csp": {str(k): v for k, v in csp_any.items()},
               "page_coverage": dict(page_cov), "tenant_pairs": tenant, "sister_pairs": sister,
               "top_cross_sites": [(k, v, dict(top_kinds[k])) for k, v in top.most_common(25)],
               "pairs": pair_rows}
    with open(os.path.join(HERE, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    n_pairs = len(pair_rows) or 1
    pd = s["pages_with_data"] or 1
    L = ["# Which binding kind covers the hosts real pages call for data (spec §62)", "",
         f"Measured {sys.argv[3] if len(sys.argv) > 3 else ''}: {s['pages']} pages, one cookieless headless Chromium load each, main frame only "
         "(the 35 test-task pages of `sim/rebuild-2026-10-26/` and the home pages of the 200 registry sites in its snapshot). "
         "A data call is a fetch or XHR answered 2xx with a JSON body of at least 300 bytes. Registrable domains follow the Public Suffix List "
         "(private section included). Analytics, ads and consent services are counted apart.", "",
         "## Pages", "", "| | count |", "|---|---|"]
    for k, lab in [("pages", "Pages tried"), ("pages_error", "Failed to load"), ("pages_status_4xx5xx", "Answered 4xx or 5xx (bot walls among them)"),
                   ("pages_with_data", "Made at least one data call"), ("pages_with_cross_data", "Made a data call to another registrable domain (not telemetry)"),
                   ("pages_with_csp", "Sent a CSP (header or meta)"), ("pages_with_connect_or_default_src", "CSP with connect-src or default-src"),
                   ("pages_with_rws", "Served a Related Website Sets file")]:
        L.append(f"| {lab} | {s[k]} |")
    L += ["", "## Data hosts per page", "", "| | count | share |", "|---|---|---|",
          f"| Data hosts (page, host) | {s['data_hosts']} | |",
          f"| On the page's own registrable domain: kind (a) | {s['data_hosts_same_site']} | {s['data_hosts_same_site']/max(1,s['data_hosts']):.0%} |",
          f"| Telemetry, ads or consent | {s['data_hosts_telemetry']} | {s['data_hosts_telemetry']/max(1,s['data_hosts']):.0%} |",
          f"| Another registrable domain, not telemetry | {len(pair_rows)} | {len(pair_rows)/max(1,s['data_hosts']):.0%} |",
          "", "## How the other-domain data hosts would be bound", "", "| Kind (first that applies) | pairs | share |", "|---|---|---|"]
    for k, lab in [("b-csp", "(b) named exactly in the page's CSP connect-src / default-src"), ("b-rws", "(b) in the site's Related Website Sets file"),
                   ("c", "(c) seen: called by the page's own code or a script on a bound host"), ("c-chain-only", "only if any script the page loaded counts (called by an unbound vendor script)")]:
        L.append(f"| {lab} | {kinds[k]} | {kinds[k]/n_pairs:.0%} |")
    L += [f"| of which the site's own sister domain or CDN (labelled by hand) | {sister} | {sister/n_pairs:.0%} |",
          f"| of which a third-party service: ads, bot checks, consent, chat or video widgets | {kinds['c-chain-only'] - sister} | {(kinds['c-chain-only'] - sister)/n_pairs:.0%} |",
          f"| CSP covers the host only by a wildcard or scheme source | {csp_any['wildcard']} | {csp_any['wildcard']/n_pairs:.0%} |",
          f"| Host is a tenant of a shared host (PSL private section) | {tenant} | {tenant/n_pairs:.0%} |",
          "", "## Pages whose data calls all go to bound hosts", "", "| Binding allowed | pages | share of pages with data calls |", "|---|---|---|"]
    for k, lab in [("a", "(a) same site only"), ("ab", "(a) + (b) declarations"), ("abc", "(a) + (b) + (c) from the site's own code: signed-in calls (R2.27 as amended)"), ("abc-chain", "(a) + (b) + (c) from any script the page ran: public calls (R2.27 as amended)"), ("abc-own", "signed-in rule, counting only the site's own data (third-party widget calls set aside)")]:
        L.append(f"| {lab} | {page_cov[k]} | {page_cov[k]/pd:.0%} |")
    L += ["", "## Most common other-domain data hosts (by registrable domain)", "", "| Host's site | pages | kinds |", "|---|---|---|"]
    for k, v in top.most_common(20):
        L.append(f"| {k} | {v} | " + ", ".join(f"{a} {b}" for a, b in top_kinds[k].most_common()) + " |")
    with open(os.path.join(HERE, "tables.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
