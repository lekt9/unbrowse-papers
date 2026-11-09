# Rank used to pick, with a priced identity

Experimental: graph nodes `quint.pick`, `quint.supply-concentration`, `attack.split-stake`. This closes four gaps in the earlier models and narrows three others. No production rule or token number changes.

## What changed

**Rank now selects.** A client sorts the routes by `rank.score` and pays the top one. Every assertion is about which route an agent gets, not which score is larger, which was the missing link: the coins model computed a rank and said so explicitly.

**The reduction is tested, not assumed.** `supply.qnt` reduces the rank to `Σ√(v·w/(w+m))` on the premise that price and payouts are equal. Here both scores are computed on the same worlds. They agree when price and payout match, and they disagree when a coin trades four times as dear: the full score picks `r1`, the reduced score picks `r2`. So the supply model's thresholds hold only for coins at comparable prices, and the reduction is now a measured approximation rather than an axiom.

**The attacker's revenue is derived from the split.** `CAPTURE = 1,925 + 3,025` micro-USDC is the lister's cut of the contributor share plus the holders' part when the lister holds all the stake, i.e. R4.1 and `coin.split`, not a scenario number.

**Identity creation has a price.** An identity costs one paid line plus registration, `10,500` micro-USDC. So the payoff is arithmetic rather than assumed: **three captured calls repay one extra identity**. Seven identities cost 73,500 micro-USDC, which is the price of the threshold the supply model measured.

**Paying once is modelled behaviour.** A payout moves only when a *new* payer pays. Three distinct payers add three holders' parts (`12,100` against a 3,025 base); the same payer three times adds one (`6,050`). So "payouts track adoption, not use" is now something the model does, not an axiom.

**Safety is a modelled predicate set, including the audit's gap.** `admittedToday` is the conjunction of the checks the node runs; `leaks` is a separate fact, because the audit found a body can put the owner's session value in a header while every check passes. The model asserts that this combination is reachable and that the proposed rule (`admittedAfterFix`) refuses it. So the model no longer claims safety it does not have.

**Mutants.** Four broken ranks — no weight, no price, no payout, reversed sort — and each must change at least one pick, or the fixtures are blind. All four are caught.

**Precision.** Scales are chosen so no product leaves the Rust backend's i64 range; `valuesStayInRangeTest` pins the magnitude. No interval bounds were needed in this model.

## Results

`quint test pick.qnt --main=tests`: 16 passing. Values from the model's ITF trace:

| Fixture | Result |
|---|---|
| Equal stake, one holder vs three | crowd wins: 403,848 vs 233,208, pick `r2` |
| r1's coin four times as dear | full rank picks `r1`, reduced rank picks `r2` |
| r1 stopped paying its holders | pick moves to `r2` |
| Three distinct payers | payout 12,100 (base 3,025 + 3 × 3,025) |
| Same payer three times | payout 6,050 (base + 3,025), so paying once holds |
| One capture / identity cost | 4,950 / 10,500 → 3 captures repay an identity |
| A broken top route | still picked, because rank carries no health |

The last row is the design's own decision (`rank.collateral`: no pass-rate input), and the third row is why it is survivable: a broken route stops being paid, its payout decays, and it loses the pick after the window. Note the 1-micro rounding: three holders splitting 3,025 earn 3,024 per call, which is the contract's own truncation, not a model error.

## What is still open

Two routes, no curve, no time-weighted price, no multi-period history; weights are fixtures rather than earned. Selection is a best response, not an equilibrium between two coalitions. And the audit's fix is a rule *in the model* — the node still has to implement it.

## Run

```sh
QUINT=/path/to/quint sh check.sh
```
