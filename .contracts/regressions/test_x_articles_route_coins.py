#!/usr/bin/env python3
"""Regression check for the 2026-11-30 two-part route-coin X articles."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PART1 = ROOT / "notes" / "x-article-2026-11-30-part-1"
PART2 = ROOT / "notes" / "x-article-2026-11-30-part-2"
CHECK_KIT = Path.home() / ".claude" / "skills" / "x-article" / "scripts" / "check-kit.mjs"

BANNED_PATTERNS = [
    ("em dash", r"—"),
    ("old 55% split", r"\b55%"),
    ("old 16.5% pool", r"16\.5%"),
    ("old 38.5% split", r"38\.5%"),
    ("old verifier pool", r"verifier pool"),
    ("old bond", r"\bbond(?:ed|ing|s)?\b"),
    ("old fraud court", r"fraud court|forfeit"),
    ("old workflow skills", r"workflow skill"),
    ("old 90% skill cut", r"\b90%"),
    ("old 50k UNB reserve", r"50,000 UNB"),
    ("old 4-day check timer", r"every 4 days|4-day"),
    ("old repair language", r"\brepair(?:s|ed|ing)?\b"),
    ("internal jargon", r"Kademlia|Merkle|showAndClaim|ERC-8004|Dawid|equivocation|RouteStakes"),
    ("fenced code block", r"```"),
]


def body_text(md: str) -> str:
    if md.startswith("---"):
        parts = md.split("---", 2)
        if len(parts) == 3:
            return parts[2].strip()
    return md.strip()


def check_article(article_dir: Path, required: list[str], min_words: int = 450, max_words: int = 900) -> list[str]:
    errs: list[str] = []
    md_path = article_dir / "article.md"
    if not md_path.exists():
        return [f"missing {md_path.relative_to(ROOT)}"]

    raw = md_path.read_text(encoding="utf-8")
    body = body_text(raw)

    # Check banned patterns
    for label, pat in BANNED_PATTERNS:
        if re.search(pat, raw, flags=re.IGNORECASE):
            errs.append(f"{article_dir.name}: contains banned pattern ({label})")

    # Check no markdown tables
    if re.search(r"^\|.+\|$", body, flags=re.MULTILINE):
        errs.append(f"{article_dir.name}: contains markdown table (dropped by X editor)")

    # Check word count (excluding image alt lines)
    prose_lines = [ln for ln in body.splitlines() if not ln.strip().startswith("![")]
    words = len(re.findall(r"\S+", "\n".join(prose_lines)))
    if not (min_words <= words <= max_words):
        errs.append(f"{article_dir.name}: word count {words} outside [{min_words}, {max_words}]")

    # Check required substrings
    for req in required:
        if req not in raw:
            errs.append(f"{article_dir.name}: missing required text {req!r}")

    # Check images referenced exist
    imgs = re.findall(r"!\[[^\]]+\]\(([^)]+)\)", body)
    if len(imgs) < 3:
        errs.append(f"{article_dir.name}: expected at least 3 diagrams, found {len(imgs)}")
    for img in imgs:
        if not (article_dir / img).exists():
            errs.append(f"{article_dir.name}: missing image {img}")

    if not (article_dir / "images" / "cover.png").exists():
        errs.append(f"{article_dir.name}: missing images/cover.png")

    # Check paste-kit.html and run check-kit.mjs
    kit = article_dir / "paste-kit.html"
    if not kit.exists():
        errs.append(f"{article_dir.name}: missing paste-kit.html")
    elif CHECK_KIT.exists():
        res = subprocess.run(
            ["node", str(CHECK_KIT), str(article_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            errs.append(f"{article_dir.name}: check-kit failed: {res.stderr or res.stdout}")

    return errs


def main() -> int:
    errors: list[str] = []
    errors.extend(check_article(PART1, ["67 ms", "$0.126", "65%", "30%", "5%", "USDC", "UNB", "npm install -g unbrowse"]))
    errors.extend(check_article(PART2, ["65%", "30%", "5%", "USDC", "UNB", "$0", "npm install -g unbrowse"]))

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: both route-coin X articles, diagrams, and paste kits verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
