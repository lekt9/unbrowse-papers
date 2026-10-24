#!/usr/bin/env python3
"""Generate the arXiv LaTeX source from the whitepaper.

There is one paper: src/whitepaper.html. This script turns it into arxiv/main.tex
(ASCII only, pdfLaTeX-compatible packages) plus arxiv/figs/, so the arXiv build
and the whitepaper PDF carry the same text. Never edit main.tex by hand; edit the
whitepaper and rerun ./build.sh.

  python3 html2tex.py ../src/whitepaper.html main.tex figs/

Inline SVG figures are written to figs/fig-N.svg (build.sh converts them to PDF
with svg2pdf.mjs); <img> figures are copied into figs/.
"""
import html
import os
import re
import shutil
import sys
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "hr", "input", "mspace"}

# ---------------------------------------------------------------- tree


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def cls(self):
        return self.attrs.get("class", "").split()

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


# ---------------------------------------------------------------- characters

TEXT_MAP = {
    "\u00a7": r"\S{}", "\u00ac": r"$\neg$", "\u00b7": r"$\cdot$", "\u00d7": r"$\times$",
    "\u00e8": r"\`{e}", "\u00ec": r"\`{\i}", "\u00fc": r"\"{u}", "\u00e9": r"\'{e}",
    "\u2013": "--", "\u2014": "---", "\u2018": "`", "\u2019": "'", "\u201c": "``", "\u201d": "''",
    "\u2022": r"$\bullet$", "\u2032": r"$'$", "\u203e": r"$\overline{\ }$", "\u2098": r"$_m$",
    "\u2113": r"$\ell$", "\u2190": r"$\leftarrow$", "\u2192": r"$\rightarrow$", "\u2208": r"$\in$",
    "\u2211": r"$\sum$", "\u2212": r"$-$", "\u2225": r"$\parallel$", "\u2016": r"$\parallel$",
    "\u2227": r"$\wedge$", "\u2264": r"$\le$", "\u2265": r"$\ge$", "\u230a": r"$\lfloor$",
    "\u230b": r"$\rfloor$", "\u27f9": r"$\Longrightarrow$", "\u27fa": r"$\Longleftrightarrow$",
    "\u2026": r"\dots{}", "\u00a0": "~", "\u2248": r"$\approx$", "\u2260": r"$\ne$",
    "\u00b1": r"$\pm$", "\u2009": r"\,", "\u202f": r"\,", "\u2011": "-", "\u00ae": r"\textregistered{}",
    "\u20ac": "EUR", "\u00a3": r"\pounds{}", "\u221e": r"$\infty$", "\u2193": r"$\downarrow$",
    "\u2191": r"$\uparrow$", "\u2194": r"$\leftrightarrow$", "\u21d2": r"$\Rightarrow$",
    "\u2245": r"$\cong$", "\u2261": r"$\equiv$", "\u2200": r"$\forall$", "\u2203": r"$\exists$",
    "\u2229": r"$\cap$", "\u222a": r"$\cup$", "\u2286": r"$\subseteq$", "\u00f6": r"\"{o}",
    "\u00e4": r"\"{a}", "\u00e1": r"\'{a}", "\u00ed": r"\'{\i}", "\u00f3": r"\'{o}", "\u00fa": r"\'{u}",
    "\u00e7": r"\c{c}", "\u00f1": r"\~{n}", "\u2010": "-", "\u25cf": r"$\bullet$", "\u2713": "yes",
}
GREEK = {
    "\u03b1": "alpha", "\u03b2": "beta", "\u03b3": "gamma", "\u03b4": "delta", "\u03b5": "varepsilon",
    "\u03b6": "zeta", "\u03b7": "eta", "\u03b8": "theta", "\u03ba": "kappa", "\u03bb": "lambda",
    "\u03bc": "mu", "\u03bd": "nu", "\u03be": "xi", "\u03c0": "pi", "\u03c1": "rho", "\u03c3": "sigma",
    "\u03c4": "tau", "\u03c6": "varphi", "\u03d5": "phi", "\u03c7": "chi", "\u03c8": "psi", "\u03c9": "omega",
    "\u0393": "Gamma", "\u0394": "Delta", "\u0398": "Theta", "\u039b": "Lambda", "\u03a0": "Pi",
    "\u03a3": "Sigma", "\u03a6": "Phi", "\u03a8": "Psi", "\u03a9": "Omega",
}
MATH_MAP = {k: v.strip("$") for k, v in TEXT_MAP.items() if v.startswith("$") and v.endswith("$")}
MATH_MAP.update({k: "\\" + v + " " for k, v in GREEK.items()})
MATH_MAP.update({"\u2212": "-", "\u00b7": r"\cdot ", "\u00d7": r"\times ", "\u2032": "'",
                 "\u00a0": r"\ ", "\u2009": r"\,", "\u2061": "", "\u2062": "", "\u2063": ","})
