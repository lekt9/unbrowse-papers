# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown>=3.5"]
# [tool.uv]
# exclude-newer = "2026-11-04T00:00:00Z"  # resolve as of this date, so reruns get the same versions
# ///
"""Build a paper from Markdown: protocol numbers are filled from protocol/params.toml, as in the protocol spec.

    uv run tools/paper.py papers/whitepaper.md          writes papers/build/whitepaper.html (+ .md filled)

Render the PDF with src/render.mjs. A placeholder that names no parameter fails the build.
"""
import html
import importlib.util
import os
import re
import sys

import markdown

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("protocol", os.path.join(REPO, "tools", "protocol.py"))
protocol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol)

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,300..700;'
         '1,8..60,300..700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">')


def build(src):
    """Fill `src` from protocol/params.toml and write build/<name>.md and build/<name>.html next to it."""
    P = protocol.load()
    used = set()
    md = protocol.fill(P, protocol.read(src), used)
    out = os.path.join(os.path.dirname(src), "build")
    os.makedirs(out, exist_ok=True)
    name = os.path.splitext(os.path.basename(src))[0]
    with open(os.path.join(out, name + ".md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"])
    title = re.search(r"^# (.+)$", md, re.M)
    css = protocol.read(os.path.join(REPO, "papers", "paper.css"))
    with open(os.path.join(out, name + ".html"), "w", encoding="utf-8") as fh:
        fh.write(f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>"
                 f"{html.escape(title.group(1) if title else name)}</title>{FONTS}<style>{css}</style></head>"
                 f"<body><main>{body}</main></body></html>\n")
    body_md = md.split("\n---\n")[0]
    print(f"built papers/build/{name}.html: body {len(body_md.split())} words, total {len(md.split())} words, "
          f"{len(used)} parameters from protocol/params.toml")


if __name__ == "__main__":
    for f in sys.argv[1:] or [os.path.join(REPO, "papers", "whitepaper.md")]:
        build(f)
