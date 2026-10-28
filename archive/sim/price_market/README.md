# Price and market (24 Oct 2026)

Inputs for economy §16 and whitepaper §20 "Price and market" (first written into economy Draft 40 and whitepaper Draft 52, which were superseded; current: economy Draft 42, whitepaper Draft 55). Copied from the launch workspace (`launch-2026-10-26/explainers/`, 24 Oct 2026); imports point at the local `unit_econ_v41.py` (the why-the-token v4.1 model: relayer margin counted as $0).

| File | What |
|---|---|
| `benchmarks.md` | 16 priced comparables normalised to $ per request, launch-volume anchors, sources (accessed 2026-10-24), what is unverified |
| `pricing-benchmarks.png` | Price ladder |
| `share.py` → `share-vs-price.png` | Year-3 company profit by fetch price (1c / 0.1c / 0.01c) × market share (1 / 5 / 20%) |
| `curve.py` → `curve.json` | Monthly company profit path, own routes and LP share diluting (12-month half-life) |
| `trading.py` → `trading-fees.png` | Adds 3% of all UNB trading volume, using FDRY/SOL Meteora volume Apr–Oct 2026 × 1 / 10 / 100 |
| `unit_econ_v41.py` | Company unit-economics model; every input labelled measured, external, design, decision or assumption |

Run: `python3 -I share.py` and `python3 -I curve.py` (stdlib only); `uv run --with matplotlib python -I trading.py`. Checked 2026-10-24: `curve.py` reproduces `curve.json` to 3e-15; `trading.py` prints raise $0.77M / $0.75M / $0.50M / $0 for FDRY volume ×0 / ×1 / ×10 / ×100 on the old $28k-a-month basis, which was replaced by the $15k model in `v43/` (raise $0.35M / $0.02M / $0).

## v43/ (Draft 41 / WP 53, 24 Oct 2026)

Costs $15,000 a month all-in; revenue = fetch fees + a flat 3% of all UNB trading volume (company revenue); FDRY first 12 months (Jun 2025–May 2026, 20 pools) $10.99M as the trading reference. Everything in the folder is self-contained (same-folder imports).

| File | What |
|---|---|
| `unit_econ.py` | Company model, v4.3: `team` 12000 (total $15k), `trade_fee` 0.03, `flat_trading` 1 (flat 3% of all volume); `flat_trading=0` restores the papers' pool fee (4%, 3% from 20K DAU) x LP share |
| `econ15.py` | Revenue split (fetch / trading on fetch-caused volume / trading on outside volume) and profit = revenue − $15k |
| `curve_v2.py` | High / Mid / Low anchors (x402, Exa, Apify), as in `benchmarks.md` |
| `profit_v2.py` | Draws `trading-fees-first12-v2.png`, `profit-by-when-v2.png`, `profit-by-when-v2-15k.png`; writes `profit_v2.json` |
| `fdry_first12.json`, `fdry-first12.md` | FDRY monthly volume, 20 pools, and its method |

Run: `uv run --no-project --with numpy --with matplotlib python -I profit_v2.py`. Checked 2026-10-24: reproduces `profit_v2.json` to rounding. The v41 files above are kept as the Draft 40 record; `share.py` here still runs on `unit_econ_v41.py` at the old $28k, which was replaced: Figure 5 now uses the $15k rerun (`v43/share-vs-price-15k.png`).

**Open item for Lewis:** the flat 3% conflicts with the papers' pool fee x liquidity share; both are modelled, neither chosen. Nothing here forecasts UNB's price or any return.