UNKNOWN = set()

SPECIAL = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#",
           "^": r"\textasciicircum{}", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}",
           "<": r"\textless{}", ">": r"\textgreater{}", "|": r"\textbar{}"}


def esc(s, code=False):
    s = s.replace("\u03c0\u0304", "\u0001PIBAR\u0001")
    out = []
    for ch in s:
        if ch == "\u0001":
            out.append(ch)
        elif ch in SPECIAL:
            out.append(SPECIAL[ch])
        elif ord(ch) < 128:
            out.append(ch)
        elif ch in TEXT_MAP:
            out.append(TEXT_MAP[ch])
        elif ch in GREEK:
            out.append("$\\" + GREEK[ch] + "$")
        elif ch == "\u0304":
            out.append("")
        else:
            UNKNOWN.add(ch)
            out.append("?")
        if code and ch in "/._(":
            out.append(r"\allowbreak{}")
    return "".join(out).replace("\u0001PIBAR\u0001", r"$\bar{\pi}$")


def ascii_pre(s):
    repl = {"\u2192": "->", "\u2190": "<-", "\u00b7": ".", "\u2265": ">=", "\u2264": "<=", "\u2014": "--",
            "\u2013": "-", "\u2225": "||", "\u2016": "||", "\u2019": "'", "\u2018": "'", "\u201c": '"',
            "\u201d": '"', "\u00d7": "x", "\u2212": "-", "\u00a7": "S", "\u2022": "*", "\u00a0": " ",
            "\u2026": "...", "\u27f9": "=>", "\u2208": " in ", "\u03b5": "eps", "\u2500": "-",
            "\u25ba": ">", "\u2502": "|", "\u251c": "|", "\u2514": "`", "\u250c": "+", "\u2510": "+",
            "\u2518": "+", "\u2524": "|", "\u252c": "+", "\u2534": "+", "\u253c": "+", "\u25bc": "v",
            "\u25b2": "^", "\u2550": "=", "\u03c0": "pi", "\u0304": ""}
    out = []
    for ch in s:
        if ord(ch) < 128:
            out.append(ch)
        elif ch in repl:
            out.append(repl[ch])
        else:
            UNKNOWN.add(ch)
            out.append("?")
    return "".join(out)


def wrap_pre(line, width=96):
    """Wrap a long code line at a space, continuing with the line's indent plus 4."""
    if len(line) <= width:
        return line
    ind = " " * (len(line) - len(line.lstrip()) + 4)
    out, cur = [], line
    while len(cur) > width:
        cut = cur.rfind(" ", len(ind) + 10, width)
        cut = cut if cut > 0 else width
        out.append(cur[:cut].rstrip())
        cur = ind + cur[cut:].lstrip()
    out.append(cur)
    return "\n".join(out)


# ---------------------------------------------------------------- MathML

MO_WORDS = {"max": r"\max", "min": r"\min", "log": r"\log", "ln": r"\ln", "exp": r"\exp", "sum": r"\sum"}


