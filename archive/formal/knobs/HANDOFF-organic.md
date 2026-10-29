# Organic difficulty: handoff (2026-10-22 17:41 SGT)

Status: code and proofs done and verified. 200-world sweep running as a detached user service
(`systemctl --user status knobs-organic-sweep`), started 17:40, expected done ~18:50.
Writes `run_organic.log` (ends with `EXIT 0`), `results_sites.csv`, `results_organic.csv`.
REPORT.md not yet appended: no numbers until the sweep finishes.

## Done and verified
- `--legacy` is byte-identical (csv and stdout) to the pre-change binary: cmp passed.
- `--v1 --no-reflexive` reproduces the old `results.csv` byte-for-byte (old model with the site market off).
- Gates unchanged: 576/2,700 pass.
- Proofs sorry-free. Axioms are propext/Quot.sound only, or none (`#print axioms` on all 16 key theorems).
- Old `results.csv` and `results_reflexive.csv` untouched (backups in /tmp/knobs-ref).

## Model (Main.lean, `Ext.sites`, on unless --legacy/--v1)
- Sites have Zipf-Mandelbrot call popularity, density (rank+K)^-a, world a ~ U(1.1, 2.0).
  K is set so the coverage cap holds (2x launch demand; a=2 is the old curve exactly).
  Routes map sites most-popular-first. Entry and exit follow the frontier site's income, not the average.
- Contest: pass rate first, then price. Stake is pass/fail only (Knobs P8 `pick_ignores_stake`).
- Knob `chalBps` 0/5/10%: that share of contested sites' calls goes to challengers.
  A challenger arrives about every 90 days per slot and needs 30 days (5%) or 15 days (10%) of record.
  A better one (world pBetter) takes the site.
- World `brk` ~ logU(0.001, 0.02)/site/day. A break costs uncontested sites fixDays of calls.
  The reopened site goes to a newcomer with pOpen, or 0.5+pOpen/2 when a challenger is live.
- Emission: halving replaced by `organic`, a fixed UNB per verified paid $, set to the flat
  schedule's day-0 rate, with no clock. Flat and pool-off are kept.
- Probes: price-blind, attention off, organic capped at the wash bound, flat vs organic swap,
  coverage cap 3x/5x, forced break rate 0/0.001/0.005/0.02, forced Zipf a 1.1/1.5/2.0.

## Early signal (4- and 20-world smoke runs only; not results)
- Spark is rare: the pool pays pro rata to volume, so the subsidy lands on head sites already mapped,
  not on the frontier mapper.
- Challenger share raises newcomers' income share sharply. A launch route still earns tens of times
  a newcomer route.
- Organic emission lowers usage vs flat. Suspect sell pressure growing with usage cuts momentum
  teams; check with the "attention off" probe.

## Next
1. Wait for `EXIT 0` in run_organic.log.
2. Append a dated section to REPORT.md:
   - P(spark), P(lift>=1.1x), price med/p10, farmed share, newcomer income share and launch/newcomer
     per-route ratio, for the top settings and for v49 plain vs v49 + 10% flat + anti-Sybil (chal 0/5/10).
   - Marginal effects of: emission flat vs organic, challenger share, break rate, Zipf exponent, coverage cap 3x/5x.
3. Under-200-word summary to Lewis.
