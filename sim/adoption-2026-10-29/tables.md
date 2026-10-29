# A new contributor's first months (spec §63)

Deterministic; assumed inputs: capacity $2 a day plus 0.2 per dollar of clean fees (R6.12), 14-epoch vesting, half of each claim withheld until a $50 bond is full (50,000 UNB at $0.001), 4% pool fee on the withholding swap. Dollars are detail fees the route takes and USDC the contributor can withdraw.

| Route worth | Capacity grows from | Full demand reached (day) | Fees, first 30 days | Withdrawable by day 30 | Withdrawable by day 60 | Demand's worth by day 60 |
|---|---|---|---|---|---|---|
| $10/day | before §63: capacity from vested fees | 34 | $108 | $9 | $94 | $600 |
| $10/day | §63: capacity from claimed fees | 13 | $238 | $27 | $167 | $600 |
| $10/day | §63 with a $10 starting capacity (not adopted) | 1 | $300 | $44 | $201 | $600 |
| $50/day | before §63: capacity from vested fees | 56 | $108 | $9 | $144 | $3,000 |
| $50/day | §63: capacity from claimed fees | 23 | $718 | $32 | $783 | $3,000 |
| $50/day | §63 with a $10 starting capacity (not adopted) | 13 | $1,189 | $217 | $1,042 | $3,000 |
| $200/day | before §63: capacity from vested fees | 76 | $108 | $9 | $144 | $12,000 |
| $200/day | §63: capacity from claimed fees | 32 | $1,149 | $32 | $2,339 | $12,000 |
| $200/day | §63 with a $10 starting capacity (not adopted) | 21 | $3,147 | $271 | $3,439 | $12,000 |