def mchar(s):
    out = []
    for ch in s:
        if ch in MATH_MAP:
            out.append(MATH_MAP[ch])
        elif ord(ch) < 128:
            out.append({"{": r"\{", "}": r"\}", "%": r"\%", "&": r"\&", "#": r"\#", "$": r"\$",
                        "_": r"\_"}.get(ch, ch))
        else:
            UNKNOWN.add(ch)
            out.append("?")
    return "".join(out)


def math(n):
    if isinstance(n, str):
        t = n.strip()
        return mchar(t) if t else ""
    kids = [c for c in n.children if not (isinstance(c, str) and not c.strip())]
    t = n.tag
    if t in ("math", "mrow", "mstyle", "semantics", "mpadded", "mphantom"):
        return "".join(math(c) for c in kids)
    if t == "mi":
        s = n.text().strip()
        if s in MO_WORDS:
            return MO_WORDS[s] + " "
        if len(s) > 1 and all(ord(c) < 128 for c in s):
            return r"\mathrm{" + mchar(s) + "}"
        if s == "\u03c0\u0304":
            return r"\bar{\pi}"
        r = mchar(s)
        return r"\mathrm{" + r + "}" if n.attrs.get("mathvariant") == "normal" and len(s) == 1 and s.isalpha() else r
    if t == "mn":
        return mchar(n.text().strip())
    if t == "mo":
        s = n.text().strip()
        if s in MO_WORDS:
            return MO_WORDS[s] + " "
        if len(s) > 1 and s.isalpha():
            return r"\mathrm{" + s + "}"
        return {"(": "(", ")": ")", "[": "[", "]": "]", "{": r"\{", "}": r"\}", "|": "|",
                "\u2016": r"\parallel "}.get(s, mchar(s)) + ("" if s in "()[]" else " ")
    if t == "mtext":
        s = n.text()
        return r"\text{" + esc(s) + "}"
    if t == "mspace":
        m = re.match(r"([\d.]+)em", n.attrs.get("width", "0.2em"))
        w = float(m.group(1)) if m else 0.2
        return r"\quad " if w >= 0.9 else (r"\; " if w >= 0.25 else r"\, ")
    if t == "msub":
        return "{" + math(kids[0]) + "}_{" + math(kids[1]) + "}"
    if t == "msup":
        return "{" + math(kids[0]) + "}^{" + math(kids[1]) + "}"
    if t == "msubsup":
        return "{" + math(kids[0]) + "}_{" + math(kids[1]) + "}^{" + math(kids[2]) + "}"
    if t == "mfrac":
        return r"\frac{" + math(kids[0]) + "}{" + math(kids[1]) + "}"
    if t == "msqrt":
        return r"\sqrt{" + "".join(math(c) for c in kids) + "}"
    if t == "munder":
        base = math(kids[0])
        if base.strip() in (r"\sum", r"\max", r"\min", r"\prod") or kids[0].text().strip() in ("\u2211", "max", "min"):
            return base.strip() + r"\limits_{" + math(kids[1]) + "} "
        return r"\underset{" + math(kids[1]) + "}{" + base + "}"
    if t == "mover":
        acc = kids[1].text().strip() if not isinstance(kids[1], str) else kids[1].strip()
        if acc in ("\u203e", "\u00af", "\u0304", "-", "\u2015"):
            return r"\bar{" + math(kids[0]) + "}"
        if acc in ("^", "\u02c6"):
            return r"\hat{" + math(kids[0]) + "}"
        if acc in ("~", "\u02dc"):
            return r"\tilde{" + math(kids[0]) + "}"
        return r"\overset{" + math(kids[1]) + "}{" + math(kids[0]) + "}"
    if t == "munderover":
        return math(kids[0]).strip() + r"\limits_{" + math(kids[1]) + "}^{" + math(kids[2]) + "} "
    if t == "mtable":
        rows = [c for c in kids if not isinstance(c, str) and c.tag in ("mtr", "mlabeledtr")]
        ncol = max(len([d for d in r.children if not isinstance(d, str)]) for r in rows)
        body = r" \\ ".join(" & ".join(math(d) for d in r.children if not isinstance(d, str)) for r in rows)
        return r"\begin{array}{" + "l" * ncol + "}" + body + r"\end{array}"
    if t in ("mtr", "mtd"):
        return "".join(math(c) for c in kids)
    if t == "annotation":
        return ""
    return "".join(math(c) for c in kids)


