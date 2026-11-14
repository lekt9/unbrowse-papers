# Serving: assigned key-share seats vs a serving market (28 Oct 2026, spec §51)

*Records the design as of 28 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Owner, 28 Oct 2026: seats go against the free-market, natural-selection design. This compares the two ways of serving a route's body.

- **seats** (the design up to spec §50): 3 of 5 assigned holders.
- **market** (spec §51): each entry is served by its contributor's hosts, with a liveness rule.

**Status:** modelled on assumed inputs. Nothing is measured.

```
~/.local/bin/uv run sim/serving-2026-10-28/run.py            # 48 scenarios x 24 seeds, about 1 min
```

## Model (daily; `sim.py`)

- **Routes and demand.** 2,000 routes, 180 days, 20,000 calls a day spread by Zipf (s = 1.1). Each route has 1 + Poisson(m − 1) entries (m = 1, 2, 3). Entry quality is Beta(18, 2): the chance a served call works.
- **Callers.** They try the default entry, then the next live entries by rate, up to 3 tries, then the browser.
- **Ranking** (§47.1 item 7): rate (2 + P)/(4 + U). A challenger takes the default only when its 95% one-sided Wilson lower bound beats the incumbent's rate + 0.02. A try that gets no body is a failed use.
- **Seats.**
  - A body is served when at least 3 of its 5 holders answer. Honest nodes are up 98% a day.
  - The attacker owns a share of nodes and withholds from day 90. It is off the ring 1, 2, 4 … 32 epochs after a 1-epoch detection lag (Lean `downEpochs`); a substitute serves meanwhile.
- **Market.**
  - Hosts are up or down as a Markov chain: up 99%, mean outage 1 day.
  - Contributors quit at 5% a month, and their entries stop serving for good.
  - The attacker owns that share of original entries plus copies on that share of routes, and stops serving all of them from day 90.
  - **Liveness rule:** an entry tried in a day that served nothing is off the ranking 1, 2, 4 … 32 days.
- **Relearning** (both designs): a route that sent calls to the browser 2 days running gets a new honest entry. This is the product's browser fallback.

## Limits

- The attacker resources are not comparable across the two designs. Seats: a share of nodes. Market: a share of the entries it built itself.
- Read the table as "what happens when that share goes dark", not as equal-cost attacks.
- Copying is the same in both designs (a paid fetch shows the body), so it is not modelled.
- Privacy is not modelled.
- Hosts are independent, and outages aren't correlated across contributors.
