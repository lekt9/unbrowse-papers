# Quint model of the free-failure cap against fail-and-keep

`failcap.qnt` models only the free-failure cap's counters (R4.20, R4.25) for one attacking identity that marks working
fetches failed and keeps them (`attack.fail-keep-body`). The route-coin model (`quint.coins-rc`, copied in
`experiments/quint-coins-rc-2026-11-10/`) fails a line only when its entry is broken, so it never runs this attack.

The attacker pays honest third parties, pays its own junk entry at the smallest unit, and, in `usdRuleColluder`, pays
the junk entry of a second wallet it controls at any price. It marks an honest working fetch failed whenever the rule
makes that free.

| module | rule | `backedByOthers` | `backedByHonest` |
|---|---|---|---|
| `linesRule` | R4.20 as adopted | **violated** | (not run) |
| `usdRule` | proposed `refund.usd-others` | holds | holds |
| `usdRuleColluder` | proposed, with a colluding wallet | holds | **violated** |

`backedByOthers`: every free dollar beyond the fresh floor is backed by `1/ρ` dollars paid to other identities.
`backedByHonest`: the same, counting only honest third parties. Results are bounded random simulation (`quint run`),
not proof. The cost side of the colluder's attack, what its padding leaks, is in `sim/fail-cap-2026-11-11/`.

```sh
bash experiments/quint-failcap-2026-11-11/check.sh     # prints FAILCAP_QUINT_PASSED
```
