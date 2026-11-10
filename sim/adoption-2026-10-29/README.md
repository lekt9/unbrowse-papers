# A new contributor's first months (29 Oct 2026, spec §63)

*Records the design as of 29 October 2026, before route coins (10 November 2026). The current design is `protocol/spec/`.*

Owner, 29 Oct 2026: "can you identify payment points and friction points in the network and protocol design and see if adoption is easy".

```
~/.local/bin/python3.12 -I sim/adoption-2026-10-29/ramp.py
```

This is a deterministic model of one good new route that would win `demand` dollars of detail fees a day. Every input is an assumption:
- **capacity (R6.12):** $2 a day plus 0.2 per dollar of clean fees;
- **vesting:** 14 epochs;
- **withholding:** half of each claim until a $50 bond is full (50,000 UNB at $0.001), swapped at the 4% pool fee;
- **when a fee starts counting toward capacity:** 14 epochs after the claim before §63, one epoch after it under §63.

| Route worth | Capacity grows from | Full demand reached | Withdrawable by day 60 |
|---|---|---|---|
| $200/day | vested fees (before) | day 76 | $144 |
| $200/day | claimed fees (§63) | day 32 | $2,339 |
| $200/day | claimed fees, $10 starting capacity (not adopted) | day 21 | $3,439 |

`tables.md` also has $10 and $50 a day. Withdrawals in the first 30 days stay small under every rule, because vesting still applies. Not modelled: demand that grows over time, the payer audit, and a target above one bond (R6.22).
