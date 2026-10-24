# Price and market (24 Oct 2026)

Inputs for economy Draft 40 §16 and whitepaper Draft 52 §20 "Price and market". Copied from the launch workspace (`launch-2026-10-26/explainers/`, 24 Oct 2026); imports point at the local `unit_econ_v41.py` (the why-the-token v4.1 model: relayer margin counted as $0).

| File | What |
|---|---|
| `benchmarks.md` | 16 priced comparables normalised to $ per request, launch-volume anchors, sources (accessed 2026-10-24), what is unverified |
| `pricing-benchmarks.png` | Price ladder |
| `share.py` → `share-vs-price.png` | Year-3 company profit by fetch price (1c / 0.1c / 0.01c) × market share (1 / 5 / 20%) |
| `curve.py` → `curve.json` | Monthly company profit path, own routes and LP share diluting (12-month half-life) |
| `trading.py` → `trading-fees.png` | Adds 3% of all UNB trading volume, using FDRY/SOL Meteora volume Apr–Oct 2026 × 1 / 10 / 100 |
| `unit_econ_v41.py` | Company unit-economics model; every input labelled measured, external, design, decision or assumption |

Run: `python3 -I share.py` and `python3 -I curve.py` (stdlib only); `uv run --with matplotlib python -I trading.py`. Checked 2026-10-24: `curve.py` reproduces `curve.json` to 3e-15; `trading.py` prints raise $0.77M / $0.75M / $0.50M / $0 for FDRY volume ×0 / ×1 / ×10 / ×100.

Not in here: FDRY's first 12 months of trading (pending; a separate fetch). Nothing here forecasts UNB's price or any return.