# ---------------------------------------------------------------- body


class Conv:
    def __init__(self, src_path, figdir):
        self.src_dir = os.path.dirname(os.path.abspath(src_path))
        self.figdir = figdir
        self.nfig = 0
        self.title = self.subtitle = self.kicker = ""
        self.byline = []

    def inline(self, n, ctx=""):
        if isinstance(n, str):
            s = re.sub(r"\s+", " ", n)
            return esc(s, code=(ctx == "code"))
        t = n.tag
        inner = "".join(self.inline(c, "code" if t == "code" else ctx) for c in n.children)
        if t in ("strong", "b"):
            return r"\textbf{" + inner + "}"
        if t in ("em", "i"):
            return r"\emph{" + inner + "}"
        if t == "code":
            return r"\texttt{" + inner + "}"
        if t == "sub":
            return r"\textsubscript{" + inner + "}"
        if t == "sup":
            return r"\textsuperscript{" + inner + "}"
        if t == "br":
            return r"\newline{}" if ctx == "cell" else r"\\{}"
        if t == "span" and "tag" in n.cls():
            return r"\textsc{" + inner.strip() + "}"
        if t == "math":
            return "$" + math(n) + "$"
        if t in ("p",) and ctx == "cell":
            return inner + " "
        return inner

    def para(self, n):
        return self.inline(n).strip()

    def table(self, n, caption):
        rows = []
        widths = None
        for sec in n.children:
            if isinstance(sec, str):
                continue
            trs = [sec] if sec.tag == "tr" else [r for r in sec.children if not isinstance(r, str) and r.tag == "tr"]
            for tr in trs:
                cells = [c for c in tr.children if not isinstance(c, str) and c.tag in ("td", "th")]
                if widths is None:
                    widths = []
                    for c in cells:
                        m = re.search(r"width:\s*([\d.]+)%", c.attrs.get("style", ""))
                        widths.append(float(m.group(1)) if m else None)
                rows.append((tr, cells, sec.tag == "thead"))
        ncol = max(len(c) for _, c, _ in rows)
        widths = (widths or []) + [None] * (ncol - len(widths or []))
        fixed = sum(w for w in widths if w)
        free = [i for i, w in enumerate(widths) if not w]
        rest = max(100 - fixed, 10 * len(free))
        ws = [w if w else rest / max(len(free), 1) for w in widths[:ncol]]
        tot = sum(ws)
        avail = 1.0 - 0.012 * ncol
        spec = "".join(r">{\raggedright\arraybackslash}p{%.3f\linewidth}" % (w / tot * avail) for w in ws)
        out = [r"\begingroup\footnotesize\setlength{\tabcolsep}{3pt}",
               r"\begin{longtable}{@{}" + spec + "@{}}", r"\toprule"]
        head_done = False
        for tr, cells, is_head in rows:
            line = " & ".join(self.inline(c, "cell").strip() if c.tag == "td" else r"\textbf{" + self.inline(c, "cell").strip() + "}" for c in cells)
            line += " & " * (ncol - len(cells))
            out.append(line + r" \\")
            if is_head:
                out.append(r"\midrule")
                out.append(r"\endhead")
                head_done = True
        out.append(r"\bottomrule")
        out.append(r"\end{longtable}")
        if caption:
            out.append(r"\vspace{-0.6\baselineskip}\par\noindent{\small " + caption + r"}\par")
        out.append(r"\endgroup")
        return "\n".join(out)

    def figure(self, n):
        parts = []
        cap = ""
        for c in n.children:
            if isinstance(c, str) or c.tag in ("figcaption",):
                if not isinstance(c, str):
                    cap = self.para(c)
                continue
        for c in self.walk(n):
            if c.tag == "svgfig":
                self.nfig += 1
                name = "fig-%d" % self.nfig
                with open(os.path.join(self.figdir, name + ".svg"), "w") as f:
                    f.write(SVGS[int(c.attrs["n"])])
                parts.append(r"\includegraphics[width=\linewidth]{figs/%s.pdf}" % name)
            elif c.tag == "img":
                src = os.path.normpath(os.path.join(self.src_dir, c.attrs["src"]))
                self.nfig += 1
                ext = os.path.splitext(src)[1]
                name = "fig-%d%s" % (self.nfig, ext)
                shutil.copy(src, os.path.join(self.figdir, name))
                parts.append(r"\includegraphics[width=\linewidth]{figs/%s}" % name)
        return ("\\begin{figure}[!htbp]\n\\centering\n" + "\n".join(parts) +
                "\n\\par\\vspace{4pt}{\\small " + cap + "}\n\\end{figure}")

    def walk(self, n):
        for c in n.children:
            if isinstance(c, str):
                continue
            yield c
            yield from self.walk(c)

    def block(self, n, out):
        """Convert block-level children of n into out (list of strings)."""
        kids = [c for c in n.children if not (isinstance(c, str) and not c.strip())]
        i = 0
        while i < len(kids):
            c = kids[i]
            i += 1
            if isinstance(c, str):
                out.append(esc(re.sub(r"\s+", " ", c)))
                continue
            t, cl = c.tag, c.cls()
            if t in ("style", "head", "script", "title", "meta", "link"):
                continue
            if t in ("html", "body", "section") and "abstract" not in cl:
                self.block(c, out)
            elif t == "div" and "title-block" in cl:
                for d in self.walk(c):
                    if "kicker" in d.cls():
                        self.kicker = self.para(d)
                    elif "title" in d.cls():
                        self.title = self.para(d)
                    elif "subtitle" in d.cls():
                        self.subtitle = self.para(d)
                    elif "byline" in d.cls():
                        self.byline = [self.para(s) for s in d.children if not isinstance(s, str)]
                out.append("@@MAKETITLE@@")
            elif t == "section" and "abstract" in cl:
                ps = [self.para(p) for p in c.children if not isinstance(p, str) and p.tag == "p"]
                out.append("\\begin{abstract}\n" + "\n\n".join(ps) + "\n\\end{abstract}")
            elif t == "h2":
                num = [s for s in c.children if not isinstance(s, str) and "n" in s.cls()]
                title = "".join(self.inline(s) for s in c.children if not (not isinstance(s, str) and "n" in s.cls())).strip()
                if num:
                    out.append("\\section{" + title + "}")
                else:
                    out.append("\\section*{" + title + "}\n\\addcontentsline{toc}{section}{" + title + "}")
            elif t == "h3":
                out.append("\\subsection*{" + self.para(c) + "}")
            elif t == "h4":
                out.append("\\paragraph{" + self.para(c) + "}")
            elif t == "p":
                if "cap" in cl:
                    continue  # consumed by the preceding table
                txt = self.para(c)
                if not txt:
                    continue
                if "note" in cl:
                    out.append("\\begin{quote}\\small\n" + txt + "\n\\end{quote}")
                elif "notice" in cl:
                    out.append("\\begin{quote}\\small\\itshape\n" + txt + "\n\\end{quote}")
                else:
                    out.append(txt)
            elif t == "table":
                cap = ""
                j = i
                while j < len(kids) and isinstance(kids[j], str):
                    j += 1
                if j < len(kids) and not isinstance(kids[j], str) and kids[j].tag == "p" and "cap" in kids[j].cls():
                    cap = self.para(kids[j])
                out.append(self.table(c, cap))
            elif t in ("ul", "ol"):
                env = "itemize" if t == "ul" else "enumerate"
                items = []
                for li in c.children:
                    if isinstance(li, str) or li.tag != "li":
                        continue
                    sub = []
                    if any(not isinstance(x, str) and x.tag in ("p", "ul", "ol", "table", "div") for x in li.children):
                        self.block(li, sub)
                        items.append("\\item " + "\n\n".join(sub))
                    else:
                        items.append("\\item " + self.para(li))
                opt = "[label={[\\arabic*]}, leftmargin=*]" if "refs" in (c.parent.cls() if c.parent else []) else ""
                out.append("\\begin{%s}%s\n%s\n\\end{%s}" % (env, opt, "\n".join(items), env))
            elif t == "figure":
                out.append(self.figure(c))
            elif t == "div" and "eq" in cl:
                m = next(x for x in c.children if not isinstance(x, str) and x.tag == "math")
                no = next((x.text().strip() for x in c.children if not isinstance(x, str) and "no" in x.cls()), "")
                tag = "\\tag*{%s}" % esc(no) if no else ""
                out.append("\\begin{equation*}\n" + math(m) + tag + "\n\\end{equation*}")
            elif t == "div" and "refs" in cl:
                self.block(c, out)
            elif t == "pre":
                body = "\n".join(wrap_pre(l) for l in ascii_pre(c.text().strip("\n")).split("\n"))
                out.append("{\\footnotesize\n\\begin{verbatim}\n" + body + "\n\\end{verbatim}\n}")
            elif t == "svgfig":
                w = Node("figure", {}, None)
                w.children.append(c)
                out.append(self.figure(w))
            elif t == "div":
                self.block(c, out)
            else:
                out.append(self.para(c))
        return out


PREAMBLE = r"""%% GENERATED by arxiv/html2tex.py from src/whitepaper.html -- do not edit by hand.
%% One paper: edit the whitepaper, then run ./build.sh.
\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[a4paper,margin=2.4cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{longtable,booktabs,array}
\usepackage{enumitem}
\usepackage{microtype}
\usepackage[hidelinks]{hyperref}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.55em}
\setlist{itemsep=0.25em,topsep=0.3em}
\setcounter{secnumdepth}{1}
\emergencystretch=3em
\sloppy
"""


SVGS = []


def main():
    src, out_tex, figdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(figdir, exist_ok=True)
    for f in os.listdir(figdir):
        os.remove(os.path.join(figdir, f))
    s = open(src, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)

    def grab(m):
        SVGS.append(m.group(0))
        return '<svgfig n="%d"></svgfig>' % (len(SVGS) - 1)

    s = re.sub(r"<svg\b.*?</svg>", grab, s, flags=re.S)
    b = Builder()
    b.feed(s)
    conv = Conv(src, figdir)
    body = conv.block(b.root, [])
    title = conv.title + (r"\\[0.6em]\large " + conv.subtitle if conv.subtitle else "")
    author = r" \\ ".join(conv.byline[:2]) if conv.byline else "Lewis Tham"
    date = conv.byline[2] if len(conv.byline) > 2 else ""
    kicker = conv.kicker
    tex = PREAMBLE + "\\title{" + title + "}\n\\author{" + author + "}\n\\date{" + date + \
        (r" \\ \small " + kicker if kicker else "") + "}\n\\begin{document}\n"
    joined = "\n\n".join(x for x in body if x.strip())
    joined = joined.replace("@@MAKETITLE@@", "\\maketitle")
    tex += joined + "\n\n\\end{document}\n"
    bad = sorted({c for c in tex if ord(c) > 127})
    if UNKNOWN or bad:
        sys.exit("non-ASCII characters without a mapping: %r %r" % (sorted(UNKNOWN), bad))
    open(out_tex, "w", encoding="ascii").write(tex)
    print("wrote %s (%d figures, %d chars)" % (out_tex, conv.nfig, len(tex)))


if __name__ == "__main__":
    main()
